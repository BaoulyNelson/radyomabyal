from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.core.validators import FileExtensionValidator
import os


class Tag(models.Model):
    """Category/tag for episodes"""
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Nom'
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        verbose_name='Slug'
    )
    
    class Meta:
        verbose_name = 'Tag'
        verbose_name_plural = 'Tags'
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Episode(models.Model):
    """Podcast episode / replay"""
    show = models.ForeignKey(
        'shows.Show',
        on_delete=models.CASCADE,
        verbose_name='Émission'
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Titre'
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name='Slug'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    cover_image = models.ImageField(
        upload_to='episodes/',
        blank=True,
        null=True,
        help_text='Laisser vide pour utiliser l\'image de l\'émission',
        verbose_name='Image de couverture'
    )
    
    # Audio file
    audio_file = models.FileField(
        upload_to='episodes/audio/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['mp3', 'wav', 'ogg', 'm4a'])],
        help_text='Fichier audio MP3 (max 50MB)',
        verbose_name='Fichier audio'
    )
    audio_url = models.URLField(
        max_length=500,
        blank=True,
        help_text='OU URL externe du fichier audio',
        verbose_name='URL audio externe'
    )
    duration = models.DurationField(
        blank=True,
        null=True,
        help_text='Format: HH:MM:SS',
        verbose_name='Durée'
    )
    file_size = models.BigIntegerField(
        blank=True,
        null=True,
        help_text='Taille du fichier en octets',
        verbose_name='Taille du fichier'
    )
    
    # Metadata
    published_date = models.DateTimeField(
        verbose_name='Date de publication'
    )
    is_published = models.BooleanField(
        default=True,
        verbose_name='Publié'
    )
    is_featured = models.BooleanField(
        default=False,
        help_text='Afficher sur la page d\'accueil',
        verbose_name='Mise en avant'
    )
    tags = models.ManyToManyField(
        Tag,
        blank=True,
        verbose_name='Tags'
    )
    
    # SEO
    meta_description = models.TextField(
        max_length=160,
        blank=True,
        verbose_name='Meta description'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Épisode'
        verbose_name_plural = 'Épisodes'
        ordering = ['-published_date']
    
    def __str__(self):
        return f"{self.show.title} - {self.title}"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.show.title}-{self.title}")
        
        # Calculate file size if audio_file is provided
        if self.audio_file and not self.file_size:
            try:
                self.file_size = self.audio_file.size
            except:
                pass
        
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('podcasts:episode_detail', kwargs={'slug': self.slug})
    
    def get_audio_url(self):
        """Return the audio URL (file or external)"""
        if self.audio_file:
            return self.audio_file.url
        return self.audio_url
    
    def get_cover_image_url(self):
        """Return episode cover or show cover"""
        if self.cover_image:
            return self.cover_image.url
        elif self.show.cover_image:
            return self.show.cover_image.url
        return None
    
    def get_file_size_display(self):
        """Return human-readable file size"""
        if not self.file_size:
            return None
        
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def get_duration_display(self):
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