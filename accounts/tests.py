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