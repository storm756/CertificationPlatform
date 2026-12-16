"""Load the public content once. Rows that already exist (and any admin edits) are left alone."""

from django.db import migrations


def load_content(apps, schema_editor):
    from apps.publichelp.loader import load

    load(lambda name: apps.get_model("publichelp", name))


class Migration(migrations.Migration):
    dependencies = [("publichelp", "0001_initial")]

    operations = [migrations.RunPython(load_content, migrations.RunPython.noop)]
