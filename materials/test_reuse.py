
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import Material


User = get_user_model()


class MaterialDuplicateTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.owner = User.objects.create_user(
            email="professor.a@example.test"
        )

        cls.other_user = User.objects.create_user(
            email="professor.b@example.test"
        )

        cls.original = Material.objects.create(
            owner=cls.owner,
            title="Atividade de Matemática",
            subject=Material.Subject.MATHEMATICS,
            material_type=Material.MaterialType.ACTIVITY,
            content="Calcule: 10 + 20.",
        )

    def setUp(self):

        self.url = reverse(
            "materials:duplicate",
            args=[self.original.pk],
        )

    def get_duplicate(self):

        return Material.objects.exclude(
            pk=self.original.pk
        ).get(owner=self.owner)

    def test_owner_can_duplicate_material(self):

        self.client.force_login(self.owner)

        response = self.client.post(self.url)

        duplicate = self.get_duplicate()

        self.assertRedirects(
            response,
            reverse(
                "materials:edit",
                args=[duplicate.pk],
            ),
        )

        self.assertEqual(Material.objects.count(), 2)

        self.assertNotEqual(
            duplicate.pk,
            self.original.pk,
        )

        self.assertEqual(
            duplicate.title,
            "Cópia de Atividade de Matemática",
        )

        self.assertEqual(
            duplicate.owner,
            self.owner,
        )

        self.assertEqual(
            duplicate.subject,
            self.original.subject,
        )

        self.assertEqual(
            duplicate.material_type,
            self.original.material_type,
        )

        self.assertEqual(
            duplicate.content,
            self.original.content,
        )

    def test_duplicate_is_independent_from_original(self):

        self.client.force_login(self.owner)

        original_updated_at = self.original.updated_at

        self.client.post(self.url)

        duplicate = self.get_duplicate()

        response = self.client.post(
            reverse(
                "materials:edit",
                args=[duplicate.pk],
            ),
            {
                "title": "Atividade adaptada",
                "subject": Material.Subject.HISTORY,
                "material_type": Material.MaterialType.EXAM,
                "content": "Novo conteúdo da atividade.",
            },
        )

        self.assertRedirects(
            response,
            reverse("materials:list"),
        )

        duplicate.refresh_from_db()
        self.original.refresh_from_db()

        self.assertEqual(
            duplicate.title,
            "Atividade adaptada",
        )

        self.assertEqual(
            duplicate.content,
            "Novo conteúdo da atividade.",
        )

        self.assertEqual(
            self.original.title,
            "Atividade de Matemática",
        )

        self.assertEqual(
            self.original.content,
            "Calcule: 10 + 20.",
        )

        self.assertEqual(
            self.original.subject,
            Material.Subject.MATHEMATICS,
        )

        self.assertEqual(
            self.original.material_type,
            Material.MaterialType.ACTIVITY,
        )

        self.assertEqual(
            self.original.updated_at,
            original_updated_at,
        )

    def test_anonymous_user_cannot_duplicate_material(self):

        response = self.client.post(self.url)

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.url}",
        )

        self.assertEqual(Material.objects.count(), 1)

    def test_other_user_cannot_duplicate_material(self):

        self.client.force_login(self.other_user)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 404)

        self.assertEqual(Material.objects.count(), 1)

    def test_get_method_cannot_duplicate_material(self):

        self.client.force_login(self.owner)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 405)

        self.assertEqual(Material.objects.count(), 1)

    def test_duplicate_without_csrf_token_is_blocked(self):

        csrf_client = Client(
            enforce_csrf_checks=True
        )

        csrf_client.force_login(self.owner)

        response = csrf_client.post(self.url)

        self.assertEqual(response.status_code, 403)

        self.assertEqual(Material.objects.count(), 1)

    def test_nonexistent_material_returns_404(self):

        self.client.force_login(self.owner)

        url = reverse(
            "materials:duplicate",
            args=[self.original.pk + 999],
        )

        response = self.client.post(url)

        self.assertEqual(response.status_code, 404)

        self.assertEqual(Material.objects.count(), 1)

    def test_duplicate_title_respects_max_length(self):

        self.client.force_login(self.owner)

        max_length = Material._meta.get_field(
            "title"
        ).max_length

        self.original.title = "A" * max_length

        self.original.save()

        response = self.client.post(self.url)

        duplicate = self.get_duplicate()

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            len(duplicate.title),
            max_length,
        )

        self.assertTrue(
            duplicate.title.startswith("Cópia de ")
        )

        duplicate.full_clean()

    def test_duplicate_ignores_submitted_fields(self):

        self.client.force_login(self.owner)

        response = self.client.post(
            self.url,
            {
                "owner": self.other_user.pk,
                "title": "Título manipulado",
                "content": "Conteúdo manipulado",
            },
        )

        duplicate = self.get_duplicate()

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            duplicate.owner,
            self.owner,
        )

        self.assertEqual(
            duplicate.title,
            "Cópia de Atividade de Matemática",
        )

        self.assertEqual(
            duplicate.content,
            self.original.content,
        )

        self.assertFalse(
            Material.objects.filter(
                owner=self.other_user
            ).exists()
        )

class MaterialCopyTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.owner = User.objects.create_user(
            email="professor.a@example.test"
        )

        cls.other_user = User.objects.create_user(
            email="professor.b@example.test"
        )

        cls.material = Material.objects.create(
            owner=cls.owner,
            title="Atividade de Matemática",
            subject=Material.Subject.MATHEMATICS,
            material_type=Material.MaterialType.ACTIVITY,
            content="Questão 1: Calcule 10 + 20.\n\n"
                    "Questão 2: Explique sua resposta.",
        )

    def setUp(self):

        self.url = reverse(
            "materials:copy",
            args=[self.material.pk],
        )

    def test_owner_can_access_copy_page(self):

        self.client.force_login(self.owner)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            "materials/material_copy.html",
        )

        self.assertEqual(
            response.context["material"],
            self.material,
        )

        self.assertContains(
            response,
            self.material.content,
        )

        self.assertContains(response, "readonly")

    def test_anonymous_user_cannot_access_copy_page(self):

        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.url}",
        )

    def test_other_user_cannot_access_copy_page(self):

        self.client.force_login(self.other_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 404)

        self.assertNotContains(
            response,
            self.material.content,
            status_code=404,
        )

    def test_nonexistent_material_returns_404(self):

        self.client.force_login(self.owner)

        url = reverse(
            "materials:copy",
            args=[self.material.pk + 999],
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

    def test_post_method_is_not_allowed(self):

        self.client.force_login(self.owner)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 405)

    def test_copy_page_does_not_modify_material(self):

        self.client.force_login(self.owner)

        original_content = self.material.content
        original_updated_at = self.material.updated_at

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.material.refresh_from_db()

        self.assertEqual(
            self.material.content,
            original_content,
        )

        self.assertEqual(
            self.material.updated_at,
            original_updated_at,
        )

        self.assertEqual(Material.objects.count(), 1)

    def test_material_content_is_escaped(self):

        self.client.force_login(self.owner)

        self.material.content = (
            '</textarea><script>alert("teste")</script>'
        )

        self.material.save()

        response = self.client.get(self.url)

        self.assertContains(
            response,
            "&lt;/textarea&gt;&lt;script&gt;",
        )

        self.assertNotContains(
            response,
            '<script>alert("teste")</script>',
        )
