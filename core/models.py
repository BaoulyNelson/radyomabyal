from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
class StationSettings(models.Model):
    """
    Singleton model for station configuration.
    Only one instance should exist.
    """
    name = models.CharField(
        max_length=200,
        default='RadyoMabyalFM',
        verbose_name='Nom de la station'
    )
    frequency = models.CharField(
        max_length=20,
        default='99.5 FM',
        verbose_name='Fréquence'
    )
    slogan = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Slogan'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    logo = models.ImageField(
        upload_to='station/',
        blank=True,
        null=True,
        verbose_name='Logo'
    )
    
    # Brand Colors
    primary_color = models.CharField(
        max_length=7,
        default='#FF4500',
        help_text='Couleur primaire (format HEX: #FF4500)',
        verbose_name='Couleur primaire'
    )
    secondary_color = models.CharField(
        max_length=7,
        default='#1A1A1A',
        help_text='Couleur secondaire (format HEX: #1A1A1A)',
        verbose_name='Couleur secondaire'
    )
    accent_color = models.CharField(
        max_length=7,
        default='#FFD700',
        help_text='Couleur d\'accentuation (format HEX: #FFD700)',
        verbose_name='Couleur accent'
    )
    start_year = models.PositiveIntegerField(default=2008)

    # Icecast Stream
    icecast_stream_url = models.URLField(
        max_length=500,
        blank=True,
        help_text='URL du flux Icecast (ex: http://votre-serveur:8000/stream)',
        verbose_name='URL du flux Icecast'
    )
    
    # Social Media Links
    facebook_url = models.URLField(max_length=500, blank=True, verbose_name='Facebook')
    twitter_url = models.URLField(max_length=500, blank=True, verbose_name='Twitter/X')
    instagram_url = models.URLField(max_length=500, blank=True, verbose_name='Instagram')
    youtube_url = models.URLField(max_length=500, blank=True, verbose_name='YouTube')
    tiktok_url = models.URLField(max_length=500, blank=True, verbose_name='TikTok')
    
    # Contact Information
    email = models.EmailField(blank=True, verbose_name='Email')
    phone = models.CharField(max_length=50, blank=True, verbose_name='Téléphone')
    address = models.TextField(blank=True, verbose_name='Adresse')
    
    # SEO
    meta_description = models.TextField(
        max_length=160,
        blank=True,
        help_text='Description pour les moteurs de recherche (max 160 caractères)',
        verbose_name='Meta description'
    )
    meta_keywords = models.CharField(
        max_length=255,
        blank=True,
        help_text='Mots-clés séparés par des virgules',
        verbose_name='Mots-clés'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Configuration de la station'
        verbose_name_plural = 'Configuration de la station'
    
    def clean(self):
        """Ensure only one instance exists"""
        if not self.pk and StationSettings.objects.exists():
            raise ValidationError('Il ne peut y avoir qu\'une seule configuration de station.')
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.name} - {self.frequency}"
    
    @classmethod
    def get_settings(cls):
        """Get or create the singleton instance"""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj
    
    
    
  
class Animateur(models.Model):
    prenom = models.CharField(max_length=100)
    nom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    bio = models.TextField(blank=True)
    # Ajout du champ image
    logo = models.ImageField(
        upload_to='animateurs/logos/', blank=True, null=True)
    role = models.CharField(max_length=100, blank=True)
    facebook = models.URLField(blank=True)
    twitter = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    is_featured = models.BooleanField(default=False, verbose_name='Mise en avant')



    def __str__(self):
        return f"{self.prenom} {self.nom}"


class Parrain(models.Model):
    nom = models.CharField(max_length=100)
    contact = models.CharField(max_length=15, validators=[
        RegexValidator(
            regex=r'^\+?1?\d{9,15}$', message="Le numéro de téléphone doit être au format : '+999999999'. Jusqu'à 15 chiffres autorisés.")
    ])
    logo = models.ImageField(upload_to='parrains/logos/',
                             blank=True, null=True)  # Ajout du champ image
    type_parrainage = models.CharField(max_length=200, choices=[(
        'or', 'Or'), ('argent', 'Argent'), ('bronze', 'Bronze')], default='bronze')
    details = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom



# ══════════════════════════════════════════════════════════════════
# PATCH 1 — core/models.py
# ══════════════════════════════════════════════════════════════════

# ── ÉTAPE A ──────────────────────────────────────────────────────
# Ajouter cette fonction JUSTE AVANT la classe Actualite
# (après la classe Parrain, avant "class Actualite")

import re
def extract_youtube_id(url):
    """
    Extrait l'ID YouTube (11 caractères) depuis tous les formats connus.
    Supporte :
      - https://www.youtube.com/watch?v=ID
      - https://www.youtube.com/watch?v=ID&t=30s
      - https://www.youtube.com/watch?v=ID&list=PL...&ab_channel=...
      - https://youtu.be/ID
      - https://youtu.be/ID?t=30
      - https://www.youtube.com/embed/ID
      - https://www.youtube.com/embed/ID?rel=0
      - https://youtube.com/shorts/ID
      - https://m.youtube.com/watch?v=ID          ← mobile
      - https://music.youtube.com/watch?v=ID      ← YouTube Music
      - Code iframe complet collé depuis YouTube  ← nouveau
    """
    if not url:
        return ''

    # ── Cas 1 : l'utilisateur a collé un <iframe> entier ─────────────────
    # On extrait d'abord le src="..." et on retravaille dessus
    iframe_src = re.search(r'src=["\']([^"\']+)["\']', url)
    if iframe_src:
        url = iframe_src.group(1)

    # ── Cas 2 : paramètre ?v= ou &v= (watch, mobile, music) ─────────────
    v_param = re.search(r'[?&]v=([A-Za-z0-9_-]{11})', url)
    if v_param:
        return v_param.group(1)

    # ── Cas 3 : formats path-based ────────────────────────────────────────
    # youtu.be/ID  |  /embed/ID  |  /shorts/ID  |  /v/ID
    path_match = re.search(
        r'(?:youtu\.be/|youtube\.com/(?:embed/|shorts/|v/|e/))([A-Za-z0-9_-]{11})',
        url
    )
    if path_match:
        return path_match.group(1)

    return ''

# ── ÉTAPE B ──────────────────────────────────────────────────────
# REMPLACER la classe Actualite entière par cette version augmentée

class Actualite(models.Model):
    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('publie', 'Publié'),
    ]

    titre             = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True, max_length=200)
    contenu           = models.TextField()
    image             = models.ImageField(
                            upload_to='actualites/images/',
                            blank=True, null=True,
                            help_text='Taille max : 5 Mo. Formats : JPG, PNG, WebP.'
                        )
    date_publication  = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)          # ← NOUVEAU
    auteur            = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,                            related_name='actualites',
                            verbose_name='Auteur')
    statut            = models.CharField(max_length=10, choices=STATUT_CHOICES, default='brouillon')

    emission = models.ForeignKey(
        'shows.Show',
        on_delete=models.SET_NULL,
        null=True, blank=True,related_name='actualites',
                            verbose_name='Émission liée'
    )

    # ── Vidéo YouTube ─────────────────────────────────────────────
    video_url = models.URLField(                                      # ← NOUVEAU
        blank=True,
        verbose_name='URL YouTube',
        help_text='Ex: https://www.youtube.com/watch?v=XXXXXXXXXXX'
    
    )
    video_youtube_id = models.CharField(                              # ← NOUVEAU
        max_length=20,
        blank=True,
        editable=False,
        verbose_name='ID YouTube (auto)'
    )

    # ── Vidéo locale ──────────────────────────────────────────────
    video_fichier = models.FileField(                                 # ← NOUVEAU
        upload_to='actualites/videos/',
        blank=True, null=True,
        verbose_name='Vidéo locale (upload)',
        help_text='Taille max : 200 Mo. Formats : MP4, WebM.'
    )

    class Meta:
        ordering = ['-date_publication']
        verbose_name        = 'Actualité'
        verbose_name_plural = 'Actualités'

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.titre)[:190]  # ← tronquer ici
            slug, n = base, 1
            while Actualite.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base}-{n}'
                n += 1
            self.slug = slug
        self.video_youtube_id = extract_youtube_id(self.video_url)
        super().save(*args, **kwargs)

    # ── Propriétés ────────────────────────────────────────────────
    @property
    def has_video(self):
        return bool(self.video_youtube_id or self.video_fichier)

    @property
    def has_youtube(self):
        return bool(self.video_youtube_id)

    # @property
    # def youtube_embed_url(self):
    #     if self.video_youtube_id:
    #         return f'https://www.youtube.com/embed/{self.video_youtube_id}?rel=0&modestbranding=1'
    #     return ''

    @property
    def youtube_embed_url(self):
        if self.video_youtube_id:
            return (
                f'https://www.youtube-nocookie.com/embed/{self.video_youtube_id}'
                f'?rel=0&modestbranding=1&enablejsapi=1'
            )
        return ''


    @property
    def youtube_thumbnail_url(self):
        if self.video_youtube_id:
            return f'https://img.youtube.com/vi/{self.video_youtube_id}/hqdefault.jpg'
        return ''

    @property
    def og_image(self):
        """Image Open Graph : photo uploadée > miniature YouTube."""
        if self.image:
            return self.image.url
        if self.video_youtube_id:
            return self.youtube_thumbnail_url
        return ''

    def get_absolute_url(self):
        return reverse('core:actualite_detail', kwargs={'slug': self.slug})

    def __str__(self):
        return self.titre
