cd /mnt/user-data/outputs/radyomabyal && cat > QUICKSTART.md << 'EOF'
# ⚡ Démarrage Ultra-Rapide

Pour ceux qui veulent lancer le projet en **2 minutes**.

## Prérequis Installés

- ✅ Python 3.8+
- ✅ XAMPP avec MySQL démarré
- ✅ Base de données `radyomabyal_db` créée dans phpMyAdmin

## Commandes à Exécuter

```bash
# 1. Aller dans le dossier
cd chemin\vers\radyomabyal

# 2. Environnement virtuel
python -m venv venv
venv\Scripts\activate

# 3. Installer
pip install -r requirements.txt

# 4. Configurer
copy .env.example .env
# Modifier SECRET_KEY dans .env (générer avec la commande ci-dessous)
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# 5. Base de données
python manage.py migrate
python manage.py loaddata fixtures/initial_data.json
python manage.py createsuperuser
# Username: admin, Email: admin@radyomabyal.fm, Password: (votre choix)

# 6. Lancer
python manage.py runserver
```

## URLs

- 🏠 **Site** : http://localhost:8000
- 🔧 **Admin** : http://localhost:8000/admin

## Prochaine Étape

Personnaliser dans l'admin :
1. Configuration de la station (logo, couleurs, liens)
2. Créer vos émissions
3. Ajouter des épisodes

**Temps estimé** : 2-5 minutes ⏱️

---

Pour plus de détails, voir **INSTALL.md** ou **README.md**.
