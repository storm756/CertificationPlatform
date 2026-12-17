"""Cards for the homepage's "Where we've been" section: photos from visits and press clippings.

Separate from the Programme page's timeline (apps.library), so this section can be replaced
without touching that one.
"""

import uuid

from django.conf import settings
from django.db import models

from apps.library.models import EngagementPhoto


class Kind(models.TextChoices):
    PHOTO = "photo", "Photo"
    PRESS = "press", "Press clipping"


def image_path(instance, filename):
    return f"showcase/{uuid.uuid4().hex}.jpg"


class ShowcaseItem(models.Model):
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.PHOTO)
    image = models.ImageField(
        upload_to=image_path, help_text="Only photos we have permission to publish."
    )
    held_on = models.DateField(
        "date",
        null=True,
        blank=True,
        help_text="For a clipping: the date it was printed, if known.",
    )
    attendees = models.PositiveIntegerField(null=True, blank=True)
    link = models.URLField(blank=True, help_text="Optional. Opens in a new tab.")
    is_published = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField("sort order", default=0)
    # Set by load_showcase so a second run recognises its own rows.
    source_key = models.CharField(max_length=80, unique=True, null=True, blank=True, editable=False)

    class Meta:
        ordering = ["order", "pk"]

    def __str__(self):
        english = next((t.name for t in self.texts.all() if t.language == "en"), "")
        return english or f"Item {self.pk}"

    def save(self, *args, **kwargs):
        if self.image and not self.image._committed:
            self.image = EngagementPhoto.reencoded(self.image)
        super().save(*args, **kwargs)


class ShowcaseText(models.Model):
    item = models.ForeignKey(ShowcaseItem, models.CASCADE, related_name="texts")
    language = models.CharField(max_length=5, choices=settings.LANGUAGES)
    name = models.CharField("institution or newspaper", max_length=250)
    town = models.CharField(max_length=120, blank=True)
    caption = models.CharField(max_length=300, blank=True, help_text="One short line.")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["item", "language"], name="showcase_text_once")
        ]

    def __str__(self):
        return f"{self.name} ({self.language})"
