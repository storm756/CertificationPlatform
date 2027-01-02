"""The public help finder and advisories (objective 5.2)."""

import io
import re
from datetime import timedelta

import pytest
from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from apps.accounts.models import UserStatus
from apps.publichelp import loader, views
from apps.publichelp.models import (
    Advisory,
    AdvisoryText,
    Channel,
    Incident,
    IncidentText,
    Topic,
    validate_target,
)

pytestmark = pytest.mark.django_db
LANGS = ["en", "hi", "mr", "gu"]


@pytest.fixture(autouse=True)
def content():
    # The data migration loads this too; loading here keeps the tests independent of test order.
    loader.load(lambda name: apps.get_model("publichelp", name))


def get(client, path, lang="en"):
    client.cookies[settings.LANGUAGE_COOKIE_NAME] = lang
    return client.get(path)


def test_seed_has_12_incidents_and_9_advisories_in_four_languages():
    assert Incident.objects.filter(is_published=True).count() == 12
    assert Advisory.objects.filter(is_published=True).count() == 9
    for page in [*Incident.objects.all(), *Advisory.objects.all(), *Channel.objects.all()]:
        assert set(page.texts.values_list("language", flat=True)) == set(LANGS), page


def test_every_language_has_the_same_number_of_items():
    for kind in ("incidents", "advisories"):
        for item in loader.read(kind):
            english = item["texts"]["en"]
            for lang in LANGS[1:]:
                for field in loader.LIST_FIELDS & english.keys():
                    assert len(item["texts"][lang][field]) == len(english[field]), (
                        item["slug"],
                        lang,
                        field,
                    )


def test_every_channel_key_exists_and_has_a_safe_target():
    keys = set(Channel.objects.values_list("key", flat=True))
    for page in [*Incident.objects.all(), *Advisory.objects.all()]:
        assert set(page.channels) <= keys, page
    for channel in Channel.objects.all():
        validate_target(channel.target)


@pytest.mark.parametrize("bad", ["javascript:alert(1)", "http://example.com", "data:text/html,x"])
def test_unsafe_targets_are_refused(bad):
    from django.core.exceptions import ValidationError

    with pytest.raises(ValidationError):
        validate_target(bad)


@pytest.mark.parametrize("lang", LANGS)
def test_every_page_opens_signed_out_in_every_language(client, lang):
    paths = [reverse("incident_list"), reverse("advisory_list")]
    paths += [reverse("incident_detail", args=[i.slug]) for i in Incident.objects.all()]
    paths += [reverse("advisory_detail", args=[a.slug]) for a in Advisory.objects.all()]
    for path in paths:
        response = get(client, path, lang)
        assert response.status_code == 200, path
        html = response.content.decode()
        assert f'<html lang="{lang}"' in html
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", html), path
        assert not re.search(r"<[a-z][^>]*\sstyle=", html), path


@pytest.mark.parametrize("lang", LANGS)
def test_text_is_shown_in_the_readers_language(client, lang):
    text = IncidentText.objects.get(incident__slug="money-lost", language=lang)
    html = get(client, "/help/what-happened/money-lost/", lang).content.decode()
    assert text.title in html


def test_a_missing_language_falls_back_to_english(client):
    IncidentText.objects.filter(incident__slug="lost-phone", language="gu").delete()
    html = get(client, "/help/what-happened/lost-phone/", "gu").content.decode()
    assert "My phone is lost or stolen" in html


def test_draft_translations_say_so_until_reviewed(client):
    path = "/help/what-happened/money-lost/"
    assert 'class="ph-draft"' in get(client, path, "hi").content.decode()
    assert 'class="ph-draft"' not in get(client, path, "en").content.decode()
    IncidentText.objects.filter(incident__slug="money-lost", language="hi").update(reviewed=True)
    assert 'class="ph-draft"' not in get(client, path, "hi").content.decode()


def test_incident_page_has_urgency_steps_reporting_and_the_request_button(client):
    html = client.get("/help/what-happened/money-lost/").content.decode()
    assert "ph-urgency--amber" in html
    assert 'href="tel:1930"' in html and 'href="https://cybercrime.gov.in/"' in html
    assert 'href="/help/request/"' in html
    for heading in ("Do this first", "Where to report", "Evidence to keep", "What NOT to do"):
        assert heading in html


def test_advisory_page_has_the_fixed_sections_and_a_source(client):
    html = client.get("/advisories/fake-challan-apk/").content.decode()
    for heading in ("How it works", "Warning signs", "What to do", "Where to report", "Source:"):
        assert heading in html
    assert "cert-in.org.in" in html and "17 March 2026" in html


def test_large_print_is_only_on_the_action_card(client):
    assert "ph-page--large" in client.get("/advisories/digital-arrest-card/").content.decode()
    assert "ph-page--large" not in client.get("/advisories/fake-challan-apk/").content.decode()


@pytest.mark.parametrize(
    "path", ["/help/what-happened/lost-phone/", "/advisories/block-lost-phone/"]
)
def test_unpublished_pages_are_gone(client, path):
    Incident.objects.update(is_published=False)
    Advisory.objects.update(is_published=False)
    assert client.get(path).status_code == 404


def test_unpublished_advisory_has_no_share_image(client):
    Advisory.objects.update(is_published=False)
    assert client.get("/advisories/block-lost-phone/share.png").status_code == 404


def test_topic_filter(client):
    html = client.get("/advisories/?topic=deepfake").content.decode()
    assert "/advisories/deepfake-calls/" in html
    assert "/advisories/block-lost-phone/" not in html
    everything = client.get("/advisories/?topic=nonsense").content.decode()
    assert "/advisories/block-lost-phone/" in everything


def test_every_topic_has_an_advisory():
    for topic in Topic.values:
        assert Advisory.objects.filter(topics__contains=[topic]).exists(), topic


@pytest.mark.parametrize(
    ("published_ago", "updated_ago", "expected"),
    [(3, None, "new"), (45, None, "new"), (46, None, ""), (300, 2, "updated"), (300, 90, "")],
)
def test_new_and_updated_tags(published_ago, updated_ago, expected):
    today = timezone.localdate()
    advisory = Advisory(
        published_on=today - timedelta(days=published_ago),
        updated_on=today - timedelta(days=updated_ago) if updated_ago else None,
    )
    assert views.tag_for(advisory) == expected


@pytest.mark.parametrize("lang", LANGS)
def test_share_image_is_a_whatsapp_sized_png(client, lang):
    response = client.get(f"/advisories/which-reporting-option/share.png?lang={lang}")
    assert response.status_code == 200
    assert response["Content-Type"] == "image/png"
    assert f"-{lang}.png" in response["Content-Disposition"]
    assert Image.open(io.BytesIO(response.content)).size == (1080, 1350)


def test_share_image_for_a_switched_off_language_is_english(client, settings):
    settings.LANGUAGES_ENABLED = ["en"]
    response = client.get("/advisories/which-reporting-option/share.png?lang=hi")
    assert "-en.png" in response["Content-Disposition"]


def test_reloading_keeps_admin_edits_unless_asked_to_update():
    AdvisoryText.objects.filter(advisory__slug="block-lost-phone", language="en").update(
        title="Edited in the admin"
    )
    call_command("load_public_help", stdout=io.StringIO())
    text = AdvisoryText.objects.get(advisory__slug="block-lost-phone", language="en")
    assert text.title == "Edited in the admin"
    call_command("load_public_help", "--update", stdout=io.StringIO())
    text.refresh_from_db()
    assert text.title == "Ten minutes now saves you if your phone is stolen"


def test_header_links_to_both_sections(client):
    html = client.get("/").content.decode()
    assert 'href="/help/what-happened/"' in html and 'href="/advisories/"' in html


@pytest.mark.parametrize("path", ["/help/what-happened/digital-arrest/", "/advisories/"])
def test_a_minor_waiting_for_guardian_consent_can_still_read_them(client, learner, path):
    learner.status = UserStatus.PENDING_GUARDIAN
    learner.save(update_fields=["status"])
    client.force_login(learner)
    assert client.get(path).status_code == 200


# --- Tools page and the approve-all admin action ---------------------------------------------


@pytest.mark.parametrize("lang", LANGS)
def test_tools_page_opens_and_links_to_cyvach(client, lang):
    response = get(client, reverse("tools"), lang)
    assert response.status_code == 200
    assert views.CYVACH_REPO in response.content.decode()
    assert views.TRUSTTRACE_URL in response.content.decode()


def _run_action(user, queryset):
    from unittest.mock import MagicMock

    from django.test import RequestFactory

    from apps.publichelp.admin import approve_translations

    request = RequestFactory().post("/admin/")
    request.user = user
    modeladmin = MagicMock()
    approve_translations(AdvisoryText, "advisory")(modeladmin, request, queryset)
    return modeladmin


def test_superuser_approves_every_language_of_the_selected_advisories():
    from apps.accounts.models import User

    AdvisoryText.objects.update(reviewed=False)
    root = User.objects.create_superuser("root-approve@example.com", "a-long-password-1")
    chosen = Advisory.objects.order_by("pk")[:2]
    _run_action(root, Advisory.objects.filter(pk__in=[a.pk for a in chosen]))
    assert AdvisoryText.objects.filter(advisory__in=chosen, reviewed=False).count() == 0
    assert AdvisoryText.objects.exclude(advisory__in=chosen).filter(reviewed=True).count() == 0


def test_non_superuser_cannot_approve():
    from apps.accounts.models import User

    AdvisoryText.objects.update(reviewed=False)
    staff = User.objects.create_user(
        "staff-approve@example.com", "a-long-password-1", is_staff=True
    )
    _run_action(staff, Advisory.objects.all())
    assert AdvisoryText.objects.filter(reviewed=True).count() == 0
