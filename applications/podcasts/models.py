from django.db import models
from django.conf import settings
from django.urls import reverse
from django.utils.text import slugify
from django.core.validators import FileExtensionValidator
import os


class EtiquettePodcast(models.Model):
    """Category/tag for episodes"""

    nom = models.CharField(max_length=100, unique=True, verbose_name="Nom")
    identifiant = models.SlugField(
        max_length=100, unique=True, verbose_name="Identifiant"
    )

    class Meta:
        verbose_name = "Étiquette de podcast"
        verbose_name_plural = "Étiquettes de podcast"
        ordering = ["nom"]

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        if not self.identifiant:
            self.identifiant = slugify(self.nom)
        super().save(*args, **kwargs)


class EpisodePodcast(models.Model):
    """Podcast episode / replay"""

    emission = models.ForeignKey(
        "shows.Emission", on_delete=models.CASCADE, verbose_name="Émission"
    )
    titre = models.CharField(max_length=200, verbose_name="Titre")
    identifiant = models.SlugField(
        max_length=200, unique=True, verbose_name="Identifiant"
    )
    description = models.TextField(blank=True, verbose_name="Description")
    image_couverture = models.ImageField(
        upload_to="episodes/",
        blank=True,
        null=True,
        help_text="Laisser vide pour utiliser l'image de l'émission",
        verbose_name="Image de couverture",
    )

    # Audio file
    fichier_audio = models.FileField(
        upload_to="episodes/audio/",
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(allowed_extensions=["mp3", "wav", "ogg", "m4a"])
        ],
        help_text="Fichier audio MP3 (max 50MB)",
        verbose_name="Fichier audio",
    )
    url_audio = models.URLField(
        max_length=500,
        blank=True,
        help_text="OU URL externe du fichier audio",
        verbose_name="URL audio externe",
    )
    duration = models.DurationField(
        blank=True, null=True, help_text="Format: HH:MM:SS", verbose_name="Durée"
    )
    file_size = models.BigIntegerField(
        blank=True,
        null=True,
        help_text="Taille du fichier en octets",
        verbose_name="Taille du fichier",
    )

    # Metadata
    publie_le = models.DateTimeField(verbose_name="Date de publication")
    est_publie = models.BooleanField(default=True, verbose_name="Publié")
    mise_en_avant = models.BooleanField(
        default=False,
        help_text="Afficher sur la page d'accueil",
        verbose_name="Mise en avant",
    )
    etiquettes = models.ManyToManyField(
        EtiquettePodcast, blank=True, verbose_name="Étiquettes"
    )

    # SEO
    description_meta = models.TextField(
        max_length=160, blank=True, verbose_name="Meta description"
    )

    # Timestamps
    cree_le = models.DateTimeField(auto_now_add=True)
    modifie_le = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Épisode"
        verbose_name_plural = "Épisodes"
        ordering = ["-publie_le"]

    def __str__(self):
        return f"{self.emission.titre} - {self.titre}"

    def save(self, *args, **kwargs):
        if not self.identifiant:
            self.identifiant = slugify(f"{self.emission.titre}-{self.titre}")

        # Calculate file size if audio_file is provided
        if self.fichier_audio and not self.file_size:
            try:
                self.file_size = self.fichier_audio.size
            except:
                pass

        super().save(*args, **kwargs)

    def obtenir_url_absolue(self):
        return reverse(
            "podcasts:detail_episode", kwargs={"identifiant": self.identifiant}
        )

    def obtenir_url_audio(self):
        """Return the audio URL (file or external)"""
        if self.fichier_audio:
            return self.fichier_audio.url
        return self.url_audio

    def obtenir_url_couverture(self):
        """Return the episode cover, falling back to its show's image."""
        if self.image_couverture and self.image_couverture.storage.exists(
            self.image_couverture.name
        ):
            return self.image_couverture.url
        return self.emission.image_src or None

    def afficher_taille_fichier(self):
        """Return human-readable file size"""
        if not self.file_size:
            return None

        size = self.file_size
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"

    def afficher_duree(self):
        """Return formatted duration"""
        if not self.duration:
            return None

        total_seconds = int(self.duration.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        return f"{minutes:02d}:{seconds:02d}"


class ProgressionPodcast(models.Model):
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="progressions_podcast",
    )
    episode = models.ForeignKey(
        EpisodePodcast,
        on_delete=models.CASCADE,
        related_name="progressions",
    )
    position_secondes = models.PositiveIntegerField(default=0)
    favori = models.BooleanField(default=False)
    modifie_le = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Progression de podcast"
        verbose_name_plural = "Progressions de podcasts"
        ordering = ["-modifie_le"]
        constraints = [
            models.UniqueConstraint(
                fields=("utilisateur", "episode"),
                name="uniq_progression_user_episode",
            )
        ]

    def __str__(self):
        return f"{self.utilisateur} — {self.episode}"

    @property
    def position_affichee(self):
        heures, reste = divmod(self.position_secondes, 3600)
        minutes, secondes = divmod(reste, 60)
        if heures:
            return f"{heures:02d}:{minutes:02d}:{secondes:02d}"
        return f"{minutes:02d}:{secondes:02d}"
