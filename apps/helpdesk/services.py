"""Help-desk actions. Every change writes a CaseEvent and an audit event (IDs only)."""

import hashlib
import secrets
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.audit.services import audit

from . import rules
from .models import Case, CaseEvent, CaseFeedback, CaseReference, EventKind, Status
from .privacy import redact

CONSENT_VERSION = "2026-12-v1"
# No 0/O/1/I/L: case numbers are read out over the phone.
_ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"


def new_case_number() -> str:
    while True:
        number = "HD-" + "".join(secrets.choice(_ALPHABET) for _ in range(7))
        if not Case.objects.filter(number=number).exists():
            return number


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def find_by_token(token: str):
    return Case.objects.filter(track_token_hash=hash_token(token)).first()


def find_by_number_and_digits(number: str, digits: str):
    """Case number plus the last 4 digits of the callback phone. Constant-time compare."""
    case = Case.objects.filter(number=(number or "").strip().upper()).first()
    if case is None or not case.phone or len(digits or "") != 4:
        return None
    return case if secrets.compare_digest(case.phone[-4:], digits) else None


def phone_digits(phone: str) -> str:
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    return digits


@transaction.atomic
def create_case(*, request=None, is_drill=False, **data):
    """Returns (case, secret_token). The token is shown to the citizen once and never stored."""
    token = secrets.token_urlsafe(24)
    now = timezone.now()
    severity = rules.severity_for(data["incident_type"], data["money_lost"], data["happened"])
    case = Case.objects.create(
        number=new_case_number(),
        track_token_hash=hash_token(token),
        is_drill=is_drill,
        first_name=data["first_name"].strip(),
        phone=phone_digits(data.get("phone") or "") if data.get("phone_consent") else "",
        phone_consent=bool(data.get("phone_consent")),
        description=redact(data.get("description", "")),
        consent_version=CONSENT_VERSION,
        consented_at=data.get("consented_at") or now,
        district=data["district"],
        incident_type=data["incident_type"],
        money_lost=data["money_lost"],
        happened=data["happened"],
        language=data.get("language", "en"),
        severity=severity,
        first_contact_due=rules.first_contact_due(severity, now),
    )
    audit("helpdesk.case.create", target=case, request=request, severity=severity)
    return case, token


def _event(case, actor, kind, request=None, text="", from_status="", to_status=""):
    CaseEvent.objects.create(
        case=case,
        actor=actor,
        kind=kind,
        text=redact(text),
        from_status=from_status,
        to_status=to_status,
    )
    audit(
        f"helpdesk.case.{kind}",
        actor=actor,
        target=case,
        request=request,
        from_status=from_status,
        to_status=to_status,
    )


@transaction.atomic
def claim(case, user, request=None) -> bool:
    """A responder takes an unassigned case. Locked so two people can't claim the same one."""
    case = Case.objects.select_for_update().get(pk=case.pk)
    if case.assigned_to_id is not None or case.status not in (Status.NEW, Status.REOPENED):
        return False
    old = case.status
    case.assigned_to = user
    case.status = Status.CLAIMED
    case.claimed_at = timezone.now()
    case.save(update_fields=["assigned_to", "status", "claimed_at"])
    _event(case, user, EventKind.STATUS, request, from_status=old, to_status=Status.CLAIMED)
    return True


def move(case, user, to_status, request=None, note=""):
    old = case.status
    case.status = to_status
    fields = ["status"]
    if to_status == Status.CLOSED:
        case.closed_at = timezone.now()
        fields.append("closed_at")
    elif to_status == Status.REOPENED:
        case.closed_at = None  # or the wipe job would empty an open case
        fields.append("closed_at")
    if to_status == Status.IN_PROGRESS and case.first_contact_at is None:
        case.first_contact_at = timezone.now()
        fields.append("first_contact_at")
    case.save(update_fields=fields)
    _event(case, user, EventKind.STATUS, request, note, from_status=old, to_status=to_status)


def record_first_contact(case, user, request=None):
    if case.first_contact_at is None:
        case.first_contact_at = timezone.now()
        case.save(update_fields=["first_contact_at"])
        _event(case, user, EventKind.CONTACT, request)


def add_note(case, user, text, request=None):
    _event(case, user, EventKind.NOTE, request, text)


def add_reference(case, user, kind, value, request=None):
    CaseReference.objects.create(case=case, kind=kind, value=value, added_by=user)
    _event(case, user, EventKind.REFERENCE, request, kind)


def reassign(case, coordinator, responder, request=None):
    case.assigned_to = responder
    fields = ["assigned_to"]
    if case.status in (Status.NEW, Status.REOPENED):
        case.status = Status.CLAIMED
        case.claimed_at = timezone.now()
        fields += ["status", "claimed_at"]
    case.save(update_fields=fields)
    CaseEvent.objects.create(case=case, actor=coordinator, kind=EventKind.ASSIGN)
    audit(
        "helpdesk.case.assign",
        actor=coordinator,
        target=case,
        request=request,
        responder_id=responder.pk,
    )


def leave_feedback(case, rating, resolved, comment, request=None):
    feedback = CaseFeedback.objects.create(
        case=case, rating=rating, resolved=resolved, comment=redact(comment)
    )
    audit("helpdesk.case.feedback", target=case, request=request, rating=rating)
    return feedback


def wipe_closed_cases(now=None) -> int:
    """Blank personal fields of cases closed more than HELPDESK_WIPE_DAYS ago. Keeps stats."""
    now = now or timezone.now()
    cutoff = now - timedelta(days=settings.HELPDESK_WIPE_DAYS)
    count = 0
    for case in Case.objects.filter(
        status=Status.CLOSED, closed_at__lt=cutoff, wiped_at__isnull=True
    ):
        with transaction.atomic():
            case.first_name = ""
            case.phone = ""
            case.description = ""
            case.wiped_at = now
            case.save(update_fields=["first_name", "phone", "description", "wiped_at"])
            case.events.update(text="")
            case.references.update(value="")
            CaseFeedback.objects.filter(case=case).update(comment="")
            audit("helpdesk.case.wipe", target=case)
            count += 1
    return count
