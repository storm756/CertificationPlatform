"""Load the homepage showcase and the Programme timeline from a folder of photos.

    manage.py load_showcase /path/to/photos

The folder holds one subfolder per institution. What is loaded, and with which text, is listed in
apps/showcase/content.py; any other file in the folder is ignored. Rows this command made before
are left exactly as they are (including edits made in the admin), so it is safe to run again.
"""

from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from PIL import Image

from apps.library.models import Engagement, EngagementPhoto, EngagementText
from apps.showcase.content import EVENTS, PRESS
from apps.showcase.models import Kind, ShowcaseItem, ShowcaseText


class Command(BaseCommand):
    help = __doc__

    def add_arguments(self, parser):
        parser.add_argument("folder", type=Path)

    def handle(self, *args, **options):
        folder = options["folder"]
        self.check_files(folder)
        made = 0
        with transaction.atomic():
            for event in EVENTS:
                made += self.load_event(folder, event)
            for clipping in PRESS:
                made += self.load_press(folder, clipping)
        self.stdout.write(self.style.SUCCESS(f"Done. {made} new rows."))

    def check_files(self, folder):
        """Every photo must be present and readable before anything is written."""
        names = [name for event in EVENTS for name in event["files"]]
        names += [clipping["file"] for clipping in PRESS]
        problems = []
        for name in names:
            try:
                with Image.open(folder / name) as picture:
                    picture.verify()
            except (OSError, SyntaxError) as error:
                problems.append(f"  {name}: {type(error).__name__}")
        if problems:
            raise CommandError("Nothing was loaded. Check these files:\n" + "\n".join(problems))

    def image(self, path):
        return ContentFile(path.read_bytes(), name="source.jpg")

    def load_event(self, folder, event):
        made = 0
        key = event["key"]
        if not Engagement.objects.filter(source_key=key).exists():
            engagement = Engagement.objects.create(
                source_key=key,
                held_on=event["held_on"],
                programme_type=event["programme_type"],
                attendees=event["attendees"],
            )
            for language, (_name, _town, _caption, title, venue, note) in event["texts"].items():
                EngagementText.objects.create(
                    engagement=engagement, language=language, title=title, venue=venue, note=note
                )
            for name in event["files"][:3]:
                EngagementPhoto.objects.create(
                    engagement=engagement, image=self.image(folder / name)
                )
            self.stdout.write(f"timeline  {key}")
            made += 1
        if not ShowcaseItem.objects.filter(source_key=key).exists():
            texts = {code: row[:3] for code, row in event["texts"].items()}
            self.create_item(folder / event["files"][0], event, Kind.PHOTO, texts)
            made += 1
        return made

    def load_press(self, folder, clipping):
        if ShowcaseItem.objects.filter(source_key=clipping["key"]).exists():
            return 0
        self.create_item(folder / clipping["file"], clipping, Kind.PRESS, clipping["texts"])
        return 1

    def create_item(self, path, data, kind, texts):
        item = ShowcaseItem.objects.create(
            source_key=data["key"],
            kind=kind,
            image=self.image(path),
            held_on=data["held_on"],
            attendees=data.get("attendees"),
            order=data["order"],
        )
        for language, (name, town, caption) in texts.items():
            ShowcaseText.objects.create(
                item=item, language=language, name=name, town=town, caption=caption
            )
        self.stdout.write(f"showcase  {data['key']}")
