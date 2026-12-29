(function () {
  "use strict";

  const $ = (sel) => document.querySelector(sel);

  // ---------- 主题 ----------
  const root = document.documentElement;
  const saved = localStorage.getItem("theme");
  if (!root.getAttribute("data-theme")) {
    if (saved) root.setAttribute("data-theme", saved);
    else if (window.matchMedia("(prefers-color-scheme: light)").matches) {
      root.setAttribute("data-theme", "light");
    }
  }

  const toggle = $("#themeToggle");
  if (toggle) {
    const syncIcon = () => {
      const cur = root.getAttribute("data-theme") === "light" ? "☀" : "◐";
      toggle.querySelector("[data-theme-icon]").textContent = cur;
    };
    syncIcon();
    toggle.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
      root.setAttribute("data-theme", next);
      localStorage.setItem("theme", next);
      syncIcon();
    });
  }

  // ---------- 顶栏描边 ----------
  const topbar = document.querySelector(".topbar");
  const onScroll = () => topbar.classList.toggle("scrolled", window.scrollY > 8);
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  // ---------- 渲染 ----------
  const p = window.PROFILE || {};
  const setText = (sel, text) => { const el = $(sel); if (el && text) el.textContent = text; };
  setText("#heroRole", p.role);
  setText("#heroName", p.name);
  setText("#heroTagline", p.tagline);
  setText("#heroBio", p.bio);
  if (p.links && p.links.github) {
    const a = $("#heroGithub");
    if (a) a.href = p.links.github;
  }

  const stats = $("#heroStats");
  if (stats && p.stats) {
    stats.innerHTML = p.stats
      .map((s) => `<li><strong>${s.value}</strong><span>${s.label}</span></li>`)
      .join("");
  }

  const grid = $("#projectGrid");
  if (grid && window.PROJECTS) {
    grid.innerHTML = window.PROJECTS.map((item) => {
      const tags = (item.tags || [])
        .map((t) => `<span>${t}</span>`).join("");
      const links = [];
      if (item.links && item.links.github) {
        links.push(`<a href="${item.links.github}" target="_blank" rel="noopener">GitHub ↗</a>`);
      }
      if (item.links && item.links.site) {
        links.push(`<a href="${item.links.site}" target="_blank" rel="noopener">在线体验 ↗</a>`);
      }
      if (item.links && item.links.download) {
        links.push(`<a href="${item.links.download}" target="_blank" rel="noopener">下载 ↓</a>`);
      }
      return `
        <article class="card" style="--pc:${item.accent || "var(--accent)"}">
          <div class="card-head">
            <div class="glyph">${item.glyph || item.name.slice(0, 2)}</div>
            <div>
              <h3>${item.name}</h3>
              <span class="status">${item.status || ""}</span>
            </div>
          </div>
          <p class="desc">${item.desc}</p>
          <div class="tags">${tags}</div>
          <div class="card-links">${links.join("")}</div>
        </article>`;
    }).join("");
  }

  const lab = $("#labList");
  if (lab && window.LAB) {
    lab.innerHTML = window.LAB
      .map((x) => `<li><b>${x.name}</b><span>${x.desc}</span></li>`)
      .join("");
  }

  // ---------- 卡片光晕跟随 ----------
  document.querySelectorAll(".card").forEach((card) => {
    card.addEventListener("pointermove", (e) => {
      const r = card.getBoundingClientRect();
      card.style.setProperty("--mx", `${e.clientX - r.left}px`);
      card.style.setProperty("--my", `${e.clientY - r.top}px`);
    });
  });

  // ---------- 页脚 ----------
  const year = $("#year");
  if (year) year.textContent = new Date().getFullYear();
  const siteUrl = $("#siteUrl");
  if (siteUrl) siteUrl.textContent = location.origin;
})();
