/**
 * RadyoMabyalFM — Sticky Player v3 (FINAL)
 * ─────────────────────────────────────────────────────────────
 * Corrections :
 *   1. Icône Play/Pause toujours synchronisée
 *   2. Boutons externes notifiés (accueil + page live)
 *   3. Verrou anti-double-lecture
 *   4. isPlaying() exposé dans l'API publique
 * ─────────────────────────────────────────────────────────────
 */
(function () {
  "use strict";
  // ── GARDE TURBO : ne s'initialise qu'une seule fois ──────────
  if (window.StickyPlayer) return; // ← AJOUTER CETTE LIGNE

  const LS_KEY = "rmfm_player";
  const STALL_DELAY = 8000;
  const MAX_RETRY = 10;

  // ── DOM ───────────────────────────────────────────────────────
  const bar = document.getElementById("sticky-player");
  if (!bar) return;

  const audio = document.getElementById("sp-audio");
  const btnPlay = document.getElementById("sp-play");
  const btnMute = document.getElementById("sp-mute");
  const volSlider = document.getElementById("sp-volume");
  const progress = document.getElementById("sp-progress");
  const progressBar = document.getElementById("sp-progress-bar");
  const timeEl = document.getElementById("sp-time");
  const titleEl = document.getElementById("sp-title");
  const subtitleEl = document.getElementById("sp-subtitle");
  const liveTag = document.getElementById("sp-live-tag");
  const coverEl = document.getElementById("sp-cover");
  const waveEl = document.getElementById("sp-wave");
  const loadingEl = document.getElementById("sp-loading");

  // ── État ──────────────────────────────────────────────────────
  let state = {
    src: "",
    type: "live",
    title: "",
    subtitle: "",
    cover: "",
    playing: false,
    volume: 0.8,
    position: 0,
  };

  let isUserStopped = false;
  let stallTimer = null;
  let retryCount = 0;
  let progressContext = null;
  let lastProgressSave = 0;

  // ── Persistance ───────────────────────────────────────────────
  function saveState() {
    localStorage.setItem(LS_KEY, JSON.stringify(state));
  }

  function saveProgress(force = false) {
    if (state.type !== "podcast" || !progressContext) return;
    const now = Date.now();
    if (!force && now - lastProgressSave < 15000) return;

    lastProgressSave = now;
    const body = new URLSearchParams({
      position: String(Math.floor(audio.currentTime || state.position || 0)),
    });
    fetch(progressContext.url, {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
        "X-CSRFToken": progressContext.csrfToken,
      },
      body: body.toString(),
      credentials: "same-origin",
      keepalive: force,
    }).catch(() => {
      lastProgressSave = 0;
    });
  }

  function loadState() {
    try {
      const raw = localStorage.getItem(LS_KEY);
      if (raw) state = { ...state, ...JSON.parse(raw) };
    } catch (_) {}
  }

  // Sauvegarder juste avant de quitter
  window.addEventListener("beforeunload", () => {
    state.position = audio.currentTime || 0;
    state.playing = !audio.paused && audio.src !== "";
    saveProgress(true);
    saveState();
  });

  // ── Barre ─────────────────────────────────────────────────────
  function showBar() {
    bar.classList.remove("sp-hidden");
    document.body.style.paddingBottom = bar.offsetHeight + "px";
  }

  function hideBar() {
    isUserStopped = true;
    audio.pause();
    audio.src = "";
    state.playing = false;
    bar.classList.add("sp-hidden");
    document.body.style.paddingBottom = "";
    setPlayIcon(false);
    notifyExternalButtons(false);
    saveState();
  }

  // ── Chargement ────────────────────────────────────────────────
  function load(opts) {
    // VERROU : même source déjà en lecture → toggle pause
    if (state.src && isSameSrc(opts.src, state.src) && !audio.paused) {
      audio.pause();
      if (state.type === "live") audio.src = "";
      isUserStopped = true;
      state.playing = false;
      setPlayIcon(false);
      notifyExternalButtons(false);
      saveState();
      return;
    }

    saveProgress(true);
    const { csrfToken, progressUrl, episodeId, ...playerOptions } = opts;
    progressContext =
      playerOptions.type === "podcast" && progressUrl && csrfToken
        ? { url: progressUrl, csrfToken, episodeId }
        : null;
    lastProgressSave = 0;
    Object.assign(state, playerOptions);
    isUserStopped = false;
    retryCount = 0;

    updateUI();
    showBar();
    startAudio();
    saveState();
  }

  function isSameSrc(a, b) {
    return (a || "").split("?")[0] === (b || "").split("?")[0];
  }

  // ── Audio ─────────────────────────────────────────────────────
  function startAudio() {
    const src =
      state.type === "live"
        ? state.src.split("?")[0] + "?t=" + Date.now()
        : state.src;

    audio.src = src;
    audio.volume = state.volume;
    audio.preload = state.type === "podcast" ? "metadata" : "none";
    audio.load();

    if (state.type === "podcast" && state.position > 0) {
      audio.addEventListener("loadedmetadata", function onMeta() {
        audio.currentTime = Math.min(
          state.position,
          Math.max(0, audio.duration - 1),
        );
        audio.removeEventListener("loadedmetadata", onMeta);
      });
    }

    audio
      .play()
      .then(() => {
        state.playing = true;
        saveState();
      })
      .catch((err) => {
        console.warn("Lecture bloquée :", err);
        state.playing = false;
        setPlayIcon(false);
        notifyExternalButtons(false);
      });
  }

  // ── Reconnexion ───────────────────────────────────────────────
  function reconnect() {
    if (isUserStopped || state.type !== "live") return;
    if (retryCount >= MAX_RETRY) {
      setStatus("error");
      return;
    }
    retryCount++;
    setTimeout(startAudio, Math.min(1000 * retryCount, 10000));
  }

  function startStallTimer() {
    clearStallTimer();
    if (state.type !== "live") return;
    stallTimer = setTimeout(() => {
      if (!audio.paused && !isUserStopped) reconnect();
    }, STALL_DELAY);
  }

  function clearStallTimer() {
    if (stallTimer) clearTimeout(stallTimer);
    stallTimer = null;
  }

  // ── Événements audio ──────────────────────────────────────────
  audio.addEventListener("playing", () => {
    retryCount = 0;
    state.playing = true;
    clearStallTimer();
    setPlayIcon(true);
    setStatus("playing");
    notifyExternalButtons(true); // ← clé : notifie page live + accueil
    saveState();
  });

  audio.addEventListener("pause", () => {
    state.playing = false;
    saveProgress(true);
    setPlayIcon(false);
    setStatus("paused");
    notifyExternalButtons(false); // ← clé
    saveState();
  });

  audio.addEventListener("waiting", () => {
    setStatus("loading");
    startStallTimer();
  });
  audio.addEventListener("stalled", () => {
    if (!isUserStopped) reconnect();
  });
  audio.addEventListener("error", () => {
    if (!isUserStopped) reconnect();
    setStatus("error");
  });
  audio.addEventListener("ended", () => {
    if (state.type === "live" && !isUserStopped) reconnect();
    else {
      state.playing = false;
      saveProgress(true);
      setPlayIcon(false);
      notifyExternalButtons(false);
    }
  });

  audio.addEventListener("timeupdate", () => {
    if (audio.paused) return;
    clearStallTimer();
    state.position = audio.currentTime;
    if (state.type === "podcast" && audio.duration) {
      const pct = (audio.currentTime / audio.duration) * 100;
      if (progressBar) progressBar.style.width = pct + "%";
      if (timeEl)
        timeEl.textContent =
          formatTime(audio.currentTime) + " / " + formatTime(audio.duration);
      saveProgress();
    }
  });

  audio.addEventListener("volumechange", () => {
    state.volume = audio.volume;
    if (volSlider) volSlider.value = audio.volume;
    if (btnMute) {
      btnMute.querySelector("i").className =
        audio.muted || audio.volume === 0
          ? "bi bi-volume-mute-fill"
          : audio.volume < 0.5
            ? "bi bi-volume-down-fill"
            : "bi bi-volume-up-fill";
    }
    saveState();
  });

  // ── Bouton sp-play (sticky) ───────────────────────────────────
  btnPlay?.addEventListener("click", () => {
    if (audio.paused || audio.src === "") {
      if (!state.src) return;
      isUserStopped = false;
      startAudio();
    } else {
      isUserStopped = state.type === "live";
      audio.pause();
      if (state.type === "live") audio.src = "";
      state.playing = false; // ← AJOUT
      setPlayIcon(false); // ← AJOUT : icône → ▶
      notifyExternalButtons(false); // ← AJOUT : "En écoute..." → "Écouter"
      saveState(); // ← AJOUT
    }
  });

  // ── Volume ────────────────────────────────────────────────────
  volSlider?.addEventListener("input", () => {
    audio.volume = parseFloat(volSlider.value);
    audio.muted = false;
  });

  btnMute?.addEventListener("click", () => {
    audio.muted = !audio.muted;
  });

  // ── Seekbar podcast ───────────────────────────────────────────
  progress?.addEventListener("click", (e) => {
    if (!audio.duration) return;
    const rect = progress.getBoundingClientRect();
    audio.currentTime = ((e.clientX - rect.left) / rect.width) * audio.duration;
  });

  // ── Fermeture ─────────────────────────────────────────────────
  document.getElementById("sp-close")?.addEventListener("click", hideBar);

  // ── Déclencheurs data-sp-src ──────────────────────────────────
  document.addEventListener("click", (e) => {
    const trigger = e.target.closest("[data-sp-src]");
    if (!trigger) return;
    e.preventDefault();
    load({
      src: trigger.dataset.spSrc,
      type: trigger.dataset.spType || "live",
      title: trigger.dataset.spTitle || "RadyoMabyalFM",
      subtitle: trigger.dataset.spSubtitle || "99.5 FM",
      cover: trigger.dataset.spCover || "",
      position: parseFloat(trigger.dataset.spPosition || 0),
      episodeId: trigger.dataset.spEpisodeId || "",
      progressUrl: trigger.dataset.spProgressUrl || "",
      csrfToken: trigger.dataset.spCsrfToken || "",
    });
  });

  // ── Notification boutons externes ─────────────────────────────
  function notifyExternalButtons(isPlaying) {
    // 1. Boutons data-sp-src (accueil, etc.)
    document.querySelectorAll("[data-sp-src]").forEach((btn) => {
      if (state.type === "podcast" && isPlaying) {
        btn.innerHTML = '<i class="bi bi-pause-fill"></i> Lecture en cours';
      } else if (state.type === "podcast") {
        btn.innerHTML = '<i class="bi bi-play-circle"></i> Écouter le podcast';
      } else if (isPlaying) {
        btn.innerHTML = '<i class="bi bi-pause-fill"></i> Lecture en cours';
      } else {
        btn.innerHTML = '<i class="bi bi-play-circle"></i> Écouter en direct';
      }
    });

    // 2. Boutons Play/Stop de la page live
    const livePlayBtn = document.getElementById("play-btn");
    const liveStopBtn = document.getElementById("stop-btn");
    if (!livePlayBtn || !liveStopBtn) return;

    if (isPlaying) {
      livePlayBtn.disabled = true;
      liveStopBtn.disabled = false;
      livePlayBtn.innerHTML = '<i class="bi bi-pause-fill"></i> En écoute...';
    } else {
      livePlayBtn.disabled = false;
      liveStopBtn.disabled = true;
      livePlayBtn.innerHTML = '<i class="bi bi-play-fill"></i> Écouter';
    }

    // 3. Vinyle + widget "En ce moment" sur la page live
    document
      .getElementById("vinylPlayer")
      ?.classList.toggle("playing", isPlaying);

    const nowLabel = document.querySelector("#now-playing .now-playing-label");
    const nowIcon = document.querySelector("#now-playing .now-playing-icon i");
    if (nowLabel)
      nowLabel.textContent = isPlaying ? "En lecture" : "Prêt à écouter";
    if (nowIcon)
      nowIcon.className = isPlaying
        ? "bi bi-music-note-beamed"
        : "bi bi-music-note";
  }

  // ── Helpers UI ────────────────────────────────────────────────
  function setPlayIcon(playing) {
    if (!btnPlay) return;
    const i = btnPlay.querySelector("i");
    if (i) i.className = playing ? "bi bi-pause-fill" : "bi bi-play-fill";
    btnPlay.setAttribute("aria-label", playing ? "Pause" : "Lecture");
  }

  function setStatus(s) {
    bar.dataset.status = s;
    if (loadingEl) loadingEl.style.display = s === "loading" ? "block" : "none";
    if (waveEl) waveEl.style.display = s === "playing" ? "flex" : "none";
  }

  function updateUI() {
    if (titleEl) titleEl.textContent = state.title || "RadyoMabyalFM";
    if (subtitleEl) subtitleEl.textContent = state.subtitle || "99.5 FM";
    if (liveTag)
      liveTag.style.display = state.type === "live" ? "inline-flex" : "none";
    if (progress)
      progress.style.display = state.type === "podcast" ? "block" : "none";
    if (timeEl)
      timeEl.style.display = state.type === "podcast" ? "block" : "none";
    if (coverEl)
      coverEl.style.backgroundImage = state.cover ? `url(${state.cover})` : "";
    if (volSlider) volSlider.value = state.volume;
    audio.volume = state.volume;
  }

  function formatTime(s) {
    if (!s || isNaN(s)) return "0:00";
    return `${Math.floor(s / 60)}:${Math.floor(s % 60)
      .toString()
      .padStart(2, "0")}`;
  }

  // ── Reprise au chargement de page ─────────────────────────────
  loadState();

  if (state.type === "podcast") {
    const trigger = Array.from(document.querySelectorAll("[data-sp-src]")).find(
      (item) =>
        item.dataset.spType === "podcast" &&
        isSameSrc(item.dataset.spSrc, state.src),
    );
    if (trigger?.dataset.spProgressUrl && trigger.dataset.spCsrfToken) {
      progressContext = {
        url: trigger.dataset.spProgressUrl,
        csrfToken: trigger.dataset.spCsrfToken,
        episodeId: trigger.dataset.spEpisodeId,
      };
      state.position = parseFloat(
        trigger.dataset.spPosition || state.position || 0,
      );
    }
  }

  if (state.src && state.playing) {
    updateUI();
    showBar();
    setPlayIcon(false);
    setTimeout(startAudio, 50);
  }

  // ── API publique ──────────────────────────────────────────────
  window.StickyPlayer = {
    load,
    hideBar,
    showBar,
    isPlaying: () => !audio.paused && audio.src !== "",
  };
})();
