/**
 * Radio Player Widget — RadyoMabyalFM
 * Gestion flux live avec reconnexion automatique anti-stall
 */

document.addEventListener('DOMContentLoaded', function () {

    const audio   = document.getElementById('live-audio');
    const playBtn = document.getElementById('play-btn');
    const stopBtn = document.getElementById('stop-btn');

    if (!audio || !playBtn || !stopBtn) return;

    // ─── État interne ────────────────────────────────────────────────
    let isUserStopped   = false;
    let stallTimer      = null;
    let reconnectAttempts = 0;
    const MAX_RECONNECT   = 10;

    // ─── Récupération de l'URL du flux ───────────────────────────────
    function getStreamUrl() {
        const src = audio.querySelector('source')?.src || audio.dataset.streamUrl || '';
        return src.split('?')[0] + '?t=' + Date.now();
    }

    // ─── Lancement du flux ───────────────────────────────────────────
    function startStream() {
        isUserStopped = false;

        // ══ STICKY PLAYER : on lui délègue la lecture ════════════════
        // Il gère l'audio, la persistance inter-pages et la reconnexion.
        if (window.StickyPlayer) {
            const rawSrc = audio.querySelector('source')?.src
                        || audio.dataset.streamUrl
                        || window.RMFM_LIVE?.src
                        || '';

            window.StickyPlayer.load({
                src      : rawSrc,
                type     : 'live',
                title    : window.RMFM_LIVE?.title    || 'RadyoMabyalFM',
                subtitle : window.RMFM_LIVE?.subtitle || '99.5 FM · En Direct',
            });

            // Synchroniser l'UI de la page live avec le sticky
            setUIPlaying(true);
            animateVinyl(true);
            return;   // ← le sticky prend le relai, on s'arrête ici
        }
        // ══ Fallback si sticky-player.js absent (ne devrait pas arriver) ══
        audio.src = getStreamUrl();
        audio.preload = 'none';
        audio.load();
        audio.play()
            .then(() => {
                setUIPlaying(true);
                animateVinyl(true);
                reconnectAttempts = 0;
            })
            .catch(err => {
                console.error('Erreur lecture:', err);
                showPlayerError("Impossible de lire le flux. Vérifiez votre connexion.");
                setUIPlaying(false);
            });
    }

    // ─── Arrêt propre du flux ────────────────────────────────────────
    function stopStream() {
        isUserStopped = true;
        clearStallTimer();

        // ══ STICKY PLAYER : on lui demande de s'arrêter ═══════════════
        if (window.StickyPlayer) {
            window.StickyPlayer.hideBar();   // cache la barre + coupe l'audio
            setUIPlaying(false);
            animateVinyl(false);
            return;   // ← le sticky gère l'arrêt
        }
        // ══ Fallback ══════════════════════════════════════════════════
        audio.pause();
        audio.src = '';
        setUIPlaying(false);
        animateVinyl(false);
    }

    // ─── Reconnexion automatique (avec backoff exponentiel) ──────────
    // Gardée ici pour le fallback ; en pratique c'est sticky-player.js
    // qui gère la reconnexion quand il est actif.
    function reconnect() {
        if (isUserStopped) return;
        if (reconnectAttempts >= MAX_RECONNECT) {
            showPlayerError("Connexion perdue. Cliquez sur Écouter pour réessayer.");
            setUIPlaying(false);
            animateVinyl(false);
            return;
        }
        reconnectAttempts++;
        const delay = Math.min(1000 * reconnectAttempts, 10000);
        console.warn(`Reconnexion dans ${delay}ms (tentative ${reconnectAttempts}/${MAX_RECONNECT})`);
        setTimeout(startStream, delay);
    }

    // ─── Timer anti-stall ────────────────────────────────────────────
    function startStallTimer() {
        clearStallTimer();
        stallTimer = setTimeout(() => {
            if (!audio.paused && !isUserStopped) {
                console.warn('Stall détecté — tentative de reconnexion...');
                reconnect();
            }
        }, 8000);
    }

    function clearStallTimer() {
        if (stallTimer) clearTimeout(stallTimer);
        stallTimer = null;
    }

    // ─── Événements audio natifs (fallback uniquement) ───────────────
    audio.addEventListener('playing', () => {
        reconnectAttempts = 0;
        clearStallTimer();
        setUIPlaying(true);
    });

    audio.addEventListener('waiting', () => {
        if (!isUserStopped) startStallTimer();
    });

    audio.addEventListener('stalled', () => {
        if (!isUserStopped) {
            console.warn('Événement stalled détecté');
            setTimeout(() => {
                if (!audio.paused && !isUserStopped) reconnect();
            }, 3000);
        }
    });

    audio.addEventListener('error', () => {
        if (!isUserStopped) {
            showPlayerError("Erreur de connexion. Reconnexion en cours...");
            reconnect();
        }
    });

    audio.addEventListener('ended', () => {
        if (!isUserStopped) reconnect();
    });

    audio.addEventListener('timeupdate', () => {
        if (!audio.paused && !isUserStopped) clearStallTimer();
    });

    // ─── Boutons Play / Stop ─────────────────────────────────────────
    playBtn.addEventListener('click', startStream);
    stopBtn.addEventListener('click', stopStream);

    // ─── Synchronisation : si le sticky est déjà en lecture
    //     quand on arrive sur la page live → mettre l'UI à jour ───────
    // (ex: l'utilisateur avait cliqué depuis l'accueil)
    const spAudio = document.getElementById('sp-audio');
    if (spAudio && !spAudio.paused) {
        setUIPlaying(true);
        animateVinyl(true);
    }

    // ─── UI ───────────────────────────────────────────────────────────
    function setUIPlaying(isPlaying) {
        if (isPlaying) {
            playBtn.disabled = true;
            stopBtn.disabled = false;
            playBtn.innerHTML = '<i class="bi bi-pause-fill"></i> En écoute...';
        } else {
            playBtn.disabled = false;
            stopBtn.disabled = true;
            playBtn.innerHTML = '<i class="bi bi-play-fill"></i> Écouter';
        }
        updateNowPlaying(isPlaying);
    }

    function updateNowPlaying(isPlaying) {
        const nowPlaying = document.getElementById('now-playing');
        if (!nowPlaying) return;

        const icon  = nowPlaying.querySelector('.now-playing-icon i');
        const label = nowPlaying.querySelector('.now-playing-label');
        if (icon)  icon.className    = isPlaying ? 'bi bi-music-note-beamed' : 'bi bi-music-note';
        if (label) label.textContent = isPlaying ? 'En lecture' : 'Prêt à écouter';

        const statusEl = document.getElementById('stream-status');
        if (statusEl) {
            const isLive = window.onAirStatus?.is_live || false;
            statusEl.innerHTML = isLive
                ? '<span class="badge badge-live pulse"><i class="bi bi-broadcast"></i> EN DIRECT</span>'
                : '<span class="badge badge-offline"><i class="bi bi-x-circle"></i> Hors ligne</span>';
        }
    }

    function showPlayerError(message) {
        const container = document.getElementById('player-error');
        if (container) {
            container.textContent = message;
            container.style.display = 'block';
            setTimeout(() => { container.style.display = 'none'; }, 6000);
        } else {
            console.warn('Player error:', message);
        }
    }

    function animateVinyl(isPlaying) {
        const vinyl = document.getElementById('vinylPlayer');
        if (!vinyl) return;
        vinyl.classList.toggle('playing', isPlaying);
    }

    // ─── Stats & init ─────────────────────────────────────────────────
    const listenersEl = document.getElementById('listeners-count');
    if (listenersEl) {
        listenersEl.innerHTML = `
            <div class="stat-value">
                <i class="bi bi-broadcast" style="font-size:1.8rem;color:var(--primary-color,#FF4500)"></i>
            </div>
            <div class="stat-label">
                <i class="bi bi-music-note-list"></i> Diffusion via Zeno.fm
            </div>`;
    }

    const peakEl    = document.getElementById('listener-peak');
    const bitrateEl = document.getElementById('stream-bitrate');
    if (peakEl)    peakEl.textContent    = '—';
    if (bitrateEl) bitrateEl.textContent = '128 kbps';

    setUIPlaying(false);
});