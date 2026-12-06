import uuid
from pathlib import Path

from django.db import models
from apps.organizations.models import Tenant


def profile_image_upload_to(instance, filename):
    suffix = Path(filename).suffix.lower()
    return f"cards/profiles/{instance.tenant_id}/{instance.slug}/{uuid.uuid4().hex}{suffix}"


class Card(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        DISABLED = "disabled", "Disabled"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="cards")
    slug = models.SlugField(max_length=100, unique=True)
    display_name = models.CharField(max_length=160)
    job_title = models.CharField(max_length=160, blank=True)
    company = models.CharField(max_length=160, blank=True)
    bio = models.CharField(max_length=500, blank=True)
    phone = models.CharField(max_length=32, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    whatsapp_phone = models.CharField(max_length=32, blank=True)
    profile_image = models.ImageField(upload_to=profile_image_upload_to, blank=True)
    location = models.CharField(max_length=180, blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["slug", "status"]),
        ]

    def __str__(self):
        return self.display_name


class CardLink(models.Model):
    class Kind(models.TextChoices):
        WHATSAPP = "whatsapp", "WhatsApp"
        PHONE = "phone", "Phone"
        EMAIL = "email", "Email"
        WEBSITE = "website", "Website"
        SOCIAL = "social", "Social"
        LOCATION = "location", "Location"
        OTHER = "other", "Other"

    card = models.ForeignKey(Card, on_delete=models.CASCADE, related_name="links")
    kind = models.CharField(max_length=16, choices=Kind.choices, default=Kind.OTHER)
    label = models.CharField(max_length=80)
    url = models.URLField(max_length=1000)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_visible = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "id"]
        indexes = [models.Index(fields=["card", "is_visible", "sort_order"])]

    def __str__(self):
        return f"{self.card_id}:{self.label}"


class CardEvent(models.Model):
    class EventType(models.TextChoices):
        VIEW = "view", "Card view"
        CLICK = "click", "Link click"

    class Action(models.TextChoices):
        PHONE = "phone", "Phone"
        EMAIL = "email", "Email"
        WEBSITE = "website", "Website"
        VCARD = "vcard", "vCard"
        WHATSAPP = "whatsapp", "WhatsApp"

    class Source(models.TextChoices):
        QR = "qr", "QR"
        NFC = "nfc", "NFC"
        DIRECT = "direct", "Direct"
        SHARE = "share", "Share"
        UNKNOWN = "unknown", "Unknown"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="card_events")
    card = models.ForeignKey(Card, on_delete=models.CASCADE, related_name="analytics_events")
    link = models.ForeignKey(
        CardLink, on_delete=models.SET_NULL, null=True, blank=True, related_name="analytics_events"
    )
    event_type = models.CharField(max_length=8, choices=EventType.choices)
    source = models.CharField(max_length=8, choices=Source.choices, default=Source.UNKNOWN)
    action = models.CharField(max_length=16, choices=Action.choices, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "card", "event_type", "created_at"], name="cards_evt_tenant_card_idx"),
            models.Index(fields=["tenant", "source", "created_at"], name="cards_evt_tenant_source_idx"),
        ]

    def __str__(self):
        return f"{self.card_id}:{self.event_type}:{self.source}"
