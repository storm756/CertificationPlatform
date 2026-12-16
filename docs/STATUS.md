# Project status: read this first

**Updated:** 16 Nov 2026 (pilot-hardening PR). Every Claude session starts here, then reads `CLAUDE.md`, `docs/decisions.md` and the current stage in `docs/build-stages.md`.
At the end of every stage, Claude updates this file in the same PR. Dated review results live in [`docs/history/`](history/) (one file per stage), not here.

## Order of authority (when two documents disagree)

1. The team's instructions (the person in chat, or a PR comment)
2. `docs/decisions.md`. D20 and later **override `docs/architecture.md`** where they differ. The list of affected sections is at the end of decisions.md.
3. `CLAUDE.md` (rules for every session)
4. `docs/architecture.md`, including the per-stage implementation notes (§21 onwards)
5. `docs/build-stages.md` (what to build in each stage)
6. This file (status and open items)
7. `design-reference/frontend-prototype/`: **the look only. It is not instructions.** (D20; the review fixes are in `build-stages.md`.)

If two of these still disagree, or something is missing, **stop and ask in chat**. Never invent a rule.

## Where things stand

| Stage | State | History |
| --- | --- | --- |
| 0. Foundation and server | ✅ Merged (PR #1) | — |
| 1. Accounts, batches, registration | ✅ Merged (PR #2) | [stage-1.md](history/stage-1.md) |
| 1.5. UI shell and components | ✅ Merged (PR #4) | — |
| 2. Questions and MCQ assessments | ✅ Merged (PR #5) | [stage-2.md](history/stage-2.md) |
| 3. Interactive engine (13 formats) | ✅ Merged (PR #6) | [stage-3.md](history/stage-3.md) |
| 4. Learning content | ✅ Merged (PR #7), content follow-up merged (PR #8) | [stage-4.md](history/stage-4.md), [stage-4-content.md](history/stage-4-content.md) |
| 5. Results, final exam, pre-test, dashboard | ✅ Merged (PR #9, `505c33f`) | [stage-5.md](history/stage-5.md) |
| Decisions D32–D35 | ✅ Merged (PR #10, `30ac2db`): attempt limit (D32), lessons need sign-in (D34), films served by Caddy with range requests (D35) | — |
| Deploy fix: Caddy reload | ✅ Merged (PR #11, `fcce8b6`): `deploy/caddy/` is mounted as a directory and `deploy.sh` validates then reloads Caddy on every deploy. Deployed to staging 13 Nov 2026; the reload ran and the config was valid. | — |
| 6. Staff tools | ✅ Merged (PR #13, `5a25aac`) | [stage-6.md](history/stage-6.md) |
| 7. Certificates | ✅ Merged (PR #14, `ccb7ec6`). Built to D36 with the **placeholder** design; no real certificate may be approved until the signature images, final design and emblem are in (see below). | [stage-7.md](history/stage-7.md) |
| Fix: per-client rate limits | ✅ Merged (PR #15, `057c67b`). `/learn/check` and the block endpoint are limited per signed-in user, the mentor reset link per client IP (X-Forwarded-For). Before this, Caddy's address made each limit one site-wide bucket. Caddy 2.11 was checked: it replaces a client-sent X-Forwarded-For, so the left-most entry is the real client. This holds only while nothing else (a CDN, another proxy) sits in front of the edge Caddy; if that changes, set `trusted_proxies` and revisit `client_ip`. | — |
| 8. Multilingual | ✅ Merged (PR #16, `a7d0b93`). UI catalogues and course translations are **drafts** until the team reviews them; assessments show reviewed lines only (D24). | [stage-8-progress.md](history/stage-8-progress.md) |
| 9. Landing page and public pages | ✅ Merged (PR #17, `ab4e136`). Landing, privacy, terms, grievance, help, 404/500, favicon and social image; draft legal text; people section is a placeholder until consent. | [stage-9-progress.md](history/stage-9-progress.md) |
| Stage 9 follow-up: sample certificate | ✅ Merged (PR #18, `efc611a`). The landing page's certificate image was the old prototype (old name, AICTE and NCSRC logos). Replaced by `static/img/certificate-sample.png`, rendered from the real template by `manage.py certificate_sample`; **re-run it whenever the certificate template changes**. | CHANGELOG 2026-11-14 |
| 10a. Launch hardening: headers, rate limits, edge Caddy, monitoring, runbook | ✅ Merged (PR #19, `44053ea`); **not deployed**. CSP from Django, rate limits per real client with the wait shown (allauth had the PR #15 proxy bug too), `deploy.sh edge`, scrubbed Sentry + heartbeat pings + disk check, `docs/runbook.md`. **Needs the person-only steps below before launch.** | [stage-10-progress.md](history/stage-10-progress.md) |
| 10b. Playwright journeys and load test | ✅ Merged (PR #20, `1dea940`). `e2e/`: journeys 1–16 (17 is the restore drill), `e2e_seed` / `e2e_clean`, a new CI `e2e` job; `loadtest/`: locust, 60 learners take the final, `loadtest_seed`; the `/admin/` redirect-loop fix. **The runs on staging are person-only (below).** | [stage-10-progress.md](history/stage-10-progress.md) |
| Pilot fixes (after the first prod deploy) | ✅ Merged (PR #21, `daa46de`): staff 403 and admin preview, staff catalogue, header and admin switch, reset-limit message, `SUPPORT_EMAIL`, email naming, leadership photos, `remove_test_learner`, import-report fix, runbook fixes. | [architecture §34](architecture.md) |
| Security audit (Nov 2026) | ✅ Merged and deployed (15 Nov 2026): #22 H1 random seed credentials, H2 Pillow 13; #23 M1–M3 and L1; #25 staging behind a Caddy login. H3: the final has 3 attempts on prod and staging. L2 is fixed in the pilot-hardening PR; L3–L9 stay open (report). | [security-audit-2026-11.md](security-audit-2026-11.md) |
| Pilot hardening (before Batch 1) | 🟡 PR from `pilot-hardening` (not merged, not deployed): Staff tools menu closes properly; one-time links masked in logs and Docker log rotation (L2); `LANGUAGES_ENABLED` (English only on prod for Batch 1); admin per-batch learner CSV (gain, hours); Build gate-chip publish check; `_raw_percent` warning; runbook §1.4 gotcha, §3.4 server restore drill, §8.1 staging mail, §9.1 monitoring click-by-click. **Needs on deploy:** `deploy.sh edge` (compose.edge.yml changed), then staging, then prod with `LANGUAGES_ENABLED=en` added to prod's `app.env`. | [architecture §35](architecture.md) |
| Fix: interactive scenarios not shown (26 Nov 2026) | 🟡 PR from `claude/scene-fix` (not merged, not deployed). The question panel, staff preview and part preview now draw `scene` (52 real questions were unanswerable); generic numbered titles lose the number. Template and projection only: no migration, open attempts unaffected. **Deploy:** staging, check Module 1 Part B, then prod. Open gap: Sort bin descriptions were dropped at import (2 mixed-set questions). | [architecture §36](architecture.md) |
| Citizen help desk (objective 5.4) | 🟡 PR from `claude/citizen-help-desk-af5e87` (not merged, not deployed). `apps/helpdesk`: public request + tracking, responder / coordinator desk, SOPs, drills. **Needs on deploy:** migrate (seeds districts), give `HelpdeskMember` roles in the admin, run the drills on staging first. **Open for the lead:** money lost > 6 h ago is Amber (my choice); legal review of the consent text. | [architecture: Citizen help desk](architecture.md) |
| Public Library and Programme page (16 Dec 2026) | 🟡 PR from `claude/library-programme-624e63` (not merged, not deployed). Ten documents in 4 languages; hi/mr/gu show "Draft translation" until ticked reviewed in the admin. No command needed on deploy: the migration publishes them. **For a person:** read the unverified points in [plans/library-programme.md](plans/library-programme.md) and the three guides before launch. | [architecture](architecture.md) |

Earlier table and open items: [status-2026-11-12.md](history/status-2026-11-12.md).

**Live addresses.**
* **After Stage 10b (the lead and a reviewer, outside the repo, 14 Nov 2026).** Prod is live at `cyberfirstresponse.io` on `1dea940`: the course was published with `publish_ccfr_course` (9 MP4 films) and exam sets B and D were imported; releasing them and assigning a set to each batch (OPEN, 1CCFR-SAKEC) is the lead's job in the admin. The first prod deploy stopped at the backup upload because `app.env` had the backup block twice and `RCLONE_CONFIG_B2_TYPE` held a key id; fixed on the server (the stop-on-backup-failure behaviour is right and stays; the correct block is in runbook 10.1). The runbook's `sudo chown` line was wrong (the `deploy` user has no sudo): fixed. `import_draft_translations --apply` failed on a report file owned by another uid: fixed in this PR. Brevo email is live (DKIM, DMARC `p=none`, sender `no-reply@cyberfirstresponse.io`, SMTP key rotated); the domain's DNS is in a different Hostinger account from the VPS; `*@cyberfirstresponse.io` is forwarded to the team by ImprovMX, so `support@` is a real address. Two admin accounts exist and a third (the HOD) is being added. **Decisions:** free for now; English only for the pilot; **films stay MP4, D35 stands, no YouTube switch for now** (the lead decides when new films arrive); the lead finalises the certificate design and signatures; a privacy notice and terms (with under-18 consent options) are drafted and wait for legal review, so the live privacy and terms pages are not changed. **Still on the lead's side:** VPS restart, branch protection, monitoring sign-ups, a restore drill, journeys and the load test on staging, and optionally cleaning `SITE_NAME` out of prod `app.env`.
* (Older note) Staging `https://staging.cyberfirstresponse.io` was **deployed on 13 Nov 2026 at `fcce8b6`**; since then it was brought to `1dea940` with the course loaded and Sets B and D released. (Stage 5 code, D32–D35, Caddy validated and reloaded). Checked after: `/healthz/` and `/register/` return 200, `/learn/` goes to sign-in. It is a clean install with **no course loaded**: next the person loads the private course inputs (handoff notes §2–§3), creates an admin with 2FA, and checks a learner flow and a film. The server also reports "System restart required".
* Production `https://cyberfirstresponse.io` is **live** (14 Nov 2026, `1dea940`); see the first bullet.

**Local course database.** The full course (55 readings, 509 live questions with hints, 18 graded parts, 9 films and handouts) exists only in local Docker databases and the private `content-data/`. On the lead's PC it is Compose project `csfr-restore` (restored 13 Nov 2026). Never `down -v` it.

## Open items owned by people, not code

| Item | Owner | Until then |
| --- | --- | --- |
| **35 fresh final-exam questions**: Set B **+18** (M1 +2, M2 +3, M3 +1, M4 +3, M5 +2, M6 +2, M7 +2, M8 +1, M9 +2), Set D **+17** (M1 +2, M2 +3, M3 +1, M4 +3, M5 +2, M6 +2, M7 +2, M9 +2). Single-choice, 1 mark, never met in a module quiz, practice or lesson check (D19, D31). Rejected reused IDs: [stage-5.md](history/stage-5.md). | Teammate A (content team) | **Not needed for the pilot** (lead, 14 Nov 2026): the pilot uses Sets B and D as released; these questions and the 4 sets the lead asked for come later as **new draft sets** (D31). Teammate A first researches how similar certifications build their exams (blueprints, question styles, difficulty). |
| **Sets B and D in the teammate's local database were released on 12 Nov with fillers from Sets A and C** (50 questions each, 18 pre-test). **Decided by the lead (14 Nov 2026): the pilot final uses the existing Sets B and D as released, fillers included; that is the approval of the fillers.** A released paper is fixed, so the fresh questions come later as a **new draft set** (D31). | Lead + Teammate A | Settled for the pilot. Staging and production have no sets yet: release B and D there (`import_final_sets`, Stage 5). |
| **Set D's surplus Module 8 question** (6 fresh for 5 places): hold one in reserve, or the owner approves a blueprint change. Blueprint is 6/6/5/6/6/6/5/5/5 = 50; changing it needs the owner. | Repo owner / content team | One row held in `reserve`. |
| Module 8 page note "the crosswords stay in English" (D33): reviewed Hindi, Marathi and Gujarati wording | Teammate B + reviewers | Built in Stage 8 as `note:m8-crosswords-english`. Shows in English until a reviewer approves each language (Admin → Translations). |
| Final wording for privacy, terms and grievance (the officer, address, reply times) and the guardian-consent method (DPDP). The help page and FAQ text should be read by the team too. | CyberPeace legal | Built in Stage 9 as placeholders marked "Draft" on `/privacy/`, `/terms/`, `/grievance/`. |
| **Do not approve any real learner's certificate until the signature images, the final design and the emblem are in.** Each PDF is fixed at issue (D36). | Lead + every mentor | Mentors and admins see a warning while signatures are missing or `CERTIFICATE_DESIGN_FINAL` is off. Keep auto-issue off. |
| The 3 signature images (transparent PNG): Dr. Nilakshi Jain, Dr. Bhavesh Patel, Maj. Vineet Kumar. **Never in git** (public repo). | Lead | A person copies them to `media/private/signatures/signature-1.png` … `-3.png` on the server (architecture §29). Until then names print over a blank line. |
| The final certificate design | Lead | A placeholder in the look of `cert-front.jpg`. The swap is a template-only PR (`templates/certificates/pdf/certificate.html`), then set `CERTIFICATE_DESIGN_FINAL = True`, and in the same PR re-run `python manage.py certificate_sample --out static/img/certificate-sample.png` so the landing page shows the new design. |
| CCFR's own emblem (header, landing page, certificate) | Lead | `.brand-emblem` in `templates/components/header.html` and the certificate's emblem slot show "CCFR" in text. |
| Check the printed college / department name and the signatory order on the sample PDF | Lead + HOD | Printed as agreed in D36: "Department of Cyber Security, Shah & Anchor Kutchhi Engineering College (SAKEC), in collaboration with CyberPeace Foundation"; Jain · Patel · Kumar. |
| Optional: an official programme hours figure, if hours should be printed | Lead | No hours are printed (D36); the snapshot keeps each learner's hours. |
| NSQF level and credits, once approved by the competent authority | Lead | The certificate says they are shown after approval. An admin turns `nsqf_approved` on in Admin → Certificate settings (new issues only). |
| ~~Is the programme free?~~ **Decided by the lead (14 Nov 2026): free for now.** The landing page's "Free, sign in to learn" and "It is free" stay. If fees are ever introduced, remove both wordings and their translation drafts. | — | — |
| ~~Consent~~ **Given by all three (lead, 14 Nov 2026; order Patel, Jain, Kumar; no links).** Copy the photos (`bhavesh-patel.jpg`, `nilakshi-jain.jpg`, `vineet-kumar.webp`) to `PEOPLE_PHOTO_DIR` on the server and set `PEOPLE_CONSENT_GIVEN=1`. Photos never go in git. | Lead | The landing page shows a placeholder card (Stage 9). |
| Module 10 capstone materials | Programme team | Module 10 shows Coming soon (D26). **Lead, 14 Nov 2026: it waits; it stays "Coming soon" for the pilot.** |
| Reviewed translations: lesson text, the 324 corrected-table drafts, the 509 hints (hi/mr/gu), Marathi and Gujarati film captions | Teammate B + reviewers | **Lead, 14 Nov 2026: English only is acceptable for the pilot; this stays open but does not block it.** Lessons show draft translations with a tag. Assessments show only lines a reviewer approved in the app, English otherwise (D24). **The hint workbook has no Hindi, Marathi or Gujarati hints filled in yet**, so hints stay English. Films have English and Hindi captions. |
| Review the UI catalogues (`locale/*/django.po`, 746 strings per language). All are drafts (`draft: needs review`): 167 from the prototype, the rest drafted in Stages 8 and 9 (88 new in Stage 9 for the landing and public pages). Edit in Rosetta, download, commit in a PR. | Teammate B + reviewers | The site shows the drafts. Open, but not blocking the pilot (lead, 14 Nov 2026). |
| Grant reviewers: give each reviewer the permission for their language ("Reviewer: Hindi", "Reviewer: Marathi", "Reviewer: Gujarati") and translators "Translator: upload translation sheets" in the admin. | Lead | Only superusers can review. |
| `_framework-labels-verify.csv` has its columns shifted one to the left (English under `id`). The importer copes, but the team's next copy should be fixed. | Teammate B | Imported correctly. |
| Lines the importer could not match to the live course: `content-data/outputs/translation-import-report.csv` (private). Mostly the old jumbled booklet tables and framework labels that are UI strings. | Teammate B | Not imported. |
| ~~YouTube IDs (D18)~~ | — | **Cancelled (lead, 14 Nov 2026): films stay MP4, D35 stands.** The IDs the lead uploaded are not used. |
| **Edge Caddy: one-time move (Stage 10a built the fix, merged).** `deploy.sh staging` and `deploy.sh prod` no longer touch Caddy; `deploy.sh edge` installs one fixed config into `/srv/csfr/edge/` from `main`. Until a person runs it once, the running Caddy still uses the config from whichever checkout deployed last. | A person with server access | `docs/runbook.md` §1.1. Until then deploy staging and prod from the same ref. |
| Staging deploy and course load; branch protection on `main` (PR + green CI, no force pushes) | A person with server / GitHub access | Nothing new is visible on staging. |

## Launch checklist (people only, D29)

Claude prepared these in Stage 10a/10b; a person does them, in this order. Tick them here (in a PR) as they are done.

1. [ ] PR 10a is merged (#19). On the server: `deploy/deploy.sh edge` once (the one-time move, `docs/runbook.md` §1.1), then `deploy.sh staging` from `main` (after 10b is merged this also brings the `/admin/` fix and the seed commands).
2. [ ] Reboot the VPS ("System restart required") at a quiet time; check both `/healthz/`.
3. [ ] Branch protection on `main` (PR + green CI, no force pushes).
4. [ ] Load the course onto staging from the private inputs (`docs/runbook.md` §7), create an admin with 2FA, release the exam sets, open a test batch, run the smoke test (§1.3).
5. [ ] (Does not block a pilot: English only is acceptable, lead 14 Nov 2026.) Stage 8 steps on staging: reviewer permissions and the draft translation import (`docs/runbook.md` §1.2).
6. [ ] Monitoring accounts: a Sentry project per environment (DSN into `app.env`), an uptime monitor on both `/healthz/`, heartbeat checks (`TASKS_PING_URL`, `BACKUP_DB_PING_URL`, `BACKUP_MEDIA_PING_URL`, `DISK_PING_URL`) and the disk-check cron line (`docs/runbook.md` §9; click-by-click in §9.1). Keep an offline copy of every `app.env` / `db.env` (§4).
7. [ ] Merge 10b and deploy it to staging, then run the 16 Playwright journeys (`docs/runbook.md` §8.1, `e2e/README.md`) and the 60-learner load test (§8.2, `loadtest/README.md`; pass line p95 under 1 s) against staging, each followed by its clean command; record the results in `docs/history/`. Journeys 2 and 3 need e-mail and are checked by hand on staging.
8. [ ] The timed restore drill from a real backup (`docs/runbook.md` §3.1), by a person holding the age key; record the times. A shorter check before Batch 1: §3.4 (newest prod dump into a throwaway database on the server, row counts, then deleted).
9. [ ] The content and people items in the open-items table above. **For the pilot (lead, 14 Nov 2026) these do not block it: the 35 fresh final questions and the Set B/D fillers (Sets B and D go as released), Module 10 (stays Coming soon), reviewed translations (English only is acceptable).** The lead supplies the certificate assets and the legal text, so these stay open: legal text, reviewed translations, signatures, final certificate design, emblem, photo consent.
10. [ ] The lead's security audit; fixes come back to Claude as a PR. **Report done (15 Nov 2026):** merge `security-fixes`, do the H3 settings, run the server checks in §6 of the report.
11. [ ] Deploy prod (`deploy.sh prod`, after a green staging), load the course the same way, create the real batches. The lead signs Stage 10 off.

## Design calls still in force

One line each; the reasoning and check results are in `docs/history/`. Tell the lead if one looks wrong.

**Stage 1.** Public allauth sign-up is closed (`/accounts/signup` → `/register`). · Archived batches never accept registrations. · The email-budget alert fires at 150 a day. · A guardian consent link lasts 14 days; one consent tick. · `purge_unverified` (daily, 03:00 IST, `tasks` service) deletes accounts unverified after 7 days or still `pending_guardian` 7 days after the link expired. · Mentor "move learner": no batch → 400, a batch outside `batches_for(mentor)` → 403 + `access.denied`.

**Stage 2.** `validate_part()` blocks a part whose counted marks would exceed 100; `publish_part()` is the only way to set `is_published`. · `Module` 1–9 are counted, 10 is the uncounted capstone. · XLSX import is all-or-nothing and errors count data rows. · Option ids are internal; the browser gets random per-attempt tokens; scores are stored with `round1()`. · An auto-submitted attempt counts like a submitted one. · "Saved" needs the server's `X-Answer-Saved`; an expired session keeps the answer and saves it after sign-in. · The result page never shows option text, not even the learner's own pick. · htmx 2.0.4 is vendored without eval or inline styles.

**Stage 3.** Legacy markup is flattened to plain text; hotspot art is rasterised to a PNG with numeric regions. · The legacy mixed set (18) is practice and a `ProgrammeAssessment(kind="mock")`; mixed questions with no module go to Module 10. · Crosswords are practice-only except Module 8's graded Part B (D26). · Interactive questions need no PC tag. · A blank answer never triggers a safety gate; an untouched item scores 0 at submission; the result says right / partly right / not quite plus the hint.

**Stage 4.** ~~Lessons are readable without signing in~~: withdrawn by D34. · Inline interactions come from the module's own material; reveal and myth-or-fact answers stay on the server until asked. · `/learn/check` accepts only live practice-pool MCQs used by a published unit. · Minors write no `TimeLog`. · ~~The Caddy CSP allows `script-src https://www.youtube.com` everywhere~~: since Stage 10a only on a lesson with a YouTube film. · Grant `content.publish_unit` in the admin to make a "Content publisher". · Legacy PDF-extraction fragments await the content team's review. · `publish_ccfr_course` loads the course from private inputs (preview without `--apply`); it has no automated test.

**Stage 5.** Exam sets B and D, one per batch, assigned by an admin and frozen per learner at the first programme exam (D31); released papers are fixed in the app and the database. · Go-live: `import_final_sets --source <xlsx>` (preview), `--apply`, then Admin → Exam sets → Check → Release, then pick the set on each batch. · A counted module with no published counted part keeps the final locked ("Course setup is incomplete"). · Combined results use unrounded question-level marks; the mean uses stored one-decimal attempt scores. · The pre-test prompt shows once after the first sign-in; "Later" goes to My progress. · The final shows overall % and bands; the pre-test the score only. · A question shown in any non-final attempt can't move into the final pool. · ~~`eligible` ignores certificates until Stage 7~~: Stage 7 counts them. · The practice mock (D26) has no page yet.

**D32–D35 (this PR).** Every started attempt counts towards a limit; an attempt in progress always resumes; the pre-test takes no limit. · Signed-out GETs under `/learn/` go to sign-in and back; signed-out POSTs get 403. · Handout PDFs live in `apps/content/data/handouts/`, not `static/`. Captions (`static/captions/`) are still public static files. · Behind Caddy, `MEDIA_ACCEL_REDIRECT=1` and Caddy sends `/learn/media/<id>/` files from the read-only media volume.

**Stage 8.** UI strings are gettext (.po, Rosetta); course content is the `Translation` table with stable keys (§30). · A line is used only while its English still has the hash it was translated from; otherwise English. · Learning pages show drafts with a tag; assessments, hints, part names and practice checks show reviewed lines only (D24). · Translations are a display copy of the question; scoring and tokens use the stored version. · A reviewer never reviews their own upload or a stale line. · XLSX import is all-or-nothing. · Crosswords and the certificate stay English (D33, D36). · Rosetta edits on a server are lost at deploy: download and PR.

**Stage 7.** Certificate numbers `CCFR-<year>-<batch centre code>-<serial>` from one global sequence; a failed issue skips a serial. · Auto-issue runs after the learner's own submit only; a stale auto-submit never issues (the learner waits for approval). · "Awaiting approval" lists every eligible learner with no certificate, whatever the switch says. · "Approve all" issues at most 15 per click. · "Completed on" is the date the result was achieved. · A revoke blocks a new certificate unless the admin ticks "allow a new certificate". · Revoked verify pages show no name. · The verify page is limited to 30 checks per 10 minutes per client IP. · Signatories live in settings; signature images in `media/private/signatures/`. · Guard A: a warning, not a block. · D37: certificate names in English letters only (sign-up and mentor edits); an older name that breaks it is held back until a mentor corrects it. The test fixtures and `tools/seed_e2e.py` now use letters-only names.

**Stage 10a.** CSP comes from Django; Caddy adds headers only where a response has none. · The YouTube player script only on a lesson that embeds a YouTube film; `/admin/` and `/rosetta/` have their own policy. · Rate limits are per user, per batch (sign-up) or per real client IP, never `key="ip"`; allauth uses `ALLAUTH_TRUSTED_PROXY_COUNT = 1` behind Caddy. · Sign-up 90 per batch per 10 min; sign-ins 90 a minute per network; failed sign-ins 30 a minute per network and 5 per 5 min per email (lead, 14 Nov 2026). · Every limit answers 429 and says how long to wait. · `deploy.sh staging` and `deploy.sh prod` never touch Caddy; `deploy.sh edge` does. · Claude's auto-mode guard blocks `deploy.sh` even locally, so the edge script was tested step by step by hand; a person should run it once against a scratch `CSFR_ROOT` (the PR says how). · Heartbeat URLs, the DSN and the disk check are off until a person sets them.

**Pilot fixes.** An admin opening an assessment gets a read-only preview that writes nothing; a mentor never sees exam questions, only a friendly page. · Staff links live in one "Staff tools" menu, with "Admin dashboard" for `is_staff` and "Back to site" in the admin. · A second reset request the same day says a link was already sent, the same for unknown addresses. · The email subject prefix and sender name are always "CCFR". · Prod folds Gmail `+tags`, so only one plus-address test learner can exist at a time; `remove_test_learner` removes it (runbook 10.2).

**Pilot hardening.** `LANGUAGES` stays complete; `LANGUAGES_ENABLED` limits what visitors see (one language = no switcher; a switched-off choice is kept and served as English). · One-time tokens are masked in every log, including Sentry. · The learner CSV's gain is the same knowledge gain as the Report (points on the shared pre-test questions, pre-test vs first final); hours are engaged time for adults, nominal for under-18s. · A Build gate chip may be offered but never be a slot's answer.

**Stage 10b.** The journeys, the seed and the load test use **invented data only**, marked by address (`@e2e.example.com`, `@load.example.com`), batch (`E2E-*`, `LT-01`), part (`E2E-J *`), question (`E2EJ-*`), exam set (`E2EJ`) and sandbox module 91; the commands refuse anything but dev and staging and never edit existing rows. · A released exam set and question versions are fixed by triggers, so `e2e_clean` needs the database owner to remove them (on staging use the owner helper); otherwise they stay, inert. · CI runs the journeys on pull requests only, on an empty database with an invented course. · Journeys 2 and 3 read e-mail from Mailpit and are skipped without `MAILPIT_URL`, so on staging they are done by hand. · Journey 15 changes the module 1 mark split for a few seconds and puts it back: run it when no learner is using staging. · A signed-in learner or mentor who opens `/admin/` gets a 403 (was an endless redirect). · The load test pass line counts the exam requests only; sign-in is reported apart.

## How to work with Claude on this project (the shared account)

1. **One stage = one fresh session.** If a session gets long or the usage limit is near, stop where the tests pass, commit, push, and start a new
   session with: *"Read docs/STATUS.md and continue Stage N from where the branch is."* The docs are the memory, not the chat.
2. **Choose the model before starting** (the model picker in the app, or `/model` in the terminal):

   | Stages | Model |
   | --- | --- |
   | 2 (MCQ assessments), 3 (interactive engine), 5 (results), 7 (certificates), or any security or scoring bug | **Opus** |
   | 1 finish items, 1.5, 4, 6, 8, 9, 10 | **Sonnet** |

3. **Plan first.** Paste the stage's prompt and ask for a short plan (files and steps). Check it against `build-stages.md`, then let it build.
4. **Never run two sessions on the account at once** on heavy build days.
5. **If a stage is too big**, split it into two PRs ("Stage 4a", "Stage 4b"). Never leave `main` broken.
6. **At the end of every stage**, Claude updates this file (the progress table and open items) in the same PR.
7. **Claude never merges, never deploys, and never pushes to `main`.** `.claude/settings.json` blocks those commands, and branch protection backs it up.
   A person reviews and merges, and a person runs the deploy. CI must be green before review.
8. **Every PR has screenshots** of its new or changed pages at 390px and 1366px, made with the screenshot script from Stage 1.5.

## Access and data you'll need (ask the lead)

* **GitHub:** collaborator access to `storm756/CertificationPlatform`, signed in on your machine.
* **VPS:** your own SSH key for the `deploy` user (steps in the handoff README, "Getting deploy access"). Only a person runs deploys. Claude doesn't.
* **Secrets:** they already live on the server in `/srv/csfr/<env>/*.env`. You don't need copies. Never paste them into a Claude chat or into git.
* **Legacy content** (`docs/legacy-sources.md`): copy what you need from the old repo `storm756/csfr_Project` into `content-data/legacy/` **now**. That repo
  will be deleted before the first batch (D22).
* **Prototype data:** the prototype's `data/` folder (question data and `data/i18n/*.js` draft translations) goes into `content-data/prototype/`. Never into git.
* **Team content** (question sheets, video IDs, reviewed translations): from the private shared drive into `content-data/`.
* **Local tools:** Docker Desktop (dev stack and tests), Git, and Node (the engine bundle in Stage 3, screenshots and accessibility checks).
