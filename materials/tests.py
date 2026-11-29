
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.test import Client, TestCase
from django.urls import reverse

from .forms import MaterialForm
from .models import Material


User = get_user_model()


class MaterialModelTests(TestCase):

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
            title="Atividade de adição",
            subject=Material.Subject.MATHEMATICS,
            material_type=Material.MaterialType.ACTIVITY,
            content="Calcule: 15 + 23.",
        )

    def test_material_is_created(self):
        material = Material.objects.get(pk=self.material.pk)

        self.assertEqual(material.title, "Atividade de adição")
        self.assertEqual(material.content, "Calcule: 15 + 23.")

    def test_material_has_correct_owner(self):
        self.assertEqual(self.material.owner, self.owner)

    def test_material_string_representation(self):
        self.assertEqual(str(self.material), self.material.title)

    def test_materials_can_be_filtered_by_owner(self):
        materials = Material.objects.filter(owner=self.owner)
        self.assertIn(self.material, materials)

        other_materials = Material.objects.filter(
            owner=self.other_user
        )
        self.assertNotIn(self.material, other_materials)

    def test_material_requires_valid_subject(self):
        self.material.subject = "invalid_subject"

        with self.assertRaises(ValidationError):
            self.material.full_clean()

    def test_material_requires_valid_type(self):
        self.material.material_type = "invalid_type"

        with self.assertRaises(ValidationError):
            self.material.full_clean()

    def test_material_requires_title_and_content(self):
        self.material.title = ""
        self.material.content = ""

        with self.assertRaises(ValidationError) as context:
            self.material.full_clean()

        self.assertIn("title", context.exception.message_dict)
        self.assertIn("content", context.exception.message_dict)

    def test_material_can_be_updated(self):
        self.material.title = "Atividade atualizada"
        self.material.content = "Calcule: 30 + 40."
        self.material.save()

        self.material.refresh_from_db()

        self.assertEqual(self.material.title, "Atividade atualizada")
        self.assertEqual(self.material.content, "Calcule: 30 + 40.")

    def test_owner_cannot_be_deleted_with_materials(self):
        with self.assertRaises(ProtectedError):
            self.owner.delete()


class MaterialAdminTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            email="admin@example.test"
        )

        cls.staff = User.objects.create_user(
            email="staff@example.test",
            is_staff=True,
        )

        cls.staff.user_permissions.add(
            Permission.objects.get(
                content_type__app_label="materials",
                codename="view_material",
            )
        )

        cls.material = Material.objects.create(
            owner=cls.staff,
            title="Atividade fictícia",
            subject=Material.Subject.MATHEMATICS,
            material_type=Material.MaterialType.ACTIVITY,
            content="Calcule: 10 + 20.",
        )

    def test_superuser_can_view_materials(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("admin:materials_material_changelist")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.material.title)

    def test_staff_cannot_view_materials(self):
        self.client.force_login(self.staff)

        response = self.client.get(
            reverse("admin:materials_material_changelist")
        )

        self.assertEqual(response.status_code, 403)

    def test_superuser_cannot_edit_material_in_admin(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse(
                "admin:materials_material_change",
                args=[self.material.pk],
            ),
            {"title": "Título alterado"},
        )

        self.assertEqual(response.status_code, 403)

        self.material.refresh_from_db()

        self.assertEqual(
            self.material.title,
            "Atividade fictícia",
        )


class MaterialFormTests(TestCase):

    def setUp(self):
        self.valid_data = {
            "title": "Atividade de multiplicação",
            "subject": Material.Subject.MATHEMATICS,
            "material_type": Material.MaterialType.ACTIVITY,
            "content": "Calcule: 5 x 4.",
        }

    def test_form_accepts_valid_data(self):
        form = MaterialForm(data=self.valid_data)

        self.assertTrue(form.is_valid())

    def test_form_rejects_empty_data(self):
        form = MaterialForm(data={})

        self.assertFalse(form.is_valid())

        for field in self.valid_data:
            self.assertIn(field, form.errors)

    def test_form_rejects_invalid_subject(self):
        self.valid_data["subject"] = "invalid_subject"

        form = MaterialForm(data=self.valid_data)

        self.assertFalse(form.is_valid())
        self.assertIn("subject", form.errors)

    def test_form_rejects_invalid_material_type(self):
        self.valid_data["material_type"] = "invalid_type"

        form = MaterialForm(data=self.valid_data)

        self.assertFalse(form.is_valid())
        self.assertIn("material_type", form.errors)

    def test_form_rejects_title_over_max_length(self):
        self.valid_data["title"] = "A" * 201

        form = MaterialForm(data=self.valid_data)

        self.assertFalse(form.is_valid())
        self.assertIn("title", form.errors)

    def test_form_does_not_expose_protected_fields(self):
        form = MaterialForm()

        self.assertEqual(
            set(form.fields),
            {"title", "subject", "material_type", "content"},
        )

    def test_form_ignores_submitted_owner(self):
        self.valid_data["owner"] = 999

        form = MaterialForm(data=self.valid_data)

        self.assertTrue(form.is_valid())
        self.assertNotIn("owner", form.cleaned_data)

    def test_form_can_create_unsaved_material(self):
        form = MaterialForm(data=self.valid_data)

        self.assertTrue(form.is_valid())

        material = form.save(commit=False)

        self.assertIsNone(material.pk)
        self.assertIsNone(material.owner_id)
        self.assertEqual(
            material.title,
            "Atividade de multiplicação",
        )
        self.assertEqual(Material.objects.count(), 0)
class MaterialCreateTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            email="professor.a@example.test"
        )

        cls.other_user = User.objects.create_user(
            email="professor.b@example.test"
        )

    def setUp(self):
        self.url = reverse("materials:create")

        self.valid_data = {
            "title": "Atividade de multiplicação",
            "subject": Material.Subject.MATHEMATICS,
            "material_type": Material.MaterialType.ACTIVITY,
            "content": "Calcule: 5 x 4.",
        }

    def test_anonymous_user_cannot_access_create_page(self):
        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.url}",
        )

    def test_anonymous_user_cannot_create_material(self):
        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.url}",
        )

        self.assertEqual(Material.objects.count(), 0)

    def test_authenticated_user_can_access_create_page(self):
        self.client.force_login(self.owner)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            "materials/material_form.html",
        )

    def test_authenticated_user_can_create_material(self):
        self.client.force_login(self.owner)

        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertRedirects(
            response,
            reverse("materials:list"),
        )

        self.assertEqual(Material.objects.count(), 1)

        material = Material.objects.get()

        self.assertEqual(material.owner, self.owner)
        self.assertEqual(material.title, self.valid_data["title"])
        self.assertEqual(material.content, self.valid_data["content"])
        self.assertEqual(material.subject, self.valid_data["subject"])
        self.assertEqual(
            material.material_type,
            self.valid_data["material_type"],
        )

    def test_invalid_data_does_not_create_material(self):
        self.client.force_login(self.owner)

        self.valid_data["title"] = ""

        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("title", response.context["form"].errors)
        self.assertEqual(Material.objects.count(), 0)

    def test_user_cannot_assign_material_to_another_owner(self):
        self.client.force_login(self.owner)

        self.valid_data["owner"] = self.other_user.pk

        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertRedirects(
            response,
            reverse("materials:list"),
        )

        material = Material.objects.get()

        self.assertEqual(material.owner, self.owner)
        self.assertNotEqual(material.owner, self.other_user)

    def test_create_without_csrf_token_is_blocked(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.owner)

        response = csrf_client.post(
            self.url,
            self.valid_data,
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Material.objects.count(), 0)

    def test_unsupported_http_method_is_blocked(self):
        self.client.force_login(self.owner)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 405)
        self.assertEqual(Material.objects.count(), 0)


class MaterialEditTests(TestCase):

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
            title="Atividade original",
            subject=Material.Subject.MATHEMATICS,
            material_type=Material.MaterialType.ACTIVITY,
            content="Calcule: 10 + 20.",
        )

    def setUp(self):
        self.url = reverse(
            "materials:edit",
            args=[self.material.pk],
        )

        self.valid_data = {
            "title": "Atividade atualizada",
            "subject": Material.Subject.HISTORY,
            "material_type": Material.MaterialType.EXAM,
            "content": "Explique o conteúdo estudado.",
        }

    def test_anonymous_user_cannot_access_edit_page(self):
        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.url}",
        )

    def test_anonymous_user_cannot_edit_material(self):
        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.url}",
        )

        self.material.refresh_from_db()

        self.assertEqual(
            self.material.title,
            "Atividade original",
        )

    def test_owner_can_access_edit_page(self):
        self.client.force_login(self.owner)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            "materials/material_form.html",
        )

        self.assertEqual(
            response.context["form"].instance.pk,
            self.material.pk,
        )

        self.assertEqual(
            response.context["form"].initial["title"],
            self.material.title,
        )

    def test_owner_can_edit_material(self):
        self.client.force_login(self.owner)

        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertRedirects(
            response,
            reverse("materials:list"),
        )

        self.material.refresh_from_db()

        for field, value in self.valid_data.items():
            self.assertEqual(
                getattr(self.material, field),
                value,
            )

        self.assertEqual(self.material.owner, self.owner)
        self.assertEqual(Material.objects.count(), 1)

    def test_other_user_cannot_access_edit_page(self):
        self.client.force_login(self.other_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 404)

    def test_other_user_cannot_edit_material(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertEqual(response.status_code, 404)

        self.material.refresh_from_db()

        self.assertEqual(
            self.material.title,
            "Atividade original",
        )

        self.assertEqual(
            self.material.content,
            "Calcule: 10 + 20.",
        )

    def test_invalid_data_does_not_update_material(self):
        self.client.force_login(self.owner)

        self.valid_data["title"] = ""

        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("title", response.context["form"].errors)

        self.material.refresh_from_db()

        self.assertEqual(
            self.material.title,
            "Atividade original",
        )

    def test_owner_cannot_transfer_material_ownership(self):
        self.client.force_login(self.owner)

        self.valid_data["owner"] = self.other_user.pk

        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertRedirects(
            response,
            reverse("materials:list"),
        )

        self.material.refresh_from_db()

        self.assertEqual(self.material.owner, self.owner)

    def test_nonexistent_material_returns_404(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse(
                "materials:edit",
                args=[self.material.pk + 999],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_edit_without_csrf_token_is_blocked(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.owner)

        response = csrf_client.post(
            self.url,
            self.valid_data,
        )

        self.assertEqual(response.status_code, 403)

        self.material.refresh_from_db()

        self.assertEqual(
            self.material.title,
            "Atividade original",
        )

    def test_unsupported_http_method_is_blocked(self):
        self.client.force_login(self.owner)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 405)

        self.assertTrue(
            Material.objects.filter(
                pk=self.material.pk
            ).exists()
        )