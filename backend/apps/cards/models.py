import uuid

from django.core.validators import RegexValidator, URLValidator
from django.db import models


http_https_validator = URLValidator(schemes=["http", "https"])
hex_color_validator = RegexValidator(
    regex=r"^#[0-9A-Fa-f]{6}$",
    message="Use a six-digit hexadecimal color such as #D4AF37.",
)


class Card(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PUBLISHED = "PUBLISHED", "Published"
        PAUSED = "PAUSED", "Paused"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="cards",
    )
    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=80, unique=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)
    display_name = models.CharField(max_length=160)
    job_title = models.CharField(max_length=160, blank=True)
    company = models.CharField(max_length=180, blank=True)
    bio = models.CharField(max_length=1200, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    whatsapp = models.CharField(max_length=32, blank=True)
    website = models.URLField(
        max_length=500,
        blank=True,
        validators=[http_https_validator],
    )
    address = models.CharField(max_length=240, blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    avatar_url = models.URLField(
        max_length=500,
        blank=True,
        validators=[http_https_validator],
    )
    show_email = models.BooleanField(default=False)
    show_phone = models.BooleanField(default=False)
    show_address = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-updated_at", "title")
        indexes = [
            models.Index(fields=("organization", "status"), name="card_org_status_idx"),
        ]

    def __str__(self):
        return f"{self.display_name} ({self.slug})"


class CardLink(models.Model):
    class Kind(models.TextChoices):
        WEBSITE = "WEBSITE", "Website"
        WHATSAPP = "WHATSAPP", "WhatsApp"
        INSTAGRAM = "INSTAGRAM", "Instagram"
        LINKEDIN = "LINKEDIN", "LinkedIn"
        X = "X", "X"
        FACEBOOK = "FACEBOOK", "Facebook"
        YOUTUBE = "YOUTUBE", "YouTube"
        TIKTOK = "TIKTOK", "TikTok"
        TELEGRAM = "TELEGRAM", "Telegram"
        OTHER = "OTHER", "Other"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    card = models.ForeignKey(Card, on_delete=models.CASCADE, related_name="links")
    kind = models.CharField(max_length=16, choices=Kind.choices, default=Kind.OTHER)
    label = models.CharField(max_length=60)
    url = models.URLField(max_length=500, validators=[http_https_validator])
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("sort_order", "created_at")
        constraints = [
            models.UniqueConstraint(fields=("card", "url"), name="uniq_card_link_url"),
        ]
        indexes = [
            models.Index(fields=("card", "sort_order"), name="cardlink_card_order_idx"),
        ]

    def __str__(self):
        return f"{self.card.slug}: {self.label}"


class CardTheme(models.Model):
    class Preset(models.TextChoices):
        MIDNIGHT_GOLD = "MIDNIGHT_GOLD", "Midnight Gold"
        ROYAL_NAVY = "ROYAL_NAVY", "Royal Navy"
        PURE_BLACK = "PURE_BLACK", "Pure Black"

    card = models.OneToOneField(Card, on_delete=models.CASCADE, primary_key=True, related_name="theme")
    preset = models.CharField(max_length=20, choices=Preset.choices, default=Preset.MIDNIGHT_GOLD)
    primary_color = models.CharField(
        max_length=7,
        default="#0B1F3A",
        validators=[hex_color_validator],
    )
    accent_color = models.CharField(
        max_length=7,
        default="#D4AF37",
        validators=[hex_color_validator],
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.card.slug}: {self.preset}"


class CardDailyMetric(models.Model):
    card = models.ForeignKey(Card, on_delete=models.CASCADE, related_name="metrics")
    metric_date = models.DateField()
    page_views = models.PositiveIntegerField(default=0)
    qr_requests = models.PositiveIntegerField(default=0)
    vcard_downloads = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-metric_date",)
        constraints = [
            models.UniqueConstraint(fields=("card", "metric_date"), name="uniq_card_daily_metric"),
        ]
        indexes = [
            models.Index(fields=("card", "metric_date"), name="card_metric_date_idx"),
        ]

    def __str__(self):
        return f"{self.card.slug}: {self.metric_date}"
