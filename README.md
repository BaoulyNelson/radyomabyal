# RadyoMabyalFM 99.5 FM - Plateforme Radio Django

Plateforme web complète pour station de radio avec streaming en direct, podcasts/replays, gestion d'émissions et programmation horaire.

## 📋 Caractéristiques

- **Streaming en direct** : Écoute du flux Icecast avec lecteur HTML5
- **Dédicaces et messages vocaux** : Réception des messages d’auditeurs, en attente de modération avant diffusion
- **Podcasts & Replays** : Bibliothèque d'épisodes avec filtres et recherche
- **Gestion d'émissions** : Pages dédiées avec animateurs et horaires
- **Programmation** : Grille horaire hebdomadaire
- **Rappels d'émissions** : Rappel par e-mail 15 minutes avant un créneau suivi
- **Administration** : Interface Django admin personnalisée
- **Design rétro-moderne** : Identité visuelle audacieuse avec animations
- **Responsive** : Mobile-first, fonctionne sur tous les appareils
- **SEO optimisé** : Sitemap, robots.txt, meta tags

## 🛠️ Stack Technique

- **Backend** : Django 4.2
- **Base de données** : MySQL (via XAMPP)
- **Frontend** : Bootstrap 5.3, HTML5, CSS3, JavaScript
- **Médias** : Stockage local Django (prêt pour S3)

## 📦 Installation

### Prérequis

- Python 3.8+
- XAMPP (MySQL/phpMyAdmin)
- Environnement virtuel Python

### 1. Configuration de MySQL (XAMPP)

1. Démarrer XAMPP et lancer Apache + MySQL
2. Ouvrir phpMyAdmin (http://localhost/phpmyadmin)
3. Créer une nouvelle base de données :
   ```sql
   CREATE DATABASE radyomabyal_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
4. Créer un utilisateur (optionnel) :
   ```sql
   CREATE USER 'radyo_user'@'localhost' IDENTIFIED BY 'votre_mot_de_passe';
   GRANT ALL PRIVILEGES ON radyomabyal_db.* TO 'radyo_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

### 2. Configuration du Projet

1. **Cloner/Extraire le projet** :
   ```bash
   cd chemin/vers/radyomabyal
   ```

2. **Créer un environnement virtuel** :
   ```bash
   python -m venv venv
   ```

3. **Activer l'environnement virtuel** :
   - Windows :
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac :
     ```bash
     source venv/bin/activate
     ```

4. **Installer les dépendances** :
   ```bash
   pip install -r requirements.txt
   ```

### 3. Configuration des Variables d'Environnement

1. **Copier le fichier .env.example** :
   ```bash
   copy .env.example .env  # Windows
   cp .env.example .env    # Linux/Mac
   ```

2. **Modifier le fichier .env** :
   ```ini
   # Générer une SECRET_KEY
   # Exécuter: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   SECRET_KEY=votre-cle-secrete-generee
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1

   # Base de données
   DB_NAME=radyomabyal_db
   DB_USER=root
   DB_PASSWORD=
   DB_HOST=localhost
   DB_PORT=3306

   # Icecast (configurer après installation du serveur Icecast)
   ICECAST_STREAM_URL=http://localhost:8000/stream

   # Email (optionnel pour le formulaire de contact)
   EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=
   EMAIL_HOST_PASSWORD=
   ```

### 4. Migrations et Données Initiales

1. **Créer les migrations** :
   ```bash
   python manage.py makemigrations
   ```

2. **Appliquer les migrations** :
   ```bash
   python manage.py migrate
   ```

3. **Charger les données de démonstration** :
   ```bash
   python manage.py loaddata fixtures/initial_data.json
   ```

4. **Créer un superutilisateur** :
   ```bash
   python manage.py createsuperuser
   ```
   - Nom d'utilisateur : admin
   - Email : admin@radyomabyal.fm
   - Mot de passe : (votre choix)

5. **Collecter les fichiers statiques** :
   ```bash
   python manage.py collectstatic --noinput
   ```

### 5. Lancer le Serveur

```bash
python manage.py runserver
```

Le site sera accessible à : **http://localhost:8000**

## 🎛️ Administration

Accéder à l'interface d'administration : **http://localhost:8000/admin**

### Sections Disponibles

1. **Configuration de la station** : Nom, fréquence, logo, couleurs, liens sociaux
2. **Statut antenne** : Gérer l'émission en cours et le statut live
3. **Émissions** : Créer et gérer les émissions radio
4. **Créneaux horaires** : Programmer les émissions dans la semaine
5. **Épisodes/Podcasts** : Upload d'épisodes audio avec métadonnées
6. **Tags** : Catégoriser les épisodes
7. **Messages de contact** : Consulter les messages des visiteurs
8. **Messages d’auditeurs** : Écouter, approuver ou refuser les dédicaces et audios reçus

## Rappels d'émissions

Un auditeur connecté peut activer un rappel depuis la fiche d'une émission. La commande suivante envoie les e-mails prévus dans les 15 prochaines minutes et mémorise chaque occurrence pour éviter les doublons :

```bash
python manage.py envoyer_rappels_emissions
```

Pour que les rappels partent automatiquement, planifier cette commande toutes les cinq minutes. Sous Windows, créer une tâche dans le Planificateur de tâches avec `venv\Scripts\python.exe` comme programme, `manage.py envoyer_rappels_emissions` comme argument et le dossier du projet comme répertoire de démarrage. Sous Linux/macOS, une entrée cron peut exécuter la même commande depuis le dossier du projet.

En développement, le backend e-mail console affiche les messages dans le terminal. En production, configurer un backend SMTP dans les variables d'environnement.

## 📁 Structure du Projet

```
radyomabyal/
├── radyomabyal/          # Configuration Django
│   ├── settings.py       # Paramètres
│   ├── urls.py          # URLs principales
│   └── wsgi.py          # WSGI
├── noyau/                 # App principale
├── direct/                 # Streaming en direct
├── emissions/                # Gestion des émissions
├── podcasts/            # Podcasts et replays
├── contact/             # Formulaire de contact
├── templates/           # Templates HTML
│   ├── base.html
│   ├── components/      # Composants réutilisables
│   ├── noyau/
│   ├── direct/
│   ├── emissions/
│   ├── podcasts/
│   └── contact/
├── static/              # Fichiers statiques
│   ├── css/
│   ├── js/
│   └── images/
├── media/               # Fichiers uploadés
├── fixtures/            # Données de démonstration
├── requirements.txt
└── manage.py
```

## 🎨 Personnalisation

### Modifier les Couleurs

1. Via l'admin : **Configuration de la station** > Couleurs de la marque
2. Les couleurs sont appliquées automatiquement via CSS variables

### Upload de Fichiers Audio

1. Admin > Épisodes > Ajouter un épisode
2. Choisir l'émission
3. Upload fichier MP3 (max 50MB) OU fournir une URL externe
4. Remplir les métadonnées (titre, description, durée, tags)

### Configurer Icecast

1. Installer Icecast server : https://icecast.org/download/
2. Configurer votre source audio
3. Mettre à jour `ICECAST_STREAM_URL` dans .env
4. Admin > Configuration de la station > URL du flux Icecast

## 🔐 Sécurité

### Pour la Production

1. **Désactiver DEBUG** :
   ```ini
   DEBUG=False
   ```

2. **Configurer ALLOWED_HOSTS** :
   ```ini
   ALLOWED_HOSTS=votre-domaine.com,www.votre-domaine.com
   ```

3. **Utiliser une vraie SECRET_KEY** (jamais commit dans Git)

4. **Configurer HTTPS** :
   - Les settings de sécurité SSL sont déjà configurés pour production

5. **Base de données** :
   - Utiliser un mot de passe fort
   - Ne pas utiliser 'root' en production

## 📱 Fonctionnalités Avancées

### Flux RSS pour Podcasts

Accessible à : `http://localhost:8000/podcasts/feed/`

Compatible avec :
- Apple Podcasts
- Spotify
- Google Podcasts
- Autres agrégateurs RSS

### API (À venir)

Les endpoints API peuvent être ajoutés facilement avec Django REST Framework.

## 🐛 Dépannage

### Erreur de connexion MySQL

```
django.db.utils.OperationalError: (2003, "Can't connect to MySQL server")
```

**Solution** :
- Vérifier que MySQL est démarré dans XAMPP
- Vérifier les credentials dans .env
- Tester la connexion dans phpMyAdmin

### Erreur d'import mysqlclient

```
ImportError: No module named 'MySQLdb'
```

**Solution** :
```bash
pip uninstall mysqlclient
pip install mysqlclient
```

Si l'installation échoue sur Windows :
```bash
pip install pymysql
```
Puis ajouter dans `radyomabyal/__init__.py` :
```python
import pymysql
pymysql.install_as_MySQLdb()
```

### Fichiers statiques non chargés

**Solution** :
```bash
python manage.py collectstatic --clear --noinput
```

### Images/Audio non affichés

**Solution** :
- Vérifier que `MEDIA_URL` et `MEDIA_ROOT` sont configurés
- En développement, les URLs media sont automatiquement servies

## 📊 Données de Démonstration

Le fichier `fixtures/initial_data.json` contient :
- Configuration de la station
- 4 émissions
- 11 créneaux horaires
- 5 épisodes
- 4 tags
- Statut antenne

## 🚀 Déploiement en Production

### Options Recommandées

1. **Heroku** : Configuration Procfile + gunicorn
2. **DigitalOcean** : VPS avec nginx + gunicorn
3. **AWS** : EC2 + RDS + S3
4. **PythonAnywhere** : Solution simple et abordable

### Checklist de Déploiement

- [ ] DEBUG=False
- [ ] SECRET_KEY sécurisée
- [ ] Base de données MySQL en production
- [ ] Configuration HTTPS
- [ ] Stockage media sur S3/Cloud
- [ ] Backup automatique de la base de données
- [ ] Monitoring des erreurs (Sentry)
- [ ] Configuration email SMTP

## 📖 Documentation Supplémentaire

- **Django** : https://docs.djangoproject.com/
- **Bootstrap 5** : https://getbootstrap.com/docs/5.3/
- **Icecast** : https://icecast.org/docs/

## 👥 Support

Pour toute question ou problème :
- Email : contact@radyomabyal.fm
- Documentation Django : https://docs.djangoproject.com/

## 📄 Licence

Ce projet est développé pour RadyoMabyalFM 99.5 FM.

---

**Version** : 1.0.0  
**Date** : Février 2025  
**Django Version** : 4.2.16

## Telemetrie du Hub Super-Admin

Le backend expose `GET /api/superadmin/telemetry/summary/` pour les appels serveur-a-serveur du Hub. Dans le `.env` prive, configurez `TELEMETRY_TOKEN_SHA256` avec le hash SHA-256 d'un jeton dedie a Radyo Mab Yal FM (plusieurs hash peuvent etre separes par des virgules pendant une rotation). Le jeton en clair doit etre enregistre uniquement dans le Hub, jamais dans le depot. Apres modification du `.env`, rechargez l'application WSGI PythonAnywhere.

Pour generer un jeton et son hash localement :

```bash
python -c "import secrets,hashlib; t=secrets.token_urlsafe(48); print('JETON:', t); print('HASH SHA-256:', hashlib.sha256(t.encode()).hexdigest())"
```

Lorsque la base est disponible, la réponse inclut `users.total` et `users.active_30d` (comptes ayant une connexion dans les 30 derniers jours). Les métriques SaaS `tenants` et `subscriptions` ne s'appliquent pas à cette station radio et ne sont donc pas envoyées. Les auditeurs Icecast ne sont pas inclus : le service de statistiques actuel substitue des valeurs par défaut lorsque le serveur est inaccessible.