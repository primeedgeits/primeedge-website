/* Prime Edge — site behaviour. No dependencies. */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Header: shrink on scroll, back-to-top button */
  const header = $(".site-header");
  const toTop = $(".to-top");
  const onScroll = () => {
    const y = scrollY;
    header && header.classList.toggle("is-scrolled", y > 20);
    toTop && toTop.classList.toggle("is-visible", y > 700);
  };
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();
  toTop && toTop.addEventListener("click", () => scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" }));

  /* Mega menus: hover on desktop, click/keyboard everywhere */
  const menus = $$(".has-menu");
  const close = (except) => menus.forEach((m) => {
    if (m === except) return;
    m.classList.remove("is-open");
    $(".nav__link", m).setAttribute("aria-expanded", "false");
  });
  menus.forEach((m) => {
    const btn = $(".nav__link", m);
    let t;
    const open = () => { clearTimeout(t); close(m); m.classList.add("is-open"); btn.setAttribute("aria-expanded", "true"); };
    btn.addEventListener("click", () => (m.classList.contains("is-open") ? close() : open()));
    m.addEventListener("mouseenter", () => matchMedia("(hover: hover)").matches && open());
    m.addEventListener("mouseleave", () => { t = setTimeout(() => close(), 160); });
  });
  document.addEventListener("click", (e) => { if (!e.target.closest(".has-menu")) close(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") { close(); setDrawer(false); } });

  /* Mobile drawer */
  const burger = $(".burger");
  const drawer = $("#drawer");
  const setDrawer = (on) => {
    if (!burger || !drawer) return;
    burger.setAttribute("aria-expanded", String(on));
    burger.setAttribute("aria-label", on ? "Close menu" : "Open menu");
    drawer.hidden = !on;
  };
  burger && burger.addEventListener("click", () => setDrawer(drawer.hidden));
  drawer && drawer.addEventListener("click", (e) => { if (e.target.closest("a")) setDrawer(false); });
  addEventListener("resize", () => { if (innerWidth > 960) setDrawer(false); });

  /* Reveal on scroll, with automatic stagger inside [data-stagger] groups */
  $$("[data-stagger]").forEach((g) => {
    const step = parseFloat(g.dataset.stagger) || 0.08;
    [...g.children].forEach((c, i) => { c.setAttribute("data-reveal", ""); c.style.setProperty("--d", `${i * step}s`); });
  });
  const reveal = $$("[data-reveal]");
  if ("IntersectionObserver" in window && !reduce) {
    const io = new IntersectionObserver((entries) => entries.forEach((en) => {
      if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
    }), { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveal.forEach((el) => io.observe(el));
  } else reveal.forEach((el) => el.classList.add("is-in"));

  /* Cursor spotlight on glass cards */
  if (matchMedia("(hover: hover)").matches) {
    document.addEventListener("pointermove", (e) => {
      const el = e.target.closest && e.target.closest(".spot");
      if (!el) return;
      const r = el.getBoundingClientRect();
      el.style.setProperty("--mx", `${e.clientX - r.left}px`);
      el.style.setProperty("--my", `${e.clientY - r.top}px`);
    }, { passive: true });
  }

  /* Count-up numbers */
  const counters = $$("[data-count]");
  const run = (el) => {
    const end = parseFloat(el.dataset.count);
    const suffix = el.dataset.suffix || "";
    if (reduce) { el.textContent = end + suffix; return; }
    const t0 = performance.now(), dur = 1400;
    const tick = (now) => {
      const p = Math.min(1, (now - t0) / dur);
      el.textContent = Math.round(end * (1 - Math.pow(1 - p, 3))) + suffix;
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  if ("IntersectionObserver" in window) {
    const co = new IntersectionObserver((entries) => entries.forEach((en) => {
      if (en.isIntersecting) { run(en.target); co.unobserve(en.target); }
    }), { threshold: 0.6 });
    counters.forEach((c) => co.observe(c));
  }

  /* Tabs */
  $$("[data-tabs]").forEach((root) => {
    const btns = $$('[role="tab"]', root);
    const select = (b, user) => {
      btns.forEach((x) => {
        const on = x === b;
        x.setAttribute("aria-selected", String(on));
        x.tabIndex = on ? 0 : -1;
        $("#" + x.getAttribute("aria-controls")).hidden = !on;
      });
      if (!user) return;
      const list = b.parentElement;
      if (list.scrollWidth > list.clientWidth) list.scrollTo({ left: b.offsetLeft - (list.clientWidth - b.offsetWidth) / 2, behavior: reduce ? "auto" : "smooth" });
      const panel = $("#" + b.getAttribute("aria-controls"));
      const top = panel.getBoundingClientRect().top;
      if (top < 0) scrollTo({ top: scrollY + top - 160, behavior: reduce ? "auto" : "smooth" });
    };
    btns.forEach((b, i) => {
      b.addEventListener("click", () => select(b, true));
      b.addEventListener("keydown", (e) => {
        const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
        if (!d) return;
        const n = btns[(i + d + btns.length) % btns.length];
        n.focus(); select(n, true);
      });
    });
  });

  /* Contact form: opens the visitor's mail app with the message filled in */
  const form = $("#enquiry");
  form && form.addEventListener("submit", (e) => {
    e.preventDefault();
    if (!form.reportValidity()) return;
    const f = new FormData(form);
    const subject = `Website enquiry — ${f.get("topic")}`;
    const body = [
      `Name: ${f.get("name")}`,
      f.get("company") ? `Company: ${f.get("company")}` : null,
      `Email: ${f.get("email")}`,
      f.get("phone") ? `Phone: ${f.get("phone")}` : null,
      `Interested in: ${f.get("topic")}`,
      "",
      f.get("message"),
    ].filter((x) => x !== null).join("\n");
    location.href = `mailto:${form.dataset.to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
  });

  /* Counters that tick up inside product animations */
  if (!reduce) $$("[data-tick]").forEach((el) => {
    let n = parseInt(el.dataset.tickStart || el.textContent, 10) || 0;
    setInterval(() => { n += 1; el.textContent = n; }, parseInt(el.dataset.tickEvery, 10) || 1500);
  });

  $$("[data-year]").forEach((el) => { el.textContent = new Date().getFullYear(); });
})();
