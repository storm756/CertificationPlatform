"""Direct certificates: learners imported from a CSV and issued a certificate at once.

The people come from a partner's list (CyberPeace) with a name and an institution, often no email.
Each becomes a real learner account in the chosen batch:

* no password (nobody can sign in until a real email is set and they reset their password),
* a placeholder email at DIRECT_EMAIL_DOMAIN (`.invalid` can never exist, and the mail backend
  drops it), editable later on the learner's page,
* a DirectAward with a random passing overall mark, for admins only,
* a normal certificate (same numbering, code, verify page); the learner's PDF is page 1 only.

No Attempt is created, so question statistics, knowledge gain and reports are untouched.
"""

import csv
import io
import secrets
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from allauth.account.models import EmailAddress
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.utils.translation import gettext as _

from apps.accounts.models import Profile, Role, User, UserStatus, normalise_email
from apps.accounts.rules import certificate_name_problem, suggested_certificate_name
from apps.audit.services import audit
from apps.batches.models import Enrolment

from . import services
from .models import DirectAward

DIRECT_EMAIL_DOMAIN = "direct.invalid"
MAX_ROWS = 500
MAX_BYTES = 512 * 1024
REQUIRED = ["name"]
KNOWN = ["name", "institution", "email"]
# The awarded overall mark: passing, and inside grade B / A so no one is shown as borderline.
MARK_LOW, MARK_HIGH = 600, 850  # tenths of a percent: 60.0 to 85.0
# Accounts need a date of birth; these people gave none. An adult date, so no guardian step.
PLACEHOLDER_BIRTH_DATE = date(2000, 1, 1)


def is_placeholder_email(email: str) -> bool:
    return (email or "").strip().lower().endswith("@" + DIRECT_EMAIL_DOMAIN)


def placeholder_email() -> str:
    while True:
        email = f"learner-{secrets.token_hex(4)}@{DIRECT_EMAIL_DOMAIN}"
        if not User.objects.filter(email_normalized=normalise_email(email)).exists():
            return email


def random_mark() -> Decimal:
    return Decimal(secrets.SystemRandom().randint(MARK_LOW, MARK_HIGH)) / 10


@dataclass
class Row:
    line: int
    name: str
    institution: str = ""
    email: str = ""
    extra: dict = field(default_factory=dict)
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def as_dict(self) -> dict:
        return {
            "line": self.line,
            "name": self.name,
            "institution": self.institution,
            "email": self.email,
            "extra": self.extra,
        }


class CsvError(Exception):
    """The file as a whole cannot be read (shown above the form)."""


def parse_csv(data: bytes, batch) -> list[Row]:
    """Rows from an uploaded CSV, each checked. Raises CsvError for a file that cannot be used."""
    if len(data) > MAX_BYTES:
        raise CsvError(
            _("The file is too large. Split it into files of up to %(n)s rows.") % {"n": MAX_ROWS}
        )
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise CsvError(_("Save the file as CSV UTF-8 and upload it again.")) from exc
    reader = csv.DictReader(io.StringIO(text))
    headers = [(h or "").strip().lower() for h in (reader.fieldnames or [])]
    if "name" not in headers:
        raise CsvError(_("The first row must be the column names, with at least a “name” column."))
    reader.fieldnames = headers
    rows: list[Row] = []
    for number, raw in enumerate(reader, start=2):
        values = {k: (v or "").strip() for k, v in raw.items() if k}
        if not any(values.values()):
            continue
        name = " ".join(values.get("name", "").split())
        row = Row(
            line=number,
            name=name,
            institution=values.get("institution", "")[:200],
            email=values.get("email", "").lower(),
            extra={k: v for k, v in values.items() if k not in KNOWN and v},
        )
        rows.append(row)
        if len(rows) > MAX_ROWS:
            raise CsvError(
                _("Up to %(n)s people per file. Split the list and upload it in parts.")
                % {"n": MAX_ROWS}
            )
    if not rows:
        raise CsvError(_("The file has no people in it."))
    _check(rows, batch)
    return rows


def _check(rows: list[Row], batch) -> None:
    seen_names: dict[str, int] = {}
    seen_emails: set[str] = set()
    in_batch = {
        n.lower()
        for n in Enrolment.objects.filter(batch=batch).values_list(
            "user__profile__certificate_name", flat=True
        )
        if n
    }
    imported = {
        n.lower()
        for n in DirectAward.objects.filter(user__enrolment__batch=batch).values_list(
            "user__profile__certificate_name", flat=True
        )
    }
    for row in rows:
        problem = certificate_name_problem(row.name)
        if problem == "letters":
            row.errors.append(_("Type the name in English letters."))
        elif problem == "capital":
            row.errors.append(
                _("Start the name with a capital letter, for example: %(name)s")
                % {"name": suggested_certificate_name(row.name)}
            )
        if row.email:
            try:
                validate_email(row.email)
            except ValidationError:
                row.errors.append(_("This email address is not valid."))
            else:
                key = normalise_email(row.email)
                if key in seen_emails:
                    row.errors.append(_("This email is twice in the file."))
                elif User.objects.filter(email_normalized=key).exists():
                    row.errors.append(_("An account with this email already exists."))
                seen_emails.add(key)
        lowered = row.name.lower()
        if lowered in seen_names:
            row.warnings.append(
                _("Same name as line %(line)s: both get a certificate.")
                % {"line": seen_names[lowered]}
            )
        else:
            seen_names[lowered] = row.line
        if lowered in imported:
            row.errors.append(_("Already imported into this batch: skipped, so nobody gets two."))
        elif lowered in in_batch:
            row.warnings.append(_("Someone with this name is already in the batch."))


# Each certificate is rendered twice (full and page 1), about a second each, so a page request
# issues a few at a time and the page carries on by itself: never near the server's 30 s limit.
ISSUE_ROUND = 6


def import_people(batch, rows: list[dict], actor, request=None) -> int:
    """Create every person (fast, one transaction); their certificates are issued afterwards by
    issue_waiting, in rounds."""
    with transaction.atomic():
        for data in rows:
            _create(batch, data, actor)
    audit("certificate.direct_import", actor=actor, target=batch, request=request, people=len(rows))  # fmt: skip
    return len(rows)


def waiting(batch):
    """Imported people in the batch who have no certificate yet (a revoked one is not waiting)."""
    return (
        DirectAward.objects.filter(user__enrolment__batch=batch, user__certificates__isnull=True)
        .select_related("user")
        .order_by("pk")
    )


@dataclass
class RoundResult:
    issued: int = 0
    failed: list = field(default_factory=list)  # (name, reason)
    left: int = 0


def issue_waiting(batch, actor, request=None, limit: int | None = None) -> RoundResult:
    result = RoundResult()
    for award in list(waiting(batch)[: limit or ISSUE_ROUND]):
        try:
            services.issue(award.user, actor=actor, request=request)
        except Exception as exc:  # noqa: BLE001 - reported per person, never silently
            result.failed.append((award.user.profile.certificate_name, str(exc) or exc.__class__.__name__))  # fmt: skip
        else:
            result.issued += 1
    result.left = waiting(batch).count()
    return result


def _create(batch, data: dict, actor) -> User:
    email = data.get("email") or placeholder_email()
    user = User.objects.create_user(email, None, role=Role.LEARNER, status=UserStatus.ACTIVE)
    Profile.objects.create(
        user=user,
        certificate_name=data["name"],
        date_of_birth=PLACEHOLDER_BIRTH_DATE,
    )
    Enrolment.objects.create(user=user, batch=batch)
    EmailAddress.objects.create(user=user, email=email, primary=True, verified=False)
    DirectAward.objects.create(
        user=user,
        institution=data.get("institution", ""),
        overall=random_mark(),
        extra=data.get("extra") or {},
        imported_by=actor,
    )
    return user


def change_email(user, new_email: str, actor, request=None) -> None:
    """Replace a direct learner's email (placeholder or not). The new address is unverified."""
    new_email = new_email.strip().lower()
    validate_email(new_email)
    key = normalise_email(new_email)
    if User.objects.filter(email_normalized=key).exclude(pk=user.pk).exists():
        raise ValidationError(_("An account with this email already exists."))
    old = user.email
    with transaction.atomic():
        user.email = new_email
        user.save()
        EmailAddress.objects.filter(user=user).delete()
        EmailAddress.objects.create(user=user, email=new_email, primary=True, verified=False)
    audit(
        "learner.email_changed",
        actor=actor,
        target=user,
        request=request,
        was_placeholder=is_placeholder_email(old),
    )
