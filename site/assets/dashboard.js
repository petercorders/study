(function () {
  "use strict";
  var S = window.StudyStats, U = window.StudyUI, esc = U.esc;
  var WEEKS = 53;

  function tile(label, value, unit, sub) {
    return '<div class="tile"><div class="label">' + esc(label) + '</div><div class="value">' + esc(value) +
      '<span class="unit">' + esc(unit) + '</span></div>' + (sub ? '<div class="sub">' + esc(sub) + "</div>" : "") + "</div>";
  }

  function bars(el, rows, labelOf, linkOf) {
    if (!rows.length) { el.innerHTML = '<p class="empty">아직 없음</p>'; return; }
    var max = Math.max.apply(null, rows.map(function (r) { return r.count; }));
    el.innerHTML = rows.map(function (r) {
      var name = labelOf ? labelOf(r.key) : r.key;
      var nameHtml = linkOf
        ? '<a class="name" href="' + esc(linkOf(r.key)) + '" title="' + esc(name) + '">' + esc(name) + "</a>"
        : '<span class="name" title="' + esc(name) + '">' + esc(name) + "</span>";
      return '<div class="bar-row" title="' + esc(name) + ": " + r.count + '문제">' + nameHtml +
        '<span class="track"><span class="fill" style="width:' + (r.count / max * 100).toFixed(1) + '%"></span></span>' +
        '<span class="num">' + r.count + "</span></div>";
    }).join("");
  }

  function heatmap(problems, today) {
    var el = document.getElementById("heatmap");
    var cells = S.heatmapCells(problems, today, WEEKS);
    var inRange = 0;
    el.innerHTML = cells.map(function (c) {
      inRange += c.count;
      var label = c.date + " · " + (c.count ? c.count + "문제" : "풀이 없음");
      return '<span class="cell lv' + S.level(c.count) + '" style="grid-row:' + (c.weekday + 1) +
        '" data-tip="' + esc(label) + '" aria-label="' + esc(label) + '" tabindex="-1"></span>';
    }).join("");
    el.setAttribute("aria-label", "최근 " + WEEKS + "주 날짜별 풀이 수 히트맵, 이 기간 " + inRange + "문제");
    document.getElementById("heatmap-caption").textContent = "최근 1년 " + inRange + "문제";
    var scroll = document.getElementById("heatmap-scroll");
    scroll.scrollLeft = scroll.scrollWidth; // 오늘 쪽이 보이게

    var tip = document.createElement("div");
    tip.className = "tooltip";
    document.body.appendChild(tip);
    function show(e) {
      var t = e.target.closest(".cell");
      if (!t) { tip.style.display = "none"; return; }
      tip.textContent = t.dataset.tip;
      tip.style.display = "block";
      var r = t.getBoundingClientRect();
      var x = Math.min(Math.max(8, r.left + r.width / 2 - tip.offsetWidth / 2), window.innerWidth - tip.offsetWidth - 8);
      tip.style.left = x + "px";
      tip.style.top = (r.top - tip.offsetHeight - 6) + "px";
    }
    el.addEventListener("mouseover", show);
    el.addEventListener("click", show);
    el.addEventListener("mouseleave", function () { tip.style.display = "none"; });
    scroll.addEventListener("scroll", function () { tip.style.display = "none"; });
  }

  document.addEventListener("DOMContentLoaded", function () {
    var data = U.readData();
    var problems = data.problems, labels = data.labels;
    var today = S.localToday();
    var st = S.streaks(problems, today);
    var solvedToday = problems.some(function (p) { return p.date === today; });
    var month = today.slice(0, 7);
    var thisMonth = problems.filter(function (p) { return p.date.slice(0, 7) === month; }).length;
    var retry = problems.filter(function (p) { return p.status === "retry" || p.status === "hint"; });

    document.getElementById("tiles").innerHTML =
      tile("총 풀이", problems.length, "문제", "푼 날 " + st.activeDays + "일") +
      tile("현재 연속", st.current, "일", solvedToday ? "오늘 풀었음" : st.current ? "오늘 풀면 " + (st.current + 1) + "일" : "오늘 한 문제로 시작") +
      tile("최장 연속", st.longest, "일", "") +
      tile("이번 달", thisMonth, "문제", "다시 풀 문제 " + retry.length + "개");

    heatmap(problems, today);

    bars(document.getElementById("dist-difficulty"),
      S.distribution(problems, function (p) { return p.difficulty; }, labels.difficulty), null,
      function (k) { return "problems.html?difficulty=" + encodeURIComponent(k); });
    bars(document.getElementById("dist-platform"),
      S.distribution(problems, function (p) { return p.platform; }),
      function (k) { return labels.platform[k] || k; },
      function (k) { return "problems.html?platform=" + encodeURIComponent(k); });
    bars(document.getElementById("dist-status"),
      S.distribution(problems, function (p) { return p.status; }, Object.keys(labels.status)),
      function (k) { return labels.status[k] || k; },
      function (k) { return "problems.html?status=" + encodeURIComponent(k); });
    bars(document.getElementById("dist-tags"),
      S.distribution(problems, function (p) { return p.tags; }).slice(0, 15), null,
      function (k) { return "problems.html?tag=" + encodeURIComponent(k); });

    var recent = problems.slice().sort(S.byRecent).slice(0, 10);
    document.getElementById("recent").innerHTML = recent.length
      ? recent.map(function (p) { return U.problemRow(p, labels); }).join("")
      : '<li class="empty">아직 푼 문제가 없다</li>';
    retry.sort(function (a, b) { return a.date.localeCompare(b.date); }); // 오래된 것부터
    document.getElementById("retry").innerHTML = retry.length
      ? retry.map(function (p) { return U.problemRow(p, labels); }).join("")
      : '<li class="empty">다시 풀 문제가 없다</li>';
  });
})();
