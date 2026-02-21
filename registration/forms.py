from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError


# ---------------------------------------------------------------------------
# Inscription
# ---------------------------------------------------------------------------
class RegisterForm(forms.Form):
    first_name = forms.CharField(
        max_length=50, label="Prénom",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Jean'})
    )
    last_name = forms.CharField(
        max_length=50, label="Nom",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Remy'})
    )
    username = forms.CharField(
        max_length=150, label="Nom d'utilisateur",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'baoulynelson'})
    )
    email = forms.EmailField(
        label="Adresse email",
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'radyomabyalfm@gmail.com'})
    )
    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••', 'id': 'reg-password'})
    )
    password2 = forms.CharField(
        label="Confirmer le mot de passe",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••', 'id': 'reg-confirm'})
    )
    terms = forms.BooleanField(
        label="J'accepte les conditions d'utilisation",
        error_messages={'required': "Vous devez accepter les conditions d'utilisation."}
    )

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError("Ce nom d'utilisateur est déjà pris.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("Un compte existe déjà avec cette adresse email.")
        return email

    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        if password:
            validate_password(password)
        return password

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', "Les mots de passe ne correspondent pas.")
        return cleaned_data

    def save(self):
        data = self.cleaned_data
        return User.objects.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password1'],
            first_name=data['first_name'],
            last_name=data['last_name'],
        )


# ---------------------------------------------------------------------------
# Connexion (email OU username)
# ---------------------------------------------------------------------------
class LoginForm(forms.Form):
    identifier = forms.CharField(
        label="Email ou nom d'utilisateur",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'email ou username',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••',
            'id': 'login-password',
        })
    )
    remember_me = forms.BooleanField(required=False, label="Se souvenir de moi")


# ---------------------------------------------------------------------------
# Mot de passe oublié — demande de reset par email
# ---------------------------------------------------------------------------
class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField(
        label="Adresse email",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'radyomabyalfm@gmail.com',
            'autofocus': True,
        })
    )
    # Pas de vérification côté form si l'email existe :
    # on répond toujours "si un compte existe, un email a été envoyé"
    # pour éviter l'énumération de comptes (sécurité).


# ---------------------------------------------------------------------------
# Nouveau mot de passe (après clic sur lien email)
# ---------------------------------------------------------------------------
class SetNewPasswordForm(forms.Form):
    new_password1 = forms.CharField(
        label="Nouveau mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••',
            'id': 'new-password1',
        }),
        help_text=password_validation.password_validators_help_text_html(),
    )
    new_password2 = forms.CharField(
        label="Confirmer le mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••',
            'id': 'new-password2',
        })
    )

    def clean_new_password1(self):
        password = self.cleaned_data.get('new_password1')
        if password:
            validate_password(password)
        return password

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('new_password1')
        p2 = cleaned_data.get('new_password2')
        if p1 and p2 and p1 != p2:
            self.add_error('new_password2', "Les mots de passe ne correspondent pas.")
        return cleaned_data


# ---------------------------------------------------------------------------
# Changement de mot de passe (utilisateur connecté)
# ---------------------------------------------------------------------------
class ChangePasswordForm(forms.Form):
    current_password = forms.CharField(
        label="Mot de passe actuel",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••',
            'id': 'current-password',
        })
    )
    new_password1 = forms.CharField(
        label="Nouveau mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••',
            'id': 'new-password1',
        })
    )
    new_password2 = forms.CharField(
        label="Confirmer le nouveau mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••',
            'id': 'new-password2',
        })
    )

    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_current_password(self):
        current = self.cleaned_data.get('current_password')
        if not self.user.check_password(current):
            raise ValidationError("Mot de passe actuel incorrect.")
        return current

    def clean_new_password1(self):
        password = self.cleaned_data.get('new_password1')
        if password:
            # validate_password reçoit l'user pour UserAttributeSimilarityValidator
            validate_password(password, self.user)
        return password

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('new_password1')
        p2 = cleaned_data.get('new_password2')
        current = cleaned_data.get('current_password')

        if p1 and p2 and p1 != p2:
            self.add_error('new_password2', "Les mots de passe ne correspondent pas.")

        # Interdit de réutiliser le mot de passe actuel
        if p1 and current and self.user.check_password(p1):
            self.add_error('new_password1',
                           "Le nouveau mot de passe doit être différent de l'actuel.")
        return cleaned_data

    def save(self):
        self.user.set_password(self.cleaned_data['new_password1'])
        self.user.save()
        return self.user


# ---------------------------------------------------------------------------
# Édition du profil
# ---------------------------------------------------------------------------
class EditProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Jean'}),
            'last_name':  forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Remy'}),
            'email':      forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'radyomabyalfm@gmail.com'}),
            'username':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'baoulynelson'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError("Cet email est déjà utilisé par un autre compte.")
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username__iexact=username).exclude(pk=self.instance.pk).exists():
            raise ValidationError("Ce nom d'utilisateur est déjà pris.")
        return username