from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path

from classroom import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", views.health),
    path("hook/", views.hook),
    path(
        "accounts/login/",
        auth.LoginView.as_view(template_name="login.html"),
        name="login",
    ),
    path("logout/", auth.LogoutView.as_view(next_page="login"), name="logout"),
    path(
        "password/",
        auth.PasswordChangeView.as_view(template_name="password.html", success_url="/"),
        name="password",
    ),
    path("", views.home, name="home"),
    path("account/", views.account, name="account"),
    path("reset/", views.reset, name="reset"),
    path("exercise/<slug:slug>/", views.exercise, name="exercise"),
    path("submission/<int:pk>/", views.submission, name="submission"),
    path("submission/<int:pk>/retry/", views.retry, name="retry"),
]
