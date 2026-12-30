from django.urls import path

from apps.catalog.views import online_pooja

from . import views

app_name = "content"

urlpatterns = [
    path("", views.home, name="home"),
    path("online-pooja/", online_pooja, name="online_pooja"),
    path("events/", views.events, name="events"),
    path("mantras/", views.mantras, name="mantras"),
    path("mantras/<slug:slug>/", views.mantra_detail, name="mantra_detail"),
    path("gallery/", views.gallery, name="gallery"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("locations/", views.locations, name="locations"),
    path("ceremonies/", views.ceremonies, name="ceremonies"),
    path("kumbhabhishekam/", views.kumbhabhishekam, name="kumbhabhishekam"),
]
