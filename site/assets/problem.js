// 문제 페이지: README 마크다운을 렌더하고 코드에 하이라이트를 입힌다.
// 라이브러리(CDN)를 못 받으면 README 원문(pre)과 하이라이트 없는 코드가 그대로 남는다.
(function () {
  "use strict";
  window.addEventListener("DOMContentLoaded", function () {
    var data = window.StudyUI.readData();
    var box = document.getElementById("readme");
    if (window.marked && window.DOMPurify) {
      box.innerHTML = window.DOMPurify.sanitize(window.marked.parse(data.readme));
      box.querySelectorAll("a[href^='http']").forEach(function (a) { a.target = "_blank"; a.rel = "noopener"; });
    }
    if (window.hljs) {
      document.querySelectorAll("pre code").forEach(function (el) { window.hljs.highlightElement(el); });
    }
  });
})();
