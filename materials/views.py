from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import MaterialForm
from .models import Material


@login_required
@require_http_methods(["GET", "POST"])
def material_create(request):

    if request.method == "POST":
        form = MaterialForm(request.POST)

        if form.is_valid():
            material = form.save(commit=False)
            material.owner = request.user
            material.save()

            return redirect("accounts:home")

    else:
        form = MaterialForm()

    return render(
        request,
        "materials/material_form.html",
        {
            "form": form,
            "page_title": "Novo material pedagógico",
        },
    )

@login_required
@require_http_methods(["GET", "POST"])
def material_edit(request, pk):

    material = get_object_or_404(
        Material,
        pk=pk,
        owner=request.user,
    )

    if request.method == "POST":
        form = MaterialForm(
            request.POST,
            instance=material,
        )

        if form.is_valid():
            form.save()

            return redirect("accounts:home")

    else:
        form = MaterialForm(instance=material)

    return render(
        request,
        "materials/material_form.html",
        {
            "form": form,
            "page_title": "Editar material pedagógico",
        },
    )