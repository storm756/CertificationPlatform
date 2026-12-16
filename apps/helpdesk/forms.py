import re

from django import forms
from django.conf import settings
from django.core import signing
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .models import (
    CaseLanguage,
    District,
    IncidentType,
    ReferenceKind,
    Resolved,
    Status,
    WhenHappened,
)
from .privacy import clean_reference

_SIGNER_SALT = "helpdesk.form-started"
NO_SECRETS = _(
    "Do not type OTPs, PINs, passwords, card, account or Aadhaar numbers. Long numbers are removed."
)


def form_started_stamp() -> str:
    return signing.dumps(timezone.now().timestamp(), salt=_SIGNER_SALT)


class HelpRequestForm(forms.Form):
    first_name = forms.CharField(label=_("Your first name"), max_length=40)
    district = forms.ModelChoiceField(
        label=_("Your district"), queryset=District.objects.filter(active=True), empty_label=None
    )
    incident_type = forms.ChoiceField(label=_("What happened?"), choices=IncidentType.choices)
    money_lost = forms.TypedChoiceField(
        label=_("Did you lose money?"),
        choices=[("no", _("No")), ("yes", _("Yes"))],
        coerce=lambda v: v == "yes",
        widget=forms.RadioSelect,
        initial="no",
    )
    happened = forms.ChoiceField(label=_("When did it happen?"), choices=WhenHappened.choices)
    description = forms.CharField(
        label=_("Tell us briefly what happened"),
        max_length=1000,
        required=False,
        widget=forms.Textarea(attrs={"rows": 4}),
        help_text=NO_SECRETS,
    )
    language = forms.ChoiceField(
        label=_("Language for the call back"), choices=CaseLanguage.choices
    )
    phone_consent = forms.BooleanField(
        label=_("Yes, a First Responder may call me back on this number"), required=False
    )
    phone = forms.CharField(
        label=_("Phone number for the call back"),
        max_length=15,
        required=False,
        help_text=_("Only used to call you about this case. Deleted 90 days after it is closed."),
    )
    # Spam protection without a third-party CAPTCHA: a hidden field people never fill, and a
    # signed start time (a bot posts instantly).
    website = forms.CharField(
        required=False,
        label="",
        widget=forms.TextInput(
            attrs={"tabindex": "-1", "autocomplete": "off", "class": "hd-hp", "aria-hidden": "true"}
        ),
    )
    started = forms.CharField(widget=forms.HiddenInput)

    def clean_first_name(self):
        name = self.cleaned_data["first_name"].strip()
        if any(ch.isdigit() for ch in name):
            raise forms.ValidationError(_("Please type only your first name."))
        return name

    def clean_phone(self):
        raw = self.cleaned_data.get("phone", "")
        digits = re.sub(r"\D", "", raw)
        if digits.startswith("91") and len(digits) == 12:
            digits = digits[2:]
        if digits and not re.fullmatch(r"[6-9]\d{9}", digits):
            raise forms.ValidationError(_("Enter a 10-digit Indian mobile number."))
        return digits

    def clean(self):
        data = super().clean()
        if data.get("website"):
            raise forms.ValidationError(_("Something went wrong. Please try again."))
        try:
            started = signing.loads(data.get("started", ""), salt=_SIGNER_SALT, max_age=7200)
        except signing.BadSignature:
            raise forms.ValidationError(_("This form expired. Please fill it in again.")) from None
        if timezone.now().timestamp() - float(started) < settings.HELPDESK_MIN_FORM_SECONDS:
            raise forms.ValidationError(_("Something went wrong. Please try again."))
        if data.get("phone_consent") and not data.get("phone"):
            self.add_error("phone", _("Add a number, or untick the call-back box."))
        if not data.get("phone_consent"):
            data["phone"] = ""  # never keep a number without consent
        return data


class TrackForm(forms.Form):
    number = forms.CharField(label=_("Case number"), max_length=12)
    digits = forms.CharField(label=_("Last 4 digits of your phone"), min_length=4, max_length=4)


class FeedbackForm(forms.Form):
    rating = forms.TypedChoiceField(
        label=_("How helpful was the First Responder?"),
        choices=[(str(n), str(n)) for n in range(1, 6)],
        coerce=int,
        widget=forms.RadioSelect,
    )
    resolved = forms.ChoiceField(
        label=_("Was your problem sorted?"), choices=Resolved.choices, widget=forms.RadioSelect
    )
    comment = forms.CharField(
        label=_("Anything else? (optional)"),
        max_length=500,
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
        help_text=NO_SECRETS,
    )


class NoteForm(forms.Form):
    text = forms.CharField(
        label=_("Note"),
        max_length=1000,
        widget=forms.Textarea(attrs={"rows": 3}),
        help_text=NO_SECRETS,
    )


class ReferenceForm(forms.Form):
    kind = forms.ChoiceField(label=_("Type"), choices=ReferenceKind.choices)
    value = forms.CharField(label=_("Reference number"), max_length=40)

    def clean_value(self):
        return clean_reference(self.cleaned_data["value"])


class MoveForm(forms.Form):
    to_status = forms.ChoiceField(choices=Status.choices)
    note = forms.CharField(required=False, max_length=1000)
