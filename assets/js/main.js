/* ==========================================================================
   Lena Stanski – Interactive Behaviors (Vanilla JS, Zero Dependencies)
   - Native <dialog> modals (Pre-order & Contact)
   - Standalone 2-slide Tropes Lightbox with keyboard navigation
   - Podcast episode selector & 2-click DSGVO Spotify video player
   - Auto-flipping pre-order state on/after 2027-01-12 (Europe/Berlin)
   - Smooth anchor scrolling (never opens #inhaltshinweis)
   ========================================================================== */

(function () {
  "use strict";

  const prefersReducedMotion = () =>
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ------------------------------------------------------------------------
     1. Auto-flipping Pre-order State (Europe/Berlin timezone)
     ------------------------------------------------------------------------ */
  function getBerlinDateISO() {
    try {
      const parts = new Intl.DateTimeFormat("en-CA", {
        timeZone: "Europe/Berlin",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
      }).formatToParts(new Date());
      const map = {};
      parts.forEach((p) => {
        if (p.type !== "literal") map[p.type] = p.value;
      });
      return `${map.year}-${map.month}-${map.day}`;
    } catch (_) {
      return new Date().toISOString().slice(0, 10);
    }
  }

  function applyReleaseState() {
    const params = new URLSearchParams(window.location.search);
    const queryOverride = params.get("release"); // ?release=released or ?release=preorder
    const todayBerlin = getBerlinDateISO();

    document.querySelectorAll("[data-release-date]").forEach((root) => {
      const releaseDate = root.getAttribute("data-release-date");
      const configOverride = root.getAttribute("data-release-override") || "";
      const effectiveOverride = queryOverride || configOverride;

      let isReleased = false;
      if (effectiveOverride === "released") {
        isReleased = true;
      } else if (effectiveOverride === "preorder") {
        isReleased = false;
      } else if (releaseDate) {
        isReleased = todayBerlin >= releaseDate;
      }

      root.setAttribute("data-released", isReleased ? "true" : "false");

      root.querySelectorAll("[data-preorder-only]").forEach((el) => {
        el.hidden = isReleased;
      });

      root.querySelectorAll("[data-text-released]").forEach((el) => {
        if (!el.hasAttribute("data-text-preorder")) {
          el.setAttribute("data-text-preorder", el.textContent);
        }
        el.textContent = isReleased
          ? el.getAttribute("data-text-released")
          : el.getAttribute("data-text-preorder");
      });
    });
  }

  /* ------------------------------------------------------------------------
     2. Smooth Anchor Scrolling (respects reduced motion, never opens <details>)
     ------------------------------------------------------------------------ */
  function initSmoothAnchors() {
    document.querySelectorAll('a[href^="#"]').forEach((link) => {
      link.addEventListener("click", (event) => {
        const hash = link.getAttribute("href");
        if (!hash || hash === "#") return;
        const target = document.getElementById(hash.slice(1));
        if (!target) return;
        event.preventDefault();
        target.scrollIntoView({
          behavior: prefersReducedMotion() ? "auto" : "smooth",
          block: "start"
        });
        if (history.replaceState) {
          history.replaceState(null, "", hash);
        }
      });
    });
  }

  /* ------------------------------------------------------------------------
     3. Native <dialog> Modals (Pre-order, Contact, Lightbox)
     ------------------------------------------------------------------------ */
  function wireDialog(dialog) {
    if (!dialog || typeof dialog.showModal !== "function") return;

    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) {
        dialog.close();
      }
    });

    dialog.querySelectorAll("[data-close-dialog]").forEach((btn) => {
      btn.addEventListener("click", () => dialog.close());
    });
  }

  function initModals() {
    document.querySelectorAll("dialog.site-dialog, dialog.lightbox-dialog").forEach(wireDialog);

    document.querySelectorAll("[data-open-dialog]").forEach((trigger) => {
      trigger.addEventListener("click", () => {
        const id = trigger.getAttribute("data-open-dialog");
        const dialog = document.getElementById(id);
        if (!dialog) return;

        // If a shelf button targets a specific book, update modal content when provided
        const bookTitle = trigger.getAttribute("data-book-title");
        if (bookTitle && id === "preorder-modal") {
          const titleEl = dialog.querySelector("[data-modal-book-title]");
          if (titleEl) titleEl.textContent = bookTitle;
        }

        if (typeof dialog.showModal === "function") {
          dialog.showModal();
        } else {
          dialog.setAttribute("open", "");
        }
      });
    });
  }

  /* ------------------------------------------------------------------------
     4. Standalone 2-Slide Tropes Lightbox
     ------------------------------------------------------------------------ */
  function initLightbox() {
    const dialog = document.getElementById("tropes-lightbox");
    if (!dialog) return;

    const dataScript = document.getElementById("lightbox-slides-data");
    if (!dataScript) return;

    let slides = [];
    try {
      slides = JSON.parse(dataScript.textContent || "[]");
    } catch (_) {
      return;
    }
    if (!slides.length) return;

    const imgEl = dialog.querySelector("[data-lightbox-img]");
    const captionEl = dialog.querySelector("[data-lightbox-caption]");
    const counterEl = dialog.querySelector("[data-lightbox-counter]");
    const prevBtn = dialog.querySelector("[data-lightbox-prev]");
    const nextBtn = dialog.querySelector("[data-lightbox-next]");
    const dots = Array.from(dialog.querySelectorAll("[data-lightbox-dot]"));
    let currentIndex = 0;

    function renderSlide(index) {
      currentIndex = (index + slides.length) % slides.length;
      const slide = slides[currentIndex];
      if (imgEl) {
        imgEl.src = slide.src;
        imgEl.alt = slide.alt;
      }
      if (captionEl) {
        captionEl.textContent = slide.caption;
      }
      if (counterEl) {
        counterEl.textContent = `${currentIndex + 1} / ${slides.length}`;
      }
      dots.forEach((dot, idx) => {
        dot.setAttribute("aria-selected", idx === currentIndex ? "true" : "false");
      });
    }

    document.querySelectorAll("[data-open-lightbox]").forEach((trigger) => {
      trigger.addEventListener("click", () => {
        const startIdx = parseInt(trigger.getAttribute("data-open-lightbox") || "0", 10);
        renderSlide(Number.isNaN(startIdx) ? 0 : startIdx);
        if (typeof dialog.showModal === "function") {
          dialog.showModal();
        } else {
          dialog.setAttribute("open", "");
        }
      });
    });

    if (prevBtn) prevBtn.addEventListener("click", () => renderSlide(currentIndex - 1));
    if (nextBtn) nextBtn.addEventListener("click", () => renderSlide(currentIndex + 1));

    dots.forEach((dot) => {
      dot.addEventListener("click", () => {
        const idx = parseInt(dot.getAttribute("data-lightbox-dot") || "0", 10);
        renderSlide(idx);
      });
    });

    dialog.addEventListener("keydown", (event) => {
      if (event.key === "ArrowLeft") {
        event.preventDefault();
        renderSlide(currentIndex - 1);
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        renderSlide(currentIndex + 1);
      }
    });
  }

  /* ------------------------------------------------------------------------
     5. Podcast Episode Selector & 2-Click Spotify Player (DSGVO)
     ------------------------------------------------------------------------ */
  function initPodcast() {
    const section = document.getElementById("podcast");
    if (!section) return;

    const dataScript = document.getElementById("podcast-episodes-data");
    if (!dataScript) return;

    let episodes = [];
    try {
      episodes = JSON.parse(dataScript.textContent || "[]");
    } catch (_) {
      return;
    }
    if (!episodes.length) return;

    const tabs = Array.from(section.querySelectorAll('[role="tab"][data-episode-index]'));
    const previewEl = section.querySelector("[data-pod-preview]");
    const embedSlot = section.querySelector("[data-pod-embed-slot]");
    const toggleBtn = section.querySelector("[data-pod-toggle]");
    const playTrigger = section.querySelector("[data-pod-play]");

    const screenNumEl = section.querySelector("[data-pod-screen-num]");
    const progressTagEl = section.querySelector("[data-pod-progress-tag]");
    const progressDurEl = section.querySelector("[data-pod-progress-dur]");
    const eyebrowEl = section.querySelector("[data-pod-eyebrow]");
    const titleEl = section.querySelector("[data-pod-title]");
    const summaryEl = section.querySelector("[data-pod-summary]");

    let activeIndex = 0;
    let isEmbedMounted = false;

    function mountEmbed() {
      const ep = episodes[activeIndex];
      if (!embedSlot || !ep) return;
      const iframe = document.createElement("iframe");
      iframe.src = ep.embedUrl;
      iframe.title = `${ep.title} – Spotify Player`;
      iframe.loading = "lazy";
      iframe.setAttribute(
        "allow",
        "autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture"
      );
      iframe.allowFullscreen = true;
      embedSlot.innerHTML = "";
      embedSlot.appendChild(iframe);
      embedSlot.hidden = false;
      if (previewEl) previewEl.hidden = true;
      isEmbedMounted = true;
      if (toggleBtn) {
        const label = toggleBtn.querySelector("[data-pod-toggle-label]") || toggleBtn;
        label.textContent = "Zurück zur Vorschau";
        toggleBtn.setAttribute("aria-pressed", "true");
      }
    }

    function unmountEmbed() {
      if (embedSlot) {
        embedSlot.innerHTML = "";
        embedSlot.hidden = true;
      }
      if (previewEl) previewEl.hidden = false;
      isEmbedMounted = false;
      if (toggleBtn) {
        const label = toggleBtn.querySelector("[data-pod-toggle-label]") || toggleBtn;
        label.textContent = "Spotify-Player laden";
        toggleBtn.setAttribute("aria-pressed", "false");
      }
    }

    function selectEpisode(index) {
      activeIndex = index;
      const ep = episodes[index];
      if (!ep) return;

      tabs.forEach((tab, idx) => {
        const selected = idx === index;
        tab.setAttribute("aria-selected", selected ? "true" : "false");
        tab.setAttribute("tabindex", selected ? "0" : "-1");
      });

      if (screenNumEl) screenNumEl.textContent = ep.shortNum;
      if (progressTagEl) progressTagEl.textContent = ep.tag;
      if (progressDurEl) progressDurEl.textContent = ep.duration;
      if (eyebrowEl) eyebrowEl.textContent = `${ep.date} · ${ep.tag}`;
      if (titleEl) titleEl.textContent = ep.title;
      if (summaryEl) summaryEl.textContent = ep.summary;

      if (isEmbedMounted) {
        mountEmbed();
      }
    }

    tabs.forEach((tab, idx) => {
      tab.addEventListener("click", () => selectEpisode(idx));
      tab.addEventListener("keydown", (event) => {
        let next = null;
        if (event.key === "ArrowDown" || event.key === "ArrowRight") {
          next = (idx + 1) % tabs.length;
        } else if (event.key === "ArrowUp" || event.key === "ArrowLeft") {
          next = (idx - 1 + tabs.length) % tabs.length;
        } else if (event.key === "Home") {
          next = 0;
        } else if (event.key === "End") {
          next = tabs.length - 1;
        }
        if (next !== null) {
          event.preventDefault();
          selectEpisode(next);
          tabs[next].focus();
        }
      });
    });

    if (toggleBtn) {
      toggleBtn.addEventListener("click", () => {
        if (isEmbedMounted) {
          unmountEmbed();
        } else {
          mountEmbed();
        }
      });
    }

    if (playTrigger) {
      playTrigger.addEventListener("click", () => {
        if (!isEmbedMounted) mountEmbed();
      });
    }
  }

  /* ------------------------------------------------------------------------
     Boot
     ------------------------------------------------------------------------ */
  document.addEventListener("DOMContentLoaded", () => {
    applyReleaseState();
    initSmoothAnchors();
    initModals();
    initLightbox();
    initPodcast();
  });
})();
