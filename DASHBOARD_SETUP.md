# 🎛️ Configuration du tableau de bord client

Guide complet pour activer le dashboard personnalisé et protéger l'interface Django admin.

## 📋 Vue d'ensemble

Le tableau de bord personnalisé offre :
- ✅ Interface moderne et intuitive pour le client
- ✅ Protection de l'interface d'administration Django (accessible uniquement aux superutilisateurs)
- ✅ Gestion complète de la station (configuration, émissions, épisodes, messages)
- ✅ Système d'autorisations (responsable de station)
- ✅ Journal d'activité
- ✅ Aucune mention de "Django" côté client

## 🔧 Étape 1 : Modifications de `settings.py`

### Ajouter l'app dashboard et le middleware

Ouvrir `/radyomabyal/settings.py` et modifier :

```python
# Application definition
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

### Ajouter les paramètres de redirection login

Ajouter à la fin de `settings.py` :

```python
# Dashboard settings
LOGIN_URL = 'dashboard:login'
LOGIN_REDIRECT_URL = 'dashboard:index'
LOGOUT_REDIRECT_URL = 'dashboard:login'
```

## 🔧 Étape 2 : Modifications de `urls.py` principal

Ouvrir `radyomabyal/urls.py` et ajouter :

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

## 🗄️ Étape 3 : Migrations de la base de données

```bash
# Créer les migrations pour le dashboard
python manage.py makemigrations dashboard

# Appliquer les migrations
python manage.py migrate
```

## 👤 Étape 4 : Créer un utilisateur dashboard

### Option A : Créer via le shell Django

```bash
python manage.py shell
```

Puis dans le shell :

```python
from django.contrib.auth.models import User
from dashboard.models import UserProfile

# Créer l'utilisateur
user = User.objects.create_user(
    username='station_manager',
    email='manager@radyomabyal.fm',
    password='votre_mot_de_passe_securise',
    first_name='Gestionnaire',
    last_name='Station'
)

# Le profil est créé automatiquement via signal
# Mais on peut le configurer
profile = user.profile
profile.role = 'station_manager'
profile.phone = '+509 1234-5678'
profile.save()

print(f"Utilisateur créé: {user.username}")
```

### Option B : Créer via l'admin Django (en tant que superuser)

1. Connexion à `/admin/` avec votre compte superuser
2. Aller dans **Users** > **Add user**
3. Remplir les informations :
   - Username: `station_manager`
   - Password: (mot de passe sécurisé)
4. Sauvegarder
5. Aller dans **Profils utilisateurs** et configurer le rôle

## 🔐 Étape 5 : Tester le système

### Tester la protection de /admin

1. **Se déconnecter** de votre compte superuser
2. **Naviguer vers** `http://localhost:8000/admin/`
3. **Résultat attendu** : Redirection vers `/dashboard/login/`

### Tester la connexion dashboard

1. **Naviguer vers** `http://localhost:8000/dashboard/login/`
2. **Se connecter** avec :
   - Username: `station_manager`
   - Password: (le mot de passe que vous avez créé)
3. **Résultat attendu** : Accès au dashboard personnalisé

### Tester l'accès superuser à /admin

1. **Se connecter à** `/dashboard/login/` avec votre compte **superuser**
2. **Naviguer vers** `http://localhost:8000/admin/`
3. **Résultat attendu** : Accès normal à l'interface Django admin

## 📁 Templates manquants (à créer)

Les templates suivants doivent être créés dans `dashboard/templates/dashboard/` :

### Templates essentiels déjà créés :
✅ `base_dashboard.html` - Template de base
✅ `login.html` - Page de connexion
✅ `index.html` - Page d'accueil dashboard
✅ `emissions/list.html` - Liste des émissions

### Templates à créer (formulaires génériques) :

Créer un template générique pour tous les formulaires :

**`dashboard/templates/dashboard/_form_template.html`** :
```django
{% extends 'dashboard/base_dashboard.html' %}

{% block content %}
<div class="row">
    <div class="col-lg-8">
        <div class="card">
            <div class="card-header">
                <h5 class="mb-0">{{ title }}</h5>
            </div>
            <div class="card-body">
                <form method="post" enctype="multipart/form-data">
                    {% csrf_token %}
                    {{ form.as_p }}
                    <button type="submit" class="btn btn-primary">Enregistrer</button>
                    <a href="{{ cancel_url }}" class="btn btn-outline-secondary">Annuler</a>
                </form>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

Ensuite créer des symlinks ou copier ce template pour :
- `emissions/form.html`
- `emissions/delete_confirm.html`
- `schedule/list.html`
- `schedule/form.html`
- `schedule/delete_confirm.html`
- `episodes/list.html`
- `episodes/form.html`
- `episodes/delete_confirm.html`
- `tags/list.html`
- `tags/form.html`
- `tags/delete_confirm.html`
- `messages/list.html`
- `messages/detail.html`
- `messages/delete_confirm.html`
- `station/settings.html`
- `onair.html`

**IMPORTANT** : Ces templates peuvent être très simples car Bootstrap 5 gère automatiquement le style des formulaires. Exemple minimal :

```django
{% extends 'dashboard/base_dashboard.html' %}

{% block content %}
<div class="card">
    <div class="card-body">
        <form method="post" enctype="multipart/form-data">
            {% csrf_token %}
            {{ form.as_p }}
            <button type="submit" class="btn btn-primary">Enregistrer</button>
        </form>
    </div>
</div>
{% endblock %}
```

## 🎨 Personnalisation du Dashboard

### Changer les couleurs

Les couleurs sont héritées de `StationSettings` :
- Primaire (boutons, liens)
- Accent (badges, highlights)

Modifiable via **Dashboard > Configuration de la station**

### Ajouter le logo

1. **Dashboard > Configuration de la station**
2. **Upload** du logo de la station
3. Apparaît automatiquement sur la page de login et dans le dashboard

## 🔒 Sécurité

### Comment ça fonctionne ?

1. **Middleware `RestrictAdminMiddleware`** :
   - Intercepte toutes les requêtes vers `/admin/`
   - Vérifie si l'utilisateur est superuser
   - Sinon, redirige vers `/dashboard/login/`

2. **Décorateurs `@dashboard_required` et `@station_manager_required`** :
   - Protègent les vues du dashboard
   - Vérifient l'authentification
   - Vérifient les permissions (profil avec rôle approprié)

3. **Séparation des interfaces** :
   - `/admin/` = Technique (superuser uniquement)
   - `/dashboard/` = Business (client avec profil)

### Permissions par rôle

#### Station Manager
- ✅ Toutes les fonctionnalités du dashboard
- ✅ Modifier la configuration de la station
- ✅ CRUD sur tous les contenus

#### Content Editor (futur)
- ✅ CRUD émissions et épisodes
- ❌ Pas accès à la configuration station

### Logs d'activité

Toutes les actions sont enregistrées dans `DashboardLog` :
- Qui a fait quoi et quand
- Visible dans l'admin Django (superuser)

## 🚀 Fonctionnalités du Dashboard

### Tableau de bord principal
- 📊 Statistiques (émissions, épisodes, messages)
- 📡 Statut antenne en temps réel
- 📧 Derniers messages de contact
- 🎙️ Derniers épisodes publiés

### Configuration station
- Nom, fréquence, slogan, logo
- Couleurs de la marque (primaire, secondaire, accent)
- URL flux Icecast
- Liens réseaux sociaux
- Informations de contact
- SEO (meta description, keywords)

### Gestion émissions
- Liste avec recherche
- Création/Édition/Suppression
- Upload image de couverture
- Configuration (animateur, featured, actif)

### Programmation
- Vue grille hebdomadaire
- Création de créneaux horaires
- Association émission × jour × horaire
- Créneaux récurrents

### Épisodes/Podcasts
- Liste avec filtres (émission, tag, recherche)
- Upload fichiers audio MP3 (ou URL externe)
- Upload image de couverture
- Gestion des tags
- Publication/Brouillon
- Featured episodes

### Messages de contact
- Liste avec statut lu/non lu
- Lecture et marquage automatique
- Suppression

### Statut antenne
- Modification rapide ON AIR / OFF AIR
- Sélection émission en cours
- Message personnalisé

## 🆘 Dépannage

### "Permission denied" sur /dashboard

**Cause** : L'utilisateur n'a pas de profil dashboard

**Solution** :
```python
python manage.py shell

from django.contrib.auth.models import User
from dashboard.models import UserProfile

user = User.objects.get(username='votre_username')
UserProfile.objects.create(user=user, role='station_manager')
```

### Toujours redirigé vers /dashboard/login même en étant superuser

**Cause** : Le middleware bloque tout le monde

**Solution** : Vérifier que `RestrictAdminMiddleware` est bien configuré et que vous êtes bien connecté en tant que superuser (pas simple utilisateur avec profil)

### Templates manquants

**Erreur** : `TemplateDoesNotExist`

**Solution** : Créer les templates manquants en utilisant le template générique fourni ci-dessus

### Impossible d'uploader des fichiers

**Cause** : Permissions dossier `media/`

**Solution** :
```bash
# Windows
icacls media /grant Users:F /T

# Linux/Mac
chmod -R 755 media/
```

## 📚 Accès aux interfaces

| Interface | URL | Accès | Usage |
|-----------|-----|-------|-------|
| **Tableau de bord client** | `/dashboard/` | Utilisateurs avec profil | Gestion quotidienne de la station |
| **Administration Django** | `/admin/` | Superutilisateur uniquement | Maintenance technique |
| **Site public** | `/` | Tout le monde | Visiteurs du site radio |

## 🎯 Workflow recommandé

### Configuration initiale (Superuser)
1. Créer la station via `/admin/`
2. Créer un utilisateur "station_manager"
3. Donner les identifiants au client

### Utilisation quotidienne (Client)
1. Connexion sur `/dashboard/login/`
2. Gestion du contenu via le dashboard
3. Pas besoin de connaissances techniques

### Maintenance technique (Superuser)
1. Connexion sur `/dashboard/login/` (pas `/admin/login/`)
2. Accès à `/admin/` si nécessaire
3. Gestion des utilisateurs, permissions, logs

## ✅ Checklist de déploiement

- [ ] Dashboard app ajoutée à `INSTALLED_APPS`
- [ ] Middleware ajouté à `MIDDLEWARE`
- [ ] URL `/dashboard/` configurée
- [ ] Migrations appliquées
- [ ] Utilisateur client créé avec profil
- [ ] Templates dashboard créés
- [ ] Test de protection `/admin/` effectué
- [ ] Test de connexion dashboard effectué
- [ ] Logo station uploadé
- [ ] Couleurs personnalisées configurées

---

**Date de création** : Février 2025  
**Version** : 1.0.0