from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("cards", "0001_initial")]

    operations = [
        migrations.CreateModel(
            name="CardDailyMetric",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("metric_date", models.DateField()),
                ("page_views", models.PositiveIntegerField(default=0)),
                ("qr_requests", models.PositiveIntegerField(default=0)),
                ("vcard_downloads", models.PositiveIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("card", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="metrics", to="cards.card")),
            ],
            options={"ordering": ("-metric_date",)},
        ),
        migrations.AddConstraint(
            model_name="carddailymetric",
            constraint=models.UniqueConstraint(fields=("card", "metric_date"), name="uniq_card_daily_metric"),
        ),
        migrations.AddIndex(
            model_name="carddailymetric",
            index=models.Index(fields=["card", "metric_date"], name="card_metric_date_idx"),
        ),
    ]
