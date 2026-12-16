"""Citizen help desk (objective 5.4). Personal fields are wiped `HELPDESK_WIPE_DAYS` after close.

Fields marked PERSONAL are blanked by `services.wipe_closed_cases()`; everything else is kept as
anonymous statistics. Never add a file or image field here: uploads are blocked on purpose.
"""

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class District(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=80)
    active = models.BooleanField(default=True)
    sort = models.PositiveSmallIntegerField(default=100)

    class Meta:
        ordering = ["sort", "name"]

    def __str__(self):
        return self.name


class MemberKind(models.TextChoices):
    RESPONDER = "responder", _("Responder")
    COORDINATOR = "coordinator", _("Coordinator")


class HelpdeskMember(models.Model):
    """Given by an admin. Responders must hold an issued certificate (checked in admin)."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="helpdesk_member"
    )
    kind = models.CharField(max_length=12, choices=MemberKind.choices, default=MemberKind.RESPONDER)
    districts = models.ManyToManyField(District, blank=True, related_name="members")
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_kind_display()} #{self.user_id}"


class IncidentType(models.TextChoices):
    UPI_FRAUD = "upi_fraud", _("UPI or wallet fraud")
    BANK_CARD_FRAUD = "bank_card_fraud", _("Bank account or card fraud")
    SHOPPING_FRAUD = "shopping_fraud", _("Online shopping or delivery fraud")
    INVESTMENT_JOB_SCAM = "investment_job_scam", _("Investment, loan or job scam")
    SEXTORTION = "sextortion", _("Sextortion or intimate images")
    THREAT_BLACKMAIL = "threat_blackmail", _("Threats, blackmail or harassment")
    ACCOUNT_HACKED = "account_hacked", _("Account hacked (WhatsApp, email, social media)")
    FAKE_PROFILE = "fake_profile", _("Fake profile or impersonation")
    ATTEMPT_ONLY = "attempt_only", _("Suspicious call, message or link (nothing lost)")
    OTHER = "other", _("Something else")


class WhenHappened(models.TextChoices):
    LT_1H = "lt1h", _("Less than 1 hour ago")
    H1_6 = "h1_6", _("1 to 6 hours ago")
    H6_24 = "h6_24", _("6 to 24 hours ago")
    D1_7 = "d1_7", _("1 to 7 days ago")
    OLDER = "older", _("More than a week ago")


class Severity(models.TextChoices):
    # Ordered most urgent first; `SEVERITY_ORDER` in rules.py sorts by this.
    RED = "red", _("Red: act now")
    AMBER = "amber", _("Amber: urgent")
    YELLOW = "yellow", _("Yellow: today")
    GREEN = "green", _("Green: advice")


class Status(models.TextChoices):
    NEW = "new", _("New")
    CLAIMED = "claimed", _("Claimed")
    IN_PROGRESS = "in_progress", _("In progress")
    REFERRED = "referred", _("Referred")
    ESCALATED = "escalated", _("Escalated")
    CLOSED = "closed", _("Closed")
    REOPENED = "reopened", _("Reopened")


class CaseLanguage(models.TextChoices):
    EN = "en", "English"
    HI = "hi", "हिन्दी"
    MR = "mr", "मराठी"
    GU = "gu", "ગુજરાતી"


class Case(models.Model):
    number = models.CharField(max_length=12, unique=True, editable=False)  # random, see services
    track_token_hash = models.CharField(max_length=64, unique=True, editable=False)
    is_drill = models.BooleanField(default=False, db_index=True)

    # PERSONAL (wiped)
    first_name = models.CharField(max_length=40, blank=True)
    phone = models.CharField(max_length=15, blank=True)  # only with callback consent
    description = models.TextField(blank=True, max_length=1000)

    # Kept for statistics
    phone_consent = models.BooleanField(default=False)
    consent_version = models.CharField(max_length=20)
    consented_at = models.DateTimeField()
    district = models.ForeignKey(District, on_delete=models.PROTECT, related_name="cases")
    incident_type = models.CharField(max_length=24, choices=IncidentType.choices)
    money_lost = models.BooleanField(default=False)
    happened = models.CharField(max_length=8, choices=WhenHappened.choices)
    language = models.CharField(max_length=2, choices=CaseLanguage.choices, default="en")
    severity = models.CharField(max_length=8, choices=Severity.choices)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.NEW)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="helpdesk_cases",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    first_contact_due = models.DateTimeField()
    claimed_at = models.DateTimeField(null=True, blank=True)
    first_contact_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    wiped_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.number


class EventKind(models.TextChoices):
    STATUS = "status", _("Status change")
    NOTE = "note", _("Note")
    CONTACT = "contact", _("First contact")
    ASSIGN = "assign", _("Assigned")
    REFERENCE = "reference", _("Reference added")


class CaseEvent(models.Model):
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name="events")
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    kind = models.CharField(max_length=10, choices=EventKind.choices)
    from_status = models.CharField(max_length=12, blank=True)
    to_status = models.CharField(max_length=12, blank=True)
    text = models.TextField(blank=True, max_length=1000)  # PERSONAL (wiped)
    at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["at", "id"]

    def __str__(self):
        return f"{self.case_id} {self.kind}"


class ReferenceKind(models.TextChoices):
    HELPLINE_1930 = "1930", _("1930 helpline acknowledgement")
    NCRP = "ncrp", _("cybercrime.gov.in (NCRP) complaint number")
    BANK = "bank", _("Bank or wallet ticket")
    POLICE = "police", _("Police station reference")
    PLATFORM = "platform", _("Platform report (WhatsApp, Instagram …)")
    OTHER = "other", _("Other")


class CaseReference(models.Model):
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name="references")
    kind = models.CharField(max_length=10, choices=ReferenceKind.choices)
    value = models.CharField(max_length=40)  # PERSONAL (wiped)
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.case_id} {self.kind}"


class ChecklistTick(models.Model):
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name="ticks")
    step = models.CharField(max_length=40)
    done_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["case", "step"], name="one_tick_per_step")]

    def __str__(self):
        return f"{self.case_id} {self.step}"


class Resolved(models.TextChoices):
    YES = "yes", _("Yes")
    PARTLY = "partly", _("Partly")
    NO = "no", _("No")


class CaseFeedback(models.Model):
    case = models.OneToOneField(Case, on_delete=models.CASCADE, related_name="feedback")
    rating = models.PositiveSmallIntegerField()  # 1-5
    resolved = models.CharField(max_length=8, choices=Resolved.choices)
    comment = models.TextField(blank=True, max_length=500)  # PERSONAL (wiped)
    at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.case_id} {self.rating}"
