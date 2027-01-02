"""The public Library and Programme page."""

import io
from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from apps.library import markup, pdf, seed, stats, views
from apps.library.models import (
    Document,
    DocumentText,
    Engagement,
    EngagementPhoto,
    EngagementText,
)

pytestmark = pytest.mark.django_db

LANGUAGES = ["en", "hi", "mr", "gu"]


def test_migration_seeds_ten_documents_in_four_languages():
    assert Document.objects.count() == 10
    for document in Document.objects.all():
        assert sorted(t.language for t in document.texts.all()) == sorted(LANGUAGES)


def test_seeding_again_keeps_admin_edits():
    text = DocumentText.objects.get(document__slug="triage-escalation", language="en")
    text.title = "Edited in the admin"
    text.save()
    seed.load(Document, DocumentText)
    text.refresh_from_db()
    assert text.title == "Edited in the admin"
    assert DocumentText.objects.count() == 40


def test_translations_have_the_same_structure_as_the_english():
    for document in Document.objects.all():
        texts = {t.language: t for t in document.texts.all()}
        shape = [b["kind"] for b in markup.parse(texts["en"].body)]
        for code in LANGUAGES:
            assert [b["kind"] for b in markup.parse(texts[code].body)] == shape, (
                document.slug,
                code,
            )


@pytest.mark.parametrize("code", LANGUAGES)
def test_fraud_guide_follows_the_2026_directions(code):
    body = DocumentText.objects.get(document__slug="money-lost-to-fraud", language=code).body
    for needed in ["RBI/2026-27/167", "76M", "76Q", "45", "60", "25,000"]:
        assert needed in body


def test_fraud_guide_has_none_of_the_old_time_limits():
    body = DocumentText.objects.get(document__slug="money-lost-to-fraud", language="en").body
    for old in ["working days", "90 days", "10 days"]:
        assert old not in body


def test_policy_briefs_are_marked_preliminary():
    briefs = Document.objects.filter(kind="brief")
    assert briefs.count() == 3
    assert all(b.preliminary for b in briefs)


def test_index_is_public_and_filters_by_type(client):
    page = client.get(reverse("library"))
    assert page.status_code == 200
    assert len(page.context["rows"]) == 10
    notes = client.get(reverse("library"), {"type": "note"})
    assert {doc.kind for doc, _ in notes.context["rows"]} == {"note"}
    assert len(client.get(reverse("library"), {"type": "nonsense"}).context["rows"]) == 10


@pytest.mark.parametrize("code", LANGUAGES)
def test_document_page_is_served_in_the_visitors_language(client, settings, code):
    settings.LANGUAGES_ENABLED = LANGUAGES
    client.cookies[settings.LANGUAGE_COOKIE_NAME] = code
    page = client.get(reverse("library_document", args=["money-lost-to-fraud"]))
    assert page.status_code == 200
    assert page.context["text"].language == code
    assert b"creativecommons.org/licenses/by/4.0/" in page.content


def test_missing_language_falls_back_to_english(client, settings):
    settings.LANGUAGES_ENABLED = LANGUAGES
    DocumentText.objects.filter(language="gu").delete()
    client.cookies[settings.LANGUAGE_COOKIE_NAME] = "gu"
    page = client.get(reverse("library_document", args=["triage-escalation"]))
    assert page.context["text"].language == "en"
    assert page.context["untranslated"]


def test_unpublished_document_is_hidden_everywhere(client):
    Document.objects.filter(slug="triage-escalation").update(is_published=False)
    assert client.get("/library/triage-escalation/").status_code == 404
    assert client.get("/library/triage-escalation/pdf/").status_code == 404
    assert b"triage-escalation" not in client.get("/library/").content


def test_doi_is_shown_only_when_set(client):
    url = "/library/triage-escalation/"
    assert b"doi.org" not in client.get(url).content
    Document.objects.filter(slug="triage-escalation").update(doi="10.5281/zenodo.123")
    assert b"https://doi.org/10.5281/zenodo.123" in client.get(url).content


def test_admin_text_cannot_inject_markup(client):
    DocumentText.objects.filter(document__slug="triage-escalation", language="en").update(
        body="## <script>alert(1)</script>\n\n[x](javascript:alert(1)) **<img src=x onerror=1>**"
    )
    html = client.get("/library/triage-escalation/").content.decode()
    assert "<script>alert(1)" not in html
    assert "<img src=x" not in html
    assert 'href="javascript:' not in html


def test_markup_blocks():
    blocks = markup.parse("> warn: Stop\n> - one\n> - two\n\n1. a\n2. b\n\n[ ] done")
    assert [b["kind"] for b in blocks] == ["callout", "ol", "check"]
    assert blocks[0]["tone"] == "warn"
    assert blocks[0]["blocks"][0]["kind"] == "ul"


@pytest.mark.parametrize("code", LANGUAGES)
def test_pdf_renders_with_our_fonts_only(code):
    context = views._document_context("preserving-evidence")
    context["text"] = context["doc"].texts.get(language=code)
    context["blocks"] = markup.parse(context["text"].body)
    body, fetcher = pdf.render(context)
    assert body.startswith(b"%PDF")
    assert fetcher.refused == []


def test_pdf_download(client):
    response = client.get("/library/money-lost-to-fraud/pdf/")
    assert response.status_code == 200
    assert response["Content-Type"] == "application/pdf"
    assert "attachment" in response["Content-Disposition"]


def make_event(days_ago, published=True, title="Workshop at a college"):
    event = Engagement.objects.create(
        held_on=timezone.localdate() - timedelta(days=days_ago), is_published=published
    )
    EngagementText.objects.create(engagement=event, language="en", title=title, note="A note.")
    return event


def test_programme_page_no_longer_shows_the_timeline(client):
    make_event(10, title="Past event")
    html = client.get(reverse("programme")).content.decode()
    assert "Past event" not in html
    assert "Learners registered" in html


def test_the_menu_no_longer_links_the_programme_page(client):
    html = client.get(reverse("home")).content.decode()
    assert reverse("programme") not in html


def test_admin_validation_refuses_a_future_date():
    event = Engagement(held_on=timezone.localdate() + timedelta(days=1))
    with pytest.raises(ValidationError):
        event.full_clean()


def upload_with_exif():
    out = io.BytesIO()
    exif = Image.Exif()
    exif[0x010F] = "SecretCamera"
    Image.new("RGB", (40, 20), "red").save(out, "JPEG", exif=exif)
    return SimpleUploadedFile("IMG_1.jpg", out.getvalue(), content_type="image/jpeg")


def test_photos_lose_their_exif_and_follow_their_event(client, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    event = make_event(3)
    photo = EngagementPhoto.objects.create(engagement=event, image=upload_with_exif())
    with photo.image.open("rb") as stored:
        assert b"SecretCamera" not in stored.read()
    assert "IMG_1" not in photo.image.name
    url = reverse("engagement_photo", args=[photo.pk])
    response = client.get(url)
    assert response.status_code == 200
    b"".join(response.streaming_content)
    Engagement.objects.filter(pk=event.pk).update(is_published=False)
    assert client.get(url).status_code == 404


def test_stats_count_learners_and_issued_certificates(make_user):
    make_user()
    make_user()
    make_user(role="mentor")
    numbers = stats.programme_stats()
    assert numbers["learners"] == 2
    assert numbers["certified"] == 0
    assert numbers["gain"] is None


def test_gain_needs_ten_learners():
    assert stats.mean_gain([Decimal("20")] * 9) is None
    assert stats.mean_gain([Decimal("20")] * 9 + [Decimal("30")]) == Decimal("21.0")


def test_nav_links_the_library_but_not_the_programme_page(client):
    html = client.get(reverse("help")).content.decode()
    assert 'href="/library/"' in html
    assert 'href="/programme/"' not in html
