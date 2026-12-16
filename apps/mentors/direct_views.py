"""Direct certificates for a batch (D38): upload a CSV, check the preview, issue; list and download.

Mentors see their own batches, admins all (batches.scoping). Every step is audited.
"""

import io
import zipfile

from allauth.account.models import EmailAddress
from django.conf import settings
from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from apps.audit.services import audit
from apps.batches import services as batches
from apps.certificates import direct, services
from apps.certificates.models import Certificate, CertificateStatus, DirectAward

from .views import mentor_required

SESSION_KEY = "direct_import"
TEMPLATE_CSV = "name,institution,email\r\nAsha Patel,Shah & Anchor Kutchhi Engineering College,\r\n"


def _direct_rows(batch):
    awards = (
        DirectAward.objects.filter(user__enrolment__batch=batch)
        .select_related("user", "user__profile")
        .order_by("user__profile__certificate_name")
    )
    certs = {
        c.user_id: c
        for c in Certificate.objects.filter(user_id__in=[a.user_id for a in awards]).order_by(
            "serial"
        )
    }  # the latest certificate per person wins (ordered by serial)
    return [{"award": a, "user": a.user, "cert": certs.get(a.user_id)} for a in awards]


def _full_allowed() -> bool:
    return bool(getattr(settings, "DIRECT_CERTIFICATE_FULL_DOWNLOAD", False))


@mentor_required
def direct_page(request, pk):
    batch = batches.scoped_batch(request.user, pk, request)
    preview = None
    if request.method == "POST":
        upload = request.FILES.get("file")
        if upload is None:
            messages.error(request, _("Choose a CSV file first."))
        else:
            try:
                rows = direct.parse_csv(upload.read(), batch)
            except direct.CsvError as exc:
                messages.error(request, str(exc))
            else:
                preview = rows
                request.session[SESSION_KEY] = {
                    "batch": batch.pk,
                    "rows": [r.as_dict() for r in rows if r.ok],
                }
    return render(
        request,
        "mentors/direct.html",
        {
            "batch": batch,
            "preview": preview,
            "ready": sum(1 for r in preview if r.ok) if preview else 0,
            "people": _direct_rows(batch),
            "waiting": direct.waiting(batch).count(),
            "working": request.GET.get("working") == "1",
            "full_allowed": _full_allowed(),
            "max_rows": direct.MAX_ROWS,
        },
    )


@mentor_required
@require_POST
def direct_issue(request, pk):
    batch = batches.scoped_batch(request.user, pk, request)
    pending = request.session.pop(SESSION_KEY, None)
    if not pending or pending.get("batch") != batch.pk or not pending.get("rows"):
        messages.error(request, _("Upload the CSV again: the checked list has expired."))
        return redirect("mentor_direct", pk=batch.pk)
    direct.import_people(batch, pending["rows"], request.user, request)
    return _issue_round(request, batch)


@mentor_required
@require_POST
def direct_continue(request, pk):
    batch = batches.scoped_batch(request.user, pk, request)
    return _issue_round(request, batch)


def _issue_round(request, batch):
    result = direct.issue_waiting(batch, request.user, request)
    for name, reason in result.failed:
        messages.error(
            request, _("Not issued for %(name)s: %(reason)s") % {"name": name, "reason": reason}
        )
    url = reverse("mentor_direct", args=[batch.pk])
    if result.left and not result.failed:
        return redirect(f"{url}?working=1")  # the page posts the next round by itself
    if not result.left:
        messages.success(request, _("All certificates are issued."))
    return redirect(url)


@mentor_required
def direct_template(request, pk):
    batches.scoped_batch(request.user, pk, request)
    response = HttpResponse(TEMPLATE_CSV, content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="direct-certificates-template.csv"'
    return response


def _pages(request) -> str:
    return "all" if request.GET.get("pages") == "all" and _full_allowed() else "default"


def _pdf_response(data: bytes, filename: str) -> HttpResponse:
    response = HttpResponse(data, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response["Cache-Control"] = "private, no-store"
    response["X-Content-Type-Options"] = "nosniff"
    return response


@mentor_required
def direct_download(request, cert_id):
    cert = get_object_or_404(Certificate.objects.select_related("user"), pk=cert_id)
    if not cert.snapshot.get("direct"):
        raise Http404
    batches.scoped_enrolment(
        request.user, cert.user_id, request
    )  # 403 outside the mentor's batches
    data = services.checked_pdf(cert, pages=_pages(request))
    if data is None:
        raise Http404
    audit(
        "certificate.downloaded",
        actor=request.user,
        target=cert,
        request=request,
        pages=_pages(request),
    )
    return _pdf_response(data, f"{cert.certificate_no}.pdf")


@mentor_required
def direct_zip(request, pk):
    batch = batches.scoped_batch(request.user, pk, request)
    pages = _pages(request)
    buffer = io.BytesIO()
    count = 0
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for row in _direct_rows(batch):
            cert = row["cert"]
            if cert is None or cert.status != CertificateStatus.ISSUED:
                continue
            data = services.checked_pdf(cert, pages=pages)
            if data is None:
                continue
            archive.writestr(f"{cert.certificate_no}.pdf", data)
            count += 1
    if not count:
        messages.error(request, _("There are no certificates to download yet."))
        return redirect("mentor_direct", pk=batch.pk)
    audit("certificate.zip_downloaded", actor=request.user, target=batch, request=request, files=count, pages=pages)  # fmt: skip
    response = HttpResponse(buffer.getvalue(), content_type="application/zip")
    response["Content-Disposition"] = f'attachment; filename="{batch.code}-certificates.zip"'
    response["Cache-Control"] = "private, no-store"
    return response


@mentor_required
@require_POST
def learner_email(request, learner_id):
    enrolment = batches.scoped_enrolment(request.user, learner_id, request)
    user = enrolment.user
    unverified = not EmailAddress.objects.filter(user=user, verified=True).exists()
    if not unverified and not DirectAward.objects.filter(user=user).exists():
        # A verified address belongs to the learner: staff changing it would be a takeover.
        raise PermissionDenied
    try:
        direct.change_email(user, request.POST.get("email", ""), request.user, request)
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
    else:
        messages.success(
            request, _("Email changed. The learner can now use “Forgot password” to sign in.")
        )
    return redirect("mentor_learner", learner_id=learner_id)
