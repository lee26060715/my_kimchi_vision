from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from inspections.web import (
    login_page,
    signup_page,
    inspection_page,
    inspections_page,
    dashboard_page
)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("inspections.urls")),
    path("api-auth/", include("rest_framework.urls")),
    path("api/auth/", include("accounts.urls")),
    path(
        "",
        RedirectView.as_view(
            url="/login/",
            permanent=False,
        ),
        name="home",
    ),
    path("login/", login_page, name="login-page"),
    path("signup/", signup_page, name="signup-page"),
    path(
        "inspection/",
        inspection_page,
        name="inspection-page",
    ),
    path("inspections/", inspections_page, name="inspections-page"),
    path("dashboard/", dashboard_page, name="dashboard-page"),
]