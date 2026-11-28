from secrets import token_urlsafe

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AccountAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin_password = token_urlsafe(24)
        cls.admin = User.objects.create_superuser(
            email="responsavel@example.test",
            password=cls.admin_password,
        )

    def test_superuser_can_log_in_with_email(self):
        admin_url = reverse("admin:index")
        response = self.client.post(
            reverse("admin:login"),
            {
                "username": self.admin.email,
                "password": self.admin_password,
                "next": admin_url,
            },
        )
        self.assertRedirects(response, admin_url)

    def test_admin_creates_an_account_without_admin_access(self):
        self.client.force_login(self.admin)
        email = "professor@example.test"
        password = token_urlsafe(24)
        response = self.client.post(
            reverse("admin:accounts_user_add"),
            {"email": email, "password1": password, "password2": password},
        )

        self.assertEqual(response.status_code, 302)
        account = User.objects.get(email=email)
        self.assertTrue(account.check_password(password))
        self.assertFalse(account.is_staff)
        self.assertFalse(account.is_superuser)

class AuthenticationTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.password = token_urlsafe(24)

        cls.user = User.objects.create_user(
            email="professor@example.test",
            password=cls.password,
        )
    def test_login_page_is_available(self):
        response = self.client.get(reverse("accounts:login"))

        self.assertEqual(response.status_code, 200)

    def test_login_with_valid_credentials(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": self.user.email,
                "password": self.password,
            },
        )

        self.assertRedirects(
            response,
            reverse("accounts:home"),
        )

        self.assertIn("_auth_user_id", self.client.session)

    def test_login_with_invalid_password(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": self.user.email,
                "password": "senha-incorreta",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_inactive_user_cannot_login(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": self.user.email,
                "password": self.password,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_anonymous_user_cannot_access_home(self):
        response = self.client.get(reverse("accounts:home"))

        login_url = reverse("accounts:login")
        home_url = reverse("accounts:home")

        self.assertRedirects(
            response,
            f"{login_url}?next={home_url}",
        )

    def test_authenticated_user_can_access_home(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("accounts:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.user.email)

    def test_logout_using_post(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("accounts:logout"))

        self.assertRedirects(
            response,
            reverse("accounts:login"),
        )

        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_using_get_is_not_allowed(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("accounts:logout"))

        self.assertEqual(response.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)

    def test_external_login_redirect_is_blocked(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": self.user.email,
                "password": self.password,
                "next": "https://example.com/",
            },
        )

        self.assertRedirects(
            response,
            reverse("accounts:home"),
        )

    def test_logout_without_csrf_token_is_blocked(self):
        from django.test import Client

        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)

        response = client.post(reverse("accounts:logout"))

        self.assertEqual(response.status_code, 403)
        self.assertIn("_auth_user_id", client.session)