


/**
 * Icecast Stats Real-time Widget
 * Fetches and displays live streaming statistics from Icecast server
 */

class IcecastStatsWidget {
    constructor(options = {}) {
        this.apiUrl = options.apiUrl || '/live/api/icecast-stats/';
        this.refreshInterval = options.refreshInterval || 10000; // 10 secondes
        this.onUpdate = options.onUpdate || null;
        this.onError = options.onError || null;
        
        this.stats = null;
        this.isRunning = false;
        this.intervalId = null;
    }
    
    /**
     * Démarre la mise à jour automatique des stats
     */
    start() {
        if (this.isRunning) return;
        
        this.isRunning = true;
        
        // Fetch immédiat
        this.fetchStats();
        
        // Puis périodiquement
        this.intervalId = setInterval(() => {
            this.fetchStats();
        }, this.refreshInterval);
    }
    
    /**
     * Arrête la mise à jour automatique
     */
    stop() {
        if (!this.isRunning) return;
        
        this.isRunning = false;
        
        if (this.intervalId) {
            clearInterval(this.intervalId);
            this.intervalId = null;
        }
    }
    
    /**
     * Récupère les statistiques depuis l'API
     */
    async fetchStats() {
        try {
            const response = await fetch(this.apiUrl, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            
            const data = await response.json();
            
            if (data.success) {
                this.stats = data;
                
                // Callback de mise à jour
                if (this.onUpdate && typeof this.onUpdate === 'function') {
                    this.onUpdate(this.stats);
                }
            } else {
                throw new Error('API returned success: false');
            }
            
        } catch (error) {
            console.error('Icecast Stats Error:', error);
            
            // Callback d'erreur
            if (this.onError && typeof this.onError === 'function') {
                this.onError(error);
            }
        }
    }
    
    /**
     * Obtient les stats actuelles
     */
    getStats() {
        return this.stats;
    }
    
    /**
     * Vérifie si le flux est en ligne
     */
    isOnline() {
        return this.stats?.stats?.is_online || false;
    }
    
    /**
     * Obtient le nombre d'auditeurs
     */
    getListeners() {
        return this.stats?.stats?.listeners || 0;
    }
    
    /**
     * Obtient le titre en cours
     */
    getCurrentSong() {
        return this.stats?.stats?.current_song || 'Information non disponible';
    }
}


/**
 * Met à jour le DOM avec les statistiques
 */
function updateStatsDisplay(stats) {
    const streamStats = stats.stats;
    const onAir = stats.on_air;
    
    // Statut en ligne/hors ligne
    const statusElement = document.getElementById('stream-status');
    if (statusElement) {
        if (streamStats.is_online) {
            statusElement.innerHTML = '<span class="badge badge-live pulse"><i class="bi bi-broadcast"></i> EN DIRECT</span>';
        } else {
            statusElement.innerHTML = '<span class="badge badge-offline"><i class="bi bi-x-circle"></i> Hors ligne</span>';
        }
    }
    
    // Nombre d'auditeurs
    const listenersElement = document.getElementById('listeners-count');
    if (listenersElement) {
        const count = streamStats.listeners;
        listenersElement.innerHTML = `
            <div class="stat-value">${count}</div>
            <div class="stat-label">
                <i class="bi bi-people-fill"></i> 
                Auditeur${count !== 1 ? 's' : ''} en ligne
            </div>
        `;
    }
    
    // Titre en cours
    const nowPlayingElement = document.getElementById('now-playing');
    if (nowPlayingElement) {
        if (streamStats.current_song && streamStats.current_song !== 'Information non disponible') {
            nowPlayingElement.innerHTML = `
                <div class="now-playing-icon"><i class="bi bi-music-note-beamed"></i></div>
                <div class="now-playing-info">
                    <div class="now-playing-label">En lecture</div>
                    <div class="now-playing-title">${escapeHtml(streamStats.current_song)}</div>
                </div>
            `;
        } else if (onAir.is_live && onAir.message) {
            nowPlayingElement.innerHTML = `
                <div class="now-playing-icon"><i class="bi bi-mic-fill"></i></div>
                <div class="now-playing-info">
                    <div class="now-playing-label">À l'antenne</div>
                    <div class="now-playing-title">${escapeHtml(onAir.message)}</div>
                </div>
            `;
        } else {
            nowPlayingElement.innerHTML = `
                <div class="now-playing-icon"><i class="bi bi-music-note"></i></div>
                <div class="now-playing-info">
                    <div class="now-playing-label">Information non disponible</div>
                </div>
            `;
        }
    }
    
    // Peak d'auditeurs
    const peakElement = document.getElementById('listener-peak');
    if (peakElement) {
        peakElement.textContent = streamStats.listener_peak || 0;
    }
    
    // Bitrate
    const bitrateElement = document.getElementById('stream-bitrate');
    if (bitrateElement) {
        bitrateElement.textContent = streamStats.bitrate ? `${streamStats.bitrate} kbps` : '-';
    }
}


/**
 * Gère les erreurs de connexion
 */
function handleStatsError(error) {
    console.error('Stats Error:', error);
    
    const statusElement = document.getElementById('stream-status');
    if (statusElement) {
        statusElement.innerHTML = '<span class="badge badge-offline"><i class="bi bi-exclamation-triangle"></i> Erreur de connexion</span>';
    }
}


/**
 * Échappe le HTML pour éviter les XSS
 */
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}


/**
 * Initialise le widget au chargement de la page
 */
document.addEventListener('DOMContentLoaded', function() {
    // Vérifier si on est sur la page live
    const statsContainer = document.getElementById('icecast-stats-widget');
    
    if (statsContainer) {
        // Créer et démarrer le widget
        const widget = new IcecastStatsWidget({
            apiUrl: '/live/api/icecast-stats/',
            refreshInterval: 10000, // 10 secondes
            onUpdate: updateStatsDisplay,
            onError: handleStatsError
        });
        
        widget.start();
        
        // Arrêter le widget quand on quitte la page
        window.addEventListener('beforeunload', () => {
            widget.stop();
        });
        
        // Exposer le widget globalement pour debug
        window.icecastWidget = widget;
    }
});