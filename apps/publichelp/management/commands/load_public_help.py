from django.apps import apps
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.publichelp.loader import load


class Command(BaseCommand):
    help = "Load the help finder and advisories from apps/publichelp/content/."

    def add_arguments(self, parser):
        parser.add_argument(
            "--update",
            action="store_true",
            help="Also overwrite existing entries (and admin edits to them) with the files.",
        )

    def handle(self, *args, **options):
        with transaction.atomic():
            count = load(lambda name: apps.get_model("publichelp", name), update=options["update"])
        self.stdout.write(f"{count} entries loaded.")
