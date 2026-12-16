"""Paper (offline) test marks uploaded by staff for learners already in a batch.

Each mark becomes a normal submitted Attempt with AttemptItems, so results, dashboards,
eligibility and certificates treat it exactly like an online attempt (docs/plans/bulk-marks.md).

Paper tests were shuffled, so there is no per-question data: the attempt's item scores are spread
over the part's questions (seeded per learner and test) so that they add up to the given mark.
Where the marks came from is kept for admins only: Attempt.source, Attempt.marks_upload and the
audit log. Uploaded attempts are left out of per-question statistics.
"""

import csv
import io
import random
import re
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.db.models import Max, Sum
from django.utils.translation import gettext as _

from apps.accounts.models import User
from apps.audit.services import audit
from apps.batches.models import Enrolment
from apps.questions import formats
from apps.results.policy import _counted_parts, compute_results, percent

from .models import (
    Attempt,
    AttemptItem,
    AttemptSource,
    AttemptStatus,
    MarksUpload,
    ProgrammeAssessmentKind,
)

MAX_ROWS = 500
MAX_BYTES = 512 * 1024
FINAL, PRETEST = "final", "pretest"
KEY = re.compile(r"\[(p\d+|final|pretest)\]\s*$")
TWENTY = Decimal("1e-20")
ISSUE_ROUND = 6
SUBMITTED = (AttemptStatus.SUBMITTED, AttemptStatus.AUTO_SUBMITTED)


class CsvError(Exception):
    """The file as a whole cannot be used (shown above the form)."""


# --- the tests a batch can have marks for --------------------------------------------------------


@dataclass
class Column:
    key: str  # "p<part pk>", "final" or "pretest": stable, and says nothing about answers
    label: str
    max: Decimal
    part: object = None

    @property
    def header(self) -> str:
        return f"{self.label} (/{_plain(self.max)}) [{self.key}]"


def _plain(value: Decimal) -> str:
    value = Decimal(value)
    return str(value.quantize(Decimal(1)) if value == value.to_integral() else value.normalize())


def _paper_points(exam_set, pretest: bool) -> Decimal:
    if exam_set is None or not exam_set.is_released:
        return Decimal(0)
    items = exam_set.members()
    if pretest:
        items = items.filter(in_pretest=True)
    return items.aggregate(n=Sum("approved_points"))["n"] or Decimal(0)


def columns(batch) -> list[Column]:
    """Every published counted part, then the final and the pre-test of the batch's exam set."""
    modules, published, _gaps = _counted_parts()
    out = [
        Column(f"p{part.pk}", f"M{module.number} {part.name}", Decimal(part.marks), part)
        for module in modules
        for part in published[module.pk]
    ]
    exam_set = batch.exam_set
    for key, label, pre in ((FINAL, _("Final exam"), False), (PRETEST, _("Pre-test"), True)):
        points = _paper_points(exam_set, pre)
        if points:
            out.append(Column(key, label, points))
    return out


# --- the template ---------------------------------------------------------------------------------


def learners(batch):
    return (
        User.objects.filter(enrolment__batch=batch)
        .select_related("profile")
        .order_by("profile__certificate_name", "pk")
    )


def _issued(user_ids) -> set[int]:
    from apps.certificates.models import Certificate, CertificateStatus

    return set(
        Certificate.objects.filter(
            user_id__in=user_ids, status=CertificateStatus.ISSUED
        ).values_list("user_id", flat=True)
    )


def template_csv(batch) -> str:
    from apps.certificates.direct import is_placeholder_email

    cols = columns(batch)
    people = list(learners(batch))
    issued = _issued([u.pk for u in people])
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["name", "email", *[c.header for c in cols]])
    for user in people:
        if user.pk in issued:
            continue
        email = "" if is_placeholder_email(user.email) else user.email
        writer.writerow([user.profile.certificate_name, email, *[""] * len(cols)])
    return buffer.getvalue()


# --- reading and checking the upload --------------------------------------------------------------


def _key(text: str) -> str:
    return " ".join((text or "").casefold().split())


@dataclass
class Row:
    line: int
    name: str
    email: str = ""
    user_id: int | None = None
    candidates: list = field(default_factory=list)  # [user_id] when the name is ambiguous
    marks: dict = field(default_factory=dict)  # {column key: "32.5"}
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    skip: str = ""  # a reason the whole row is skipped

    @property
    def needs_pick(self) -> bool:
        return self.user_id is None and not self.skip

    def as_dict(self) -> dict:
        return {"line": self.line, "name": self.name, "user_id": self.user_id, "marks": self.marks}


def _mark(raw: str, column: Column):
    """(Decimal, None) or (None, problem)."""
    try:
        value = Decimal(raw.replace(",", "."))
    except InvalidOperation:
        return None, _("“%(value)s” is not a number.") % {"value": raw}
    if not value.is_finite() or value < 0 or value > column.max:
        return None, _("%(value)s is outside 0 to %(max)s.") % {
            "value": raw,
            "max": _plain(column.max),
        }
    if value != value.quantize(Decimal("0.1")):
        return None, _("%(value)s: use at most one decimal place.") % {"value": raw}
    return value, None


def parse_csv(data: bytes, batch) -> tuple[list[Column], list[Row]]:
    if len(data) > MAX_BYTES:
        raise CsvError(
            _("The file is too large. Split it into files of up to %(n)s rows.") % {"n": MAX_ROWS}
        )
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise CsvError(_("Save the file as CSV UTF-8 and upload it again.")) from exc
    reader = csv.reader(io.StringIO(text))
    headers = next(reader, None) or []
    known = {c.key: c for c in columns(batch)}
    by_index, name_at, email_at = {}, None, None
    for i, header in enumerate(headers):
        cleaned = (header or "").strip()
        found = KEY.search(cleaned)
        if found and found.group(1) in known:
            by_index[i] = known[found.group(1)]
        elif cleaned.lower() == "name":
            name_at = i
        elif cleaned.lower() == "email":
            email_at = i
    if name_at is None or not by_index:
        raise CsvError(
            _("Use the template for this batch: it needs a “name” column and the test columns.")
        )
    rows = []
    for number, values in enumerate(reader, start=2):
        if not any((v or "").strip() for v in values):
            continue

        def cell(i, values=values):
            return (values[i] if i is not None and i < len(values) else "").strip()

        row = Row(line=number, name=" ".join(cell(name_at).split()), email=cell(email_at).lower())
        for i, column in by_index.items():
            raw = cell(i)
            if not raw:
                continue
            value, problem = _mark(raw, column)
            if problem:
                row.errors.append(f"{column.label}: {problem}")
            else:
                row.marks[column.key] = str(value)
        rows.append(row)
        if len(rows) > MAX_ROWS:
            raise CsvError(
                _("Up to %(n)s rows per file. Split the list and upload it in parts.")
                % {"n": MAX_ROWS}
            )
    if not rows:
        raise CsvError(_("The file has no learners in it."))
    _match(rows, batch)
    return list(by_index.values()), rows


def _match(rows: list[Row], batch) -> None:
    people = list(learners(batch))
    by_email = {u.email.lower(): u.pk for u in people}
    by_name: dict[str, list[int]] = {}
    for u in people:
        by_name.setdefault(_key(u.profile.certificate_name), []).append(u.pk)
    for row in rows:
        if row.email and row.email in by_email:
            row.user_id = by_email[row.email]
        else:
            found = by_name.get(_key(row.name), [])
            if len(found) == 1:
                row.user_id = found[0]
            elif found:
                row.candidates = found
                row.warnings.append(_("More than one learner has this name: pick one."))
            else:
                row.warnings.append(_("No learner in this batch has this name: pick one or skip."))
        if not row.marks:
            row.skip = _("No marks in this row.")
    check_learners(rows, batch)


def check_learners(rows: list[Row], batch) -> None:
    """Row-level problems once the learner is known (also run after the picks on confirm)."""
    ids = [r.user_id for r in rows if r.user_id]
    issued = _issued(ids)
    results = compute_results(ids) if ids else {}
    pretest_done = {uid for uid, r in results.items() if r.pretest_done}
    seen: dict[int, int] = {}
    for row in rows:
        if not row.user_id or row.skip:
            continue
        if row.user_id in seen:
            row.skip = _("Same learner as line %(line)s.") % {"line": seen[row.user_id]}
            continue
        seen[row.user_id] = row.line
        if row.user_id in issued:
            row.skip = _("Certificate already issued: nothing is changed.")
            continue
        if PRETEST in row.marks and row.user_id in pretest_done:
            del row.marks[PRETEST]
            row.warnings.append(_("Pre-test already done: its mark is not used."))
        if not results[row.user_id].email_verified:
            row.warnings.append(
                _("Email not verified: no certificate until it is. Fix it on the learner's page.")
            )
        if not row.marks:
            row.skip = _("No marks left to add.")


# --- spreading a mark over the questions ----------------------------------------------------------


def distribute(points: list[Decimal], earned: Decimal, rng) -> list[Decimal]:
    """Item scores (0..1) with sum(score × points) == earned: full marks on items in a random order
    while they fit, the rest as part credit on one item, zero on the others."""
    scores = [Decimal(0)] * len(points)
    remaining = Decimal(earned)
    order = list(range(len(points)))
    rng.shuffle(order)
    for i in order:
        if points[i] > 0 and remaining >= points[i]:
            scores[i] = Decimal(1)
            remaining -= points[i]
    if remaining > 0:
        empty = [i for i in order if scores[i] == 0 and points[i] > 0]
        exact = [
            i for i in empty if (remaining / points[i]).quantize(TWENTY) * points[i] == remaining
        ]
        chosen = (exact or empty or [None])[0]
        if chosen is not None:
            scores[chosen] = min((remaining / points[chosen]).quantize(TWENTY), Decimal(1))
    return scores


# --- creating the attempts ------------------------------------------------------------------------


def _part_versions(part, rng, cache):
    from .rules import live_questions
    from .services import _latest_versions

    if part.pk not in cache:
        cache[part.pk] = _latest_versions(live_questions(part))
    versions = list(cache[part.pk])
    if part.selection == "all":
        return versions
    if part.selection == "all_shuffled":
        rng.shuffle(versions)
        return versions
    return rng.sample(versions, min(part.draw_n or len(versions), len(versions)))


@dataclass
class ApplyResult:
    upload: MarksUpload | None = None
    learners: int = 0
    attempts: int = 0
    skipped: list = field(default_factory=list)  # (name, reason)


def _skip(result, name, column_label, reason):
    result.skipped.append((name, f"{column_label}: {reason}" if column_label else reason))


def apply_marks(batch, rows: list[dict], cols: list[Column], actor, *, file_name="", request=None):
    """Create the attempts for checked rows ({line, name, user_id, marks}). One transaction."""
    from . import examsets, programme

    result = ApplyResult()
    by_key = {c.key: c for c in cols}
    enrolled = set(Enrolment.objects.filter(batch=batch).values_list("user_id", flat=True))
    cache: dict = {}
    with transaction.atomic():
        upload = MarksUpload.objects.create(
            batch=batch, uploaded_by=actor, file_name=file_name[:200]
        )
        rows = sorted(rows, key=lambda r: r["user_id"] or 0)  # lock users in one order
        for row in rows:
            uid = row.get("user_id")
            if not uid or uid not in enrolled:
                continue
            user = User.objects.select_for_update().get(pk=uid)
            if _issued([uid]):
                _skip(result, row["name"], "", _("Certificate already issued: nothing is changed."))
                continue
            made = 0
            for key, raw in row["marks"].items():
                column = by_key.get(key)
                if column is None:
                    continue
                rng = random.Random(f"{uid}:{key}")  # noqa: S311 - a repeatable spread, not a secret
                if column.part is not None:
                    versions = _part_versions(column.part, rng, cache)
                    target = {"part": column.part}
                else:
                    kind = (
                        ProgrammeAssessmentKind.FINAL
                        if key == FINAL
                        else ProgrammeAssessmentKind.PRETEST
                    )
                    assessment = programme.get_assessment(kind)
                    target = {"programme_assessment": assessment}
                    if (
                        kind == ProgrammeAssessmentKind.PRETEST
                        and Attempt.objects.filter(
                            user=user, programme_assessment=assessment, status__in=SUBMITTED
                        ).exists()
                    ):
                        _skip(result, row["name"], column.label, _("already done."))
                        continue
                    try:
                        choice = examsets.freeze(user)
                        versions = programme.draw_programme(choice, kind, rng)
                    except (LookupError, programme.PartNotAvailable) as exc:
                        _skip(result, row["name"], column.label, str(exc))
                        continue
                if not versions:
                    _skip(result, row["name"], column.label, _("this test has no questions yet."))
                    continue
                if _create(user, target, versions, Decimal(raw), column.max, rng, upload):
                    made += 1
                else:
                    _skip(result, row["name"], column.label, _("this mark was already uploaded."))
            if made:
                result.learners += 1
                result.attempts += made
        upload.learners, upload.attempts = result.learners, result.attempts
        upload.save(update_fields=["learners", "attempts"])
        audit(
            "marks.uploaded",
            actor=actor,
            target=batch,
            request=request,
            upload=upload.pk,
            learners=result.learners,
            attempts=result.attempts,
            skipped=len(result.skipped),
        )
    result.upload = upload
    return result


def _create(user, target, versions, mark, maximum, rng, upload) -> bool:
    points = [Decimal(v.question.points) for v in versions]
    total = sum(points, Decimal(0))
    earned = mark * total / maximum
    score = percent(earned, total)
    mine = Attempt.objects.filter(user=user, **target)
    if mine.filter(source=AttemptSource.UPLOAD, score=score).exists():
        return False
    scores = distribute(points, earned, rng)
    from django.utils import timezone

    now = timezone.now()
    number = (mine.aggregate(n=Max("number"))["n"] or 0) + 1
    attempt = Attempt.objects.create(
        user=user, number=number, status=AttemptStatus.SUBMITTED, submitted_at=now, score=score,
        all_answered=True, gate_breached=False, counted=True, source=AttemptSource.UPLOAD,
        marks_upload=upload, **target,
    )  # fmt: skip
    AttemptItem.objects.bulk_create(
        AttemptItem(
            attempt=attempt, position=position, question_version=version, points=p,
            format=version.question.format, score=s,
            option_map=formats.make_map(version.question.format, version.body),
        )
        for position, (version, p, s) in enumerate(zip(versions, points, scores, strict=True), 1)
    )  # fmt: skip
    return True


# --- certificates afterwards, in rounds -----------------------------------------------------------


def waiting(upload, skip=()) -> list[int]:
    """Learners of this upload who are now eligible and have no certificate, when their batch
    issues automatically (as after an online submit). Others wait for the mentor's approval."""
    if not upload.batch.auto_issue:
        return []
    ids = sorted(set(upload.attempts_made.values_list("user_id", flat=True)) - set(skip))
    results = compute_results(ids) if ids else {}
    return [uid for uid in ids if results[uid].eligible]


@dataclass
class RoundResult:
    issued: int = 0
    failed: list = field(default_factory=list)  # (user_id, name, reason)
    left: int = 0


def issue_round(upload, skip=(), request=None) -> RoundResult:
    from apps.certificates import services

    result = RoundResult()
    ready = waiting(upload, skip)
    for uid in ready[:ISSUE_ROUND]:
        user = User.objects.select_related("profile").get(pk=uid)
        try:
            services.issue(user, auto=True, request=request)
        except Exception as exc:  # noqa: BLE001 - reported per person, never silently
            reason = str(exc) or exc.__class__.__name__
            result.failed.append((uid, user.profile.certificate_name, reason))
        else:
            result.issued += 1
    result.left = len(waiting(upload, [*skip, *(f[0] for f in result.failed)]))
    return result
