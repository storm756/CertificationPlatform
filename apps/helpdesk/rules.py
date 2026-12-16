"""Help-desk business rules as plain functions: severity, SLA, status moves, who sees what."""

from datetime import timedelta

from .models import IncidentType, MemberKind, Severity, Status, WhenHappened

RECENT = {WhenHappened.LT_1H, WhenHappened.H1_6}  # "money lost in the last few hours"
THREAT_TYPES = {IncidentType.SEXTORTION, IncidentType.THREAT_BLACKMAIL}
ACCOUNT_TYPES = {IncidentType.ACCOUNT_HACKED, IncidentType.FAKE_PROFILE}

SLA_FIRST_CONTACT = {
    Severity.RED: timedelta(hours=1),
    Severity.AMBER: timedelta(hours=4),
    Severity.YELLOW: timedelta(hours=24),
    Severity.GREEN: timedelta(days=3),
}
SEVERITY_ORDER = {Severity.RED: 0, Severity.AMBER: 1, Severity.YELLOW: 2, Severity.GREEN: 3}

OPEN_STATUSES = {
    Status.NEW,
    Status.CLAIMED,
    Status.IN_PROGRESS,
    Status.REFERRED,
    Status.ESCALATED,
    Status.REOPENED,
}

# Allowed status moves made from the case page. Claiming (new/reopened -> claimed) goes through
# services.claim(), which also sets the assignee.
TRANSITIONS = {
    Status.CLAIMED: {Status.IN_PROGRESS, Status.CLOSED},
    Status.IN_PROGRESS: {Status.REFERRED, Status.ESCALATED, Status.CLOSED},
    Status.REFERRED: {Status.IN_PROGRESS, Status.ESCALATED, Status.CLOSED},
    Status.ESCALATED: {Status.IN_PROGRESS, Status.REFERRED, Status.CLOSED},
    Status.REOPENED: {Status.IN_PROGRESS, Status.CLOSED},
    Status.CLOSED: {Status.REOPENED},
    Status.NEW: {Status.CLOSED},  # e.g. spam or duplicate, coordinators only (see may_move)
}


def severity_for(incident_type: str, money_lost: bool, happened: str) -> str:
    if money_lost and happened in RECENT:
        return Severity.RED
    if incident_type in THREAT_TYPES:
        return Severity.AMBER
    if money_lost:
        # Money lost more than 6 hours ago: still urgent for the bank (open choice, see plan).
        return Severity.AMBER
    if incident_type in ACCOUNT_TYPES:
        return Severity.YELLOW
    return Severity.GREEN


def first_contact_due(severity: str, created_at):
    return created_at + SLA_FIRST_CONTACT[severity]


def is_overdue(case, now) -> bool:
    return (
        case.status in OPEN_STATUSES
        and case.first_contact_at is None
        and now > case.first_contact_due
    )


def member_of(user):
    member = getattr(user, "helpdesk_member", None) if user.is_authenticated else None
    return member if member is not None and member.active else None


def is_coordinator(user) -> bool:
    member = member_of(user)
    return bool(member and member.kind == MemberKind.COORDINATOR)


def may_see_case(user, case) -> bool:
    """Coordinators: every case. Responders: their own, or a new/reopened unassigned case in
    one of their districts (so they can decide to claim it)."""
    member = member_of(user)
    if member is None:
        return False
    if member.kind == MemberKind.COORDINATOR or case.assigned_to_id == user.pk:
        return True
    return (
        case.assigned_to_id is None
        and case.status in (Status.NEW, Status.REOPENED)
        and member.districts.filter(pk=case.district_id).exists()
    )


def may_see_personal(user, case) -> bool:
    """Name and phone: the assigned responder and coordinators only."""
    return is_coordinator(user) or (member_of(user) is not None and case.assigned_to_id == user.pk)


def may_work_case(user, case) -> bool:
    return is_coordinator(user) or (member_of(user) is not None and case.assigned_to_id == user.pk)


def may_move(user, case, to_status: str) -> bool:
    if to_status not in TRANSITIONS.get(case.status, set()):
        return False
    if case.status == Status.NEW:
        return is_coordinator(user)
    return may_work_case(user, case)
