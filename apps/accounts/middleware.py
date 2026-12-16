"""Request gates for signed-in users.

* Staff, mentors and admins must have TOTP set up before they can reach anything but the auth
  pages (architecture 5, 7.4). Mentors don't use Django admin, so this keys on the role, not
  only on `is_staff`.
* A learner waiting for guardian consent can only see the waiting page (D16).
* After a mentor-issued reset link, the email can't be changed for 7 days (architecture 7.4).
"""

from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.translation import gettext as _

from apps.core import languages

from .models import UserStatus
from .rules import requires_mfa

# Paths a user without an authenticator is still allowed to use.
_ALLOWED_PREFIXES = ("/accounts/", "/static/", "/healthz/", "/i18n/")
_GUARDIAN_WAIT_PREFIXES = (
    "/accounts/",
    "/static/",
    "/healthz/",
    "/waiting/",
    "/guardian/",
    "/privacy/",
    "/terms/",
    "/grievance/",
    "/help/",
    "/advisories/",
    "/verify/",
    "/i18n/",
)
EMAIL_CHANGE_BLOCK = timedelta(days=7)


def has_authenticator(user) -> bool:
    from allauth.mfa.models import Authenticator

    return Authenticator.objects.filter(user=user, type=Authenticator.Type.TOTP).exists()


class StaffMFARequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        if requires_mfa(user):
            request.session.set_expiry(settings.STAFF_SESSION_AGE)
            if not request.path.startswith(_ALLOWED_PREFIXES) and not has_authenticator(user):
                return redirect(reverse("mfa_activate_totp"))
        return self.get_response(request)


class LearnerGateMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        waiting = user.is_authenticated and user.status == UserStatus.PENDING_GUARDIAN
        if waiting and not request.path.startswith(_GUARDIAN_WAIT_PREFIXES):
            return redirect("waiting_for_guardian")
        if (
            user.is_authenticated
            and request.method == "POST"
            and request.path == reverse("account_email")
            and _email_change_blocked(user)
        ):
            messages.error(
                request,
                _("Your email can't be changed for 7 days after a password reset by your mentor."),
            )
            return redirect("account_email")
        return self.get_response(request)


def _email_change_blocked(user) -> bool:
    profile = getattr(user, "profile", None)
    reset_at = profile.mentor_reset_at if profile else None
    return bool(reset_at and timezone.now() < reset_at + EMAIL_CHANGE_BLOCK)


class ProfileLanguageMiddleware:
    """A signed-in learner always gets their saved language (D7).

    Guests use the cookie that Django's set_language view sets. A signed-in learner's
    Profile.preferred_language wins over a cookie left by a guest visit, another account on the
    same device or an older choice, and the cookie is brought into line so the next request is
    cheap. Choosing a language (apps.core.views.set_language) saves both, and that request is left
    alone so the new choice is not overwritten by the old saved one.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        chosen = None
        saved_switched_off = False
        user = request.user
        if user.is_authenticated and request.path != reverse("set_language"):
            profile = getattr(user, "profile", None)
            if profile and languages.is_enabled(profile.preferred_language):
                chosen = profile.preferred_language
                translation.activate(chosen)
                request.LANGUAGE_CODE = chosen
            elif profile and profile.preferred_language:
                saved_switched_off = True  # English, not whatever an old cookie says
        if saved_switched_off or not languages.is_enabled(translation.get_language()):
            # A cookie, a saved profile or the browser asked for a language that is switched off
            # (LANGUAGES_ENABLED): serve English. Their choice is kept for when it is switched on.
            translation.activate(settings.LANGUAGE_CODE)
            request.LANGUAGE_CODE = settings.LANGUAGE_CODE
        response = self.get_response(request)
        if chosen and request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME) != chosen:
            response.set_cookie(
                settings.LANGUAGE_COOKIE_NAME,
                chosen,
                max_age=settings.LANGUAGE_COOKIE_AGE,
                samesite=settings.LANGUAGE_COOKIE_SAMESITE,
                secure=settings.LANGUAGE_COOKIE_SECURE,
            )
        return response
