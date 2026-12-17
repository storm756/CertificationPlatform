"""Uploaded paper marks (docs/plans/bulk-marks.md). Invented learners and questions only."""
# ruff: noqa: S311 - seeded generators make the tests repeatable

import csv
import io
import random
from decimal import Decimal as D

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import Role
from apps.assessments import examsets, marks_upload, programme
from apps.assessments.models import Attempt, AttemptSource, MarksUpload, ProgrammeAssessmentKind
from apps.audit.models import AuditEvent
from apps.batches.models import BatchMentor
from apps.certificates.models import Certificate
from apps.certificates.services import _unused_code
from apps.results.policy import compute_results

from .test_results import attempt, final_questions, make_exam_set, make_parts

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin_user(make_user):
    return make_user(role=Role.ADMIN)


@pytest.fixture
def world(make_question, make_batch, mentor, admin_user):
    """Two modules with two 50-mark parts each (3 questions of 1, 2 and 3 points), a released
    exam set on a mentor's batch, and three learners in it."""
    parts = make_parts([1, 2])
    for n, plist in parts.items():
        module = plist[0].module
        for i, points in enumerate((1, 2, 3)):
            make_question(50 + 10 * n + i, module=module, points=points)
    final = programme.get_assessment(ProgrammeAssessmentKind.FINAL)
    final.blueprint = {"per_module": {"1": 3, "2": 3}, "anchors": []}
    final.save()
    exam_set = make_exam_set(
        "B",
        [
            final_questions(make_question, parts[1][0].module, 3, start=1),
            final_questions(make_question, parts[2][0].module, 3, start=101),
        ],
        admin_user,
    )
    batch = make_batch(mentor=mentor, auto_issue=True)
    examsets.assign(batch, exam_set, admin_user)
    return parts, batch


def csv_for(batch, fill):
    """The batch's template, with fill(name) -> {column key: mark} written in."""
    rows = list(csv.reader(io.StringIO(marks_upload.template_csv(batch))))
    keys = [
        marks_upload.KEY.search(h).group(1) if marks_upload.KEY.search(h) else None for h in rows[0]
    ]
    for row in rows[1:]:
        values = fill(row[0]) or {}
        for i, key in enumerate(keys):
            if key in values:
                row[i] = values[key]
    buffer = io.StringIO()
    csv.writer(buffer).writerows(rows)
    return buffer.getvalue().encode()


def upload(client, batch, data):
    f = io.BytesIO(data)
    f.name = "marks.csv"
    return client.post(reverse("mentor_marks", args=[batch.pk]), {"file": f})


def passing_marks(parts):
    out = {f"p{p.pk}": "40" for plist in parts.values() for p in plist}
    out.update({"final": "5", "pretest": "1"})  # paper totals: 6 and 4 points
    return out


# --- spreading the mark -----------------------------------------------------------------------------


def test_item_scores_always_add_up_to_the_mark():
    rng = random.Random(1)
    for _ in range(500):
        points = [D(rng.choice(["1", "2", "3", "0.5", "1.25"])) for _ in range(rng.randint(1, 12))]
        total = sum(points)
        earned = (total * D(rng.randint(0, 1000)) / 1000).quantize(D("0.01"))
        scores = marks_upload.distribute(points, earned, random.Random(_))
        assert all(D(0) <= s <= 1 for s in scores)
        assert abs(sum(s * p for s, p in zip(scores, points, strict=True)) - earned) < D("1e-17")


def test_the_same_learner_and_test_get_the_same_spread():
    points = [D(1), D(2), D(3), D(1)]
    a = marks_upload.distribute(points, D("4.5"), random.Random("7:p1"))
    assert a == marks_upload.distribute(points, D("4.5"), random.Random("7:p1"))


# --- the template ------------------------------------------------------------------------------------


def test_template_has_a_row_per_learner_and_the_maximum_in_each_header(
    world, make_user, mentor_client
):
    parts, batch = world
    make_user(batch=batch)
    done = make_user(batch=batch)
    Certificate.objects.create(
        user=done, serial=999, certificate_no="X-1", verify_code=_unused_code(), snapshot={},
        pdf_path="x", pdf_sha256="0", status="issued", issued_at=timezone.now(),
    )  # fmt: skip
    response = mentor_client.get(reverse("mentor_marks_template", args=[batch.pk]))
    rows = list(csv.reader(io.StringIO(response.content.decode())))
    assert rows[0][:2] == ["name", "email"]
    assert f"M1 Part A (/50) [p{parts[1][0].pk}]" in rows[0]
    assert "Final exam (/6) [final]" in rows[0] and "Pre-test (/4) [pretest]" in rows[0]
    assert len(rows) == 3  # certified learners are listed too: their marks are recorded


# --- the whole flow ------------------------------------------------------------------------------------


def test_upload_preview_confirm_gives_normal_results_and_a_certificate(
    world, make_user, mentor_client
):
    parts, batch = world
    learner = make_user(batch=batch)
    response = upload(mentor_client, batch, csv_for(batch, lambda name: passing_marks(parts)))
    assert response.status_code == 200
    assert response.context["ready"] == 1
    response = mentor_client.post(reverse("mentor_marks_confirm", args=[batch.pk]))
    assert response.status_code == 302

    made = Attempt.objects.filter(user=learner)
    assert made.count() == 6 and all(a.source == AttemptSource.UPLOAD for a in made)
    assert all(a.counted and not a.gate_breached and a.all_answered for a in made)
    part_attempt = made.get(part=parts[1][0])
    assert part_attempt.score == D("80.0")
    earned = sum(i.score * i.points for i in part_attempt.items.all())
    assert earned == D("4.8")  # 40/50 of 6 points
    result = compute_results([learner.pk])[learner.pk]
    assert result.modules_shown == D("80.0") and result.final_shown == D("83.3")
    assert result.pretest_done
    assert Certificate.objects.filter(user=learner, status="issued").exists()
    upload_row = MarksUpload.objects.get()
    assert upload_row.uploaded_by_id and upload_row.attempts == 6
    assert AuditEvent.objects.filter(action="marks.uploaded").exists()


def test_the_learner_pages_do_not_say_the_marks_were_uploaded(
    world, make_user, mentor_client, client
):
    parts, batch = world
    batch.auto_issue = False
    batch.save()
    learner = make_user(batch=batch)
    upload(mentor_client, batch, csv_for(batch, lambda n: passing_marks(parts)))
    mentor_client.post(reverse("mentor_marks_confirm", args=[batch.pk]))
    client.force_login(learner)
    page = client.get(reverse("home")).content.decode().lower()
    assert "upload" not in page and "offline" not in page and "paper" not in page


def test_the_higher_of_online_and_uploaded_counts(world, make_user, mentor_client):
    parts, batch = world
    learner = make_user(batch=batch)
    part = parts[1][0]
    attempt(learner, part=part, score="90")
    upload(mentor_client, batch, csv_for(batch, lambda n: {f"p{part.pk}": "20"}))
    mentor_client.post(reverse("mentor_marks_confirm", args=[batch.pk]))
    assert Attempt.objects.filter(user=learner, part=part).count() == 2
    result = compute_results([learner.pk])[learner.pk]
    assert result.modules[0].parts[0].best_shown == D("90.0")


def test_marks_are_recorded_but_an_issued_certificate_is_not_changed(
    world, make_user, mentor_client
):
    parts, batch = world
    learner = make_user(batch=batch)
    data = csv_for(batch, lambda n: passing_marks(parts))
    Certificate.objects.create(
        user=learner, serial=998, certificate_no="X-2", verify_code=_unused_code(), snapshot={},
        pdf_path="x", pdf_sha256="0", status="issued", issued_at=timezone.now(),
    )  # fmt: skip
    response = upload(mentor_client, batch, data)
    assert "the certificate is not changed" in response.content.decode()
    mentor_client.post(reverse("mentor_marks_confirm", args=[batch.pk]))
    assert Attempt.objects.filter(user=learner, source="upload").exists()
    certificates = Certificate.objects.filter(user=learner)
    assert certificates.count() == 1 and certificates.get().certificate_no == "X-2"


def test_out_of_range_and_bad_marks_are_rejected_cell_by_cell(world, make_user, mentor_client):
    parts, batch = world
    learner = make_user(batch=batch)
    a, b = parts[1]
    data = csv_for(batch, lambda n: {f"p{a.pk}": "51", f"p{b.pk}": "30", "final": "abc"})
    response = upload(mentor_client, batch, data)
    body = response.content.decode()
    assert "outside 0 to 50" in body and "is not a number" in body
    mentor_client.post(reverse("mentor_marks_confirm", args=[batch.pk]))
    assert list(Attempt.objects.filter(user=learner).values_list("part_id", flat=True)) == [b.pk]


def test_ambiguous_names_are_picked_and_a_pick_outside_the_batch_is_ignored(
    world, make_user, make_batch, mentor_client
):
    parts, batch = world
    one = make_user(batch=batch)
    two = make_user(batch=batch)
    two.profile.certificate_name = one.profile.certificate_name
    two.profile.save()
    stranger = make_user(batch=make_batch())
    part = parts[1][0]
    data = (
        f"name,email,x [p{part.pk}]\r\n{one.profile.certificate_name},,30\r\nNobody Here,,30\r\n"
    ).encode()
    response = upload(mentor_client, batch, data)
    rows = response.context["preview"]
    assert all(r.needs_pick for r in rows) and set(rows[0].candidates) == {one.pk, two.pk}
    mentor_client.post(
        reverse("mentor_marks_confirm", args=[batch.pk]),
        {"pick-2": str(two.pk), "pick-3": str(stranger.pk)},
    )
    assert Attempt.objects.filter(user=two).count() == 1
    assert not Attempt.objects.filter(user__in=[one, stranger]).exists()


def test_email_column_matches_first(world, make_user, mentor_client):
    parts, batch = world
    learner = make_user(batch=batch)
    part = parts[1][0]
    data = f"name,email,x [p{part.pk}]\r\nWrong Name,{learner.email.upper()},30\r\n".encode()
    response = upload(mentor_client, batch, data)
    assert response.context["preview"][0].user_id == learner.pk


def test_uploading_the_same_file_twice_adds_nothing(world, make_user, mentor_client):
    parts, batch = world
    batch.auto_issue = False
    batch.save()
    learner = make_user(batch=batch)
    data = csv_for(batch, lambda n: passing_marks(parts))
    for _ in range(2):
        upload(mentor_client, batch, data)
        mentor_client.post(reverse("mentor_marks_confirm", args=[batch.pk]))
    assert Attempt.objects.filter(user=learner).count() == 6


def test_another_mentor_cannot_open_the_page(world, client, make_user):
    _, batch = world
    other = make_user(role=Role.MENTOR)
    from allauth.mfa.models import Authenticator

    Authenticator.objects.create(user=other, type=Authenticator.Type.TOTP, data={"secret": "x"})
    client.force_login(other)
    assert client.get(reverse("mentor_marks", args=[batch.pk])).status_code == 403
    assert client.get(reverse("mentor_marks_template", args=[batch.pk])).status_code == 403
    assert client.post(reverse("mentor_marks_confirm", args=[batch.pk])).status_code == 403


def test_uploaded_items_are_left_out_of_question_statistics(world, make_user, mentor_client):
    from apps.staff.views import item_statistics

    parts, batch = world
    make_user(batch=batch)
    upload(mentor_client, batch, csv_for(batch, lambda n: passing_marks(parts)))
    mentor_client.post(reverse("mentor_marks_confirm", args=[batch.pk]))
    stats = item_statistics()
    assert stats == []


def test_staff_can_fix_an_unverified_email_but_not_a_verified_one(world, make_user, mentor_client):
    _, batch = world
    unverified = make_user(batch=batch, verified=False)
    verified = make_user(batch=batch)
    url = reverse("mentor_learner_email", args=[unverified.pk])
    assert mentor_client.post(url, {"email": "fixed@example.com"}).status_code == 302
    unverified.refresh_from_db()
    assert unverified.email == "fixed@example.com"
    url = reverse("mentor_learner_email", args=[verified.pk])
    assert mentor_client.post(url, {"email": "x@example.com"}).status_code == 403
    assert BatchMentor.objects.exists()


def test_admin_attempt_search_by_name_works(world):
    from django.contrib.admin.sites import site

    from apps.assessments.models import Attempt

    model_admin = site._registry[Attempt]
    queryset, _ = model_admin.get_search_results(None, Attempt.objects.all(), "Asha")
    list(queryset)  # raised FieldError before: the user model has no first/last name
