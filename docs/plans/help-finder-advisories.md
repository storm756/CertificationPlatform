# Plan: Help finder and public advisories

Objective 5.2 (public advisories) and the HOD's "describe an incident and get places to report it".
Two public sections, no sign-in, in English, Hindi, Marathi and Gujarati.

## Pages

| URL | Page |
| --- | --- |
| `/help/what-happened/` | "What happened to you?": 12 illustrated incident cards |
| `/help/what-happened/<slug>/` | Urgency, first steps, where to report, evidence, what not to do, "Get help from a First Responder" (`/help/request/`, built in another PR) |
| `/advisories/` | Advisory cards with topic filters (plain links, work without JavaScript) and New / Updated tags |
| `/advisories/<slug>/` | How it works, Warning signs, What to do, Where to report, source credit |
| `/advisories/<slug>/share.png` | 1080×1350 share image for WhatsApp, drawn server-side in the reader's language (Pillow + the fonts we already host) |

## Urgency

The colours mean what the Module 4 film teaches:
**Red** someone's safety is at risk (112) · **Amber** money lost in the last day, or harm still running (act within the hour) ·
**Yellow** an older loss, a fake profile or harassment (report the same day) · **Green** suspicious, nothing lost (report on Chakshu).
Each badge shows a name and a shape as well as a colour, like the course's triage buttons.

## Files

* `apps/publichelp/`: models, admin, views, urls, `share.py`, `content/*.json`, a loader, a data migration, templates and static files
  (own CSS, one small print script, original SVG illustrations).
* Small additive edits: `INSTALLED_APPS`, `config/urls.py`, two nav links in the header, `/advisories/` in the guardian-wait allow-list
  (a minor waiting for consent must still reach safety pages), `CHANGELOG.md`.
* `tests/test_publichelp.py`.

## Data

* `Channel` (a place to report: phone, link or instruction) + `ChannelText` per language. Every number and link lives here once.
* `Incident` + `IncidentText` per language; `Advisory` + `AdvisoryText` per language (including `reviewed`).
* Lists are one item per line. A missing language falls back to English; a non-English text that is not marked reviewed shows a "draft translation" note.
* The migration loads `content/*.json` once, only for rows that don't exist, so admin edits are never overwritten by a deploy.
  `manage.py load_public_help --update` reloads the files on purpose.
* Admin: edit every language inline, tick *published*, tick *reviewed*, add a video link later.

## Content

All text is written for this site, in our own words. Nothing is copied from I4C or CyberPeace (no reuse licence); advisories credit and link their source.
hi/mr/gu are drafted now for one native-speaker review.

Advisories seeded: the four gaps (CAPTCHA-job recovery, large-print digital-arrest card, padlock checklist, "which reporting option" guide),
plus fake RTO challan APK (CERT-In), UPI "enter your PIN to receive" (CyberPeace), deepfake voice and video calls (CyberPeace),
illegal loan apps (RBI), and lost phone blocking (DoT Sanchar Saathi).

## Verification of numbers and links (checked 16 Dec 2026)

| Item | How it was checked |
| --- | --- |
| Sancharsaathi.gov.in: lost-phone blocking (needs a police report), Chakshu (not for financial fraud or cybercrime) | Read on the official site |
| 1915, 1800-11-4000, WhatsApp 8800001915, 8 am–8 pm | Read on consumerhelpline.gov.in |
| stopncii.org is for images taken at 18+; takeitdown.ncmec.org for under 18 | Read on both sites |
| RBI Ombudsman cms.rbi.org.in, 14448 | Read on cms.rbi.org.in |
| Grievance Appellate Committee gac.gov.in, appeal within 30 days | Read on gac.gov.in |
| CERT-In incident@cert-in.org.in, 1800-11-4949, organisations report within 6 hours | From CERT-In's own PDFs (Directions of 28 Apr 2022, RFC 2350) via search; the live contact page did not load |
| Tele MANAS 14416 | From MoHFW / PIB pages via search; the site's certificate failed in our fetcher |
| sachet.rbi.org.in for illegal loan apps | From RBI / PIB pages via search; the portal returned an empty page to our fetcher |
| RTO challan malware advisory, 17 Mar 2026 | Read on cert-in.org.in |

### For the team to check by hand (could not be verified from the official page)

1. **cybercrime.gov.in renders with JavaScript and our fetcher saw an empty shell.** Open it once and confirm: 1930 is shown, the women/child
   section with anonymous reporting exists, and `https://cybercrime.gov.in/webform/cyber_suspect.aspx` opens *Report Suspect*.
2. **The two I4C PDF links** (TAU-ADV-003 digital arrest, 6 Mar 2025; TAU-ADV-004 CAPTCHA jobs, 8 Apr 2025) returned the same empty shell.
   The links come from the team's gap analysis. Open both and confirm they download.
3. **112** and **Childline 1098** are long-standing national numbers, but no official page confirmed them in this session.
4. **Tele MANAS 14416**, **CERT-In's email and toll-free number** and **sachet.rbi.org.in**: confirmed only at second hand (above). Ring or open each once.
5. **Platform takedown deadlines** (reports say 2 hours for intimate images since Feb 2026) were not confirmed against the Gazette, so the pages
   give **no deadline** and say "report to the platform's grievance officer".

## Not in this PR

* `/help/request/` itself (another session).
* UI-string translations in `locale/*.po` (merged in a later pass, so headings and buttons show in English until then).
* Short videos: each incident and advisory has an empty `video_url` field.
