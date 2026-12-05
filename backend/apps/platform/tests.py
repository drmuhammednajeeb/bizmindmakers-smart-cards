from django.conf import settings
from django.test import override_settings
from django.contrib.auth import get_user_model
from django.core.cache import caches
from django.test import TestCase, override_settings
from rest_framework.test import APIClient
from unittest.mock import patch

from apps.cards.models import Card
from apps.organizations.models import Organization

User = get_user_model()


class PlatformAdminAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff = User.objects.create_superuser(email="platform@example.com", password="Strong-pass-123")
        self.member = User.objects.create_user(email="member@example.com", password="Strong-pass-123")
        self.organization = Organization.objects.create(name="Platform Org", slug="platform-org")
        self.card = Card.objects.create(
            organization=self.organization, title="Platform Card",
            slug="platform-card", display_name="Platform Contact",
        )

    def test_anonymous_user_cannot_access_platform_api(self):
        self.assertEqual(self.client.get("/api/v1/platform/overview/").status_code, 403)

    def test_non_staff_user_cannot_access_platform_api(self):
        self.client.force_authenticate(self.member)
        self.assertEqual(self.client.get("/api/v1/platform/overview/").status_code, 403)

    def test_staff_can_read_platform_overview_and_lists(self):
        self.client.force_authenticate(self.staff)
        overview = self.client.get("/api/v1/platform/overview/")
        self.assertEqual(overview.status_code, 200)
        self.assertEqual(overview.data["organizations"], 1)
        self.assertEqual(overview.data["cards"], 1)
        self.assertEqual(self.client.get("/api/v1/platform/organizations/").status_code, 200)
        self.assertEqual(self.client.get("/api/v1/platform/users/").status_code, 200)
        self.assertEqual(self.client.get("/api/v1/platform/cards/").status_code, 200)

    def test_staff_can_suspend_organization_and_public_card_becomes_hidden(self):
        self.client.force_authenticate(self.staff)
        response = self.client.patch(
            f"/api/v1/platform/organizations/{self.organization.id}/status/",
            {"is_active": False}, format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get("/api/v1/cards/public/cards/platform-card/").status_code, 404)

    def test_staff_can_suspend_user_but_not_self(self):
        self.client.force_authenticate(self.staff)
        response = self.client.patch(
            f"/api/v1/platform/users/{self.member.id}/status/",
            {"is_active": False}, format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.get(pk=self.member.pk).is_active)
        self_response = self.client.patch(
            f"/api/v1/platform/users/{self.staff.id}/status/",
            {"is_active": False}, format="json",
        )
        self.assertEqual(self_response.status_code, 400)

    def test_staff_can_change_card_publication_status(self):
        self.client.force_authenticate(self.staff)
        response = self.client.patch(
            f"/api/v1/platform/cards/{self.card.id}/status/",
            {"status": Card.Status.PUBLISHED}, format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Card.objects.get(pk=self.card.pk).status, Card.Status.PUBLISHED)

    def test_platform_page_requires_staff_login(self):
        response = self.client.get("/platform/")
        self.assertEqual(response.status_code, 302)


from apps.platform.models import AuditLog


class PlatformAuditLogTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff = User.objects.create_superuser(email="audit-platform@example.com", password="Strong-pass-123")
        self.organization = Organization.objects.create(name="Audit Platform Org", slug="audit-platform-org")

    def test_platform_status_mutations_create_audit_events(self):
        self.client.force_authenticate(self.staff)
        self.client.patch(
            f"/api/v1/platform/organizations/{self.organization.id}/status/",
            {"is_active": False}, format="json",
        )
        self.assertTrue(AuditLog.objects.filter(action="organization.status_changed", organization=self.organization).exists())

    def test_only_staff_can_read_platform_audit_log(self):
        self.client.force_authenticate(self.staff)
        self.assertEqual(self.client.get("/api/v1/platform/audit/").status_code, 200)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/v1/platform/audit/").status_code, 403)



class PlatformStaffSafetyTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff = User.objects.create_superuser(
            email="safety-root@example.com", password="Strong-pass-123"
        )
        self.second_staff = User.objects.create_user(
            email="safety-staff@example.com", password="Strong-pass-123",
            is_staff=True,
        )

    def test_staff_cannot_deactivate_themselves(self):
        self.client.force_authenticate(self.staff)
        response = self.client.patch(
            f"/api/v1/platform/users/{self.staff.pk}/status/",
            {"is_active": False}, format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertTrue(User.objects.get(pk=self.staff.pk).is_active)

    def test_last_active_staff_account_cannot_be_deactivated(self):
        self.client.force_authenticate(self.staff)
        response = self.client.patch(
            f"/api/v1/platform/users/{self.second_staff.pk}/status/",
            {"is_active": False}, format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.get(pk=self.second_staff.pk).is_active)

        response = self.client.patch(
            f"/api/v1/platform/users/{self.staff.pk}/status/",
            {"is_active": False}, format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertTrue(User.objects.get(pk=self.staff.pk).is_active)

    def test_last_active_superuser_cannot_be_deactivated_even_if_staff_remains(self):
        self.client.force_authenticate(self.staff)
        response = self.client.patch(
            f"/api/v1/platform/users/{self.staff.pk}/status/",
            {"is_active": False}, format="json",
        )
        self.assertEqual(response.status_code, 400)



class SharedDatabaseCacheTests(TestCase):
    def test_cache_backend_selection_matches_database_configuration(self):
        expected = (
            "django.core.cache.backends.db.DatabaseCache"
            if settings.DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql"
            else "django.core.cache.backends.locmem.LocMemCache"
        )
        self.assertEqual(settings.CACHES["default"]["BACKEND"], expected)

    def test_two_database_cache_instances_share_values(self):
        database_cache = {
            "BACKEND": "django.core.cache.backends.db.DatabaseCache",
            "LOCATION": "django_cache",
        }
        with override_settings(CACHES={
            "default": database_cache,
            "secondary": database_cache,
        }):
            primary = caches["default"]
            secondary = caches["secondary"]
            primary.set("shared-cache-test-key", "visible-to-other-worker", timeout=60)
            self.assertEqual(
                secondary.get("shared-cache-test-key"),
                "visible-to-other-worker",
            )
            primary.delete("shared-cache-test-key")



class ProductionEnvironmentConfigTests(TestCase):
    @patch.dict("os.environ", {"CI": "false"})
    @override_settings(
        DEBUG=False,
        DATABASE_URL="",
        SECRET_KEY="short",
        ALLOWED_HOSTS=["localhost", "127.0.0.1"],
        AUTH_FRONTEND_URL="http://localhost:8000",
        CARD_PUBLIC_BASE_URL="https://cards.example.invalid/c",
        EMAIL_BACKEND="django.core.mail.backends.console.EmailBackend",
        EMAIL_HOST="",
        DEFAULT_FROM_EMAIL="no-reply@bizmindmakers.local",
        EMAIL_USE_TLS=False,
        EMAIL_USE_SSL=False,
        SECURE_SSL_REDIRECT=False,
        SECURE_HSTS_SECONDS=0,
        CACHES={"default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "test",
        }},
    )
    def test_production_check_reports_placeholder_and_unsafe_settings(self):
        from config.checks import production_environment_checks

        errors = production_environment_checks(None)
        error_ids = {error.id for error in errors}
        self.assertTrue({
            "bizmindmakers.E001",
            "bizmindmakers.E002",
            "bizmindmakers.E003",
            "bizmindmakers.E004",
            "bizmindmakers.E005",
            "bizmindmakers.E006",
            "bizmindmakers.E007",
            "bizmindmakers.E008",
            "bizmindmakers.E010",
        }.issubset(error_ids))

    @patch.dict("os.environ", {"CI": "true"})
    @override_settings(
        DEBUG=False,
        DATABASE_URL="postgresql://smartcards:secret@db.example.test:5432/smartcards",
        SECRET_KEY="a-long-random-ci-secret-key-with-more-than-fifty-characters-0123456789",
        ALLOWED_HOSTS=["cards.example.test"],
        AUTH_FRONTEND_URL="https://cards.example.test",
        CARD_PUBLIC_BASE_URL="https://cards.example.test/c",
        EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
        EMAIL_HOST="smtp.example.test",
        DEFAULT_FROM_EMAIL="no-reply@example.test",
        EMAIL_USE_TLS=True,
        EMAIL_USE_SSL=False,
        SECURE_SSL_REDIRECT=True,
        SECURE_HSTS_SECONDS=31536000,
        CACHES={"default": {
            "BACKEND": "django.core.cache.backends.db.DatabaseCache",
            "LOCATION": "django_cache",
        }},
    )
    def test_valid_production_configuration_has_no_custom_errors(self):
        from config.checks import production_environment_checks

        self.assertEqual(production_environment_checks(None), [])


    @patch.dict("os.environ", {"CI": "true"})
    @override_settings(
        DEBUG=False,
        DATABASE_URL="postgresql://smartcards:secret@db.example.test:5432/smartcards",
        CACHES={"default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "test",
        }},
    )
    def test_postgres_production_rejects_process_local_cache(self):
        from config.checks import production_environment_checks

        error_ids = {error.id for error in production_environment_checks(None)}
        self.assertIn("bizmindmakers.E009", error_ids)
