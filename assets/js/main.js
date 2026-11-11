/* Prime Edge Info Solutions — interactions (no dependencies) */
(() => {
  "use strict";

  const doc = document.documentElement;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

  const store = {
    get(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { sessionStorage.setItem(k, v); } catch (e) { /* storage blocked */ } }
  };

  /* ---------- loader ---------- */
  const loader = $(".loader");
  const started = performance.now();
  const seen = store.get("pe-seen") === "1";
  if (loader && (seen || reduceMotion)) loader.classList.add("is-quick");
  const minShow = reduceMotion ? 0 : seen ? 350 : 1500;
  let loaderDone = false;
  function hideLoader() {
    if (loaderDone) return;
    loaderDone = true;
    const wait = Math.max(0, minShow - (performance.now() - started));
    setTimeout(() => {
      if (loader) loader.classList.add("is-done");
      document.body.classList.remove("is-locked");
      store.set("pe-seen", "1");
      window.dispatchEvent(new CustomEvent("pe:ready"));
      startReveals();
    }, wait);
  }
  if (document.readyState === "complete") hideLoader();
  else window.addEventListener("load", hideLoader, { once: true });
  setTimeout(hideLoader, 4500); // never trap the visitor behind the loader

  /* ---------- page transitions ---------- */
  const veil = $(".page-veil");
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[href]");
    if (!a || !veil || reduceMotion) return;
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (a.target && a.target !== "_self") return;
    if (a.hasAttribute("download")) return;
    const url = new URL(a.href, location.href);
    if (url.origin !== location.origin) return;
    if (url.pathname === location.pathname && url.hash) return;
    if (!/(\.html?|\/)$/.test(url.pathname)) return;
    e.preventDefault();
    veil.classList.add("is-on");
    setTimeout(() => { location.href = url.href; }, 380);
  });
  window.addEventListener("pageshow", (e) => { if (e.persisted && veil) veil.classList.remove("is-on"); });

  /* ---------- header, progress, back to top ---------- */
  const header = $(".site-header");
  const bar = $(".progress span");
  const toTop = $(".to-top");
  let lastY = window.scrollY;
  function onScroll() {
    const y = window.scrollY;
    const max = doc.scrollHeight - window.innerHeight;
    const p = max > 0 ? clamp(y / max) : 0;
    if (bar) bar.style.transform = `scaleX(${p})`;
    if (header) {
      header.classList.toggle("is-scrolled", y > 12);
      const navOpen = doc.classList.contains("nav-open");
      header.classList.toggle("is-hidden", !navOpen && y > 520 && y > lastY + 2);
      if (y < lastY - 2) header.classList.remove("is-hidden");
    }
    if (toTop) { toTop.classList.toggle("is-on", y > 700); toTop.style.setProperty("--p", p.toFixed(3)); }
    lastY = y;
    updateStages();
    updateStatements();
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  if (toTop) toTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" }));

  /* ---------- mobile drawer ---------- */
  const burger = $(".burger");
  const drawer = $(".drawer");
  function setNav(open) {
    doc.classList.toggle("nav-open", open);
    if (burger) { burger.setAttribute("aria-expanded", String(open)); burger.setAttribute("aria-label", open ? "Close menu" : "Open menu"); }
    if (drawer) drawer.setAttribute("aria-hidden", String(!open));
    document.body.classList.toggle("is-locked", open);
    if (open && header) header.classList.remove("is-hidden");
  }
  if (burger) burger.addEventListener("click", () => setNav(!doc.classList.contains("nav-open")));
  if (drawer) $$("a", drawer).forEach((a, i) => { a.style.transitionDelay = `${80 + i * 35}ms`; a.addEventListener("click", () => setNav(false)); });
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    setNav(false);
    $$(".nav__item.is-open").forEach((n) => { n.classList.remove("is-open"); const b = $("button", n); if (b) b.setAttribute("aria-expanded", "false"); });
  });
  window.matchMedia("(min-width: 1025px)").addEventListener("change", (m) => { if (m.matches) setNav(false); });

  /* desktop dropdown (click / keyboard support in addition to hover) */
  $$(".nav__item--dd").forEach((item) => {
    const btn = $("button", item);
    if (!btn) return;
    btn.addEventListener("click", () => {
      const open = !item.classList.contains("is-open");
      item.classList.toggle("is-open", open);
      btn.setAttribute("aria-expanded", String(open));
    });
    item.addEventListener("mouseleave", () => { item.classList.remove("is-open"); btn.setAttribute("aria-expanded", "false"); });
    item.addEventListener("focusout", (e) => { if (!item.contains(e.relatedTarget)) { item.classList.remove("is-open"); btn.setAttribute("aria-expanded", "false"); } });
  });

  /* ---------- split headline words ---------- */
  $$(".split-words").forEach((el) => {
    let i = 0;
    const walk = (node) => {
      Array.from(node.childNodes).forEach((n) => {
        if (n.nodeType === 3) {
          const frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach((part) => {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            const w = document.createElement("span"); w.className = "wd";
            const s = document.createElement("span"); s.textContent = part; s.style.setProperty("--i", i++);
            w.appendChild(s); frag.appendChild(w);
          });
          n.replaceWith(frag);
        } else if (n.nodeType === 1 && !n.classList.contains("wd")) {
          if (n.classList.contains("grad-text")) {
            const w = document.createElement("span"); w.className = "wd";
            const s = document.createElement("span"); s.style.setProperty("--i", i++);
            n.replaceWith(w); s.appendChild(n); w.appendChild(s);
          } else walk(n);
        }
      });
    };
    walk(el);
  });

  /* ---------- reveal on scroll ---------- */
  $$("[data-stagger]").forEach((group) => {
    const step = parseFloat(group.dataset.stagger) || 0.08;
    $$("[data-reveal]", group).forEach((el, i) => { if (!el.style.getPropertyValue("--d")) el.style.setProperty("--d", `${(i * step).toFixed(2)}s`); });
  });
  let revealsStarted = false;
  function startReveals() {
    if (revealsStarted) return;
    revealsStarted = true;
    const targets = $$("[data-reveal], .split-words, .step, [data-count]");
    if (!("IntersectionObserver" in window) || reduceMotion) {
      targets.forEach((el) => { el.classList.add("is-in"); if (el.dataset.count) countUp(el, true); });
      return;
    }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        en.target.classList.add("is-in");
        if (en.target.dataset.count) countUp(en.target);
        io.unobserve(en.target);
      });
    }, { threshold: 0.14, rootMargin: "0px 0px -6% 0px" });
    targets.forEach((el) => io.observe(el));
  }

  /* ---------- counters ---------- */
  function countUp(el, instant) {
    const target = parseFloat(el.dataset.count);
    const suffix = el.dataset.suffix || "";
    const prefix = el.dataset.prefix || "";
    if (instant || reduceMotion) { el.textContent = prefix + target + suffix; return; }
    const dur = 1600; const t0 = performance.now();
    const tick = (now) => {
      const k = clamp((now - t0) / dur);
      const v = Math.round(target * (1 - Math.pow(1 - k, 4)));
      el.textContent = prefix + v + suffix;
      if (k < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  /* ---------- ripple + button light ---------- */
  document.addEventListener("pointerdown", (e) => {
    const host = e.target.closest(".btn, .tab, .ripple-host");
    if (!host || reduceMotion) return;
    const r = host.getBoundingClientRect();
    const size = Math.max(r.width, r.height) * 2.2;
    const s = document.createElement("span");
    s.className = "ripple";
    s.style.width = s.style.height = `${size}px`;
    s.style.left = `${e.clientX - r.left - size / 2}px`;
    s.style.top = `${e.clientY - r.top - size / 2}px`;
    host.appendChild(s);
    s.addEventListener("animationend", () => s.remove());
  });
  if (finePointer) {
    document.addEventListener("pointermove", (e) => {
      const b = e.target.closest(".btn--primary");
      if (b) { const r = b.getBoundingClientRect(); b.style.setProperty("--bx", `${e.clientX - r.left}px`); b.style.setProperty("--by", `${e.clientY - r.top}px`); }
    }, { passive: true });
  }

  /* ---------- card spotlight + tilt ---------- */
  $$(".card").forEach((card) => {
    const tilt = finePointer && !reduceMotion && card.hasAttribute("data-tilt");
    card.addEventListener("pointermove", (e) => {
      const r = card.getBoundingClientRect();
      const x = e.clientX - r.left, y = e.clientY - r.top;
      card.style.setProperty("--mx", `${x}px`); card.style.setProperty("--my", `${y}px`);
      if (tilt) {
        const rx = ((y / r.height) - 0.5) * -6, ry = ((x / r.width) - 0.5) * 6;
        card.style.transform = `perspective(900px) rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) translateY(-4px)`;
      }
    });
    card.addEventListener("pointerleave", () => { if (tilt) card.style.transform = ""; });
    if (card.dataset.href) {
      card.addEventListener("click", (e) => { if (!e.target.closest("a")) { const a = $("a", card); if (a) a.click(); } });
    }
  });

  /* ---------- sticky product stages ---------- */
  const stages = $$(".stage");
  stages.forEach((st) => {
    st.peProgress = 0;
    st._steps = $$(".stage__step", st);
    st._dots = $$(".stage__dots i", st);
    st._hint = $(".stage__hint b", st);
  });
  function updateStages() {
    const vh = window.innerHeight;
    stages.forEach((st) => {
      const r = st.getBoundingClientRect();
      const span = r.height - vh;
      const p = span > 0 ? clamp(-r.top / span) : 0;
      st.peProgress = p;
      const n = st._steps.length;
      if (!n) return;
      const idx = Math.min(n - 1, Math.floor(p * n * 0.999));
      st._steps.forEach((s, i) => s.classList.toggle("is-active", i === idx));
      st._dots.forEach((d, i) => d.style.setProperty("--fill", clamp(p * n - i).toFixed(3)));
      if (st._hint) st._hint.textContent = `${Math.round(p * 100)}%`;
    });
  }

  /* ---------- statement: words light up while scrolling ---------- */
  const statements = $$(".statement");
  statements.forEach((el) => {
    const words = el.textContent.trim().split(/\s+/);
    el.innerHTML = words.map((w) => `<span class="w">${w}</span>`).join(" ");
    el._w = $$(".w", el);
  });
  function updateStatements() {
    const vh = window.innerHeight;
    statements.forEach((el) => {
      const r = el.getBoundingClientRect();
      const p = clamp((vh * 0.85 - r.top) / (vh * 0.55));
      const lit = Math.round(p * el._w.length);
      el._w.forEach((w, i) => w.classList.toggle("is-lit", i < lit || reduceMotion));
    });
  }

  /* ---------- tabs ---------- */
  $$("[role='tablist']").forEach((list) => {
    const tabs = $$("[role='tab']", list);
    const select = (tab, focus) => {
      tabs.forEach((t) => {
        const on = t === tab;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
        const panel = document.getElementById(t.getAttribute("aria-controls"));
        if (panel) panel.hidden = !on;
      });
      if (focus) tab.focus();
      window.dispatchEvent(new Event("resize"));
    };
    tabs.forEach((t, i) => {
      t.addEventListener("click", () => select(t));
      t.addEventListener("keydown", (e) => {
        if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
          e.preventDefault();
          select(tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length], true);
        }
      });
    });
  });

  /* ---------- hero network background ---------- */
  const net = $(".hero__net");
  if (net && net.getContext) {
    const ctx = net.getContext("2d");
    let w = 0, h = 0, pts = [], running = true, mouse = { x: -999, y: -999 };
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const size = () => {
      const r = net.getBoundingClientRect(); w = r.width; h = r.height;
      net.width = w * dpr; net.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const count = Math.round(clamp((w * h) / 22000, 24, 80));
      pts = Array.from({ length: count }, () => ({ x: Math.random() * w, y: Math.random() * h, vx: (Math.random() - .5) * .25, vy: (Math.random() - .5) * .25 }));
    };
    const draw = () => {
      ctx.clearRect(0, 0, w, h);
      for (const p of pts) {
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0 || p.x > w) p.vx *= -1;
        if (p.y < 0 || p.y > h) p.vy *= -1;
      }
      for (let i = 0; i < pts.length; i++) {
        const a = pts[i];
        for (let j = i + 1; j < pts.length; j++) {
          const b = pts[j]; const dx = a.x - b.x, dy = a.y - b.y; const d = dx * dx + dy * dy;
          if (d < 16000) { ctx.strokeStyle = `rgba(67,202,255,${(1 - d / 16000) * .22})`; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke(); }
        }
        const md = (a.x - mouse.x) ** 2 + (a.y - mouse.y) ** 2;
        if (md < 26000) { ctx.strokeStyle = `rgba(140,132,232,${(1 - md / 26000) * .5})`; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(mouse.x, mouse.y); ctx.stroke(); }
        ctx.fillStyle = "rgba(160,220,255,.7)"; ctx.beginPath(); ctx.arc(a.x, a.y, 1.4, 0, Math.PI * 2); ctx.fill();
      }
      if (running && !reduceMotion) requestAnimationFrame(draw);
    };
    size(); draw();
    window.addEventListener("resize", size);
    const hero = net.closest(".hero") || net.parentElement;
    hero.addEventListener("pointermove", (e) => { const r = net.getBoundingClientRect(); mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top; });
    hero.addEventListener("pointerleave", () => { mouse.x = mouse.y = -999; });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(([en]) => { const was = running; running = en.isIntersecting; if (running && !was) draw(); }).observe(net);
    }
  }

  /* ---------- contact form → e-mail (no backend on GitHub Pages) ---------- */
  const form = $("#contact-form");
  if (form) {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!form.reportValidity()) return;
      const f = new FormData(form);
      const to = form.dataset.mailto || "info@primeedge.in";
      const subject = `Website enquiry: ${f.get("interest") || "General"} — ${f.get("company") || f.get("name")}`;
      const body = [
        `Name: ${f.get("name")}`,
        `Company: ${f.get("company") || "-"}`,
        `Email: ${f.get("email")}`,
        `Phone: ${f.get("phone") || "-"}`,
        `Interested in: ${f.get("interest") || "-"}`,
        "",
        f.get("message")
      ].join("\n");
      window.location.href = `mailto:${to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      const status = $(".form__status", form);
      if (status) status.textContent = "Your e-mail app should open with the message ready to send. If it doesn't, write to " + to + ".";
    });
  }

  /* ---------- misc ---------- */
  $$("[data-year]").forEach((el) => { el.textContent = new Date().getFullYear(); });
  onScroll();
})();
