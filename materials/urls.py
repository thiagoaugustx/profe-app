from django.urls import path

from . import views


app_name = "materials"

urlpatterns = [
    path(
        "create/",
        views.material_create,
        name="create",
    ),

    path(
        "<int:pk>/edit/",
        views.material_edit,
        name="edit",
    ),
]