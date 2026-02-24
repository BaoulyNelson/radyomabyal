from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('privacy/', views.PrivacyView.as_view(), name='privacy'),
    path('terms/', views.TermsView.as_view(), name='terms'),
    
    # Actualités
    path('actualites/', views.ActualiteListView.as_view(), name='actualite_list'),
    path('actualites/<slug:slug>/', views.ActualiteDetailView.as_view(), name='actualite_detail'),
    path('animateurs/', views.FeaturedAnimateursListView.as_view(), name='featured_animateurs'),
]



