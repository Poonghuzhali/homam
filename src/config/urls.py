from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

admin.site.site_header = "Homam & Pooja Administration"
admin.site.site_title = "Shastrigal Admin"
admin.site.index_title = "Manage Website Content"

urlpatterns = [
    path("favicon.ico", RedirectView.as_view(url=settings.STATIC_URL + "images/logo.webp", permanent=True)),
    path("admin/", admin.site.urls),
    path("", include("apps.content.urls")),
    path("services/", include("apps.catalog.urls")),
    path("", include("apps.bookings.urls")),
    path("", include("apps.inquiries.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
