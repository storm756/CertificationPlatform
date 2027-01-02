"""Public pages: the help finder and the advisories. No sign-in, nothing is recorded."""

from django.core.cache import cache
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone, translation
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_safe

from apps.core import languages

from . import share
from .models import Advisory, Channel, Incident, Topic

TAG_DAYS = 45

TOPIC_LABELS = {
    Topic.MONEY: _("UPI and money"),
    Topic.JOBS: _("Jobs"),
    Topic.CALLS: _("Calls and messages"),
    Topic.DEEPFAKE: _("Deepfake"),
    Topic.PHONES: _("Phones"),
    Topic.SOCIAL: _("Social media"),
    Topic.SHOPPING: _("Websites and shopping"),
}

# What each colour means, as the Module 4 film teaches it. The shape carries it without colour.
URGENCY = {
    "red": ("■", _("Red"), _("Someone’s safety is at risk. Act now. In danger, call 112.")),
    "amber": ("▲", _("Amber"), _("Urgent. Money or an account is at stake. Act within the hour.")),
    "yellow": ("◆", _("Yellow"), _("Serious, but there is time to do it properly. Report today.")),
    "green": ("●", _("Green"), _("Nothing lost yet. Report it and stay alert.")),
}


def _lines(value: str) -> list[str]:
    return [line.strip() for line in value.splitlines() if line.strip()]


def _language() -> str:
    return (translation.get_language() or "en").split("-")[0]


def _channel_row(channel: Channel, text) -> dict:
    target = channel.target
    label = target.removeprefix("tel:").removeprefix("mailto:").removeprefix("https://")
    external = target.startswith("https://")
    return {
        "name": text.name,
        "detail": text.detail,
        "target": target,
        "label": label.split("/")[0] if external else label,
        "external": external,
        "is_phone": target.startswith("tel:"),
    }


def _channels(keys: list[str], language: str) -> list[dict]:
    found = {c.key: c for c in Channel.objects.filter(key__in=keys).prefetch_related("texts")}
    rows = []
    for key in keys:
        channel = found.get(key)
        text = channel.text_for(language) if channel else None
        if text:
            rows.append(_channel_row(channel, text))
    return rows


def _urgency(level: str) -> dict:
    shape, name, meaning = URGENCY[level]
    return {"level": level, "shape": shape, "name": name, "meaning": meaning}


def tag_for(advisory: Advisory) -> str:
    today = timezone.localdate()
    if advisory.updated_on and (today - advisory.updated_on).days <= TAG_DAYS:
        return "updated"
    if (today - advisory.published_on).days <= TAG_DAYS:
        return "new"
    return ""


def _published(model, slug: str, language: str):
    """The published page and its text in `language` (English if that language is missing)."""
    page = get_object_or_404(model.objects.prefetch_related("texts"), slug=slug, is_published=True)
    text = page.text_for(language)
    if text is None:
        raise Http404
    return page, text


@require_safe
def incident_list(request):
    language = _language()
    cards = [
        {"slug": i.slug, "art": i.art, "text": text, "urgency": _urgency(i.urgency)}
        for i in Incident.objects.filter(is_published=True).prefetch_related("texts")
        if (text := i.text_for(language))
    ]
    return render(request, "publichelp/incident_list.html", {"cards": cards})


@require_safe
def incident_detail(request, slug):
    language = _language()
    incident, text = _published(Incident, slug, language)
    context = {
        "incident": incident,
        "text": text,
        "draft_translation": text.language != "en" and not text.reviewed,
        "urgency": _urgency(incident.urgency),
        "steps": _lines(text.steps),
        "evidence": _lines(text.evidence),
        "avoid": _lines(text.avoid),
        "channels": _channels(incident.channels, language),
    }
    return render(request, "publichelp/incident_detail.html", context)


@require_safe
def advisory_list(request):
    language = _language()
    topic = request.GET.get("topic", "")
    advisories = Advisory.objects.filter(is_published=True).prefetch_related("texts")
    if topic in Topic.values:
        advisories = advisories.filter(topics__contains=[topic])
    else:
        topic = ""
    cards = [
        {"advisory": a, "text": text, "tag": tag_for(a)}
        for a in advisories
        if (text := a.text_for(language))
    ]
    context = {"cards": cards, "topic": topic, "topics": TOPIC_LABELS.items()}
    return render(request, "publichelp/advisory_list.html", context)


@require_safe
def advisory_detail(request, slug):
    language = _language()
    advisory, text = _published(Advisory, slug, language)
    context = {
        "advisory": advisory,
        "text": text,
        "draft_translation": text.language != "en" and not text.reviewed,
        "tag": tag_for(advisory),
        "topics": [TOPIC_LABELS[t] for t in advisory.topics if t in TOPIC_LABELS],
        "how": _lines(text.how),
        "signs": _lines(text.signs),
        "todo": _lines(text.todo),
        "report": _lines(text.report),
        "channels": _channels(advisory.channels, language),
    }
    return render(request, "publichelp/advisory_detail.html", context)


@require_safe
def advisory_share(request, slug):
    # The language is in the query string, so a cached image is never served in another one.
    language = request.GET.get("lang", "en")
    if not languages.is_enabled(language):
        language = "en"
    _advisory, text = _published(Advisory, slug, language)
    with translation.override(text.language):
        png = _cached_png(text)
    response = HttpResponse(png, content_type="image/png")
    response["Content-Disposition"] = f'attachment; filename="{slug}-{text.language}.png"'
    response["Cache-Control"] = "public, max-age=300"
    return response


def _cached_png(text) -> bytes:
    content = "\x1f".join([text.title, text.summary, text.todo])
    key = f"publichelp:share:{text.language}:{share.digest(content)}"
    png = cache.get(key)
    if png is None:
        png = share.render_png(text.title, text.summary, _lines(text.todo))
        cache.set(key, png, 24 * 3600)
    return png


CYVACH_REPO = "https://github.com/storm756/CyVach---Offline-SMS-Fraud-Shield"
# trusttrace.net.in sends X-Frame-Options: DENY, so it is linked, not embedded.
TRUSTTRACE_URL = "https://trusttrace.net.in/"


def tools(request):
    """Free tools from the programme (objective 5.2: the open-source prototype)."""
    context = {"cyvach_repo": CYVACH_REPO, "trusttrace_url": TRUSTTRACE_URL}
    return render(request, "publichelp/tools.html", context)
