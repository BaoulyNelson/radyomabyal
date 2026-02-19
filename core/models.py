from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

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