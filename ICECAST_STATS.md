# 📡 Statistiques Icecast en Temps Réel

Guide complet pour utiliser les statistiques de streaming Icecast.

## 🎯 Fonctionnalités

Le système interroge automatiquement votre serveur Icecast et affiche :

### 📊 Statistiques en direct
- ✅ **Nombre d'auditeurs** en ligne en temps réel
- ✅ **Titre en cours** (si configuré avec metadata)
- ✅ **Statut du flux** (online/offline)
- ✅ **Bitrate** de la diffusion
- ✅ **Record d'auditeurs** (pic)

### 📍 Où voir les stats ?

1. **Page Live publique** (`/direct/`)
   - Widget avec nombre d'auditeurs
   - Titre en cours de lecture
   - Statut en temps réel

2. **Dashboard admin** (`/dashboard/`)
   - Widget compact sur la page d'accueil
   - Mise à jour auto toutes les 15 secondes

## ⚙️ Configuration

### Étape 1 : Serveur Icecast

Votre serveur Icecast doit être configuré avec :

```xml
<!-- /etc/icecast2/icecast.xml -->
<icecast>
    <hostname>votre-domaine.com</hostname>
    <listen-socket>
        <port>8000</port>
    </listen-socket>
    
    <!-- Activer les stats JSON -->
    <paths>
        <webroot>/usr/share/icecast2/web</webroot>
        <adminroot>/usr/share/icecast2/admin</adminroot>
    </paths>
</icecast>
```

### Étape 2 : URL dans Django

Aller dans **Dashboard > Configuration de la station** et renseigner :

```
URL du flux Icecast: http://votre-serveur.com:8000/stream
```

Le système va automatiquement :
- Extraire l'URL de base : `http://votre-serveur.com:8000`
- Interroger : `http://votre-serveur.com:8000/status-json.xsl`

### Étape 3 : Tester

```bash
# Vérifier que l'endpoint JSON est accessible
curl http://votre-serveur.com:8000/status-json.xsl
```

Vous devriez voir du JSON comme :
```json
{
  "icestats": {
    "source": {
      "listeners": 5,
      "title": "Bob Marley - No Woman No Cry",
      "bitrate": 128,
      ...
    }
  }
}
```

## 🔧 Architecture Technique

### Backend (Django)

**Service : `direct/icecast_service.py`**
- Classe `IcecastService` qui interroge Icecast
- Cache des stats pendant 10 secondes
- Parsing des données JSON
- Gestion des erreurs

**API : `GET /direct/api/icecast-stats/`**
```json
{
  "success": true,
  "stats": {
    "is_online": true,
    "listeners": 47,
    "current_song": "Bob Marley - No Woman No Cry",
    "bitrate": 128,
    "listener_peak": 85
  },
  "on_air": {
    "is_live": true,
    "message": "Matin Radyo"
  },
  "timestamp": 1708362000.123
}
```

### Frontend (JavaScript)

**Widget : `static/js/icecast-stats.js`**
- Classe `IcecastStatsWidget`
- Fetch automatique toutes les 10 secondes
- Mise à jour du DOM
- Gestion des erreurs de connexion

**Usage:**
```javascript
const widget = new IcecastStatsWidget({
    apiUrl: '/direct/api/icecast-stats/',
    refreshInterval: 10000,
    onUpdate: function(stats) {
        console.log('Stats:', stats);
    }
});

widget.start();
```

### Template Tags (Dashboard)

**Utilisation dans les templates:**
```django
{% load dashboard_extras %}

{# Widget complet #}
{% icecast_stats_widget %}

{# Nombre d'auditeurs seulement #}
{% get_icecast_listeners %}

{# Statut online/offline #}
{% is_stream_online %}
```

## 🎨 Personnalisation

### Changer la fréquence de refresh

**Page Live :**
```javascript
// static/js/icecast-stats.js, ligne 3
this.refreshInterval = options.refreshInterval || 5000; // 5 secondes
```

**Dashboard :**
```javascript
// dashboard/templates/dashboard/components/icecast_widget.html
setInterval(async function() { ... }, 10000); // 10 secondes
```

### Ajouter d'autres métriques

Modifier `direct/icecast_service.py` :

```python
def _parse_json_stats(self, data: Dict) -> Dict:
    return {
        # ... existant
        'uptime': stream_info.get('stream_start_iso8601'),
        'server_description': stream_info.get('server_description'),
        'audio_info': stream_info.get('audio_info'),
    }
```

Puis mettre à jour les templates pour afficher ces données.

## 📡 Métadonnées (Now Playing)

Pour afficher le titre en cours, votre source doit envoyer les metadata à Icecast.

### Avec Liquidsoap

```liquidsoap
# Envoyer les metadata
s = input.harbor("stream", port=8001)
s = insert_metadata(s)
output.icecast(
    %mp3,
    host="localhost",
    port=8000,
    password="hackme",
    mount="/stream",
    s
)
```

### Avec BUTT (Broadcast Using This Tool)

Dans les paramètres :
1. Cocher "Send Icecast metadata"
2. Le titre sera mis à jour automatiquement

### Manuellement (API Icecast)

```bash
curl -u admin:hackme "http://localhost:8000/admin/metadata?mount=/stream&mode=updinfo&song=Artist%20-%20Title"
```

## 🔒 Sécurité

### Accès public vs privé

Par défaut, `/status-json.xsl` est **public** sur Icecast.

Si vous voulez le protéger :

```xml
<!-- icecast.xml -->
<mount>
    <mount-name>/stream</mount-name>
    <authentication type="url">
        <option name="listener_add" value="http://votre-site.com/auth/icecast"/>
    </authentication>
</mount>
```

Puis dans `direct/icecast_service.py`, ajouter l'authentification :

```python
response = requests.get(
    stats_url,
    timeout=self.REQUEST_TIMEOUT,
    auth=('admin', 'votre_mot_de_passe'),  # Ajouter cette ligne
    headers={'User-Agent': 'RadyoMabyalFM/1.0'}
)
```

### Rate limiting

Le cache Django limite déjà les requêtes (1 requête toutes les 10 sec max).

Pour limiter côté Icecast, configurer dans `icecast.xml` :

```xml
<limits>
    <clients>100</clients>
    <sources>2</sources>
    <burst-size>65535</burst-size>
</limits>
```

## 🐛 Dépannage

### "Information non disponible"

**Causes possibles :**
1. Serveur Icecast inaccessible
2. URL mal configurée
3. Mountpoint incorrect
4. Firewall bloque le port

**Solution :**
```bash
# Tester la connexion
curl http://votre-serveur:8000/status-json.xsl

# Vérifier les logs Django
python manage.py shell
>>> from applications.direct.icecast_service import icecast_service
>>> stats = icecast_service.fetch_stats()
>>> print(stats)
```

### Nombre d'auditeurs à 0

**Causes :**
1. Personne n'écoute réellement 😅
2. Mauvais mountpoint configuré
3. Stats Icecast désactivées

**Vérification :**
```bash
# Voir tous les mountpoints
curl http://votre-serveur:8000/status-json.xsl | jq '.icestats.source'
```

### Widget ne se met pas à jour

**Vérification console navigateur :**
```javascript
// F12 > Console
console.log(window.icecastWidget);
window.icecastWidget.fetchStats(); // Test manuel
```

**Vérifier l'API :**
```bash
curl http://localhost:8000/direct/api/icecast-stats/
```

### CORS errors

Si Icecast est sur un domaine différent, ajouter dans `icecast.xml` :

```xml
<http-headers>
    <header name="Access-Control-Allow-Origin" value="*"/>
</http-headers>
```

## 🚀 Fonctionnalités Avancées

### Graphiques d'historique

Sauvegarder les stats dans la DB :

```python
# direct/models.py
class ListenerHistory(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)
    listeners = models.IntegerField()
    
# Cron job ou Celery task
from applications.direct.models import ListenerHistory
from applications.direct.icecast_service import icecast_service

def save_listener_stats():
    stats = icecast_service.fetch_stats()
    ListenerHistory.objects.create(
        listeners=stats.get('listeners', 0)
    )
```

Puis afficher avec Chart.js.

### Notifications

Envoyer une notification quand X auditeurs :

```python
from django.core.mail import send_mail

stats = icecast_service.fetch_stats()
if stats['listeners'] > 100:
    send_mail(
        'Record d\'auditeurs!',
        f'Votre station a {stats["listeners"]} auditeurs!',
        'noreply@radyomabyal.fm',
        ['admin@radyomabyal.fm'],
    )
```

### WebSocket (temps réel sans polling)

Remplacer le polling JavaScript par WebSocket :

1. Installer Django Channels
2. Consumer WebSocket qui pousse les stats
3. Frontend se connecte au WebSocket

## 📈 Performance

### Cache

Actuellement : cache pendant 10 secondes

Ajuster dans `direct/icecast_service.py` :

```python
CACHE_TIMEOUT = 30  # 30 secondes au lieu de 10
```

### CDN

Mettre `static/js/icecast-stats.js` sur un CDN pour améliorer la vitesse.

## ✅ Checklist de Production

- [ ] Serveur Icecast configuré et accessible
- [ ] URL Icecast dans Django configurée
- [ ] Test de l'endpoint `/direct/api/icecast-stats/`
- [ ] Métadonnées configurées (Now Playing)
- [ ] Cache activé (Redis ou Memcached recommandé)
- [ ] HTTPS configuré (Icecast + Django)
- [ ] Monitoring du serveur Icecast
- [ ] Backup de la configuration Icecast

---

**Niveau atteint** : Radio Pro 🎙️✨

**Version** : 1.0.0  
**Date** : Février 2025