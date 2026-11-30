
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from materials.models import Material


User = get_user_model()


class DashboardTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.teacher = User.objects.create_user(
            email="professor@example.test",
        )

        cls.other_teacher = User.objects.create_user(
            email="outro@example.test",
        )

    def setUp(self):

        self.client.force_login(self.teacher)

        self.dashboard_url = reverse("accounts:home")

    def create_material(
        self,
        title,
        material_type=Material.MaterialType.ACTIVITY,
        owner=None,
    ):

        return Material.objects.create(
            owner=owner or self.teacher,
            title=title,
            subject=Material.Subject.MATHEMATICS,
            material_type=material_type,
            content="Conteúdo pedagógico fictício para teste.",
        )

    # TD-001 — Autenticação

    def test_anonymous_user_cannot_access_dashboard(self):

        self.client.logout()

        response = self.client.get(self.dashboard_url)

        login_url = reverse("accounts:login")

        self.assertRedirects(
            response,
            f"{login_url}?next={self.dashboard_url}",
        )

    # TD-002 — Estado vazio

    def test_empty_dashboard_has_zero_statistics(self):

        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.context["dashboard_stats"],
            {
                "total_materials": 0,
                "total_activities": 0,
                "total_assessments": 0,
            },
        )

        self.assertEqual(
            list(response.context["recent_materials"]),
            [],
        )

    # TD-003 — Total de materiais

    def test_dashboard_counts_total_materials(self):

        self.create_material("Material 01")
        self.create_material("Material 02")
        self.create_material("Material 03")

        response = self.client.get(self.dashboard_url)

        stats = response.context["dashboard_stats"]

        self.assertEqual(
            stats["total_materials"],
            3,
        )

    # TD-004 — Atividades em folha

    def test_dashboard_counts_activities(self):

        self.create_material("Atividade 01")
        self.create_material("Atividade 02")

        self.create_material(
            "Prova 01",
            Material.MaterialType.EXAM,
        )

        response = self.client.get(self.dashboard_url)

        stats = response.context["dashboard_stats"]

        self.assertEqual(
            stats["total_activities"],
            2,
        )

    # TD-005 — Avaliações

    def test_dashboard_counts_all_assessment_types(self):

        self.create_material(
            "Prova regular",
            Material.MaterialType.EXAM,
        )

        self.create_material(
            "Atividade avaliativa",
            Material.MaterialType.ASSESSMENT,
        )

        self.create_material(
            "Avaliação adaptada",
            Material.MaterialType.ADAPTED,
        )

        self.create_material("Atividade em folha")

        response = self.client.get(self.dashboard_url)

        stats = response.context["dashboard_stats"]

        self.assertEqual(
            stats["total_assessments"],
            3,
        )

    # TD-006 — Isolamento de dados

    def test_dashboard_excludes_other_teachers_materials(self):

        own_material = self.create_material(
            "Meu material",
        )

        self.create_material(
            "Material privado de outro professor",
            owner=self.other_teacher,
        )

        self.create_material(
            "Avaliação privada de outro professor",
            Material.MaterialType.EXAM,
            owner=self.other_teacher,
        )

        response = self.client.get(self.dashboard_url)

        self.assertEqual(
            response.context["dashboard_stats"],
            {
                "total_materials": 1,
                "total_activities": 1,
                "total_assessments": 0,
            },
        )

        self.assertEqual(
            list(response.context["recent_materials"]),
            [own_material],
        )

    # TD-007 — Limite de materiais recentes

    def test_recent_materials_are_limited_to_five(self):

        for index in range(8):

            self.create_material(
                f"Material {index + 1}"
            )

        response = self.client.get(self.dashboard_url)

        recent_materials = list(
            response.context["recent_materials"]
        )

        self.assertEqual(
            len(recent_materials),
            5,
        )

        self.assertEqual(
            response.context["dashboard_stats"][
                "total_materials"
            ],
            8,
        )

    # TD-008 — Ordenação dos materiais

    def test_recent_materials_are_ordered_by_update_and_pk(self):

        older = self.create_material("Material antigo")

        recent = self.create_material("Material recente")

        newest = self.create_material("Material mais recente")

        now = timezone.now()

        Material.objects.filter(
            pk=older.pk
        ).update(
            updated_at=now - timedelta(days=2)
        )

        Material.objects.filter(
            pk__in=[recent.pk, newest.pk]
        ).update(
            updated_at=now
        )

        response = self.client.get(self.dashboard_url)

        self.assertEqual(
            list(response.context["recent_materials"]),
            [newest, recent, older],
        )


    # TD-009 — Herança de templates

    def test_dashboard_uses_correct_templates(self):

        response = self.client.get(self.dashboard_url)

        self.assertTemplateUsed(
            response,
            "accounts/home.html",
        )

        self.assertTemplateUsed(
            response,
            "layouts/app.html",
        )

        self.assertTemplateUsed(
            response,
            "base.html",
        )

    # TD-010 — Indicadores no HTML

    def test_dashboard_displays_statistics(self):

        self.create_material("Atividade 01")
        self.create_material("Atividade 02")

        self.create_material(
            "Avaliação 01",
            Material.MaterialType.EXAM,
        )

        response = self.client.get(self.dashboard_url)

        self.assertContains(response, "Total de materiais")
        self.assertContains(response, "Atividades em folha")
        self.assertContains(response, "Avaliações")

        for value in (3, 2, 1):

            self.assertContains(
                response,
                f'<span class="stat-card__value">{value}</span>',
                html=True,
                count=1,
            )

    # TD-011 — Materiais recentes

    def test_dashboard_displays_recent_materials(self):

        material = self.create_material(
            "Revisão de matemática"
        )

        response = self.client.get(self.dashboard_url)

        self.assertContains(
            response,
            "Materiais recentes",
        )

        self.assertContains(response, material.title)

        self.assertContains(
            response,
            material.get_subject_display(),
        )

        self.assertContains(
            response,
            material.get_material_type_display(),
        )

    # TD-012 — Estado vazio

    def test_dashboard_displays_empty_state(self):

        response = self.client.get(self.dashboard_url)

        self.assertContains(
            response,
            "Sua biblioteca começa aqui",
        )

        self.assertContains(
            response,
            "Criar primeiro material",
        )

        self.assertNotContains(
            response,
            'class="dashboard-table"',
        )

    # TD-013 — Links de navegação

    def test_dashboard_displays_navigation_links(self):

        material = self.create_material(
            "Atividade de matemática"
        )

        response = self.client.get(self.dashboard_url)

        create_url = reverse("materials:create")
        library_url = reverse("materials:list")

        edit_url = reverse(
            "materials:edit",
            args=[material.pk],
        )

        self.assertContains(
            response,
            f'href="{create_url}"',
        )

        self.assertContains(
            response,
            f'href="{library_url}"',
        )

        self.assertContains(
            response,
            f'href="{edit_url}"',
        )

    # TD-014 — Privacidade na interface

    def test_dashboard_does_not_render_private_materials(self):

        own_material = self.create_material(
            "Meu material pedagógico"
        )

        private_material = self.create_material(
            "Material confidencial de outro professor",
            owner=self.other_teacher,
        )

        response = self.client.get(self.dashboard_url)

        self.assertContains(
            response,
            own_material.title,
        )

        self.assertNotContains(
            response,
            private_material.title,
        )

        private_edit_url = reverse(
            "materials:edit",
            args=[private_material.pk],
        )

        self.assertNotContains(
            response,
            f'href="{private_edit_url}"',
        )

    # TD-015 — Proteção contra XSS

    def test_dashboard_escapes_material_title(self):

        self.create_material(
            '<script>alert("XSS")</script>'
        )

        response = self.client.get(self.dashboard_url)

        self.assertNotContains(
            response,
            '<script>alert("XSS")</script>',
        )

        self.assertContains(
            response,
            "&lt;script&gt;",
        )
