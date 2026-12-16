"""Pilot districts (mostly Mumbai). Admins add more in the admin; the slug `mumbai` is the default."""

from django.db import migrations

DISTRICTS = [
    ("mumbai", "Mumbai", 1),
    ("mumbai-suburban", "Mumbai Suburban", 2),
    ("thane", "Thane", 3),
    ("palghar", "Palghar", 4),
    ("raigad", "Raigad (Navi Mumbai, Panvel)", 5),
    ("pune", "Pune", 6),
    ("other-maharashtra", "Elsewhere in Maharashtra", 90),
    ("outside-maharashtra", "Outside Maharashtra", 99),
]


def seed(apps, schema_editor):
    District = apps.get_model("helpdesk", "District")
    for slug, name, sort in DISTRICTS:
        District.objects.get_or_create(slug=slug, defaults={"name": name, "sort": sort})


class Migration(migrations.Migration):
    dependencies = [("helpdesk", "0001_initial")]

    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
