const overlay = document.getElementById("introOverlay");
const gridLayer = document.getElementById("gridLayer");
const letterGlow = document.getElementById("letterGlow");
const metalLetter = document.getElementById("metalLetter");
const nLeft = document.getElementById("nLeft");
const nDiag = document.getElementById("nDiag");
const nRight = document.getElementById("nRight");
const nFinal = document.getElementById("nFinal");
const nameEl = document.getElementById("name");
const lineWrap = document.getElementById("lineWrap");
const line = document.getElementById("line");
const lineScan = document.getElementById("lineScan");
const lightStreak = document.getElementById("lightStreak");
const lightSweep = document.getElementById("lightSweep");
const audioEl = document.getElementById("introAudio");

const audioCandidates = [
  "assets/WhatsApp Audio 2026-08-03 at 1.31.21 AM.mpeg",
  "./assets/WhatsApp Audio 2026-08-03 at 1.31.21 AM.mpeg",
  "assets/intro.mp3",
  "assets/intro.wav",
  "assets/intro.ogg",
  "assets/audio.mp3",
  "assets/audio.wav",
  "assets/audio.ogg",
  "./intro.mp3",
  "./intro.wav",
  "./intro.ogg"
];

let started = false;
let audioReady = false;
let audioDuration = 0;
let startTime = 0;
let phaseDone = {};

function setPhase(name) {
  if (!phaseDone[name]) {
    phaseDone[name] = true;
  }
}

function buildGrid() {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 1600 900");
  svg.setAttribute("preserveAspectRatio", "none");

  const group = document.createElementNS("http://www.w3.org/2000/svg", "g");
  const lines = [];

  for (let i = 0; i < 12; i += 1) {
    const x = (i / 11) * 1600;
    const vertical = document.createElementNS("http://www.w3.org/2000/svg", "line");
    vertical.setAttribute("x1", x);
    vertical.setAttribute("y1", 0);
    vertical.setAttribute("x2", x);
    vertical.setAttribute("y2", 900);
    if (i % 2 === 0) vertical.setAttribute("class", "pulse");
    lines.push(vertical);
  }

  for (let i = 0; i < 10; i += 1) {
    const y = (i / 9) * 900;
    const horizontal = document.createElementNS("http://www.w3.org/2000/svg", "line");
    horizontal.setAttribute("x1", 0);
    horizontal.setAttribute("y1", y);
    horizontal.setAttribute("x2", 1600);
    horizontal.setAttribute("y2", y);
    if (i % 2 === 0) horizontal.setAttribute("class", "pulse");
    lines.push(horizontal);
  }

  lines.forEach((lineEl) => group.appendChild(lineEl));
  svg.appendChild(group);
  gridLayer.appendChild(svg);
}

function createParticles() {
  // particles disabled for a cleaner N reveal
}

function attachAudio() {
  audioEl.preload = "auto";
  audioEl.volume = 1;
  audioEl.autoplay = true;

  const audioPromise = new Promise((resolve) => {
    const tryNext = (index) => {
      if (index >= audioCandidates.length) {
        resolve(false);
        return;
      }

          const candidate = audioCandidates[index].replace(/ /g, "%20");
      audioEl.src = candidate;
      audioEl.load();

      const cleanup = () => {
        audioEl.removeEventListener("canplaythrough", canPlayThrough);
        audioEl.removeEventListener("loadedmetadata", loadedMeta);
        audioEl.removeEventListener("error", onError);
      };
      const canPlayThrough = () => {
        cleanup();
        resolve(true);
      };
      const loadedMeta = () => {
        cleanup();
        resolve(true);
      };
      const onError = () => {
        cleanup();
        tryNext(index + 1);
      };

      audioEl.addEventListener("canplaythrough", canPlayThrough, { once: true });
      audioEl.addEventListener("loadedmetadata", loadedMeta, { once: true });
      audioEl.addEventListener("error", onError, { once: true });
    };

    tryNext(0);
  });

  return audioPromise;
}

function tryPlayAudio() {
  if (!audioReady) return;
  if (audioEl.paused) {
    audioEl.play().catch(() => {
      // ignore autoplay block, audio may start on next user gesture
    });
  }
}

function beginIntro() {
  if (started) return;
  started = true;
  startTime = performance.now();

  buildGrid();

  const beginAudio = async () => {
    audioReady = await attachAudio();
    if (audioReady) {
      audioDuration = audioEl.duration || 0;
      tryPlayAudio();
    }
  };

  beginAudio();

  const tick = () => {
    const elapsed = (performance.now() - startTime) / 1000;
    const referenceTime = audioReady && audioEl.currentTime !== undefined ? audioEl.currentTime : elapsed;

    if (!phaseDone.grid && referenceTime >= 0.5) {
      gridLayer.classList.add("is-visible");
      console.log('phase: grid visible');
      setPhase("grid");
    }

    if (!phaseDone.streak && referenceTime >= 1.5) {
      lightStreak.classList.add("is-visible");
      console.log('phase: streak');
      setPhase("streak");
    }

    if (!phaseDone.left && referenceTime >= 2.3) {
      nLeft.classList.add("is-active");
      console.log('phase: n left');
      setPhase("left");
    }

    if (!phaseDone.diag && referenceTime >= 2.55) {
      nDiag.classList.add("is-active");
      console.log('phase: n diag');
      setPhase("diag");
    }

    if (!phaseDone.right && referenceTime >= 2.75) {
      nRight.classList.add("is-active");
      console.log('phase: n right');
      setPhase("right");
    }

    if (!phaseDone.fill && referenceTime >= 3.05) {
      letterGlow.classList.add("is-visible");
      nFinal.classList.add("is-visible");
      nLeft.classList.remove("is-active");
      nDiag.classList.remove("is-active");
      nRight.classList.remove("is-active");
      metalLetter.classList.add("is-visible");
      lightSweep.classList.add("is-visible");
      console.log('phase: fill -> final N visible');
      setPhase("fill");
    }

    if (!phaseDone.name && referenceTime >= 4.2) {
      nameEl.classList.add("is-visible");
      console.log('phase: name');
      setPhase("name");
    }

    if (!phaseDone.line && referenceTime >= 4.8) {
      lineWrap.classList.add("is-visible");
      line.classList.add("is-visible");
      lineScan.classList.add("is-visible");
      console.log('phase: line');
      setPhase("line");
    }

    if (!phaseDone.exit) {
      const completionTime = 4.8;
      const exitDelay = 5.2;
      const exitAt = Math.max(completionTime + exitDelay, (audioDuration || 0) + 0.15);
      if (referenceTime >= exitAt) {
        overlay.classList.add("is-exiting");
        document.querySelector(".letter-stage").classList.add("is-zooming");
        setPhase("exit");
        window.setTimeout(() => overlay.classList.add("is-hidden"), 1000);
        console.log('phase: exit -> fading overlay');
      }
    }

    if (!overlay.classList.contains("is-hidden")) {
      requestAnimationFrame(tick);
    }
  };

  requestAnimationFrame(tick);

  // Fallback: if N doesn't appear due to rendering/autoplay issues, force it after a short delay
  function ensureReveal() {
    try {
      const bars = [nLeft, nDiag, nRight];
      const finalVisible = nFinal && nFinal.classList.contains('is-visible');
      const anyBarActive = bars.some(b => b && b.classList.contains('is-active'));

      console.log('Intro fallback check — finalVisible:', finalVisible, 'anyBarActive:', anyBarActive);

      if (!finalVisible && !anyBarActive) {
        // Force the stroke bars then the final metal
        bars.forEach((b, i) => {
          if (!b) return;
          setTimeout(() => b.classList.add('is-active'), i * 180);
        });

        setTimeout(() => {
          nFinal.classList.add('is-visible');
          // ensure name and line also appear
          nameEl.classList.add('is-visible');
          lineWrap.classList.add('is-visible');
          line.classList.add('is-visible');
          lineScan.classList.add('is-visible');
        }, 700);
      }
    } catch (e) {
      console.warn('ensureReveal failed', e);
    }
  }

  // Run fallback check after 1s and again after 2.2s
  setTimeout(ensureReveal, 1000);
  setTimeout(ensureReveal, 2200);
}

window.addEventListener("load", beginIntro);
window.addEventListener("pointerdown", () => {
  if (!started) {
    beginIntro();
  } else {
    tryPlayAudio();
  }
});
window.addEventListener("keydown", () => {
  if (!started) {
    beginIntro();
  } else {
    tryPlayAudio();
  }
});
