from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import UserProfile



# @receiver(post_save, sender=User)
# def create_user_profile(sender, instance, created, **kwargs):
#     """Crée un profil vide — le superuser assigne le rôle manuellement"""
#     if created and not instance.is_superuser:
#         UserProfile.objects.get_or_create(user=instance)
        # Pas de rôle assigné → default='none' → 0 accès dashboard

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save UserProfile when User is saved"""
    if not instance.is_superuser and hasattr(instance, 'profile'):
        instance.profile.save()
        
