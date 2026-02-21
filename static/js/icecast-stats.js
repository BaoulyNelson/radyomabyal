/**
 * Radio Player Widget — Zeno.fm
 * Adapté pour Zeno.fm (pas d'API stats disponible)
 * Le statut EN DIRECT / HORS LIGNE est géré par Django (OnAirStatus)
 */

document.addEventListener('DOMContentLoaded', function () {

    const audio   = document.getElementById('live-audio');
    const playBtn = document.getElementById('play-btn');
    const stopBtn = document.getElementById('stop-btn');

    if (!audio || !playBtn || !stopBtn) return;

    // ---------------------------------------------------------------
    // Lecture / Arrêt
    // ---------------------------------------------------------------
    playBtn.addEventListener('click', function () {
        // Zeno.fm = flux live → on recharge la source à chaque play
        // pour éviter de reprendre depuis un buffer périmé
        const src = audio.querySelector('source')?.src;
        if (src) {
            audio.src = src;
            audio.load();
        }

        audio.play()
            .then(() => {
                playBtn.disabled = true;
                stopBtn.disabled = false;
                playBtn.innerHTML = '<i class="bi bi-pause-fill"></i> En écoute...';
                updateNowPlaying(true);
                
                // Animer le vinyle
                animateVinyl(true);
            })
            .catch(err => {
                console.error('Erreur lecture:', err);
                showPlayerError("Impossible de lire le flux. Vérifiez votre connexion.");
            });
    });

    stopBtn.addEventListener('click', function () {
        audio.pause();
        audio.src = '';          // libère la connexion réseau
        playBtn.disabled = false;
        stopBtn.disabled = true;
        playBtn.innerHTML = '<i class="bi bi-play-fill"></i> Écouter';
        updateNowPlaying(false);
        
        // Arrêter l'animation vinyl
        animateVinyl(false);
    });

    audio.addEventListener('error', function () {
        playBtn.disabled = false;
        stopBtn.disabled = true;
        playBtn.innerHTML = '<i class="bi bi-play-fill"></i> Écouter';
        showPlayerError("Erreur de connexion au flux. Veuillez réessayer.");
        
        // Arrêter l'animation vinyl
        animateVinyl(false);
    });

    // Reprise automatique si la connexion est coupée brièvement
    audio.addEventListener('stalled', function () {
        if (!audio.paused) {
            setTimeout(() => {
                if (!audio.paused) audio.load();
            }, 3000);
        }
    });

    // ---------------------------------------------------------------
    // Mise à jour du widget "En ce moment"
    // ---------------------------------------------------------------
    function updateNowPlaying(isPlaying) {
        const nowPlaying = document.getElementById('now-playing');
        if (!nowPlaying) return;

        // Le titre vient de Django (on_air_status), pas d'Icecast
        // On met juste à jour l'icône selon l'état de lecture
        const icon    = nowPlaying.querySelector('.now-playing-icon i');
        const label   = nowPlaying.querySelector('.now-playing-label');

        if (icon)  icon.className  = isPlaying ? 'bi bi-music-note-beamed' : 'bi bi-music-note';
        if (label) label.textContent = isPlaying ? 'En lecture' : 'Prêt à écouter';

        // Mise à jour du statut EN DIRECT basé sur Django
        const statusElement = document.getElementById('stream-status');
        if (statusElement) {
            // onAirStatus injecté depuis le template Django
            const isLive = window.onAirStatus?.is_live || false;

            if (isLive) {
                statusElement.innerHTML = '<span class="badge badge-live pulse"><i class="bi bi-broadcast"></i> EN DIRECT</span>';
            } else {
                statusElement.innerHTML = '<span class="badge badge-offline"><i class="bi bi-x-circle"></i> Hors ligne</span>';
            }
        }
    }

    // ---------------------------------------------------------------
    // Affichage d'erreur discrète (remplace l'alert() natif)
    // ---------------------------------------------------------------
    function showPlayerError(message) {
        const container = document.getElementById('player-error');
        if (container) {
            container.textContent = message;
            container.style.display = 'block';
            setTimeout(() => { container.style.display = 'none'; }, 5000);
        } else {
            // Fallback si le div n'existe pas dans le template
            console.warn('Player error:', message);
        }
    }

    // ---------------------------------------------------------------
    // Widgets de stats - Adaptés pour Zeno.fm
    // ---------------------------------------------------------------
    const listenersEl = document.getElementById('listeners-count');
    if (listenersEl) {
        listenersEl.innerHTML = `
            <div class="stat-value"><i class="bi bi-broadcast" style="font-size:1.8rem; color:var(--primary-color, #FF4500)"></i></div>
            <div class="stat-label"><i class="bi bi-music-note-list"></i> Diffusion via Zeno.fm</div>
        `;
    }

    // Affichage des métadonnées statiques
    const peakEl    = document.getElementById('listener-peak');
    const bitrateEl = document.getElementById('stream-bitrate');
    if (peakEl)    peakEl.textContent    = '—';
    if (bitrateEl) bitrateEl.textContent = '128 kbps';  // valeur standard Zeno.fm

    // Mise à jour initiale du widget "En ce moment"
    updateNowPlaying(false);
    
    // ---------------------------------------------------------------
    // Animation du Vinyle Player
    // ---------------------------------------------------------------
    function animateVinyl(isPlaying) {
        const vinylPlayer = document.getElementById('vinylPlayer');
        
        if (!vinylPlayer) return;
        
        if (isPlaying) {
            vinylPlayer.classList.add('playing');
        } else {
            vinylPlayer.classList.remove('playing');
        }
    }
});