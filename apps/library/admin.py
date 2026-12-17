from django.contrib import admin
from unfold.admin import ModelAdmin, StackedInline

from apps.publichelp.admin import approve_translations

from .models import Document, DocumentText, Engagement, EngagementPhoto, EngagementText


class DocumentTextInline(StackedInline):
    model = DocumentText
    extra = 0
    max_num = 4


@admin.register(Document)
class DocumentAdmin(ModelAdmin):
    list_display = ["slug", "kind", "version", "dated", "preliminary", "is_published"]
    list_filter = ["kind", "is_published", "preliminary"]
    inlines = [DocumentTextInline]
    actions = [approve_translations(DocumentText, "document")]


class EngagementTextInline(StackedInline):
    model = EngagementText
    extra = 0
    min_num = 1
    max_num = 4


class EngagementPhotoInline(StackedInline):
    model = EngagementPhoto
    extra = 0


@admin.register(Engagement)
class EngagementAdmin(ModelAdmin):
    list_display = ["__str__", "held_on", "programme_type", "attendees", "is_published"]
    list_filter = ["programme_type", "is_published"]
    inlines = [EngagementTextInline, EngagementPhotoInline]

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("texts")
