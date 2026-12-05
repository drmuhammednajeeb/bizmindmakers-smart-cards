import os
from urllib.parse import urlparse

from django.conf import settings
from django.core.checks import Error, Tags, register


@register(Tags.security, deploy=True)
def production_environment_checks(app_configs, **kwargs):
    if settings.DEBUG:
        return []

    errors = []
    if not settings.DATABASE_URL:
        errors.append(Error(
            "DATABASE_URL is required when DEBUG is disabled.",
            hint="Configure a managed PostgreSQL connection string.",
            id="bizmindmakers.E001",
        ))

    if len(settings.SECRET_KEY) < 50:
        errors.append(Error(
            "DJANGO_SECRET_KEY must contain at least 50 characters.",
            hint="Generate a unique, high-entropy secret and store it only in the host's environment settings.",
            id="bizmindmakers.E002",
        ))

    allowed = {host.lower() for host in settings.ALLOWED_HOSTS}
    if not allowed or "*" in allowed or allowed.issubset({"localhost", "127.0.0.1", "[::1]"}):
        errors.append(Error(
            "DJANGO_ALLOWED_HOSTS must include the actual production hostname and must not be wildcard-only.",
            id="bizmindmakers.E003",
        ))

    frontend = urlparse(settings.AUTH_FRONTEND_URL)
    if frontend.scheme != "https" or not frontend.hostname or frontend.hostname in {"localhost", "127.0.0.1"}:
        errors.append(Error(
            "AUTH_FRONTEND_URL must be an absolute HTTPS URL on the production frontend domain.",
            id="bizmindmakers.E004",
        ))

    public_base = urlparse(settings.CARD_PUBLIC_BASE_URL)
    if public_base.scheme != "https" or not public_base.hostname or public_base.hostname.endswith(".invalid"):
        errors.append(Error(
            "CARD_PUBLIC_BASE_URL must use the final public HTTPS domain, not a placeholder.",
            id="bizmindmakers.E005",
        ))

    if settings.EMAIL_BACKEND == "django.core.mail.backends.console.EmailBackend" or not settings.EMAIL_HOST:
        errors.append(Error(
            "Production email delivery requires an SMTP backend and EMAIL_HOST.",
            id="bizmindmakers.E006",
        ))

    sender_domain = settings.DEFAULT_FROM_EMAIL.rsplit("@", 1)[-1].lower()
    if "@" not in settings.DEFAULT_FROM_EMAIL or sender_domain.endswith(".local"):
        errors.append(Error(
            "DEFAULT_FROM_EMAIL must use a real sender domain.",
            id="bizmindmakers.E007",
        ))

    if not settings.SECURE_SSL_REDIRECT or settings.SECURE_HSTS_SECONDS < 1:
        errors.append(Error(
            "Production must enforce HTTPS redirects and a positive HSTS lifetime.",
            id="bizmindmakers.E008",
        ))

    if settings.DATABASE_URL and settings.CACHES["default"]["BACKEND"] != "django.core.cache.backends.db.DatabaseCache":
        errors.append(Error(
            "PostgreSQL deployments must use the shared database cache for cross-worker throttling.",
            id="bizmindmakers.E009",
        ))

    if os.environ.get("CI", "").lower() != "true":
        placeholder_hosts = (".test", ".invalid", ".example", ".localhost")
        candidates = [
            frontend.hostname or "",
            public_base.hostname or "",
            settings.EMAIL_HOST.lower(),
            sender_domain,
        ]
        if any(host.endswith(placeholder_hosts) for host in candidates):
            errors.append(Error(
                "Production hostnames must not use reserved example, test, or invalid domains.",
                hint="Set real DNS names for the public card domain, frontend, and SMTP host.",
                id="bizmindmakers.E010",
            ))

    return errors
