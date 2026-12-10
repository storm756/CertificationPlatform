"""Direct certificates (D38): CSV import, page-1 PDFs, downloads, placeholder emails."""

import io
import zipfile
from decimal import Decimal

import pytest
from django.core import mail
from django.core.mail import EmailMessage
from django.urls import reverse
from pypdf import PdfReader

from apps.accounts.models import Role, User
from apps.assessments.models import Attempt
from apps.certificates import direct, services
from apps.certificates.models import Certificate, DirectAward
from apps.core.mail import keep_deliverable
from apps.mentors import dashboard

pytestmark = pytest.mark.django_db

CSV = (
    b"Name,Institution,Email,Roll\r\n"
    b"Asha Patel,SAKEC,,R1\r\n"
    b"Ravi Kumar,CyberPeace,ravi@example.com,\r\n"
    b"khushi,SAKEC,,\r\n"
    b"Ravi Kumar,Other,,\r\n"
)


def pages(data: bytes) -> list[str]:
    return [p.extract_text() for p in PdfReader(io.BytesIO(data)).pages]


@pytest.fixture
def batch(make_batch, mentor):
    return make_batch(mentor=mentor, name="CyberPeace Mumbai")


def _issue_all(mentor_client, batch, data=CSV):
    upload = io.BytesIO(data)
    upload.name = "people.csv"
    mentor_client.post(reverse("mentor_direct", args=[batch.pk]), {"file": upload})
    return mentor_client.post(reverse("mentor_direct_issue", args=[batch.pk]))


# --- the CSV ---------------------------------------------------------------------------------


def test_the_csv_is_checked_row_by_row(batch):
    rows = direct.parse_csv(CSV, batch)
    assert [r.name for r in rows] == ["Asha Patel", "Ravi Kumar", "khushi", "Ravi Kumar"]
    assert rows[0].ok and rows[0].extra == {"roll": "R1"} and rows[0].institution == "SAKEC"
    assert not rows[2].ok  # no capital
    assert rows[3].ok and rows[3].warnings  # same name twice: allowed, flagged


@pytest.mark.parametrize(
    "data",
    [b"", b"institution\r\nSAKEC\r\n", b"name\r\n", "name\r\n\xe9".encode("latin-1")],
)
def test_an_unusable_file_is_refused(batch, data):
    with pytest.raises(direct.CsvError):
        direct.parse_csv(data, batch)


def test_an_email_already_in_use_is_refused(batch, make_user):
    make_user(email="taken@example.com")
    rows = direct.parse_csv(b"name,email\r\nAsha Patel,taken@example.com\r\n", batch)
    assert not rows[0].ok


# --- import and issue ------------------------------------------------------------------------


def test_upload_preview_then_issue_creates_learners_and_certificates(mentor_client, batch):
    upload = io.BytesIO(CSV)
    upload.name = "people.csv"
    page = mentor_client.post(reverse("mentor_direct", args=[batch.pk]), {"file": upload})
    assert page.status_code == 200 and "khushi" in page.content.decode()
    assert not User.objects.filter(role=Role.LEARNER).exists()  # nothing saved by the preview

    mentor_client.post(reverse("mentor_direct_issue", args=[batch.pk]))

    awards = DirectAward.objects.select_related("user__profile")
    assert sorted(a.user.profile.certificate_name for a in awards) == ["Asha Patel", "Ravi Kumar", "Ravi Kumar"]  # fmt: skip
    for award in awards:
        assert Decimal("60") <= award.overall <= Decimal("85")
        assert award.user.enrolment.batch == batch
        assert not award.user.has_usable_password()
        cert = Certificate.objects.get(user=award.user)
        assert cert.snapshot["direct"] is True and cert.snapshot["grade"] in ("A", "B")
        assert cert.certificate_no.startswith("CCFR-")
    emails = sorted(a.user.email for a in awards)
    assert "ravi@example.com" in emails
    assert sum(direct.is_placeholder_email(e) for e in emails) == 2
    assert not Attempt.objects.exists()  # no invented attempts: statistics stay clean
    assert mail.outbox == []  # nobody is emailed


def test_the_learners_pdf_is_page_one_only_and_the_full_one_is_kept(mentor_client, batch):
    _issue_all(mentor_client, batch)
    cert = Certificate.objects.filter(snapshot__direct=True).first()
    one = services.checked_pdf(cert)
    both = services.checked_pdf(cert, pages="all")
    assert len(pages(one)) == 1 and "overleaf" not in pages(one)[0]
    assert len(pages(both)) == 2


def test_verify_page_works_like_any_certificate(client, mentor_client, batch):
    _issue_all(mentor_client, batch)
    cert = Certificate.objects.filter(snapshot__direct=True).first()
    html = client.get(reverse("verify_code", args=[cert.verify_code])).content.decode()
    assert cert.user.profile.certificate_name in html


def test_the_issue_step_needs_a_fresh_preview(mentor_client, batch):
    response = mentor_client.post(reverse("mentor_direct_issue", args=[batch.pk]))
    assert response.status_code == 302 and not Certificate.objects.exists()


# --- downloads -------------------------------------------------------------------------------


def test_zip_has_everyones_page_one(mentor_client, batch):
    _issue_all(mentor_client, batch)
    response = mentor_client.get(reverse("mentor_direct_zip", args=[batch.pk]))
    archive = zipfile.ZipFile(io.BytesIO(response.content))
    assert len(archive.namelist()) == 3
    for name in archive.namelist():
        assert len(pages(archive.read(name))) == 1


def test_both_pages_only_when_turned_on(settings, mentor_client, batch):
    _issue_all(mentor_client, batch)
    cert = Certificate.objects.filter(snapshot__direct=True).first()
    url = reverse("mentor_direct_download", args=[cert.pk]) + "?pages=all"
    assert len(pages(mentor_client.get(url).content)) == 1
    settings.DIRECT_CERTIFICATE_FULL_DOWNLOAD = True
    assert len(pages(mentor_client.get(url).content)) == 2


def test_another_mentor_cannot_see_or_download(client, make_user, mentor_client, batch):
    _issue_all(mentor_client, batch)
    cert = Certificate.objects.filter(snapshot__direct=True).first()
    from allauth.mfa.models import Authenticator

    other = make_user(role=Role.MENTOR)
    Authenticator.objects.create(user=other, type=Authenticator.Type.TOTP, data={"secret": "x"})
    client.force_login(other)
    assert client.get(reverse("mentor_direct", args=[batch.pk])).status_code in (403, 404)
    assert client.get(reverse("mentor_direct_download", args=[cert.pk])).status_code in (403, 404)
    assert client.get(reverse("mentor_direct_zip", args=[batch.pk])).status_code in (403, 404)


def test_a_learner_cannot_open_the_page(learner_client, batch):
    assert learner_client.get(reverse("mentor_direct", args=[batch.pk])).status_code == 403


# --- emails ----------------------------------------------------------------------------------


def test_placeholder_addresses_are_never_mailed():
    message = EmailMessage("x", "y", to=["learner-ab12@direct.invalid", "real@example.com"])
    assert keep_deliverable(message) and message.to == ["real@example.com"]
    only = EmailMessage("x", "y", to=["learner-ab12@direct.invalid"])
    assert not keep_deliverable(only)


def test_the_mentor_can_replace_the_placeholder_email(mentor_client, batch):
    _issue_all(mentor_client, batch)
    user = User.objects.filter(email__endswith="@direct.invalid").first()
    mentor_client.post(
        reverse("mentor_learner_email", args=[user.pk]), {"email": "Asha@Example.com"}
    )
    user.refresh_from_db()
    assert user.email == "asha@example.com"
    assert user.emailaddress_set.get().email == "asha@example.com"


def test_email_edit_is_only_for_imported_learners(mentor_client, make_user, batch):
    learner = make_user(batch=batch)
    response = mentor_client.post(reverse("mentor_learner_email", args=[learner.pk]), {"email": "x@example.com"})  # fmt: skip
    assert response.status_code == 403


# --- dashboards ------------------------------------------------------------------------------


def test_imported_learners_are_never_stuck(mentor_client, batch):
    _issue_all(mentor_client, batch)
    overview = dashboard.batch_overview(batch)
    assert overview["stuck"] == []
    assert all(row["status"] == "certificate issued" for row in overview["rows"])
    assert not any(cell["fail"] for row in overview["rows"] for cell in row["cells"])


# --- rounds, re-imports, page 1 wording (staging feedback) -----------------------------------


def test_a_long_list_is_issued_in_rounds_that_carry_on(monkeypatch, mentor_client, batch):
    monkeypatch.setattr(direct, "ISSUE_ROUND", 1)
    response = _issue_all(mentor_client, batch)
    assert response.url.endswith("?working=1")
    assert Certificate.objects.count() == 1 and direct.waiting(batch).count() == 2
    page = mentor_client.get(response.url).content.decode()
    assert "data-auto-submit" in page
    url = reverse("mentor_direct_continue", args=[batch.pk])
    mentor_client.post(url)
    last = mentor_client.post(url)
    assert "working" not in last.url and Certificate.objects.count() == 3


def test_the_same_people_cannot_be_imported_twice_into_a_batch(mentor_client, batch):
    _issue_all(mentor_client, batch)
    rows = direct.parse_csv(CSV, batch)
    assert not any(r.ok for r in rows if r.name in ("Asha Patel", "Ravi Kumar"))


def test_page_one_has_no_grade_line(mentor_client, batch):
    _issue_all(mentor_client, batch)
    cert = Certificate.objects.filter(snapshot__direct=True).first()
    text = pages(services.checked_pdf(cert))[0]
    assert "Grade" not in text and "Achievement Category" not in text
