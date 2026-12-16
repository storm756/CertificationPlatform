from django.urls import path

from . import direct_views, marks_views, views

urlpatterns = [
    path("", views.home, name="mentor_home"),
    path("batches/new/", views.batch_new, name="mentor_batch_new"),
    path("batches/<int:pk>/", views.batch_detail, name="mentor_batch"),
    path("batches/<int:pk>/settings/", views.batch_settings, name="mentor_batch_settings"),
    path("batches/<int:pk>/auto-issue/", views.batch_auto_issue, name="mentor_batch_auto_issue"),
    path("batches/<int:pk>/approve/", views.batch_approve, name="mentor_batch_approve"),
    path("batches/<int:pk>/export/", views.batch_export, name="mentor_batch_export"),
    path("batches/<int:pk>/marks/", marks_views.marks_page, name="mentor_marks"),
    path(
        "batches/<int:pk>/marks/template.csv",
        marks_views.marks_template,
        name="mentor_marks_template",
    ),
    path("batches/<int:pk>/marks/confirm/", marks_views.marks_confirm, name="mentor_marks_confirm"),
    path(
        "batches/<int:pk>/marks/<int:upload_id>/continue/",
        marks_views.marks_continue,
        name="mentor_marks_continue",
    ),
    path("batches/<int:pk>/direct/", direct_views.direct_page, name="mentor_direct"),
    path("batches/<int:pk>/direct/issue/", direct_views.direct_issue, name="mentor_direct_issue"),
    path(
        "batches/<int:pk>/direct/continue/",
        direct_views.direct_continue,
        name="mentor_direct_continue",
    ),
    path(
        "batches/<int:pk>/direct/template.csv",
        direct_views.direct_template,
        name="mentor_direct_template",
    ),
    path(
        "batches/<int:pk>/direct/certificates.zip",
        direct_views.direct_zip,
        name="mentor_direct_zip",
    ),
    path(
        "certificates/<int:cert_id>/download/",
        direct_views.direct_download,
        name="mentor_direct_download",
    ),
    path(
        "learners/<int:learner_id>/email/", direct_views.learner_email, name="mentor_learner_email"
    ),
    path("learners/<int:learner_id>/", views.learner_detail, name="mentor_learner"),
    path("learners/<int:learner_id>/move/", views.learner_move, name="mentor_learner_move"),
    path("learners/<int:learner_id>/name/", views.learner_name, name="mentor_learner_name"),
    path(
        "learners/<int:learner_id>/reset-link/",
        views.learner_reset_link,
        name="mentor_learner_reset_link",
    ),
]
