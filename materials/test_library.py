
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Material


User = get_user_model()


class MaterialLibraryTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            email="professor.a@example.test"
        )

        cls.other_user = User.objects.create_user(
            email="professor.b@example.test"
        )

        cls.math_activity = Material.objects.create(
            owner=cls.owner,
            title="Atividade de adição",
            subject=Material.Subject.MATHEMATICS,
            material_type=Material.MaterialType.ACTIVITY,
            content="Calcule: 10 + 20.",
        )

        cls.history_activity = Material.objects.create(
            owner=cls.owner,
            title="Atividade de História",
            subject=Material.Subject.HISTORY,
            material_type=Material.MaterialType.ACTIVITY,
            content="Explique o conteúdo estudado.",
        )

        cls.math_exam = Material.objects.create(
            owner=cls.owner,
            title="Prova de Matemática",
            subject=Material.Subject.MATHEMATICS,
            material_type=Material.MaterialType.EXAM,
            content="Resolva as questões.",
        )

        cls.private_material = Material.objects.create(
            owner=cls.other_user,
            title="Atividade privada de adição",
            subject=Material.Subject.MATHEMATICS,
            material_type=Material.MaterialType.ACTIVITY,
            content="Conteúdo privado fictício.",
        )

    def setUp(self):
        self.url = reverse("materials:list")

    def get_material_ids(self, response):
        return [
            material.pk
            for material in response.context["page_obj"]
        ]

    def create_extra_materials(self, quantity=12):
        Material.objects.bulk_create([
            Material(
                owner=self.owner,
                title=f"Revisao {number}",
                subject=Material.Subject.MATHEMATICS,
                material_type=Material.MaterialType.ACTIVITY,
                content="Conteúdo fictício.",
            )
            for number in range(quantity)
        ])

    def test_anonymous_user_cannot_access_library(self):
        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.url}",
        )

    def test_unsupported_http_method_is_blocked(self):
        self.client.force_login(self.owner)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 405)

    def test_library_displays_only_owned_materials(self):
        self.client.force_login(self.owner)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertCountEqual(
            self.get_material_ids(response),
            [
                self.math_activity.pk,
                self.history_activity.pk,
                self.math_exam.pk,
            ],
        )

        self.assertNotContains(
            response,
            self.private_material.title,
        )

    def test_materials_are_ordered_by_update_and_id(self):
        self.client.force_login(self.owner)

        Material.objects.filter(owner=self.owner).update(
            updated_at=timezone.now()
        )

        response = self.client.get(self.url)

        self.assertEqual(
            self.get_material_ids(response),
            [
                self.math_exam.pk,
                self.history_activity.pk,
                self.math_activity.pk,
            ],
        )

    def test_empty_library(self):
        empty_user = User.objects.create_user(
            email="empty@example.test"
        )

        self.client.force_login(empty_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.get_material_ids(response), [])

        self.assertContains(
            response,
            "Nenhum material encontrado.",
        )

    def test_search_by_title(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            self.url,
            {"q": "ADI"},
        )

        self.assertEqual(
            self.get_material_ids(response),
            [self.math_activity.pk],
        )

    def test_filter_by_subject(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            self.url,
            {"subject": Material.Subject.MATHEMATICS},
        )

        self.assertCountEqual(
            self.get_material_ids(response),
            [
                self.math_activity.pk,
                self.math_exam.pk,
            ],
        )

    def test_filter_by_material_type(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            self.url,
            {"material_type": Material.MaterialType.EXAM},
        )

        self.assertEqual(
            self.get_material_ids(response),
            [self.math_exam.pk],
        )

    def test_combined_filters(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            self.url,
            {
                "q": "Atividade",
                "subject": Material.Subject.MATHEMATICS,
                "material_type": Material.MaterialType.ACTIVITY,
            },
        )

        self.assertEqual(
            self.get_material_ids(response),
            [self.math_activity.pk],
        )

    def test_invalid_filters_return_no_materials(self):
        self.client.force_login(self.owner)

        invalid_filters = [
            {"subject": "invalid_subject"},
            {"material_type": "invalid_type"},
            {"q": "A" * 201},
        ]

        for filters in invalid_filters:
            with self.subTest(filters=filters):

                response = self.client.get(
                    self.url,
                    filters,
                )

                self.assertEqual(response.status_code, 200)

                self.assertEqual(
                    self.get_material_ids(response),
                    [],
                )

                self.assertTrue(
                    response.context["filter_form"].errors
                )

    def test_search_without_results(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            self.url,
            {"q": "material inexistente"},
        )

        self.assertEqual(
            self.get_material_ids(response),
            [],
        )

    def test_library_pagination(self):
        self.client.force_login(self.owner)

        self.create_extra_materials()

        first_page = self.client.get(
            self.url,
            {"page": 1},
        )

        second_page = self.client.get(
            self.url,
            {"page": 2},
        )

        first_ids = self.get_material_ids(first_page)
        second_ids = self.get_material_ids(second_page)

        self.assertEqual(len(first_ids), 10)
        self.assertEqual(len(second_ids), 5)

        self.assertEqual(
            first_page.context["page_obj"].paginator.count,
            15,
        )

        self.assertFalse(
            set(first_ids).intersection(second_ids)
        )

        self.assertNotIn(
            self.private_material.pk,
            first_ids + second_ids,
        )

    def test_pagination_preserves_filters(self):
        self.client.force_login(self.owner)

        self.create_extra_materials()

        Material.objects.create(
            owner=self.other_user,
            title="Revisao privada",
            subject=Material.Subject.MATHEMATICS,
            material_type=Material.MaterialType.ACTIVITY,
            content="Conteúdo privado.",
        )

        filters = {
            "q": "Revisao",
            "subject": Material.Subject.MATHEMATICS,
            "material_type": Material.MaterialType.ACTIVITY,
        }

        first_page = self.client.get(
            self.url,
            filters,
        )

        self.assertContains(
            first_page,
            "?q=Revisao&amp;subject=mathematics"
            "&amp;material_type=activity&amp;page=2",
        )

        second_page = self.client.get(
            self.url,
            {**filters, "page": 2},
        )

        self.assertEqual(
            second_page.context["page_obj"].paginator.count,
            12,
        )

        self.assertEqual(
            len(self.get_material_ids(second_page)),
            2,
        )

        for material in second_page.context["page_obj"]:
            self.assertEqual(material.owner, self.owner)
            self.assertIn("Revisao", material.title)

    def test_invalid_page_numbers_are_handled(self):
        self.client.force_login(self.owner)

        self.create_extra_materials()

        invalid_page = self.client.get(
            self.url,
            {"page": "abc"},
        )

        excessive_page = self.client.get(
            self.url,
            {"page": 99999},
        )

        self.assertEqual(
            invalid_page.context["page_obj"].number,
            1,
        )

        self.assertEqual(
            excessive_page.context["page_obj"].number,
            2,
        )
