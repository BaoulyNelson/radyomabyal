from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0003_station_video_direct"),
    ]

    operations = [
        migrations.AddField(
            model_name="parrain",
            name="url_logo",
            field=models.URLField(
                blank=True, max_length=1000, verbose_name="Logo URL externe"
            ),
        ),
    ]
