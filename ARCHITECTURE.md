# 🏗️ Architecture du Projet RadyoMabyalFM

Documentation technique de l'architecture et de l'organisation du code.

## 📊 Vue d'Ensemble

Le projet suit l'architecture Django standard avec séparation des responsabilités en **apps modulaires**.

```
radyomabyal/
├── radyomabyal/     # Configuration Django
├── noyau/            # App principale (station, pages statiques)
├── direct/            # Streaming en direct
├── emissions/           # Gestion des émissions
├── podcasts/        # Podcasts et replays
├── contact/         # Formulaire de contact
├── templates/       # Templates HTML
├── static/          # CSS, JS, images
└── media/           # Fichiers uploadés
```

## 🧩 Applications Django

### 1. **core** - Application Principale

**Responsabilité** : Configuration globale de la station et pages statiques.

**Models** :
- `StationSettings` : Singleton pour les paramètres de la station (nom, fréquence, logo, couleurs, liens sociaux)

**Views** :
- `HomeView` : Page d'accueil avec émissions featured et derniers épisodes
- `AboutView` : Page à propos
- `PrivacyView` : Politique de confidentialité
- `TermsView` : Conditions d'utilisation

**Context Processor** :
- `station_settings` : Rend les paramètres de la station disponibles dans tous les templates

**URLs** :
- `/` : Accueil
- `/about/` : À propos
- `/privacy/` : Confidentialité
- `/terms/` : Conditions

---

### 2. **direct** - Diffusion en direct

**Responsabilité** : Gestion du streaming en direct Icecast.

**Models** :
- `OnAirStatus` : Singleton pour le statut actuel de diffusion (émission en cours, message personnalisé)

**Views** :
- `LiveView` : Page de lecteur audio avec flux Icecast

**Features** :
- Lecteur audio HTML5
- Badge "EN DIRECT" avec animation pulse
- Affichage de l'émission en cours
- Lien vers la programmation

**URLs** :
- `/direct/` : Page de streaming

---

### 3. **shows** - Émissions

**Responsabilité** : Gestion des émissions et de la programmation.

**Models** :
- `Show` : Émission (titre, animateur, description, image)
- `ScheduleBlock` : Créneau horaire (jour, heure début/fin, émission associée)

**Views** :
- `ShowListView` : Liste toutes les émissions
- `ShowDetailView` : Détails d'une émission avec horaires et derniers épisodes
- `schedule_view` : Grille de programmation hebdomadaire

**Admin** :
- Inline des créneaux horaires dans l'admin émission
- Badges visuels (Featured, Active)
- Ordre personnalisable

**URLs** :
- `/emissions/` : Liste des émissions
- `/emissions/schedule/` : Programmation
- `/emissions/<slug>/` : Détail d'une émission

---

### 4. **podcasts** - Podcasts & Replays

**Responsabilité** : Gestion des épisodes audio en replay.

**Models** :
- `Episode` : Épisode/podcast (titre, description, fichier audio, durée, métadonnées)
- `Tag` : Catégorie/tag pour classifier les épisodes

**Views** :
- `EpisodeListView` : Liste des épisodes avec filtres (émission, tag, recherche)
- `EpisodeDetailView` : Lecteur audio et détails de l'épisode

**Feeds** :
- `EpisodeFeed` : Flux RSS compatible podcasts (Apple Podcasts, Spotify, etc.)

**Features** :
- Upload de fichiers MP3 ou URL externe
- Calcul automatique de la taille du fichier
- Filtrage par émission et tags
- Recherche full-text
- Pagination

**URLs** :
- `/podcasts/` : Liste des épisodes
- `/podcasts/feed/` : Flux RSS
- `/podcasts/<slug>/` : Détail d'un épisode

---

### 5. **contact** - Contact

**Responsabilité** : Formulaire de contact et gestion des messages.

**Models** :
- `ContactMessage` : Message de contact (nom, email, sujet, message, statut lu/non lu)

**Forms** :
- `ContactForm` : Formulaire de contact avec validation

**Views** :
- `ContactView` : Affiche le formulaire et envoie un email

**Admin** :
- Liste des messages avec badge "NOUVEAU"
- Actions "Marquer comme lu/non lu"
- Champs en lecture seule

**URLs** :
- `/contact/` : Page de contact

---

## 🎨 Frontend

### Templates

**Structure** :
```
templates/
├── base.html              # Template de base
├── components/            # Composants réutilisables
│   ├── navbar.html
│   ├── footer.html
│   ├── wave_animation.html
│   ├── show_card.html
│   └── episode_card.html
├── noyau/
│   ├── home.html
│   ├── about.html
│   ├── privacy.html
│   └── terms.html
├── direct/
│   └── live.html
├── emissions/
│   ├── show_list.html
│   ├── show_detail.html
│   └── schedule.html
├── podcasts/
│   ├── episode_list.html
│   └── episode_detail.html
└── contact/
    └── contact.html
```

**Design System** :
- **Typographie** : Bebas Neue (titres) + Inter (corps)
- **Couleurs** : Variables CSS dynamiques (modifiables via admin)
- **Framework** : Bootstrap 5.3
- **Icons** : Bootstrap Icons

### Static Files

**CSS** : `static/css/style.css`
- Variables CSS pour les couleurs
- Animations (pulse, fade-in, wave)
- Responsive design (mobile-first)
- Utility classes

**JavaScript** : `static/js/player.js`
- Lecteur audio
- Mini-player flottant (optionnel)
- Smooth scroll
- Animations scroll (Intersection Observer)
- Validation de formulaires

---

## 🗄️ Base de Données

### Schéma Relationnel

```
StationSettings (1)
    └── No relations (singleton)

Show (N)
    ├── ScheduleBlock (N) - One-to-Many
    └── Episode (N) - One-to-Many

ScheduleBlock (N)
    └── Show (1) - Foreign Key

Episode (N)
    ├── Show (1) - Foreign Key
    └── Tag (N) - Many-to-Many

Tag (N)
    └── Episode (N) - Many-to-Many

OnAirStatus (1)
    └── Show (0..1) - Foreign Key Optional (singleton)

ContactMessage (N)
    └── No relations
```

### Singleton Pattern

Les modèles `StationSettings` et `OnAirStatus` utilisent le pattern singleton :
- Validation dans `clean()` empêche la création de multiples instances
- Méthode de classe `get_settings()` / `get_current()` pour récupération

---

## 🔧 Configuration

### Settings.py

**Key Features** :
- Variables d'environnement via `python-decouple`
- Sécurité pour production (SSL, cookies sécurisés)
- MySQL configuration avec charset utf8mb4
- Context processor pour station_settings
- File upload limits (50MB)
- Time zone : America/Port-au-Prince

### URLs

**Structure hiérarchique** :
```python
radyomabyal/urls.py (root)
├── admin/
├── noyau.urls (/)
├── direct.urls (/direct/)
├── emissions.urls (/emissions/)
├── podcasts.urls (/podcasts/)
└── contact.urls (/contact/)
```

**Features** :
- Sitemap.xml automatique
- Robots.txt
- Media/Static serving en développement

---

## 📦 Dépendances

### Requirements

```
Django==4.2.16          # Framework web
mysqlclient==2.2.4      # Driver MySQL
python-decouple==3.8    # Variables d'environnement
Pillow==10.4.0          # Traitement d'images
django-cleanup==8.1.0   # Nettoyage automatique fichiers
```

### Pourquoi ces Dépendances ?

- **Django 4.2** : Version LTS avec support long terme
- **mysqlclient** : Driver MySQL performant
- **python-decouple** : Séparation config/code
- **Pillow** : Upload et traitement d'images
- **django-cleanup** : Supprime automatiquement les anciens fichiers lors des updates

---

## 🔐 Sécurité

### Mesures Implémentées

1. **Secrets** :
   - SECRET_KEY dans .env
   - .env dans .gitignore

2. **Base de données** :
   - Credentials dans .env
   - Prepared statements (ORM Django)

3. **Production** :
   - DEBUG=False obligatoire
   - ALLOWED_HOSTS configuré
   - SSL redirect activé
   - Secure cookies (session, CSRF)
   - XSS protection
   - Clickjacking protection

4. **Upload** :
   - Validation extension fichiers
   - Limite de taille (50MB)
   - Nettoyage automatique anciens fichiers

5. **Forms** :
   - CSRF protection automatique
   - Validation côté serveur

---

## 🚀 Performance

### Optimisations

1. **Database** :
   - `select_related()` pour éviter N+1 queries
   - `prefetch_related()` pour relationsMany-to-Many
   - Indexes sur les slugs

2. **Templates** :
   - Template caching possible
   - Composants réutilisables

3. **Static** :
   - CDN pour Bootstrap/Fonts
   - CSS/JS minifiables

4. **Images** :
   - Lazy loading possible
   - Pillow pour optimisation

### Monitoring Recommandé

- **Sentry** : Tracking d'erreurs
- **New Relic** : Performance monitoring
- **Django Debug Toolbar** : Dev profiling

---

## 📱 Responsive Design

### Breakpoints Bootstrap 5

- **xs** : < 576px (mobile)
- **sm** : ≥ 576px (mobile landscape)
- **md** : ≥ 768px (tablette)
- **lg** : ≥ 992px (desktop)
- **xl** : ≥ 1200px (large desktop)
- **xxl** : ≥ 1400px (extra large)

### Mobile-First

- Navigation collapse sur mobile
- Cards stackées verticalement
- Boutons fullwidth sur petits écrans
- Typographie responsive

---

## 🧪 Testing (À Implémenter)

### Tests Recommandés

```python
# tests/test_models.py
- Test singleton StationSettings
- Test slug generation
- Test file upload

# tests/test_views.py
- Test page rendering
- Test filters/search
- Test pagination

# tests/test_forms.py
- Test contact form validation
- Test email sending

# tests/test_admin.py
- Test admin permissions
- Test inline forms
```

### Commandes

```bash
# Lancer les tests
python manage.py test

# Avec coverage
coverage run --source='.' manage.py test
coverage report
```

---

## 📊 SEO

### Implémentations

1. **Sitemap** : Génération automatique XML
2. **Robots.txt** : Template configuré
3. **Meta Tags** : Description, keywords, Open Graph
4. **URLs SEO-friendly** : Slugs descriptifs
5. **Structured Data** : Prêt pour JSON-LD

### URLs Optimisées

```
/emissions/matin-radyo/          # Slug descriptif
/podcasts/episode-title/     # URL claire
/emissions/schedule/             # Hiérarchie logique
```

---

## 🔄 Workflow Git (Recommandé)

### Branches

```
main        # Production
develop     # Développement
feature/*   # Nouvelles fonctionnalités
hotfix/*    # Corrections urgentes
```

### .gitignore

- `__pycache__/`, `*.pyc`
- `.env`, `venv/`
- `media/`, `staticfiles/`
- `*.log`, `db.sqlite3`

---

## 📚 Documentation Code

### Docstrings

```python
class StationSettings(models.Model):
    """
    Singleton model for station configuration.
    Only one instance should exist.
    """
    
def get_settings(cls):
    """Get or create the singleton instance"""
    obj, created = cls.objects.get_or_create(pk=1)
    return obj
```

### Commentaires

- Code complexe commenté
- Décisions architecturales expliquées
- TODO pour améliorations futures

---

## 🎯 Améliorations Futures

### Features Possibles

1. **API REST** : Django REST Framework
2. **Streaming Stats** : Nombre d'auditeurs en temps réel
3. **Player Widget** : Embed player pour autres sites
4. **Multi-langue** : i18n (Français/Créole)
5. **Chat Live** : WebSockets pour chat en direct
6. **Notifications** : Push notifications pour nouvelles émissions
7. **Analytics** : Dashboard stats visiteurs/écoutes
8. **CDN** : CloudFront ou Cloudflare pour médias
9. **Cache** : Redis pour performance
10. **Search** : Elasticsearch pour recherche avancée

---

**Dernière mise à jour** : Février 2025  
**Version** : 1.0.0