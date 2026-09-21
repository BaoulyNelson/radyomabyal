import random
import string
from django.contrib.auth import get_user_model
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter

User = get_user_model()

class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):

    def generate_unique_username(self, base_username):
        username = base_username
        while User.objects.filter(username=username).exists():
            suffix = ''.join(random.choices(string.digits, k=4))
            username = f"{base_username}{suffix}"
        return username

    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)
        if not user.username:
            email = data.get('email', '')
            base_username = email.split('@')[0] if email else "user"
            user.username = self.generate_unique_username(base_username)
        return user

    def pre_social_login(self, request, sociallogin):
        """Lie le compte Google à un compte existant sans toucher au mot de passe."""
        super().pre_social_login(request, sociallogin)
        if sociallogin.is_existing:
            return
        email = sociallogin.user.email
        if email:
            try:
                existing_user = User.objects.get(email__iexact=email)
                
                # Sauvegarde le mot de passe avant la connexion
                password_before = existing_user.password
                
                sociallogin.connect(request, existing_user)
                
                # Restaure le mot de passe si allauth l'a écrasé
                if existing_user.password != password_before:
                    User.objects.filter(pk=existing_user.pk).update(
                        password=password_before
                    )
            except User.DoesNotExist:
                pass