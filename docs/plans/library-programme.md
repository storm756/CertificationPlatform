# Plan: public Library and Programme page

Objectives 5.2 (policy briefs, technical notes) and 5.3 (public summary). Written 16 Dec 2026.

## What gets built

One new app, `apps/library`, with its own templates, static CSS and seed content. Shared files get
additive lines only: settings (app name), `config/urls.py` (one include), header and footer (two
links), `CHANGELOG.md`.

| Page | URL | Who |
| --- | --- | --- |
| Library, with filters Know your rights / Policy briefs / Technical notes | `/library/`, `?type=guide\|brief\|note` | Public |
| One document: readable page, version, date, How to cite, CC BY 4.0, DOI if set | `/library/<slug>/` | Public |
| The same document as a PDF (WeasyPrint, our fonts only, cached, rate limited) | `/library/<slug>/pdf/` | Public |
| Programme: live numbers and past engagements | `/programme/` | Public |

## Data

* `Document` (kind, version, date, DOI, preliminary flag, published flag) and `DocumentText`
  (one row per language: title, summary, body). English is shown when a language has no row.
* `Engagement` (date, published flag), `EngagementText` (per language: title, briefing note) and
  `EngagementPhoto`. Admin only. A future date is refused in the admin **and** filtered out on the page.
  Photos are re-encoded on upload (no EXIF or GPS) and served only for a published, past entry.
* Bodies are a small Markdown subset parsed into blocks on the server and drawn with autoescaping.
  No raw HTML, no `|safe`, links only to `https://`.
* Seeded by a data migration from `apps/library/content/<slug>/<lang>.md`, so a normal deploy
  publishes the Library with no extra command. Seeding only creates what is missing and never
  overwrites admin edits.

## Numbers on the Programme page

Computed from the database, cached 10 minutes:
learners registered (not disabled), people certified (certificates with status *issued*), languages
the site is served in, and the mean knowledge gain (the existing `results.insights.knowledge_gain`,
shown only once at least 10 learners have both a pre-test and a final, so no one's score can be read off).

## Content (10 documents × en, hi, mr, gu)

* Know your rights: personal data online; problems with an online purchase; money lost to digital fraud.
* Policy briefs, marked **Preliminary: data to follow** (no invented figures, placeholders say so):
  first-hour UPI fraud response; closing the gaps; scaling community first responders.
* Technical notes: preserving evidence; checking a link, APK or QR; account recovery; triage.

Hindi, Marathi and Gujarati texts are drafted by Claude and marked "Draft translation" on the page
until someone ticks *reviewed* in the admin.

## Changes made to the teammate's drafts

* Fraud guide rewritten to the RBI Third Amendment Directions of 24 Jun 2026 (RBI/2026-27/167),
  which apply to transactions **on or after 1 January 2027**. The 3-working-day, 10-working-day and
  90-day text is gone. The guide says that older transactions fall under the earlier rules and to
  ask the bank which apply.
* Added what the new Directions give that the draft lacked: the one-time small-value compensation
  (85% of net loss up to Rs 25,000; loss up to Rs 50,000; report within 5 calendar days; para 76T).
* The 5 days run from the date the fraud **happened**, not from the date it was noticed (para 76M).
* Shadow reversal within 5 days is stated for **credit cards only**; the Directions give no such
  deadline for other payments (para 76R).
* A payment you approved because you were lied to is not automatically an "unauthorised" transaction.

## Source checks (16 Dec 2026)

| Claim | Checked against | Result |
| --- | --- | --- |
| RBI/2026-27/167, effective 1 Jan 2027, 5 calendar days, 45/60 days, burden of proof, card shadow reversal, compensation | Official text, rbi.org.in notification Id 13543 | Confirmed. The section runs 76A–76V; liability paras are 76K–76U. |
| RB-IOS 2026 from 1 Jul 2026, cms.rbi.org.in, free, bank first, 30 days | RBI FAQ and bank copies of the scheme (search excerpts) | Confirmed |
| E-commerce rules 4(5), 4(9), 6(3), 6(4)(b), 7(4) | IBC Laws reproduction of G.S.R. 462(E) | Numbers and substance match; not read on a government site |
| E-commerce Amendment Rules 2026, in force 1 Jan 2027 (sponsored labels, copy of complaint) | Several law-firm and legal-press write-ups | Consistent; gazette not read |
| DPDP rights and Rules 3, 5–16 from May 2027 | Secondary sources only (MeitY returned 403) | 18 months from publication confirmed; **13 May is what most give, some give 14 May** |
| Rule 14: 90 days, grievances | Secondary reproductions of rule 14(3) | Confirmed as the grievance outer limit; commentators note the drafting is loose |
| "Suspect Registry" naming | Secondary guides | The public search on cybercrime.gov.in is **Report and Check Suspect**; the Suspect Registry is I4C's system for banks. Content uses the public name. |

## Could not verify (someone should look before relying on them in print)

1. The text of **G.S.R. 843(E)** and **846(E)** on egazette / MeitY, and so whether the DPDP date is
   13 or 14 May 2027. The guide says "13 May 2027 (some official material counts it as 14 May)".
2. That no amendment moving the DPDP date was notified after roughly Oct 2026 (MeitY had proposed
   bringing it forward in Jan 2026; no notification was found).
3. The e-commerce 2020 rules and 2026 amendment on an official gazette copy.
4. Menu names inside WhatsApp, Gmail, Instagram and UPI apps change between versions; the technical
   notes describe the path and tell the reader to look for the nearest option.

## Tests

Visibility (unpublished, future engagements, photos), filters, language fallback, parser safety,
PDF renders in all four languages with only allowlisted assets, numbers, seed completeness
(10 documents × 4 languages), no old RBI text in the fraud guide.
