from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils import timezone
from core.models import Animateur

class Show(models.Model):
    """Radio show/program"""
    title = models.CharField(
        max_length=200,
        verbose_name='Titre'
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name='Slug'
    )

    # Relation Many-to-Many (une émission peut avoir plusieurs animateurs)
    host = models.ManyToManyField(
        Animateur,
        blank=True,
        verbose_name='Animateur(s)',
        related_name='shows'
)
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    cover_image = models.ImageField(
        upload_to='shows/',
        blank=True,
        null=True,
        verbose_name='Image de couverture'
    )
    is_featured = models.BooleanField(
        default=False,
        help_text='Afficher sur la page d\'accueil',
        verbose_name='Mise en avant'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Active'
    )
    order = models.IntegerField(
        default=0,
        help_text='Ordre d\'affichage (plus petit en premier)',
        verbose_name='Ordre'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Émission'
        verbose_name_plural = 'Émissions'
        ordering = ['order', 'title']
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('shows:show_detail', kwargs={'slug': self.slug})
    
    def get_schedule_blocks(self):
        """Get all schedule blocks for this show"""
        return self.scheduleblock_set.filter(is_active=True).order_by('day_of_week', 'start_time')
    
    def get_latest_episodes(self, count=5):
        """Get latest published episodes"""
        return self.episode_set.filter(is_published=True).order_by('-published_date')[:count]


class ScheduleBlock(models.Model):
    """Time slot for a show in the weekly schedule"""
    
    DAYS_OF_WEEK = [
        (0, 'Lundi'),
        (1, 'Mardi'),
        (2, 'Mercredi'),
        (3, 'Jeudi'),
        (4, 'Vendredi'),
        (5, 'Samedi'),
        (6, 'Dimanche'),
    ]
    
    show = models.ForeignKey(
        Show,
        on_delete=models.CASCADE,
        verbose_name='Émission'
    )
    day_of_week = models.IntegerField(
        choices=DAYS_OF_WEEK,
        verbose_name='Jour de la semaine'
    )
    start_time = models.TimeField(
        verbose_name='Heure de début'
    )
    end_time = models.TimeField(
        verbose_name='Heure de fin'
    )
    is_recurring = models.BooleanField(
        default=True,
        help_text='Créneau récurrent chaque semaine',
        verbose_name='Récurrent'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Actif'
    )
    notes = models.TextField(
        blank=True,
        help_text='Notes internes',
        verbose_name='Notes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Créneau horaire'
        verbose_name_plural = 'Créneaux horaires'
        ordering = ['day_of_week', 'start_time']
    
    def __str__(self):
        return f"{self.show.title} - {self.get_day_of_week_display()} {self.start_time.strftime('%H:%M')}"
    
    def is_on_air_now(self):
        """Check if this show is currently on air"""
        now = timezone.localtime()
        current_day = now.weekday()
        current_time = now.time()
        
        return (
            self.is_active and
            self.day_of_week == current_day and
            self.start_time <= current_time <= self.end_time
        )