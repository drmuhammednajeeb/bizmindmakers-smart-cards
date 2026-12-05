from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        ("organizations", "0001_initial"),
    ]
    operations = [
        migrations.CreateModel(
            name="Card",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(max_length=100, unique=True)),
                ("display_name", models.CharField(max_length=160)),
                ("job_title", models.CharField(blank=True, max_length=160)),
                ("company", models.CharField(blank=True, max_length=160)),
                ("bio", models.CharField(blank=True, max_length=500)),
                ("phone", models.CharField(blank=True, max_length=32)),
                ("email", models.EmailField(blank=True, max_length=254)),
                ("website", models.URLField(blank=True)),
                ("location", models.CharField(blank=True, max_length=180)),
                ("status", models.CharField(choices=[("draft", "Draft"), ("published", "Published"), ("disabled", "Disabled")], default="draft", max_length=16)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("tenant", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="cards", to="organizations.tenant")),
            ],
            options={"ordering": ["-updated_at"]},
        ),
        migrations.AddIndex(
            model_name="card",
            index=models.Index(fields=["tenant", "status"], name="cards_card_tenant__b8070c_idx"),
        ),
        migrations.AddIndex(
            model_name="card",
            index=models.Index(fields=["slug", "status"], name="cards_card_slug_da7a2b_idx"),
        ),
        migrations.CreateModel(
            name="CardLink",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("kind", models.CharField(choices=[("whatsapp", "WhatsApp"), ("phone", "Phone"), ("email", "Email"), ("website", "Website"), ("social", "Social"), ("location", "Location"), ("other", "Other")], default="other", max_length=16)),
                ("label", models.CharField(max_length=80)),
                ("url", models.URLField(max_length=1000)),
                ("sort_order", models.PositiveSmallIntegerField(default=0)),
                ("is_visible", models.BooleanField(default=True)),
                ("card", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="links", to="cards.card")),
            ],
            options={"ordering": ["sort_order", "id"]},
        ),
        migrations.AddIndex(
            model_name="cardlink",
            index=models.Index(fields=["card", "is_visible", "sort_order"], name="cards_cardl_card_id_cb5e9c_idx"),
        ),
    ]
