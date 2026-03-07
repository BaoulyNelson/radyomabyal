"""
URL configuration for radyomabyal project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static  # ← nécessaire pour les fichiers média
from django.contrib.sitemaps.views import sitemap
from django.contrib.sitemaps import Sitemap
from django.views.generic import TemplateView  # ← nécessaire pour robots.txt
from core.sitemaps import sitemaps  # ← importer les sitemaps définis dans core/sitemaps.py



urlpatterns = [
    path('mfm/', admin.site.urls),
    path('', include('core.urls')),          # ← page d'accueil radio
    path('live/', include('live.urls')),
    path('shows/', include('shows.urls')),
    path('podcasts/', include('podcasts.urls')),
    path('contact/', include('contact.urls')),
    path('registration/', include('registration.urls')),
    path('accounts/', include('allauth.urls')),  # ← Google OAuth
    path('ckeditor/', include('ckeditor_uploader.urls')),
    path('actualites/', include('news.urls')),   # ← préfixe clair
    
    # Sitemap
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    
    # Robots.txt
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain')),
    # ✅ Google Search Console — vérification propriété
    path('googlef954842a7ede02af.html', TemplateView.as_view(
        template_name='googlef954842a7ede02af.html',
        content_type='text/html'
    )),
]
# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Customize admin site
admin.site.site_header = "RadyoMabyalFM 99.5 Administration"
admin.site.site_title = "RadyoMabyalFM Admin"
admin.site.index_title = 'Bienvenue sur le panneau d\'administration'


