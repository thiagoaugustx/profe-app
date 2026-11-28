from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.test import TestCase

from .models import Material

from django.contrib.auth.models import Permission
from django.urls import reverse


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