// static/js/radio-player.js

(function () {
  const STREAM_URL = document.getElementById('radio-player')?.dataset.streamUrl;
  if (!STREAM_URL) return;

  const audio = document.getElementById('radio-player');
  const btnPlay = document.getElementById('btn-play-pause');
  const statusDot = document.getElementById('on-air-dot');

  let isUserPaused = false;
  let stallTimer = null;
  let reconnectAttempts = 0;
  const MAX_RECONNECT = 10;

  // ─── Configuration critique pour flux live ───────────────────────────────
  audio.preload = 'none';          // Ne pas pré-charger
  audio.autoplay = false;

  // ─── Lecture ─────────────────────────────────────────────────────────────
  function playStream() {
    // Forcer rechargement de la source à chaque play pour éviter le cache
    const freshUrl = STREAM_URL + '?t=' + Date.now();
    audio.src = freshUrl;
    audio.load();
    audio.play().catch(err => {
      console.warn('Autoplay bloqué ou erreur:', err);
    });
    isUserPaused = false;
    updateUI(true);
  }

  function pauseStream() {
    audio.pause();
    audio.src = '';  // Libère la connexion réseau
    isUserPaused = true;
    clearStallTimer();
    updateUI(false);
  }

  // ─── Détection de stall (suspension silencieuse) ──────────────────────────
  function startStallTimer() {
    clearStallTimer();
    stallTimer = setTimeout(() => {
      if (!audio.paused && !isUserPaused) {
        console.warn('Stall détecté — reconnexion...');
        reconnect();
      }
    }, 8000); // Si pas de progrès audio en 8 secondes → reconnexion
  }

  function clearStallTimer() {
    if (stallTimer) clearTimeout(stallTimer);
    stallTimer = null;
  }

  // ─── Reconnexion automatique ──────────────────────────────────────────────
  function reconnect() {
    if (isUserPaused) return;
    if (reconnectAttempts >= MAX_RECONNECT) {
      console.error('Trop de tentatives de reconnexion.');
      updateUI(false, true); // Afficher erreur
      return;
    }
    reconnectAttempts++;
    const delay = Math.min(1000 * reconnectAttempts, 10000); // Backoff exponentiel
    console.log(`Reconnexion dans ${delay}ms (tentative ${reconnectAttempts})`);
    setTimeout(playStream, delay);
  }

  // ─── Événements audio ─────────────────────────────────────────────────────
  audio.addEventListener('playing', () => {
    reconnectAttempts = 0;
    clearStallTimer();
    updateUI(true);
  });

  audio.addEventListener('waiting', () => {
    // Le navigateur attend des données → démarrer le timer de stall
    startStallTimer();
  });

  audio.addEventListener('stalled', () => {
    // Flux bloqué explicitement
    if (!isUserPaused) reconnect();
  });

  audio.addEventListener('error', () => {
    if (!isUserPaused) reconnect();
  });

  audio.addEventListener('ended', () => {
    // Un flux live ne devrait jamais "finir" — reconnexion si ça arrive
    if (!isUserPaused) reconnect();
  });

  // Progrès normal → réinitialiser le timer
  audio.addEventListener('timeupdate', () => {
    if (!audio.paused) clearStallTimer();
  });

  // ─── Bouton Play/Pause ────────────────────────────────────────────────────
  btnPlay?.addEventListener('click', () => {
    if (audio.paused || audio.src === '') {
      playStream();
    } else {
      pauseStream();
    }
  });

  // ─── UI ───────────────────────────────────────────────────────────────────
  function updateUI(isPlaying, hasError = false) {
    if (!btnPlay) return;
    const icon = btnPlay.querySelector('i') || btnPlay;

    if (hasError) {
      icon.className = 'bi bi-exclamation-circle';
      btnPlay.title = 'Erreur de connexion';
      if (statusDot) statusDot.classList.add('text-danger');
      return;
    }

    if (isPlaying) {
      icon.className = 'bi bi-pause-fill';
      btnPlay.setAttribute('aria-label', 'Pause');
      if (statusDot) statusDot.classList.add('on-air-pulse');
    } else {
      icon.className = 'bi bi-play-fill';
      btnPlay.setAttribute('aria-label', 'Écouter');
      if (statusDot) statusDot.classList.remove('on-air-pulse');
    }
  }

})();