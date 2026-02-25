/**
 * RadyoMabyalFM — live.js FINAL
 * ─────────────────────────────────────────────────────────────
 * Ce fichier ne gère AUCUN audio directement.
 * Toute la lecture est déléguée à sticky-player.js (window.StickyPlayer).
 * ─────────────────────────────────────────────────────────────
 */
document.addEventListener('DOMContentLoaded', function () {

    const playBtn   = document.getElementById('play-btn');
    const stopBtn   = document.getElementById('stop-btn');
    if (!playBtn || !stopBtn) return;   // pas sur la page live → rien à faire

    // ── URL du flux (depuis l'élément <audio> caché du template) ──────────
    const liveAudio = document.getElementById('live-audio');
    const streamSrc = liveAudio?.querySelector('source')?.src
                   || liveAudio?.dataset.streamUrl
                   || window.RMFM_LIVE?.src
                   || '';

    // ── Bouton "Écouter" ──────────────────────────────────────────────────
    playBtn.addEventListener('click', function () {
        if (!window.StickyPlayer) {
            console.warn('StickyPlayer non disponible');
            return;
        }
        // Si déjà en lecture → ne rien faire (le sticky gère le toggle via son propre bouton)
        if (window.StickyPlayer.isPlaying()) return;

        window.StickyPlayer.load({
            src      : streamSrc,
            type     : 'live',
            title    : window.RMFM_LIVE?.title    || 'RadyoMabyalFM',
            subtitle : window.RMFM_LIVE?.subtitle || '99.5 FM · En Direct',
        });
    });

    // ── Bouton "Arrêter" ──────────────────────────────────────────────────
    stopBtn.addEventListener('click', function () {
        window.StickyPlayer?.hideBar();
    });

    // ── Sync UI si le sticky jouait déjà en arrivant sur cette page ───────
    // (ex : l'utilisateur avait cliqué "Écouter en direct" depuis l'accueil)
    if (window.StickyPlayer?.isPlaying()) {
        playBtn.disabled  = true;
        stopBtn.disabled  = false;
        playBtn.innerHTML = '<i class="bi bi-pause-fill"></i> En écoute...';
        document.getElementById('vinylPlayer')?.classList.add('playing');

        const nowLabel = document.querySelector('#now-playing .now-playing-label');
        const nowIcon  = document.querySelector('#now-playing .now-playing-icon i');
        if (nowLabel) nowLabel.textContent = 'En lecture';
        if (nowIcon)  nowIcon.className    = 'bi bi-music-note-beamed';
    }

    // ── Stats statiques ───────────────────────────────────────────────────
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
});