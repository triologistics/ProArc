// Shared behaviour for every page
(() => {
  const nav = document.querySelector(".nav");

  // Header turns solid after scrolling
  const onScroll = () => nav.classList.toggle("scrolled", window.scrollY > 40);
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // Mobile menu
  const toggle = document.querySelector(".menu-toggle");
  const setMenu = open => {
    nav.classList.toggle("open", open);
    toggle.setAttribute("aria-expanded", open);
    document.body.style.overflow = open ? "hidden" : "";
  };
  toggle.addEventListener("click", () => setMenu(!nav.classList.contains("open")));
  document.querySelectorAll(".nav-links a").forEach(a => a.addEventListener("click", () => setMenu(false)));

  // Reveal on scroll (also exposed for content rendered later)
  const io = new IntersectionObserver(entries => {
    entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  window.observeReveal = root => (root || document).querySelectorAll(".reveal:not(.in)").forEach(el => io.observe(el));
  window.observeReveal();

  // Count-up numbers
  const countIO = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (!e.isIntersecting) return;
      const el = e.target, end = +el.dataset.count, start = end > 1000 ? end - 40 : 0, t0 = performance.now();
      const step = now => {
        const p = Math.min((now - t0) / 1400, 1);
        el.textContent = Math.round(start + (end - start) * (1 - Math.pow(1 - p, 3)));
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
      countIO.unobserve(el);
    });
  }, { threshold: 0.6 });
  document.querySelectorAll("[data-count]").forEach(c => countIO.observe(c));

  // Lightbox — links with data-lightbox="<group>" can be browsed with ← →
  const box = document.createElement("div");
  box.className = "lightbox";
  box.innerHTML = `<button class="lb-close" aria-label="Close">✕</button>
    <button class="lb-nav lb-prev" aria-label="Previous image">←</button>
    <button class="lb-nav lb-next" aria-label="Next image">→</button>
    <figure><img alt="" /><figcaption><b></b><span></span><em class="lb-count"></em></figcaption></figure>`;
  document.body.appendChild(box);
  const lbImg = box.querySelector("img");
  let group = [], idx = 0;
  const show = n => {
    idx = (n + group.length) % group.length;
    const a = group[idx];
    lbImg.src = a.getAttribute("href");
    lbImg.alt = a.dataset.sub || a.dataset.title || "";
    box.querySelector("b").textContent = a.dataset.title || "";
    box.querySelector("figcaption span").textContent = a.dataset.sub || "";
    box.querySelector(".lb-count").textContent = group.length > 1 ? `${idx + 1} / ${group.length}` : "";
    box.classList.toggle("single", group.length < 2);
  };
  const close = () => { box.classList.remove("show"); document.body.style.overflow = ""; };
  document.addEventListener("click", e => {
    const a = e.target.closest("[data-lightbox]");
    if (!a) return;
    e.preventDefault();
    const g = a.dataset.lightbox;
    group = g ? [...document.querySelectorAll(`[data-lightbox="${g}"]`)] : [a];
    show(group.indexOf(a));
    box.classList.add("show");
    document.body.style.overflow = "hidden";
  });
  box.querySelector(".lb-prev").onclick = () => show(idx - 1);
  box.querySelector(".lb-next").onclick = () => show(idx + 1);
  box.addEventListener("click", e => { if (e.target === box || e.target.classList.contains("lb-close")) close(); });
  document.addEventListener("keydown", e => {
    if (!box.classList.contains("show")) return;
    if (e.key === "Escape") close();
    if (e.key === "ArrowLeft") show(idx - 1);
    if (e.key === "ArrowRight") show(idx + 1);
  });

  // Footer year
  const y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();
})();
