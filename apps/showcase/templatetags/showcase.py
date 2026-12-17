from django import template

from apps.library.views import current_language, pick_text

from ..models import ShowcaseItem

register = template.Library()


@register.inclusion_tag("showcase/_section.html")
def showcase_section():
    items = ShowcaseItem.objects.filter(is_published=True).prefetch_related("texts")
    cards = [(item, pick_text(item.texts.all())) for item in items]
    return {
        "cards": [(item, text) for item, text in cards if text],
        "language": current_language(),
    }
