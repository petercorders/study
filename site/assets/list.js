(function () {
  "use strict";
  var S = window.StudyStats, U = window.StudyUI, esc = U.esc;

  document.addEventListener("DOMContentLoaded", function () {
    var data = U.readData();
    var problems = data.problems.slice().sort(S.byRecent), labels = data.labels;
    var q = document.getElementById("q");
    var selects = {
      difficulty: document.getElementById("f-difficulty"),
      tag: document.getElementById("f-tag"),
      platform: document.getElementById("f-platform"),
      status: document.getElementById("f-status"),
    };

    function fill(sel, values, labelOf) {
      sel.insertAdjacentHTML("beforeend", values.map(function (v) {
        return '<option value="' + esc(v) + '">' + esc(labelOf ? labelOf(v) : v) + "</option>";
      }).join(""));
    }
    var keys = function (rows) { return rows.map(function (r) { return r.key; }); };
    fill(selects.difficulty, keys(S.distribution(problems, function (p) { return p.difficulty; }, labels.difficulty)));
    fill(selects.tag, keys(S.distribution(problems, function (p) { return p.tags; })).sort(function (a, b) { return a.localeCompare(b); }));
    fill(selects.platform, keys(S.distribution(problems, function (p) { return p.platform; })), function (k) { return labels.platform[k] || k; });
    fill(selects.status, Object.keys(labels.status), function (k) { return labels.status[k]; });

    // 주소의 ?tag=…&difficulty=…&q=… 로 시작 상태를 정한다 (대시보드 · 태그 링크에서 넘어올 때).
    var params = new URLSearchParams(location.search);
    q.value = params.get("q") || "";
    Object.keys(selects).forEach(function (k) {
      var v = params.get(k);
      if (v && !Array.prototype.some.call(selects[k].options, function (o) { return o.value === v; })) fill(selects[k], [v]);
      if (v) selects[k].value = v;
    });

    function apply() {
      var text = q.value.trim().toLowerCase();
      var f = {};
      Object.keys(selects).forEach(function (k) { f[k] = selects[k].value; });
      var rows = problems.filter(function (p) {
        if (f.difficulty && p.difficulty !== f.difficulty) return false;
        if (f.platform && p.platform !== f.platform) return false;
        if (f.status && p.status !== f.status) return false;
        if (f.tag && p.tags.indexOf(f.tag) < 0) return false;
        if (!text) return true;
        var hay = [p.id, p.title, p.title_ko || "", p.tags.join(" "), labels.platform[p.platform] || ""].join(" ").toLowerCase();
        return text.split(/\s+/).every(function (w) { return hay.indexOf(w) >= 0; });
      });
      document.getElementById("list").innerHTML = rows.length
        ? rows.map(function (p) { return U.problemRow(p, labels); }).join("")
        : '<li class="empty" style="padding:12px 2px">조건에 맞는 문제가 없다</li>';
      document.getElementById("result-count").textContent = rows.length + " / " + problems.length + "문제";
      var next = new URLSearchParams();
      if (q.value.trim()) next.set("q", q.value.trim());
      Object.keys(f).forEach(function (k) { if (f[k]) next.set(k, f[k]); });
      var qs = next.toString();
      try { history.replaceState(null, "", qs ? "?" + qs : location.pathname); } catch (e) {}
    }
    q.addEventListener("input", apply);
    Object.keys(selects).forEach(function (k) { selects[k].addEventListener("change", apply); });
    apply();
  });
})();
