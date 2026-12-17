from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin, StackedInline

from .models import ShowcaseItem, ShowcaseText


class ShowcaseTextInline(StackedInline):
    model = ShowcaseText
    extra = 0
    min_num = 1
    max_num = 4


@admin.register(ShowcaseItem)
class ShowcaseItemAdmin(ModelAdmin):
    list_display = ["preview", "__str__", "kind", "held_on", "attendees", "order", "is_published"]
    list_display_links = ["preview", "__str__"]
    list_editable = ["order", "is_published"]
    list_filter = ["kind", "is_published"]
    inlines = [ShowcaseTextInline]

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("texts")

    @admin.display(description="Image")
    def preview(self, item):
        if not item.image:
            return "-"
        return format_html(
            '<img src="{}" alt="" width="96" loading="lazy">',
            reverse("showcase_admin_image", args=[item.pk]),
        )
