import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("cards", "0001_initial"),
        ("organizations", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="CardEvent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("event_type", models.CharField(choices=[("view", "Card view"), ("click", "Link click")], max_length=8)),
                ("source", models.CharField(choices=[("qr", "QR"), ("nfc", "NFC"), ("direct", "Direct"), ("share", "Share"), ("unknown", "Unknown")], default="unknown", max_length=8)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("card", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="analytics_events", to="cards.card")),
                ("link", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="analytics_events", to="cards.cardlink")),
                ("tenant", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="card_events", to="organizations.tenant")),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.AddIndex(
            model_name="cardevent",
            index=models.Index(fields=["tenant", "card", "event_type", "created_at"], name="cards_evt_tenant_card_idx"),
        ),
        migrations.AddIndex(
            model_name="cardevent",
            index=models.Index(fields=["tenant", "source", "created_at"], name="cards_evt_tenant_source_idx"),
        ),
    ]
