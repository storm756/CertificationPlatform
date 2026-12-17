"""Public Library documents and the Programme page's past engagements."""

import io
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from PIL import Image, ImageOps


class Kind(models.TextChoices):
    GUIDE = "guide", _("Know your rights")
    BRIEF = "brief", _("Policy brief")
    NOTE = "note", _("Technical note")


class Document(models.Model):
    slug = models.SlugField(unique=True)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    order = models.PositiveSmallIntegerField(default=0)
    version = models.CharField(max_length=20, default="1.0")
    dated = models.DateField("version date")
    doi = models.CharField(
        "DOI",
        max_length=120,
        blank=True,
        validators=[RegexValidator(r"^10\.\d{4,9}/\S+$", "Enter the DOI alone, like 10.5281/...")],
        help_text="Leave empty until the document is deposited (for example on Zenodo).",
    )
    preliminary = models.BooleanField(
        default=False, help_text='Shows the "Preliminary: data to follow" label.'
    )
    is_published = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "slug"]

    def __str__(self):
        return self.slug


class DocumentText(models.Model):
    """One language of one document. The body is the small Markdown subset in markup.py."""

    document = models.ForeignKey(Document, models.CASCADE, related_name="texts")
    language = models.CharField(max_length=5, choices=settings.LANGUAGES)
    title = models.CharField(max_length=250)
    summary = models.TextField()
    body = models.TextField(
        help_text="## heading, ### subheading, - bullet, 1. step, [ ] checklist line, "
        "> warn: / > info: / > example: box, **bold**, [link](https://...)"
    )
    reviewed = models.BooleanField(
        default=False, help_text='Untick to show "Draft translation" on the page.'
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["document", "language"], name="library_text_once")
        ]

    def __str__(self):
        return f"{self.document.slug} ({self.language})"


def validate_not_future(value):
    if value > timezone.localdate():
        raise ValidationError("Only events that have already happened can be published.")


class ProgrammeType(models.TextChoices):
    MASTER_TRAINER = "master_trainer", _("Master the Trainer")
    FIRST_RESPONDER = "first_responder", _("First Responder & Awareness")
    WORKSHOP = "workshop", _("Cyber Security Awareness Workshop")


class Engagement(models.Model):
    """A past event on the Programme page."""

    held_on = models.DateField(validators=[validate_not_future])
    programme_type = models.CharField(max_length=20, choices=ProgrammeType.choices, blank=True)
    attendees = models.PositiveIntegerField(
        null=True, blank=True, help_text="Leave empty if nobody counted."
    )
    is_published = models.BooleanField(default=True)
    # Set by load_showcase so a second run recognises its own rows.
    source_key = models.CharField(max_length=80, unique=True, null=True, blank=True, editable=False)

    class Meta:
        ordering = ["-held_on", "-pk"]

    def __str__(self):
        english = next((t.title for t in self.texts.all() if t.language == "en"), "")
        return f"{self.held_on} {english}".strip()


class EngagementText(models.Model):
    engagement = models.ForeignKey(Engagement, models.CASCADE, related_name="texts")
    language = models.CharField(max_length=5, choices=settings.LANGUAGES)
    title = models.CharField(max_length=250)
    venue = models.CharField(max_length=250, blank=True)
    note = models.TextField(
        "briefing note", help_text="No phone numbers, email addresses or future dates."
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["engagement", "language"], name="library_event_once")
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"


def photo_path(instance, filename):
    return f"library/engagements/{uuid.uuid4().hex}.jpg"


class EngagementPhoto(models.Model):
    MAX_SIDE = 1600

    engagement = models.ForeignKey(Engagement, models.CASCADE, related_name="photos")
    image = models.ImageField(
        upload_to=photo_path, help_text="Only photos everyone in them has agreed to publish."
    )
    caption = models.CharField(max_length=250, blank=True, help_text="Also used as the alt text.")

    class Meta:
        ordering = ["pk"]

    def __str__(self):
        return self.caption or f"Photo {self.pk}"

    def save(self, *args, **kwargs):
        if self.image and not self.image._committed:
            self.image = self.reencoded(self.image)
        super().save(*args, **kwargs)

    @classmethod
    def reencoded(cls, upload):
        """A new JPEG made from the pixels only: no EXIF, so no GPS position or camera details."""
        with Image.open(upload) as source:
            picture = ImageOps.exif_transpose(source).convert("RGB")
        picture.thumbnail((cls.MAX_SIDE, cls.MAX_SIDE))
        clean = Image.new("RGB", picture.size)
        clean.paste(picture)
        out = io.BytesIO()
        clean.save(out, "JPEG", quality=82, optimize=True)
        return ContentFile(out.getvalue(), name="photo.jpg")
