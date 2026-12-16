from django.contrib import admin
from unfold.admin import ModelAdmin, StackedInline

from . import models


class _TextInline(StackedInline):
    extra = 0
    max_num = 4


class ChannelTextInline(_TextInline):
    model = models.ChannelText


class IncidentTextInline(_TextInline):
    model = models.IncidentText


class AdvisoryTextInline(_TextInline):
    model = models.AdvisoryText


@admin.register(models.Channel)
class ChannelAdmin(ModelAdmin):
    list_display = ("key", "target")
    search_fields = ("key", "target")
    inlines = [ChannelTextInline]


@admin.register(models.Incident)
class IncidentAdmin(ModelAdmin):
    list_display = ("slug", "urgency", "order", "is_published")
    list_filter = ("is_published", "urgency")
    inlines = [IncidentTextInline]


@admin.register(models.Advisory)
class AdvisoryAdmin(ModelAdmin):
    list_display = ("slug", "published_on", "updated_on", "order", "is_published")
    list_filter = ("is_published",)
    search_fields = ("slug", "texts__title")
    inlines = [AdvisoryTextInline]
