from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('privacy/', views.PrivacyView.as_view(), name='privacy'),
    path('terms/', views.TermsView.as_view(), name='terms'),
    

    path('animateurs/', views.FeaturedAnimateursListView.as_view(), name='featured_animateurs'),
    


    # ── Don ────────────────────────────────────────────────
# Dans core/urls.py — ces 4 lignes

    path('faire-un-don/',           views.faire_don,    name='faire_don'),
    path('faire-un-don/traiter/',   views.traiter_don,  name='traiter_don'),
    path('faire-un-don/soumettre/', views.soumettre_don, name='soumettre_don'),
    path('faire-un-don/merci/',     views.don_merci,    name='don_merci'),
]



