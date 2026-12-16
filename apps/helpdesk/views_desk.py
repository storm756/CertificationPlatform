"""Responder and coordinator pages. Helpdesk members only, with TOTP, every view audited."""

from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache

from apps.audit.services import audit

from . import rules, services, sops
from .forms import MoveForm, NoteForm, ReferenceForm
from .models import Case, ChecklistTick, HelpdeskMember, MemberKind, Severity, Status


def _has_totp(user) -> bool:
    from allauth.mfa.models import Authenticator

    return Authenticator.objects.filter(user=user, type=Authenticator.Type.TOTP).exists()


def desk_required(view):
    @login_required
    @never_cache
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if rules.member_of(request.user) is None:
            audit("access.denied", actor=request.user, request=request, path=request.path)
            raise PermissionDenied
        if not _has_totp(request.user):
            messages.info(
                request, _("The help desk shows citizens' details: set up two-step sign-in first.")
            )
            return redirect("mfa_activate_totp")
        response = view(request, *args, **kwargs)
        response["Cache-Control"] = "no-store"
        return response

    return wrapper


def coordinator_required(view):
    @desk_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not rules.is_coordinator(request.user):
            audit("access.denied", actor=request.user, request=request, path=request.path)
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapper


def _sorted(cases):
    return sorted(cases, key=lambda c: (rules.SEVERITY_ORDER[c.severity], c.first_contact_due))


def _annotate(cases, now):
    for case in cases:
        case.overdue = rules.is_overdue(case, now)
    return cases


@desk_required
def queue(request):
    user, now = request.user, timezone.now()
    member = rules.member_of(user)
    open_cases = Case.objects.filter(status__in=rules.OPEN_STATUSES).select_related("district")
    mine = open_cases.filter(assigned_to=user)
    waiting = open_cases.filter(assigned_to__isnull=True, status__in=[Status.NEW, Status.REOPENED])
    if member.kind != MemberKind.COORDINATOR:
        waiting = waiting.filter(district__in=member.districts.all())
    district = request.GET.get("district", "")
    severity = request.GET.get("severity", "")
    if district:
        waiting = waiting.filter(district__slug=district)
    if severity in Severity.values:
        waiting = waiting.filter(severity=severity)
    audit("helpdesk.queue.view", actor=user, request=request)
    return render(
        request,
        "helpdesk/desk_queue.html",
        {
            "mine": _annotate(_sorted(mine), now),
            "waiting": _annotate(_sorted(waiting), now),
            "districts": member.districts.all() if member.kind != MemberKind.COORDINATOR else None,
            "severities": Severity.choices,
            "district": district,
            "severity": severity,
            "is_coordinator": member.kind == MemberKind.COORDINATOR,
        },
    )


def _responders_for(case):
    return (
        HelpdeskMember.objects.filter(active=True)
        .filter(Q(kind=MemberKind.COORDINATOR) | Q(districts=case.district))
        .select_related("user")
        .distinct()
    )


@desk_required
def case_detail(request, number):
    case = get_object_or_404(Case.objects.select_related("district", "assigned_to"), number=number)
    user = request.user
    if not rules.may_see_case(user, case):
        audit("access.denied", actor=user, target=case, request=request, path=request.path)
        raise PermissionDenied
    if request.method == "POST":
        return _act(request, case)
    audit("helpdesk.case.view", actor=user, target=case, request=request)
    ticks = set(case.ticks.values_list("step", flat=True))
    personal = rules.may_see_personal(user, case)
    return render(
        request,
        "helpdesk/desk_case.html",
        {
            "case": case,
            "personal": personal,
            "can_work": rules.may_work_case(user, case),
            "can_claim": case.assigned_to_id is None
            and case.status in (Status.NEW, Status.REOPENED),
            "overdue": rules.is_overdue(case, timezone.now()),
            "steps": [
                (key, label, key in ticks) for key, label in sops.steps_for(case.incident_type)
            ],
            "moves": [
                (value, label)
                for value, label in Status.choices
                if rules.may_move(user, case, value)
            ],
            "events": case.events.select_related("actor") if personal else [],
            "references": case.references.all() if personal else [],
            "note_form": NoteForm(),
            "reference_form": ReferenceForm(),
            "is_coordinator": rules.is_coordinator(user),
            "responders": _responders_for(case) if rules.is_coordinator(user) else [],
        },
    )


def _act(request, case):
    user, action = request.user, request.POST.get("action", "")
    back = redirect("helpdesk:desk_case", number=case.number)
    if request.FILES:
        raise PermissionDenied
    if action == "claim":
        if not services.claim(case, user, request):
            messages.warning(request, _("Someone else already took this case."))
        return back
    if action == "reassign":
        if not rules.is_coordinator(user):
            raise PermissionDenied
        member = _responders_for(case).filter(user_id=request.POST.get("responder")).first()
        if member is not None:
            services.reassign(case, user, member.user, request)
        return back
    if not rules.may_work_case(user, case):
        audit("access.denied", actor=user, target=case, request=request, path=request.path)
        raise PermissionDenied
    if action == "contact":
        services.record_first_contact(case, user, request)
    elif action == "move":
        form = MoveForm(request.POST)
        if form.is_valid() and rules.may_move(user, case, form.cleaned_data["to_status"]):
            services.move(
                case, user, form.cleaned_data["to_status"], request, form.cleaned_data["note"]
            )
        else:
            messages.error(request, _("That status change is not allowed."))
    elif action == "note":
        form = NoteForm(request.POST)
        if form.is_valid():
            services.add_note(case, user, form.cleaned_data["text"], request)
    elif action == "reference":
        form = ReferenceForm(request.POST)
        if form.is_valid():
            services.add_reference(
                case, user, form.cleaned_data["kind"], form.cleaned_data["value"], request
            )
        else:
            for error in form.errors.get("value", []):
                messages.error(request, error)
    elif action == "tick":
        step = request.POST.get("step", "")
        if step in sops.step_keys(case.incident_type):
            _tick, created = ChecklistTick.objects.get_or_create(
                case=case, step=step, defaults={"done_by": user}
            )
            if created:
                audit("helpdesk.case.tick", actor=user, target=case, request=request, step=step)
    return back


@coordinator_required
def coordinator(request):
    now = timezone.now()
    cases = _annotate(
        _sorted(
            Case.objects.filter(status__in=rules.OPEN_STATUSES).select_related(
                "district", "assigned_to"
            )
        ),
        now,
    )
    overdue = [c for c in cases if c.overdue]
    by_district = (
        Case.objects.filter(status__in=rules.OPEN_STATUSES)
        .values("district__name")
        .annotate(
            total=Count("id"),
            red=Count("id", filter=Q(severity=Severity.RED)),
            unassigned=Count("id", filter=Q(assigned_to__isnull=True)),
        )
        .order_by("district__name")
    )
    audit("helpdesk.coordinator.view", actor=request.user, request=request)
    return render(
        request,
        "helpdesk/desk_coordinator.html",
        {"cases": cases, "overdue": overdue, "by_district": by_district},
    )
