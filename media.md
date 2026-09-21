# Radyo Mabyal FM  — CMS Éditorial Django 4.2

> **Média digital 2026** | Design éditorial luxe | Django 4.2 | MySQL / XAMPP

---

## Structure du projet

```
focus_media/
├── manage.py
├── requirements.txt
├── focus_media/
│   ├── __init__.py
│   ├── settings.py          # Configuration MySQL/XAMPP
│   ├── urls.py
│   └── wsgi.py
├── actualites/
│   ├── models.py            # Article, Category, Tag, Comment, Newsletter, SiteConfig
│   ├── views.py
│   ├── urls.py
│   ├── admin.py             # Back-office ergonomique
│   ├── apps.py
│   ├── context_processors.py
│   ├── templatetags/
│   │   └── actualites_tags.py
│   └── fixtures/
│       └── initial_data.json
├── templates/
│   ├── base.html            # Layout principal
│   ├── admin/
│   │   └── base_site.html   # Admin personnalisé
│   └── actualites/
│       ├── home.html
│       ├── article_detail.html
│       ├── category.html
│       ├── search.html
│       └── tag.html
├── static/
│   ├── css/style.css        # Design éditorial 2026
│   └── js/main.js
└── media/                   # Uploads (générés automatiquement)
```

---

## Installation & lancement (XAMPP + Windows/Mac/Linux)

### 1. Prérequis

- Python 3.10+ installé
- XAMPP lancé avec **Apache** + **MySQL** démarrés
- `pip` à jour : `pip install --upgrade pip`

### 2. Créer la base de données MySQL

Ouvrez **phpMyAdmin** (`http://localhost/phpmyadmin`) et exécutez :

```sql
CREATE DATABASE focus_media CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

> **Mot de passe root XAMPP ?**  
> Par défaut il est vide. Si vous en avez un, modifiez `settings.py` → `DATABASES['default']['PASSWORD']`.

### 3. Environnement Python

```bash
cd focus_media
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 4. Installer les dépendances

```bash
pip install -r requirements.txt
```

> **Note** : `mysqlclient` nécessite les headers MySQL.  
> Sur Windows avec XAMPP : ajoutez `C:\xampp\mysql\lib` dans votre PATH.  
> Alternative sans compilation : remplacez `mysqlclient` par `PyMySQL==1.1.0` et ajoutez dans `focus_media/__init__.py` :
> ```python
> import pymysql
> pymysql.install_as_MySQLdb()
> ```

### 5. Migrations

```bash
python manage.py makemigrations news
python manage.py migrate
```

### 6. Données initiales (catégories + config site)

```bash
python manage.py loaddata actualites/fixtures/initial_data.json
```

### 7. Superutilisateur

```bash
python manage.py createsuperuser
```

### 8. Fichiers statiques

```bash
python manage.py collectstatic --noinput
```

### 9. Lancer le serveur

```bash
python manage.py runserver
```

**Site public** → http://localhost:8000  
**Administration** → http://localhost:8000/admin

---

## Fonctionnalités

### Articles
- Titre, sous-titre, slug automatique
- Image de couverture : **upload OU URL externe** (l'URL prime)
- Galerie multi-images (comme Facebook)
- **Vidéo** : URL YouTube/Vimeo (embed propre sans erreur 153) OU fichier uploadé (jamais les deux)
- Contenu riche via CKEditor avec upload d'images
- Temps de lecture calculé automatiquement
- Compteur de vues
- Statuts : Brouillon / Publié / À la une
- Indicateur d'actualité urgente
- Tags / Étiquettes
- SEO : meta title + meta description

### Vidéo sans erreur YouTube
L'intégration utilise `youtube-nocookie.com/embed/{ID}` avec les paramètres corrects,
ce qui évite toutes les erreurs de type "Regarder sur YouTube / Erreur 153".

### Interface publique
- Page d'accueil avec Hero, fil des dernières actu, sections par rubrique
- Page article en **2 colonnes (70/30)** sur desktop, 1 colonne sur mobile
- Menu sidebar **offcanvas** sur mobile (pas de hamburger classique)
- Overlay de recherche global (Ctrl+K)
- Fil d'actualités urgentes animé
- Pagination
- Commentaires modérés
- Newsletter AJAX
- Boutons de partage (Facebook, Twitter, WhatsApp)
- Lightbox galerie photos
- Barre de progression lecture
- Bouton retour en haut

### Back-office
- Tableau de bord admin personnalisé (couleurs Radyo Mabyal FM )
- Actions groupées : publier, mettre à la une, brouillon
- Badges colorés par catégorie et statut
- Gestion inline des images de galerie
- Configuration globale du site (nom, slogan, logo, réseaux, ticker)
- Gestion des commentaires avec modération
- Gestion des abonnés newsletter
- Accès sécurisé avec authentification Django native

---

## Personnalisation

### Modifier les couleurs
Éditez les variables CSS dans `static/css/style.css` :
```css
:root {
  --red:    #E63946;  /* Couleur principale */
  --black:  #0D0D0D;  /* Couleur de fond dark */
  --gold:   #D4A843;  /* Accent secondaire */
}
```

### Ajouter une rubrique
Dans l'admin → Catégories → Ajouter.

### Configurer le site
Admin → Configuration du site → modifier nom, slogan, réseaux sociaux, ticker.

---

## Production

Pour la mise en production réelle :
1. `DEBUG = False` dans `settings.py`
2. Définir `ALLOWED_HOSTS` avec votre domaine
3. Changer `SECRET_KEY`
4. Configurer un serveur web (Nginx + Gunicorn)
5. Activer HTTPS

---

*Radyo Mabyal FM  CMS — Construit avec Django 4.2, Bootstrap 5.3, Playfair Display & DM Sans*
