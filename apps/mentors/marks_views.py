"""Upload paper test marks for a batch: template, upload, preview with name matching, confirm.

Mentors see their own batches, admins all (batches.scoping). The rules live in
apps/assessments/marks_upload.py; see docs/plans/bulk-marks.md.
"""

from django.contrib import messages
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from apps.assessments import marks_upload as marks
from apps.assessments.models import MarksUpload
from apps.batches import services as batches

from .views import mentor_required

SESSION_KEY = "marks_upload"
FAILED_KEY = "marks_upload_failed"


def _people(batch):
    return [(u.pk, u.profile.certificate_name, u.email) for u in marks.learners(batch)]


def _row_from(data: dict) -> marks.Row:
    return marks.Row(
        line=data["line"], name=data["name"], email=data.get("email", ""),
        user_id=data.get("user_id"), candidates=data.get("candidates", []),
        marks=dict(data.get("marks", {})), skip=data.get("skip", ""),
    )  # fmt: skip


@mentor_required
def marks_page(request, pk):
    batch = batches.scoped_batch(request.user, pk, request)
    preview, cols = None, marks.columns(batch)
    if request.method == "POST":
        upload = request.FILES.get("file")
        if upload is None:
            messages.error(request, _("Choose a CSV file first."))
        else:
            try:
                used, preview = marks.parse_csv(upload.read(), batch)
            except marks.CsvError as exc:
                messages.error(request, str(exc))
            else:
                cols = used
                request.session[SESSION_KEY] = {
                    "batch": batch.pk,
                    "file": upload.name[:200],
                    "rows": [
                        {
                            **r.as_dict(),
                            "email": r.email,
                            "candidates": r.candidates,
                            "skip": r.skip,
                        }
                        for r in preview
                        if not r.skip
                    ],
                }
    people = _people(batch)
    names = {uid: name for uid, name, _email in people}
    for row in preview or []:
        row.matched = names.get(row.user_id)
        row.cells = [row.marks.get(c.key, "") for c in cols]
        row.options = [p for p in people if p[0] in row.candidates] + [
            p for p in people if p[0] not in row.candidates
        ]
    return render(
        request,
        "mentors/marks.html",
        {
            "batch": batch,
            "columns": cols,
            "preview": preview,
            "names": names,
            "people": people,
            "ready": sum(1 for r in preview if not r.skip) if preview else 0,
            "working": request.GET.get("working"),
            "max_rows": marks.MAX_ROWS,
        },
    )


@mentor_required
def marks_template(request, pk):
    batch = batches.scoped_batch(request.user, pk, request)
    response = HttpResponse(marks.template_csv(batch), content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{batch.code}-marks-template.csv"'
    response["Cache-Control"] = "private, no-store"
    return response


@mentor_required
@require_POST
def marks_confirm(request, pk):
    batch = batches.scoped_batch(request.user, pk, request)
    pending = request.session.pop(SESSION_KEY, None)
    if not pending or pending.get("batch") != batch.pk or not pending.get("rows"):
        messages.error(request, _("Upload the CSV again: the checked list has expired."))
        return redirect("mentor_marks", pk=batch.pk)
    enrolled = {uid for uid, _name, _email in _people(batch)}
    rows = []
    for data in pending["rows"]:
        row = _row_from(data)
        if row.user_id is None:
            picked = request.POST.get(f"pick-{row.line}", "")
            if not picked.isdigit() or int(picked) not in enrolled:
                continue  # skipped by the mentor (or not a learner of this batch)
            row.user_id = int(picked)
        rows.append(row)
    marks.check_learners(rows, batch)  # again: picks are new, and things may have changed
    ready = [r.as_dict() for r in rows if not r.skip and r.user_id in enrolled]
    result = marks.apply_marks(
        batch, ready, marks.columns(batch), request.user, file_name=pending.get("file", ""),
        request=request,
    )  # fmt: skip
    messages.success(
        request,
        _("Marks added: %(attempts)s tests for %(learners)s learners.")
        % {"attempts": result.attempts, "learners": result.learners},
    )
    for name, reason in result.skipped:
        messages.warning(request, _("Skipped for %(name)s: %(reason)s") % {"name": name, "reason": reason})  # fmt: skip
    request.session[FAILED_KEY] = {"upload": result.upload.pk, "users": []}
    return _issue_round(request, batch, result.upload)


@mentor_required
@require_POST
def marks_continue(request, pk, upload_id):
    batch = batches.scoped_batch(request.user, pk, request)
    upload = MarksUpload.objects.filter(pk=upload_id, batch=batch).first()
    if upload is None:
        raise Http404
    return _issue_round(request, batch, upload)


def _issue_round(request, batch, upload):
    state = request.session.get(FAILED_KEY) or {}
    failed = state.get("users", []) if state.get("upload") == upload.pk else []
    result = marks.issue_round(upload, failed, request)
    for uid, name, reason in result.failed:
        failed.append(uid)
        messages.error(request, _("Not issued for %(name)s: %(reason)s") % {"name": name, "reason": reason})  # fmt: skip
    request.session[FAILED_KEY] = {"upload": upload.pk, "users": failed}
    url = reverse("mentor_marks", args=[batch.pk])
    if result.left and not result.failed:
        return redirect(f"{url}?working={upload.pk}")  # the page posts the next round by itself
    if result.issued and not result.left:
        messages.success(request, _("Certificates are issued for everyone who now passes."))
    return redirect(url)
