from django.urls import path
from . import views

app_name = "tickets"

urlpatterns = [
    path("", views.ticket_list, name="ticket_list"),
    path("new/", views.ticket_create, name="ticket_create"),
    path("<int:pk>/", views.ticket_detail, name="ticket_detail"),
    path("<int:pk>/edit/", views.ticket_edit, name="ticket_edit"),
    path("<int:pk>/comment/", views.ticket_comment, name="ticket_comment"),
    path("<int:pk>/status/", views.ticket_update_status, name="ticket_update_status"),
    path("<int:pk>/comment/<int:comment_pk>/delete/", views.comment_delete, name="comment_delete"),
]