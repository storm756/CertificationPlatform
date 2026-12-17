"""Showcase images. The media folder is private, so each file is checked and sent by Django."""

from django.contrib.admin.views.decorators import staff_member_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404

from .models import ShowcaseItem


def _send(item, cache_control):
    try:
        handle = item.image.open("rb")
    except (FileNotFoundError, ValueError):
        raise Http404 from None
    response = FileResponse(handle, content_type="image/jpeg")
    response["Cache-Control"] = cache_control
    return response


def image(request, pk):
    item = get_object_or_404(ShowcaseItem, pk=pk, is_published=True)
    return _send(item, "public, max-age=300")


@staff_member_required
def admin_image(request, pk):
    """For the admin list, where unpublished items need a preview too."""
    if not request.user.has_perm("showcase.view_showcaseitem"):
        raise Http404
    return _send(get_object_or_404(ShowcaseItem, pk=pk), "private, no-store")
