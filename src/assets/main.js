(function () {
  "use strict";

  const root = document.documentElement;
  const $ = (sel) => document.querySelector(sel);

  // ---------- 主题 ----------
  const toggle = $("#themeToggle");
  const syncIcon = () => {
    if (!toggle) return;
    const cur = root.getAttribute("data-theme") === "light" ? "☀" : "◐";
    const icon = toggle.querySelector("[data-theme-icon]");
    if (icon) icon.textContent = cur;
  };
  if (!root.getAttribute("data-theme")) {
    root.setAttribute(
      "data-theme",
      window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"
    );
  }
  syncIcon();
  if (toggle) {
    toggle.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
      root.setAttribute("data-theme", next);
      localStorage.setItem("theme", next);
      syncIcon();
    });
  }

  // ---------- 顶栏描边 ----------
  const topbar = document.querySelector(".topbar");
  if (topbar) {
    const onScroll = () => topbar.classList.toggle("scrolled", window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  // ---------- 卡片光晕跟随鼠标 ----------
  document.querySelectorAll(".card").forEach((card) => {
    card.addEventListener("pointermove", (event) => {
      const rect = card.getBoundingClientRect();
      card.style.setProperty("--mx", `${event.clientX - rect.left}px`);
      card.style.setProperty("--my", `${event.clientY - rect.top}px`);
    });
  });

  // ---------- 页脚 ----------
  const year = document.querySelector("footer span");
  if (year && /^\d{4}$/.test(year.textContent.trim())) {
    year.textContent = new Date().getFullYear();
  }
  document.querySelectorAll("[data-site-url]").forEach((el) => {
    el.textContent = location.origin;
  });
})();
