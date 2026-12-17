"""Public pages: the Library, one document (web and PDF), and the Programme page."""

import hashlib

from django.conf import settings
from django.core.cache import cache
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone, translation
from django_ratelimit.decorators import ratelimit

from apps.audit.services import client_ip

from . import pdf
from .markup import parse
from .models import Document, Engagement, EngagementPhoto, Kind
from .stats import programme_stats

PDF_RATE = "300/h"  # per client IP; a classroom shares one, and repeat downloads are cached


def current_language() -> str:
    return (translation.get_language() or settings.LANGUAGE_CODE).split("-")[0]


def pick_text(texts):
    """The row in the visitor's language, else English, else None."""
    by_language = {text.language: text for text in texts}
    return by_language.get(current_language()) or by_language.get("en")


def published():
    return Document.objects.filter(is_published=True).prefetch_related("texts")


def library_index(request):
    selected = request.GET.get("type", "")
    documents = published()
    if selected in Kind.values:
        documents = documents.filter(kind=selected)
    else:
        selected = ""
    rows = [(doc, pick_text(doc.texts.all())) for doc in documents]
    return render(
        request,
        "library/index.html",
        {
            "rows": [(doc, text) for doc, text in rows if text],
            "kinds": Kind.choices,
            "selected": selected,
        },
    )


def _document_context(slug) -> dict:
    document = get_object_or_404(published(), slug=slug)
    text = pick_text(document.texts.all())
    if text is None:
        raise Http404
    scheme = "http" if settings.DEBUG else "https"
    return {
        "doc": document,
        "text": text,
        "blocks": parse(text.body),
        "url": f"{scheme}://{settings.SITE_DOMAIN}/library/{document.slug}/",
        "untranslated": text.language != current_language(),
        "PROGRAMME_NAME": settings.PROGRAMME_NAME,
        "PROGRAMME_SHORT": settings.PROGRAMME_SHORT,
    }


def document_view(request, slug):
    return render(request, "library/document.html", _document_context(slug))


def _client_key(group, request) -> str:
    return client_ip(request) or "unknown"


@ratelimit(group="library-pdf", key=_client_key, rate=PDF_RATE)
def document_pdf(request, slug):
    context = _document_context(slug)
    doc, text = context["doc"], context["text"]
    stamp = f"{doc.pk}:{text.pk}:{doc.updated_at}:{text.updated_at}:{current_language()}"
    key = "library:pdf:" + hashlib.sha256(stamp.encode()).hexdigest()
    body = cache.get(key)
    if body is None:
        body, _fetcher = pdf.render(context)
        cache.set(key, body, 3600)
    response = HttpResponse(body, content_type="application/pdf")
    name = f"{settings.PROGRAMME_SHORT}-{doc.slug}-{text.language}.pdf"
    response["Content-Disposition"] = f'attachment; filename="{name}"'
    return response


def past_engagements():
    return Engagement.objects.filter(is_published=True, held_on__lte=timezone.localdate())


def programme(request):
    events = past_engagements().prefetch_related("texts", "photos")
    rows = [(event, pick_text(event.texts.all())) for event in events]
    return render(
        request,
        "library/programme.html",
        {
            "stats": programme_stats(),
            "events": [(e, t) for e, t in rows if t],
            "reached": sum(e.attendees or 0 for e, t in rows if t),
        },
    )


def engagement_photo(request, pk):
    photo = get_object_or_404(EngagementPhoto, pk=pk, engagement__in=past_engagements())
    try:
        handle = photo.image.open("rb")
    except FileNotFoundError:
        raise Http404 from None
    response = FileResponse(handle, content_type="image/jpeg")
    response["Cache-Control"] = "public, max-age=300"
    return response
