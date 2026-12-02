// 모든 페이지 공통: 데이터 읽기 · 테마 토글 · 목록 한 줄 그리기.
(function () {
  "use strict";
  var root = document.documentElement;

  function effectiveTheme() {
    var t = root.dataset.theme;
    if (t === "light" || t === "dark") return t;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function applyCodeTheme() {
    var dark = effectiveTheme() === "dark";
    var light = document.getElementById("hljs-light");
    var darkCss = document.getElementById("hljs-dark");
    if (light) light.disabled = dark;
    if (darkCss) darkCss.disabled = !dark;
  }

  function toggleTheme() {
    var next = effectiveTheme() === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("study-theme", next); } catch (e) {}
    applyCodeTheme();
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function readData() {
    var el = document.getElementById("study-data");
    return el ? JSON.parse(el.textContent) : {};
  }

  // 문제 한 줄 (대시보드 · 목록 공용)
  function problemRow(p, labels) {
    var platform = labels.platform[p.platform] || p.platform;
    var status = labels.status[p.status] || p.status;
    return '<li><a class="row" href="' + esc(p.page) + '">' +
      '<span class="t">' + esc(p.id) + ". " + esc(p.title) + "</span>" +
      '<span class="date">' + esc(p.date) + "</span>" +
      '<span class="meta">' +
      '<span class="badge">' + esc(platform) + "</span>" +
      '<span class="badge diff-' + esc(p.difficulty.toLowerCase()) + '">' + esc(p.difficulty) + "</span>" +
      '<span class="badge status-' + esc(p.status) + '">' + esc(status) + "</span>" +
      p.tags.map(function (t) { return '<span class="tag">#' + esc(t) + "</span>"; }).join(" ") +
      "</span></a></li>";
  }

  document.addEventListener("DOMContentLoaded", function () {
    var btn = document.querySelector(".theme-toggle");
    if (btn) btn.addEventListener("click", toggleTheme);
    applyCodeTheme();
    if (window.matchMedia) {
      var mq = window.matchMedia("(prefers-color-scheme: dark)");
      if (mq.addEventListener) mq.addEventListener("change", applyCodeTheme);
    }
  });

  window.StudyUI = { esc: esc, readData: readData, problemRow: problemRow };
})();
