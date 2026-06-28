"""
Root URL configuration.

All endpoints are versioned under /api/v1/ so future breaking changes
can ship as /api/v2/ without breaking existing clients.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),

    # users app owns everything under /api/v1/auth/ and /api/v1/users/
    path("api/v1/", include("users.urls")),

    # core domain
    path("api/v1/", include("service_requests.urls")),
    path("api/v1/", include("projects.urls")),
    path("api/v1/", include("attachments.urls")),
    path("api/v1/", include("notifications.urls")),
    path("api/v1/", include("activity_logs.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
