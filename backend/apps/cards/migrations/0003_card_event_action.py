from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("cards", "0002_card_event_analytics"),
    ]

    operations = [
        migrations.AddField(
            model_name="cardevent",
            name="action",
            field=models.CharField(
                blank=True,
                choices=[
                    ("phone", "Phone"),
                    ("email", "Email"),
                    ("website", "Website"),
                    ("vcard", "vCard"),
                ],
                default="",
                max_length=16,
            ),
        ),
    ]
