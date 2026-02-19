from django.urls import path
from . import views
from .feeds import EpisodeFeed

app_name = 'podcasts'

urlpatterns = [
    path('', views.EpisodeListView.as_view(), name='episode_list'),
    path('feed/', EpisodeFeed(), name='rss_feed'),
    path('<slug:slug>/', views.EpisodeDetailView.as_view(), name='episode_detail'),
]