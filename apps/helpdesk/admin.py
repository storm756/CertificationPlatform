"""Admins give help-desk roles and manage districts here. Cases are deliberately NOT in the admin:
citizens' details are seen only on the desk pages, where every view is audited."""

from django import forms
from django.contrib import admin
from unfold.admin import ModelAdmin

from apps.audit.services import audit
from apps.certificates.models import CertificateStatus
from apps.certificates.services import is_admin

from .models import District, HelpdeskMember, MemberKind


class AdminOnlyMixin:
    def has_module_permission(self, request):
        return is_admin(request.user)

    def has_view_permission(self, request, obj=None):
        return is_admin(request.user)

    def has_add_permission(self, request):
        return is_admin(request.user)

    def has_change_permission(self, request, obj=None):
        return is_admin(request.user)

    def has_delete_permission(self, request, obj=None):
        return is_admin(request.user)


class MemberForm(forms.ModelForm):
    class Meta:
        model = HelpdeskMember
        fields = ["user", "kind", "districts", "active"]

    def clean(self):
        data = super().clean()
        user = data.get("user")
        if (
            user
            and data.get("kind") == MemberKind.RESPONDER
            and not user.certificates.filter(status=CertificateStatus.ISSUED).exists()
        ):
            raise forms.ValidationError("A responder must hold an issued CCFR certificate.")
        return data


@admin.register(HelpdeskMember)
class HelpdeskMemberAdmin(AdminOnlyMixin, ModelAdmin):
    form = MemberForm
    list_display = ["user", "kind", "active"]
    list_filter = ["kind", "active", "districts"]
    filter_horizontal = ["districts"]
    autocomplete_fields = ["user"]

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        audit(
            "helpdesk.member.save",
            actor=request.user,
            target=obj,
            request=request,
            kind=obj.kind,
            active=obj.active,
        )


@admin.register(District)
class DistrictAdmin(AdminOnlyMixin, ModelAdmin):
    list_display = ["name", "slug", "active", "sort"]
    prepopulated_fields = {"slug": ["name"]}
