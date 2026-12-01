
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Material


User = get_user_model()


class MaterialEditorInterfaceTests(TestCase):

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
            content="Resolva: 5 x 4.",
        )

    def setUp(self):

        self.client.force_login(self.teacher)

        self.create_url = reverse("materials:create")

        self.edit_url = reverse(
            "materials:edit",
            args=[self.material.pk],
        )

    def test_create_uses_shared_layout(self):

        response = self.client.get(self.create_url)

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
            "css/material-editor.css",
        )

    def test_edit_uses_shared_layout(self):

        response = self.client.get(self.edit_url)

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            "layouts/app.html",
        )

        self.assertContains(
            response,
            "css/material-editor.css",
        )

    def test_create_displays_editor_fields(self):

        response = self.client.get(self.create_url)

        for field in [
            "title",
            "subject",
            "material_type",
            "content",
        ]:

            with self.subTest(field=field):

                self.assertContains(
                    response,
                    f'name="{field}"',
                )

        self.assertContains(response, "<textarea")
        self.assertContains(response, "form-textarea")

    def test_create_displays_correct_labels(self):

        response = self.client.get(self.create_url)

        self.assertContains(
            response,
            "Novo material pedagógico",
        )

        self.assertContains(
            response,
            "Salvar material",
        )

        self.assertContains(
            response,
            "Selecione a disciplina",
        )

        self.assertContains(
            response,
            "Selecione o tipo",
        )

    def test_edit_displays_correct_labels(self):

        response = self.client.get(self.edit_url)

        self.assertContains(
            response,
            "Editar material pedagógico",
        )

        self.assertContains(
            response,
            "Salvar alterações",
        )

    def test_edit_preserves_existing_values(self):

        response = self.client.get(self.edit_url)

        form = response.context["form"]

        self.assertEqual(
            form["title"].value(),
            self.material.title,
        )

        self.assertEqual(
            form["subject"].value(),
            self.material.subject,
        )

        self.assertEqual(
            form["material_type"].value(),
            self.material.material_type,
        )

        self.assertEqual(
            form["content"].value(),
            self.material.content,
        )

    def test_editor_includes_protection_script(self):

        for url in [self.create_url, self.edit_url]:

            with self.subTest(url=url):

                response = self.client.get(url)

                self.assertContains(
                    response,
                    "js/material-editor.js",
                )

                self.assertContains(
                    response,
                    "js/navigation.js",
                )

    def test_initial_editor_has_no_unsaved_submission(self):

        for url in [self.create_url, self.edit_url]:

            with self.subTest(url=url):

                response = self.client.get(url)

                self.assertContains(
                    response,
                    'data-editor-unsaved="false"',
                )

    def test_invalid_submission_displays_error_alert(self):

        response = self.client.post(
            self.create_url,
            {
                "title": "",
                "subject": Material.Subject.MATHEMATICS,
                "material_type": Material.MaterialType.ACTIVITY,
                "content": "Conteúdo de teste.",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            "Não foi possível salvar o material.",
        )

        self.assertContains(
            response,
            'role="alert"',
        )

        self.assertContains(
            response,
            'aria-invalid="true"',
        )

        self.assertContains(
            response,
            'data-editor-unsaved="true"',
        )

    def test_invalid_submission_preserves_content(self):

        content = "Atividade em elaboração.\nQuestão 1."

        response = self.client.post(
            self.create_url,
            {
                "title": "",
                "subject": Material.Subject.MATHEMATICS,
                "material_type": Material.MaterialType.ACTIVITY,
                "content": content,
            },
        )

        self.assertEqual(
            response.context["form"]["content"].value(),
            content,
        )

        self.assertContains(
            response,
            "Atividade em elaboração.",
        )

        self.assertEqual(
            Material.objects.filter(
                owner=self.teacher,
            ).count(),
            1,
        )

    def test_editor_displays_navigation_actions(self):

        response = self.client.get(self.create_url)

        self.assertContains(
            response,
            "Voltar à biblioteca",
        )

        self.assertContains(response, "Cancelar")

        self.assertContains(
            response,
            f'href="{reverse("materials:list")}"',
        )

    def test_editor_escapes_existing_content(self):

        self.material.content = "<script>alert(1)</script>"

        self.material.save(
            update_fields=["content"]
        )

        response = self.client.get(self.edit_url)

        self.assertContains(
            response,
            "&lt;script&gt;alert(1)&lt;/script&gt;",
        )

        self.assertNotContains(
            response,
            "<script>alert(1)</script>",
        )
