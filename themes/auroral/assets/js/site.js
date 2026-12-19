// Theme toggle, code copy buttons, scrollable tables, TOC highlighting, framed HTML pages,
// model setup buttons, the Resources filter, image zoom and the hero diffraction.
(function () {
  const root = document.documentElement;

  // ----- theme toggle -----
  document.querySelectorAll(".theme-toggle").forEach((btn) => {
    btn.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
      const meta = document.querySelector('meta[name="theme-color"]');
      if (meta) meta.setAttribute("content", next === "light" ? "#eef1f7" : "#0a1022");
    });
  });

  // ----- code blocks: copy button -----
  const copyIcon = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg>';
  const checkIcon = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5 9-10"/></svg>';
  document.querySelectorAll(".prose .highlight").forEach((block) => {
    const code = block.querySelector("pre code");
    if (!code) return;
    const lang = code.getAttribute("data-lang");
    if (lang) block.setAttribute("data-lang", lang);
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "copy-btn";
    btn.setAttribute("aria-label", (document.body.dataset.i18nCopy || "Copy code"));
    btn.innerHTML = copyIcon;
    btn.addEventListener("click", async () => {
      // With line numbers on, only copy the code column.
      const cells = code.querySelectorAll(".lntd:last-child");
      const text = cells.length ? Array.from(cells).map((c) => c.innerText).join("") : code.innerText;
      try {
        await navigator.clipboard.writeText(text.replace(/\n$/, ""));
        btn.innerHTML = checkIcon;
        btn.classList.add("is-done");
        btn.setAttribute("aria-label", (document.body.dataset.i18nCopied || "Copied"));
        setTimeout(() => { btn.innerHTML = copyIcon; btn.classList.remove("is-done"); btn.setAttribute("aria-label", (document.body.dataset.i18nCopy || "Copy code")); }, 1600);
      } catch (e) { /* clipboard blocked: leave the button as is */ }
    });
    block.appendChild(btn);
  });

  // ----- wide tables scroll sideways on small screens -----
  document.querySelectorAll(".prose table").forEach((table) => {
    if (table.parentElement.classList.contains("table-wrap")) return;
    const wrap = document.createElement("div");
    wrap.className = "table-wrap";
    table.parentNode.insertBefore(wrap, table);
    wrap.appendChild(table);
  });

  // ----- table of contents -----
  // Wide screens: the list sits in a sticky sidebar (always open).
  // Narrow screens: it's a collapsible box above the article, closed by default.
  const toc = document.querySelector(".post-toc .toc");
  if (toc) {
    const wide = window.matchMedia("(min-width: 80rem)");
    const syncOpen = () => { toc.open = wide.matches; };
    syncOpen();
    wide.addEventListener?.("change", syncOpen);

    const links = Array.from(toc.querySelectorAll("a[href^='#']")).filter((a) => !a.classList.contains("toc-top"));
    const targets = links
      .map((a) => ({ a, el: document.getElementById(decodeURIComponent(a.getAttribute("href").slice(1))) }))
      .filter((t) => t.el);
    let current = null, ticking = false;
    const update = () => {
      ticking = false;
      const line = Math.min(240, window.innerHeight * 0.3); // a heading counts as current once it passes this line
      let active = null;
      for (const t of targets) {
        if (t.el.getBoundingClientRect().top - line <= 0) active = t; else break;
      }
      // At the very bottom of the page, highlight the last section.
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4 && targets.length) active = targets[targets.length - 1];
      if (active === current) return;
      current?.a.classList.remove("is-active");
      current = active;
      if (!current) return;
      current.a.classList.add("is-active");
      // Keep the highlighted entry visible inside a long, scrollable list.
      if (wide.matches && toc.scrollHeight > toc.clientHeight) {
        const top = current.a.offsetTop - toc.offsetTop;
        if (top < toc.scrollTop + 24 || top > toc.scrollTop + toc.clientHeight - 48) {
          toc.scrollTo({ top: Math.max(0, top - toc.clientHeight / 3), behavior: "smooth" });
        }
      }
    };
    window.addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  }

  // ----- citations: preview the reference on hover or focus -----
  const cites = document.querySelectorAll(".cite-ref");
  if (cites.length) {
    const pop = document.createElement("div");
    pop.className = "cite-pop";
    pop.setAttribute("role", "tooltip");
    pop.id = "cite-pop";
    pop.hidden = true;
    document.body.appendChild(pop);
    let hideTimer;
    const show = (link) => {
      const item = document.getElementById(decodeURIComponent(link.getAttribute("href").slice(1)));
      if (!item) return;
      clearTimeout(hideTimer);
      pop.innerHTML = item.innerHTML;
      pop.hidden = false;
      link.setAttribute("aria-describedby", "cite-pop");
      const r = link.getBoundingClientRect();
      const w = pop.offsetWidth, h = pop.offsetHeight;
      let left = r.left + window.scrollX + r.width / 2 - w / 2;
      left = Math.max(window.scrollX + 16, Math.min(left, window.scrollX + document.documentElement.clientWidth - w - 16));
      let top = r.bottom + window.scrollY + 8;
      if (r.bottom + h + 16 > window.innerHeight) top = r.top + window.scrollY - h - 8;
      pop.style.left = left + "px";
      pop.style.top = top + "px";
    };
    const hide = () => { hideTimer = setTimeout(() => { pop.hidden = true; }, 120); };
    cites.forEach((link) => {
      link.addEventListener("mouseenter", () => show(link));
      link.addEventListener("focus", () => show(link));
      link.addEventListener("mouseleave", hide);
      link.addEventListener("blur", hide);
    });
    pop.addEventListener("mouseenter", () => clearTimeout(hideTimer));
    pop.addEventListener("mouseleave", hide);
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") pop.hidden = true; });
  }

  // ----- header height, for frames that fill the window below the header -----
  const header = document.querySelector(".site-header");
  const headerHeight = () => (header ? header.offsetHeight : 0);
  if (header) {
    const setHeaderVar = () => root.style.setProperty("--header-h", headerHeight() + "px");
    setHeaderVar();
    if ("ResizeObserver" in window) new ResizeObserver(setHeaderVar).observe(header);
  }

  // ----- HTML pages in frames (interactive posts and {{< embed >}}) -----
  // Fit the frame to its page and pass the colour theme on. Pages on other sites can't be
  // reached from here and are left alone.
  document.querySelectorAll("iframe.html-frame").forEach((frame) => {
    const fixed = frame.hasAttribute("data-fixed-height");
    let stop = () => {};
    const setup = () => {
      stop();
      let doc;
      try { doc = frame.contentDocument; } catch (e) { return; } // page on another site: leave it alone
      if (!doc || !doc.documentElement || doc.URL === "about:blank") return;
      const html = doc.documentElement;

      // Pages that style :root[data-theme="dark"|"light"] follow the site's theme toggle.
      const syncTheme = () => html.setAttribute("data-theme", root.getAttribute("data-theme") || "dark");
      syncTheme();
      const themeWatch = new MutationObserver(syncTheme);
      themeWatch.observe(root, { attributes: true, attributeFilter: ["data-theme"] });

      doc.addEventListener("click", (e) => {
        const a = e.target.closest && e.target.closest("a[href]");
        if (!a || a.target) return;
        const samePage = a.origin === doc.location.origin && a.pathname === doc.location.pathname && a.search === doc.location.search;
        // Links that leave the page open in the whole window, not inside the frame.
        if (!samePage) { a.target = "_top"; return; }
        // A frame that grows to fit has no scrollbar of its own, so #links inside it scroll the window.
        if (!fixed && a.hash) {
          const id = decodeURIComponent(a.hash.slice(1));
          const el = doc.getElementById(id) || doc.getElementsByName(id)[0];
          if (!el) return;
          e.preventDefault();
          const y = frame.getBoundingClientRect().top + el.getBoundingClientRect().top + window.scrollY - headerHeight() - 12;
          window.scrollTo({ top: y, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
        }
      });

      let sizeWatch = null;
      if (!fixed) {
        const fit = () => {
          const border = frame.offsetHeight - frame.clientHeight;
          const h = Math.ceil(Math.max(html.offsetHeight, doc.body ? doc.body.scrollHeight : 0));
          if (h > 0 && Math.abs(h - frame.clientHeight) > 1) frame.style.height = h + border + "px";
        };
        fit();
        sizeWatch = new ResizeObserver(fit);
        sizeWatch.observe(html);
        if (doc.body) sizeWatch.observe(doc.body);
      }
      stop = () => { themeWatch.disconnect(); sizeWatch?.disconnect(); };
    };
    frame.addEventListener("load", setup);
    // The frame may have finished loading before this script ran.
    try { if (frame.contentDocument?.readyState === "complete") setup(); } catch (e) {}
  });

  // ----- {{< embed width="full" >}}: stretch to the window's width wherever the column sits -----
  const fullEmbeds = document.querySelectorAll(".embed--full, .stl--full");
  if (fullEmbeds.length) {
    const place = () => fullEmbeds.forEach((el) => {
      el.style.marginLeft = "0px";
      el.style.width = "auto";
      const rem = parseFloat(getComputedStyle(root).fontSize) || 16;
      const gutter = Math.min(2.5 * rem, Math.max(rem, 0.04 * window.innerWidth)); // --gutter
      const left = el.getBoundingClientRect().left;
      const width = document.documentElement.clientWidth - 2 * gutter;
      el.style.marginLeft = gutter - left + "px";
      el.style.width = width + "px";
    });
    place();
    window.addEventListener("resize", place, { passive: true });
  }

  // ----- home page model setups: buttons that fold each model's details open -----
  // One model open per machine; clicking the open one folds it away again.
  document.querySelectorAll("[data-llama-group]").forEach((group) => {
    const buttons = Array.from(group.querySelectorAll(".llama-model"));
    const paneOf = (b) => document.getElementById(b.getAttribute("aria-controls"));
    const setOpen = (btn, open) => {
      const pane = paneOf(btn);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      if (!pane) return;
      if (open) {
        pane.classList.remove("is-closing");
        pane.classList.add("is-open");
        pane.inert = false;
      } else if (pane.classList.contains("is-open")) {
        pane.classList.remove("is-open");
        pane.classList.add("is-closing"); // stays visible while it folds
        pane.inert = true;
        const done = () => pane.classList.remove("is-closing");
        pane.addEventListener("transitionend", done, { once: true });
        setTimeout(done, 400);
      } else {
        pane.inert = true;
      }
    };
    buttons.forEach((b) => setOpen(b, false));
    group.classList.add("is-enhanced");
    buttons.forEach((btn) => btn.addEventListener("click", () => {
      const opening = btn.getAttribute("aria-expanded") !== "true";
      buttons.forEach((b) => { if (b !== btn) setOpen(b, false); });
      setOpen(btn, opening);
    }));
  });

  // ----- Resources page: category chips and text filter -----
  const res = document.querySelector("[data-resources]");
  if (res) {
    const chips = Array.from(res.querySelectorAll(".resource-cat"));
    const groups = Array.from(res.querySelectorAll(".resource-group"));
    const input = res.querySelector(".resource-search input");
    const none = res.querySelector(".resource-none");
    let cat = "";
    const apply = () => {
      const terms = (input?.value || "").toLowerCase().split(/\s+/).filter(Boolean);
      let shown = 0;
      groups.forEach((g) => {
        let n = 0;
        if (!cat || g.dataset.cat === cat) {
          g.querySelectorAll(".resource").forEach((item) => {
            const text = item.textContent.toLowerCase() + " " + (item.querySelector("a")?.href || "").toLowerCase();
            const ok = terms.every((t) => text.includes(t));
            item.hidden = !ok;
            if (ok) n++;
          });
        }
        g.hidden = n === 0;
        shown += n;
      });
      chips.forEach((c) => c.setAttribute("aria-pressed", c.dataset.cat === cat ? "true" : "false"));
      if (none) none.hidden = shown > 0;
    };
    const fromHash = () => {
      const h = decodeURIComponent(location.hash.slice(1));
      cat = chips.some((c) => c.dataset.cat === h && h) ? h : "";
      apply();
    };
    chips.forEach((c) => c.addEventListener("click", () => {
      cat = c.dataset.cat === cat ? "" : c.dataset.cat;
      history.replaceState(null, "", cat ? "#" + cat : location.pathname + location.search);
      apply();
    }));
    input?.addEventListener("input", apply);
    window.addEventListener("hashchange", fromHash);
    fromHash();
    if (cat) window.scrollTo(0, 0); // the chips already show the group; don't jump past them
  }

  // ----- images in posts: click to enlarge, click again (or Esc, or scroll) to put back -----
  // The picture grows out of its place in the page and shrinks back into it (FLIP-style
  // transform on a fixed copy), so only transform and opacity animate.
  const zoomables = Array.from(document.querySelectorAll(".prose img, .post-cover img"))
    .filter((img) => !img.closest("a, .mt-svg, .no-zoom"));
  if (zoomables.length) {
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
    const backdrop = document.createElement("div");
    backdrop.className = "zoom-backdrop";
    document.body.appendChild(backdrop);
    let cur = null; // { img, clone, base, closing }

    const transformFor = (base, r) =>
      `translate(${r.left - base.left}px, ${r.top - base.top}px) scale(${r.width / base.width})`;

    const bigRect = (img, base) => {
      const vw = document.documentElement.clientWidth, vh = window.innerHeight;
      const margin = Math.min(48, Math.max(12, Math.min(vw, vh) * 0.04));
      const ratio = base.width / base.height;
      const isSvg = /\.svg(\?|#|$)/i.test(img.currentSrc || img.src);
      // Don't blow a small bitmap up far past its real size; vector images can grow freely.
      const cap = isSvg || !img.naturalWidth ? Infinity : Math.max(img.naturalWidth, base.width * 1.75);
      const w = Math.min(vw - 2 * margin, (vh - 2 * margin) * ratio, cap);
      const h = w / ratio;
      return { left: (vw - w) / 2, top: (vh - h) / 2, width: w, height: h };
    };

    const finish = () => {
      if (!cur) return;
      cancelAnimationFrame(cur.raf);
      backdrop.classList.remove("is-closing");
      cur.clone.remove();
      cur.img.classList.remove("is-zoom-source");
      document.body.classList.remove("is-zoomed");
      cur = null;
    };

    // Closing is driven frame by frame: each frame aims at where the original is *now*, so
    // when the page scrolls the picture travels with it instead of chasing a stale spot.
    const ease = (t) => 1 - Math.pow(1 - t, 3); // ease-out cubic
    const close = () => {
      if (!cur || cur.closing) return;
      cur.closing = true;
      const { img, clone, base } = cur;
      // Start from wherever the picture is right now (it may still be opening).
      const m = new DOMMatrixReadOnly(getComputedStyle(clone).transform === "none" ? undefined : getComputedStyle(clone).transform);
      const from = { x: m.e, y: m.f, s: m.a || 1 };
      clone.style.transition = "box-shadow .3s ease";
      clone.classList.remove("is-on");
      backdrop.classList.add("is-closing");
      backdrop.classList.remove("is-on");
      const dur = reduce.matches ? 1 : 340;
      const t0 = performance.now();
      const step = (now) => {
        if (!cur || cur.clone !== clone) return;
        const t = Math.min(1, (now - t0) / dur);
        const k = ease(t);
        const r = img.getBoundingClientRect();
        const to = { x: r.left - base.left, y: r.top - base.top, s: r.width / base.width };
        const x = from.x + (to.x - from.x) * k;
        const y = from.y + (to.y - from.y) * k;
        const s = from.s + (to.s - from.s) * k;
        clone.style.transform = `translate(${x}px, ${y}px) scale(${s})`;
        if (t < 1) cur.raf = requestAnimationFrame(step);
        else finish();
      };
      cur.raf = requestAnimationFrame(step);
    };

    const open = (img) => {
      if (cur) finish();
      backdrop.classList.remove("is-closing");
      const base = img.getBoundingClientRect();
      if (!base.width || !base.height) return;
      const clone = img.cloneNode(false);
      clone.removeAttribute("loading");
      clone.removeAttribute("id");
      clone.removeAttribute("tabindex");
      clone.className = "zoom-clone";
      clone.alt = img.alt;
      Object.assign(clone.style, {
        left: base.left + "px", top: base.top + "px",
        width: base.width + "px", height: base.height + "px",
      });
      document.body.appendChild(clone);
      img.classList.add("is-zoom-source");
      document.body.classList.add("is-zoomed");
      cur = { img, clone, base, closing: false, scrollY: window.scrollY };
      clone.getBoundingClientRect(); // commit the start position before animating
      requestAnimationFrame(() => {
        backdrop.classList.add("is-on");
        clone.classList.add("is-on");
        clone.style.transform = transformFor(base, bigRect(img, base));
      });
      clone.addEventListener("click", close);
    };

    zoomables.forEach((img) => {
      img.classList.add("is-zoomable");
      img.tabIndex = 0;
      img.addEventListener("click", () => open(img));
      img.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(img); }
      });
    });
    backdrop.addEventListener("click", close);
    document.addEventListener("keydown", (e) => {
      if (cur && (e.key === "Escape" || ((e.key === "Enter" || e.key === " ") && document.activeElement === cur.img))) {
        if (e.key !== "Escape") e.stopImmediatePropagation();
        e.preventDefault();
        const img = cur.img;
        close();
        img.focus({ preventScroll: true });
      }
    }, true);
    window.addEventListener("scroll", () => {
      if (cur && !cur.closing && Math.abs(window.scrollY - cur.scrollY) > 40) close();
    }, { passive: true });
    window.addEventListener("resize", () => {
      if (cur && !cur.closing) cur.clone.style.transform = transformFor(cur.base, bigRect(cur.img, cur.base));
    }, { passive: true });
  }

  // ----- hero title: colour fringes follow the pointer a little -----
  const title = document.querySelector(".hero-title");
  const fine = window.matchMedia("(pointer: fine)").matches;
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (title && fine && !calm) {
    let frame = 0;
    window.addEventListener("pointermove", (e) => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const r = title.getBoundingClientRect();
        const dx = (e.clientX - (r.left + r.width / 2)) / window.innerWidth;
        const dy = (e.clientY - (r.top + r.height / 2)) / window.innerHeight;
        title.style.setProperty("--dx", (dx * 7).toFixed(2) + "px");
        title.style.setProperty("--dy", (dy * 4).toFixed(2) + "px");
      });
    }, { passive: true });
  }
})();
