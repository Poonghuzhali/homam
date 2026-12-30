document.addEventListener("DOMContentLoaded", () => {
  // Keep the reference layout as the default; admin order changes move only
  // sections that share the same parent on a given page.
  const sectionParents = new Set([...document.querySelectorAll("[data-page-section]")].map(el => el.parentElement));
  sectionParents.forEach(parent => {
    const children = [...parent.children];
    let run = [];
    const reorder = () => {
      if (run.length < 2) { run = []; return; }
      const anchor = run[run.length - 1].nextSibling;
      run.sort((a, b) => Number(a.dataset.order) - Number(b.dataset.order));
      run.forEach(section => parent.insertBefore(section, anchor));
      run = [];
    };
    children.forEach(child => {
      if (child.hasAttribute("data-page-section")) run.push(child);
      else reorder();
    });
    reorder();
  });
  const nav = document.querySelector("[data-nav]");
  const toggle = document.querySelector("[data-nav-toggle]");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const opened = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(opened));
    });
  }

  // ---- Locations mega-dropdown popover (opens over current page) ----
  const locToggle = document.querySelector("[data-locations-toggle]");
  const locPopover = document.getElementById("locations-dropdown");
  if (locToggle && locPopover) {
    const openLoc = () => {
      locPopover.hidden = false;
      requestAnimationFrame(() => {
        locPopover.classList.add("is-open");
        locToggle.classList.add("is-open");
        locToggle.setAttribute("aria-expanded", "true");
      });
    };
    const closeLoc = () => {
      locPopover.classList.remove("is-open");
      locToggle.classList.remove("is-open");
      locToggle.setAttribute("aria-expanded", "false");
      setTimeout(() => {
        if (!locPopover.classList.contains("is-open")) locPopover.hidden = true;
      }, 240);
    };
    locToggle.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (locPopover.classList.contains("is-open")) {
        closeLoc();
      } else {
        if (nav && nav.classList.contains("open")) {
          nav.classList.remove("open");
          if (toggle) toggle.setAttribute("aria-expanded", "false");
        }
        openLoc();
      }
    });
    document.addEventListener("click", (e) => {
      if (!locPopover.classList.contains("is-open")) return;
      if (!locPopover.contains(e.target) && !locToggle.contains(e.target)) {
        closeLoc();
      }
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && locPopover.classList.contains("is-open")) closeLoc();
    });

    // Select a location & attach it to service links
    const locItems = [...locPopover.querySelectorAll("[data-loc-choice]")];
    const locServices = [...locPopover.querySelectorAll("[data-base-href]")];
    locItems.forEach((btn) => {
      btn.addEventListener("click", () => {
        locItems.forEach((b) => {
          b.classList.remove("is-active");
          const ch = b.querySelector(".loc-item__chevron");
          if (ch) ch.remove();
        });
        btn.classList.add("is-active");
        const arrow = document.createElement("span");
        arrow.className = "loc-item__chevron";
        arrow.setAttribute("aria-hidden", "true");
        arrow.innerHTML = "&rsaquo;";
        btn.appendChild(arrow);

        const loc = btn.dataset.locChoice || "";
        locServices.forEach((link) => {
          const base = link.dataset.baseHref || link.getAttribute("href");
          const sep = base.includes("?") ? "&" : "?";
          link.setAttribute("href", loc ? `${base}${sep}location=${encodeURIComponent(loc)}` : base);
        });
      });
    });
  }

  const hero = document.querySelector("[data-hero]");
  if (hero) {
    const slides = [...hero.querySelectorAll(".hero-slide")];
    const dotsWrap = hero.querySelector("[data-hero-dots]");
    let index = 0;
    const show = (i) => {
      index = (i + slides.length) % slides.length;
      slides.forEach((s, n) => s.classList.toggle("is-active", n === index));
      if (dotsWrap) {
        [...dotsWrap.children].forEach((d, n) => d.classList.toggle("is-active", n === index));
      }
    };
    if (dotsWrap) {
      slides.forEach((_, n) => {
        const b = document.createElement("button");
        b.type = "button";
        if (n === 0) b.classList.add("is-active");
        b.addEventListener("click", () => show(n));
        dotsWrap.appendChild(b);
      });
    }
    const prev = hero.querySelector("[data-hero-prev]");
    const next = hero.querySelector("[data-hero-next]");
    if (prev) prev.addEventListener("click", () => show(index - 1));
    if (next) next.addEventListener("click", () => show(index + 1));
    if (slides.length > 1) setInterval(() => show(index + 1), 8000);
  }

  const reviewSlider = document.querySelector("[data-review-slider]");
  if (reviewSlider) {
    const track = reviewSlider.querySelector(".review-track");
    const originals = [...track.children];
    const prevBtn = document.querySelector("[data-review-prev]");
    const nextBtn = document.querySelector("[data-review-next]");
    if (originals.length > 3) {
      originals.slice(0, 3).forEach((card) => track.appendChild(card.cloneNode(true)));
      let index = 0;
      let hovering = false;
      const cardStep = () => originals[0].getBoundingClientRect().width + 18;
      const go = (i, animate = true) => {
        index = i;
        track.style.transition = animate ? "transform 0.6s ease" : "none";
        track.style.transform = `translateX(-${index * cardStep()}px)`;
      };
      const stepNext = () => {
        go(index + 1, true);
        if (index >= originals.length) {
          setTimeout(() => go(0, false), 620);
        }
      };
      const stepPrev = () => {
        if (index <= 0) {
          go(originals.length, false);
          requestAnimationFrame(() => requestAnimationFrame(() => go(originals.length - 1, true)));
        } else {
          go(index - 1, true);
        }
      };
      if (nextBtn) nextBtn.addEventListener("click", stepNext);
      if (prevBtn) prevBtn.addEventListener("click", stepPrev);
      reviewSlider.addEventListener("mouseenter", () => (hovering = true));
      reviewSlider.addEventListener("mouseleave", () => (hovering = false));
      setInterval(() => {
        if (hovering) return;
        stepNext();
      }, 4500);
      window.addEventListener("resize", () => go(index % originals.length, false));
    }
  }

  const tabs = document.querySelector("[data-tabs]");
  if (tabs) {
    const buttons = [...tabs.querySelectorAll(".tab")];
    const panes = [...document.querySelectorAll(".mantra-text")];
    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        buttons.forEach((b) => b.classList.remove("is-on"));
        btn.classList.add("is-on");
        panes.forEach((p) => p.classList.toggle("is-on", p.dataset.lang === btn.dataset.tab));
      });
    });
  }

  // Prefill Kumbhabhishekam enquiry field when clicking "More Info ->"
  document.querySelectorAll("[data-kumbha-select]").forEach((link) => {
    link.addEventListener("click", () => {
      const input = document.querySelector('#kumbha-enquiry input[name="pooja_name"]');
      if (input) input.value = link.dataset.kumbhaSelect || "Kumbhabhishekam";
    });
  });

  // Live formatted price range slider on /services/
  const priceRange = document.querySelector("[data-price-range]");
  const priceLabel = document.querySelector("[data-price-label]");
  if (priceRange && priceLabel) {
    const syncPrice = () => {
      const v = Number(priceRange.value || 0);
      priceLabel.textContent = "₹" + v.toLocaleString("en-IN");
    };
    syncPrice();
    priceRange.addEventListener("input", syncPrice);
  }

  // Gallery photo lightbox & video preview modal
  const lightbox = document.getElementById("site-lightbox");
  if (lightbox) {
    const body = lightbox.querySelector("[data-lightbox-body]");
    const closeBtn = lightbox.querySelector("[data-lightbox-close]");
    const closeBox = () => {
      lightbox.hidden = true;
      if (body) body.innerHTML = "";
    };
    const openBox = (node) => {
      if (!body) return;
      body.innerHTML = "";
      body.appendChild(node);
      lightbox.hidden = false;
    };
    if (closeBtn) closeBtn.addEventListener("click", closeBox);
    lightbox.addEventListener("click", (e) => {
      if (e.target === lightbox) closeBox();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !lightbox.hidden) closeBox();
    });
    document.querySelectorAll(".gal-photo-frame img").forEach((img) => {
      img.style.cursor = "zoom-in";
      img.addEventListener("click", () => {
        const clone = document.createElement("img");
        clone.src = img.currentSrc || img.src;
        clone.alt = img.alt || "Gallery photo";
        openBox(clone);
      });
    });
    document.querySelectorAll(".gal-video-card .gal-video-play").forEach((btn) => {
      btn.addEventListener("click", () => {
        const card = btn.closest(".gal-video-card");
        const url = (card && card.dataset.videoUrl || "").trim();
        const title = (card && card.dataset.videoTitle || "Video").trim();
        if (url) {
          const iframe = document.createElement("iframe");
          let embed = url;
          const m = url.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/)([A-Za-z0-9_-]{6,})/);
          if (m) embed = `https://www.youtube.com/embed/${m[1]}?autoplay=1`;
          iframe.src = embed;
          iframe.title = title;
          iframe.allow = "autoplay; encrypted-media; picture-in-picture";
          iframe.allowFullscreen = true;
          openBox(iframe);
        } else {
          const msg = document.createElement("div");
          msg.className = "site-lightbox__msg";
          msg.innerHTML = `<h3>${title}</h3><p>Video link has not been added in Admin yet. Visit our gallery or contact us for ceremony recordings.</p>`;
          openBox(msg);
        }
      });
    });
  }

  // ---- Site-wide animations & micro-interactions ----
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reducedMotion) {
    // 1. Scroll progress bar & header scroll elevation
    const progressBar = document.createElement("div");
    progressBar.className = "scroll-progress-bar";
    document.body.appendChild(progressBar);
    const header = document.querySelector("header");
    const updateScrollUI = () => {
      const scrollTop = window.scrollY || document.documentElement.scrollTop;
      const docHeight = document.documentElement.scrollHeight - window.innerHeight;
      progressBar.style.width = docHeight > 0 ? `${Math.min(100, (scrollTop / docHeight) * 100)}%` : "0%";
      if (header) header.classList.toggle("is-scrolled", scrollTop > 12);
    };
    window.addEventListener("scroll", updateScrollUI, { passive: true });
    updateScrollUI();

    // 2. Wrap standalone grid images so zoom-out clips cleanly inside rounded corners
    const wrapSelectors = [
      ".event-card > img",
      ".ceremony-block > img",
      ".ceremony-hero-grid > img",
      ".kumbha-intro > img",
      ".about-goddess > img",
      ".commit > img",
      ".collage img",
    ];
    document.querySelectorAll(wrapSelectors.join(",")).forEach((img) => {
      if (img.parentElement.classList.contains("zoom-out-frame")) return;
      const frame = document.createElement("div");
      frame.className = "zoom-out-frame";
      if (img.classList.contains("main")) frame.classList.add("main");
      const cs = getComputedStyle(img);
      frame.style.borderRadius = cs.borderRadius;
      img.style.borderRadius = "0";
      img.parentNode.insertBefore(frame, img);
      frame.appendChild(img);
    });

    // 3. Scroll-reveal tagging across all pages
    document.documentElement.classList.add("anim-enabled");
    const assignReveal = (selector, type, stagger = 0) => {
      const nodes = [...document.querySelectorAll(selector)];
      nodes.forEach((el, idx) => {
        if (el.hasAttribute("data-reveal")) return;
        el.setAttribute("data-reveal", type || "fade-up");
        if (stagger) {
          el.style.setProperty("--reveal-delay", `${Math.min(idx % 6, 5) * stagger}ms`);
        }
      });
    };

    // Direction-aware hero/split elements
    assignReveal(".traditions-media", "fade-left");
    assignReveal(".traditions-copy", "fade-right");
    assignReveal(".worldwide-banner", "zoom-in");
    assignReveal(".split-wrap", "zoom-in");
    assignReveal(".help-band", "zoom-in");
    assignReveal(".contact-consult__panel", "zoom-in");
    assignReveal(".contact-map", "fade-up");

    // Staggered card grids across all pages
    assignReveal(".icon-stat", "fade-up", 75);
    assignReveal(".svc-ornate-card", "fade-up", 90);
    assignReveal(".approach-card", "fade-up", 110);
    assignReveal(".trust-card", "fade-up", 85);
    assignReveal(".video-card", "fade-up", 95);
    assignReveal(".product-card", "fade-up", 65);
    assignReveal(".pooja-card", "fade-up", 65);
    assignReveal(".event-card", "fade-up", 90);
    assignReveal(".mantra-card", "fade-up", 75);
    assignReveal(".loc-card", "fade-up", 80);
    assignReveal(".principle", "fade-up", 80);
    assignReveal(".about-principle-card", "fade-up", 80);
    assignReveal(".who-card", "zoom-in");
    assignReveal(".about-purpose__media", "fade-left");
    assignReveal(".about-purpose__copy", "fade-right");
    assignReveal(".about-commit", "zoom-in");
    assignReveal(".about-cta", "zoom-in");
    assignReveal(".gal-photo-frame", "fade-up", 75);
    assignReveal(".gal-video-card", "fade-up", 110);
    assignReveal(".ev-card", "zoom-in");
    assignReveal(".m-card", "fade-up", 80);
    assignReveal(".m-about-card", "zoom-in");
    assignReveal(".m-text-card", "fade-up");
    assignReveal(".cer-hero__copy", "fade-left");
    assignReveal(".cer-hero__media", "fade-right");
    assignReveal(".cer-group", "fade-up", 70);
    assignReveal(".cer-chip", "fade-up", 60);
    assignReveal(".cer-special", "zoom-in");
    assignReveal(".kumbha-hero__copy", "fade-left");
    assignReveal(".kumbha-hero__media", "fade-right");
    assignReveal(".kumbha-type-card", "fade-up", 80);
    assignReveal(".kumbha-prana", "zoom-in");
    assignReveal(".kumbha-step", "fade-up", 55);
    assignReveal(".kumbha-enquiry__aside", "fade-left");
    assignReveal(".kumbha-enquiry__panel", "fade-right");
    assignReveal(".type-card", "fade-up", 80);
    assignReveal(".process-grid figure", "fade-up", 65);
    assignReveal(".chip", "fade-up", 55);
    assignReveal(".contact-arch", "fade-up", 95);

    // Other content blocks
    assignReveal(".stats-bar .stat-col", "fade-up", 90);
    assignReveal(".reviews-divider, .review-carousel-wrap", "fade-up");
    assignReveal(".who-grid, .purpose, .commit, .ceremony-block, .kumbha-intro, .prana, .collage, .detail-grid, .lower-grid, .panel, .success-card", "fade-up");
    assignReveal(".site-footer .footer-inner > div", "fade-up", 70);

    const revealObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          const el = entry.target;
          if (entry.isIntersecting) {
            // Re-apply stored stagger delay on every re-entry
            if (el.dataset.revealDelay) {
              el.style.setProperty("--reveal-delay", el.dataset.revealDelay);
            }
            el.classList.add("is-revealed");
          } else {
            // Reset once completely outside viewport so animation replays both ways
            el.style.removeProperty("--reveal-delay");
            el.classList.remove("is-revealed");
          }
        });
      },
      { threshold: 0.06, rootMargin: "0px 0px -10px 0px" }
    );

    document.querySelectorAll("[data-reveal]").forEach((el) => {
      // Save initial stagger delay so resets never lose it
      const delay = el.style.getPropertyValue("--reveal-delay");
      if (delay) el.dataset.revealDelay = delay;
      // Immediately reveal items already on screen at load while still observing for scroll replay
      const rect = el.getBoundingClientRect();
      if (rect.top < window.innerHeight * 0.98 && rect.bottom > 0) {
        el.classList.add("is-revealed");
      }
      revealObserver.observe(el);
    });

    // 4. Stats number count-up — replays every time the stats bar enters view
    const statNumbers = [...document.querySelectorAll(".stats-grid strong")];
    if (statNumbers.length) {
      statNumbers.forEach((el) => {
        const target = parseInt(el.textContent.replace(/,/g, ""), 10);
        if (Number.isFinite(target) && target > 0) {
          el.dataset.countTarget = String(target);
        }
      });
      const activeFrames = new WeakMap();
      const counterObserver = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            const el = entry.target;
            const target = parseInt(el.dataset.countTarget || "", 10);
            if (!Number.isFinite(target) || target <= 0) return;

            const prevFrame = activeFrames.get(el);
            if (prevFrame) {
              cancelAnimationFrame(prevFrame);
              activeFrames.delete(el);
            }

            if (entry.isIntersecting) {
              const duration = 1100;
              const start = performance.now();
              const tick = (now) => {
                const progress = Math.min(1, (now - start) / duration);
                const eased = 1 - Math.pow(1 - progress, 3);
                el.textContent = Math.round(target * eased).toLocaleString("en-US");
                if (progress < 1) {
                  activeFrames.set(el, requestAnimationFrame(tick));
                } else {
                  activeFrames.delete(el);
                }
              };
              activeFrames.set(el, requestAnimationFrame(tick));
            } else {
              el.textContent = "0";
            }
          });
        },
        { threshold: 0.25 }
      );
      statNumbers.forEach((el) => counterObserver.observe(el));
    }
    // 5. Replay Hero text entrance when scrolling back to the top
    if (hero) {
      hero.classList.add("hero-visible");
      const heroObserver = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            hero.classList.toggle("hero-visible", entry.isIntersecting);
          });
        },
        { threshold: 0.1 }
      );
      heroObserver.observe(hero);
    }
  }
});
