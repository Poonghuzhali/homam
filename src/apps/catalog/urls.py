from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.services_list, name="services"),
    path("online-pooja/", views.online_pooja, name="online_pooja"),
    path("<slug:slug>/", views.service_detail, name="service_detail"),
]
