"""The checklist a responder follows on the case page, per incident type.

Short UI versions of the SOPs in docs/helpdesk/sops.md. Step keys are stable (ticks refer to them);
the text is translatable. The responder guides; the victim files (cybercrime.gov.in sends the OTP to
the victim's own phone).
"""

from django.utils.translation import gettext_lazy as _

from .models import IncidentType

_COMMON_START = [
    ("contact", _("Call back, confirm first name and that they are safe to talk")),
    ("no_secrets", _("Tell them: never share OTP, PIN, password or card number, even with us")),
]
_COMMON_END = [
    ("refs_recorded", _("Record the reference numbers the victim received")),
    ("next_steps", _("Explain what happens next and when you will call again")),
]

_MONEY = [
    ("call_1930", _("Victim calls 1930 now (golden hour); note the acknowledgement number")),
    ("bank_block", _("Victim calls the bank or wallet to block the account, card or UPI")),
    ("ncrp_file", _("Guide the victim to file on cybercrime.gov.in from their own phone")),
    ("evidence", _("Victim keeps screenshots: transaction ID, UTR, sender number, chat")),
]

_STEPS = {
    IncidentType.UPI_FRAUD: _MONEY,
    IncidentType.BANK_CARD_FRAUD: _MONEY,
    IncidentType.SHOPPING_FRAUD: _MONEY,
    IncidentType.INVESTMENT_JOB_SCAM: [
        ("stop_paying", _("Victim stops all further payments, even 'release fees'")),
        *_MONEY,
    ],
    IncidentType.SEXTORTION: [
        ("reassure", _("Reassure: it is not their fault; do not pay; do not ask to see images")),
        ("stop_contact", _("Victim stops replying, does not delete the chat, blocks after saving")),
        ("stopncii", _("Explain StopNCII.org (adults) or NCMEC Take It Down (under 18)")),
        ("platform_report", _("Victim reports the account on the platform")),
        ("ncrp_women", _("Guide filing on cybercrime.gov.in (women/child section if it fits)")),
        ("escalate_minor", _("If a minor or threat to life: escalate to coordinator and call 112")),
    ],
    IncidentType.THREAT_BLACKMAIL: [
        ("safety", _("Check immediate safety; if in danger call 112")),
        ("evidence", _("Victim saves messages, numbers and profile links")),
        ("platform_report", _("Victim reports and blocks on the platform")),
        ("ncrp_file", _("Guide the victim to file on cybercrime.gov.in")),
    ],
    IncidentType.ACCOUNT_HACKED: [
        ("recover", _("Walk through the platform's official recovery page")),
        ("passwords", _("Victim changes passwords and turns on two-step verification")),
        ("warn_contacts", _("Victim warns contacts not to send money to the hacked account")),
        ("ncrp_file", _("If money was asked or lost: guide filing on cybercrime.gov.in")),
    ],
    IncidentType.FAKE_PROFILE: [
        ("evidence", _("Victim saves the fake profile link and screenshots")),
        ("platform_report", _("Victim reports impersonation on the platform")),
        ("warn_contacts", _("Victim warns contacts about the fake profile")),
        ("ncrp_file", _("If misused for fraud or threats: guide filing on cybercrime.gov.in")),
    ],
    IncidentType.ATTEMPT_ONLY: [
        ("check_loss", _("Confirm nothing was paid, installed or shared")),
        ("chakshu", _("Suggest reporting the number on Sanchar Saathi (Chakshu)")),
        ("block", _("Victim blocks the number or sender")),
    ],
    IncidentType.OTHER: [
        ("understand", _("Understand what happened; re-classify if another type fits")),
        ("coordinator", _("If unsure, ask the coordinator")),
    ],
}


def steps_for(incident_type: str):
    return [*_COMMON_START, *_STEPS.get(incident_type, _STEPS[IncidentType.OTHER]), *_COMMON_END]


def step_keys(incident_type: str) -> set[str]:
    return {key for key, _label in steps_for(incident_type)}
