# Staff guide: uploading paper marks and issuing direct certificates

For mentors and admins. No coding needed: everything is on the website, signed in with a
mentor or admin account. Mentors see only their own batches; admins see all of them.

---

## Part 1: Upload paper test marks for learners who already have accounts

Use this when a contact session wrote its tests on paper (for example, many students sharing one
computer) and you have their marks per test part, plus the final and the pre-test.

### Before you start: what a learner needs to pass

| Rule | Detail |
| --- | --- |
| Every module | at least **50%** (the module's parts are combined by their marks) |
| Final exam | at least **50%** |
| Overall result | 50% modules average + 50% final; grades A+ ≥90, A ≥80, B ≥60, C ≥50 |
| Final unlocks only when | every part of every module has an attempt **and** the pre-test is done |
| Email | the learner's email must be **verified**, or no certificate is issued (see Caveats) |

So for a learner to pass from paper marks alone, the sheet must have a mark for **every part of
every module**, the **pre-test**, and a **final** of 50% or more, with every module at 50% or more.

### Steps

1. **Open the batch.** Mentor dashboard → **My batches** → click the batch.
2. Click **Upload marks**.
3. Click **Download the template for this batch**. It has:
   - one row per learner in the batch (learners who already hold a certificate are left out);
   - `name` and `email` columns;
   - one column per test part, e.g. `M1 Part A (/50) [p12]`, then `Final (/N) [final]` and
     `Pre-test (/N) [pretest]`. The number after `/` is the maximum mark.
4. **Fill in the marks** in Excel or Google Sheets:
   - Type the mark the learner got, out of the maximum in the header (decimals like `32.5` are fine).
   - **Leave a cell empty** if there is no mark for that test. Don't type 0 unless they scored 0.
   - **Do not change the part in square brackets** (`[p12]`, `[final]`, `[pretest]`): that is how
     the site knows which test a column is. The text before it can be changed.
   - You may add rows for learners who are in the batch but missing; type their name exactly as
     on their account. An email, if you know it, matches more reliably than a name.
5. **Save as "CSV UTF-8"** and upload it.
6. **Check the preview.** Every row shows who it matched and every mark:
   - **Red cell**: not a number, negative or above the maximum. That cell is ignored; the rest of
     the row still counts. Fix the file and upload again if you want it.
   - **Name not found / more than one match**: choose the right learner from the dropdown, or
     **Skip**.
   - **Skipped, with a reason**: learner already has a certificate (never changed); pre-test
     already done (it can only be taken once); the same mark was already uploaded for that test.
   - **Warning "Email not verified"**: marks are saved, but no certificate until the email is
     verified.
7. Click **Confirm**. Marks become normal results: learners and dashboards show them like any
   online attempt. If the batch has **Issue certificates automatically** ticked, everyone who now
   passes gets a certificate, 6 at a time; **keep the page open** until it says it is finished.
   Otherwise they wait under **Awaiting approval** on the batch page: check the names, then
   **Approve all**.

### Caveats

- **The higher mark counts.** If a learner also did a test online, their best attempt is used.
- **Uploading the same file twice adds nothing** (the same mark for the same test is skipped).
  A *different* mark for the same test is added as another attempt; the higher one counts.
- **Uploaded marks use up attempts.** Each one counts toward the learner's attempt limit, so a
  learner with uploaded finals has fewer online final tries left.
- **Learners with a certificate are never touched.** To change a certificate, revoke it first
  (admin only), and only if really needed: certificates are fixed once issued.
- **Safety-gate questions count as passed** for uploaded marks (paper can't show a dangerous choice).
- **The question-by-question split is invented.** The site spreads each mark across that test's
  questions so the total is exact. That's why uploaded attempts are left out of question
  statistics and the "weakest skills" report.
- **Email not verified = no certificate.** This is the site's normal rule. Options:
  1. Fix the email on the learner's page (**My batches → batch → learner → Email → Save email**), then
     the learner clicks the link in the verification email.
  2. For people with no usable email, use **Part 2 (direct certificates)** instead.
  3. An admin *can* tick **Verified** in Admin → Email addresses, but only do this for an address
     you have confirmed belongs to the learner; ask the project lead first.
- **Limits:** up to 500 rows per file. Split bigger lists.
- Every upload is recorded (who, when, how many) and visible to admins only.

---

## Part 2: Issue direct certificates (people with no account, no tests)

Use this when you are given a list of names (and maybe an institution) and they must get the
normal, verifiable certificate without doing the course. The site creates a learner account for
each person and issues the certificate with a pass mark that only staff see.

### Before you start

- **Pick or create the right batch.** The batch's **centre code** goes into the certificate number
  (`CCFR-2026-<centre>-…`). Want these numbered separately? Create a new batch with its own centre
  code first (Admin → Batches).
- **Names must be in English letters and start with a capital**, exactly as they should be printed.
  The certificate cannot be edited after issue.

### Steps

1. **My batches** → open the batch → **Direct certificates**.
2. Click **Download a template CSV**. Columns: `name,institution,email`
   - `name` is required; `institution` and `email` are optional.
   - No email? Leave it empty: the site gives a placeholder address (`…@direct.invalid`) that is
     never emailed. You can replace it later on the learner's page.
3. Fill it in, **save as CSV UTF-8**, upload.
4. **Check the preview.** Problems are shown per line and those lines are held back:
   name not in English letters or not capitalised (a suggestion is shown); invalid or duplicate
   email; an account with that email already exists; already imported into this batch.
   A warning (not an error) shows when the same name appears twice or is already in the batch:
   both would get a certificate.
5. Click **Create the learners and issue N certificates**. **Keep the page open** until it says
   **All certificates are issued**. If it gets closed, come back and click **Issue the rest**;
   **do not upload the list again**.
6. **Download all (ZIP)** gives everyone's certificate (page 1). Each person also has a PDF link.
7. Open one PDF and scan its QR code to check it verifies.

### Caveats

- These people count as learners on the homepage counter.
- Their pass mark (random, 60–85) is visible to staff only. Learners only ever get page 1.
- Page 2 (the scorecard) is stored but not downloadable unless an admin turns on
  `DIRECT_CERTIFICATE_FULL_DOWNLOAD` on the server.
- To let a person sign in later: replace the placeholder email on their learner page; they then
  use **Forgot password** on the sign-in page.

---

## Which one do I use?

| Situation | Use |
| --- | --- |
| Learners have accounts and took the tests on paper | **Part 1, Upload marks** |
| Only a list of names; they must get a certificate | **Part 2, Direct certificates** |
| They have accounts but no usable email | Part 1 to record marks, but certificates need a verified email; otherwise Part 2 |
