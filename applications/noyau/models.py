from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator


class StationSettings(models.Model):
    # ── Identité ──────────────────────────────────────────────────────────────
    nom = models.CharField("Nom de la station", max_length=200, default="RadyoMabyalFM")
    frequence = models.CharField("Fréquence", max_length=20, default="99.5 FM")
    slogan = models.CharField("Slogan", max_length=200, blank=True)
    accroche = models.CharField(
        "Accroche (actualités)",
        max_length=200,
        blank=True,
        default="L'actualité digitale de demain, aujourd'hui.",
    )
    description = models.TextField("Description", blank=True)
    logo = models.ImageField("Logo", upload_to="station/", blank=True, null=True)
    url_logo = models.URLField(
        "Logo URL externe",
        blank=True,
        help_text="Remplace le logo uploadé si renseignée.",
    )
    annee_creation = models.PositiveIntegerField("Année de création", default=2008)

    # ── Fil d'alerte (news) ───────────────────────────────────────────────────
    fil_alerte = models.TextField(
        "Fil d'alerte (séparé par |)", blank=True, help_text="Texte1 | Texte2 | Texte3"
    )

    # ── Couleurs ──────────────────────────────────────────────────────────────
    couleur_primaire = models.CharField(
        "Couleur primaire", max_length=7, default="#E63946"
    )
    couleur_secondaire = models.CharField(
        "Couleur secondaire", max_length=7, default="#1A1A1A"
    )
    couleur_accent = models.CharField("Couleur accent", max_length=7, default="#FFD700")

    # ── Streaming ─────────────────────────────────────────────────────────────
    url_flux_icecast = models.URLField("URL flux Icecast", max_length=500, blank=True)
    url_video_direct = models.URLField(
        "URL d’intégration vidéo du studio",
        max_length=1000,
        blank=True,
        help_text=(
            "URL d’intégration fournie par la plateforme vidéo, par exemple "
            "https://www.youtube-nocookie.com/embed/IDENTIFIANT."
        ),
    )

    # ── Réseaux sociaux ───────────────────────────────────────────────────────
    url_facebook = models.URLField("Facebook", max_length=500, blank=True)
    url_twitter = models.URLField("Twitter/X", max_length=500, blank=True)
    url_instagram = models.URLField("Instagram", max_length=500, blank=True)
    url_youtube = models.URLField("YouTube", max_length=500, blank=True)
    url_tiktok = models.URLField("TikTok", max_length=500, blank=True)

    # ── Contact ───────────────────────────────────────────────────────────────
    courriel = models.EmailField("Adresse e-mail", blank=True)
    telephone = models.CharField("Téléphone", max_length=50, blank=True)
    adresse = models.TextField("Adresse", blank=True)

    # ── Pied de page ──────────────────────────────────────────────────────────
    texte_pied_page = models.TextField(
        "Pied de page",
        blank=True,
        default="© 2026 RadyoMabyalFM. Tous droits réservés.",
    )
    # models.py
    verification_google = models.CharField(
        "Google Search Console (code de vérification)",
        max_length=100,
        blank=True,
        help_text="Seulement le code, ex: f954842a7ede02af",
    )
    # ── SEO ───────────────────────────────────────────────────────────────────
    description_meta = models.TextField("Description méta", max_length=160, blank=True)
    mots_cles_meta = models.CharField("Mots-clés", max_length=255, blank=True)

    cree_le = models.DateTimeField(auto_now_add=True)
    modifie_le = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Configuration de la station"
        verbose_name_plural = "Configuration de la station"

    def __str__(self):
        return f"{self.nom} - {self.frequence}"

    def clean(self):
        if not self.pk and StationSettings.objects.exists():
            raise ValidationError("Une seule configuration est autorisée.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    @classmethod
    def obtenir_configuration(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def logo_src(self):
        """Retourne l'URL du logo (externe en priorité)."""
        if self.url_logo:
            return self.url_logo
        if self.logo:
            return self.logo.url
        return None


class Animateur(models.Model):
    prenom = models.CharField(max_length=100)
    nom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    bio = models.TextField(blank=True)
    # Ajout du champ image
    logo = models.ImageField(upload_to="animateurs/logos/", blank=True, null=True)
    url_photo = models.URLField("Photo (URL externe)", max_length=1000, blank=True)
    role = models.CharField(max_length=100, blank=True)
    facebook = models.URLField(blank=True)
    twitter = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    mise_en_avant = models.BooleanField(default=False, verbose_name="Mise en avant")

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    @property
    def photo_src(self):
        if self.url_photo:
            return self.url_photo
        if self.logo:
            return self.logo.url
        return ""


class Parrain(models.Model):
    nom = models.CharField(max_length=100)
    contact = models.CharField(
        max_length=15,
        validators=[
            RegexValidator(
                regex=r"^\+?1?\d{9,15}$",
                message="Le numéro de téléphone doit être au format : '+999999999'. Jusqu'à 15 chiffres autorisés.",
            )
        ],
    )
    logo = models.ImageField(
        upload_to="parrains/logos/", blank=True, null=True
    )  # Ajout du champ image
    url_logo = models.URLField("Logo URL externe", blank=True, max_length=1000)
    type_parrainage = models.CharField(
        max_length=200,
        choices=[("or", "Or"), ("argent", "Argent"), ("bronze", "Bronze")],
        default="bronze",
    )
    details = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom

    @property
    def logo_src(self):
        if self.url_logo:
            return self.url_logo
        if self.logo:
            return self.logo.url
        return ""


from django.db import models


class Don(models.Model):
    STATUT_CHOICES = [
        ("en_attente", "En attente"),
        ("valide", "Validé"),
        ("rejete", "Rejeté"),
    ]

    methode = models.CharField(max_length=50)
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    nom_envoyeur = models.CharField(max_length=150)
    preuve = models.ImageField(upload_to="preuves_dons/%Y/%m/")
    statut = models.CharField(
        max_length=20, choices=STATUT_CHOICES, default="en_attente"
    )
    date_soumis = models.DateTimeField(auto_now_add=True)
    note_admin = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-date_soumis"]
        verbose_name = "Don"
        verbose_name_plural = "Dons"

    def __str__(self):
        return f"{self.nom_envoyeur} — {self.montant} USD ({self.methode}) — {self.get_statut_display()}"
