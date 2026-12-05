import os

from django.conf import settings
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
