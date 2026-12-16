# Upload paper (offline) test marks for a batch

Staff (mentors for their own batches, admins for all) upload a CSV of marks from paper tests.
Each mark becomes a normal submitted `Attempt` with `AttemptItem`s, so results, dashboards,
eligibility and certificates treat it exactly like an online one.

## Flow

Batch page → **Upload marks** (`/mentor/batches/<pk>/marks/`):

1. **Template**: one row per learner in the batch (`name`, `email`, then one column per published
   counted part, e.g. `M1 Part A (/50)`, then `Final (/N)` and `Pre-test (/N)`, where N is the
   total points of the batch's released exam set paper). Learners with an issued certificate are
   left out.
2. **Upload** → parse → **preview** of every row: the learner it matched, each mark, problems.
   Ambiguous or unmatched names get a dropdown of the batch's learners (or "skip").
3. **Confirm** → attempts are created for every resolved row in one transaction (bulk creates),
   then certificates are issued in rounds of 6 (like `direct.issue_waiting`) where the batch has
   auto-issue on and the learner is now eligible. Otherwise they appear in "Awaiting approval"
   exactly as online learners do.

## Design

- **Column headers** are matched by a stable key in brackets: `M1 Part A (/50) [p12]`, `[final]`,
  `[pretest]`. The key is the part's pk, which is not a position and leaks nothing (parts are
  not answers). The readable text before it may be changed or translated freely.
- **Matching** (`apps/assessments/marks_upload.py`): email column first (exact, case-folded,
  within the batch), else the name, compared case- and space-insensitively with the
  certificate name of every learner in the batch. 0 matches → "unmatched", 2+ → "ambiguous";
  both must be resolved in the preview (a dropdown per row) or the row is skipped. The same
  learner picked twice: the second is refused.
- **Marks**: a blank cell means "no mark for this test". Not a number, negative, or above the
  max → that cell is rejected (shown in red), the rest of the row still counts. Decimals allowed
  (one place, e.g. 32.5).
- **Skips** with a reason: learner already holds an issued certificate (never touched);
  pre-test already done (it is once only); the same mark already uploaded for that test (a
  re-upload of the same file creates nothing); exam set not available for final/pre-test; a part
  with no live questions.
- **Attempt creation** (`apply_marks`):
  - Parts: the questions are chosen like `services.draw()` but with `random.Random(seed)`,
    seed = `f"{user_id}:{key}"`, so the same learner and part get the same questions.
  - Final / pre-test: `examsets.freeze(user)` then `programme.draw_programme(choice, kind, rng)`,
    the same paper the learner would sit online.
  - Target earned points E = mark / max × total points of the drawn items. `distribute()` walks
    the items in seeded random order, gives full marks while E allows, then the remainder as a
    partial score on one item (preferring one whose division terminates), then zero. The stored
    attempt score is `percent(E, total)` and the items sum to E exactly (tested), within 1e-18
    when a division cannot terminate.
  - `status=submitted`, `all_answered=True`, `gate_breached=False`, `counted=True`,
    `response=None` on items, `source="upload"`, `marks_upload=<MarksUpload>`.
  - The attempt number is the learner's next number; an online attempt in progress is left alone.
- **Higher counts**: `policy._best` already takes the best counted attempt. Nothing changes there.
- **Provenance** (admin only): `Attempt.source` (`online` | `upload`), `Attempt.marks_upload` FK to
  a new `MarksUpload` (batch, uploaded_by, created_at, file name, counts). Admin list filter on
  source. Audit events `marks.uploaded` (batch, counts) and per round `certificate.issued` as usual.
  Learner-facing templates are not changed, so nothing says "offline".
- **Statistics**: per-question statistics (`staff.views.item_statistics`) and weakest PCs
  (`results.insights.weakest_pcs`) skip uploaded attempts: their item scores are invented.
- **Email edits**: the existing learner email form (direct learners only) is extended to any
  learner whose email is not verified, so staff can fix a wrong address. A verified address
  still cannot be changed by staff (that would be an account takeover).
- **Limits**: 500 rows / 512 KB, like the direct import. 200 rows × ~12 tests × ~10 items is
  ~24 000 `AttemptItem`s in a few bulk creates: a few seconds. PDFs are the slow part, hence rounds.

## Files

- `apps/assessments/models.py` + migration `0010_attempt_source_marks_upload.py`
- `apps/assessments/marks_upload.py` (parse, match, check, apply, distribute, waiting/issue rounds)
- `apps/mentors/marks_views.py`, `templates/mentors/marks.html`, urls, a button on the batch page
- `apps/assessments/admin.py` (source filter, MarksUpload read-only admin)
- `apps/mentors/direct_views.py` (email edit for unverified learners), `templates/mentors/learner.html`
- `tests/test_marks_upload.py`

## Predicted bugs (and the guard for each)

1. Item scores don't add up to the mark because of rounding → `distribute()` is tested over many
   random point sets that `sum(score × points) == E`.
2. A 0..1 check constraint violation from a remainder slightly above 1 → clamp and test.
3. Uploaded attempts drop below an online best → `_best` takes the max; tested.
4. A learner with an issued certificate gets new attempts → checked in preview and again inside
   `apply_marks` with the user row locked.
5. Uploading the same file twice doubles attempts → skip when an uploaded attempt with the same
   score exists for that test.
6. A tampered confirm POST picks a learner from another batch → picks are re-checked against the
   batch's enrolments on confirm.
7. Session holds stale rows after another upload → the session record carries the batch pk and
   is popped on confirm.
8. The certificate round never ends when one learner cannot be issued (bad name) → like the
   direct import, a failure stops the automatic continuation and is shown.
9. Final uploaded before the final is "unlocked" → allowed: staff decide; eligibility still needs
   every part passed and the pre-test done.
10. Unverified emails keep uploaded learners from being eligible → shown as a warning in the
    preview, fixable with the email edit.
11. Attempt limits: an uploaded attempt counts as a used attempt (every started attempt does,
    D32). Noted for the user; not changed.
