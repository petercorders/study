// 대시보드 통계 계산. 브라우저(window.StudyStats)와 Node 테스트(require) 둘 다에서 쓴다.
// 날짜는 모두 "YYYY-MM-DD" 문자열 → UTC 자정 기준 일 번호로 바꿔 계산한다(시간대 영향 없음).
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.StudyStats = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  var DAY = 86400000;

  function dayNumber(iso) {
    var p = iso.split("-");
    return Math.round(Date.UTC(+p[0], +p[1] - 1, +p[2]) / DAY);
  }

  function isoFromDay(n) {
    return new Date(n * DAY).toISOString().slice(0, 10);
  }

  // 브라우저의 지역 날짜(사용자가 보는 '오늘')를 YYYY-MM-DD 로.
  function localToday(now) {
    var d = now || new Date();
    var m = String(d.getMonth() + 1).padStart(2, "0");
    var day = String(d.getDate()).padStart(2, "0");
    return d.getFullYear() + "-" + m + "-" + day;
  }

  // 날짜별 풀이 수 { "2026-12-03": 2, ... }
  function countByDate(problems) {
    var out = {};
    problems.forEach(function (p) {
      out[p.date] = (out[p.date] || 0) + 1;
    });
    return out;
  }

  // 연속 일수.
  // current: 오늘까지 이어진 연속. 오늘 아직 안 풀었으면 어제까지 이어진 연속을 센다(하루가 끝나기 전엔 끊지 않는다).
  // longest: 기록 전체에서 가장 긴 연속.
  function streaks(problems, todayIso) {
    var days = Object.keys(countByDate(problems)).map(dayNumber).sort(function (a, b) { return a - b; });
    var longest = 0, run = 0, prev = null;
    days.forEach(function (d) {
      run = prev !== null && d === prev + 1 ? run + 1 : 1;
      if (run > longest) longest = run;
      prev = d;
    });
    var set = {};
    days.forEach(function (d) { set[d] = true; });
    var today = dayNumber(todayIso);
    var cursor = set[today] ? today : today - 1;
    var current = 0;
    while (set[cursor]) { current++; cursor--; }
    return { current: current, longest: longest, activeDays: days.length };
  }

  // 값별 개수를 많은 순으로 [{key, count}]. 같은 개수면 order(있으면) → 이름순.
  function distribution(problems, pick, order) {
    var counts = {};
    problems.forEach(function (p) {
      var v = pick(p);
      (Array.isArray(v) ? v : [v]).forEach(function (k) {
        if (k === undefined || k === null || k === "") return;
        counts[k] = (counts[k] || 0) + 1;
      });
    });
    var keys = Object.keys(counts);
    if (order) {
      keys.sort(function (a, b) {
        var ia = order.indexOf(a), ib = order.indexOf(b);
        return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib) || a.localeCompare(b);
      });
    } else {
      keys.sort(function (a, b) { return counts[b] - counts[a] || a.localeCompare(b); });
    }
    return keys.map(function (k) { return { key: k, count: counts[k] }; });
  }

  // 잔디: 오늘이 든 주를 마지막 열로, weeks 주(일요일 시작) 만큼의 칸.
  function heatmapCells(problems, todayIso, weeks) {
    var counts = countByDate(problems);
    var today = dayNumber(todayIso);
    var weekday = new Date(today * DAY).getUTCDay(); // 0 = 일요일
    var start = today - weekday - (weeks - 1) * 7;
    var cells = [];
    for (var d = start; d <= today; d++) {
      var iso = isoFromDay(d);
      cells.push({ date: iso, count: counts[iso] || 0, weekday: new Date(d * DAY).getUTCDay() });
    }
    return cells;
  }

  function level(count) {
    if (count <= 0) return 0;
    if (count === 1) return 1;
    if (count === 2) return 2;
    if (count <= 4) return 3;
    return 4;
  }

  // 날짜 내림차순(같은 날은 번호 내림차순).
  function byRecent(a, b) {
    return b.date.localeCompare(a.date) || String(b.id).localeCompare(String(a.id), undefined, { numeric: true });
  }

  return {
    dayNumber: dayNumber,
    isoFromDay: isoFromDay,
    localToday: localToday,
    countByDate: countByDate,
    streaks: streaks,
    distribution: distribution,
    heatmapCells: heatmapCells,
    level: level,
    byRecent: byRecent,
  };
});
