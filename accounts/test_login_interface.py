
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.forms import LoginForm


User = get_user_model()


class LoginInterfaceTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.teacher = User.objects.create_user(
            email="professor@example.test",
        )

    def test_root_redirects_anonymous_user_to_login(self):

        response = self.client.get("/", follow=True)

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            "accounts/login.html",
        )

    def test_root_redirects_authenticated_user_to_dashboard(self):

        self.client.force_login(self.teacher)

        response = self.client.get("/", follow=True)

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            "accounts/home.html",
        )

    def test_login_alias_redirects_correctly(self):

        response = self.client.get("/login/")

        self.assertRedirects(
            response,
            reverse("accounts:login"),
        )

    def test_login_alias_preserves_next_parameter(self):

        response = self.client.get(
            "/login/",
            {"next": "/materials/"},
        )

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next=%2Fmaterials%2F",
            fetch_redirect_response=False,
        )

    def test_login_uses_custom_form_and_base_template(self):

        response = self.client.get(
            reverse("accounts:login")
        )

        self.assertEqual(response.status_code, 200)

        self.assertIsInstance(
            response.context["form"],
            LoginForm,
        )

        self.assertTemplateUsed(
            response,
            "base.html",
        )

    def test_login_displays_required_interface_elements(self):

        response = self.client.get(
            reverse("accounts:login")
        )

        self.assertContains(response, 'type="email"')
        self.assertContains(response, 'type="password"')

        self.assertContains(
            response,
            'name="csrfmiddlewaretoken"',
        )

        self.assertContains(
            response,
            "data-password-toggle",
        )

        self.assertContains(
            response,
            "data-theme-picker",
        )

        self.assertContains(response, "js/login.js")

    def test_invalid_credentials_display_error_message(self):

        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": self.teacher.email,
                "password": "senha-incorreta",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            "Não foi possível entrar.",
        )

        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_dashboard_includes_responsive_navigation(self):

        self.client.force_login(self.teacher)

        response = self.client.get(
            reverse("accounts:home")
        )

        self.assertContains(
            response,
            "data-mobile-menu-toggle",
        )

        self.assertContains(
            response,
            'id="sidebar-panel"',
        )

        self.assertContains(
            response,
            "js/navigation.js",
        )
