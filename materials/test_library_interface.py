
from html.parser import HTMLParser

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Material


User = get_user_model()


class MaterialLibraryInterfaceTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.teacher = User.objects.create_user(
            email="professor@example.test"
        )

        cls.material = Material.objects.create(
            owner=cls.teacher,
            title="Atividade de Matemática",
            subject=Material.Subject.MATHEMATICS,
            material_type=Material.MaterialType.ACTIVITY,
            content="Resolva as questões propostas.",
        )

    def setUp(self):

        self.client.force_login(self.teacher)
        self.url = reverse("materials:list")

    def test_library_uses_shared_layout(self):

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            "layouts/app.html",
        )

        self.assertTemplateUsed(
            response,
            "base.html",
        )

        self.assertContains(
            response,
            "css/library.css",
        )

    def test_library_displays_filter_fields(self):

        response = self.client.get(self.url)

        self.assertContains(response, 'name="q"')
        self.assertContains(response, 'type="search"')
        self.assertContains(response, 'name="subject"')
        self.assertContains(response, 'name="material_type"')
        self.assertContains(response, "Limpar filtros")

    def test_library_displays_material_information(self):

        response = self.client.get(self.url)

        self.assertContains(response, self.material.title)

        self.assertContains(
            response,
            self.material.get_subject_display(),
        )

        self.assertContains(
            response,
            self.material.get_material_type_display(),
        )

        self.assertContains(
            response,
            "library-material__date",
        )

    def test_library_displays_material_actions(self):

        response = self.client.get(self.url)

        for action in ["edit", "duplicate", "copy"]:

            with self.subTest(action=action):

                url = reverse(
                    f"materials:{action}",
                    args=[self.material.pk],
                )

                self.assertContains(response, url)

    def test_duplicate_action_uses_post(self):

        response = self.client.get(self.url)

        duplicate_url = reverse(
            "materials:duplicate",
            args=[self.material.pk],
        )

        class FormParser(HTMLParser):

            def __init__(self):
                super().__init__()

                self.found = False
                self.inside_duplicate_form = False
                self.has_csrf = False

            def handle_starttag(self, tag, attrs):

                attributes = dict(attrs)

                if tag == "form":

                    self.inside_duplicate_form = (
                        attributes.get("action") == duplicate_url
                        and attributes.get("method", "").lower() == "post"
                    )

                    if self.inside_duplicate_form:
                        self.found = True

                elif (
                    tag == "input"
                    and self.inside_duplicate_form
                    and attributes.get("name") == "csrfmiddlewaretoken"
                    and attributes.get("value")
                ):
                    self.has_csrf = True

            def handle_endtag(self, tag):

                if tag == "form":
                    self.inside_duplicate_form = False

        parser = FormParser()
        parser.feed(response.content.decode())
        parser.close()

        self.assertTrue(parser.found)
        self.assertTrue(parser.has_csrf)

    def test_single_material_count(self):

        response = self.client.get(self.url)

        self.assertContains(
            response,
            "1 material encontrado",
        )

    def test_multiple_material_count(self):

        Material.objects.create(
            owner=self.teacher,
            title="Segunda atividade",
            subject=Material.Subject.HISTORY,
            material_type=Material.MaterialType.ACTIVITY,
            content="Conteúdo fictício.",
        )

        response = self.client.get(self.url)

        self.assertContains(
            response,
            "2 materiais encontrados",
        )

    def test_empty_library_displays_create_action(self):

        Material.objects.filter(
            owner=self.teacher,
        ).delete()

        response = self.client.get(self.url)

        self.assertContains(
            response,
            "Nenhum material encontrado.",
        )

        self.assertContains(
            response,
            "Criar primeiro material",
        )

    def test_search_without_results_displays_filter_message(self):

        response = self.client.get(
            self.url,
            {"q": "material inexistente"},
        )

        self.assertContains(
            response,
            "aos filtros selecionados.",
        )

        self.assertNotContains(
            response,
            "Criar primeiro material",
        )

    def test_invalid_filters_display_error_alert(self):

        response = self.client.get(
            self.url,
            {"subject": "invalid_subject"},
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            "Não foi possível aplicar os filtros.",
        )

        self.assertContains(
            response,
            'role="alert"',
        )

    def test_material_title_is_escaped(self):

        self.material.title = "<script>alert(1)</script>"
        self.material.save(update_fields=["title"])

        response = self.client.get(self.url)

        self.assertContains(
            response,
            "&lt;script&gt;alert(1)&lt;/script&gt;",
        )

        self.assertNotContains(
            response,
            "<script>alert(1)</script>",
        )
