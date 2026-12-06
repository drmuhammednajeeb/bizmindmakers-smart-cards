import apps.cards.models
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("cards", "0003_card_event_action"),
    ]

    operations = [
        migrations.AddField(
            model_name="card",
            name="whatsapp_phone",
            field=models.CharField(blank=True, max_length=32),
        ),
        migrations.AddField(
            model_name="card",
            name="profile_image",
            field=models.ImageField(blank=True, upload_to=apps.cards.models.profile_image_upload_to),
        ),
        migrations.AlterField(
            model_name="cardevent",
            name="action",
            field=models.CharField(
                blank=True,
                choices=[
                    ("phone", "Phone"),
                    ("email", "Email"),
                    ("website", "Website"),
                    ("vcard", "vCard"),
                    ("whatsapp", "WhatsApp"),
                ],
                default="",
                max_length=16,
            ),
        ),
    ]
