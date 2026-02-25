/**
 * RadyoMabyalFM — Sticky Player
 * ─────────────────────────────────────────────────────────────
 * Gère :
 *   • Live stream (Icecast / Zeno.fm)
 *   • Podcasts / épisodes (fichiers MP3)
 *   • Persistance inter-pages via localStorage
 *   • Reconnexion automatique (anti-stall)
 *   • Volume mémorisé
 * ─────────────────────────────────────────────────────────────
 */
(function () {
  'use strict';

  // ── Constantes ────────────────────────────────────────────────────────────
  const LS_KEY      = 'rmfm_player';          // clé localStorage
  const STALL_DELAY = 8000;                    // ms avant reconnexion live
  const MAX_RETRY   = 10;

  // ── Éléments DOM ──────────────────────────────────────────────────────────
  const bar         = document.getElementById('sticky-player');
  if (!bar) return;                            // sécurité si barre absente

  const audio       = document.getElementById('sp-audio');
  const btnPlay     = document.getElementById('sp-play');
  const btnMute     = document.getElementById('sp-mute');
  const volSlider   = document.getElementById('sp-volume');
  const progress    = document.getElementById('sp-progress');
  const progressBar = document.getElementById('sp-progress-bar');
  const timeEl      = document.getElementById('sp-time');
  const titleEl     = document.getElementById('sp-title');
  const subtitleEl  = document.getElementById('sp-subtitle');
  const liveTag     = document.getElementById('sp-live-tag');
  const coverEl     = document.getElementById('sp-cover');
  const waveEl      = document.getElementById('sp-wave');
  const loadingEl   = document.getElementById('sp-loading');

  // ── État interne ──────────────────────────────────────────────────────────
  let state = {
    src      : '',
    type     : 'live',        // 'live' | 'podcast'
    title    : '',
    subtitle : '',
    cover    : '',
    playing  : false,
    volume   : 0.8,
    position : 0,             // secondes (podcast uniquement)
  };

  let isUserStopped  = false;
  let stallTimer     = null;
  let retryCount     = 0;

  // ── Persistance ───────────────────────────────────────────────────────────
  function saveState() {
    const toSave = { ...state, playing: state.playing };
    localStorage.setItem(LS_KEY, JSON.stringify(toSave));
  }

  function loadState() {
    try {
      const raw = localStorage.getItem(LS_KEY);
      if (raw) state = { ...state, ...JSON.parse(raw) };
    } catch (_) {}
  }

  // ── Afficher / cacher la barre ────────────────────────────────────────────
  function showBar() {
    bar.classList.remove('sp-hidden');
    document.body.style.paddingBottom = bar.offsetHeight + 'px';
  }

  function hideBar() {
    bar.classList.add('sp-hidden');
    document.body.style.paddingBottom = '';
    isUserStopped = true;
    audio.pause();
    audio.src = '';
    state.playing = false;
    saveState();
  }

  // ── Charger un flux ou un épisode ─────────────────────────────────────────
  /**
   * @param {Object} opts
   *   src      : URL audio
   *   type     : 'live' | 'podcast'
   *   title    : titre affiché
   *   subtitle : sous-titre / émission
   *   cover    : URL image (optionnel)
   *   position : secondes de départ (podcast)
   */
  function load(opts) {
    Object.assign(state, opts);
    isUserStopped = false;
    retryCount    = 0;

    updateUI();
    showBar();
    startAudio();
    saveState();
  }

  // ── Lancement audio ───────────────────────────────────────────────────────
  function startAudio() {
    // Anti-cache pour le live
    const src = state.type === 'live'
      ? state.src.split('?')[0] + '?t=' + Date.now()
      : state.src;

    audio.src    = src;
    audio.volume = state.volume;
    audio.preload = state.type === 'podcast' ? 'metadata' : 'none';
    audio.load();

    if (state.type === 'podcast' && state.position > 0) {
      audio.addEventListener('loadedmetadata', function onMeta() {
        audio.currentTime = state.position;
        audio.removeEventListener('loadedmetadata', onMeta);
      });
    }

    audio.play()
      .then(() => {
        state.playing = true;
        saveState();
      })
      .catch(err => {
        console.warn('Autoplay bloqué :', err);
        state.playing = false;
        setPlayIcon(false);
      });
  }

  // ── Reconnexion automatique (live uniquement) ─────────────────────────────
  function reconnect() {
    if (isUserStopped || state.type !== 'live') return;
    if (retryCount >= MAX_RETRY) {
      setStatus('error');
      return;
    }
    retryCount++;
    const delay = Math.min(1000 * retryCount, 10000);
    setTimeout(startAudio, delay);
  }

  function startStallTimer() {
    clearStallTimer();
    if (state.type !== 'live') return;
    stallTimer = setTimeout(() => {
      if (!audio.paused && !isUserStopped) reconnect();
    }, STALL_DELAY);
  }

  function clearStallTimer() {
    if (stallTimer) clearTimeout(stallTimer);
    stallTimer = null;
  }

  // ── Événements audio ──────────────────────────────────────────────────────
  audio.addEventListener('playing', () => {
    retryCount = 0;
    clearStallTimer();
    state.playing = true;
    setPlayIcon(true);
    setStatus('playing');
    saveState();
  });

  audio.addEventListener('pause', () => {
    state.playing = false;
    setPlayIcon(false);
    setStatus('paused');
    saveState();
  });

  audio.addEventListener('waiting', () => {
    setStatus('loading');
    startStallTimer();
  });

  audio.addEventListener('stalled', () => {
    if (!isUserStopped) reconnect();
  });

  audio.addEventListener('error', () => {
    if (!isUserStopped) reconnect();
    setStatus('error');
  });

  audio.addEventListener('ended', () => {
    if (state.type === 'live' && !isUserStopped) reconnect();
    else { state.playing = false; setPlayIcon(false); }
  });

  audio.addEventListener('timeupdate', () => {
    if (!audio.paused) {
      clearStallTimer();
      state.position = audio.currentTime;

      // Barre de progression (podcast)
      if (state.type === 'podcast' && audio.duration) {
        const pct = (audio.currentTime / audio.duration) * 100;
        if (progressBar) progressBar.style.width = pct + '%';
        if (timeEl) timeEl.textContent = formatTime(audio.currentTime)
          + ' / ' + formatTime(audio.duration);
      }
      saveState();
    }
  });

  audio.addEventListener('volumechange', () => {
    state.volume = audio.volume;
    if (volSlider) volSlider.value = audio.volume;
    if (btnMute) {
      btnMute.querySelector('i').className = audio.muted || audio.volume === 0
        ? 'bi bi-volume-mute-fill'
        : audio.volume < 0.5 ? 'bi bi-volume-down-fill' : 'bi bi-volume-up-fill';
    }
    saveState();
  });

  // ── Bouton Play / Pause ───────────────────────────────────────────────────
  btnPlay?.addEventListener('click', () => {
    if (audio.paused || audio.src === '') {
      isUserStopped = false;
      startAudio();
    } else {
      isUserStopped = state.type === 'live'; // pause définitive en live
      audio.pause();
      if (state.type === 'live') audio.src = '';
    }
  });

  // ── Volume ────────────────────────────────────────────────────────────────
  volSlider?.addEventListener('input', () => {
    audio.volume = parseFloat(volSlider.value);
    audio.muted  = false;
  });

  btnMute?.addEventListener('click', () => {
    audio.muted = !audio.muted;
  });

  // ── Seekbar (podcast) ─────────────────────────────────────────────────────
  progress?.addEventListener('click', (e) => {
    if (!audio.duration) return;
    const rect = progress.getBoundingClientRect();
    const pct  = (e.clientX - rect.left) / rect.width;
    audio.currentTime = pct * audio.duration;
  });

  // ── Fermeture ─────────────────────────────────────────────────────────────
  document.getElementById('sp-close')?.addEventListener('click', hideBar);

  // ── Boutons "Écouter" sur la page live ───────────────────────────────────
  // Tout élément avec data-sp-src déclenchera le player
  document.addEventListener('click', (e) => {
    const trigger = e.target.closest('[data-sp-src]');
    if (!trigger) return;
    e.preventDefault();

    load({
      src      : trigger.dataset.spSrc,
      type     : trigger.dataset.spType     || 'live',
      title    : trigger.dataset.spTitle    || 'RadyoMabyalFM',
      subtitle : trigger.dataset.spSubtitle || '99.5 FM',
      cover    : trigger.dataset.spCover    || '',
      position : parseFloat(trigger.dataset.spPosition || 0),
    });
  });

  // ── Helpers UI ────────────────────────────────────────────────────────────
  function setPlayIcon(playing) {
    if (!btnPlay) return;
    const i = btnPlay.querySelector('i');
    if (i) i.className = playing ? 'bi bi-pause-fill' : 'bi bi-play-fill';
    btnPlay.setAttribute('aria-label', playing ? 'Pause' : 'Lecture');
  }

  function setStatus(s) {
    if (!bar) return;
    bar.dataset.status = s;
    if (loadingEl) loadingEl.style.display = s === 'loading' ? 'block' : 'none';
    if (waveEl)    waveEl.style.display    = s === 'playing'  ? 'flex'  : 'none';
  }

  function updateUI() {
    if (titleEl)    titleEl.textContent    = state.title    || 'RadyoMabyalFM';
    if (subtitleEl) subtitleEl.textContent = state.subtitle || '99.5 FM';
    if (liveTag)    liveTag.style.display  = state.type === 'live' ? 'inline-flex' : 'none';
    if (progress)   progress.style.display = state.type === 'podcast' ? 'block' : 'none';
    if (timeEl)     timeEl.style.display   = state.type === 'podcast' ? 'block' : 'none';

    if (coverEl) {
      if (state.cover) {
        coverEl.style.backgroundImage = `url(${state.cover})`;
        coverEl.style.backgroundSize  = 'cover';
        coverEl.querySelector('i')?.remove();
      } else {
        coverEl.style.backgroundImage = '';
      }
    }

    if (volSlider) volSlider.value = state.volume;
    audio.volume = state.volume;
  }

  function formatTime(s) {
    if (!s || isNaN(s)) return '0:00';
    const m = Math.floor(s / 60);
    const sec = Math.floor(s % 60).toString().padStart(2, '0');
    return `${m}:${sec}`;
  }

  // ── Reprise automatique au chargement de page ─────────────────────────────
  loadState();

  if (state.src && state.playing) {
    updateUI();
    showBar();
    // Petit délai pour laisser la page se stabiliser
    setTimeout(startAudio, 100);
  } else if (state.src) {
    // Avait un src mais était en pause → afficher la barre sans lancer
    updateUI();
    showBar();
    setPlayIcon(false);
  }

  // ── API publique ──────────────────────────────────────────────────────────
  window.StickyPlayer = { load, hideBar, showBar };

})();