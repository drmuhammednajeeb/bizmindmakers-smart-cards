import os
import re

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import caches
from django.test import TestCase, override_settings


class ProductionSecurityHeaderTests(TestCase):
    @override_settings(SECURE_SSL_REDIRECT=True, SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO", "https"))
    def test_http_request_redirects_to_https(self):
        response = self.client.get("/dashboard/")
        self.assertEqual(response.status_code, 301)
        self.assertTrue(response["Location"].startswith("https://"))

    @override_settings(
        SECURE_SSL_REDIRECT=True,
        SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO", "https"),
        SECURE_HSTS_SECONDS=31536000,
        SECURE_HSTS_INCLUDE_SUBDOMAINS=True,
        SECURE_REFERRER_POLICY="strict-origin-when-cross-origin",
        SECURE_CROSS_ORIGIN_OPENER_POLICY="same-origin",
        SECURE_CONTENT_TYPE_NOSNIFF=True,
        X_FRAME_OPTIONS="DENY",
        CONTENT_SECURITY_POLICY="default-src 'self'; object-src 'none'; frame-ancestors 'none'",
    )
    def test_https_response_contains_security_headers(self):
        response = self.client.get("/dashboard/", secure=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("max-age=31536000", response["Strict-Transport-Security"])
        self.assertIn("includeSubDomains", response["Strict-Transport-Security"])
        self.assertEqual(response["Referrer-Policy"], "strict-origin-when-cross-origin")
        self.assertEqual(response["Cross-Origin-Opener-Policy"], "same-origin")
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertEqual(response["Content-Security-Policy"], "default-src 'self'; object-src 'none'; frame-ancestors 'none'")



class DatabaseConnectionLifetimeTests(TestCase):
    def test_database_connections_are_not_persisted_by_default(self):
        self.assertEqual(
            settings.DATABASES["default"]["CONN_MAX_AGE"],
            int(os.environ.get("DJANGO_DB_CONN_MAX_AGE", "0")),
        )



class ContentSecurityPolicyNonceTests(TestCase):
    def assert_inline_scripts_have_valid_nonce(self, response):
        self.assertEqual(response.status_code, 200)
        policy = response["Content-Security-Policy"]
        nonce_sources = re.findall(r"'nonce-([^']+)'", policy)
        self.assertEqual(len(nonce_sources), 1)
        self.assertRegex(nonce_sources[0], r"^[A-Za-z0-9+/]+={0,2}$")
        script_tags = re.findall(r"<script\b[^>]*>", response.content.decode("utf-8"))
        self.assertTrue(script_tags)
        for tag in script_tags:
            if re.search(r"\bsrc=", tag, re.IGNORECASE):
                continue
            match = re.search(r'nonce="([^"]+)"', tag)
            self.assertIsNotNone(match, tag)
            self.assertEqual(match.group(1), nonce_sources[0])
        script_policy = policy.split("script-src", 1)[1].split(";", 1)[0]
        self.assertNotIn("unsafe-inline", script_policy)
        return nonce_sources[0]

    def test_customer_dashboard_script_uses_per_response_nonce(self):
        first = self.client.get("/dashboard/")
        second = self.client.get("/dashboard/")
        first_nonce = self.assert_inline_scripts_have_valid_nonce(first)
        second_nonce = self.assert_inline_scripts_have_valid_nonce(second)
        self.assertNotEqual(first_nonce, second_nonce)

    def test_public_card_script_uses_nonce(self):
        from apps.cards.models import Card
        from apps.organizations.models import Organization

        organization = Organization.objects.create(name="Nonce Clinic", slug="nonce-clinic")
        Card.objects.create(
            organization=organization,
            title="Public Card",
            display_name="Nonce Doctor",
            slug="nonce-doctor",
            status="PUBLISHED",
        )
        response = self.client.get("/c/nonce-doctor/")
        self.assert_inline_scripts_have_valid_nonce(response)

    def test_platform_dashboard_script_uses_nonce(self):
        from django.contrib.auth import get_user_model

        user = get_user_model().objects.create_superuser(
            email="nonce-admin@example.com",
            password="Strong-pass-123",
        )
        self.client.force_login(user)
        response = self.client.get("/platform/")
        self.assert_inline_scripts_have_valid_nonce(response)


    def test_django_admin_page_does_not_require_unsafe_inline_scripts(self):
        from django.contrib.auth import get_user_model

        user = get_user_model().objects.create_superuser(
            email="nonce-admin-panel@example.com",
            password="Strong-pass-123",
        )
        self.client.force_login(user)
        response = self.client.get("/admin/")
        self.assert_inline_scripts_have_valid_nonce(response)



class SensitiveResponseCacheControlTests(TestCase):
    def assert_not_cached(self, response):
        self.assertEqual(response["Cache-Control"], "private, no-store")
        self.assertEqual(response["Pragma"], "no-cache")

    def test_customer_dashboard_and_auth_api_are_not_cached(self):
        self.assert_not_cached(self.client.get("/dashboard/"))
        self.assert_not_cached(self.client.get("/api/v1/auth/csrf/"))

    def test_public_card_api_response_is_not_cached(self):
        from apps.cards.models import Card
        from apps.organizations.models import Organization

        organization = Organization.objects.create(
            name="Cache Control Clinic", slug="cache-control-clinic"
        )
        Card.objects.create(
            organization=organization,
            title="Public Card",
            display_name="Cache Safe Contact",
            slug="cache-safe-contact",
            status=Card.Status.PUBLISHED,
        )
        response = self.client.get(
            "/api/v1/cards/public/cards/cache-safe-contact/"
        )
        self.assertEqual(response.status_code, 200)
        self.assert_not_cached(response)

    def test_platform_and_django_admin_pages_are_not_cached(self):
        user = get_user_model().objects.create_superuser(
            email="cache-admin@example.com",
            password="Strong-pass-123",
        )
        self.client.force_login(user)
        self.assert_not_cached(self.client.get("/platform/"))
        self.assert_not_cached(self.client.get("/admin/"))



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
