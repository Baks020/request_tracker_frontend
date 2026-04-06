from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("password/change/", views.password_change, name="password_change"),
]