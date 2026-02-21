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
    email = models.EmailField()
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




class Actualite(models.Model):
    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('publie', 'Publié'),
    ]

    titre = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    contenu = models.TextField()
    image = models.ImageField(upload_to='actualites/images/', blank=True, null=True)
    date_publication = models.DateTimeField(auto_now_add=True)
    auteur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default='brouillon')

    # Lien optionnel vers une émission
    emission = models.ForeignKey(
        'shows.Show',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['-date_publication']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titre)
        super().save(*args, **kwargs)
        
        
    def get_absolute_url(self):
        return reverse('core:actualite_detail', kwargs={'slug': self.slug})

    def __str__(self):
        return self.titre
