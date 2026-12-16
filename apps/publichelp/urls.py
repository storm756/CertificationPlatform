from django.urls import path

from . import views

urlpatterns = [
    path("help/what-happened/", views.incident_list, name="incident_list"),
    path("help/what-happened/<slug:slug>/", views.incident_detail, name="incident_detail"),
    path("tools/", views.tools, name="tools"),
    path("advisories/", views.advisory_list, name="advisory_list"),
    path("advisories/<slug:slug>/", views.advisory_detail, name="advisory_detail"),
    path("advisories/<slug:slug>/share.png", views.advisory_share, name="advisory_share"),
]
