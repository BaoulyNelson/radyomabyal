from django.urls import path
from . import views

app_name = "direct"

urlpatterns = [
    path("", views.LiveView.as_view(), name="live"),
    path("message-auditeur/", views.envoyer_message_auditeur, name="message_auditeur"),
    path("api/icecast-stats/", views.icecast_stats_api, name="icecast_stats_api"),
]
