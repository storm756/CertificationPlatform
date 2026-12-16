"""Public help finder and advisories.

Words are stored per language in the *Text tables. Lists are one item per line.
"""

from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.core.exceptions import ValidationError
from django.db import models


class Urgency(models.TextChoices):
    RED = "red", "Red"
    AMBER = "amber", "Amber"
    YELLOW = "yellow", "Yellow"
    GREEN = "green", "Green"


class Topic(models.TextChoices):
    MONEY = "money", "UPI and money"
    JOBS = "jobs", "Jobs"
    CALLS = "calls", "Calls and messages"
    DEEPFAKE = "deepfake", "Deepfake"
    PHONES = "phones", "Phones"
    SOCIAL = "social", "Social media"
    SHOPPING = "shopping", "Websites and shopping"


ART_CHOICES = [
    (name, name)
    for name in (
        "money", "photo", "child", "mask", "account", "phone", "message", "police",
        "job", "parcel", "loan", "breach", "lock", "route",
    )
]  # fmt: skip


def validate_target(value: str) -> None:
    if value and not value.startswith(("https://", "tel:", "mailto:")):
        raise ValidationError("Start with https://, tel: or mailto:")


class TranslatedText(models.Model):
    language = models.CharField(max_length=5, choices=settings.LANGUAGES)
    reviewed = models.BooleanField(
        default=False, help_text="Tick once a native speaker has checked this language."
    )

    class Meta:
        abstract = True

    def __str__(self):
        return self.language


class Translated(models.Model):
    class Meta:
        abstract = True

    def text_for(self, language: str):
        """The text row in `language`, else English. Uses the prefetched rows."""
        rows = {row.language: row for row in self.texts.all()}
        return rows.get(language) or rows.get(settings.LANGUAGE_CODE)


class Channel(Translated):
    """A place to report to. Each phone number and official link is stored once, here."""

    key = models.SlugField(unique=True)
    target = models.CharField(
        max_length=300,
        blank=True,
        validators=[validate_target],
        help_text="tel:1930, https://… or mailto:…. Leave empty when there is no single address.",
    )

    def __str__(self):
        return self.key


class ChannelText(TranslatedText):
    channel = models.ForeignKey(Channel, models.CASCADE, related_name="texts")
    name = models.CharField(max_length=160)
    detail = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["channel", "language"], name="channeltext_language")
        ]


class Page(Translated):
    slug = models.SlugField(unique=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField("published", default=False)
    art = models.CharField("illustration", max_length=20, choices=ART_CHOICES)
    channels = ArrayField(
        models.SlugField(),
        default=list,
        blank=True,
        help_text="Keys of the places to report to, in order, separated by commas.",
    )
    video_url = models.URLField(blank=True, help_text="Optional short video (https).")

    class Meta:
        abstract = True
        ordering = ["order", "slug"]

    def __str__(self):
        return self.slug


class Incident(Page):
    urgency = models.CharField(max_length=10, choices=Urgency.choices)


class IncidentText(TranslatedText):
    incident = models.ForeignKey(Incident, models.CASCADE, related_name="texts")
    title = models.CharField(max_length=160)
    summary = models.TextField()
    steps = models.TextField("first steps", help_text="One step per line.")
    evidence = models.TextField("evidence to keep", help_text="One item per line.")
    avoid = models.TextField("what not to do", help_text="One item per line.")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["incident", "language"], name="incidenttext_language")
        ]


class Advisory(Page):
    topics = ArrayField(
        models.CharField(max_length=20, choices=Topic.choices),
        help_text="money, jobs, calls, deepfake, phones, social, shopping (commas between).",
    )
    published_on = models.DateField()
    updated_on = models.DateField(null=True, blank=True)
    large_print = models.BooleanField(default=False, help_text="Show in large type.")
    source_name = models.CharField(max_length=200, help_text="e.g. I4C advisory TAU/ADV/004")
    source_date = models.DateField(null=True, blank=True)
    source_url = models.URLField(max_length=500)

    class Meta(Page.Meta):
        abstract = False
        ordering = ["order", "-published_on", "slug"]
        verbose_name_plural = "advisories"


class AdvisoryText(TranslatedText):
    advisory = models.ForeignKey(Advisory, models.CASCADE, related_name="texts")
    title = models.CharField(max_length=160)
    summary = models.TextField()
    how = models.TextField("how it works", help_text="One paragraph per line.")
    signs = models.TextField("warning signs", help_text="One item per line.")
    todo = models.TextField("what to do", help_text="One step per line.")
    report = models.TextField(
        "where to report", blank=True, help_text="One paragraph per line, shown above the links."
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["advisory", "language"], name="advisorytext_language")
        ]
