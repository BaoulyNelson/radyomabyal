from django.urls import path
from . import views

app_name = "emissions"

urlpatterns = [
    path("", views.ListeEmissionsView.as_view(), name="liste"),
    path("grille/", views.afficher_grille, name="grille"),
    path(
        "<slug:identifiant>/rappel/",
        views.basculer_rappel_emission,
        name="basculer_rappel",
    ),
    path(
        "<slug:identifiant>/",
        views.DetailEmissionView.as_view(),
        name="detail_emission",
    ),
]
