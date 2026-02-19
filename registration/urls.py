from django.urls import path
from . import views

app_name = 'registration'

urlpatterns = [

    # --- Auth principale (connexion + inscription sur une seule page) ---
    path('auth/',   views.auth_view,   name='auth'),
    path('logout/', views.logout_view, name='logout'),
    path('logout/confirm/', views.logout_confirm_view, name='logout_confirm'),

    # --- Profil ---
    path('profil/',        views.profile_view,      name='profile'),
    path('profil/edit/',   views.edit_profile_view, name='edit_profile'),

    # --- Changement de MDP (connecté) ---
    path('password/change/', views.change_password_view, name='change_password'),

    # --- Reset MDP (oublié — 4 étapes) ---
    path('password-reset/',
         views.password_reset_form_view,
         name='password_reset'),

    path('password-reset/done/',
         views.password_reset_done_view,
         name='password_reset_done'),

    path('password-reset/<uidb64>/<token>/',
         views.password_reset_confirm_view,
         name='password_reset_confirm'),

    path('password-reset/complete/',
         views.password_reset_complete_view,
         name='password_reset_complete'),
]