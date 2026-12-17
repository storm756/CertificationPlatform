"""The homepage showcase, the Programme timeline's new fields and the load_showcase command."""

from datetime import date
from io import BytesIO, StringIO

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.urls import reverse
from django.utils import translation
from PIL import Image

from apps.library.models import Engagement, EngagementPhoto
from apps.showcase import content
from apps.showcase.models import ShowcaseItem, ShowcaseText

pytestmark = pytest.mark.django_db

LANGUAGES = ["en", "hi", "mr", "gu"]


@pytest.fixture(autouse=True)
def media(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "media"


def upload_with_exif():
    out = BytesIO()
    exif = Image.Exif()
    exif[0x010F] = "SecretCamera"
    Image.new("RGB", (40, 20), "red").save(out, "JPEG", exif=exif)
    return SimpleUploadedFile("IMG_1.jpg", out.getvalue(), content_type="image/jpeg")


def make_item(published=True, kind="photo"):
    item = ShowcaseItem.objects.create(
        kind=kind,
        image=upload_with_exif(),
        held_on=date(2026, 12, 7),
        attendees=68,
        is_published=published,
    )
    for code in LANGUAGES:
        ShowcaseText.objects.create(
            item=item, language=code, name=f"School-{code}", town="Ramtek", caption=f"Line-{code}"
        )
    return item


@pytest.mark.parametrize("code", LANGUAGES)
def test_homepage_shows_the_card_in_each_language(client, settings, code):
    settings.LANGUAGES_ENABLED = LANGUAGES
    make_item()
    client.cookies[settings.LANGUAGE_COOKIE_NAME] = code
    html = client.get(reverse("home")).content.decode()
    assert f"School-{code}" in html
    assert f"Line-{code}" in html
    with translation.override(code):
        heading = translation.gettext("Out in the community")
    assert heading in html
    assert (heading == "Out in the community") == (code == "en")


def test_section_sits_between_the_hero_and_the_facts(client):
    make_item()
    html = client.get(reverse("home")).content.decode()
    assert html.index('class="hero"') < html.index("data-showcase") < html.index('class="facts"')


def test_no_section_without_published_items(client):
    make_item(published=False)
    assert "data-showcase" not in client.get(reverse("home")).content.decode()


def test_unpublished_items_and_their_images_are_hidden(client):
    shown = make_item()
    hidden = make_item(published=False)
    html = client.get(reverse("home")).content.decode()
    assert reverse("showcase_image", args=[shown.pk]) in html
    assert reverse("showcase_image", args=[hidden.pk]) not in html
    assert client.get(reverse("showcase_image", args=[hidden.pk])).status_code == 404
    response = client.get(reverse("showcase_image", args=[shown.pk]))
    assert response.status_code == 200
    b"".join(response.streaming_content)


def test_press_cards_are_labelled(client):
    make_item(kind="press")
    html = client.get(reverse("home")).content.decode()
    assert "show-card--press" in html
    assert "In the press" in html


def test_images_lose_their_exif():
    item = make_item()
    with item.image.open("rb") as stored:
        assert b"SecretCamera" not in stored.read()
    with Image.open(item.image.path) as picture:
        assert not picture.getexif()


def test_admin_preview_is_for_staff_only(client):
    item = make_item(published=False)
    url = reverse("showcase_admin_image", args=[item.pk])
    assert client.get(url).status_code == 302
    admin = get_user_model().objects.create_superuser(
        email="admin@example.org", password="x-Test-pass-123"
    )
    client.force_login(admin)
    # Staff without an authenticator are sent to set one up first; either way it is not public.
    assert client.get(url).status_code in (200, 302)


@pytest.fixture
def photo_folder(tmp_path):
    folder = tmp_path / "photos"
    names = [name for event in content.EVENTS for name in event["files"]]
    names += [clipping["file"] for clipping in content.PRESS]
    for name in names:
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        exif = Image.Exif()
        exif[0x010F] = "SecretCamera"
        Image.new("RGB", (40, 20), "blue").save(path, "JPEG", exif=exif)
    return folder


def load(folder):
    call_command("load_showcase", str(folder), stdout=StringIO())


def counts():
    return (
        ShowcaseItem.objects.count(),
        ShowcaseText.objects.count(),
        Engagement.objects.count(),
        EngagementPhoto.objects.count(),
    )


def test_load_is_idempotent(photo_folder):
    load(photo_folder)
    photos = sum(min(len(event["files"]), 3) for event in content.EVENTS)
    expected = (13, 52, 8, photos)
    assert counts() == expected
    ShowcaseText.objects.filter(item__source_key="press-lokmat", language="en").update(
        caption="Edited in the admin"
    )
    load(photo_folder)
    assert counts() == expected
    assert ShowcaseText.objects.filter(caption="Edited in the admin").count() == 1


def test_load_writes_nothing_when_a_photo_is_missing(photo_folder):
    (photo_folder / content.PRESS[-1]["file"]).unlink()
    with pytest.raises(CommandError, match="Nothing was loaded"):
        load(photo_folder)
    assert counts() == (0, 0, 0, 0)


def test_loaded_photos_lose_their_exif(photo_folder):
    load(photo_folder)
    images = [p.image for p in EngagementPhoto.objects.all()]
    images += [i.image for i in ShowcaseItem.objects.all()]
    for image in images:
        with image.open("rb") as stored:
            assert b"SecretCamera" not in stored.read()


def test_no_gps_stamped_photo_is_listed():
    names = [name for event in content.EVENTS for name in event["files"]]
    for stamped in [
        "5.49.07 PM (1).jpeg",
        "12.53.10 PM (2).jpeg",
        "5.49.06 PM (1).jpeg",
    ]:
        assert not any(name.endswith(stamped) for name in names)


def test_programme_timeline_shows_type_venue_attendees_and_the_total(client, photo_folder):
    load(photo_folder)
    html = client.get(reverse("programme")).content.decode()
    assert "<strong>566</strong>" in html
    assert "people reached" in html
    assert "Master the Trainer" in html
    assert "Ramtek Police Station, Ramtek, District Nagpur" in html
    assert "254 people attended" in html


def test_hidden_events_do_not_count_towards_the_total(client, photo_folder):
    load(photo_folder)
    Engagement.objects.filter(source_key="nagpur-colleges").update(is_published=False)
    assert "<strong>312</strong>" in client.get(reverse("programme")).content.decode()
