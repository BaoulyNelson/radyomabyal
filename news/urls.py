# news/urls.py
from django.urls import path
from . import views

app_name = 'news'   # ← ajouter un namespace

urlpatterns = [
    path('',                         views.home,                name='home'),
    path('article/<slug:slug>/',     views.article_detail,      name='article_detail'),
    path('categorie/<slug:slug>/',   views.category_view,       name='category'),
    path('etiquette/<slug:slug>/',   views.tag_view,            name='tag'),
    path('recherche/',               views.search,              name='search'),
    path('commenter/<slug:slug>/',   views.add_comment,         name='add_comment'),
    path('newsletter/',              views.newsletter_subscribe, name='newsletter'),
]