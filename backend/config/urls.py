from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.static import serve as media_serve

from config.discovery import api_urlpatterns

urlpatterns = [
    path("admin/", admin.site.urls),
    *api_urlpatterns(),
]

if settings.DEBUG:
    urlpatterns.append(path("media/<path:path>", media_serve, {"document_root": settings.MEDIA_ROOT}))
