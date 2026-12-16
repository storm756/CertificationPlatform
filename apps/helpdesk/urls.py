from django.urls import path

from . import views_desk, views_public

app_name = "helpdesk"

urlpatterns = [
    path("request/", views_public.consent, name="request"),
    path("request/form/", views_public.request_form, name="request_form"),
    path("request/done/", views_public.request_done, name="request_done"),
    path("track/", views_public.track, name="track"),
    path("track/case/", views_public.track_case, name="track_case"),
    path("track/<str:token>/", views_public.track_link, name="track_link"),
    path("desk/", views_desk.queue, name="desk"),
    path("desk/all/", views_desk.coordinator, name="desk_coordinator"),
    path("desk/case/<str:number>/", views_desk.case_detail, name="desk_case"),
]
