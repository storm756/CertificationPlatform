"""Public pages: consent, help request, case number, tracking, feedback. No sign-in."""

from datetime import datetime

from django.conf import settings
from django.http import HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import urlencode
from django.views.decorators.cache import never_cache
from django_ratelimit.decorators import ratelimit

from apps.audit.services import audit, client_ip

from . import services
from .forms import FeedbackForm, HelpRequestForm, TrackForm, form_started_stamp
from .models import Case, District, IncidentType, Status

CONSENT_KEY = "helpdesk_consent_at"
DONE_KEY = "helpdesk_done"
TRACKED_KEY = "helpdesk_tracked"


def _client_key(group, request):
    return client_ip(request) or "unknown"


def _incident(request):
    slug = request.GET.get("incident", "")
    return slug if slug in IncidentType.values else ""


def _no_store(response):
    response["Cache-Control"] = "no-store"
    return response


def _refuse_uploads(request):
    # There is no file field anywhere; a request carrying files is not from our form.
    return HttpResponseBadRequest("Uploads are not accepted.") if request.FILES else None


@never_cache
def consent(request):
    incident = _incident(request)
    if request.method == "POST":
        if refused := _refuse_uploads(request):
            return refused
        if request.POST.get("agree") == "yes":
            request.session[CONSENT_KEY] = timezone.now().isoformat()
            url = reverse("helpdesk:request_form")
            incident = request.POST.get("incident", "")
            if incident in IncidentType.values:
                url += "?" + urlencode({"incident": incident})
            return redirect(url)
    return render(
        request,
        "helpdesk/consent.html",
        {"incident": incident, "wipe_days": settings.HELPDESK_WIPE_DAYS},
    )


@never_cache
@ratelimit(
    key=_client_key, rate=lambda g, r: settings.HELPDESK_REQUEST_RATE, method="POST", block=True
)
def request_form(request):
    consented = request.session.get(CONSENT_KEY)
    if not consented:
        return redirect("helpdesk:request")
    if request.method == "POST":
        if refused := _refuse_uploads(request):
            return refused
        form = HelpRequestForm(request.POST)
        if form.is_valid():
            data = {k: v for k, v in form.cleaned_data.items() if k not in ("website", "started")}
            data["consented_at"] = datetime.fromisoformat(consented)
            case, token = services.create_case(request=request, **data)
            request.session.pop(CONSENT_KEY, None)
            request.session[DONE_KEY] = {"number": case.number, "token": token}
            return redirect("helpdesk:request_done")
    else:
        default = District.objects.filter(slug="mumbai").first()
        form = HelpRequestForm(
            initial={
                "incident_type": _incident(request) or None,
                "district": default,
                "language": request.LANGUAGE_CODE
                if request.LANGUAGE_CODE in ("en", "hi", "mr", "gu")
                else "en",
            }
        )
    form.initial["started"] = form_started_stamp()
    if form.is_bound:
        form.data = form.data.copy()
        form.data["started"] = form_started_stamp()
    return _no_store(render(request, "helpdesk/request_form.html", {"form": form}))


@never_cache
def request_done(request):
    done = request.session.pop(DONE_KEY, None)  # shown once: the secret link is not stored
    if not done:
        return redirect("helpdesk:track")
    case = Case.objects.get(number=done["number"])
    link = request.build_absolute_uri(reverse("helpdesk:track_link", args=[done["token"]]))
    return _no_store(
        render(request, "helpdesk/request_done.html", {"case": case, "track_link": link})
    )


@never_cache
@ratelimit(
    key=_client_key, rate=lambda g, r: settings.HELPDESK_TRACK_RATE, method="POST", block=True
)
def track(request):
    form = TrackForm(request.POST or None)
    not_found = False
    if request.method == "POST" and form.is_valid():
        case = services.find_by_number_and_digits(
            form.cleaned_data["number"], form.cleaned_data["digits"]
        )
        if case is not None:
            request.session[TRACKED_KEY] = case.pk
            return redirect("helpdesk:track_case")
        not_found = True  # the same reply whether the number or the digits were wrong
    return _no_store(render(request, "helpdesk/track.html", {"form": form, "not_found": not_found}))


def _status_page(request, case, post_url):
    feedback_form = None
    if case.status == Status.CLOSED and not hasattr(case, "feedback") and not case.wiped_at:
        feedback_form = FeedbackForm(request.POST or None)
        if request.method == "POST":
            if refused := _refuse_uploads(request):
                return refused
            if feedback_form.is_valid():
                services.leave_feedback(case, request=request, **feedback_form.cleaned_data)
                return redirect(post_url)
    elif request.method == "POST":
        return redirect(post_url)
    audit("helpdesk.track.view", target=case, request=request)
    return _no_store(
        render(
            request,
            "helpdesk/track_status.html",
            {"case": case, "feedback_form": feedback_form, "post_url": post_url},
        )
    )


@never_cache
def track_case(request):
    case = Case.objects.filter(pk=request.session.get(TRACKED_KEY)).first()
    if case is None:
        return redirect("helpdesk:track")
    return _status_page(request, case, reverse("helpdesk:track_case"))


@never_cache
@ratelimit(key=_client_key, rate=lambda g, r: settings.HELPDESK_TRACK_RATE, block=True)
def track_link(request, token):
    case = services.find_by_token(token)
    if case is None:
        return _no_store(
            render(
                request, "helpdesk/track.html", {"form": TrackForm(), "not_found": True}, status=404
            )
        )
    return _status_page(request, case, reverse("helpdesk:track_link", args=[token]))
