from django.contrib import admin

from .models import Material


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "owner",
        "subject",
        "material_type",
        "created_at",
        "updated_at",
    )

    list_filter = (
        "subject",
        "material_type",
        "created_at",
    )

    search_fields = (
        "title",
        "owner__email",
    )

    ordering = ("-updated_at",)

    readonly_fields = (
        "owner",
        "title",
        "subject",
        "material_type",
        "content",
        "created_at",
        "updated_at",
    )

    list_select_related = ("owner",)

    list_per_page = 25

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False