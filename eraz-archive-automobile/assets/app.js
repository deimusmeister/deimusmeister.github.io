document.addEventListener("DOMContentLoaded", () => {
  initVehicleGallery();
  initLanguageSystem();
  initDirectoryFilters();
});

const DEFAULT_LANG = "en";
const VALID_LANGS = ["en", "hy", "ru"];
let currentLang = DEFAULT_LANG;
let galleryApi = null;

function getStoredLang() {
  const params = new URLSearchParams(window.location.search);
  const urlLang = params.get("lang");
  if (urlLang && VALID_LANGS.includes(urlLang)) {
    try {
      localStorage.setItem("eraz_lang", urlLang);
    } catch (_) {}
    return urlLang;
  }
  try {
    const saved = localStorage.getItem("eraz_lang");
    if (saved && VALID_LANGS.includes(saved)) return saved;
  } catch (_) {}
  return DEFAULT_LANG;
}

function initLanguageSystem() {
  currentLang = getStoredLang();
  const buttons = Array.from(document.querySelectorAll("[data-lang-btn]"));
  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const lang = btn.dataset.langBtn;
      if (lang && VALID_LANGS.includes(lang)) {
        setLanguage(lang);
      }
    });
  });
  applyLanguage(currentLang);
}

function setLanguage(lang) {
  currentLang = VALID_LANGS.includes(lang) ? lang : DEFAULT_LANG;
  try {
    localStorage.setItem("eraz_lang", currentLang);
  } catch (_) {}
  applyLanguage(currentLang);
}

function applyLanguage(lang) {
  const bundle = window.ERAZ_I18N;
  if (!bundle) return;

  const ui = bundle.ui[lang] || bundle.ui[DEFAULT_LANG];
  const families = bundle.families || {};
  const vehicles = bundle.vehicles || [];
  const bySlug = Object.fromEntries(vehicles.map((v) => [v.slug, v]));

  document.documentElement.lang = lang;

  document.querySelectorAll("[data-lang-btn]").forEach((btn) => {
    const isActive = btn.dataset.langBtn === lang;
    btn.classList.toggle("active", isActive);
    btn.setAttribute("aria-pressed", isActive ? "true" : "false");
  });

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.dataset.i18n;
    if (ui[key] !== undefined) {
      el.textContent = ui[key];
    }
  });

  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    const key = el.dataset.i18nPlaceholder;
    if (ui[key] !== undefined) {
      el.setAttribute("placeholder", ui[key]);
    }
  });

  const pageType = document.body.dataset.pageType;
  if (pageType === "welcome") {
    document.title = ui.title_welcome;
  } else if (pageType === "vehicles") {
    document.title = ui.title_vehicles;
  } else if (pageType === "history") {
    document.title = ui.title_history;
  } else if (pageType === "vehicle") {
    const slug = document.body.dataset.vehicleSlug;
    const v = bySlug[slug];
    if (v) {
      document.title = `${v.name[lang]} — ${ui.title_vehicle_suffix}`;
    }
  }

  document.querySelectorAll("[data-family-count]").forEach((el) => {
    const count = el.dataset.familyCount;
    el.textContent = `${count} ${ui.vehicles_count_word}`;
  });

  document.querySelectorAll("[data-vehicle-slug-item]").forEach((el) => {
    const slug = el.dataset.vehicleSlugItem;
    const v = bySlug[slug];
    if (!v) return;

    const nameEl = el.querySelector("[data-v-name]");
    if (nameEl) nameEl.textContent = v.name[lang];

    const roleEl = el.querySelector("[data-v-role]");
    if (roleEl) roleEl.textContent = v.role[lang];

    const indexEl = el.querySelector("[data-v-index-label]");
    if (indexEl) indexEl.textContent = v.index_label[lang];

    const famEl = el.querySelector("[data-v-family]");
    if (famEl && families[v.family]) famEl.textContent = families[v.family][lang];

    const photoBadge = el.querySelector("[data-v-photo-count]");
    if (photoBadge) {
      const n = Number(photoBadge.dataset.vPhotoCount || 0);
      const word = n === 1 ? ui.photo_singular : ui.photo_plural;
      photoBadge.textContent = `${n} ${word}`;
    }

    const noPhotoEl = el.querySelector("[data-v-no-photo]");
    if (noPhotoEl) {
      noPhotoEl.innerHTML = ui.no_photo_card.replace("\n", "<br>");
    }

    const specTagEl = el.querySelector("[data-v-detailed-specs]");
    if (specTagEl) specTagEl.textContent = ui.tag_detailed_specs;

    const actionEl = el.querySelector("[data-v-action]");
    if (actionEl) {
      const actionKey = actionEl.dataset.vAction;
      if (ui[actionKey] !== undefined) actionEl.textContent = ui[actionKey];
    }
  });

  if (pageType === "history" && bundle.history && bundle.history[lang]) {
    const paras = bundle.history[lang];
    document.querySelectorAll("[data-history-idx]").forEach((el) => {
      const idx = Number(el.dataset.historyIdx);
      if (paras[idx] !== undefined) {
        el.textContent = paras[idx];
      }
    });
  }

  if (pageType === "vehicle") {
    const slug = document.body.dataset.vehicleSlug;
    const v = bySlug[slug];
    if (v) {
      const famLabel = families[v.family] ? families[v.family][lang] : "";
      const total = vehicles.length;

      const bcName = document.getElementById("bc-vehicle-name");
      if (bcName) bcName.textContent = `#${String(v.order).padStart(2, "0")} ${v.name[lang]}`;

      const eyebrow = document.getElementById("detail-eyebrow");
      if (eyebrow) {
        if (lang === "hy") {
          eyebrow.textContent = `${ui.detail_model_prefix} #${String(v.order).padStart(2, "0")} (${total}${ui.detail_of}) • ${famLabel}`;
        } else {
          eyebrow.textContent = `${ui.detail_model_prefix} #${String(v.order).padStart(2, "0")} ${ui.detail_of} ${total} • ${famLabel}`;
        }
      }

      const heading = document.getElementById("detail-heading");
      if (heading) heading.textContent = v.page_heading[lang] || v.name[lang];

      const subtitle = document.getElementById("detail-subtitle");
      if (subtitle) {
        subtitle.textContent = v.year ? `${v.role[lang]} (${v.year})` : v.role[lang];
      }

      const catVal = document.getElementById("spec-val-catalog");
      if (catVal) catVal.textContent = v.index_label[lang];

      const famVal = document.getElementById("spec-val-family");
      if (famVal) famVal.textContent = famLabel;

      v.specs.forEach((s, i) => {
        const lbl = document.getElementById(`spec-label-${i}`);
        const val = document.getElementById(`spec-val-${i}`);
        if (lbl) lbl.textContent = s.label[lang];
        if (val) val.textContent = s.value[lang];
      });

      const noSubLink = document.getElementById("spec-source-no-subpage");
      if (noSubLink) noSubLink.textContent = ui.spec_source_no_subpage;

      const descBox = document.getElementById("detail-description-paras");
      if (descBox && v.description && v.description[lang]) {
        descBox.innerHTML = "";
        v.description[lang]
          .split("\n\n")
          .filter((p) => p.trim())
          .forEach((p) => {
            const pEl = document.createElement("p");
            pEl.textContent = p;
            descBox.appendChild(pEl);
          });
      }

      const factoryNoteEl = document.getElementById("detail-factory-note");
      if (factoryNoteEl && v.factory_note && v.factory_note[lang]) {
        factoryNoteEl.textContent = v.factory_note[lang];
      }

      const idx = vehicles.findIndex((item) => item.slug === slug);
      const prevBtn = document.getElementById("pager-prev");
      if (prevBtn) {
        if (idx > 0) {
          const pv = vehicles[idx - 1];
          prevBtn.textContent = `← #${String(pv.order).padStart(2, "0")} ${pv.name[lang]}`;
        } else {
          prevBtn.textContent = ui.all_vehicles_btn;
        }
      }
      const nextBtn = document.getElementById("pager-next");
      if (nextBtn) {
        if (idx >= 0 && idx + 1 < vehicles.length) {
          const nv = vehicles[idx + 1];
          nextBtn.textContent = `#${String(nv.order).padStart(2, "0")} ${nv.name[lang]} →`;
        } else {
          nextBtn.textContent = ui.back_directory_btn;
        }
      }

      document.querySelectorAll("[data-sidebar-slug]").forEach((el) => {
        const sSlug = el.dataset.sidebarSlug;
        const sv = bySlug[sSlug];
        if (sv) el.textContent = sv.name[lang];
      });

      if (galleryApi) {
        galleryApi.updateCaptions(v.images.map((img) => img.caption[lang]));
      }
    }
  }
}

function initDirectoryFilters() {
  const cardsContainer = document.getElementById("vehicles-grid-view");
  const tableBody = document.getElementById("vehicles-table-body");
  if (!cardsContainer && !tableBody) return;

  const searchInput = document.getElementById("vehicle-search");
  const familyButtons = Array.from(document.querySelectorAll("[data-family-filter]"));
  const photoOnlyCheckbox = document.getElementById("filter-photos-only");
  const viewButtons = Array.from(document.querySelectorAll("[data-view-mode]"));
  const tableWrap = document.getElementById("vehicles-table-view");
  const countLabel = document.getElementById("visible-count");
  const emptyState = document.getElementById("directory-empty");

  const params = new URLSearchParams(window.location.search);
  let activeFamily = params.get("family") || "all";
  let activeView = params.get("view") || "grid";
  if (photoOnlyCheckbox && params.get("photos") === "1") {
    photoOnlyCheckbox.checked = true;
  }

  function applyViewMode(mode) {
    activeView = mode;
    viewButtons.forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.viewMode === mode);
    });
    if (cardsContainer && tableWrap) {
      cardsContainer.classList.toggle("hidden", mode !== "grid");
      tableWrap.classList.toggle("hidden", mode !== "table");
    }
  }

  function applyFilters() {
    const query = (searchInput ? searchInput.value : "").trim().toLowerCase();
    const photosOnly = photoOnlyCheckbox ? photoOnlyCheckbox.checked : false;

    familyButtons.forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.familyFilter === activeFamily);
    });

    const cardItems = Array.from(document.querySelectorAll("[data-vehicle-card]"));
    const rowItems = Array.from(document.querySelectorAll("[data-vehicle-row]"));

    let visibleCount = 0;

    const matchItem = (el) => {
      const fam = el.dataset.family || "";
      const hasPhotos = el.dataset.hasPhotos === "true";
      const hay = (el.dataset.search || "").toLowerCase();

      const famOk = activeFamily === "all" || fam === activeFamily;
      const photoOk = !photosOnly || hasPhotos;
      const textOk = !query || hay.includes(query);
      return famOk && photoOk && textOk;
    };

    cardItems.forEach((card) => {
      const show = matchItem(card);
      card.classList.toggle("hidden", !show);
      if (show) visibleCount += 1;
    });

    rowItems.forEach((row) => {
      const show = matchItem(row);
      row.classList.toggle("hidden", !show);
    });

    if (countLabel) {
      countLabel.textContent = String(visibleCount);
    }
    if (emptyState) {
      emptyState.classList.toggle("hidden", visibleCount > 0);
    }
  }

  familyButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeFamily = btn.dataset.familyFilter || "all";
      applyFilters();
    });
  });

  viewButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      applyViewMode(btn.dataset.viewMode || "grid");
    });
  });

  if (searchInput) {
    searchInput.addEventListener("input", applyFilters);
  }
  if (photoOnlyCheckbox) {
    photoOnlyCheckbox.addEventListener("change", applyFilters);
  }

  applyViewMode(activeView);
  applyFilters();
}

function initVehicleGallery() {
  const mainImg = document.getElementById("gallery-main-img");
  const mainTrigger = document.getElementById("gallery-main-trigger");
  const captionEl = document.getElementById("gallery-caption-text");
  const counterEl = document.getElementById("gallery-counter");
  const thumbButtons = Array.from(document.querySelectorAll("[data-gallery-idx]"));

  if (!mainImg || thumbButtons.length === 0) return;

  const slides = thumbButtons.map((btn) => ({
    url: btn.dataset.url || "",
    caption: btn.dataset.caption || "",
  }));

  let currentIndex = 0;

  function selectSlide(idx) {
    currentIndex = (idx + slides.length) % slides.length;
    const slide = slides[currentIndex];
    mainImg.src = slide.url;
    mainImg.alt = slide.caption;
    if (captionEl) captionEl.textContent = slide.caption;
    if (counterEl) counterEl.textContent = `${currentIndex + 1} / ${slides.length}`;
    thumbButtons.forEach((btn, i) => {
      btn.classList.toggle("active", i === currentIndex);
    });
  }

  thumbButtons.forEach((btn, idx) => {
    btn.addEventListener("click", () => selectSlide(idx));
  });

  const lightbox = document.getElementById("lightbox");
  const lbImg = document.getElementById("lightbox-img");
  const lbCaption = document.getElementById("lightbox-caption");
  const lbClose = document.getElementById("lightbox-close");
  const lbPrev = document.getElementById("lightbox-prev");
  const lbNext = document.getElementById("lightbox-next");

  function openLightbox() {
    if (!lightbox || !lbImg) return;
    const slide = slides[currentIndex];
    lbImg.src = slide.url;
    lbImg.alt = slide.caption;
    if (lbCaption) lbCaption.textContent = `${slide.caption} (${currentIndex + 1}/${slides.length})`;
    lightbox.classList.add("open");
    lightbox.setAttribute("aria-hidden", "false");
  }

  function closeLightbox() {
    if (!lightbox) return;
    lightbox.classList.remove("open");
    lightbox.setAttribute("aria-hidden", "true");
  }

  if (mainTrigger) {
    mainTrigger.addEventListener("click", openLightbox);
  }
  if (lbClose) lbClose.addEventListener("click", closeLightbox);
  if (lbPrev) {
    lbPrev.addEventListener("click", () => {
      selectSlide(currentIndex - 1);
      openLightbox();
    });
  }
  if (lbNext) {
    lbNext.addEventListener("click", () => {
      selectSlide(currentIndex + 1);
      openLightbox();
    });
  }
  if (lightbox) {
    lightbox.addEventListener("click", (e) => {
      if (e.target === lightbox) closeLightbox();
    });
  }
  document.addEventListener("keydown", (e) => {
    if (!lightbox || !lightbox.classList.contains("open")) return;
    if (e.key === "Escape") closeLightbox();
    if (e.key === "ArrowLeft") {
      selectSlide(currentIndex - 1);
      openLightbox();
    }
    if (e.key === "ArrowRight") {
      selectSlide(currentIndex + 1);
      openLightbox();
    }
  });

  galleryApi = {
    updateCaptions(captions) {
      captions.forEach((c, i) => {
        if (slides[i]) slides[i].caption = c;
      });
      const active = slides[currentIndex];
      if (active) {
        mainImg.alt = active.caption;
        if (captionEl) captionEl.textContent = active.caption;
        if (lightbox && lightbox.classList.contains("open") && lbCaption) {
          lbCaption.textContent = `${active.caption} (${currentIndex + 1}/${slides.length})`;
        }
      }
    },
  };
}
