
from html.parser import HTMLParser

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Material


User = get_user_model()


class MaterialCopyInterfaceTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.teacher = User.objects.create_user(
            email="professor@example.test"
        )

        cls.material = Material.objects.create(
            owner=cls.teacher,
            title="Atividade de multiplicação",
            subject=Material.Subject.MATHEMATICS,
            material_type=Material.MaterialType.ACTIVITY,
            content=(
                "ATIVIDADE DE MATEMÁTICA\n\n"
                "1. Resolva: 5 x 4.\n"
                "2. Resolva: 8 x 3."
            ),
        )

    def setUp(self):

        self.client.force_login(self.teacher)

        self.url = reverse(
            "materials:copy",
            args=[self.material.pk],
        )

    def test_copy_uses_shared_layout(self):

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
            "css/material-copy.css",
        )

    def test_copy_displays_material_information(self):

        response = self.client.get(self.url)

        self.assertContains(
            response,
            self.material.title,
        )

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
            "copy-summary__date",
        )

    def test_copy_content_is_readonly(self):

        response = self.client.get(self.url)

        class TextareaParser(HTMLParser):

            def __init__(self):
                super().__init__()
                self.attributes = None

            def handle_starttag(self, tag, attrs):

                attributes = dict(attrs)

                if (
                    tag == "textarea"
                    and attributes.get("id") == "material-content"
                ):
                    self.attributes = attributes

        parser = TextareaParser()
        parser.feed(response.content.decode())
        parser.close()

        self.assertIsNotNone(parser.attributes)

        self.assertIn(
            "readonly",
            parser.attributes,
        )

    def test_copy_preserves_text_and_line_breaks(self):

        response = self.client.get(self.url)

        self.assertContains(
            response,
            self.material.content,
        )

    def test_copy_preserves_content_whitespace(self):

        content = "\n  Questão 1\n\nQuestão 2  \n"

        self.material.content = content

        self.material.save(
            update_fields=["content"]
        )

        response = self.client.get(self.url)

        class ContentParser(HTMLParser):

            def __init__(self):
                super().__init__()
                self.inside_content = False
                self.parts = []

            def handle_starttag(self, tag, attrs):

                attributes = dict(attrs)

                if (
                    tag == "textarea"
                    and attributes.get("id") == "material-content"
                ):
                    self.inside_content = True

            def handle_endtag(self, tag):

                if tag == "textarea":
                    self.inside_content = False

            def handle_data(self, data):

                if self.inside_content:
                    self.parts.append(data)

        parser = ContentParser()
        parser.feed(response.content.decode())
        parser.close()

        rendered_content = "".join(parser.parts)

        self.assertEqual(
            rendered_content,
            "\n" + content,
        )

    def test_copy_displays_required_controls(self):

        response = self.client.get(self.url)

        self.assertContains(
            response,
            'id="copy-button"',
        )

        self.assertContains(
            response,
            'id="material-content"',
        )

        self.assertContains(
            response,
            'id="copy-status"',
        )

        self.assertContains(
            response,
            'role="status"',
        )

        self.assertContains(
            response,
            'aria-describedby="copy-instructions"',
        )

    def test_copy_includes_required_scripts(self):

        response = self.client.get(self.url)

        self.assertContains(
            response,
            "materials/js/copy_material.js",
        )

        self.assertContains(
            response,
            "js/navigation.js",
        )

    def test_copy_displays_navigation_actions(self):

        response = self.client.get(self.url)

        edit_url = reverse(
            "materials:edit",
            args=[self.material.pk],
        )

        library_url = reverse("materials:list")

        self.assertContains(
            response,
            f'href="{edit_url}"',
        )

        self.assertContains(
            response,
            f'href="{library_url}"',
        )

        self.assertContains(
            response,
            "Editar material",
        )

        self.assertContains(
            response,
            "Voltar à biblioteca",
        )

    def test_copy_provides_manual_instructions(self):

        response = self.client.get(self.url)

        self.assertContains(response, "<noscript>")

        self.assertContains(
            response,
            "a função de copiar do seu dispositivo.",
        )

        self.assertContains(
            response,
            "O conteúdo será copiado como texto simples.",
        )
