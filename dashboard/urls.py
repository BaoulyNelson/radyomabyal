from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Authentication
    path('login/', views.dashboard_login, name='login'),
    
    # Dashboard home
    path('', views.dashboard_index, name='index'),
    
    # Station settings
    path('station/settings/', views.station_settings_view, name='station_settings'),
    
    # Shows
    path('shows/', views.shows_list, name='shows_list'),
    path('shows/create/', views.show_create, name='show_create'),
    path('shows/<int:pk>/edit/', views.show_edit, name='show_edit'),
    path('shows/<int:pk>/delete/', views.show_delete, name='show_delete'),
    
    # Schedule
    path('schedule/', views.schedule_list, name='schedule_list'),
    path('schedule/create/', views.schedule_create, name='schedule_create'),
    path('schedule/<int:pk>/edit/', views.schedule_edit, name='schedule_edit'),
    path('schedule/<int:pk>/delete/', views.schedule_delete, name='schedule_delete'),
    
    # Episodes
    path('episodes/', views.episodes_list, name='episodes_list'),
    path('episodes/create/', views.episode_create, name='episode_create'),
    path('episodes/<int:pk>/edit/', views.episode_edit, name='episode_edit'),
    path('episodes/<int:pk>/delete/', views.episode_delete, name='episode_delete'),
    
    # Tags
    path('tags/', views.tags_list, name='tags_list'),
    path('tags/create/', views.tag_create, name='tag_create'),
    path('tags/<int:pk>/edit/', views.tag_edit, name='tag_edit'),
    path('tags/<int:pk>/delete/', views.tag_delete, name='tag_delete'),
    
    # Messages
    path('messages/', views.messages_list, name='messages_list'),
    path('messages/<int:pk>/', views.message_detail, name='message_detail'),
    path('messages/<int:pk>/delete/', views.message_delete, name='message_delete'),
    
    # On Air Status
    path('onair/', views.onair_status, name='onair_status'),
]