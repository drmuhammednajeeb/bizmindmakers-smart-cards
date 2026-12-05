from urllib.parse import parse_qs, urlparse

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core import mail
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

User = get_user_model()
STRONG_PASSWORD = "V3ry-Strong-Card-Password-98!"


class UserManagerTests(TestCase):
    def test_user_manager_rejects_missing_or_whitespace_email(self):
        with self.assertRaisesMessage(ValueError, "An email address is required."):
            User.objects.create_user(email=None, password=STRONG_PASSWORD)
        with self.assertRaisesMessage(ValueError, "An email address is required."):
            User.objects.create_user(email="   ", password=STRONG_PASSWORD)

    def test_user_manager_normalizes_email_case_and_whitespace(self):
        user = User.objects.create_user(
            email="  USER.Name@EXAMPLE.COM  ",
            password=STRONG_PASSWORD,
        )
        self.assertEqual(user.email, "user.name@example.com")
        self.assertFalse(user.is_email_verified)
        self.assertEqual(str(user), "user.name@example.com")

    def test_superuser_manager_rejects_non_staff_flag(self):
        with self.assertRaisesMessage(ValueError, "Superuser must have is_staff=True."):
            User.objects.create_superuser(
                email="invalid-staff@example.com",
                password=STRONG_PASSWORD,
                is_staff=False,
            )

    def test_superuser_manager_rejects_non_superuser_flag(self):
        with self.assertRaisesMessage(ValueError, "Superuser must have is_superuser=True."):
            User.objects.create_superuser(
                email="invalid-superuser@example.com",
                password=STRONG_PASSWORD,
                is_superuser=False,
            )


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    AUTH_FRONTEND_URL="https://cards.example.test",
    REST_FRAMEWORK={
        "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
        "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
        "DEFAULT_THROTTLE_CLASSES": ["rest_framework.throttling.AnonRateThrottle"],
        "DEFAULT_THROTTLE_RATES": {"anon": "1000/hour"},
    },
)
class AccountAuthenticationTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.csrf_client = APIClient(enforce_csrf_checks=True)

    def _csrf_headers(self, client):
        response = client.get("/api/v1/auth/csrf/")
        self.assertEqual(response.status_code, 200)
        token = client.cookies["csrftoken"].value
        return {"HTTP_X_CSRFTOKEN": token}

    def _register_and_get_verification_token(self, email="new@example.com"):
        headers = self._csrf_headers(self.client)
        response = self.client.post(
            "/api/v1/auth/register/",
            {
                "email": email,
                "display_name": "New Customer",
                "password": STRONG_PASSWORD,
            },
            format="json",
            **headers,
        )
        self.assertEqual(response.status_code, 202)
        self.assertEqual(len(mail.outbox), 1)
        link = next(
            part for part in mail.outbox[0].body.split()
            if part.startswith("https://cards.example.test/dashboard/?flow=verify-email&")
        )
        return parse_qs(urlparse(link).query)["token"][0]

    def test_csrf_endpoint_sets_cookie(self):
        response = self.client.get("/api/v1/auth/csrf/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("csrftoken", self.client.cookies)

    def test_registration_requires_csrf_token(self):
        response = self.csrf_client.post(
            "/api/v1/auth/register/",
            {"email": "csrf@example.com", "display_name": "CSRF", "password": STRONG_PASSWORD},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
        self.assertFalse(User.objects.filter(email="csrf@example.com").exists())

    def test_registration_creates_unverified_user_and_sends_verification_email(self):
        token = self._register_and_get_verification_token()
        user = User.objects.get(email="new@example.com")
        self.assertIsNone(user.email_verified_at)
        self.assertIn("/dashboard/?flow=verify-email&token=", mail.outbox[0].body)
        self.assertTrue(token)

    def test_duplicate_registration_does_not_disclose_existing_account(self):
        User.objects.create_user(email="existing@example.com", password=STRONG_PASSWORD)
        headers = self._csrf_headers(self.client)
        response = self.client.post(
            "/api/v1/auth/register/",
            {"email": "existing@example.com", "display_name": "Existing", "password": STRONG_PASSWORD},
            format="json",
            **headers,
        )
        self.assertEqual(response.status_code, 202)
        self.assertEqual(len(mail.outbox), 0)

    def test_email_verification_enables_login(self):
        token = self._register_and_get_verification_token()
        headers = self._csrf_headers(self.client)
        response = self.client.post(
            "/api/v1/auth/verify-email/",
            {"token": token},
            format="json",
            **headers,
        )
        self.assertEqual(response.status_code, 200)
        user = User.objects.get(email="new@example.com")
        self.assertIsNotNone(user.email_verified_at)

    def test_resend_verification_sends_new_token_without_disclosing_account_state(self):
        headers = self._csrf_headers(self.client)
        pending = User.objects.create_user(
            email="pending@example.com",
            password=STRONG_PASSWORD,
        )
        response = self.client.post(
            "/api/v1/auth/verification/resend/",
            {"email": pending.email},
            format="json",
            **headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)

        pending.email_verified_at = timezone.now()
        pending.save(update_fields=["email_verified_at"])
        verified_response = self.client.post(
            "/api/v1/auth/verification/resend/",
            {"email": pending.email},
            format="json",
            **headers,
        )
        self.assertEqual(verified_response.status_code, 200)
        self.assertEqual(response.data["detail"], verified_response.data["detail"])
        self.assertEqual(len(mail.outbox), 1)

    def test_invalid_verification_token_is_rejected(self):
        headers = self._csrf_headers(self.client)
        response = self.client.post(
            "/api/v1/auth/verify-email/",
            {"token": "not-a-valid-token"},
            format="json",
            **headers,
        )
        self.assertEqual(response.status_code, 400)

    def test_unverified_user_cannot_login_without_disclosing_account_state(self):
        User.objects.create_user(email="pending@example.com", password=STRONG_PASSWORD)
        headers = self._csrf_headers(self.client)
        unverified = self.client.post(
            "/api/v1/auth/login/",
            {"email": "pending@example.com", "password": STRONG_PASSWORD},
            format="json",
            **headers,
        )
        unknown = self.client.post(
            "/api/v1/auth/login/",
            {"email": "unknown@example.com", "password": STRONG_PASSWORD},
            format="json",
            **headers,
        )
        self.assertEqual(unverified.status_code, 400)
        self.assertEqual(unknown.status_code, 400)
        self.assertEqual(unverified.data["detail"], "Email or password is incorrect.")
        self.assertEqual(unverified.data["detail"], unknown.data["detail"])

    def test_verified_user_can_login_and_read_current_profile(self):
        user = User.objects.create_user(
            email="verified@example.com",
            password=STRONG_PASSWORD,
            display_name="Verified Customer",
            email_verified_at=timezone.now(),
        )
        headers = self._csrf_headers(self.client)
        response = self.client.post(
            "/api/v1/auth/login/",
            {"email": user.email, "password": STRONG_PASSWORD},
            format="json",
            **headers,
        )
        self.assertEqual(response.status_code, 200)
        profile = self.client.get("/api/v1/auth/me/")
        self.assertEqual(profile.status_code, 200)
        self.assertEqual(profile.data["email"], user.email)
        self.assertTrue(profile.data["email_verified"])

    def test_login_rejects_missing_csrf_token(self):
        User.objects.create_user(
            email="verified@example.com",
            password=STRONG_PASSWORD,
            email_verified_at=timezone.now(),
        )
        response = self.csrf_client.post(
            "/api/v1/auth/login/",
            {"email": "verified@example.com", "password": STRONG_PASSWORD},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_logout_ends_authenticated_session(self):
        user = User.objects.create_user(
            email="verified@example.com",
            password=STRONG_PASSWORD,
            email_verified_at=timezone.now(),
        )
        self.client.force_login(user)
        headers = self._csrf_headers(self.client)
        response = self.client.post("/api/v1/auth/logout/", {}, format="json", **headers)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.client.get("/api/v1/auth/me/").status_code, 403)

    def test_password_reset_request_has_generic_response(self):
        headers = self._csrf_headers(self.client)
        missing = self.client.post(
            "/api/v1/auth/password-reset/",
            {"email": "missing@example.com"},
            format="json",
            **headers,
        )
        self.assertEqual(missing.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)

        User.objects.create_user(
            email="reset@example.com",
            password=STRONG_PASSWORD,
            email_verified_at=timezone.now(),
        )
        existing = self.client.post(
            "/api/v1/auth/password-reset/",
            {"email": "reset@example.com"},
            format="json",
            **headers,
        )
        self.assertEqual(existing.status_code, 200)
        self.assertEqual(missing.data["detail"], existing.data["detail"])
        self.assertEqual(len(mail.outbox), 1)

    def test_password_reset_token_changes_password(self):
        user = User.objects.create_user(
            email="reset@example.com",
            password=STRONG_PASSWORD,
            email_verified_at=timezone.now(),
        )
        headers = self._csrf_headers(self.client)
        request_response = self.client.post(
            "/api/v1/auth/password-reset/",
            {"email": user.email},
            format="json",
            **headers,
        )
        self.assertEqual(request_response.status_code, 200)
        link = next(
            part for part in mail.outbox[0].body.split()
            if part.startswith("https://cards.example.test/dashboard/?flow=reset-password&")
        )
        query = parse_qs(urlparse(link).query)
        new_password = "Another-Strong-Password-2026!"
        confirm = self.client.post(
            "/api/v1/auth/password-reset/confirm/",
            {
                "uid": query["uid"][0],
                "token": query["token"][0],
                "new_password": new_password,
            },
            format="json",
            **headers,
        )
        self.assertEqual(confirm.status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.check_password(new_password))
        self.assertFalse(user.check_password(STRONG_PASSWORD))
        from apps.platform.models import AuditLog
        self.assertTrue(AuditLog.objects.filter(
            actor=user, action="user.password_reset", target_id=str(user.pk)
        ).exists())

    def test_authenticated_user_can_update_display_name(self):
        user = User.objects.create_user(
            email="profile-update@example.com",
            password=STRONG_PASSWORD,
            display_name="Old Name",
            email_verified_at=timezone.now(),
        )
        self.csrf_client.force_login(user)
        headers = self._csrf_headers(self.csrf_client)
        response = self.csrf_client.patch(
            "/api/v1/auth/me/",
            {"display_name": "Updated Name"},
            format="json",
            **headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["display_name"], "Updated Name")
        user.refresh_from_db()
        self.assertEqual(user.display_name, "Updated Name")

    def test_anonymous_user_cannot_update_display_name(self):
        response = self.client.patch(
            "/api/v1/auth/me/",
            {"display_name": "Anonymous"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_authenticated_user_can_change_password_without_losing_session(self):
        user = User.objects.create_user(
            email="change-password@example.com",
            password=STRONG_PASSWORD,
            email_verified_at=timezone.now(),
        )
        self.csrf_client.force_login(user)
        headers = self._csrf_headers(self.csrf_client)
        new_password = "Brand-New-Strong-Password-2026!"
        response = self.csrf_client.post(
            "/api/v1/auth/password-change/",
            {"current_password": STRONG_PASSWORD, "new_password": new_password},
            format="json",
            **headers,
        )
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.check_password(new_password))
        self.assertEqual(self.csrf_client.get("/api/v1/auth/me/").status_code, 200)
        from apps.platform.models import AuditLog
        self.assertTrue(AuditLog.objects.filter(
            actor=user, action="user.password_changed", target_id=str(user.pk)
        ).exists())

    def test_password_change_rejects_incorrect_current_password(self):
        user = User.objects.create_user(
            email="change-password@example.com",
            password=STRONG_PASSWORD,
            email_verified_at=timezone.now(),
        )
        self.csrf_client.force_login(user)
        headers = self._csrf_headers(self.csrf_client)
        response = self.csrf_client.post(
            "/api/v1/auth/password-change/",
            {"current_password": "Wrong-Current-Password!", "new_password": "Brand-New-Strong-Password-2026!"},
            format="json",
            **headers,
        )
        self.assertEqual(response.status_code, 400)
        user.refresh_from_db()
        self.assertTrue(user.check_password(STRONG_PASSWORD))

    def test_password_change_requires_authentication(self):
        response = self.client.post(
            "/api/v1/auth/password-change/",
            {"current_password": STRONG_PASSWORD, "new_password": "Brand-New-Strong-Password-2026!"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)


    def test_profile_update_rejects_missing_csrf_token(self):
        user = User.objects.create_user(
            email="profile-csrf@example.com",
            password=STRONG_PASSWORD,
            display_name="Before",
            email_verified_at=timezone.now(),
        )
        self.csrf_client.force_login(user)
        response = self.csrf_client.patch(
            "/api/v1/auth/me/",
            {"display_name": "After"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
        user.refresh_from_db()
        self.assertEqual(user.display_name, "Before")

    def test_password_change_rejects_missing_csrf_token(self):
        user = User.objects.create_user(
            email="password-csrf@example.com",
            password=STRONG_PASSWORD,
            email_verified_at=timezone.now(),
        )
        self.csrf_client.force_login(user)
        response = self.csrf_client.post(
            "/api/v1/auth/password-change/",
            {
                "current_password": STRONG_PASSWORD,
                "new_password": "Another-Strong-Password-2026!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 403)
        user.refresh_from_db()
        self.assertTrue(user.check_password(STRONG_PASSWORD))

    def test_logout_rejects_missing_csrf_token_and_keeps_session(self):
        user = User.objects.create_user(
            email="logout-csrf@example.com",
            password=STRONG_PASSWORD,
            email_verified_at=timezone.now(),
        )
        self.csrf_client.force_login(user)
        response = self.csrf_client.post("/api/v1/auth/logout/", {}, format="json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.csrf_client.get("/api/v1/auth/me/").status_code, 200)

    def test_anonymous_user_cannot_read_current_profile(self):
        response = self.client.get("/api/v1/auth/me/")
        self.assertEqual(response.status_code, 403)



class AccountScopedThrottleTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def test_login_endpoint_is_rate_limited_by_scope(self):
        payload = {"email": "missing@example.com", "password": "Wrong-Password-123!"}
        responses = [
            self.client.post("/api/v1/auth/login/", payload, format="json")
            for _ in range(11)
        ]
        self.assertTrue(all(response.status_code == 400 for response in responses[:10]))
        self.assertEqual(responses[10].status_code, 429)
