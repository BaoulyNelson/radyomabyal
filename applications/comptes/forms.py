from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import (
    UserCreationForm,
    AuthenticationForm,
    PasswordResetForm,
    SetPasswordForm,
    PasswordChangeForm,
)
from .models import ProfilUtilisateur
from allauth.socialaccount.models import SocialAccount
from django import forms
from django.contrib.auth.forms import PasswordResetForm


# ── Widget helper ────────────────────────────────────────────────────────────
class FMInput(forms.TextInput):
    """Input stylisé Focus Média."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("attrs", {})
        kwargs["attrs"].setdefault("class", "fm-input")
        super().__init__(*args, **kwargs)


class FMEmailInput(forms.EmailInput):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("attrs", {})
        kwargs["attrs"].setdefault("class", "fm-input")
        super().__init__(*args, **kwargs)


class FMPasswordInput(forms.PasswordInput):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("attrs", {})
        kwargs["attrs"].setdefault("class", "fm-input")
        kwargs["attrs"].setdefault("data-password-toggle", "1")
        super().__init__(*args, **kwargs)


# ── Formulaire de connexion ───────────────────────────────────────────────────
class FMLoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Nom d'utilisateur ou e-mail",
        widget=forms.TextInput(
            attrs={
                "class": "fm-input",
                "placeholder": "Votre identifiant",
                "autofocus": True,
            }
        ),
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=FMPasswordInput(
            attrs={
                "class": "fm-input",
                "placeholder": "••••••••",
            }
        ),
    )
    remember_me = forms.BooleanField(required=False, label="Se souvenir de moi")

    def clean_username(self):
        """Accepte username OU e-mail."""
        raw = self.cleaned_data.get("username", "").strip()
        if "@" in raw:
            try:
                user = User.objects.get(email__iexact=raw)
                return user.username
            except User.DoesNotExist:
                pass
        return raw


# ── Formulaire d'inscription ──────────────────────────────────────────────────
class FMRegisterForm(UserCreationForm):
    first_name = forms.CharField(
        label="Prénom",
        max_length=30,
        widget=forms.TextInput(attrs={"class": "fm-input", "placeholder": "Prénom"}),
    )
    last_name = forms.CharField(
        label="Nom",
        max_length=30,
        widget=forms.TextInput(attrs={"class": "fm-input", "placeholder": "Nom"}),
    )
    email = forms.EmailField(
        label="Adresse e-mail",
        widget=forms.EmailInput(
            attrs={"class": "fm-input", "placeholder": "vous@exemple.com"}
        ),
    )
    username = forms.CharField(
        label="Nom d'utilisateur",
        widget=forms.TextInput(
            attrs={"class": "fm-input", "placeholder": "pseudo_unique"}
        ),
    )
    password1 = forms.CharField(
        label="Mot de passe",
        widget=FMPasswordInput(attrs={"class": "fm-input", "placeholder": "••••••••"}),
    )
    password2 = forms.CharField(
        label="Confirmer le mot de passe",
        widget=FMPasswordInput(attrs={"class": "fm-input", "placeholder": "••••••••"}),
    )
    newsletter = forms.BooleanField(
        required=False, initial=True, label="Recevoir la newsletter Radyo MabyalFM"
    )
    terms = forms.BooleanField(
        label="J'accepte les conditions d'utilisation",
        error_messages={
            "required": "Vous devez accepter les conditions d'utilisation."
        },
    )

    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "username",
            "email",
            "password1",
            "password2",
        )

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Cette adresse e-mail est déjà utilisée.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
            # Mettre à jour le profil créé automatiquement
            profile = user.profile
            profile.abonnement_infolettre = self.cleaned_data.get("newsletter", True)
            profile.save()
        return user


# ── Mot de passe oublié ───────────────────────────────────────────────────────


class FMPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        label="Adresse e-mail",
        widget=forms.EmailInput(
            attrs={
                "class": "fm-input",
                "placeholder": "vous@exemple.com",
                "autofocus": True,
            }
        ),
    )

    def clean_email(self):
        email = self.cleaned_data.get("email")

        try:
            user = User.objects.get(email__iexact=email, is_active=True)
            # Vérifie si c'est un compte Google sans mot de passe local
            is_google_only = (
                SocialAccount.objects.filter(user=user, provider="google").exists()
                and not user.has_usable_password()
            )
            if is_google_only:
                raise forms.ValidationError(
                    "Ce compte utilise la connexion Google. "
                    "Connectez-vous directement avec Google."
                )
        except User.DoesNotExist:
            pass  # Django gère silencieusement les emails inexistants

        return email

    def get_users(self, email):
        return User.objects.filter(
            email__iexact=email,
            is_active=True,
        ).exclude(
            password__startswith="!"
        )  # ← exclude au lieu de filter


# ── Nouveau mot de passe ──────────────────────────────────────────────────────
class FMSetPasswordForm(SetPasswordForm):
    new_password1 = forms.CharField(
        label="Nouveau mot de passe",
        widget=FMPasswordInput(
            attrs={
                "class": "fm-input",
                "placeholder": "••••••••",
                "autofocus": True,
            }
        ),
    )
    new_password2 = forms.CharField(
        label="Confirmer le nouveau mot de passe",
        widget=FMPasswordInput(
            attrs={
                "class": "fm-input",
                "placeholder": "••••••••",
            }
        ),
    )


# ── Changement de mot de passe ────────────────────────────────────────────────
class FMPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        label="Mot de passe actuel",
        widget=FMPasswordInput(
            attrs={
                "class": "fm-input",
                "placeholder": "••••••••",
                "autofocus": True,
            }
        ),
    )
    new_password1 = forms.CharField(
        label="Nouveau mot de passe",
        widget=FMPasswordInput(attrs={"class": "fm-input", "placeholder": "••••••••"}),
    )
    new_password2 = forms.CharField(
        label="Confirmer le nouveau mot de passe",
        widget=FMPasswordInput(attrs={"class": "fm-input", "placeholder": "••••••••"}),
    )


# ── Édition du profil ─────────────────────────────────────────────────────────
class ProfileEditForm(forms.ModelForm):
    first_name = forms.CharField(
        label="Prénom",
        max_length=30,
        widget=forms.TextInput(attrs={"class": "fm-input"}),
    )
    last_name = forms.CharField(
        label="Nom", max_length=30, widget=forms.TextInput(attrs={"class": "fm-input"})
    )
    email = forms.EmailField(
        label="E-mail", widget=forms.EmailInput(attrs={"class": "fm-input"})
    )

    class Meta:
        model = ProfilUtilisateur
        fields = (
            "photo_profil",
            "biographie",
            "telephone",
            "site_web",
            "compte_twitter",
            "abonnement_infolettre",
            "notifications_courriel",
        )
        widgets = {
            "biographie": forms.Textarea(
                attrs={
                    "class": "fm-input",
                    "rows": 3,
                    "placeholder": "Quelques mots sur vous…",
                }
            ),
            "telephone": forms.TextInput(
                attrs={"class": "fm-input", "placeholder": "+509 XX XX XXXX"}
            ),
            "site_web": forms.URLInput(
                attrs={"class": "fm-input", "placeholder": "https://…"}
            ),
            "compte_twitter": forms.TextInput(
                attrs={"class": "fm-input", "placeholder": "@pseudo"}
            ),
        }
        labels = {
            "photo_profil": "Photo de profil",
            "biographie": "Biographie",
            "telephone": "Téléphone",
            "site_web": "Site web",
            "compte_twitter": "Twitter / X",
            "abonnement_infolettre": "Infolettre",
            "notifications_courriel": "Notifications par e-mail",
        }

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields["first_name"].initial = user.first_name
            self.fields["last_name"].initial = user.last_name
            self.fields["email"].initial = user.email

    def save_user(self, user):
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.email = self.cleaned_data["email"]
        user.save()
