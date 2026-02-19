from django.urls import path
from . import views

app_name = 'shows'

urlpatterns = [
    path('', views.ShowListView.as_view(), name='show_list'),
    path('schedule/', views.schedule_view, name='schedule'),
    path('<slug:slug>/', views.ShowDetailView.as_view(), name='show_detail'),
]