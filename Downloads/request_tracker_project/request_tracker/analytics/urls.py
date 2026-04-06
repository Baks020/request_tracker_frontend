from django.urls import path
from . import views

app_name = "analytics"  # <-- add this

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("reports/", views.reports, name="reports"),
    # other analytics paths
]