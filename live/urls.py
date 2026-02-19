from django.urls import path
from . import views

app_name = 'live'

urlpatterns = [
    path('', views.LiveView.as_view(), name='live'),
    path('api/icecast-stats/', views.icecast_stats_api, name='icecast_stats_api'),
    
    
]
