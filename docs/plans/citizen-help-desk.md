# Plan: citizen help desk (objective 5.4)

Citizens who were hit by a cyber incident ask for help; certified First Responders (CCFR holders the
admin has made responders) call them back and guide them to report it **themselves**.

## What gets built

New app `apps/helpdesk` (own models, views, templates in `templates/helpdesk/`, CSS in
`static/css/helpdesk.css`). Shared files touched additively only: `INSTALLED_APPS`, one `include`
in `config/urls.py`, one setting per env file, one job in `apps/core/periodic.py`, `CHANGELOG.md`.
No change to `accounts.Role`: helpdesk membership is its own model, so no accounts migration.

| Piece | Where |
| --- | --- |
| `District`, `HelpdeskMember` (responder / coordinator, districts), `Case`, `CaseEvent`, `CaseReference`, `ChecklistTick`, `CaseFeedback` | `models.py` |
| Severity, SLA, status transitions, who-may-see-what | `rules.py` (plain functions) |
| Redaction (digit runs, OTP/PIN phrases), refusing card / Aadhaar-like references | `privacy.py` |
| SOP checklists per incident type (short UI strings) | `sops.py` |
| Case creation, claim, status change, wipe after 90 days | `services.py` |
| Public: consent → form → case number + secret link; track by number + last 4 phone digits or link; feedback | `views_public.py` |
| Responder queue, case page, coordinator overview (reassign / escalate) | `views_desk.py` |
| Drill seed, staging/dev only | `management/commands/helpdesk_drill_seed.py` |
| SOPs, drill packs, roadmap | `docs/helpdesk/` |

## Rules (as given in the task)

* Severity: RED = money lost in the last 6 hours; AMBER = sextortion / blackmail / threats;
  YELLOW = account hacked or fake profile; GREEN = an attempt with no loss.
  **Open choice, flagged in the PR:** money lost more than 6 hours ago is AMBER (still urgent for
  the bank, but the 1930 "golden hour" has passed).
* First-contact SLA: RED 1 h, AMBER 4 h, YELLOW 24 h, GREEN 72 h, from case creation.
* Statuses: new → claimed → in progress → referred / escalated → closed; closed → reopened.
* Responders never file for the victim; the platform only links to 1930 / cybercrime.gov.in and
  records the numbers the victim got.

## Privacy

* Minimum data: first name, district, type, short text, when, language; phone only with a separate
  callback consent tick. Consent version and time stored on the case.
* No upload field anywhere; any request with files is refused (400). Text fields warn and redact
  runs of 8+ digits and numbers after "OTP / PIN / CVV / password".
* References: free-form IDs, but a 12-digit Aadhaar-shaped or Luhn-valid card number is refused.
* Phone shown only to the assigned responder and coordinators. Queue rows show no name or phone.
* Daily job wipes name, phone, text, notes, references and feedback comment 90 days after close;
  keeps type, severity, district, timings, rating (anonymous stats).
* Every desk view and change, and every citizen track view, is audited with IDs only.
* Desk users must have TOTP (they see citizen data) and an issued certificate (responders).
* Secret tracking link: only the SHA-256 is stored; the link is shown once.
* Spam: per-IP rate limit, honeypot field, signed time trap (form must take ≥ 3 s). No CAPTCHA.

## Predicted bugs (checked by tests)

1. Case number or token derived from position / sequential id → guessable. Use `secrets`.
2. Tracking by number + last digits brute-forced → rate limit per IP and constant reply.
3. Redaction eats the NCRP acknowledgement number (14 digits) → references are not redacted, only
   checked for card / Aadhaar shape.
4. A responder opening a case of another district by URL → 403 + audit.
5. Wipe job re-wiping or touching open/reopened cases → filter on `closed_at` and `wiped_at`.
6. Reopen keeps the old `closed_at` → wiped while open. Reopen clears `closed_at`.
7. SLA "overdue" shown after first contact → overdue only while `first_contact_at` is empty.
8. `?incident=` with an unknown slug → ignored, not a 500.
9. Drill seed run on prod → refuses unless `HELPDESK_DRILLS_ALLOWED` (dev / staging only).
10. `/help/` FAQ route clashes with the include → `help/` stays exact, include is for subpaths.
