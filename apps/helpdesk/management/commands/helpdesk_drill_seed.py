"""Seed invented help-desk cases for a tabletop drill (docs/helpdesk/drills/). Staging/dev only.

    python manage.py helpdesk_drill_seed --pack upi        # or --pack sextortion
    python manage.py helpdesk_drill_seed --clear           # remove every drill case

Refuses unless HELPDESK_DRILLS_ALLOWED is on (dev and staging settings only, never prod).
"""

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.helpdesk import services
from apps.helpdesk.models import Case, District, IncidentType, WhenHappened

# Invented people. Phone numbers use the 0000 range that no Indian mobile has.
PACKS = {
    "upi": [
        (
            "Drill-Asha",
            IncidentType.UPI_FRAUD,
            True,
            WhenHappened.LT_1H,
            "Got a 'refund' link, entered UPI PIN, Rs 18,000 gone. (Drill)",
        ),
        (
            "Drill-Ravi",
            IncidentType.UPI_FRAUD,
            True,
            WhenHappened.H1_6,
            "Paid a fake electricity bill agent on a call. (Drill)",
        ),
        (
            "Drill-Meena",
            IncidentType.INVESTMENT_JOB_SCAM,
            True,
            WhenHappened.D1_7,
            "Telegram task job, paid 'release fee' three times. (Drill)",
        ),
        (
            "Drill-Imran",
            IncidentType.ATTEMPT_ONLY,
            False,
            WhenHappened.LT_1H,
            "Caller said KYC expires today, I hung up. (Drill)",
        ),
    ],
    "sextortion": [
        (
            "Drill-Karan",
            IncidentType.SEXTORTION,
            False,
            WhenHappened.H1_6,
            "Video call recorded, they want money or will send to family. (Drill)",
        ),
        (
            "Drill-Priya",
            IncidentType.THREAT_BLACKMAIL,
            False,
            WhenHappened.H6_24,
            "Ex-friend threatening to post morphed photos. (Drill)",
        ),
        (
            "Drill-Sam",
            IncidentType.ACCOUNT_HACKED,
            False,
            WhenHappened.H6_24,
            "Instagram taken over, asking my friends for money. (Drill)",
        ),
    ],
}


class Command(BaseCommand):
    help = "Create (or --clear) invented help-desk cases for a tabletop drill. Never on prod."

    def add_arguments(self, parser):
        parser.add_argument("--pack", choices=sorted(PACKS))
        parser.add_argument("--clear", action="store_true")
        parser.add_argument("--district", default="mumbai")

    def handle(self, *args, **options):
        if not getattr(settings, "HELPDESK_DRILLS_ALLOWED", False):
            raise CommandError("Drill data is allowed on dev and staging only. Refusing.")
        if options["clear"]:
            deleted = Case.objects.filter(is_drill=True).delete()[0]
            self.stdout.write(f"Removed {deleted} drill row(s).")
            return
        if not options["pack"]:
            raise CommandError("Give --pack or --clear.")
        district = District.objects.filter(slug=options["district"]).first()
        if district is None:
            raise CommandError(f"No district {options['district']!r}.")
        for n, (name, kind, lost, when, text) in enumerate(PACKS[options["pack"]]):
            case, _token = services.create_case(
                is_drill=True,
                first_name=name,
                phone=f"000000{n:04d}",
                phone_consent=True,
                description=text,
                district=district,
                incident_type=kind,
                money_lost=lost,
                happened=when,
                language="en",
            )
            self.stdout.write(f"{case.number}  {case.severity:<6}  {kind}")
