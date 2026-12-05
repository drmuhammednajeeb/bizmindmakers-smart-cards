import uuid

import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("organizations", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Card",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("title", models.CharField(max_length=120)),
                ("slug", models.SlugField(max_length=80, unique=True)),
                ("status", models.CharField(choices=[("DRAFT", "Draft"), ("PUBLISHED", "Published"), ("PAUSED", "Paused")], default="DRAFT", max_length=12)),
                ("display_name", models.CharField(max_length=160)),
                ("job_title", models.CharField(blank=True, max_length=160)),
                ("company", models.CharField(blank=True, max_length=180)),
                ("bio", models.CharField(blank=True, max_length=1200)),
                ("email", models.EmailField(blank=True, max_length=254)),
                ("phone", models.CharField(blank=True, max_length=32)),
                ("whatsapp", models.CharField(blank=True, max_length=32)),
                ("website", models.URLField(blank=True, max_length=500, validators=[django.core.validators.URLValidator(schemes=["http", "https"])])),
                ("address", models.CharField(blank=True, max_length=240)),
                ("city", models.CharField(blank=True, max_length=100)),
                ("country", models.CharField(blank=True, max_length=100)),
                ("avatar_url", models.URLField(blank=True, max_length=500, validators=[django.core.validators.URLValidator(schemes=["http", "https"])])),
                ("show_email", models.BooleanField(default=False)),
                ("show_phone", models.BooleanField(default=False)),
                ("show_address", models.BooleanField(default=False)),
                ("is_archived", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("organization", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="cards", to="organizations.organization")),
            ],
            options={"ordering": ("-updated_at", "title")},
        ),
        migrations.CreateModel(
            name="CardLink",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("kind", models.CharField(choices=[("WEBSITE", "Website"), ("WHATSAPP", "WhatsApp"), ("INSTAGRAM", "Instagram"), ("LINKEDIN", "LinkedIn"), ("X", "X"), ("FACEBOOK", "Facebook"), ("YOUTUBE", "YouTube"), ("TIKTOK", "TikTok"), ("TELEGRAM", "Telegram"), ("OTHER", "Other")], default="OTHER", max_length=16)),
                ("label", models.CharField(max_length=60)),
                ("url", models.URLField(max_length=500, validators=[django.core.validators.URLValidator(schemes=["http", "https"])])),
                ("sort_order", models.PositiveSmallIntegerField(default=0)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("card", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="links", to="cards.card")),
            ],
            options={"ordering": ("sort_order", "created_at")},
        ),
        migrations.CreateModel(
            name="CardTheme",
            fields=[
                ("preset", models.CharField(choices=[("MIDNIGHT_GOLD", "Midnight Gold"), ("ROYAL_NAVY", "Royal Navy"), ("PURE_BLACK", "Pure Black")], default="MIDNIGHT_GOLD", max_length=20)),
                ("primary_color", models.CharField(default="#0B1F3A", max_length=7, validators=[django.core.validators.RegexValidator(message="Use a six-digit hexadecimal color such as #D4AF37.", regex="^#[0-9A-Fa-f]{6}$")])),
                ("accent_color", models.CharField(default="#D4AF37", max_length=7, validators=[django.core.validators.RegexValidator(message="Use a six-digit hexadecimal color such as #D4AF37.", regex="^#[0-9A-Fa-f]{6}$")])),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("card", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, primary_key=True, related_name="theme", serialize=False, to="cards.card")),
            ],
        ),
        migrations.AddIndex(
            model_name="card",
            index=models.Index(fields=["organization", "status"], name="card_org_status_idx"),
        ),
        migrations.AddConstraint(
            model_name="cardlink",
            constraint=models.UniqueConstraint(fields=("card", "url"), name="uniq_card_link_url"),
        ),
        migrations.AddIndex(
            model_name="cardlink",
            index=models.Index(fields=["card", "sort_order"], name="cardlink_card_order_idx"),
        ),
    ]
