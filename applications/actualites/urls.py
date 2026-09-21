# actualites/urls.py
from django.urls import path
from . import views

app_name = "actualites"

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("article/<slug:identifiant>/", views.detail_article, name="detail_article"),
    path("categorie/<slug:identifiant>/", views.afficher_categorie, name="categorie"),
    path("etiquette/<slug:identifiant>/", views.afficher_etiquette, name="etiquette"),
    path("recherche/", views.rechercher, name="recherche"),
    path(
        "commenter/<slug:identifiant>/",
        views.ajouter_commentaire,
        name="ajouter_commentaire",
    ),
    path("infolettre/", views.inscrire_infolettre, name="inscrire_infolettre"),
]
