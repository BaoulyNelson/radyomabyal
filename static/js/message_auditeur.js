document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector(".listener-message-form");
  const recorderPanel = document.querySelector("[data-audio-recorder]");
  if (!form || !recorderPanel) return;

  const fileInput = form.querySelector('input[type="file"]');
  const startButton = recorderPanel.querySelector("[data-record-start]");
  const stopButton = recorderPanel.querySelector("[data-record-stop]");
  const clearButton = recorderPanel.querySelector("[data-record-clear]");
  const status = recorderPanel.querySelector("[data-record-status]");
  const levelMeter = recorderPanel.querySelector("[data-record-level]");
  const levelStatus = recorderPanel.querySelector("[data-record-level-status]");
  const preview = recorderPanel.querySelector("[data-record-preview]");
  if (
    !fileInput ||
    !startButton ||
    !stopButton ||
    !clearButton ||
    !status ||
    !levelMeter ||
    !levelStatus ||
    !preview
  )
    return;

  preview.addEventListener("error", () => {
    setStatus(
      "Le fichier a été créé, mais ce navigateur ne peut pas le lire. Essaie un autre navigateur ou joins un fichier audio.",
      "error",
    );
  });

  const maxBytes = 15 * 1024 * 1024;
  const recordingTypes = [
    { mimeType: "audio/webm;codecs=opus", extension: "webm" },
    { mimeType: "audio/mp4", extension: "m4a" },
    { mimeType: "audio/ogg;codecs=opus", extension: "ogg" },
    { mimeType: "audio/wav", extension: "wav" },
  ];
  const recordingType =
    typeof MediaRecorder !== "undefined"
      ? recordingTypes.find((type) =>
          MediaRecorder.isTypeSupported(type.mimeType),
        )
      : null;

  let mediaRecorder = null;
  let mediaStream = null;
  let audioContext = null;
  let levelFrame = null;
  let recordedChunks = [];
  let recordedBytes = 0;
  let limitReached = false;
  let startedAt = 0;
  let lastSignalAt = 0;
  let timer = null;
  let previewUrl = null;

  function setStatus(message, stateName = "") {
    status.textContent = message;
    status.dataset.state = stateName;
  }

  function formatDuration(milliseconds) {
    const seconds = Math.floor(milliseconds / 1000);
    return `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(seconds % 60).padStart(2, "0")}`;
  }

  function stopTracks() {
    if (levelFrame !== null) cancelAnimationFrame(levelFrame);
    levelFrame = null;
    if (audioContext && audioContext.state !== "closed") {
      audioContext.close().catch(() => {});
    }
    audioContext = null;
    levelMeter.value = 0;
    mediaStream?.getTracks().forEach((track) => track.stop());
    mediaStream = null;
  }

  function monitorInputLevel(stream) {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) {
      levelStatus.textContent = "Vumètre non disponible dans ce navigateur.";
      return;
    }

    audioContext = new AudioContextClass();
    const analyser = audioContext.createAnalyser();
    analyser.fftSize = 2048;
    audioContext.createMediaStreamSource(stream).connect(analyser);
    const samples = new Uint8Array(analyser.fftSize);
    lastSignalAt = 0;

    function updateLevel() {
      if (!audioContext || !mediaStream) return;
      analyser.getByteTimeDomainData(samples);
      let sumSquares = 0;
      for (const sample of samples) {
        const amplitude = (sample - 128) / 128;
        sumSquares += amplitude * amplitude;
      }
      const rms = Math.sqrt(sumSquares / samples.length);
      levelMeter.value = Math.min(rms * 5, 1);

      if (rms > 0.015) lastSignalAt = Date.now();
      levelStatus.textContent =
        Date.now() - lastSignalAt < 1200
          ? "Signal du micro détecté."
          : "Aucun son détecté : parle et vérifie le micro sélectionné.";
      levelFrame = requestAnimationFrame(updateLevel);
    }

    audioContext
      .resume()
      .then(updateLevel)
      .catch(() => {
        levelStatus.textContent = "Impossible de mesurer le signal du micro.";
      });
  }

  function releasePreview() {
    preview.pause();
    preview.removeAttribute("src");
    preview.hidden = true;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = null;
  }

  function resetRecording() {
    releasePreview();
    clearButton.hidden = true;
    recordedChunks = [];
    recordedBytes = 0;
    startButton.disabled = !recordingType;
  }

  function finishRecording() {
    stopTracks();
    stopButton.disabled = true;
    clearInterval(timer);
    timer = null;

    if (limitReached) {
      recordedChunks = [];
      setStatus(
        "La limite de 15 Mo est atteinte. Recommence avec un message plus court.",
        "error",
      );
      startButton.disabled = !recordingType;
      return;
    }

    const mimeType = mediaRecorder.mimeType || recordingType.mimeType;
    const blob = new Blob(recordedChunks, { type: mimeType });
    if (!blob.size) {
      setStatus(
        "Aucun son n’a été capturé. Vérifie l’accès au micro et réessaie.",
        "error",
      );
      startButton.disabled = !recordingType;
      return;
    }

    if (blob.size > maxBytes) {
      setStatus(
        "La limite de 15 Mo est dépassée. Recommence avec un message plus court.",
        "error",
      );
      startButton.disabled = !recordingType;
      return;
    }

    const file = new File(
      [blob],
      `message-vocal-${Date.now()}.${recordingType.extension}`,
      { type: mimeType },
    );
    const transfer = new DataTransfer();
    transfer.items.add(file);
    fileInput.files = transfer.files;

    previewUrl = URL.createObjectURL(blob);
    preview.src = previewUrl;
    preview.hidden = false;
    preview.load();
    clearButton.hidden = false;
    startButton.disabled = false;
    setStatus(
      `Enregistrement prêt · ${formatDuration(Date.now() - startedAt)} · ${(blob.size / (1024 * 1024)).toFixed(1)} Mo. Écoute la préécoute avant l’envoi.`,
    );
  }

  if (!navigator.mediaDevices?.getUserMedia || !recordingType) {
    startButton.disabled = true;
    setStatus(
      "L’enregistrement direct n’est pas pris en charge par ce navigateur. Tu peux joindre un fichier audio.",
    );
  }

  startButton.addEventListener("click", async () => {
    if (!navigator.mediaDevices?.getUserMedia || !recordingType) return;

    resetRecording();
    startButton.disabled = true;
    setStatus("En attente de l’autorisation du micro…");

    try {
      mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
      monitorInputLevel(mediaStream);
      mediaRecorder = new MediaRecorder(mediaStream, {
        mimeType: recordingType.mimeType,
      });
      recordedChunks = [];
      recordedBytes = 0;
      limitReached = false;
      startedAt = Date.now();

      mediaRecorder.addEventListener("dataavailable", (event) => {
        if (!event.data.size) return;
        recordedChunks.push(event.data);
        recordedBytes += event.data.size;
        if (recordedBytes > maxBytes && mediaRecorder.state === "recording") {
          limitReached = true;
          mediaRecorder.stop();
        }
      });
      mediaRecorder.addEventListener("stop", finishRecording, { once: true });
      mediaRecorder.start(1000);
      stopButton.disabled = false;
      setStatus("Enregistrement en cours · 00:00", "recording");
      timer = setInterval(() => {
        setStatus(
          `Enregistrement en cours · ${formatDuration(Date.now() - startedAt)}`,
          "recording",
        );
      }, 500);
    } catch (error) {
      stopTracks();
      startButton.disabled = false;
      const message =
        error.name === "NotAllowedError"
          ? "Accès au micro refusé. Autorise le micro dans les réglages du navigateur."
          : "Impossible d’accéder au micro. Vérifie qu’il est disponible puis réessaie.";
      setStatus(message, "error");
    }
  });

  stopButton.addEventListener("click", () => {
    if (mediaRecorder?.state === "recording") mediaRecorder.stop();
  });

  clearButton.addEventListener("click", () => {
    resetRecording();
    fileInput.value = "";
    setStatus(
      "Enregistrement effacé. Tu peux en refaire un ou joindre un fichier.",
    );
  });

  fileInput.addEventListener("change", () => {
    if (!fileInput.files.length) return;
    resetRecording();
    setStatus(`Fichier sélectionné : ${fileInput.files[0].name}`);
  });

  form.addEventListener("submit", (event) => {
    if (mediaRecorder?.state === "recording") {
      event.preventDefault();
      setStatus(
        "Arrête l’enregistrement avant d’envoyer le formulaire.",
        "error",
      );
    }
  });

  window.addEventListener("pagehide", stopTracks, { once: true });
});
