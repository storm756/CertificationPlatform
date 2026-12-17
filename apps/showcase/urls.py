from django.urls import path

from . import views

urlpatterns = [
    path("showcase/<int:pk>/image/", views.image, name="showcase_image"),
    path("showcase/<int:pk>/preview/", views.admin_image, name="showcase_admin_image"),
]
