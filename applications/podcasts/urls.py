from django.urls import path
from . import views
from .feeds import EpisodeFeed

app_name = "podcasts"

urlpatterns = [
    path("", views.ListeEpisodesView.as_view(), name="liste_episodes"),
    path("feed/", EpisodeFeed(), name="rss_feed"),
    path(
        "<slug:identifiant>/", views.DetailEpisodeView.as_view(), name="detail_episode"
    ),
]
