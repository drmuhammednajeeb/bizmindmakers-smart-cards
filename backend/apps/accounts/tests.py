from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.organizations.models import Membership, Tenant


class SessionAuthenticationAPITests(TestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)
        self.csrf_url = "/api/auth/csrf/"
        self.register_url = "/api/auth/register/"
        self.login_url = "/api/auth/login/"
        self.me_url = "/api/auth/me/"
        self.valid_payload = {
            "email": "new-owner@example.test",
            "password": "Long-Unique-Password-2026!",
            "full_name": "New Owner",
            "workspace_name": "New Workspace",
        }

    def obtain_csrf(self):
        response = self.client.get(self.csrf_url)
        self.assertEqual(response.status_code, 200)
        return self.client.cookies["csrftoken"].value

    def test_registration_requires_csrf(self):
        response = self.client.post(self.register_url, self.valid_payload, format="json")
        self.assertEqual(response.status_code, 403)
        self.assertFalse(User.objects.filter(email=self.valid_payload["email"]).exists())

    def test_registration_creates_user_workspace_and_owner_membership(self):
        token = self.obtain_csrf()
        response = self.client.post(
            self.register_url,
            self.valid_payload,
            format="json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(email=self.valid_payload["email"])
        membership = Membership.objects.select_related("tenant").get(user=user)
        self.assertEqual(membership.role, Membership.Role.OWNER)
        self.assertEqual(membership.tenant.name, "New Workspace")
        self.assertIn("sessionid", self.client.cookies)

    def test_registration_rejects_duplicate_email(self):
        User.objects.create_user(email=self.valid_payload["email"], password=self.valid_payload["password"])
        token = self.obtain_csrf()
        response = self.client.post(
            self.register_url,
            self.valid_payload,
            format="json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(User.objects.filter(email=self.valid_payload["email"]).count(), 1)

    def test_authenticated_user_can_read_own_profile(self):
        user = User.objects.create_user(email="member@example.test", password="Another-Unique-Password-2026!")
        self.client.force_login(user)
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], user.email)

    def test_login_requires_csrf_and_authenticates_email(self):
        user = User.objects.create_user(email="login@example.test", password="Another-Unique-Password-2026!")
        payload = {"email": user.email, "password": "Another-Unique-Password-2026!"}
        blocked = self.client.post(self.login_url, payload, format="json")
        self.assertEqual(blocked.status_code, 403)

        token = self.obtain_csrf()
        response = self.client.post(
            self.login_url, payload, format="json", HTTP_X_CSRFTOKEN=token
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], user.email)
        self.assertIn("sessionid", self.client.cookies)

    def test_login_uses_generic_error_for_invalid_credentials(self):
        token = self.obtain_csrf()
        response = self.client.post(
            self.login_url,
            {"email": "missing@example.test", "password": "wrong-password"},
            format="json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("detail", response.data)

    def test_logout_invalidates_session(self):
        user = User.objects.create_user(email="logout@example.test", password="Another-Unique-Password-2026!")
        self.client.force_login(user)
        token = self.obtain_csrf()
        response = self.client.post(
            "/api/auth/logout/", {}, format="json", HTTP_X_CSRFTOKEN=token
        )
        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.client.get(self.me_url).status_code, 403)

    def test_profile_requires_authentication(self):
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, 403)
