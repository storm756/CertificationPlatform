from django.urls import path

from . import views

urlpatterns = [
    path("library/", views.library_index, name="library"),
    path("library/<slug:slug>/", views.document_view, name="library_document"),
    path("library/<slug:slug>/pdf/", views.document_pdf, name="library_document_pdf"),
    path("programme/", views.programme, name="programme"),
    path("programme/photos/<int:pk>/", views.engagement_photo, name="engagement_photo"),
]
