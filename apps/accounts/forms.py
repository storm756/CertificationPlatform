import re
from datetime import date

from django import forms
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.batches.models import Batch, BatchStatus
from apps.batches.rules import accepting_batches
from apps.core import languages

from .models import Language, normalise_email
from .rules import (
    AGE_GUARDIAN,
    AGE_REFUSE,
    CERTIFICATE_NAME_RULE,
    MIN_AGE,
    age_band,
    certificate_name_problem,
    suggested_certificate_name,
)

_CONTROL_CHARS = re.compile(r"[\x00-\x1f\x7f<>]")


def clean_person_name(value: str) -> str:
    value = " ".join(value.split())
    if len(value) < 2 or _CONTROL_CHARS.search(value):
        raise forms.ValidationError(_("Please enter a valid name."))
    return value


def clean_certificate_name(value: str) -> str:
    """A person's name the certificate can print as given: English letters (D37) and a capital."""
    value = clean_person_name(value)
    problem = certificate_name_problem(value)
    if problem == "letters":
        raise forms.ValidationError(CERTIFICATE_NAME_RULE)
    if problem == "capital":
        raise forms.ValidationError(
            _(
                "Start your name with a capital letter, exactly as it should appear on your "
                "certificate. For example: %(name)s"
            )
            % {"name": suggested_certificate_name(value)}
        )
    return value


class RegistrationForm(forms.Form):
    certificate_name = forms.CharField(
        max_length=120,
        label=_("Full name for your certificate"),
        help_text=_(
            "In English letters, starting with a capital. This exact name will be printed on your "
            "certificate. Check the spelling and capitals now."
        ),
    )
    email = forms.EmailField(label=_("Email"))
    password = forms.CharField(widget=forms.PasswordInput, label=_("Password"))
    preferred_language = forms.ChoiceField(choices=Language.choices, label=_("Language"))
    date_of_birth = forms.DateField(
        label=_("Date of birth"), widget=forms.DateInput(attrs={"type": "date"})
    )
    # Validated against every active batch so that "closed meanwhile" reaches the server-side
    # re-check (which gives the proper message). The dropdown only lists open batches.
    batch = forms.ModelChoiceField(
        queryset=Batch.objects.filter(status=BatchStatus.ACTIVE), label=_("Batch"), empty_label=None
    )
    guardian_name = forms.CharField(max_length=120, required=False, label=_("Guardian's full name"))
    guardian_email = forms.EmailField(required=False, label=_("Guardian's email"))
    accept_privacy = forms.BooleanField(
        required=True, label=_("I have read and accept the privacy notice.")
    )

    def __init__(self, *args, now=None, **kwargs):
        super().__init__(*args, **kwargs)
        now = now or timezone.now()
        self.fields["batch"].choices = [(b.pk, str(b)) for b in accepting_batches(now)]
        # Only the enabled languages (LANGUAGES_ENABLED); with just one the field is hidden.
        language = self.fields["preferred_language"]
        language.choices = [c for c in Language.choices if languages.is_enabled(c[0])]
        if len(language.choices) == 1:
            # Disabled: Django ignores what was posted (a stale "hi") and uses the initial value, so
            # a hidden field can never hold a rejected choice the visitor cannot correct.
            language.widget = forms.HiddenInput()
            language.initial = language.choices[0][0]
            language.disabled = True

    def keep_posted_batch_choice(self):
        """After a refusal, keep the chosen (now closed) batch visible so the input is kept."""
        batch = self.cleaned_data.get("batch")
        if batch and str(batch.pk) not in {str(pk) for pk, _ in self.fields["batch"].choices}:
            self.fields["batch"].choices = [
                *self.fields["batch"].choices,
                (batch.pk, _("%(batch)s (closed)") % {"batch": batch}),
            ]

    def clean_certificate_name(self):
        return clean_certificate_name(self.cleaned_data["certificate_name"])

    def clean_guardian_name(self):
        value = self.cleaned_data["guardian_name"]
        return clean_person_name(value) if value.strip() else ""

    def clean_date_of_birth(self):
        dob = self.cleaned_data["date_of_birth"]
        today = timezone.localdate()
        if dob > today or dob < date(today.year - 100, 1, 1):
            raise forms.ValidationError(_("Please check the date of birth."))
        if age_band(dob, today) == AGE_REFUSE:
            raise forms.ValidationError(
                _("You must be %(age)s or older to join.") % {"age": MIN_AGE}
            )
        return dob

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(password)
        return password

    def clean(self):
        data = super().clean()
        dob = data.get("date_of_birth")
        if dob and age_band(dob, timezone.localdate()) == AGE_GUARDIAN:
            for field in ("guardian_name", "guardian_email"):
                if not data.get(field):
                    self.add_error(field, _("A guardian is needed if you are 16 or 17."))
            email, guardian = data.get("email"), data.get("guardian_email")
            if email and guardian and normalise_email(email) == normalise_email(guardian):
                self.add_error("guardian_email", _("Your guardian needs their own email address."))
        return data


class GuardianConfirmForm(forms.Form):
    guardian_name = forms.CharField(max_length=120, label=_("Your full name"))
    declaration = forms.BooleanField(
        label=_(
            "I declare that I am the parent or legal guardian of this learner and I consent "
            "to the collection and use of their data as described above."
        )
    )

    def clean_guardian_name(self):
        return clean_person_name(self.cleaned_data["guardian_name"])
