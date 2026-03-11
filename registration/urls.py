from django.urls import path
from . import views

app_name = "registration"

urlpatterns = [
    # ── Connexion / Déconnexion ───────────────────────────────────────────────
    path("connexion/", views.LoginView.as_view(), name="login"),
    path("google-onetap/", views.google_onetap, name="google_onetap"),
    path("deconnexion/", views.logout_view, name="logout"),
    path("deconnexion/confirm/", views.logout_confirm_view, name="logout_confirm"),
    # ── Inscription ───────────────────────────────────────────────────────────
    path("inscription/", views.RegisterView.as_view(), name="register"),
    # ── Profil ────────────────────────────────────────────────────────────────
    path("profil/", views.profile_view, name="profile"),
    path("profil/modifier/", views.profile_edit_view, name="profile_edit"),
    # ── Changement de mot de passe (connecté) ─────────────────────────────────
    path(
        "mot-de-passe/modifier/",
        views.FMPasswordChangeView.as_view(),
        name="password_change",
    ),
    path(
        "mot-de-passe/modifie/",
        views.FMPasswordChangeDoneView.as_view(),
        name="password_change_done",
    ),
    # ── Réinitialisation par e-mail ───────────────────────────────────────────
    path(
        "mot-de-passe/oublie/",
        views.FMPasswordResetView.as_view(),
        name="password_reset",
    ),
    path(
        "mot-de-passe/oublie/envoye/",
        views.FMPasswordResetDoneView.as_view(),
        name="password_reset_done",
    ),
    path(
        "mot-de-passe/reinitialiser/<uidb64>/<token>/",
        views.FMPasswordResetConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    path(
        "mot-de-passe/reinitialise/",
        views.FMPasswordResetCompleteView.as_view(),
        name="password_reset_complete",
    ),
]
