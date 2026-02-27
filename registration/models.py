from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
import uuid


def avatar_path(instance, filename):
    ext = filename.rsplit('.', 1)[-1]
    return f"avatars/{uuid.uuid4().hex}.{ext}"


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('reader',          'Lecteur'),
        ('journalist',      'Journaliste'),
        ('content_editor',  'Éditeur de contenu'),
        ('station_manager', 'Gestionnaire de station'),
        ('admin',           'Administrateur'),
    ]

    user       = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar     = models.ImageField("Photo de profil", upload_to=avatar_path, blank=True, null=True)
    bio        = models.TextField("Biographie", max_length=500, blank=True)
    phone      = models.CharField("Téléphone", max_length=50, blank=True)
    role       = models.CharField("Rôle", max_length=20, choices=ROLE_CHOICES, default='reader')
    website    = models.URLField("Site web", blank=True)
    twitter    = models.CharField("Twitter / X", max_length=50, blank=True, help_text="@pseudo uniquement")
    newsletter = models.BooleanField("Abonné à la newsletter", default=True)
    email_notifications = models.BooleanField("Notifications par e-mail", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateurs"

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} — {self.get_role_display()}"

    # ── Helpers Radyo Mabyal FM ───────────────────────────────────────────────────
    def get_initials(self):
        fn, ln = self.user.first_name, self.user.last_name
        if fn and ln:
            return f"{fn[0]}{ln[0]}".upper()
        return self.user.username[:2].upper()

    def get_role_display_color(self):
        return {
            'reader':          '#6B7280',
            'journalist':      '#2a9d8f',
            'content_editor':  '#f4a261',
            'station_manager': '#E63946',
            'admin':           '#0D0D0D',
        }.get(self.role, '#6B7280')

    def get_avatar_url(self):
        return self.avatar.url if self.avatar else None

    # ── Helpers Radio (dashboard) ─────────────────────────────────────────────
    @property
    def is_station_manager(self):
        return self.role == 'station_manager'

    @property
    def is_content_editor(self):
        return self.role in ('content_editor', 'station_manager')

    @property
    def is_journalist(self):
        return self.role == 'journalist'

    @property
    def has_dashboard_access(self):
        return self.role in ('journalist', 'content_editor', 'station_manager', 'admin')

    @property
    def role_badge(self):
        return self.get_role_display().upper()


# ── DashboardLog (depuis le projet radio) ─────────────────────────────────────
class DashboardLog(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE)
    action     = models.CharField("Action", max_length=200)
    model_name = models.CharField("Modèle", max_length=100, blank=True)
    object_id  = models.IntegerField("ID objet", blank=True, null=True)
    details    = models.TextField("Détails", blank=True)
    timestamp  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Log dashboard"
        verbose_name_plural = "Logs dashboard"
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.username} — {self.action} — {self.timestamp.strftime('%d/%m/%Y %H:%M')}"


# ── Signaux ───────────────────────────────────────────────────────────────────
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    try:
        instance.profile.save()
    except UserProfile.DoesNotExist:
        UserProfile.objects.create(user=instance)