from django.db import models
from django.conf import settings
from django.urls import reverse
from django.utils.text import slugify
from django.utils import timezone
from applications.noyau.models import Animateur


class Emission(models.Model):
    """Émission ou programme radio."""

    titre = models.CharField(max_length=200, verbose_name="Titre")
    identifiant = models.SlugField(
        max_length=200, unique=True, verbose_name="Identifiant"
    )

    # Relation Many-to-Many (une émission peut avoir plusieurs animateurs)
    animateurs = models.ManyToManyField(
        Animateur, blank=True, verbose_name="Animateur(s)", related_name="emissions"
    )
    description = models.TextField(blank=True, verbose_name="Description")
    image_couverture = models.ImageField(
        upload_to="shows/", blank=True, null=True, verbose_name="Image de couverture"
    )
    url_image_couverture = models.URLField(
        "Image de couverture (URL externe)", max_length=1000, blank=True
    )
    mise_en_avant = models.BooleanField(
        default=False,
        help_text="Afficher sur la page d'accueil",
        verbose_name="Mise en avant",
    )
    actif = models.BooleanField(default=True, verbose_name="Active")
    ordre = models.IntegerField(
        default=0,
        help_text="Ordre d'affichage (plus petit en premier)",
        verbose_name="Ordre",
    )
    cree_le = models.DateTimeField(auto_now_add=True)
    modifie_le = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Émission"
        verbose_name_plural = "Émissions"
        ordering = ["ordre", "titre"]

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.identifiant:
            self.identifiant = slugify(self.titre)
        super().save(*args, **kwargs)

    def obtenir_url_absolue(self):
        return reverse(
            "emissions:detail_emission", kwargs={"identifiant": self.identifiant}
        )

    @property
    def image_src(self):
        if self.url_image_couverture:
            return self.url_image_couverture
        if self.image_couverture:
            return self.image_couverture.url
        return ""

    def obtenir_creneaux(self):
        """Retourne tous les créneaux horaires de cette émission."""
        return self.creneauhoraire_set.filter(actif=True).order_by(
            "jour_semaine", "heure_debut"
        )

    def obtenir_derniers_episodes(self, nombre=5):
        """Retourne les derniers épisodes publiés."""
        from applications.podcasts.models import EpisodePodcast

        return EpisodePodcast.objects.filter(emission=self, est_publie=True).order_by(
            "-publie_le"
        )[:nombre]


class CreneauHoraire(models.Model):
    """Créneau horaire d'une émission dans la grille hebdomadaire."""

    JOURS_SEMAINE = [
        (0, "Lundi"),
        (1, "Mardi"),
        (2, "Mercredi"),
        (3, "Jeudi"),
        (4, "Vendredi"),
        (5, "Samedi"),
        (6, "Dimanche"),
    ]

    emission = models.ForeignKey(
        Emission, on_delete=models.CASCADE, verbose_name="Émission"
    )
    jour_semaine = models.IntegerField(
        choices=JOURS_SEMAINE, verbose_name="Jour de la semaine"
    )
    heure_debut = models.TimeField(verbose_name="Heure de début")
    heure_fin = models.TimeField(verbose_name="Heure de fin")
    recurrent = models.BooleanField(
        default=True,
        help_text="Créneau récurrent chaque semaine",
        verbose_name="Récurrent",
    )
    actif = models.BooleanField(default=True, verbose_name="Actif")
    notes = models.TextField(
        blank=True, help_text="Notes internes", verbose_name="Notes"
    )
    cree_le = models.DateTimeField(auto_now_add=True)
    modifie_le = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Créneau horaire"
        verbose_name_plural = "Créneaux horaires"
        ordering = ["jour_semaine", "heure_debut"]

    def __str__(self):
        return f"{self.emission.titre} - {self.get_jour_semaine_display()} {self.heure_debut.strftime('%H:%M')}"

    def is_on_air_now(self):
        """Indique si cette émission est actuellement à l'antenne."""
        now = timezone.localtime()
        current_day = now.weekday()
        current_time = now.time()

        return (
            self.actif
            and self.jour_semaine == current_day
            and self.heure_debut <= current_time <= self.heure_fin
        )


class RappelEmission(models.Model):
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="rappels_emissions",
    )
    emission = models.ForeignKey(
        Emission,
        on_delete=models.CASCADE,
        related_name="rappels",
    )
    actif = models.BooleanField(default=True)
    derniere_occurrence_envoyee = models.DateTimeField(null=True, blank=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Rappel d’émission"
        verbose_name_plural = "Rappels d’émissions"
        constraints = [
            models.UniqueConstraint(
                fields=("utilisateur", "emission"),
                name="uniq_rappel_user_emission",
            )
        ]
        ordering = ["emission__titre"]

    def __str__(self):
        return f"{self.utilisateur} — {self.emission}"
