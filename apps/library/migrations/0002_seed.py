from django.db import migrations

from apps.library.seed import load


def seed(apps, schema_editor):
    load(apps.get_model("library", "Document"), apps.get_model("library", "DocumentText"))


class Migration(migrations.Migration):
    dependencies = [("library", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
