from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    """Extended user profile for dashboard users"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')

    role = models.CharField(
    max_length=50,
    choices=[
        ('none', 'Aucun accès'),  # ← rôle par défaut, aucun privilège
        ('content_editor', 'Éditeur de contenu'),
        ('station_manager', 'Gestionnaire de station'),
        ('journaliste', 'Journaliste'),
    ],
    default='none',  # ← plus de station_manager par défaut
    verbose_name='Rôle'
)
    phone = models.CharField(max_length=50, blank=True, verbose_name='Téléphone')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='Avatar')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Profil utilisateur'
        verbose_name_plural = 'Profils utilisateurs'
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.get_role_display()}"
    
    @property
    def is_station_manager(self):
        """Check if user has station manager role"""
        return self.role == 'station_manager'

    @property
    def is_content_editor(self):
        return self.role in ('content_editor', 'station_manager')

    @property
    def has_dashboard_access(self):
        return self.role in ('content_editor', 'station_manager', 'journaliste') 
    
    
    @property
    def is_journalist(self):
        return self.role == 'journaliste'
    
    
    @property
    def role_badge(self):
        return self.get_role_display().upper()



class DashboardLog(models.Model):
    """Activity log for dashboard actions"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=200, verbose_name='Action')
    model_name = models.CharField(max_length=100, blank=True, verbose_name='Modèle')
    object_id = models.IntegerField(blank=True, null=True, verbose_name='ID objet')
    details = models.TextField(blank=True, verbose_name='Détails')
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Log dashboard'
        verbose_name_plural = 'Logs dashboard'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.timestamp.strftime('%d/%m/%Y %H:%M')}"