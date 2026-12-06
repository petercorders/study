// 문제 페이지: README 마크다운을 렌더하고 코드에 하이라이트를 입힌다.
// 라이브러리(CDN)를 못 받으면 README 원문(pre)과 하이라이트 없는 코드가 그대로 남는다.
(function () {
  "use strict";
  // '## 생각의 흐름' 제목부터 다음 h2 앞까지를 강조 상자(.flow)로 감싼다.
  function boxFlow(box) {
    var h = Array.prototype.find.call(box.querySelectorAll("h2"), function (el) { return el.textContent.trim() === "생각의 흐름"; });
    if (!h) return;
    var wrap = document.createElement("div");
    wrap.className = "flow";
    h.parentNode.insertBefore(wrap, h);
    wrap.appendChild(h);
    while (wrap.nextSibling && wrap.nextSibling.nodeName !== "H2") wrap.appendChild(wrap.nextSibling);
  }

  // '## 다음에 이 유형 보면' 목록의 **유형** 을 유형별 노트 페이지로 잇는다.
  function linkTypes(box, links) {
    if (!links) return;
    var h = Array.prototype.find.call(box.querySelectorAll("h2"), function (el) { return el.textContent.trim() === "다음에 이 유형 보면"; });
    if (!h) return;
    for (var el = h.nextElementSibling; el && el.nodeName !== "H2"; el = el.nextElementSibling) {
      el.querySelectorAll("li > strong:first-child").forEach(function (s) {
        var href = links[s.textContent.trim()];
        if (!href) return;
        var a = document.createElement("a");
        a.href = href;
        s.parentNode.insertBefore(a, s);
        a.appendChild(s);
      });
    }
  }

  window.addEventListener("DOMContentLoaded", function () {
    var data = window.StudyUI.readData();
    var box = document.getElementById("readme");
    if (window.marked && window.DOMPurify) {
      box.innerHTML = window.DOMPurify.sanitize(window.marked.parse(data.readme));
      box.querySelectorAll("a[href^='http']").forEach(function (a) { a.target = "_blank"; a.rel = "noopener"; });
      boxFlow(box);
      linkTypes(box, data.type_links);
    }
    if (window.hljs) {
      document.querySelectorAll("pre code").forEach(function (el) { window.hljs.highlightElement(el); });
    }
  });
})();
