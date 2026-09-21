# 🔧 Modifications Nécessaires - Dashboard

Voici EXACTEMENT les modifications à apporter aux fichiers existants pour activer le dashboard.

## 📄 Fichier 1 : `radyomabyal/settings.py`

### Modification 1 : Ajouter dashboard à INSTALLED_APPS

**Chercher la section INSTALLED_APPS** et ajouter la ligne indiquée :

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sitemaps',
    'django.contrib.sites',
    
    # Third party apps
    'django_cleanup.apps.CleanupConfig',
    
    # Local apps
    'applications.noyau.apps.NoyauConfig',
    'applications.direct.apps.DirectConfig',
    'applications.emissions.apps.EmissionsConfig',
    'applications.podcasts.apps.PodcastsConfig',
    'applications.contact.apps.ContactConfig',
    'dashboard.apps.DashboardConfig',  # ← AJOUTER CETTE LIGNE
]
```

### Modification 2 : Ajouter le middleware

**Chercher la section MIDDLEWARE** et ajouter la ligne indiquée à la fin :

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'dashboard.middleware.RestrictAdminMiddleware',  # ← AJOUTER CETTE LIGNE
]
```

### Modification 3 : Ajouter les settings de login

**Ajouter À LA FIN du fichier settings.py** (après toutes les autres lignes) :

```python
# Dashboard settings
LOGIN_URL = 'dashboard:login'
LOGIN_REDIRECT_URL = 'dashboard:index'
LOGOUT_REDIRECT_URL = 'dashboard:login'
```

---

## 📄 Fichier 2 : `radyomabyal/urls.py`

### Modification : Ajouter la route dashboard

**Chercher la section urlpatterns** et ajouter la ligne indiquée :

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('dashboard/', include('dashboard.urls')),  # ← AJOUTER CETTE LIGNE
    path('', include('noyau.urls')),
    path('direct/', include('direct.urls')),
    path('emissions/', include('emissions.urls')),
    path('podcasts/', include('podcasts.urls')),
    path('contact/', include('contact.urls')),
    
    # Sitemap
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    
    # Robots.txt
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain')),
]
```

---

## ✅ Vérification Rapide

Après avoir fait les modifications, vérifier que :

1. **Dans settings.py** :
   - ✅ `'dashboard.apps.DashboardConfig',` est dans INSTALLED_APPS
   - ✅ `'dashboard.middleware.RestrictAdminMiddleware',` est dans MIDDLEWARE
   - ✅ Les 3 lignes `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL` sont à la fin

2. **Dans urls.py** :
   - ✅ `path('dashboard/', include('dashboard.urls')),` est présent

---

## 🚀 Après les Modifications

```bash
# 1. Créer les migrations
python manage.py makemigrations dashboard

# 2. Appliquer les migrations
python manage.py migrate

# 3. Charger l'utilisateur dashboard démo (mot de passe: radio2025)
python manage.py loaddata fixtures/dashboard_user.json

# 4. Lancer le serveur
python manage.py runserver

# 5. Tester
# Aller sur http://localhost:8000/dashboard/login/
# Username: station_manager
# Password: radio2025
```

---

## 🔒 Changer le Mot de Passe par Défaut

**IMPORTANT : À faire immédiatement après le premier login !**

```bash
python manage.py shell
```

Puis dans le shell :

```python
from django.contrib.auth.models import User
user = User.objects.get(username='station_manager')
user.set_password('VOTRE_NOUVEAU_MOT_DE_PASSE_SECURISE')
user.save()
print("Mot de passe changé !")
exit()
```

---

## 📝 Résumé

**Fichiers à modifier** : 2 (settings.py, urls.py)  
**Lignes à ajouter** : 6 au total  
**Temps estimé** : 2 minutes  
**Difficulté** : Très facile ⭐

---

**Important** : Faire une copie de backup de `settings.py` et `urls.py` avant modification !

**Date** : Février 2025  
**Version** : 1.0.0