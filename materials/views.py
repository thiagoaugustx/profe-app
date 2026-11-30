from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import MaterialFilterForm, MaterialForm
from .models import Material

from django.core.paginator import Paginator

@login_required
@require_http_methods(["GET", "POST"])
def material_create(request):

    if request.method == "POST":
        form = MaterialForm(request.POST)

        if form.is_valid():
            material = form.save(commit=False)
            material.owner = request.user
            material.save()

            return redirect("materials:list")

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

            return redirect("materials:list")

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



@login_required
@require_http_methods(["GET"])
def material_list(request):

    materials = Material.objects.filter(
        owner=request.user,
    ).order_by("-updated_at", "-pk")

    filter_form = MaterialFilterForm(request.GET)

    if filter_form.is_valid():

        q = filter_form.cleaned_data["q"]
        subject = filter_form.cleaned_data["subject"]
        material_type = filter_form.cleaned_data["material_type"]

        if q:
            materials = materials.filter(
                title__icontains=q
            )

        if subject:
            materials = materials.filter(
                subject=subject
            )

        if material_type:
            materials = materials.filter(
                material_type=material_type
            )

    else:
        materials = materials.none()

    paginator = Paginator(materials, 10)

    page_number = request.GET.get("page")

    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "materials/material_list.html",
        {
            "page_obj": page_obj,
            "filter_form": filter_form,
        },
    )

@login_required
@require_http_methods(["POST"])
def material_duplicate(request, pk):

    original = get_object_or_404(
        Material,
        pk=pk,
        owner=request.user,
    )

    prefix = "Cópia de "

    max_length = Material._meta.get_field("title").max_length

    duplicate = Material.objects.create(
        owner=request.user,
        title=(prefix + original.title)[:max_length],
        subject=original.subject,
        material_type=original.material_type,
        content=original.content,
    )

    return redirect(
        "materials:edit",
        pk=duplicate.pk,
    )
@login_required
@require_http_methods(["GET"])
def material_copy(request, pk):

    material = get_object_or_404(
        Material,
        pk=pk,
        owner=request.user,
    )

    return render(
        request,
        "materials/material_copy.html",
        {
            "material": material,
        },
    )