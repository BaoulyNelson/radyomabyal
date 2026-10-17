from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0002_animateur_url_photo"),
    ]

    operations = [
        migrations.AddField(
            model_name="stationsettings",
            name="url_video_direct",
            field=models.URLField(
                blank=True,
                help_text=(
                    "URL d’intégration fournie par la plateforme vidéo, par exemple "
                    "https://www.youtube-nocookie.com/embed/IDENTIFIANT."
                ),
                max_length=1000,
                verbose_name="URL d’intégration vidéo du studio",
            ),
        ),
    ]
