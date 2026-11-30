
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render

from materials.models import Material


@login_required
def home(request):

    materials = Material.objects.filter(
        owner=request.user
    )

    dashboard_stats = materials.aggregate(
        total_materials=Count("pk"),

        total_activities=Count(
            "pk",
            filter=Q(
                material_type=Material.MaterialType.ACTIVITY
            ),
        ),

        total_assessments=Count(
            "pk",
            filter=Q(
                material_type__in=[
                    Material.MaterialType.EXAM,
                    Material.MaterialType.ASSESSMENT,
                    Material.MaterialType.ADAPTED,
                ]
            ),
        ),
    )

    recent_materials = materials.order_by(
        "-updated_at",
        "-pk",
    )[:5]

    context = {
        "dashboard_stats": dashboard_stats,
        "recent_materials": recent_materials,
    }

    return render(
        request,
        "accounts/home.html",
        context,
    )