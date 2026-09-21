from django.urls import path
from . import views

app_name = "contact"

urlpatterns = [
    path("", views.VueContact.as_view(), name="contacter"),
]
