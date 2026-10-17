import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("live", "0002_messageauditeur"),
    ]

    operations = [
        migrations.AlterField(
            model_name="messageauditeur",
            name="fichier_audio",
            field=models.FileField(
                blank=True,
                null=True,
                upload_to="messages_auditeurs/audio/%Y/%m/",
                validators=[
                    django.core.validators.FileExtensionValidator(
                        allowed_extensions=["mp3", "wav", "ogg", "m4a", "webm"]
                    )
                ],
                verbose_name="Message vocal",
            ),
        ),
    ]
