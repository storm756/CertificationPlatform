"""Citizen help desk (objective 5.4). Invented people and numbers only."""

from datetime import timedelta

import pytest
from allauth.mfa.models import Authenticator
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.urls import reverse
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.certificates.models import Certificate
from apps.core.redact import redact as redact_log
from apps.helpdesk import rules, services
from apps.helpdesk.admin import MemberForm
from apps.helpdesk.forms import form_started_stamp
from apps.helpdesk.models import (
    Case,
    CaseFeedback,
    District,
    HelpdeskMember,
    IncidentType,
    MemberKind,
    Severity,
    Status,
    WhenHappened,
)
from apps.helpdesk.privacy import NUMBER_MASK, SECRET_MASK, clean_reference, redact

pytestmark = pytest.mark.django_db


@pytest.fixture
def mumbai():
    return District.objects.get(slug="mumbai")


@pytest.fixture
def thane():
    return District.objects.get(slug="thane")


def make_case(district, **extra):
    data = {
        "first_name": "Asha",
        "phone": "9800000001",
        "phone_consent": True,
        "description": "Lost money",
        "district": district,
        "incident_type": IncidentType.UPI_FRAUD,
        "money_lost": True,
        "happened": WhenHappened.LT_1H,
    }
    data.update(extra)
    return services.create_case(**data)


@pytest.fixture
def desk_user(make_user):
    def make(kind=MemberKind.RESPONDER, districts=(), totp=True):
        user = make_user()
        member = HelpdeskMember.objects.create(user=user, kind=kind)
        member.districts.set(districts)
        if totp:
            Authenticator.objects.create(user=user, type=Authenticator.Type.TOTP, data={"s": "x"})
        return user

    return make


# --- rules ----------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "kind, lost, when, expected",
    [
        (IncidentType.UPI_FRAUD, True, WhenHappened.LT_1H, Severity.RED),
        (IncidentType.BANK_CARD_FRAUD, True, WhenHappened.H1_6, Severity.RED),
        (IncidentType.UPI_FRAUD, True, WhenHappened.D1_7, Severity.AMBER),
        (IncidentType.SEXTORTION, False, WhenHappened.OLDER, Severity.AMBER),
        (IncidentType.THREAT_BLACKMAIL, False, WhenHappened.LT_1H, Severity.AMBER),
        (IncidentType.ACCOUNT_HACKED, False, WhenHappened.H6_24, Severity.YELLOW),
        (IncidentType.ATTEMPT_ONLY, False, WhenHappened.LT_1H, Severity.GREEN),
        (IncidentType.UPI_FRAUD, False, WhenHappened.LT_1H, Severity.GREEN),
    ],
)
def test_severity(kind, lost, when, expected):
    assert rules.severity_for(kind, lost, when) == expected


def test_sla_and_overdue(mumbai):
    case, _ = make_case(mumbai)
    assert case.severity == Severity.RED
    assert case.first_contact_due - case.created_at <= timedelta(hours=1, seconds=1)
    later = timezone.now() + timedelta(hours=2)
    assert rules.is_overdue(case, later)
    case.first_contact_at = timezone.now()
    assert not rules.is_overdue(case, later)  # bug 7: not overdue once contacted


def test_case_numbers_are_random_and_token_is_hashed(mumbai):
    a, token = make_case(mumbai)
    b, _ = make_case(mumbai)
    assert a.number != b.number and a.number.startswith("HD-")
    assert token not in a.track_token_hash and services.find_by_token(token) == a


# --- privacy --------------------------------------------------------------------------------------


def test_redact_digit_runs_and_secrets():
    text = "OTP is 482913, card 4111 1111 1111 1111, acct 123456789012, pin: 4321, Rs 18,000"
    out = redact(text)
    for secret in ("482913", "4111", "123456789012", "4321"):
        assert secret not in out
    assert NUMBER_MASK in out and SECRET_MASK in out and "18,000" in out


def test_references_keep_ncrp_numbers_but_refuse_cards_and_aadhaar():
    assert clean_reference("31412230012345") == "31412230012345"  # 14-digit NCRP style
    from django.core.exceptions import ValidationError

    with pytest.raises(ValidationError):
        clean_reference("4111 1111 1111 1111")  # Luhn-valid card
    with pytest.raises(ValidationError):
        clean_reference("234123412346")  # Verhoeff-valid Aadhaar shape


def test_wipe_after_90_days_keeps_stats(mumbai, desk_user):
    case, _ = make_case(mumbai, description="call me")
    user = desk_user(districts=[mumbai])
    services.claim(case, user)
    case.refresh_from_db()
    services.add_note(case, user, "spoke to Asha")
    services.add_reference(case, user, "ncrp", "31412230012345")
    services.move(case, user, Status.IN_PROGRESS)
    services.move(case, user, Status.CLOSED)
    services.leave_feedback(case, 5, "yes", "thanks Ravi")
    assert services.wipe_closed_cases() == 0  # not yet 90 days
    assert services.wipe_closed_cases(now=timezone.now() + timedelta(days=91)) == 1
    case.refresh_from_db()
    assert (case.first_name, case.phone, case.description) == ("", "", "")
    assert not case.events.exclude(text="").exists()
    assert not case.references.exclude(value="").exists()
    assert CaseFeedback.objects.get(case=case).comment == ""
    assert case.severity == Severity.RED and case.incident_type == IncidentType.UPI_FRAUD
    assert services.wipe_closed_cases(now=timezone.now() + timedelta(days=92)) == 0  # bug 5


def test_reopen_clears_closed_at_so_open_case_is_not_wiped(mumbai, desk_user):
    case, _ = make_case(mumbai)
    user = desk_user(districts=[mumbai])
    services.claim(case, user)
    case.refresh_from_db()
    services.move(case, user, Status.CLOSED)
    services.move(case, user, Status.REOPENED)
    assert case.closed_at is None
    assert services.wipe_closed_cases(now=timezone.now() + timedelta(days=200)) == 0


# --- public flow ----------------------------------------------------------------------------------


def _post_form(client, **extra):
    data = {
        "first_name": "Asha",
        "district": District.objects.get(slug="mumbai").pk,
        "incident_type": IncidentType.UPI_FRAUD,
        "money_lost": "yes",
        "happened": WhenHappened.LT_1H,
        "description": "Paid 5000, my OTP 123456",
        "language": "en",
        "phone_consent": "on",
        "phone": "+91 98000 00001",
        "website": "",
        "started": extra.pop("started", None) or _old_stamp(),
    }
    data.update(extra)
    return client.post(reverse("helpdesk:request_form"), data)


def _old_stamp():
    from django.core import signing

    return signing.dumps(timezone.now().timestamp() - 60, salt="helpdesk.form-started")


def _consent(client, incident=""):
    return client.post(reverse("helpdesk:request"), {"agree": "yes", "incident": incident})


def test_full_public_flow(client):
    assert client.get(reverse("helpdesk:request") + "?incident=sextortion").status_code == 200
    assert client.get(reverse("helpdesk:request_form")).status_code == 302  # consent first
    response = _consent(client, "upi_fraud")
    assert response.url.endswith("?incident=upi_fraud")
    assert client.get(response.url).status_code == 200
    response = _post_form(client)
    assert response.status_code == 302, response.content
    done = client.get(response.url)
    case = Case.objects.get()
    assert case.number in done.content.decode()
    assert case.severity == Severity.RED and case.phone == "9800000001"
    assert "123456" not in case.description
    assert client.get(response.url).status_code == 302  # the link is shown only once
    # track by number + last 4 digits
    r = client.post(reverse("helpdesk:track"), {"number": case.number.lower(), "digits": "0001"})
    assert r.status_code == 302
    assert case.number in client.get(r.url).content.decode()
    wrong = client.post(reverse("helpdesk:track"), {"number": case.number, "digits": "9999"})
    assert b"could not find" in wrong.content
    assert AuditEvent.objects.filter(action="helpdesk.track.view").exists()


def test_unknown_incident_slug_is_ignored(client):
    assert client.get(reverse("helpdesk:request") + "?incident=<script>").status_code == 200


def test_phone_not_kept_without_consent(client):
    _consent(client)
    _post_form(client, phone_consent="")
    assert Case.objects.get().phone == ""


def test_honeypot_and_time_trap(client):
    _consent(client)
    assert _post_form(client, website="http://spam").status_code == 200
    assert _post_form(client, started=form_started_stamp()).status_code == 200  # too fast
    assert not Case.objects.exists()


def test_uploads_are_refused(client):
    _consent(client)
    data = {"started": _old_stamp(), "photo": SimpleUploadedFile("x.jpg", b"\xff\xd8")}
    response = client.post(reverse("helpdesk:request_form"), data)
    assert response.status_code == 400 and not Case.objects.exists()


def test_request_rate_limit(client, settings):
    settings.HELPDESK_REQUEST_RATE = "2/h"
    _consent(client)
    for _ in range(2):
        _consent(client)
        _post_form(client)
    _consent(client)
    assert _post_form(client).status_code == 429


def test_feedback_on_closed_case_via_link(client, mumbai, desk_user):
    case, token = make_case(mumbai)
    case.status, case.closed_at = Status.CLOSED, timezone.now()
    case.save()
    url = reverse("helpdesk:track_link", args=[token])
    assert b"How did we do" in client.get(url).content
    client.post(url, {"rating": "4", "resolved": "partly", "comment": "pin 9999"})
    feedback = CaseFeedback.objects.get(case=case)
    assert feedback.rating == 4 and "9999" not in feedback.comment


def test_tracking_link_token_is_masked_in_logs():
    assert redact_log("GET /help/track/abcDEF123/ 200") == "GET /help/track/***/ 200"
    assert redact_log("GET /help/track/case/ 200") == "GET /help/track/case/ 200"


# --- desk -----------------------------------------------------------------------------------------


def test_non_members_get_403(client, make_user):
    client.force_login(make_user())
    assert client.get(reverse("helpdesk:desk")).status_code == 403


def test_member_without_totp_is_sent_to_set_it_up(client, desk_user, mumbai):
    client.force_login(desk_user(districts=[mumbai], totp=False))
    assert client.get(reverse("helpdesk:desk")).status_code == 302


def test_responder_sees_only_own_districts(client, desk_user, mumbai, thane):
    mine, _ = make_case(mumbai)
    other, _ = make_case(thane)
    client.force_login(desk_user(districts=[mumbai]))
    page = client.get(reverse("helpdesk:desk")).content.decode()
    assert mine.number in page and other.number not in page
    assert client.get(reverse("helpdesk:desk_case", args=[other.number])).status_code == 403
    assert AuditEvent.objects.filter(action="access.denied", target_id=str(other.pk)).exists()


def test_personal_details_only_after_claim(client, desk_user, mumbai):
    case, _ = make_case(mumbai)
    user = desk_user(districts=[mumbai])
    client.force_login(user)
    url = reverse("helpdesk:desk_case", args=[case.number])
    assert "9800000001" not in client.get(url).content.decode()
    client.post(url, {"action": "claim"})
    case.refresh_from_db()
    assert case.assigned_to == user and case.status == Status.CLAIMED
    assert "9800000001" in client.get(url).content.decode()
    assert AuditEvent.objects.filter(action="helpdesk.case.view", target_id=str(case.pk)).exists()


def test_second_responder_cannot_claim_or_see_claimed_case(client, desk_user, mumbai):
    case, _ = make_case(mumbai)
    services.claim(case, desk_user(districts=[mumbai]))
    client.force_login(desk_user(districts=[mumbai]))
    url = reverse("helpdesk:desk_case", args=[case.number])
    assert client.get(url).status_code == 403
    assert client.post(url, {"action": "claim"}).status_code == 403


def test_working_a_case(client, desk_user, mumbai):
    case, _ = make_case(mumbai)
    user = desk_user(districts=[mumbai])
    services.claim(case, user)
    client.force_login(user)
    url = reverse("helpdesk:desk_case", args=[case.number])
    client.post(url, {"action": "tick", "step": "call_1930"})
    client.post(url, {"action": "tick", "step": "not-a-step"})
    client.post(url, {"action": "move", "to_status": Status.IN_PROGRESS})
    client.post(url, {"action": "reference", "kind": "1930", "value": "ACK-2026-1234"})
    client.post(url, {"action": "reference", "kind": "bank", "value": "4111111111111111"})
    client.post(url, {"action": "note", "text": "his OTP was 112233"})
    client.post(url, {"action": "move", "to_status": Status.NEW})  # not allowed
    case.refresh_from_db()
    assert case.status == Status.IN_PROGRESS and case.first_contact_at is not None
    assert list(case.ticks.values_list("step", flat=True)) == ["call_1930"]
    assert list(case.references.values_list("value", flat=True)) == ["ACK-2026-1234"]
    assert "112233" not in case.events.get(kind="note").text


def test_coordinator_sees_all_and_reassigns(client, desk_user, mumbai, thane):
    case, _ = make_case(thane)
    case.first_contact_due = timezone.now() - timedelta(minutes=5)
    case.save()
    responder = desk_user(districts=[thane])
    coord = desk_user(kind=MemberKind.COORDINATOR)
    client.force_login(coord)
    page = client.get(reverse("helpdesk:desk_coordinator")).content.decode()
    assert case.number in page and "Overdue" in page
    client.post(
        reverse("helpdesk:desk_case", args=[case.number]),
        {"action": "reassign", "responder": responder.pk},
    )
    case.refresh_from_db()
    assert case.assigned_to == responder and case.status == Status.CLAIMED


def test_responder_cannot_open_coordinator_view(client, desk_user, mumbai):
    client.force_login(desk_user(districts=[mumbai]))
    assert client.get(reverse("helpdesk:desk_coordinator")).status_code == 403


def test_responder_needs_a_certificate(make_user):
    user = make_user()
    form = MemberForm(data={"user": user.pk, "kind": MemberKind.RESPONDER, "active": True})
    assert not form.is_valid()
    Certificate.objects.create(
        user=user, serial=99001, certificate_no="T-1", verify_code="HDTEST0001",
        snapshot={}, issued_at=timezone.now(),
    )  # fmt: skip
    form = MemberForm(data={"user": user.pk, "kind": MemberKind.RESPONDER, "active": True})
    assert form.is_valid(), form.errors


# --- drill seed -----------------------------------------------------------------------------------


def test_drill_seed_refuses_when_not_allowed(settings):
    settings.HELPDESK_DRILLS_ALLOWED = False
    with pytest.raises(CommandError):
        call_command("helpdesk_drill_seed", "--pack", "upi")
    assert not Case.objects.exists()


def test_drill_seed_and_clear(settings):
    settings.HELPDESK_DRILLS_ALLOWED = True
    call_command("helpdesk_drill_seed", "--pack", "upi")
    assert Case.objects.filter(is_drill=True).count() == 4
    assert Case.objects.filter(severity=Severity.RED).count() == 2
    call_command("helpdesk_drill_seed", "--clear")
    assert not Case.objects.exists()


def test_prod_settings_do_not_allow_drills():
    from pathlib import Path

    prod = (Path(__file__).parent.parent / "config/settings/prod.py").read_text()
    assert "HELPDESK_DRILLS_ALLOWED" not in prod
