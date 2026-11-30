
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView


urlpatterns = [
    path(
        "",
        RedirectView.as_view(
            pattern_name="accounts:home",
            permanent=False,
        ),
        name="index",
    ),

    path(
        "login/",
        RedirectView.as_view(
            pattern_name="accounts:login",
            permanent=False,
            query_string=True,
        ),
        name="login",
    ),

    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("materials/", include("materials.urls")),
]
