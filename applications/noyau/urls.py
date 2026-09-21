from django.urls import path
from django.views.generic.base import RedirectView

from . import views

app_name = "noyau"

urlpatterns = [
    path("", views.AccueilVue.as_view(), name="home"),
    path("a-propos/", views.AProposVue.as_view(), name="about"),
    path("confidentialite/", views.ConfidentialiteVue.as_view(), name="privacy"),
    path("conditions/", views.ConditionsVue.as_view(), name="terms"),
    path("about/", RedirectView.as_view(pattern_name="noyau:about", permanent=False)),
    path(
        "privacy/",
        RedirectView.as_view(pattern_name="noyau:privacy", permanent=False),
    ),
    path("terms/", RedirectView.as_view(pattern_name="noyau:terms", permanent=False)),
    path(
        "animateurs/",
        views.AnimateursVedettesVue.as_view(),
        name="featured_animateurs",
    ),
    # ── Don ────────────────────────────────────────────────
    # Dans noyau/urls.py — ces 4 lignes
    path("faire-un-don/", views.faire_don, name="faire_don"),
    path("faire-un-don/traiter/", views.traiter_don, name="traiter_don"),
    path("faire-un-don/soumettre/", views.soumettre_don, name="soumettre_don"),
    path("faire-un-don/merci/", views.don_merci, name="don_merci"),
]
