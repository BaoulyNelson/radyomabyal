"""
Service pour interroger l'API Icecast et récupérer les statistiques en temps réel
"""
import requests
import logging
from typing import Dict, Optional
from django.core.cache import cache
from core.models import StationSettings

logger = logging.getLogger(__name__)


class IcecastService:
    """Service pour interagir avec le serveur Icecast"""
    
    CACHE_KEY = 'icecast_stats'
    CACHE_TIMEOUT = 10  # Cache pendant 10 secondes
    REQUEST_TIMEOUT = 5  # Timeout pour les requêtes HTTP
    
    def __init__(self):
        self.station_settings = StationSettings.get_settings()
        self.stream_url = self.station_settings.icecast_stream_url if self.station_settings else None
    
    def get_base_url(self) -> Optional[str]:
        """Extrait l'URL de base du serveur Icecast"""
        if not self.stream_url:
            return None
        
        # Extraire l'URL de base (sans le mountpoint)
        # Ex: http://example.com:8000/stream -> http://example.com:8000
        try:
            parts = self.stream_url.rsplit('/', 1)
            return parts[0] if len(parts) > 1 else self.stream_url
        except Exception as e:
            logger.error(f"Error parsing Icecast URL: {e}")
            return None
    
    def get_mountpoint(self) -> Optional[str]:
        """Extrait le nom du mountpoint"""
        if not self.stream_url:
            return None
        
        try:
            # Ex: http://example.com:8000/stream -> /stream
            parts = self.stream_url.rsplit('/', 1)
            return f"/{parts[1]}" if len(parts) > 1 else '/stream'
        except Exception as e:
            logger.error(f"Error extracting mountpoint: {e}")
            return '/stream'
    
    def fetch_stats(self) -> Optional[Dict]:
        """
        Récupère les statistiques depuis Icecast
        
        Returns:
            dict: Statistiques du flux ou None si erreur
        """
        # Vérifier le cache d'abord
        cached_stats = cache.get(self.CACHE_KEY)
        if cached_stats:
            return cached_stats
        
        base_url = self.get_base_url()
        if not base_url:
            logger.warning("No Icecast URL configured")
            return self._get_default_stats()
        
        # Essayer le endpoint JSON moderne
        stats_url = f"{base_url}/status-json.xsl"
        
        try:
            response = requests.get(
                stats_url,
                timeout=self.REQUEST_TIMEOUT,
                headers={'User-Agent': 'RadyoMabyalFM/1.0'}
            )
            
            if response.status_code == 200:
                data = response.json()
                stats = self._parse_json_stats(data)
                
                # Mettre en cache
                cache.set(self.CACHE_KEY, stats, self.CACHE_TIMEOUT)
                return stats
            else:
                logger.warning(f"Icecast returned status {response.status_code}")
                return self._get_default_stats()
                
        except requests.RequestException as e:
            logger.error(f"Error fetching Icecast stats: {e}")
            return self._get_default_stats()
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return self._get_default_stats()
    
    def _parse_json_stats(self, data: Dict) -> Dict:
        """
        Parse les données JSON de Icecast
        
        Args:
            data: Données brutes de l'API Icecast
            
        Returns:
            dict: Statistiques formatées
        """
        try:
            # Structure Icecast : { "icestats": { "source": [...] } }
            icestats = data.get('icestats', {})
            sources = icestats.get('source', [])
            
            # Si 'source' n'est pas une liste, le convertir
            if not isinstance(sources, list):
                sources = [sources]
            
            mountpoint = self.get_mountpoint()
            
            # Trouver notre mountpoint
            stream_info = None
            for source in sources:
                if source.get('listenurl', '').endswith(mountpoint):
                    stream_info = source
                    break
            
            # Si pas trouvé, prendre le premier
            if not stream_info and sources:
                stream_info = sources[0]
            
            if stream_info:
                return {
                    'is_online': True,
                    'listeners': stream_info.get('listeners', 0),
                    'listener_peak': stream_info.get('listener_peak', 0),
                    'current_song': stream_info.get('title', 'Aucune information'),
                    'bitrate': stream_info.get('bitrate', 0),
                    'server_type': stream_info.get('server_type', 'audio/mpeg'),
                    'stream_start': stream_info.get('stream_start', None),
                    'genre': stream_info.get('genre', ''),
                    'server_name': icestats.get('server_id', 'Icecast'),
                }
            else:
                return self._get_default_stats()
                
        except Exception as e:
            logger.error(f"Error parsing Icecast JSON: {e}")
            return self._get_default_stats()
    
    def _get_default_stats(self) -> Dict:
        """Retourne des statistiques par défaut quand le serveur est inaccessible"""
        return {
            'is_online': False,
            'listeners': 0,
            'listener_peak': 0,
            'current_song': 'Information non disponible',
            'bitrate': 0,
            'server_type': 'audio/mpeg',
            'stream_start': None,
            'genre': '',
            'server_name': 'Icecast',
            'error': 'Impossible de contacter le serveur de streaming'
        }
    
    def get_listener_count(self) -> int:
        """Raccourci pour obtenir uniquement le nombre d'auditeurs"""
        stats = self.fetch_stats()
        return stats.get('listeners', 0) if stats else 0
    
    def is_stream_online(self) -> bool:
        """Vérifie si le flux est en ligne"""
        stats = self.fetch_stats()
        return stats.get('is_online', False) if stats else False
    
    def clear_cache(self):
        """Vide le cache des statistiques"""
        cache.delete(self.CACHE_KEY)


# Instance globale
icecast_service = None
