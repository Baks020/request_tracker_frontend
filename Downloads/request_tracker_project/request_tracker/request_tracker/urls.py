from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls", namespace="accounts")),
    path("tickets/", include("tickets.urls", namespace="tickets")),
    path("analytics/", include("analytics.urls", namespace="analytics")),
    # Redirect bare root to ticket list
    path("", lambda request: __import__("django.shortcuts", fromlist=["redirect"]).redirect("tickets:ticket_list")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)