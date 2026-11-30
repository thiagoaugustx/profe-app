
from django.urls import path

from . import views


app_name = "materials"

urlpatterns = [
    path(
        "",
        views.material_list,
        name="list",
    ),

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

    path(
        "<int:pk>/duplicate/",
        views.material_duplicate,
        name="duplicate",
    ),

        path(
        "<int:pk>/copy/",
        views.material_copy,
        name="copy",
    ),
]
