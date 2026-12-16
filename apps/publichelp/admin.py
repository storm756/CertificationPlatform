from django.contrib import admin, messages
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, StackedInline

from apps.audit.services import audit

from . import models


def approve_translations(text_model, owner_field):
    """Admin action: tick 'reviewed' on every language of the selected items (superusers only)."""

    @admin.action(description=_("Approve all translations of the selected items"))
    def action(modeladmin, request, queryset):
        if not request.user.is_superuser:
            modeladmin.message_user(request, _("Only a superuser can approve."), messages.ERROR)
            return
        n = text_model.objects.filter(**{f"{owner_field}__in": queryset}, reviewed=False).update(
            reviewed=True
        )
        audit(
            "translation.bulk_reviewed",
            actor=request.user,
            request=request,
            model=text_model.__name__,
            count=n,
        )
        modeladmin.message_user(request, _("%(n)d translations approved.") % {"n": n})

    action.__name__ = f"approve_{text_model.__name__.lower()}"
    return action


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
    actions = [approve_translations(models.ChannelText, "channel")]


@admin.register(models.Incident)
class IncidentAdmin(ModelAdmin):
    list_display = ("slug", "urgency", "order", "is_published")
    list_filter = ("is_published", "urgency")
    inlines = [IncidentTextInline]
    actions = [approve_translations(models.IncidentText, "incident")]


@admin.register(models.Advisory)
class AdvisoryAdmin(ModelAdmin):
    list_display = ("slug", "published_on", "updated_on", "order", "is_published")
    list_filter = ("is_published",)
    search_fields = ("slug", "texts__title")
    inlines = [AdvisoryTextInline]
    actions = [approve_translations(models.AdvisoryText, "advisory")]
