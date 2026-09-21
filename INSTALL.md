# 🚀 Installation Rapide - RadyoMabyalFM

Guide d'installation étape par étape pour Windows avec XAMPP.

## ⚡ Installation en 5 Minutes

### Étape 1 : MySQL (XAMPP)

1. Démarrer **XAMPP Control Panel**
2. Cliquer sur **Start** pour MySQL
3. Cliquer sur **Admin** pour ouvrir phpMyAdmin
4. Créer la base de données :
   - Cliquer sur "Nouvelle base de données"
   - Nom : `radyomabyal_db`
   - Interclassement : `utf8mb4_unicode_ci`
   - Cliquer sur "Créer"

### Étape 2 : Python et Environnement Virtuel

```bash
# Ouvrir le terminal dans le dossier du projet
cd chemin\vers\radyomabyal

# Créer l'environnement virtuel
python -m venv venv

# Activer l'environnement virtuel
venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt
```

### Étape 3 : Configuration

```bash
# Copier le fichier d'environnement
copy .env.example .env

# Ouvrir .env et modifier :
# - SECRET_KEY (générer avec la commande ci-dessous)
# - Credentials MySQL si différents de root sans mot de passe
```

**Générer une SECRET_KEY** :
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### Étape 4 : Base de Données et Données Initiales

```bash
# Créer les tables
python manage.py migrate

# Charger les données de démonstration
python manage.py loaddata fixtures/initial_data.json

# Créer votre compte admin
python manage.py createsuperuser
# Username: admin
# Email: admin@radyomabyal.fm
# Password: (votre choix)

# Collecter les fichiers statiques
python manage.py collectstatic --noinput
```

### Étape 5 : Lancer le Serveur

```bash
python manage.py runserver
```

**C'est tout !** 🎉

- **Site web** : http://localhost:8000
- **Admin** : http://localhost:8000/admin

## 🔍 Vérification

### Tester que tout fonctionne :

1. ✅ Page d'accueil : http://localhost:8000
2. ✅ Admin : http://localhost:8000/admin (login avec votre superuser)
3. ✅ Émissions : http://localhost:8000/emissions/
4. ✅ Podcasts : http://localhost:8000/podcasts/
5. ✅ Direct : http://localhost:8000/direct/

## 🐛 Problèmes Courants

### MySQL ne démarre pas dans XAMPP
- Fermer Skype ou autre app utilisant le port 3306
- Redémarrer XAMPP en tant qu'administrateur

### Erreur "No module named 'MySQLdb'"
```bash
pip uninstall mysqlclient
pip install mysqlclient
```

Si ça ne marche pas, utiliser PyMySQL :
```bash
pip install pymysql
```
Puis ajouter dans `radyomabyal/__init__.py` :
```python
import pymysql
pymysql.install_as_MySQLdb()
```

### Erreur lors de migrate
- Vérifier que MySQL est démarré dans XAMPP
- Vérifier les credentials dans .env
- Vérifier que la base de données existe dans phpMyAdmin

## 📝 Prochaines Étapes

1. **Personnaliser la station** :
   - Admin > Configuration de la station
   - Modifier nom, logo, couleurs, liens sociaux

2. **Ajouter du contenu** :
   - Créer vos émissions
   - Ajouter des créneaux horaires
   - Upload des épisodes/podcasts

3. **Configurer Icecast** :
   - Installer Icecast server
   - Mettre à jour l'URL dans Admin > Configuration de la station

## 💡 Commandes Utiles

```bash
# Créer un nouveau superuser
python manage.py createsuperuser

# Réinitialiser la base de données
python manage.py flush

# Recharger les fixtures
python manage.py loaddata fixtures/initial_data.json

# Créer des migrations après modification des models
python manage.py makemigrations

# Appliquer les migrations
python manage.py migrate

# Shell Django interactif
python manage.py shell

# Voir les URLs du projet
python manage.py show_urls  # (nécessite django-extensions)
```

## 📧 Support

Besoin d'aide ? Consultez le fichier README.md pour plus de détails.

---

**Temps d'installation estimé** : 5-10 minutes  
**Difficulté** : Facile ⭐