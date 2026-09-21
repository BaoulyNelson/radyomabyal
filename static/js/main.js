/* Radyo Mabyal FM  — main.js */
"use strict";

document.addEventListener("DOMContentLoaded", () => {
  // ── 1. Barre de progression de lecture ────────────────────────────────────
  const bar = document.getElementById("progress-bar");
  if (bar) {
    window.addEventListener(
      "scroll",
      () => {
        const el = document.documentElement;
        const pct = (el.scrollTop / (el.scrollHeight - el.clientHeight)) * 100;
        bar.style.width = pct + "%";
      },
      { passive: true },
    );
  }

  // ── 2. Back-to-top button ─────────────────────────────────────────────────
  const btt = document.getElementById("back-to-top");
  if (btt) {
    window.addEventListener(
      "scroll",
      () => {
        btt.classList.toggle("visible", window.scrollY > 400);
      },
      { passive: true },
    );
    btt.addEventListener("click", () =>
      window.scrollTo({ top: 0, behavior: "smooth" }),
    );
  }

  // ── 3. Search overlay ─────────────────────────────────────────────────────
  const overlay = document.getElementById("search-overlay");
  const openBtns = document.querySelectorAll("[data-search-open]");
  const closeBtn = document.getElementById("search-overlay-close");
  const searchInput = document.getElementById("search-overlay-input");

  openBtns.forEach((btn) =>
    btn.addEventListener("click", () => {
      overlay?.classList.add("active");
      setTimeout(() => searchInput?.focus(), 100);
    }),
  );
  closeBtn?.addEventListener("click", () =>
    overlay?.classList.remove("active"),
  );
  overlay?.addEventListener("click", (e) => {
    if (e.target === overlay) overlay.classList.remove("active");
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") overlay?.classList.remove("active");
    if ((e.ctrlKey || e.metaKey) && e.key === "k") {
      e.preventDefault();
      overlay?.classList.add("active");
      setTimeout(() => searchInput?.focus(), 100);
    }
  });

  // ── 4. Newsletter AJAX ────────────────────────────────────────────────────
  document.querySelectorAll(".newsletter-form").forEach((form) => {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const btn = form.querySelector("button[type=submit]");
      const email = form.querySelector("[name=email]")?.value.trim();
      if (!email) return;
      btn.disabled = true;
      btn.textContent = "…";
      try {
        await fetch(form.action, {
          method: "POST",
          headers: {
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Requested-With": "XMLHttpRequest",
            "X-CSRFToken": getCookie("csrftoken"),
          },
          body: `email=${encodeURIComponent(email)}`,
        });
        btn.textContent = "✓ Inscrit !";
        btn.style.background = "#198754";
        form.querySelector("[name=email]").value = "";
      } catch {
        btn.textContent = "Erreur";
      }
    });
  });

  // ── 5. Image Lightbox ─────────────────────────────────────────────────────
  const lb = document.getElementById("lightbox");
  const lbImg = document.getElementById("lightbox-img");
  document.querySelectorAll("[data-lightbox]").forEach((el) => {
    el.addEventListener("click", () => {
      if (lb && lbImg) {
        lbImg.src = el.dataset.lightbox;
        lb.classList.add("active");
      }
    });
  });
  document
    .getElementById("lightbox-close")
    ?.addEventListener("click", () => lb?.classList.remove("active"));
  lb?.addEventListener("click", (e) => {
    if (e.target === lb) lb.classList.remove("active");
  });

  // ── 6. Lazy image loading fallback ────────────────────────────────────────
  if ("IntersectionObserver" in window) {
    const imgObs = new IntersectionObserver(
      (entries, obs) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const img = entry.target;
            if (img.dataset.src) {
              img.src = img.dataset.src;
              delete img.dataset.src;
            }
            obs.unobserve(img);
          }
        });
      },
      { rootMargin: "200px" },
    );
    document
      .querySelectorAll("img[data-src]")
      .forEach((img) => imgObs.observe(img));
  }

  // ── 7. Ticker duplicate for seamless loop ────────────────────────────────
  const tickerInner = document.querySelector(".breaking-bar__inner");
  if (tickerInner) {
    tickerInner.innerHTML += tickerInner.innerHTML;
  }
});

// ─── Utility ─────────────────────────────────────────────────────────────────
function getCookie(name) {
  const v = document.cookie.match("(^|;)\\s*" + name + "\\s*=\\s*([^;]+)");
  return v ? v.pop() : "";
}
