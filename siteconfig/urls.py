from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.urls import path

from lab import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", views.health),
    path("login/", LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path(
        "password/",
        PasswordChangeView.as_view(template_name="login.html", success_url="/"),
        name="password",
    ),
    path("", views.home, name="home"),
    path("workspace/", views.workspace, name="workspace"),
    path("restore/", views.restore, name="restore"),
    path(
        "quota/<slug:slug>/<slug:student>/reset/", views.reset_quota, name="reset-quota"
    ),
    path("practice/<slug:slug>/documents/<int:pk>/", views.document, name="document"),
    path("practice/<slug:slug>/", views.exercise, name="exercise"),
    path("attempts/<int:pk>/", views.report, name="report"),
    path("attempts/<int:pk>/rerun/", views.rerun, name="rerun"),
]
