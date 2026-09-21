# ✅ Liste de vérification de mise en service - Tableau de bord client

Liste de vérification pour activer le tableau de bord personnalisé.

## 📋 Avant de Commencer

- [ ] Sauvegarde de `radyomabyal/settings.py`
- [ ] Sauvegarde de `radyomabyal/urls.py`
- [ ] Sauvegarde de la base de données MySQL

## 🔧 Étape 1 : Modifications Code (5 min)

### settings.py
- [ ] Ajouter `'dashboard.apps.DashboardConfig',` dans `INSTALLED_APPS`
- [ ] Ajouter `'dashboard.middleware.RestrictAdminMiddleware',` dans `MIDDLEWARE`
- [ ] Ajouter les 3 lignes `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL` à la fin

### urls.py
- [ ] Ajouter `path('dashboard/', include('dashboard.urls')),` dans `urlpatterns`

**Voir le fichier `MODIFICATIONS_REQUIRED.md` pour les détails exacts.**

## 🗄️ Étape 2 : Base de Données (2 min)

```bash
cd chemin/vers/radyomabyal
venv\Scripts\activate  # Windows
# ou: source venv/bin/activate  # Linux/Mac

python manage.py makemigrations dashboard
python manage.py migrate
```

- [ ] Migrations créées sans erreur
- [ ] Migrations appliquées sans erreur

## 👤 Étape 3 : Utilisateur Dashboard (2 min)

### Option A : Charger l'utilisateur démo

```bash
python manage.py loaddata fixtures/dashboard_user.json
```

**Identifiants créés** :
- Username: `station_manager`
- Password: `radio2025`

- [ ] Fixture chargée avec succès

### Option B : Créer manuellement via shell

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
from dashboard.models import UserProfile

user = User.objects.create_user(
    username='client_radio',
    email='client@radyomabyal.fm',
    password='MotDePasseSecurise123!',
    first_name='Client',
    last_name='Radio'
)

profile = user.profile
profile.role = 'station_manager'
profile.save()

print(f"✅ Utilisateur créé: {user.username}")
exit()
```

- [ ] Utilisateur créé avec succès

## 🧪 Étape 4 : Tests (5 min)

### Test 1 : Protection /admin

1. Ouvrir un navigateur en **mode privé/incognito**
2. Aller sur `http://localhost:8000/admin/`
3. **Résultat attendu** : Redirection vers `/dashboard/login/`

- [ ] Test réussi : /admin protégé

### Test 2 : Login Dashboard

1. Aller sur `http://localhost:8000/dashboard/login/`
2. Se connecter avec :
   - Username: `station_manager` (ou votre username)
   - Password: `radio2025` (ou votre password)
3. **Résultat attendu** : Accès au dashboard avec statistiques

- [ ] Test réussi : Login dashboard fonctionne

### Test 3 : Navigation Dashboard

Tester chaque section :
- [ ] 📊 Tableau de bord (statistiques visibles)
- [ ] ⚙️ Configuration station (formulaire chargé)
- [ ] 🎙️ Émissions (liste visible)
- [ ] 📅 Programmation (grille visible)
- [ ] 🎧 Épisodes (liste visible)
- [ ] 🏷️ Tags (liste visible)
- [ ] 📧 Messages (liste visible)
- [ ] 📡 Statut Antenne (formulaire chargé)

### Test 4 : CRUD Émission

- [ ] Créer une émission test
- [ ] Modifier l'émission
- [ ] L'émission apparaît sur le site public
- [ ] Supprimer l'émission test

### Test 5 : Upload Fichier

- [ ] Upload d'une image de couverture (émission)
- [ ] Upload d'un fichier audio MP3 (épisode)
- [ ] Les fichiers sont accessibles

### Test 6 : Accès Superuser

1. Se déconnecter
2. Se connecter sur `/dashboard/login/` avec votre compte **superuser**
3. Aller sur `http://localhost:8000/admin/`
4. **Résultat attendu** : Accès normal à Django admin

- [ ] Test réussi : Superuser accède à /admin

## 🔒 Étape 5 : Sécurité (CRITIQUE)

### Changer le Mot de Passe Par Défaut

**SI vous avez utilisé l'Option A (fixture)** :

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
user = User.objects.get(username='station_manager')
user.set_password('NOUVEAU_MOT_DE_PASSE_TRES_SECURISE')
user.save()
print("✅ Mot de passe changé!")
exit()
```

- [ ] **OBLIGATOIRE** : Mot de passe par défaut changé

### Donner les Identifiants au Client

Créer un document sécurisé avec :
```
URL Dashboard : http://votre-site.com/dashboard/login/
Nom d'utilisateur : station_manager
Mot de passe : [le nouveau mot de passe sécurisé]
```

- [ ] Identifiants communiqués au client de manière sécurisée
- [ ] Client a confirmé la réception

## 📚 Étape 6 : Documentation Client

Fournir au client :
- [ ] `GUIDE_UTILISATEUR.md` (guide simple en français)
- [ ] URL du dashboard : `http://votre-site.com/dashboard/login/`
- [ ] Contact support technique

## 🎨 Étape 7 : Personnalisation (Optionnel)

Via **Dashboard > Configuration** :
- [ ] Logo de la station uploadé
- [ ] Couleurs personnalisées (primaire, secondaire, accent)
- [ ] Liens réseaux sociaux configurés
- [ ] Informations de contact remplies
- [ ] URL Icecast configurée

## 🚀 Étape 8 : Formation Client (30 min)

Expliquer au client :
- [ ] Comment se connecter
- [ ] Comment créer une émission
- [ ] Comment ajouter un épisode/podcast
- [ ] Comment mettre à jour le statut ON AIR
- [ ] Comment consulter les messages
- [ ] Comment modifier la configuration

**Outil** : Utiliser `GUIDE_UTILISATEUR.md`

## 📊 Monitoring (Après Mise en Service)

### Première Semaine

- [ ] Vérifier que le client se connecte régulièrement
- [ ] Vérifier qu'il crée du contenu (émissions, épisodes)
- [ ] Répondre aux questions
- [ ] Ajuster si besoin

### Logs d'Activité

Accessible via **Django Admin > Logs dashboard** (superuser uniquement)

- [ ] Vérifier l'activité du client
- [ ] S'assurer qu'il n'y a pas d'erreurs

## ⚠️ Problèmes Courants et Solutions

### "TemplateDoesNotExist"
**Cause** : Template manquant  
**Solution** : Relancer `python generate_dashboard_templates.py`

### "ImportError: No module named 'dashboard'"
**Cause** : App pas dans INSTALLED_APPS  
**Solution** : Vérifier settings.py

### "Permission denied" sur dashboard
**Cause** : Utilisateur n'a pas de profil  
**Solution** : Créer le profil via shell (voir Étape 3)

### Client oublie son mot de passe
**Solution** : Réinitialiser via shell :
```python
from django.contrib.auth.models import User
user = User.objects.get(username='station_manager')
user.set_password('nouveau_mdp')
user.save()
```

## 📞 Support

**Technique** :
- Email : admin@radyomabyal.fm
- Documentation : `DASHBOARD_SETUP.md`

**Client** :
- Email : support@radyomabyal.fm
- Guide : `GUIDE_UTILISATEUR.md`

---

## ✅ Validation Finale

**Le dashboard est prêt quand** :

1. ✅ Toutes les modifications code sont appliquées
2. ✅ Les migrations sont exécutées
3. ✅ Un utilisateur dashboard existe
4. ✅ Tous les tests passent
5. ✅ Le mot de passe par défaut est changé
6. ✅ Le client a reçu ses identifiants
7. ✅ Le client a été formé
8. ✅ La documentation est fournie

**Temps total estimé** : 30-45 minutes

---

**Date** : Février 2025  
**Version** : 1.0.0  
**Statut** : Production Ready ✅