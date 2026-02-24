from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import (
    authenticate, login, logout,
    update_session_auth_hash,        # maintient la session après changement de MDP
)
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string

from dashboard.models import UserProfile

from .forms import (
    RegisterForm, LoginForm,
    PasswordResetRequestForm, SetNewPasswordForm,
    ChangePasswordForm, EditProfileForm,
)


# =============================================================================
# AUTH : Connexion + Inscription (page unique)
# =============================================================================

def auth_view(request):
    if request.user.is_authenticated:
        return redirect('core:home')

    login_form = LoginForm()
    register_form = RegisterForm()
    active_tab = 'login'

    # ---------- INSCRIPTION ----------
    if request.method == 'POST' and 'register_submit' in request.POST:
        active_tab = 'register'
        register_form = RegisterForm(request.POST)
        if register_form.is_valid():
            user = register_form.save()
            UserProfile.objects.get_or_create(user=user)  # ← ajouter ici

            login(request, user)
            messages.success(request, f"Bienvenue {user.get_full_name() or user.username} ! Votre compte a été créé.")

            return redirect('core:home')
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")

    # ---------- CONNEXION ----------
    elif request.method == 'POST' and 'login_submit' in request.POST:
        active_tab = 'login'
        login_form = LoginForm(request.POST)
        if login_form.is_valid():
            identifier  = login_form.cleaned_data['identifier']
            password    = login_form.cleaned_data['password']
            remember_me = login_form.cleaned_data.get('remember_me', False)

            user = _authenticate_by_email_or_username(identifier, password)

            if user is not None:
                login(request, user)
                request.session.set_expiry(0 if not remember_me else 60 * 60 * 24 * 30)
                messages.success(request, f"Bienvenue {user.get_full_name() or user.username} !")

                return redirect(request.GET.get('next', 'core:home'))
            else:
                messages.error(request, "Identifiant ou mot de passe incorrect.")

    return render(request, 'registration/auth.html', {
        'login_form': login_form,
        'register_form': register_form,
        'active_tab': active_tab,
    })


def logout_view(request):
    """POST uniquement pour éviter les déconnexions CSRF."""
    if request.method == 'POST':
        logout(request)
        messages.info(request, "Vous avez été déconnecté.")
    return redirect('core:home')


# =============================================================================
# PROFIL
# =============================================================================

@login_required
def profile_view(request):
    return render(request, 'registration/profile.html', {'user': request.user})


@login_required
def edit_profile_view(request):
    form = EditProfileForm(instance=request.user)

    if request.method == 'POST':
        form = EditProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre profil a été mis à jour.")
            return redirect('registration:profile')
        else:
            messages.error(request, "Veuillez corriger les erreurs.")

    return render(request, 'registration/edit_profile.html', {'form': form})


# =============================================================================
# CHANGEMENT DE MOT DE PASSE (utilisateur connecté)
# =============================================================================

@login_required
def change_password_view(request):
    form = ChangePasswordForm(user=request.user)

    if request.method == 'POST':
        form = ChangePasswordForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            # update_session_auth_hash() regénère le hash de session
            # → l'utilisateur reste connecté après le changement de MDP
            update_session_auth_hash(request, request.user)
            messages.success(request, "Votre mot de passe a été modifié avec succès.")
            return redirect('registration:profile')
        else:
            messages.error(request, "Veuillez corriger les erreurs.")

    return render(request, 'registration/change_password.html', {'form': form})


# =============================================================================
# RÉINITIALISATION DE MOT DE PASSE (oublié)
# Étape 1 : formulaire email
# =============================================================================

def password_reset_form_view(request):
    """Demande de réinitialisation — l'utilisateur saisit son email."""
    form = PasswordResetRequestForm()

    if request.method == 'POST':
        form = PasswordResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            _send_password_reset_email(request, email)
            # Toujours rediriger vers "done", même si l'email n'existe pas
            # (sécurité : anti-énumération de comptes)
            return redirect('registration:password_reset_done')

    return render(request, 'registration/password_reset_form.html', {'form': form})


def password_reset_done_view(request):
    """Page de confirmation : 'Si un compte existe, un email a été envoyé.'"""
    return render(request, 'registration/password_reset_done.html')


# =============================================================================
# RÉINITIALISATION DE MOT DE PASSE
# Étape 2 : lien email → formulaire nouveau MDP
# =============================================================================

def password_reset_confirm_view(request, uidb64, token):
    """
    Vérifie le token du lien email et affiche le formulaire
    pour définir un nouveau mot de passe.
    """
    user = _get_user_from_uid(uidb64)

    # Vérifie que le token est valide et non expiré (délai : PASSWORD_RESET_TIMEOUT)
    if user is None or not default_token_generator.check_token(user, token):
        return render(request, 'registration/password_reset_confirm.html', {
            'valid_link': False,
        })

    form = SetNewPasswordForm()

    if request.method == 'POST':
        form = SetNewPasswordForm(request.POST)
        if form.is_valid():
            user.set_password(form.cleaned_data['new_password1'])
            user.save()
            # Invalide toutes les autres sessions de cet utilisateur
            # (sécurité : empêche l'ancien titulaire du compte de rester connecté)
            return redirect('registration:password_reset_complete')

    return render(request, 'registration/password_reset_confirm.html', {
        'form': form,
        'valid_link': True,
        'uidb64': uidb64,
        'token': token,
    })


def password_reset_complete_view(request):
    """Page finale : mot de passe réinitialisé avec succès."""
    return render(request, 'registration/password_reset_complete.html')


# =============================================================================
# DÉCONNEXION AVEC CONFIRMATION
# =============================================================================

@login_required
def logout_confirm_view(request):
    """Page de confirmation avant déconnexion."""
    return render(request, 'registration/logout_confirm.html')


# =============================================================================
# Helpers privés
# =============================================================================

def _authenticate_by_email_or_username(identifier: str, password: str):
    """Authentifie par email ou username, retourne User ou None."""
    user = None
    if '@' in identifier:
        try:
            user_obj = User.objects.get(email__iexact=identifier)
            user = authenticate(username=user_obj.username, password=password)
        except User.DoesNotExist:
            pass
        except User.MultipleObjectsReturned:
            user_obj = User.objects.filter(
                email__iexact=identifier
            ).order_by('-date_joined').first()
            user = authenticate(username=user_obj.username, password=password)

    if user is None:
        user = authenticate(username=identifier, password=password)

    return user


def _send_password_reset_email(request, email: str):
    """
    Génère un token sécurisé et envoie l'email de réinitialisation.
    Ne fait RIEN si l'email n'existe pas (anti-énumération).
    """
    try:
        user = User.objects.get(email__iexact=email)
    except User.DoesNotExist:
        return  # Silencieux — on ne révèle pas si l'email est inconnu

    uid   = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)  # token HMAC signé, expire après PASSWORD_RESET_TIMEOUT

    reset_url = request.build_absolute_uri(
        f"/registration/password-reset/{uid}/{token}/"
    )

    # Email texte brut
    subject = f"Réinitialisation de votre mot de passe — {getattr(settings, 'STATION_NAME', 'RadyoMabyalFM')}"
    message = render_to_string('registration/emails/password_reset_email.txt', {
        'user': user,
        'reset_url': reset_url,
        'station_name': getattr(settings, 'STATION_NAME', 'RadyoMabyalFM'),
    })

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def _get_user_from_uid(uidb64: str):
    """Décode le UID base64 et retourne l'User correspondant, ou None."""
    try:
        uid  = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
        return user
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None