# Changelog

## 2026-12-17: "Where we've been" on the homepage, and a Programme timeline

- New `apps/showcase`: photo and press-clipping cards under the homepage hero, managed in the admin
  in four languages. The Programme page's events become a vertical timeline with programme type,
  venue, attendees and a "people reached" total. `manage.py load_showcase <folder>` loads the
  December visits from a folder of photos (photos are not in the repo). Why: show where the
  training has actually happened.
- CI: the base-image pull retries three times and falls back to Docker Hub.

## 2026-12-16: Help finder and public advisories

- New public pages in four languages: "What happened to you?" at /help/what-happened/ (12 incident
  pages with urgency, first steps and where to report) and /advisories/ (9 advisories with topic
  filters and a WhatsApp share image). Objective 5.2. Content is in apps/publichelp and editable in
  the admin; Hindi, Marathi and Gujarati are drafts, marked as such until ticked as reviewed.

## 2026-12-16: Citizen help desk (objective 5.4)

- New `apps/helpdesk`: citizens ask for help at `/help/request/` with DPDP consent and minimum data,
  get a case number and a tracking link; certified responders work cases by district with SOP
  checklists, record 1930 / NCRP references, and coordinators see overdue cases and reassign.
  Why: certified First Responders can now help real citizens, with privacy built in (redaction,
  no uploads, 90-day wipe, audit on every view). SOPs, two tabletop drills and a roadmap in
  `docs/helpdesk/`.

## 2026-12-16: Staff can upload paper test marks

- Batch page → "Upload marks": a template per batch, a preview of every row with name matching,
  then the marks become normal test results (best mark counts) and certificates follow the usual
  rules. Why: the pilot sat some tests on paper. Staff can also correct an unverified email.

## 2026-12-16: Public Library and Programme page

- `/library/`: know-your-rights guides, policy briefs (preliminary) and technical notes, in four
  languages, each with a PDF, version, citation line and CC BY 4.0. `/programme/`: live numbers and
  an admin-managed timeline of past events. Objectives 5.2 and 5.3 from the HOD's list.

## 2026-12-16: Backups: two runs in the same second no longer clash

- The database and media backups each write to a temp file private to the run, and a second
  run in the same second gets its process id in the file name. This stopped deploys whenever
  the backup container restarted ("mv: cannot stat ….dump.age.tmp"). Temp files older than a
  day are cleaned up.

## 2026-12-16: Translation sheets: superusers can approve on upload

- The sheets page has "Approve on upload (superusers only)". Every line in the sheet is saved
  as reviewed by the uploader, skipping the second-person review, for sheets already checked
  live on staging. Stale lines are never approved; the import's audit event records the count.

## 2026-12-16: Seats used counts people added by staff

- A batch's "seats used" now counts everyone a mentor, admin or import added. Only a
  self-registration (it records the sign-up privacy consent) still gives its seat back after
  48 hours unverified. Batch cards no longer show 0 for batches filled by import.

## 2026-12-16: Admin test preview shows translations

- **The admin Preview of a module part, the pre-test and the final now shows the viewer's language**, under the same draft rule as learners (drafts on staging, reviewed only on prod). The part name and the "Module N / Programme exam" labels are translated too. Answers are still never shown.

## 2026-12-15: Homepage counter: registered learners, "Certified First Responders"

- **The homepage number counts registered learners again** (as before 14 Dec) and reads "N+ Certified First Responders", as the programme asked. The "and many more in training" line is removed. Same rounding, minimum and animation.

## 2026-12-14: Homepage counter shows certified first responders

- **The homepage number now counts people holding a valid certificate** (revoked ones excluded, direct certificates included) and reads "N+ certified first responders", with "and many more in training" beneath. Same rounding, 10-minute refresh, animation and minimum of 50. Translated (draft).

## 2026-12-12: Nightly media backup without the films

- **The nightly media backup no longer includes the films** (`*.mp4`), which were most of its ~322 MB and never change. Each film is now encrypted and uploaded **once**, to `media/films/`, and again only if it is replaced. The nightly archive (signatures, photos, issued certificates, handouts) shrinks to a few MB, so the Backblaze bucket stays far under its free 10 GB. Restore steps and the lifecycle table are updated (`media/daily/` 7 days, `media/films/` kept).

## 2026-12-10: Direct certificates: long lists, no duplicates, no grade on page 1

- **Long lists no longer time out.** Uploading now creates everyone first, then issues certificates a few at a time; the page carries on by itself until all are done. If it is closed midway, "Issue the rest" finishes the job.
- **The same person can't be imported twice into a batch**: re-uploading a list skips names already imported there.
- **Page 1 of a direct certificate no longer shows the grade** ("Achievement Category").

## 2026-12-10: Direct certificates from a CSV

- **Mentors and admins can issue certificates to people from a list**, without the course: on a batch, **Direct certificates** takes a CSV (`name`, optional `institution` and `email`), shows how each name will print and flags problems, then creates each person as a learner and issues a normal, numbered, verifiable certificate.
- **People without an email get a placeholder** (`@direct.invalid`), which is never emailed; it can be replaced on the learner's page, after which they can sign in with "Forgot password".
- **Marks are for staff only**: each person gets a random passing overall mark (60–85) shown on their learner page. Their PDF, and the batch's "Download all (ZIP)", is the certificate page only. The full two-page PDF is kept, ready for a "both pages" download later (`DIRECT_CERTIFICATE_FULL_DOWNLOAD`).
- They never appear as stuck or failing on the mentor dashboard, and no test attempts are invented, so statistics stay clean.

## 2026-12-10: Learner counter moves to the right of the hero

- **The counter is now its own card under the route explorer**, in mustard (the "Start certification" colour) with a large number, so it no longer sits among the buttons and pills on the left. The four stage tiles are a little shorter to make room. On phones the card follows the stage panel.

## 2026-12-10: Learner counter on the homepage

- **The hero shows how many learners have joined** ("250+ learners have joined so far"), counting up once when the page opens. The number is real (learners, not mentors, admins or disabled accounts), counted every 10 minutes, rounded down (to 10s under 100, 50s above) and hidden below 50. Without JavaScript or with reduced motion it simply shows the number. Translated in all three languages.

## 2026-12-10: Every word translatable, and live review on staging

- **Staging shows draft translations everywhere, including questions, hints, part names and notes**, so native reviewers can check the whole site live in Hindi, Marathi and Gujarati before anything is approved. A "Review copy" banner says so on every non-English page. Prod keeps D24: assessments show reviewed wording only. Scoring is unchanged: it always uses the stored English body.
- **English that could not be translated now can**: the guardian consent page, the waiting-for-guardian page, the catalogue's MCQ count, the mentor batch, learner and reset-link pages, mentor statuses and stuck-learner reasons, two registration errors and two staff messages. The CSV export keeps English statuses.
- **All 923 site-text lines are drafted in all three languages** (48 new or changed since the last pass), marked "draft: needs review" for Rosetta.

## 2026-12-01: Housekeeping

- **D36 and D37 in `docs/decisions.md` now describe the live certificate.** D36 still said one page with the grade only, the 13 Nov wording, the old titles and a pending emblem; it now records both pages, the final artwork's wording, the certificate-only programme title, marks out of 100, the fixed 60 notional hours, the designer's fonts and colours, what was not reproduced, and what the amendments replaced. D37 records the capital-letter rule from #35.
- **`pypdfium2` 4.30.1 → 5.15.2** (dev only, `certificate_sample --out *.png`). 4.30.1 was yanked from PyPI. The calls we use are unchanged in 5.x; the landing sample renders identically, and 4.30.1's "library is destroyed" warnings are gone.
- **`.fontconfig/` is ignored and the stray copy removed.** It is fontconfig's cache, written to `$HOME`, which is the repo (`/app`) in dev containers.

## 2026-12-01: Certificate names must start with a capital

- **The name preview shows the real case.** The mentor's "check the printed name" and the learner's own certificate page styled the name `text-transform: uppercase`, so a name stored as "khushi" was shown as "KHUSHI" and approved. The certificate printed "khushi", and that PDF is fixed. The preview now shows the name exactly as it will print.
- **A certificate name needs at least one word starting with a capital** (`certificate_name_problem` in `apps/accounts/rules.py`). Registration and the mentor's correct-name form refuse "khushi" and "khushi sharma", and suggest "Khushi Sharma" without applying it. "Ludwig van Beethoven", "van der Berg", "KHUSHI" and "Élodie" still pass: lowercase particles and all-caps are left to the person and the honest preview. Learners who registered a lowercase name earlier are held back at approval with a note, like a name in another script, instead of being printed.
- Not adopted: requiring a surname (single names are common) and title-casing automatically (it gets D'Souza and van der Berg wrong).
- The reworded messages are new UI strings, so Hindi, Marathi and Gujarati show them in English until a translator adds them. Prod serves English only.
- Certificates already issued are unchanged.

## 2026-12-01: Set checks name the same repeated question every time

- **Check sets and Release walk a set's questions in the order they were added** (`ExamSet.members()` is now ordered by id). When two questions in a set share the same text, the later-added one is the one reported as the repeat. Why: the query had no order, so Postgres returned rows in physical order and the message could name either question, which also made `test_release_rejects_the_same_question_twice_under_different_ids` fail now and then in a full test run.
- A question already in two other sets is now always reported against the earliest set code, for the same reason.

## 2026-11-27: Certificates are ready to issue

- **`CERTIFICATE_DESIGN_FINAL` is on.** Mentors and admins no longer see "Not ready for real certificates yet" before approving. Why: the warning named two things, and neither stands any more — the final artwork has landed, and the CCFR emblem it also named is gone rather than pending, since the new page 1 carries the two partner logos and has no emblem slot. The signature images are on the servers, so that half of the guard already passed.
- The guard itself is unchanged and still fires if a signature image goes missing; its test now sets the flag explicitly rather than leaning on the shipped default.

## 2026-11-26: The certificate's final design

- **Page 1 is now the approved artwork**, replacing the placeholder: the joint-offering header, the competency statement, the PREVENT · RECOGNISE · RESPOND · REPORT line, a date-of-issue column beside the three signatures, the achievement-category pill, and "Detailed scorecard overleaf". Why: the placeholder was always meant to be replaced by this one file (D36).
- **Both pages carry the same furniture:** full-size partner logos, no ruled border, and the diagonal band along the foot. The scorecard's four-sided frame and corner flashes are gone, since the artwork has neither.
- **The artwork's rosette seal is not reproduced.** Drawing it from primitives looked worse than leaving it out, and the achievement category is already stated in the pill above the footer, so nothing is lost by dropping it.
- **The certificate states its own programme wording.** `CERTIFICATE_PROGRAMME_TITLE` ("Certificate in Cyber Incident First Response") and `CERTIFICATE_QUALIFICATION` ("Cyber Incident First Responder") are certificate-only. `PROGRAMME_NAME` is untouched and still names the site, the admin, the MFA issuer and the email sender, so nothing outside the printed certificate changes.
- **Maj. Vineet Kumar is "Founder & Global President"**, per the artwork. Signatory order stays Jain · Patel · Kumar (D36); the artwork's Patel-first order was not adopted.
- **The verify code is still printed under the QR.** The artwork shows only a certificate ID, but a certificate number never normalises to a verify code (`apps/certificates/codes.py`), so printing the number alone would have left the page verifiable by scanning only. The code line is kept, small, under "Scan to verify".
- **This amends D36 further:** the prescribed "has successfully completed … conducted by the Department of Cyber Security …" sentence is replaced by the artwork's competency statement, and the Batch / Completed on / Certificate No. line leaves page 1 (all three remain on the scorecard).
- **The designer's type and colour spec is applied**: sizes, weights, letter spacing and the certificate's own palette (navy `#0B2A5E`, blue `#1D4E89`, gold `#C9A24A`, slate `#4B5563`, greys `#5B6472` / `#6B7280`). This palette is deliberately not the site tokens in `static/css/tokens.css`; the certificate is its own artefact.
- **The certificate's three fonts are bundled**: Bebas Neue (the two headings), Inter (everything else) and Roboto Mono (the certificate-number fields), latin subsets only (D37), each with its OFL licence beside it in `static/fonts/`. The renderer's `FONTS` allowlist is now exactly these four files; the certificate no longer uses the site's Baloo 2 and Hind. The weight mapped to 700 is **Inter SemiBold**, which the designer said reads closer to the artwork than Bold.
- The one size not taken from the spec is the `CERTIFICATE` wordmark. The spec's 84pt comes from a Canva slide where it fills about 44% of the page; at 84pt on A4 landscape Bebas measures ~205mm, two thirds of the sheet, so it is set from the artwork's proportion instead. `DETAILED SCORECARD` uses the spec's 28pt unchanged.

## 2026-11-26: Certificate scorecard page

- **The certificate PDF has a second page, the detailed scorecard**, in the look of `design-reference/frontend-prototype/assets/certificate/cert-back.jpg`: the candidate and certificate details, the final assessment marks, the QR code and the pass criterion. Why: learners and employers want the marks, which the snapshot has always stored and D36 kept off the page.
- **The learner's `/certificate/` page shows the same marks** under "Your marks", with the modules average, the final-exam score and the learning hours. Nothing new is stored: every figure comes from the snapshot fixed at issue, so the page and the PDF can never disagree.
- **Marks are shown out of 100**, which is how grading actually works (`overall` is a percentage). No raw-marks total is stored or invented.
- **This amends D36** ("one page, English" and "the grade only: no percentages and no hours are printed"). Marks are deliberately **not** added to the public verification page, which still shows only name, qualification, grade and issue date: the code is enough to open it, so anyone holding it would otherwise see a stranger's marks.
- The design's **Registration No.** row is not printed: no such identifier exists (there is the certificate number and the verify code). **Programme duration** is a fixed property of the programme, `CERTIFICATE_NOTIONAL_HOURS = 60`, printed as "60 Notional Learning Hours" on every certificate; it is deliberately not the learner's own recorded study hours, which vary per person and stay off the certificate.
- Certificates issued before this change keep their own fixed PDF, and their scorecard would show only what their snapshot holds; the page guards each value so a missing one leaves the row out rather than printing an empty cell.

## 2026-11-26: Interactive questions show their scenario

- **The message, case or situation of an interactive question is now shown** above the question, under "Scenario" (or the question's own label, "They say" / "Case"), on the learner's question page, the staff question preview and the admin part preview. Why: the panel drew only the title and the ask, so 52 questions (Module 1, 4, 6 and 7 Part B, the Module 8 crosswords, six in the mixed set) showed "Verdict 1 / Is this safe, or risky?" with nothing to judge.
- **Generic numbered titles lose their number for learners** ("Verdict 3" shows as "Verdict"); review and result pages name such a question by its scenario. Why: Part B is shuffled, so position 2 showed "Verdict 1". Stored questions are unchanged.
- No migration and no data change: open attempts keep their questions, option order and saved answers.

## 2026-11-17: Dr. Nilakshi Jain's designation

- **Her title is now "Professor, Lead Instructor"** on the landing page's people card (`apps/core/people.py`) and on the certificate signatory line (`CERTIFICATE_SIGNATORIES` in `config/settings/base.py`). It was "HOD". Why: the lead asked for it. Certificates already issued keep their snapshot (D36); the Hindi, Marathi and Gujarati wording for the people card is blank until a reviewer adds it, so those pages show English. After deploy, re-run `manage.py certificate_sample --out static/img/certificate-sample.png` so the landing page's sample matches.

## 2026-11-17: www redirect loop fixed

- **`https://www.cyberfirstresponse.io` now redirects once to `https://cyberfirstresponse.io`** (same path), and the redirect no longer sends a `Server` header. Why: the rule built its target from `{$SCHEME}`, which is empty on the server, so the target was the relative path `cyberfirstresponse.io/` and the browser looped (`/cyberfirstresponse.io/cyberfirstresponse.io/…`) until it gave up. It now uses the request's own scheme (`{scheme}`). Needs `deploy.sh edge`.

## 2026-11-16: Pilot hardening (before Batch 1)

- **The Staff tools menu closes** on an outside click or tap, Escape (focus back to its button), choosing an item and page scroll, and no longer opens itself on `/staff/` pages; `aria-expanded` follows. Why: it stayed open over the page.
- **One-time links are masked in logs** (gunicorn access and error logs, Django logs, Sentry): reset, guardian, password-reset, email-confirm and verify tokens become `***`. **Docker logs rotate** (20 MB × 5) for every service. Why: anyone with `docker logs` could read live links, and logs never rotated (security audit L2).
- **`LANGUAGES_ENABLED` setting:** `en` alone hides every language switcher and serves English only; prod's example says `en`, staging's all four. One env line switches the languages back on. Why: the Hindi, Marathi and Gujarati text is an unreviewed draft, and Batch 1 runs in English while translators review on staging.
- **Admin per-batch learner CSV** on the Report page: pre-test %, first and best final %, gain (pts), modules passed, hours, certificate number. Why: the HOD's programme brief needs knowledge gain (target ≥ 25) and hours per participant; neither page showed them per learner.
- **A Build question can't be published with a safety-gate chip as a slot's answer.** Why: it would score and void the attempt at the same time.
- **`_raw_percent` logs a warning** when it falls back to the rounded stored score. Why: the fallback could silently move a result at the pass mark.
- **Runbook:** staging mail goes to Mailpit, not real inboxes (§8.1 was wrong); the edge `.env` single-quote gotcha for the login hash (§1.4); monitoring sign-ups click by click (§9.1); a restore drill into a throwaway database on the server (§3.4).

## 2026-11-15: Staging behind a login

- **The staging site asks for one shared login** (Caddy `basic_auth`) on every page except `/healthz/`; prod is unchanged. The user name and bcrypt hash live only in `/srv/csfr/edge/.env`; `deploy.sh edge` refuses to install without them. The journeys and the load test pass the login from the environment. Why: staging is public with open sign-up and holds the real exam sets, so the final's answer key could be worked out there (security audit H3).

## 2026-11-15: Security audit fixes (medium and low)

- **Password reset for an unknown address sends nothing** and uses no email budget; the page is unchanged (still "already sent today" on a second request). Why: anyone could use up the day's 100 reset and guardian emails with made-up addresses (audit M1).
- **Sign-up limit keyed on the batch number,** so `02` and `2` share one allowance. Why: each spelling was a fresh allowance (M2).
- **One email address per account; changes notify the old address,** as do password changes (allauth `CHANGE_EMAIL`, `EMAIL_NOTIFICATIONS`). Why: architecture §7.4 promised it and a takeover was silent (M3).
- **The reset notice's `next` stays on the site.** Why: open redirect (L1).

## 2026-11-15: Security audit fixes (critical and high)

- **Test accounts no longer have public credentials:** `e2e_seed` and `loadtest_seed` give every marked account a new random password and TOTP secret on each run, printed only in the manifest; the load-test admin cannot sign in; `locustfile.py` has no default password. Why: the old fixed values in this public repo opened a staging superuser while the seed data existed (audit H1).
- **Pillow 12.0.0 → 13.0.0.** Why: 61 published advisories in the decoder that handles every uploaded picture (audit H2).
- **`.coderabbit.yaml`** with a Django and security focus. Report: `docs/security-audit-2026-11.md`.

## 2026-11-14: Pilot fixes after the first prod deploy

- **Staff opening assessments:** a styled `403.html`; admins get a read-only preview of module parts, the pre-test and the final (banner "nothing is saved or scored", no Attempt or any other row, options listed without a mark); mentors get a friendly page and still never see exam questions. Why: an admin opening `/assess/26/` got a bare 403.
- **Staff catalogue and header:** staff see what learners will see instead of "Coming soon" (admins get a Preview link); staff links moved into one "Staff tools" menu with an "Admin dashboard" link, and the admin dashboard links back to the site; no overlap at 390, 1280 and 1366px.
- **Password reset:** a second request the same day says a link was already sent; identical for unknown addresses.
- **Config:** `SUPPORT_EMAIL` from the environment; email subject prefix and sender name are always "CCFR" (`SITE_NAME` is no longer read).
- **Leadership section:** WebP photos (kept out of git), the lead's titles, alt text. Shows only with `PEOPLE_CONSENT_GIVEN=1`.
- **Ops:** `remove_test_learner`; `import_draft_translations` no longer fails on an unwritable report file; runbook: no-sudo `chown`, the `app.env` backup block, copying signatures and photos to a server.
- **Decision recorded:** videos stay MP4 (D35 stands; no YouTube switch for now). Why: the lead's call on 14 Nov 2026.

## 2026-11-14: Stage 10b, browser journeys and load test

- **`e2e/`:** Playwright journeys 1–16 of architecture §18 (17 is the restore drill), driven through the real pages. They pass at 1366px against a development stack that holds the full course (`csfr-restore`) and on an empty database (what CI uses), and at 390px (`E2E_MOBILE=1`) on the empty database. New commands `manage.py e2e_seed` and `e2e_clean` add and remove invented batches, learners, staff, a released exam set and a sandbox module; they refuse anything but dev and staging and never edit existing rows.
- **CI:** a new `e2e` job on pull requests (Postgres and Mailpit services, the invented seed, a dev server, Chromium).
- **`loadtest/`:** a locust file where 60 learners take the final together, with a pass/fail verdict (p95 of the exam requests under 1 s, no failures), `manage.py loadtest_seed`, and a README for a person to run it on staging. Only a 5-learner smoke run was done here (535 requests, 0 failures, p95 260 ms); the real run is a launch-checklist step.
- **Fix:** a signed-in learner or mentor who opened `/admin/` got an endless redirect (found in 10a). `/admin/login/` now answers 403 and logs `access.denied`.
- Why: the launch checklist needs the journeys and the load test to be repeatable by a person on staging.

## 2026-11-14: Stage 10a, launch hardening (headers, rate limits, edge Caddy, monitoring, runbook)

- **CSP from Django** (`apps/core/security.py`): one strict policy on every page (self plus the youtube-nocookie frame). The YouTube player script is allowed only on a lesson that embeds a YouTube film (none yet), and a separate policy covers `/admin/` and `/rosetta/`. Caddy now adds the same headers only where Django set none (static and media files), so nothing is doubled; HSTS is 1 year with subdomains on prod and 300 s on staging. Why: Stage 10, architecture §16; the old Caddy policy allowed `www.youtube.com` scripts on every page and left the admin without a CSP.
- **Rate limits per real client.** allauth keyed its sign-in and reset limits on Caddy's own address (one bucket for the whole site); `ALLAUTH_TRUSTED_PROXY_COUNT = 1` fixes that. New per-learner limits on saving answers and submitting. Sign-up raised from 30 to **90 per batch per 10 minutes**, failed sign-ins **30 a minute per network and 5 per 5 minutes per email**, sign-ins 90 a minute per network (lead, 14 Nov 2026: a whole batch on one college network must get through together). Every limit now answers 429 and **says how long to wait**; hi/mr/gu drafts for the new messages. Why: Stage 10; the same proxy bug as PR #15, and learners must know when to try again.
- **Edge Caddy fix** (the "Fix before Stage 10" item): `deploy/deploy.sh edge` installs one fixed Caddy config into `/srv/csfr/edge/` from `main`, validating it before installing and putting the previous one back if the reload fails; staging and prod deploys no longer touch Caddy. Why: a staging deploy could change or break prod's routing. **One-time server step for a person:** `docs/runbook.md` §1.1.
- **Monitoring:** Sentry scrubbing tightened (no local variables, email addresses masked); heartbeat pings from the `tasks` loop and both backup jobs; `deploy/server/disk-check.sh` for an 80% disk alert. All off until a person adds the URLs and DSN (`docs/runbook.md` §9).
- **`docs/runbook.md`:** deploy, roll back, a timed restore drill and a real restore, rotating secrets, a personal-data breach (72 h), adding admins and mentors, loading the course onto a server, the Stage 8 deploy steps, monitoring.
- Stage 10 is split (STATUS rule 5): Playwright journeys and the 60-learner load test follow in **10b**.

## 2026-11-14: Stage 9 follow-up, the landing page's sample certificate

- The landing page showed `static/img/cert-front.jpg`, the old prototype certificate: the old name "Certificate in Cyber Incident First Response", an old qualification, the **AICTE and NCSRC logos** (not in D36; they would imply an endorsement nobody has given) and an "Achievement category" badge. It is deleted. The landing page now shows `static/img/certificate-sample.png`, rendered from the real certificate template (Stage 7 placeholder design) with an invented name ("Your Name Here"), number `CCFR-2026-SAKEC-000000`, the public domain on the QR line and no signature images. The alt text and its hi/mr/gu drafts were rewritten to match. Why: the public page must show the certificate learners actually get (D36).
- New `python manage.py certificate_sample --out <file.png|file.pdf>`: renders that sample. **Re-run it and commit the PNG whenever the certificate template changes** (final design, emblem). It never loads a real signature image, because the output goes into this public repo (D22). PNG output needs `pypdfium2` (now in `requirements-dev.txt`).
- Tests: `tests/test_certificate_sample.py` (real template, invented details, public domain, no old wording or AICTE, no signature image loaded, the landing page uses the new image and the old file is gone).
- Done in a separate review session, not by the build session.

## 2026-11-13: Stage 9, landing page and public pages

- New landing page ported from the prototype (hero with the stage tabs, facts, a first-response check with its own four scenarios, the module list, how certification works, challenge formats, languages, certificate, who runs it, FAQ, call to action). Calls to action go to register and sign-in (D34); night mode, "learning never locked", "unlimited attempts" and "CSFR" wording from the prototype were changed to match D21, D34, D32 and D23/D30.
- New public pages `/terms/`, `/grievance/`, `/help/` (shared FAQ) and a restyled `/privacy/`; legal text is placeholder marked "Draft" until CyberPeace legal sends it. Custom 404 and a standalone 500 page.
- "Who runs it" is a placeholder card until `PEOPLE_CONSENT_GIVEN` is set and the three photos are in `PEOPLE_PHOTO_DIR`; photos are served by `/people/<slug>/`, never static and never in git.
- Favicon, apple-touch icon, social preview image (text emblem slot, D23) and Open Graph tags. 88 new UI strings added as hi/mr/gu drafts.
- Why: the public face of the programme, translated and mobile-first; Lighthouse accessibility 100 on the five public pages, axe clean at 360/390/1366 in four languages.

## 2026-11-13: Stage 8, multilingual (Hindi, Marathi, Gujarati)

- UI strings: Python messages, form labels and choice labels are now gettext; complete `hi`, `mr` and `gu` catalogues (658 strings each) are committed with compiled `.mo` files. 167 per language come from the prototype's phrase drafts; the rest were drafted for this PR. **Every entry is a draft marked `draft: needs review`** for the team to check in Rosetta (D7). Why: Stage 8, every page in four languages.
- Rosetta (`django-rosetta==0.10.3`) at `/rosetta/` for staff translators. The dev image now installs GNU gettext; production uses the committed `.mo` files.
- New `apps/translations`: the `Translation` table (draft/reviewed, source text and hash, history), stable keys (§14 plus `mod:`, `part:`, `note:`), `t()` with source-hash staleness, a per-language Reviewer permission (never your own upload, never a stale line), the per-module XLSX export/import with validation, coverage, and `import_draft_translations` with an unmatched-lines report kept in `content-data/`. Why: architecture §14; one English edit now makes a line stale instead of silently breaking it.
- Learning pages (catalogue, module, unit, reveal and myth/fact answers) show translations, with a "Draft translation" tag for drafts. The Module 8 page shows D33's note that its crosswords stay English, in the learner's language once reviewed. Why: Stage 8, D33.
- Assessments show **reviewed** translations of questions, options, hints and part names (D24), never drafts or stale lines, through a display copy of the stored question; scoring and the per-attempt tokens always use the stored English version, so switching language mid-attempt only changes the words. Lesson practice checks follow the same rule. Crosswords stay English (D33). Why: D24; done on Opus as the reviewer asked.
- The interactive engine's labels are translated through a `json_script` label table; the attempt-page tests now allow that one JSON data block (it is never executed). Why: the engine had hard-coded English.
- Found while importing: the team's `_framework-labels-verify.csv` has its columns shifted one to the left. The importer detects it and refuses any line in the wrong script.

## 2026-11-13: Rate limits are per user or per client, not one site-wide bucket

- `/learn/check/` and the block endpoint (`/learn/m<n>/<unit>/block/<i>/`) are now limited per signed-in user (`key="user"`, still 120 an hour); the mentor reset link (`/reset/<token>/`) is limited per client IP through `apps.audit.services.client_ip` (still 30 an hour). Why: they used `key="ip"`, which reads `REMOTE_ADDR`, and behind Caddy that is always Caddy's own address, so every learner on the site shared each limit. The certificate verify page and registration already keyed correctly.
- Tests prove two users, or two client IPs behind the same proxy address, get separate buckets (`tests/test_ratelimit_keys.py`).
- Checked, no change: Caddy 2.11 with no `trusted_proxies` replaces a client-sent `X-Forwarded-For` with the real client address, so the left-most entry cannot be spoofed. This assumes nothing else sits in front of the edge Caddy.

## 2026-11-13: Stage 7, certificates (D36)

- D36 records the lead's certificate decisions (answers D28): the title "Community Cyber First Responder (CCFR)", the one-page wording with the grade only (no percentages or hours), the three signatories in settings, the number `CCFR-<year>-<centre code>-<serial>`, NSQF wording and auto-issue off by default. Why: D28 left these to the lead before Stage 7.
- Certificates: `issue()` locks the learner, re-checks eligibility, takes a serial from one global sequence, snapshots the result and renders a WeasyPrint PDF whose URL fetcher answers only an allowlist (fonts, logos, private signature images, the QR code). One issued certificate per learner (row lock + partial unique index). `revoke()` and `erase_holder()` are admin-only. Why: architecture §12.
- New per-batch `centre_code` (2–6 capitals or digits, default `SAKEC`, admin-only, database check). Why: it is part of the certificate number (D36).
- Pages: the learner's `/certificate/` page and owner-only download, a certificate card on My progress and a nav link; the public `/verify/<code>/` (rate-limited per client IP, no lookup by number, "Revoked" without the name, the erased-holder message); the mentor's "Awaiting approval" (Approve, Approve all) and "Issued this week"; admin revoke and remove-holder-details actions, NSQF settings and a batch "issue certificates" action. Auto-issue runs after the learner's own submit when the batch switch is on; switching it on never bulk-issues. Why: Stage 7.
- Guard: while signature images are missing or `CERTIFICATE_DESIGN_FINAL` is off, mentors and admins see a warning that certificates issued now are final (approving still works). Why: each PDF is fixed at issue, and the signatures, final design and emblem are still to come.
- The placeholder certificate is A4 landscape in the look of `cert-front.jpg`, in one self-contained template, so the final design is a template-only change.
- The image installs Pango and HarfBuzz for WeasyPrint (CI too). New pins: `weasyprint==70.0`, `segno==1.6.6`, and `pypdf==6.21.4` for tests. Why: WeasyPrint and segno are the planned PDF and QR tools (architecture §3).
- D37: certificate names are in English letters only. Sign-up and a mentor's or admin's name change refuse other scripts and digits; a stored name that breaks the rule is held back from issuing with "Correct the name first" for the mentor and a note for the learner. The PDF now loads Latin fonts only. Why: the certificate is English (D10) and a name in a script the fonts can't print would have been fixed into the PDF as empty boxes. Test learners and `tools/seed_e2e.py` use letters-only names.
- Shared CSS: the `dt` labels of `.part-card` and `.verify-card` now use `--ink-muted`. Why: `--ink-soft` on white failed the axe contrast check.

## 2026-11-13: Deploy scripts are executable

- `deploy/deploy.sh`, `deploy/restore.sh` and `deploy/server/bootstrap.sh` are now marked executable in git, so `deploy/deploy.sh staging` runs without `bash` in front (it gave "Permission denied" on the server). `docs/STATUS.md` now says staging was deployed at `fcce8b6` on 13 Nov. Why: found during the first staging deploy.

## 2026-11-13: Deploy always runs the current Caddyfile

- The Caddyfile moved to `deploy/caddy/Caddyfile` and `compose.edge.yml` mounts the `deploy/caddy/` directory. `deploy.sh` now runs `caddy validate` and then `caddy reload` after starting the edge stack; an invalid file stops the deploy and Caddy keeps its previous config. Why: `git checkout --force` replaces the file, a single-file mount kept the old one, and `compose up -d` does not recreate Caddy for a Caddyfile-only change, so such a change was silently ignored. CI validates the new path.
- Recorded in `docs/STATUS.md`, not built: the shared edge Caddy takes its config from whichever env deployed last (fix before Stage 10).

## 2026-11-13: Decisions D32–D35, attempt limit and lesson sign-in

- D31 confirmed by the owner. D32–D35 recorded in `docs/decisions.md`. Why: the owner's decisions after taking over the build.
- Attempt limit (D32): an optional, audited `max_attempts` on every assessment part and on the final, enforced under the learner's row lock; an attempt in progress always resumes; pages show "N of M attempts used" and replace Start at the limit. Blank stays unlimited (D3); the pre-test stays once. Why: the owner wants a cap available without changing the default.
- Lessons need sign-in (D34): every `/learn/` page, endpoint and media file now needs a signed-in user (sign-in and back for pages, 403 for POSTs). Handout PDFs moved from `static/handouts/` to `apps/content/data/handouts/`, so Caddy no longer serves them to anyone, and media is sent `Cache-Control: private`. Why: overrides the Stage 4 call that lessons were public.
- Films served by Caddy (D35): Django checks access, then hands the file to Caddy with `X-Accel-Redirect`; Caddy serves it with range requests, ETag and Last-Modified from a read-only media mount (`compose.edge.yml`, `deploy.sh`, Caddyfile). Why: before this, Django sent whole MP4s without range support, so phones could not seek and each viewer held a web worker. A person must deploy the Caddy and compose changes.
- `docs/STATUS.md` trimmed to under 12 KB; the dated review results moved verbatim into `docs/history/`.

## 2026-11-12: Stage 5, exam-set review round (D31)

- A released set is fixed: release stores the approved versions, marks, formats and modules; database triggers and model guards block changes to released membership, the set, its questions and new versions of them. A final question used in an exam cannot change marks, module or pool.
- One reuse rule for import and release: any question shown in a module or practice attempt, answered in a lesson check, used in a lesson check block, or matching any version of a module or practice question is refused.
- Draft sets reconcile with the workbook: the preview shows the changes, `--apply` is atomic, rows can be held in reserve or rejected (history kept), and import and release lock the same row. Bad module values, rows without IDs and duplicates are reported per row. Check sets and Release share one validation, including a blueprint that must cover every counted module.
- Unrelated batch edits no longer overwrite a newer exam-set assignment. The catalogue, dashboard and exam pages use the real availability, lock and cooldown rules, and the dashboard hero is readable again.

## 2026-11-12: Stage 5, final exam sets per batch (D31)

- Final exam sets (`ExamSet`, `ExamSetItem`) with release checks; an admin assigns one released set per batch (audited). The set supplies both the pre-test (its 18 shared questions) and the final (all 50). Why: the owner asked for fixed Sets B and D instead of a random draw.
- A learner's set and question versions freeze at their first programme exam (`LearnerExamSet`), so reassignment or a batch move cannot pair a Set B pre-test with a Set D final. Knowledge gain compares the same shared questions.
- `manage.py import_final_sets`: a private preview of the content workbook (IDs and counts only) and a draft-only `--apply`. Reused module rows are rejected. Neither set can be released yet; the blockers are in STATUS.md.

## 2026-11-12: Stage 0–4 course content follow-up

- Restored the flagged reading tables from the original booklet and added nine learner handouts drawn from its reading pages. Trainer keys and the master booklet stay private.
- Added a repeatable course publication command that applies the supplied hints, publishes the two 50-mark assessments for each module, and attaches the handouts, films and practice checks. Module 8 uses its six existing crosswords for graded Part B (D26).
- Added English and Hindi caption tracks for the module films. The pre-test, final exam and capstone show Coming soon.

## 2026-11-08: Stage 0, foundation and server
- Django 5.2 project skeleton, settings split (dev/staging/prod) read from env vars. Why: architecture §4, §17.
- Custom email `User` (with `email_normalized`, role, status) in the first migration. Why: can't be swapped later.
- allauth + `allauth.mfa`; staff must set up TOTP before reaching anything but the auth pages (middleware); admin login goes through allauth; staff sessions 12 h. django-unfold admin.
- Postgres roles `csfr_owner` (migrations) / `csfr_app` (runtime) created by `deploy/db/init-roles.sh`.
- Docker: `compose.dev.yml`; `compose.yml` (web, db, cron, staging-only mailpit) per environment; **`compose.edge.yml` (shared Caddy)**, because staging and prod are separate stacks on one host and only one process can own ports 80/443.
- `deploy/deploy.sh`, `deploy/server/bootstrap.sh` (hardening), encrypted hourly `pg_dump` + nightly media to B2 (write-only key), `deploy/restore.sh`.
- GitHub Actions CI: ruff, pytest on Postgres, `check --deploy`, shellcheck, compose/Caddy validation, image builds.

## 2026-11-08: Stage 1, accounts, batches, registration
- `Profile`, `ConsentRecord` (append-only), `GuardianConsent`, `Batch`, `BatchMentor`, `Enrolment`, `AuditEvent`, `EmailLog`, `MentorResetLink`. Why: architecture §6.
- `/register`: closed page when nothing is open, locked-transaction re-check of `is_accepting`, age gate (under 16 refused, 16-17 wait for guardian email consent), certificate-name preview, no account fishing, per-batch rate limit. Public allauth sign-up closed. Why: D4, D9, D16, D17, §7.2.
- Email normalisation setting (`EMAIL_NORMALISE_ALIASES`: on in prod, off on staging) and daily email budgets with an admin-dashboard "sent today" counter. Why: §7.2.
- Mentor pages under `/mentor/`: my batches, create batch, open/close + window + seats, roster with new sign-ups, move learner, one-time reset link, change certificate name; all audited and scoped through `batches_for()`. Why: §5, §7.4.
- 2FA is now required for mentors and admins by role, not only `is_staff`. Why: mentors use the mentor pages, not Django admin.
- Tests for journeys 1-4, scoping, reset links, budgets and the mentor 2FA redirect.

## 2026-11-10: Stage 1 finish items
- Added the `tasks` service (web image, non-root, `csfr_app` role) to `compose.yml` and `compose.dev.yml`, running `manage.py run_periodic`: wakes every 10 minutes, runs due jobs at 03:00 Asia/Kolkata, stores the last success in `core.PeriodicRun` so a restart catches up once, and logs a failing job without stopping the loop. `deploy.sh` restarts `tasks` with `web`. Why: D27, data minimisation.
- `purge_unverified` now also deletes learners still waiting for guardian consent 7 days after their link expired, sends no email, and writes one count-only `system.purge_unverified` audit event (replaces the per-account event). Why: DPDP data minimisation, STATUS item 1.
- Dev database now creates the real `csfr_app` role (`deploy/db/dev-grants.sh`) so `tasks` connects as it in development too. Existing dev databases need `docker compose -f deploy/compose.dev.yml down -v` once.
- Mentor "Move learner": no batch chosen returns 400 with "Pick a batch."; an unknown or not-yours batch returns 403 and an `access.denied` audit event, identical in both cases. Why: STATUS item 2.

## 2026-11-10: Stage 1.5, UI shell and components
- Ported the approved prototype's look to Django: `static/css/{tokens,fonts,base,app,stage}.css`, a shared `templates/base.html` (cream header with the SAKEC and square CyberPeace logos, a programme-emblem slot showing "CCFR", nav, language select, footer, toasts, confirm dialog), reusable partials in `templates/components/`, an SVG icon sprite and `static/js/ccfr-shell.js`. One light theme, no night mode. Why: D20, D21, Stage 1.5.
- Self-hosted fonts: Baloo 2 and Hind (Latin, Devanagari) plus Baloo Bhai 2 and Hind Vadodara (Gujarati), with the OFL licences. The unused Epilogue font was left out. Why: Stage 1.5, architecture §14.
- The programme name is now Community Cyber First Responder (CCFR), read from `settings.PROGRAMME_NAME` / `PROGRAMME_SHORT` in pages, the guardian email subject, the admin title, the authenticator issuer and the From name. Internal names (`csfr_*` DB roles, containers) are unchanged. Why: D23, D30.
- Language select wired to `POST /i18n/setlang/` (cookie for guests, `Profile.preferred_language` for signed-in users), plus `ProfileLanguageMiddleware` for new devices. Added `locale/gu` and `LOCALE_PATHS`, because Django ships no Gujarati catalogue and ignores `gu` without one. Why: Stage 1.5, D7.
- Restyled every Stage 0–1 page, including the real sign-in page and the allauth and two-factor screens (via element template overrides). Sign in keeps allauth's login, validation, CSRF and redirects; the prototype's demo box is gone and "Remember me" is not pre-ticked. Why: D20, security.
- Staff-only `/styleguide` showing every component in every state, with hard-coded Hindi, Marathi and Gujarati samples. Added `tools/screenshots.mjs` (390px and 1366px screenshots, sideways-scroll check, axe). Why: Stage 1.5 done-when.
- Review fixes: the question map tells "answered" and "marked for review" apart by shape as well as colour; "Answer every question" is running text, not a flex row. Small contrast fixes found by axe. Why: Stage 1.5 review items.
- Folded decisions D20–D30 into `docs/architecture.md` and added §22. Why: Stage 1.5.

## 2026-11-10: Stage 2, questions and MCQ assessments
- Added `Question` and immutable `QuestionVersion` (model guard plus a database trigger), the MCQ pydantic schema (exactly one correct option, hint required to go live, safety-gate options with reasons) and `client_projection()`. Why: D11, D13, D25, §6, §9.2.
- XLSX import of MCQs in the admin with a dry run and row errors; the real import is all-or-nothing. Added `import_legacy_mcq`, a create-only importer for the private legacy bank that prints counts only. The 405 legacy questions load as drafts because the bank has no hints. Why: §13.2, `docs/legacy-sources.md`.
- Added `AssessmentPart` with `validate_part()` and `publish_part()`, and `Attempt` / `AttemptItem` with the unique and partial-unique constraints. Added a minimal seeded `Module` table (1–10) and `apps/results/policy.py` (`round1`, `percent`, `PASS_MARK`). Why: §6, D26.
- Attempt lifecycle in `assessments/services.py`: `start()` (user row lock, resume, draw with min-per-tag, shuffle, random per-attempt option tokens, frozen versions), `save_answer()`, idempotent `submit()` scored on the server. Why: §9.
- Attempt, review and result pages (htmx, vendored and CSP-safe): autosave, retry when offline, Saved / Saving / Offline pill, count-up timer, question map, mark for review. The result shows score, ✓/✗ and hints, never the correct option. Why: D13, §9.5.
- Daily `auto_submit_stale_attempts` job in `run_periodic`. Why: §9.3, D27.
- New dependencies: `django-import-export[xlsx]` and `pydantic`. Why: architecture §3.
- Stage 2 review fix: the result page no longer prints the learner's chosen option (for a right answer that was the correct option's text). It shows the score, right/wrong and the hint only. Why: D13.
- Stage 2 review fix: the Django-admin Excel import no longer returns HTTP 500 after saving. Each imported row now carries its saved question, so the confirmation shows and the admin log names the questions; a failure at confirm rolls the whole import back. Why: §13.2.
- Stage 2 review fix: quiz autosave keeps each answer in a per-question outbox (`attempt.js`) and retries it for its own question, so a failed save on Question 1 can no longer be replaced by Question 2's. "Saved" means the server accepted every pending answer; a refused answer shows "Not saved"; Review stays put while an answer is refused. Browser test: `tools/e2e_save_retry.mjs` (with `tools/seed_e2e.py`). Why: no lost or misattributed answers.
- Stage 2 review fix: an expired session during the quiz is no longer treated as a saved answer. "Saved" requires the server's `X-Answer-Saved` confirmation; after a redirect to sign-in the pending answer stays in memory, the pill reads "Sign in again to save", a notice offers a Sign in link, and the answer is sent to its own question once the learner signs in again. Why: no silently lost answers.

## 2026-11-10: Stage 3, interactive engine (13 formats)
- Added pydantic bodies, allow-list projections, per-attempt random token maps, `clean_response` validation and Decimal scorers for mc, cards, spot, hotspot, sort, match, order, pick, build, settings, dial, chat and crossword; MCQ moved into the same format registry unchanged. Gates fire only on something the learner did. Why: §9.2, §9.6, D13.
- Scorer parity with the legacy `engine.js`: 128 frozen cases from invented questions (including gates), plus `check_legacy_parity` for the private bank (counts only). Why: Stage 3 done-when.
- `AttemptItem.format` and a wider numeric score column; `ProgrammeAssessmentKind.MOCK`; "Partly right" on the result page. Why: partial credit.
- Hotspots: uploaded raster images (Pillow re-encode, metadata stripped, SVG rejected) served only to the attempt's owner, plus numeric regions drawn by the engine. Why: no raw SVG or HTML from content.
- `import_legacy_interactive` (create-only, drafts, counts only). The 104 legacy challenges validate but are **not loaded**: they have no hints. The 405 Stage 2 MCQs were also only dry-run checked and stay in the source file. Why: §13.2.
- TypeScript renderer (`engine/`, esbuild bundle `static/js/engine.js`, `static/css/engine.css`) with colour triage as four labelled buttons; saves through the Stage 2 htmx form; chat fetches its next step after the save. Checked in a real browser at 390px and 1366px under the production CSP, axe clean. Why: D20, Stage 3.
- New dependency: Pillow. Dev dependencies in `tools/`: esbuild, typescript, jsdom.

## 2026-11-10: Stage 3 review fixes
- Untouched questions now earn zero in manual and automatic submissions. Before, a blank free "tick the right ones" question earned 1/2 and a blank settings question 1/3 (the legacy engine's credit for leaving things alone), which inflated blank and auto-submitted attempts. Real answers, including a deliberate "finished, nothing picked", keep their partial credit. Why: scoring must follow what the learner did.
- The result page no longer prints "Your answer: ..." (for a right answer that was the correct option's text). It shows right / partly right / not quite and the hint. Why: D13, never repeat the correct option.
- Regression tests for both.

## 2026-11-10: Review fixes (accounts, language, auto-submit)
- The purge job now locks the email-verification and guardian-consent rows of its candidates and asks the rule again before deleting, so a learner who verifies (or whose guardian confirms) while it runs is kept. Why: DPDP minimisation must not delete someone who just finished signing up.
- A guardian resend keeps the old link working until the new email has really gone out. A full budget or a mail failure used to replace the link without sending it. Failures are logged and the waiting page says the email could not be sent. Why: D16.
- A signed-in learner's saved language now wins over a stale language cookie, and choosing a language no longer has its cookie reset to the old saved one on a new device. Why: D7.
- `submit()` takes `stale_before`: the auto-submit job rechecks the last save under the attempt lock, so a quiz saved after the job looked is left open. Why: §9.3.
- A regression test for each (`tests/test_review_fixes.py`).

## 2026-11-10: Guardian send result and auto-submit count
- `guardian.send_request()` treats `send_mail()` returning 0 as a failed send: the old link keeps working (and keeps its original expiry), nothing is recorded against the email budget. Why: D16.
- `submit()` marks the attempt it returns with `just_closed`, decided under the attempt lock. `auto_submit_stale()` counts and audits only the attempts this call really closed, so a manual submit that won the race, or another worker's auto-submit, is not counted. Why: §9.3, audit accuracy.

## 2026-11-10: Guardian confirmation and resend overlap
- `guardian.confirm()` locks the consent row and rechecks it, so two overlapping confirmations (or a double tap) record and audit once; the first name stands. Why: audit accuracy, D16.
- `guardian.resend()` holds the consent row from the email to the save, so overlapping resends can no longer leave the newest email with a dead link. Why: D16.

## 2026-11-10: Answer saves are kept per question and retried
- `static/js/attempt.js` now keeps every answer in an outbox tagged with its own question number. It is sent after a short pause, or at once when the learner clicks Next, Previous, the question map or Review and submit. A failed save (network, timeout, server error) stays in the outbox and is retried for the original question with a growing delay, even after the learner has moved on. Before, the retry re-sent whichever question was on screen, so question 1's answer was lost. Why: no lost answers.
- The pill says "Saved" only when the server has accepted every answer. A refused answer (400, 403) shows a new "Not saved" state. Before, any 4xx showed "Saved".
- The engine hands each change over at once instead of waiting 120 ms, so a quick Next can no longer drop an interactive answer. The question forms no longer use `hx-post`; without JavaScript they post as before.
- `tools/e2e_save_retry.mjs` (with `tools/seed_e2e.py`, invented data) is the browser test: it fails question 1's save, moves to question 2, restores the connection and checks the server holds question 1's answer, for multiple choice and interactive questions, at 390px and 1366px, under the production CSP. It also covers a quick Next, a refused answer, Review and submit, and a chat reply.

## 2026-11-10: Guardian confirmation rechecks the link under the lock
- `guardian.confirm()` locks the consent row and checks that the link the page was opened with is still the stored one and still live. A link replaced by a resend (or expired, or already used) can no longer approve consent; the consent page then shows the invalid-link page. Why: D16.

## 2026-11-10: Stay on the quiz when an answer was refused; guardian record removed mid-confirm
- Review and submit (or any plain link on the attempt page) no longer leaves the quiz when an answer was refused, whether the learner clicks after the "Not saved" message or while that save is still in progress. Focus moves to the pill and, if the refused answer belongs to another question, that question is shown. Why: the learner would otherwise submit without knowing an answer was not saved.
- Closing or reloading the tab while an answer is still waiting to be saved now makes the browser ask first (the outbox lives in the page). Why: no silent loss of answers.
- `guardian.confirm()` returns False when the consent record was removed between the link lookup and the confirmation (account cleanup), so the consent page shows the existing invalid-link page instead of a server error. It now locks only the consent row. Why: D16, robustness.
- Tests: browser scenarios in `tools/e2e_save_retry.mjs`; Python regression tests in `tests/test_review_fixes.py`.

## 2026-11-11: Stage 3 re-applied on `origin/main` (`stage-3-review`)
- The nine Stage 3 commits (engine, review fixes, guardian and purge fixes, autosave) were re-applied on top of the merged Stage 1.5 and Stage 2 work. Where they overlapped, main's Stage 2 behaviour wins: the Excel-import fix, the explicit `X-Answer-Saved` confirmation, expired-session recovery (`attempt.js`) and the result page that shows no option text. The engine's saves go through the same outbox.
- `tools/e2e_save_retry.mjs` now covers multiple-choice and interactive questions, including the expired-session case.

## 2026-11-10: Stage 4, learning content
- Added `Unit`, `UnitVersion` (immutable text, one published version), `MediaAsset`, `UnitProgress`, `TimeLog` and `LearnCheck`, and the block schema. Why: §6, §13.1.
- `/learn/` pages: catalogue, module page and unit pages (reading, film, handout, myth-or-fact check) in the approved design, with outline, previous/next and completion rules. Why: §8, D20.
- `import_legacy_lessons`: 9 modules, 55 reading topics (each with at least one inline interaction), 9 film pages (poster and English/Hindi transcript), 9 handout pages and 9 myth-or-fact checks, as published versions. 31 jumbled tables carry a "table being fixed" notice. Why: Stage 4 done-when.
- Predict-then-reveal, flip cards and myth-or-fact keep their answers on the server until the learner acts; `POST /learn/check` accepts practice-pool questions only. Why: CLAUDE.md answer-key rule, §8.4.
- Adult-only time heartbeat with caps; under-18s write no `TimeLog` rows. Why: D16.
- DOCX upload (mammoth, nh3) and image/PDF/MP4 upload with sniffing; publish/restore with a "Content publisher" permission. Why: §13.1.
- Caddy CSP allows `script-src https://www.youtube.com` for the YouTube IFrame API. A person deploys it. Why: D18.
- New dependencies: `mammoth`, `nh3`.

## 2026-11-10: Stage 4 review fixes
- Completion and time-tracking requests for an unpublished (draft or retired) lesson are refused (404; the heartbeat counts nothing). A malformed module number in a posted check or heartbeat is a 404, not a server error. Why: no progress against lessons learners cannot see.
- A signed-out visitor can answer a published practice check and gets the score and full answer; no `LearnCheck` or progress row is written for them (it used to fail). Quiz and final questions are still refused. Why: §8.4, awareness content is public.

## 2026-11-11: Stage 4 re-applied on `origin/main` (`stage-4-review`)
- Stage 4 (cf79bb7, 24b566d) re-applied on the merged Stage 3. Module and lesson pages now set `data-mod` so the hero and outline use the module's colour. Why: D20.

## 2026-11-10: Stage 5, results, final exam, pre-test and dashboard
- `compute_results` (Decimal, `round1` only) with the §10.3 worked example and the boundary values as tests; grades and bands. Why: §10, D1, D2.
- Pre-test (anchors only, once, resumable) and final exam (blueprint draw with anchors, cooldown setting, unlock rules, locked reasons). Final shows overall % and bands; the pre-test shows the score only. Why: §11, D14.
- Knowledge gain (first final's anchor score minus the pre-test's), weakest PCs, hours. Why: §11, §15.
- A question shown in a non-final attempt cannot move into the final pool. Why: §11.
- The learner "My progress" dashboard replaces the placeholder welcome page; the pre-test is offered once after the first sign-in (`Profile.pretest_prompted_at`). Why: §15, Stage 5.

## 2026-11-10: Stage 5 review fixes
- Combined results use unrounded marks: `compute_results` recomputes each attempt's percentage from its saved question-level marks (`Attempt.score` is only a rounded display value). 13/15 and 5/38 in equal-weight parts now give 49.9% (fail), not 50.0. Why: §10.1, D2.
- The final stays locked, and eligibility is withheld, when a counted module has no published counted assessment or a counted assessment is unpublished; the learner sees "Course setup is incomplete" (on the dashboard, the final's page and in the blockers). Why: §10.2. This replaces the Stage 5 call that treated such modules as not counted.
- The pre-test result and attempts list show the overall score only, even when a safety gate was triggered (no gate message, no "doesn't count"). Why: §11.

## 2026-11-10: Stage 5, exactly 100 marks per counted module
- The course-setup check now also requires the published counted marks of every counted module to total exactly 100 (D11). A module with only a 50-mark part keeps the final locked and the learner ineligible, and the message names the module and the configured marks ("Module 1 has 50 published marks configured; it needs exactly 100."). The unpublished-part check is unchanged. Why: §10.1 assumes 100.

## 2026-11-10: Stage 6, staff tools
- Mentor batch dashboard: roster with module %, final and overall, a module heatmap (red below 50), stuck learners, eligible-awaiting-approval, and the auto-issue switch (audited). Why: §15.
- CSV export of a batch: scoped, POST-only, audited (counts only), spreadsheet-safe cells, UTF-8 with BOM, no-store. Why: §15, Stage 6 done-when.
- Question editing with schema checking and "preview as learner" for mentors and admins; edits become new versions and go back to draft; only admins publish. **Final-pool questions are admin-only** (pages, list, Django admin, and the pool field). Why: §5, D19.
- Mark-split editor (admin) with an impact preview computed by the same `compute_results`, a confirmation step and an audit event. Why: §10.4.
- Admin report page (per-batch totals, knowledge gain vs 25, item statistics per language, email budget) and Django-admin actions to open/close registration. Why: §15.
- simple-history on `Batch`, `Enrolment`, `Question` and `AssessmentPart`. Why: §6.
- Not built (needs Stage 7's certificate table): approve, issue and revoke actions.

## 2026-11-13: Stage 6 review finished, attempt limits in the staff tools
- Merged `main` into the Stage 6 branch; the Stage 6 history migration is now `assessments.0008_history`, and `0009` adds `max_attempts` to the part history table. Why: `main` already used `0007` for the attempt limit (D32).
- New admin page `/staff/attempts/`: set or clear the maximum attempts for every part and the final, audited. Why: D32 says the limit is admin-editable.
- Question editor is the django-jsonform schema editor (the first Stage 6 notes said a plain JSON box); released-set questions are read-only. Why: review of the Stage 6 build.
- Stage 6 notes moved from STATUS.md to `docs/history/stage-6.md`.
