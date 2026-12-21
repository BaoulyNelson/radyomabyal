from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.contrib.auth.views import (
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
    PasswordChangeView,
    PasswordChangeDoneView,
)
from django.contrib import messages
from django.utils.safestring import mark_safe
from django.utils.html import escape
from django.urls import reverse, reverse_lazy
from django.views.generic import View
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

from .forms import (
    FMLoginForm,
    FMRegisterForm,
    FMPasswordResetForm,
    FMSetPasswordForm,
    FMPasswordChangeForm,
    ProfileEditForm,
)
from .models import ProfilUtilisateur
from applications.actualites.models import Article
from applications.podcasts.models import ProgressionPodcast
import json
from django.http import JsonResponse
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

# =============================================================================
# HELPER : Authentification par email OU username (depuis la radio)
# =============================================================================


def _authenticate_by_email_or_username(identifier: str, password: str):
    """Authentifie par email ou username, retourne User ou None."""
    user = None
    if "@" in identifier:
        try:
            user_obj = User.objects.get(email__iexact=identifier)
            user = authenticate(username=user_obj.username, password=password)
        except User.DoesNotExist:
            pass
        except User.MultipleObjectsReturned:
            user_obj = (
                User.objects.filter(email__iexact=identifier)
                .order_by("-date_joined")
                .first()
            )
            user = authenticate(username=user_obj.username, password=password)
    if user is None:
        user = authenticate(username=identifier, password=password)
    return user


# =============================================================================
# CONNEXION
# =============================================================================


class LoginView(View):
    template_name = "comptes/connexion.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("comptes:profile")
        form = FMLoginForm(request)
        next_url = request.GET.get("next", "")
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "next": next_url,
                "GOOGLE_CLIENT_ID": settings.GOOGLE_CLIENT_ID,  # ← ajoute ça
            },
        )

    def post(self, request):
        form = FMLoginForm(request, data=request.POST)
        next_url = request.POST.get("next", "")
        if form.is_valid():
            # Tente d'abord via le helper email/username
            identifier = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = _authenticate_by_email_or_username(identifier, password)

            if user is not None:
                # ✅ Après
                login(
                    request, user, backend="django.contrib.auth.backends.ModelBackend"
                )

                if not form.cleaned_data.get("remember_me"):
                    request.session.set_expiry(0)
                else:
                    request.session.set_expiry(60 * 60 * 24 * 30)
                full_name = (
                    f"{user.first_name} {user.last_name}".strip() or user.username
                )
                name = escape(full_name)
                messages.success(
                    request,
                    mark_safe(
                        f"Bienvenue, <strong>{name}</strong> ! "
                        "Vous êtes connecté avec succès."
                    ),
                )
                return redirect(next_url or "comptes:profile")
            else:
                messages.error(request, "Identifiant ou mot de passe incorrect.")

        return render(request, self.template_name, {"form": form, "next": next_url})


@csrf_exempt
def google_onetap(request):
    if request.method == "POST":
        data = json.loads(request.body)
        credential = data.get("credential")

        try:
            idinfo = id_token.verify_oauth2_token(
                credential,
                google_requests.Request(),
                settings.GOOGLE_CLIENT_ID,
                clock_skew_in_seconds=60,
            )
            email = idinfo["email"]
            first_name = idinfo.get("given_name", "")
            last_name = idinfo.get("family_name", "")

            # Cherche par email d'abord
            try:
                user = User.objects.get(email__iexact=email)
            except User.DoesNotExist:
                # Générer un username propre comme l'adapter allauth
                base_username = email.split("@")[0]
                username = base_username
                suffix_counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{suffix_counter}"
                    suffix_counter += 1

                user = User.objects.create_user(
                    username=username,  # ← arislaine, pas arislainenelson69@gmail.com
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                )
                user.set_unusable_password()
                user.save()

            picture = idinfo.get("picture")
            if picture:
                profile, _ = ProfilUtilisateur.objects.get_or_create(user=user)
                profile.set_google_photo_url(picture)

            login(request, user, backend="django.contrib.auth.backends.ModelBackend")
            return JsonResponse(
                {"success": True, "redirect": reverse("actualites:accueil")}
            )

        except ValueError as e:
            print("❌ ERREUR TOKEN:", str(e))
            return JsonResponse({"success": False, "error": str(e)}, status=400)


# =============================================================================
# DÉCONNEXION
# =============================================================================


def logout_confirm_view(request):
    """Affiche la page de confirmation avant de déconnecter."""
    if not request.user.is_authenticated:
        return redirect("noyau:home")
    return render(request, "comptes/confirmer_deconnexion.html")


def logout_view(request):
    """Déconnecte uniquement via POST."""
    if request.method == "POST":
        logout(request)
        messages.info(request, "Vous avez été déconnecté avec succès.")
        return redirect("noyau:home")
    return redirect("comptes:logout_confirm")


# =============================================================================
# INSCRIPTION
# =============================================================================


class RegisterView(View):
    template_name = "comptes/inscription.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("comptes:profile")
        return render(request, self.template_name, {"form": FMRegisterForm()})

    def post(self, request):
        form = FMRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            ProfilUtilisateur.objects.get_or_create(user=user)
            # ✅ Après
            login(request, user, backend="django.contrib.auth.backends.ModelBackend")

            full_name = f"{user.first_name} {user.last_name}".strip() or user.username
            name = escape(full_name)
            messages.success(
                request,
                mark_safe(
                    f"Bienvenue, <strong>{name}</strong> ! "
                    "Votre compte a été créé avec succès."
                ),
            )
            return redirect("comptes:profile")
        return render(request, self.template_name, {"form": form})


# =============================================================================
# PROFIL
# =============================================================================


@login_required(login_url="comptes:login")
def profile_view(request):
    profile, _ = ProfilUtilisateur.objects.get_or_create(user=request.user)
    user_articles = Article.objects.filter(auteur=request.user).order_by("-cree_le")[:5]
    progressions_podcast = (
        ProgressionPodcast.objects.filter(utilisateur=request.user)
        .filter(Q(favori=True) | Q(position_secondes__gt=0))
        .filter(episode__est_publie=True)
        .select_related("episode", "episode__emission")[:8]
    )
    return render(
        request,
        "comptes/profil.html",
        {
            "profile": profile,
            "user_articles": user_articles,
            "progressions_podcast": progressions_podcast,
        },
    )


@login_required(login_url="comptes:login")
def profile_edit_view(request):
    profile, _ = ProfilUtilisateur.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileEditForm(
            user=request.user,
            data=request.POST,
            files=request.FILES,
            instance=profile,
        )
        if form.is_valid():
            form.save_user(request.user)
            form.save()
            messages.success(request, "Votre profil a été mis à jour avec succès.")
            return redirect("comptes:profile")
    else:
        form = ProfileEditForm(user=request.user, instance=profile)
    return render(request, "comptes/modifier_profil.html", {"form": form})


# =============================================================================
# CHANGEMENT DE MOT DE PASSE
# =============================================================================


class FMPasswordChangeView(PasswordChangeView):
    form_class = FMPasswordChangeForm
    template_name = "comptes/changer_mot_de_passe.html"
    success_url = reverse_lazy("comptes:password_change_done")


class FMPasswordChangeDoneView(PasswordChangeDoneView):
    template_name = "comptes/changement_mot_de_passe_termine.html"


# =============================================================================
# MOT DE PASSE OUBLIÉ (views Django intégrées — plus robustes)
# =============================================================================


class FMPasswordResetView(PasswordResetView):
    form_class = FMPasswordResetForm
    template_name = "comptes/reinitialiser_mot_de_passe.html"
    email_template_name = "comptes/emails/courriel_reinitialisation.html"
    html_email_template_name = "comptes/emails/courriel_reinitialisation.html"
    subject_template_name = "comptes/emails/objet_reinitialisation.txt"
    success_url = reverse_lazy("comptes:password_reset_done")


class FMPasswordResetDoneView(PasswordResetDoneView):
    template_name = "comptes/reinitialisation_envoyee.html"


class FMPasswordResetConfirmView(PasswordResetConfirmView):
    form_class = FMSetPasswordForm
    template_name = "comptes/confirmer_reinitialisation.html"
    success_url = reverse_lazy("comptes:password_reset_complete")


class FMPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "comptes/reinitialisation_terminee.html"
