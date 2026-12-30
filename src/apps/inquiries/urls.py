from django.urls import path

from . import views

app_name = "inquiries"

urlpatterns = [
    path("enquire/", views.submit_inquiry, name="submit"),
]
