/* Istoria României — front-end interactions (no dependencies). */
(() => {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const VIEWS = ["home", "chapters", "games", "quizzes", "achievements", "profile"];
  const CHECK_ICON = $("#tpl-icon-check").innerHTML;
  const STATUS = {
    complete: "Lectură completă",
    "in-progress": "În curs",
    "not-started": "Neînceput",
  };

  const escapeHTML = (s) =>
    String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

  async function api(path, options) {
    const res = await fetch(path, options);
    if (!res.ok) throw new Error(`${res.status} ${path}`);
    return res.json();
  }

  /* ------------------------------------------------------------------
     Toast
     ------------------------------------------------------------------ */
  const toastEl = $(".toast");
  let toastTimer;
  function toast(message) {
    toastEl.innerHTML = `${CHECK_ICON}<span>${escapeHTML(message)}</span>`;
    toastEl.hidden = false;
    toastEl.style.animation = "none";
    void toastEl.offsetWidth; // restart the entry animation
    toastEl.style.animation = "";
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => (toastEl.hidden = true), 2800);
  }

  /* ------------------------------------------------------------------
     Sliding "liquid" indicators (filter pills + mobile bottom nav)
     ------------------------------------------------------------------ */
  function moveIndicator(container, indicatorSel, activeSel) {
    const indicator = $(indicatorSel, container);
    const active = $(activeSel, container);
    if (!indicator || !active || !container.offsetParent) return;
    indicator.style.width = `${active.offsetWidth}px`;
    indicator.style.transform = `translateX(${active.offsetLeft}px)`;
  }
  const syncIndicators = () => {
    $$(".pills").forEach((p) => moveIndicator(p, ".pills__indicator", ".pill.is-active"));
    moveIndicator($(".bottom-nav"), ".bottom-nav__indicator", ".bottom-nav__item.is-active");
  };
  window.addEventListener("resize", syncIndicators);
  document.fonts?.ready.then(syncIndicators);

  /* ------------------------------------------------------------------
     View switching
     ------------------------------------------------------------------ */
  function showView(name, { scroll = true } = {}) {
    if (!VIEWS.includes(name)) name = "home";
    $$("[data-panel]").forEach((panel) => {
      const on = panel.dataset.panel === name;
      panel.hidden = !on;
      panel.classList.toggle("is-active", on);
    });
    $$(".nav__item, .bottom-nav__item").forEach((link) => {
      const on = link.dataset.view === name;
      link.classList.toggle("is-active", on);
      if (on) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    });
    if (location.hash.slice(1) !== name) history.replaceState(null, "", `#${name}`);
    if (scroll) window.scrollTo({ top: 0, behavior: "smooth" });
    if (name === "quizzes") Quiz.start();
    requestAnimationFrame(syncIndicators);
  }

  document.addEventListener("click", (e) => {
    const link = e.target.closest("[data-view]");
    if (!link) return;
    e.preventDefault();
    closePopovers();
    showView(link.dataset.view);
  });
  window.addEventListener("hashchange", () => showView(location.hash.slice(1)));

  /* ------------------------------------------------------------------
     Chapter cards: status rendering + era filters
     ------------------------------------------------------------------ */
  function renderStatus(card) {
    const progress = Number(card.dataset.progress);
    const kind = progress >= 100 ? "complete" : progress > 0 ? "in-progress" : "not-started";
    const slot = $("[data-status]", card);
    card.dataset.statusKind = kind;
    card.classList.toggle("is-active", kind === "in-progress");
    if (kind === "complete") {
      slot.innerHTML = `<span class="status-check">${CHECK_ICON}</span><span class="status-label">${STATUS[kind]}</span>`;
    } else if (kind === "in-progress") {
      slot.innerHTML = `<span class="progress status-bar" style="--value:${progress}%"><span class="progress__fill"></span></span><span class="status-label">${STATUS[kind]}</span>`;
    } else {
      slot.innerHTML = `<span class="status-ring"></span><span class="status-label">${STATUS[kind]}</span>`;
    }
  }
  $$(".chapter-card").forEach(renderStatus);

  $$(".pills").forEach((group) => {
    group.addEventListener("click", (e) => {
      const pill = e.target.closest(".pill");
      if (!pill) return;
      $$(".pill", group).forEach((p) => {
        const on = p === pill;
        p.classList.toggle("is-active", on);
        p.setAttribute("aria-selected", on);
      });
      moveIndicator(group, ".pills__indicator", ".pill.is-active");

      const filter = pill.dataset.filter;
      let i = 0;
      $$(".chapter-card", $(group.dataset.target)).forEach((card) => {
        const show = filter === "all" || card.dataset.era === filter;
        card.classList.toggle("is-hidden", !show);
        if (show) {
          card.style.setProperty("--i", i++);
          card.style.animation = "none";
          void card.offsetWidth;
          card.style.animation = "";
        }
      });
    });
  });

  // Cursor-following specular highlight on cards
  document.addEventListener("pointermove", (e) => {
    const card = e.target.closest?.(".chapter-card, .game-card");
    if (!card) return;
    const r = card.getBoundingClientRect();
    card.style.setProperty("--mx", `${e.clientX - r.left}px`);
    card.style.setProperty("--my", `${e.clientY - r.top}px`);
  });

  /* ------------------------------------------------------------------
     Chapter modal
     ------------------------------------------------------------------ */
  const modal = $(".modal");
  const m = Object.fromEntries($$("[data-m]", modal).map((el) => [el.dataset.m, el]));
  const ERA_LABEL = Object.fromEntries($$(".pill", $(".pills")).map((p) => [p.dataset.filter, p.textContent.trim()]));
  const completeLabel = m.complete.lastChild;
  let lastFocus = null;
  let currentChapter = null;

  function fillModal(ch) {
    currentChapter = ch;
    m.image.src = ch.image;
    m.image.alt = ch.title;
    m.num.textContent = ch.id;
    m.eyebrow.textContent = `Capitolul ${ch.id} · ${ERA_LABEL[ch.era] || ""}`;
    m.title.textContent = ch.title;
    m.dates.textContent = ch.dates;
    m.progress.style.setProperty("--value", `${ch.progress}%`);
    m.progressLabel.textContent = ch.progress >= 100 ? "Lectură completă" : `${ch.progress}% citit`;
    m.body.innerHTML = ch.body.map((p) => `<p>${escapeHTML(p)}</p>`).join("");
    m.facts.innerHTML = ch.facts.map((f) => `<li>${escapeHTML(f)}</li>`).join("");
    m.complete.disabled = ch.progress >= 100;
    completeLabel.textContent = ch.progress >= 100 ? " Capitol încheiat" : " Marchează ca citit";
  }

  async function openChapter(id) {
    lastFocus = document.activeElement;
    try {
      fillModal(await api(`/api/chapters/${id}`));
    } catch {
      toast("Capitolul nu a putut fi încărcat.");
      return;
    }
    modal.hidden = false;
    modal.classList.remove("is-closing");
    document.body.style.overflow = "hidden";
    $(".modal__close", modal).focus({ preventScroll: true });
  }

  function closeModal() {
    if (modal.hidden || modal.classList.contains("is-closing")) return;
    modal.classList.add("is-closing");
    setTimeout(() => {
      modal.hidden = true;
      modal.classList.remove("is-closing");
      document.body.style.overflow = "";
      lastFocus?.focus({ preventScroll: true });
    }, 240);
  }

  modal.addEventListener("click", (e) => {
    if (e.target.closest("[data-close]")) closeModal();
  });
  modal.addEventListener("keydown", (e) => {
    if (e.key !== "Tab") return;
    const focusables = $$("button:not([disabled]), [href]", modal).filter((el) => el.offsetParent);
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });

  m.complete.addEventListener("click", async () => {
    if (!currentChapter) return;
    m.complete.disabled = true;
    try {
      const { chapter, reading_progress } = await api(`/api/chapters/${currentChapter.id}/progress`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ progress: 100 }),
      });
      fillModal(chapter);
      $$(`.chapter-card[data-chapter="${chapter.id}"]`).forEach((card) => {
        card.dataset.progress = chapter.progress;
        renderStatus(card);
      });
      $$("[data-reading]").forEach((bar) => bar.style.setProperty("--value", `${reading_progress}%`));
      $$("[data-reading-value]").forEach((el) => (el.textContent = `${reading_progress}%`));
      toast(`„${chapter.title}” a fost marcat ca citit.`);
    } catch {
      m.complete.disabled = false;
      toast("Progresul nu a putut fi salvat.");
    }
  });

  document.addEventListener("click", (e) => {
    const trigger = e.target.closest("[data-chapter]");
    if (trigger && !modal.contains(trigger)) openChapter(trigger.dataset.chapter);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { closeModal(); closePopovers(); }
    const card = e.target.closest?.(".chapter-card");
    if (card && (e.key === "Enter" || e.key === " ")) {
      e.preventDefault();
      openChapter(card.dataset.chapter);
    }
  });

  /* ------------------------------------------------------------------
     Games
     ------------------------------------------------------------------ */
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-game]");
    if (!btn) return;
    if (btn.dataset.game === "quiz") showView("quizzes");
    else toast(`„${btn.dataset.title}” va fi disponibil în curând.`);
  });

  /* ------------------------------------------------------------------
     Search + notifications popovers
     ------------------------------------------------------------------ */
  const search = $(".search");
  const searchInput = $(".search__input");
  const results = $(".search__results");
  const notifToggle = $("[data-notif-toggle]");
  const notifPanel = $(".notif__panel");
  let searchTimer;
  let lastQuery = "";

  function closePopovers() {
    results.hidden = true;
    notifPanel.hidden = true;
    notifToggle.setAttribute("aria-expanded", "false");
    if (!searchInput.value) search.classList.remove("is-open");
  }

  $(".search__toggle").addEventListener("click", () => {
    search.classList.add("is-open");
    searchInput.focus();
  });

  async function runSearch(q) {
    lastQuery = q;
    if (q.length < 2) { results.hidden = true; return; }
    let items = [];
    try { items = await api(`/api/search?q=${encodeURIComponent(q)}`); } catch { /* show empty state */ }
    if (q !== lastQuery) return; // a newer query is already in flight
    results.innerHTML = items.length
      ? `<p class="popover__title">Rezultate</p>` +
        items.map((r) => `
          <button type="button" role="option" data-${r.type === "chapter" ? "chapter" : "result-game"}="${escapeHTML(r.id)}" data-title="${escapeHTML(r.title)}">
            <span class="res-icon">${r.type === "chapter" ? r.id : "★"}</span>
            <span><strong>${escapeHTML(r.title)}</strong><small>${r.type === "chapter" ? "Capitol" : "Joc"} · ${escapeHTML(r.subtitle)}</small></span>
          </button>`).join("")
      : `<p class="search__empty">Niciun rezultat pentru „${escapeHTML(q)}”.</p>`;
    results.hidden = false;
  }

  searchInput.addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => runSearch(searchInput.value.trim()), 160);
  });
  searchInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") $("button", results)?.click();
  });
  results.addEventListener("click", (e) => {
    const game = e.target.closest("[data-result-game]");
    if (game) {
      showView("games");
      toast(`„${game.dataset.title}” va fi disponibil în curând.`);
    }
    searchInput.value = "";
    closePopovers();
  });

  notifToggle.addEventListener("click", (e) => {
    e.stopPropagation();
    const open = notifPanel.hidden;
    closePopovers();
    notifPanel.hidden = !open;
    notifToggle.setAttribute("aria-expanded", String(open));
    $(".icon-btn__dot", notifToggle)?.remove();
  });

  document.addEventListener("click", (e) => {
    if (!e.target.closest(".search, .notif")) closePopovers();
  });

  /* ------------------------------------------------------------------
     Quiz
     ------------------------------------------------------------------ */
  const Quiz = (() => {
    const root = $(".quiz");
    let questions = null;
    let index = 0;
    let score = 0;

    async function start() {
      if (questions) return;
      try {
        questions = await api("/api/quiz");
      } catch {
        root.innerHTML = `<p class="quiz__loading">Întrebările nu au putut fi încărcate.</p>`;
        return;
      }
      render();
    }

    function render() {
      if (index >= questions.length) return renderResult();
      const q = questions[index];
      const dots = questions.map((_, i) => `<i class="${i < index ? "is-done" : i === index ? "is-now" : ""}"></i>`).join("");
      root.innerHTML = `
        <div class="quiz__top"><span class="quiz__count">Întrebarea ${index + 1} din ${questions.length}</span><span class="quiz__dots">${dots}</span></div>
        <h2 class="quiz__question">${escapeHTML(q.question)}</h2>
        <div class="quiz__options">
          ${q.options.map((o, i) => `<button class="quiz__option" type="button" data-i="${i}"><span class="quiz__letter">${"ABCD"[i]}</span>${escapeHTML(o)}</button>`).join("")}
        </div>
        <div class="quiz__foot"></div>`;
    }

    function renderResult() {
      const pct = Math.round((score / questions.length) * 100);
      const msg = pct === 100 ? "Scor perfect! Ești un adevărat cronicar."
        : pct >= 60 ? "Foarte bine! Mai citește un capitol și revino."
        : "Un început bun — capitolele te așteaptă.";
      root.innerHTML = `
        <div class="quiz__result">
          <div class="quiz__score" style="--pct:${pct}"><span>${score}/${questions.length}</span></div>
          <h2 class="quiz__question">${msg}</h2>
          <p>Ai răspuns corect la ${score} din ${questions.length} întrebări.</p>
          <button class="btn-gold" type="button" data-quiz-restart>Joacă din nou</button>
        </div>`;
    }

    root.addEventListener("click", (e) => {
      if (e.target.closest("[data-quiz-restart]")) { index = 0; score = 0; return render(); }
      if (e.target.closest("[data-quiz-next]")) { index++; return render(); }
      const opt = e.target.closest(".quiz__option");
      if (!opt || opt.disabled) return;
      const answer = questions[index].answer;
      const picked = Number(opt.dataset.i);
      if (picked === answer) score++;
      $$(".quiz__option", root).forEach((b) => {
        b.disabled = true;
        if (Number(b.dataset.i) === answer) b.classList.add("is-correct");
      });
      if (picked !== answer) opt.classList.add("is-wrong");
      const last = index === questions.length - 1;
      $(".quiz__foot", root).innerHTML =
        `<button class="btn-gold" type="button" data-quiz-next>${last ? "Vezi rezultatul" : "Următoarea"} ` +
        `<svg class="icon icon--sm" viewBox="0 0 24 24" aria-hidden="true"><path d="m9.5 6 6 6-6 6"/></svg></button>`;
    });

    return { start };
  })();

  /* ------------------------------------------------------------------
     Boot
     ------------------------------------------------------------------ */
  showView(location.hash.slice(1) || "home", { scroll: false });
  // Animate the reading bar in from zero on first load
  $$("[data-reading]").forEach((bar) => {
    const value = bar.style.getPropertyValue("--value");
    bar.style.setProperty("--value", "0%");
    requestAnimationFrame(() => requestAnimationFrame(() => bar.style.setProperty("--value", value)));
  });
})();
