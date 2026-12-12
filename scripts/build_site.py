#!/usr/bin/env python3
"""problems/**/meta.json 과 reports/*.json 을 모아 GitHub Pages 용 정적 사이트를 만든다.

표준 라이브러리만 쓴다. 마크다운 렌더 · 코드 하이라이트는 브라우저에서
marked + DOMPurify + highlight.js(버전 고정 CDN)로 한다.

    python3 scripts/build_site.py            # _site/ 생성
    python3 scripts/build_site.py --check    # 메타 검사만 (생성 안 함)
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROBLEMS_DIR = ROOT / "problems"
REPORTS_DIR = ROOT / "reports"
ASSETS_DIR = ROOT / "site" / "assets"
DEFAULT_OUT = ROOT / "_site"
DEFAULT_REPO = "https://github.com/petercorders/study"

STATUSES = {"self": "혼자 풂", "hint": "힌트 참고", "retry": "다시 풀기"}
DIFFICULTIES = ["Easy", "Medium", "Hard", "Unrated"]
PLATFORMS = {"leetcode": "LeetCode", "programmers": "프로그래머스", "boj": "백준", "other": "기타"}
REQUIRED = ["platform", "id", "title", "url", "difficulty", "tags", "date", "language", "status"]
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# README 의 '## 다음에 이 유형 보면' 섹션: 한 줄 = `- **유형**: 체크포인트`
NOTES_HEAD = "다음에 이 유형 보면"
NOTE_LINE_RE = re.compile(r"^- \*\*(?P<type>[^*]+?)\*\*\s*[:：]\s*(?P<text>\S.*)$")

# 브라우저 라이브러리 (버전 고정 + SRI)
CDN = {
    "marked": ("https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js",
               "sha384-/TQbtLCAerC3jgaim+N78RZSDYV7ryeoBCVqTuzRrFec2akfBkHS7ACQ3PQhvMVi"),
    "purify": ("https://cdn.jsdelivr.net/npm/dompurify@3.1.6/dist/purify.min.js",
               "sha384-+VfUPEb0PdtChMwmBcBmykRMDd+v6D/oFmB3rZM/puCMDYcIvF968OimRh4KQY9a"),
    "hljs": ("https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js",
             "sha384-F/bZzf7p3Joyp5psL90p/p89AZJsndkSoGwRpXcZhleCWhd8SnRuoYo4d0yirjJp"),
    "hljs_light": ("https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github.min.css",
                   "sha384-eFTL69TLRZTkNfYZOLM+G04821K1qZao/4QLJbet1pP4tcF+fdXq/9CdqAbWRl/L"),
    "hljs_dark": ("https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css",
                  "sha384-wH75j6z1lH97ZOpMOInqhgKzFkAInZPPSPlZpYKYTOqsaizPvhQZmAtLcPKXpLyH"),
}


class MetaError(Exception):
    pass


# ---------------------------------------------------------------- 메타 수집 · 검사

def validate_meta(meta: dict, folder: Path) -> list[str]:
    errors = []
    for key in REQUIRED:
        if key not in meta or meta[key] in (None, ""):
            errors.append(f"'{key}' 가 없다")
    if errors:
        return errors
    if meta["platform"] not in PLATFORMS:
        errors.append(f"platform '{meta['platform']}' 는 {list(PLATFORMS)} 중 하나여야 한다")
    if meta["difficulty"] not in DIFFICULTIES:
        errors.append(f"difficulty '{meta['difficulty']}' 는 {DIFFICULTIES} 중 하나여야 한다")
    if meta["status"] not in STATUSES:
        errors.append(f"status '{meta['status']}' 는 {list(STATUSES)} 중 하나여야 한다")
    if not isinstance(meta["tags"], list) or not all(isinstance(t, str) and t for t in meta["tags"]):
        errors.append("tags 는 비어 있지 않은 문자열 목록이어야 한다")
    if not DATE_RE.match(str(meta["date"])):
        errors.append(f"date '{meta['date']}' 는 YYYY-MM-DD 여야 한다")
    else:
        try:
            date.fromisoformat(meta["date"])
        except ValueError:
            errors.append(f"date '{meta['date']}' 는 없는 날짜다")
    solution = meta.get("solution_file", "")
    if not solution or not (folder / solution).is_file():
        errors.append(f"solution_file '{solution}' 이 폴더에 없다")
    if not (folder / "README.md").is_file():
        errors.append("README.md 가 없다")
    return errors


def readme_section(readme: str, head: str) -> str | None:
    """`## head` 다음 줄부터 다음 `## ` 앞까지. 없으면 None."""
    lines = readme.splitlines()
    for i, line in enumerate(lines):
        if line.strip() == f"## {head}":
            body = []
            for line in lines[i + 1:]:
                if line.startswith("## "):
                    break
                body.append(line)
            return "\n".join(body)
    return None


def parse_type_notes(readme: str) -> tuple[list[dict], list[str]]:
    """'다음에 이 유형 보면' 의 `- **유형**: 체크포인트` 줄을 모은다.

    - 형식이 틀린 `- ` 줄은 오류(사이트에서 조용히 빠지지 않게).
    - TODO 가 남은 줄(뼈대)은 건너뛴다 — 남은 TODO 는 따로 경고한다.
    - 목록이 아닌 줄(설명 · 주석)은 무시한다.
    """
    section = readme_section(readme, NOTES_HEAD)
    if section is None:
        return [], []
    notes, errors = [], []
    for line in section.splitlines():
        line = line.rstrip()
        if not line.startswith("- "):
            continue
        m = NOTE_LINE_RE.match(line)
        if not m:
            errors.append(f"'{NOTES_HEAD}' 줄 형식은 `- **유형**: 내용` 이어야 한다: {line!r}")
            continue
        if "TODO" in line:
            continue
        notes.append({"type": m["type"].strip(), "text": m["text"].strip()})
    return notes, errors


def load_problems(problems_dir: Path = PROBLEMS_DIR) -> list[dict]:
    """모든 meta.json 을 읽어 검사한다. 오류가 하나라도 있으면 MetaError."""
    problems, errors = [], []
    seen = {}
    for meta_path in sorted(problems_dir.glob("*/*/meta.json")):
        folder = meta_path.parent
        rel = folder.relative_to(problems_dir.parent).as_posix()
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{rel}/meta.json: JSON 오류 {e}")
            continue
        problem_errors = validate_meta(meta, folder)
        if not problem_errors and meta["platform"] != folder.parent.name:
            problem_errors.append(f"platform '{meta['platform']}' 이 폴더 '{folder.parent.name}' 와 다르다")
        notes = []
        if not problem_errors:
            notes, note_errors = parse_type_notes((folder / "README.md").read_text(encoding="utf-8"))
            problem_errors += [f"README.md: {e}" for e in note_errors]
        errors += [f"{rel}: {e}" for e in problem_errors]
        if problem_errors:
            continue
        key = (meta["platform"], str(meta["id"]))
        if key in seen:
            errors.append(f"{rel}: {key} 가 {seen[key]} 와 겹친다")
            continue
        seen[key] = rel
        meta = dict(meta)
        meta["id"] = str(meta["id"])
        meta["path"] = rel
        meta["_dir"] = str(folder)
        meta["slug"] = folder.name
        meta["page"] = f"p/{meta['platform']}/{folder.name}/"
        meta["_notes"] = notes
        problems.append(meta)
    if errors:
        raise MetaError("\n".join(errors))
    return problems


def readme_todo_warnings(problems: list[dict]) -> list[str]:
    out = []
    for p in problems:
        text = (Path(p["_dir"]) / "README.md").read_text(encoding="utf-8")
        if "TODO" in text:  # add_problem.py 가 넣는 뼈대 표시
            out.append(f"{p['path']}/README.md 에 아직 TODO 가 남아 있다")
    return out


def type_anchor(name: str) -> str:
    return re.sub(r"[^\w]+", "-", name.lower()).strip("-") or "type"


def collect_type_notes(problems: list[dict]) -> list[dict]:
    """문제별 체크포인트를 유형별로 모은다.

    - 유형 이름은 대소문자 · 공백만 다르면 하나로 본다(태그 표기가 있으면 그 표기).
    - 같은 유형에 같은 문장(공백 무시)이 다시 나오면 한 줄로 합치고 출처를 늘린다.
    - 유형 순서: 체크포인트 많은 순 → 이름순. 줄 순서: 먼저 나온(푼 날 이른) 순.
    """
    def norm(s: str) -> str:
        return " ".join(s.split()).lower()

    tag_names = {norm(t): t for p in problems for t in p["tags"]}
    types: dict[str, dict] = {}
    for p in sorted(problems, key=lambda p: (p["date"], p["platform"], p["id"])):
        src = {"id": p["id"], "title": p["title"], "page": p["page"], "date": p["date"]}
        for n in p.get("_notes", []):
            key = norm(n["type"])
            t = types.setdefault(key, {"name": tag_names.get(key, n["type"]), "notes": [], "_by_text": {}})
            tk = norm(n["text"])
            if tk in t["_by_text"]:
                sources = t["_by_text"][tk]["sources"]
                if all(s["page"] != src["page"] for s in sources):
                    sources.append(src)
            else:
                row = {"text": n["text"], "sources": [src]}
                t["_by_text"][tk] = row
                t["notes"].append(row)
    out = []
    for key, t in types.items():
        out.append({
            "name": t["name"],
            "anchor": type_anchor(t["name"]),
            "is_tag": key in tag_names,
            "problem_count": sum(1 for p in problems if any(norm(x) == key for x in p["tags"])),
            "notes": t["notes"],
        })
    out.sort(key=lambda t: (-len(t["notes"]), t["name"].lower()))
    return out


# ---------------------------------------------------------------- HTML

def esc(s) -> str:
    return html.escape(str(s), quote=True)


def json_for_script(data) -> str:
    """<script type=application/json> 안에 안전하게 넣는다."""
    # `<` 를 모두 \u003c 로: `</script>` · `<!--` 로 끊기지 않고, JSON.parse 도 그대로 읽는다
    # (`<\!--` 같은 치환은 JSON 에 없는 이스케이프라 브라우저 JSON.parse 가 실패한다).
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


def inline_md(text: str) -> str:
    """체크포인트 한 줄용 최소 마크다운: `코드` · **굵게** 만. 나머지는 이스케이프."""
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if len(part) >= 2 and part.startswith("`") and part.endswith("`"):
            out.append(f"<code>{esc(part[1:-1])}</code>")
        else:
            out.append(re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(part)))
    return "".join(out)


def script_tag(name: str) -> str:
    url, sri = CDN[name]
    return f'<script src="{url}" integrity="{sri}" crossorigin="anonymous" defer></script>'


def layout(*, title: str, root: str, active: str, body: str, data, scripts: list[str], head_extra: str = "") -> str:
    nav = [("index.html", "dashboard", "대시보드"), ("problems.html", "problems", "문제 목록"),
           ("types.html", "types", "유형별 노트"), ("reports.html", "reports", "보고서")]
    current = ' aria-current="page"'
    nav_html = "".join(
        f'<a href="{root}{href}"{current if key == active else ""}>{label}</a>'
        for href, key, label in nav
    )
    local_scripts = "".join(f'<script src="{root}assets/{s}" defer></script>' for s in scripts)
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 16 16%22%3E%3Crect width=%2216%22 height=%2216%22 rx=%223%22 fill=%22%232a78d6%22/%3E%3C/svg%3E">
<script>try{{var t=localStorage.getItem("study-theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t;}}catch(e){{}}</script>
<link rel="stylesheet" href="{root}assets/style.css">
{head_extra}
</head>
<body>
<header class="site-header">
  <div class="wrap header-row">
    <a class="brand" href="{root}index.html">알고리즘 스터디</a>
    <nav class="site-nav">{nav_html}</nav>
    <button class="theme-toggle" type="button" aria-label="다크 모드 전환" title="다크 모드 전환">◐</button>
  </div>
</header>
<main class="wrap">
{body}
</main>
<footer class="site-footer wrap">1일 1문제 · <a href="{DEFAULT_REPO}">GitHub</a></footer>
<script type="application/json" id="study-data">{json_for_script(data)}</script>
{local_scripts}
</body>
</html>
"""


def list_fields(p: dict) -> dict:
    keys = ["platform", "id", "title", "title_ko", "url", "difficulty", "tags", "date",
            "language", "status", "time_complexity", "space_complexity", "page"]
    return {k: p.get(k) for k in keys if p.get(k) not in (None, "")}


def render_type_chips(types: list[dict], root: str) -> str:
    if not types:
        return '<p class="empty">아직 없음</p>'
    return "".join(
        f'<a class="type-chip" href="{root}types.html#{esc(t["anchor"])}">{esc(t["name"])}'
        f'<span class="num">{len(t["notes"])}</span></a>'
        for t in types)


def render_dashboard(problems: list[dict], types: list[dict] | None = None,
                     reports: list[dict] | None = None) -> str:
    types = collect_type_notes(problems) if types is None else types
    chips = render_type_chips(types, "")
    latest = ""
    if reports:
        r = reports[0]
        latest = f"""<section class="card report-latest">
  <div class="card-head"><h2>최신 보고서</h2><a href="reports.html">전체 보고서</a></div>
  <a class="report-link" href="{esc(r["page"])}"><span class="t">{esc(r["title"])}</span><span class="muted">{esc(r.get("period") or r["date"])} · 보고서 보기 →</span></a>
</section>"""
    body = """
<h1 class="page-title">대시보드</h1>
<section class="tiles" id="tiles" aria-label="요약"></section>
__LATEST__
<section class="card">
  <div class="card-head"><h2>잔디</h2><span class="muted" id="heatmap-caption"></span></div>
  <div class="heatmap-scroll" id="heatmap-scroll"><div class="heatmap" id="heatmap" role="img"></div></div>
  <div class="heatmap-legend muted" aria-hidden="true">적음 <i class="lv0"></i><i class="lv1"></i><i class="lv2"></i><i class="lv3"></i><i class="lv4"></i> 많음</div>
</section>
<div class="grid-3">
  <section class="card"><h2>난이도별</h2><div class="bars" id="dist-difficulty"></div></section>
  <section class="card"><h2>플랫폼별</h2><div class="bars" id="dist-platform"></div></section>
  <section class="card"><h2>상태별</h2><div class="bars" id="dist-status"></div></section>
</div>
<section class="card"><h2>태그별</h2><div class="bars bars-wide" id="dist-tags"></div></section>
<section class="card">
  <div class="card-head"><h2>다음에 볼 때 유의할 점</h2><a href="types.html">유형별 노트 →</a></div>
  <div class="type-chips">__CHIPS__</div>
</section>
<div class="grid-2">
  <section class="card"><div class="card-head"><h2>최근 풀이</h2><a href="problems.html">전체 보기</a></div><ul class="plist" id="recent"></ul></section>
  <section class="card"><div class="card-head"><h2>다시 풀 문제</h2><span class="muted">다시 풀기 · 힌트 참고</span></div><ul class="plist" id="retry"></ul></section>
</div>
"""
    body = body.replace("__CHIPS__", chips).replace("__LATEST__", latest)
    data = {"problems": [list_fields(p) for p in problems], "labels": labels()}
    return layout(title="알고리즘 스터디 대시보드", root="", active="dashboard", body=body,
                  data=data, scripts=["stats.js", "common.js", "dashboard.js"])


def render_list(problems: list[dict]) -> str:
    body = """
<h1 class="page-title">문제 목록</h1>
<form class="filters" id="filters" role="search" onsubmit="return false">
  <label class="f-search"><span class="sr-only">검색</span><input type="search" id="q" placeholder="제목 · 번호 · 태그 검색" autocomplete="off"></label>
  <label><span class="sr-only">난이도</span><select id="f-difficulty"><option value="">난이도 전체</option></select></label>
  <label><span class="sr-only">태그</span><select id="f-tag"><option value="">태그 전체</option></select></label>
  <label><span class="sr-only">플랫폼</span><select id="f-platform"><option value="">플랫폼 전체</option></select></label>
  <label><span class="sr-only">상태</span><select id="f-status"><option value="">상태 전체</option></select></label>
</form>
<p class="muted" id="result-count" aria-live="polite"></p>
<ul class="plist plist-full" id="list"></ul>
"""
    data = {"problems": [list_fields(p) for p in problems], "labels": labels()}
    return layout(title="문제 목록 · 알고리즘 스터디", root="", active="problems", body=body,
                  data=data, scripts=["stats.js", "common.js", "list.js"])


def render_types(problems: list[dict], types: list[dict] | None = None) -> str:
    types = collect_type_notes(problems) if types is None else types
    sections = []
    for t in types:
        rows = []
        for n in t["notes"]:
            srcs = " ".join(
                f'<a class="src" href="{esc(s["page"])}" title="{esc(s["title"])}">{esc(s["id"])}. {esc(s["title"])}</a>'
                for s in n["sources"])
            rows.append(f'<li><span class="note">{inline_md(n["text"])}</span><span class="srcs">{srcs}</span></li>')
        more = (f'<a href="problems.html?tag={esc(t["name"])}">문제 {t["problem_count"]}개 →</a>'
                if t["is_tag"] else '<span class="muted">패턴</span>')
        sections.append(f"""<section class="card type-card" id="{esc(t["anchor"])}">
  <div class="card-head"><h2>{esc(t["name"])} <span class="muted small">{len(t["notes"])}개</span></h2>{more}</div>
  <ul class="notes">{"".join(rows)}</ul>
</section>""")
    empty = '<p class="empty">아직 없음 — 문제 README 의 <code>## 다음에 이 유형 보면</code> 에 쓰면 여기 모인다.</p>'
    body = f"""
<h1 class="page-title">유형별 노트</h1>
<p class="muted lead">문제를 풀고 남긴 "다음에 이 유형 보면" 체크포인트. 같은 유형에 같은 문장을 다시 쓰면 한 줄로 합쳐지고 출처가 늘어난다.</p>
<nav class="type-chips type-index" aria-label="유형 바로가기">{render_type_chips(types, "") if types else ""}</nav>
{"".join(sections) or empty}
"""
    return layout(title="유형별 노트 · 알고리즘 스터디", root="", active="types", body=body,
                  data={}, scripts=["common.js"])  # 서버에서 다 그린다 (같은 데이터는 data/types.json)


HLJS_LANG = {"python": "python", "java": "java", "kotlin": "kotlin", "cpp": "cpp", "c": "c",
             "javascript": "javascript", "typescript": "typescript", "go": "go", "swift": "swift",
             "rust": "rust", "dart": "dart", "sql": "sql"}


def strip_readme_head(readme: str) -> str:
    """README 의 첫 `## ` 앞(제목 · 링크 줄)은 페이지 머리와 겹쳐서 사이트에서는 뺀다."""
    if not readme.startswith("# "):
        return readme
    i = readme.find("\n## ")
    return readme[i + 1:] if i != -1 else readme


def render_problem(p: dict, repo_url: str) -> str:
    folder = Path(p["_dir"])
    readme = (folder / "README.md").read_text(encoding="utf-8")
    code = (folder / p["solution_file"]).read_text(encoding="utf-8")
    root = "../../../"
    lang = HLJS_LANG.get(p["language"].lower(), "plaintext")
    source_url = f"{repo_url}/tree/main/{p['path']}"
    readme_body = strip_readme_head(readme)
    badges = [
        f'<span class="badge diff-{esc(p["difficulty"].lower())}">{esc(p["difficulty"])}</span>',
        f'<span class="badge status-{esc(p["status"])}">{esc(STATUSES[p["status"]])}</span>',
        f'<span class="badge">{esc(p["date"])}</span>',
    ]
    if p.get("time_complexity"):
        badges.append(f'<span class="badge">시간 {esc(p["time_complexity"])}</span>')
    if p.get("space_complexity"):
        badges.append(f'<span class="badge">공간 {esc(p["space_complexity"])}</span>')
    tags = "".join(f'<a class="tag" href="{root}problems.html?tag={esc(t)}">#{esc(t)}</a>' for t in p["tags"])
    subtitle = f'<p class="muted">{esc(p["title_ko"])}</p>' if p.get("title_ko") else ""
    body = f"""
<p class="crumb"><a href="{root}problems.html">← 문제 목록</a></p>
<article class="problem">
  <header class="problem-head">
    <h1 class="page-title">{esc(p["id"])}. {esc(p["title"])}</h1>
    {subtitle}
    <div class="badges">{''.join(badges)}</div>
    <div class="tags">{tags}</div>
    <p class="links"><a href="{esc(p["url"])}" rel="noopener" target="_blank">{esc(PLATFORMS[p["platform"]])} ↗</a> · <a href="{esc(source_url)}" rel="noopener" target="_blank">GitHub ↗</a></p>
  </header>
  <section class="card">
    <h2>내 코드 <span class="muted small">{esc(p["language"])}</span></h2>
    <pre class="code"><code class="language-{lang}">{esc(code)}</code></pre>
  </section>
  <section class="card markdown" id="readme">
    <pre class="readme-raw">{esc(readme_body)}</pre>
  </section>
</article>
"""
    head_extra = "\n".join([
        f'<link rel="stylesheet" href="{CDN["hljs_light"][0]}" integrity="{CDN["hljs_light"][1]}" crossorigin="anonymous" id="hljs-light">',
        f'<link rel="stylesheet" href="{CDN["hljs_dark"][0]}" integrity="{CDN["hljs_dark"][1]}" crossorigin="anonymous" id="hljs-dark" disabled>',
        script_tag("marked"), script_tag("purify"), script_tag("hljs"),
    ])
    data = {"readme": readme_body, "labels": labels(),
            "type_links": {n["type"]: f"{root}types.html#{type_anchor(n['type'])}" for n in p.get("_notes", [])}}
    return layout(title=f"{p['id']}. {p['title']} · 알고리즘 스터디", root=root, active="problems",
                  body=body, data=data, scripts=["common.js", "problem.js"], head_extra=head_extra)


# ---------------------------------------------------------------- 보고서 (reports/*.json)

# 보고서 글 안의 문제 번호: [[347]] (기본 플랫폼 leetcode) · [[boj:1000]]
REPORT_REF_RE = re.compile(r"\[\[(?:(?P<platform>[a-z]+):)?(?P<id>[^\]\s:]+)\]\]")
REPORT_TEXT_LISTS = ["facts", "strengths", "checklist", "next"]


def report_texts(r: dict):
    """보고서 안의 모든 글(문제 번호를 쓸 수 있는 자리)을 돈다."""
    for key in ["lede", "conclusion", "progress_note", "next_note", "footnote"]:
        if isinstance(r.get(key), str):
            yield r[key]
    for key in REPORT_TEXT_LISTS:
        yield from r.get(key, [])
    for row in r.get("progress", []):
        yield row.get("reach", "")
    for h in r.get("habits", []):
        yield h.get("summary", "")
        yield from h.get("evidence", [])
        yield h.get("fix", "")
    for row in r.get("types", []):
        yield from (row.get(k, "") for k in ["problems", "state", "next"])


def validate_report(r: dict, index: dict) -> list[str]:
    errors = []
    for key in ["title", "date"]:
        if not isinstance(r.get(key), str) or not r[key]:
            errors.append(f"'{key}' 가 없다")
    if isinstance(r.get("date"), str):
        try:
            if not DATE_RE.match(r["date"]):
                raise ValueError
            date.fromisoformat(r["date"])
        except ValueError:
            errors.append(f"date '{r['date']}' 는 YYYY-MM-DD 날짜여야 한다")
    for key in REPORT_TEXT_LISTS:
        v = r.get(key, [])
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            errors.append(f"'{key}' 는 문자열 목록이어야 한다")
    for i, row in enumerate(r.get("progress", [])):
        if (row.get("platform", "leetcode"), str(row.get("problem"))) not in index:
            errors.append(f"progress[{i}]: 문제 '{row.get('problem')}' 가 problems/ 에 없다")
        pct = row.get("percent")
        if not isinstance(pct, (int, float)) or not 0 <= pct <= 100:
            errors.append(f"progress[{i}]: percent 는 0~100 숫자여야 한다")
    for i, h in enumerate(r.get("habits", [])):
        if not h.get("title"):
            errors.append(f"habits[{i}]: 'title' 가 없다")
    if errors:  # 모양이 틀리면 글을 돌지 않는다
        return errors
    for text in report_texts(r):
        for m in REPORT_REF_RE.finditer(text):
            if (m["platform"] or "leetcode", m["id"]) not in index:
                errors.append(f"{m[0]} 가 problems/ 에 없다")
    return errors


def load_reports(problems: list[dict], reports_dir: Path = REPORTS_DIR) -> list[dict]:
    """reports/*.json 을 읽어 검사한다. 최신(date) 먼저. 오류가 하나라도 있으면 MetaError."""
    index = {(p["platform"], p["id"]): p for p in problems}
    reports, errors = [], []
    for path in sorted(reports_dir.glob("*.json")):
        rel = path.relative_to(reports_dir.parent).as_posix()
        try:
            r = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{rel}: JSON 오류 {e}")
            continue
        if not isinstance(r, dict):
            errors.append(f"{rel}: 객체여야 한다")
            continue
        errors += [f"{rel}: {e}" for e in validate_report(r, index)]
        r = dict(r, slug=path.stem, page=f"reports/{path.stem}/")
        reports.append(r)
    if errors:
        raise MetaError("\n".join(errors))
    reports.sort(key=lambda r: (r["date"], r["slug"]), reverse=True)
    return reports


def report_md(text: str, root: str, index: dict) -> str:
    """inline_md + [[번호]] → 사이트의 문제 페이지 링크."""
    def link(m):
        p = index[(m["platform"] or "leetcode", m["id"])]
        return f'<a class="pref" href="{root}{esc(p["page"])}" title="{esc(p["title"])}">{esc(p["id"])}</a>'
    return REPORT_REF_RE.sub(link, inline_md(text))


def render_report(r: dict, problems: list[dict]) -> str:
    root = "../../"
    index = {(p["platform"], p["id"]): p for p in problems}
    md = lambda t: report_md(t, root, index)  # noqa: E731
    parts = []
    if r.get("conclusion"):
        parts.append(f'<section class="card"><h2>한 줄 결론</h2><p class="report-p">{md(r["conclusion"])}</p></section>')
    if r.get("progress"):
        chips = []
        for row in r["progress"]:
            p = index.get((row.get("platform", "leetcode"), str(row["problem"])))
            label = row.get("label") or p["title"]
            pct = max(0, min(100, row["percent"]))
            topic = f' · {esc(row["topic"])}' if row.get("topic") else ""
            chips.append(f"""<li class="rchip">
  <a class="t" href="{root}{esc(p["page"])}" title="{esc(p["title"])}">{esc(p["id"])}. {esc(label)}</a>
  <span class="meta"><span class="badge diff-{esc(p["difficulty"].lower())}">{esc(p["difficulty"])}</span>{esc(p["date"][5:].replace("-", "/"))}{topic}</span>
  <span class="track" role="img" aria-label="도달 {pct}%"><span class="fill" style="width:{pct}%"></span></span>
  <span class="reach">{md(row.get("reach", ""))}</span>
</li>""")
        note = f'<p class="muted small-p">{md(r["progress_note"])}</p>' if r.get("progress_note") else ""
        parts.append(f'<section class="card"><h2>문제별로 어디까지 왔나</h2>{note}<ul class="rchips">{"".join(chips)}</ul></section>')
    if r.get("habits"):
        items = []
        for h in r["habits"]:
            summary = f'<p class="report-p">{md(h["summary"])}</p>' if h.get("summary") else ""
            ev = "".join(f"<li>{md(e)}</li>" for e in h.get("evidence", []))
            ev = f'<ul class="evidence">{ev}</ul>' if ev else ""
            fix = f'<p class="fix">{md(h["fix"])}</p>' if h.get("fix") else ""
            items.append(f'<li class="habit"><h3>{inline_md(h["title"])}</h3>{summary}{ev}{fix}</li>')
        parts.append(f'<section class="card"><h2>고칠 습관 <span class="muted small">영향 큰 순서</span></h2><ol class="habits">{"".join(items)}</ol></section>')
    if r.get("strengths"):
        lis = "".join(f"<li>{md(t)}</li>" for t in r["strengths"])
        parts.append(f'<section class="card report-good"><h2>잘하고 있는 것</h2><ul class="report-list">{lis}</ul></section>')
    if r.get("types"):
        rows = "".join(
            f'<tr><td>{esc(t.get("type", ""))}</td><td>{md(t.get("problems", ""))}</td>'
            f'<td>{md(t.get("state", ""))}</td><td>{md(t.get("next", ""))}</td></tr>'
            for t in r["types"])
        parts.append(f"""<section class="card"><h2>유형별 현황</h2><div class="table-scroll"><table class="report-table">
<thead><tr><th>유형</th><th>푼 문제</th><th>상태</th><th>다음에 이 유형 보면</th></tr></thead>
<tbody>{rows}</tbody></table></div></section>""")
    if r.get("checklist"):
        lis = "".join(f"<li>{md(t)}</li>" for t in r["checklist"])
        parts.append(f'<section class="card"><h2>풀기 전 30초 체크리스트</h2><ol class="report-list">{lis}</ol></section>')
    if r.get("next"):
        note = f'<p class="muted small-p">{md(r["next_note"])}</p>' if r.get("next_note") else ""
        lis = "".join(f"<li>{md(t)}</li>" for t in r["next"])
        parts.append(f'<section class="card"><h2>다음에 풀면 좋은 문제</h2>{note}<ul class="report-list">{lis}</ul></section>')
    facts = "".join(f"<span>{md(f)}</span>" for f in r.get("facts", []))
    body = f"""
<p class="crumb"><a href="{root}reports.html">← 보고서 목록</a></p>
<article class="report">
  <header class="report-head">
    <p class="eyebrow">{esc(r.get("period") or r["date"])}</p>
    <h1 class="page-title">{esc(r["title"])}</h1>
    {f'<p class="lead">{md(r["lede"])}</p>' if r.get("lede") else ""}
    {f'<div class="report-facts">{facts}</div>' if facts else ""}
  </header>
  {"".join(parts)}
  {f'<p class="muted small-p">{md(r["footnote"])}</p>' if r.get("footnote") else ""}
</article>
"""
    return layout(title=f"{r['title']} · 알고리즘 스터디", root=root, active="reports", body=body,
                  data={}, scripts=["common.js"])


def render_reports_index(reports: list[dict]) -> str:
    rows = "".join(
        f'<li><a class="row" href="{esc(r["page"])}"><span class="t">{esc(r["title"])}</span>'
        f'<span class="date">{esc(r["date"])}</span>'
        f'<span class="meta">{esc(r.get("period") or "")}</span></a></li>'
        for r in reports)
    empty = '<p class="empty">아직 없음 — <code>reports/</code> 에 JSON 을 두면 여기 모인다.</p>'
    body = f"""
<h1 class="page-title">보고서</h1>
<p class="muted lead">여러 문제를 모아 다시 읽고 정리한 점검 보고서. 최신 순.</p>
{f'<ul class="plist plist-full">{rows}</ul>' if reports else empty}
"""
    return layout(title="보고서 · 알고리즘 스터디", root="", active="reports", body=body,
                  data={}, scripts=["common.js"])


def labels() -> dict:
    return {"status": STATUSES, "platform": PLATFORMS, "difficulty": DIFFICULTIES}


# ---------------------------------------------------------------- 빌드

def build(out: Path, repo_url: str, problems_dir: Path = PROBLEMS_DIR,
          reports_dir: Path | None = None) -> list[dict]:
    problems = load_problems(problems_dir)
    # 보고서는 problems/ 옆의 reports/ (시험이 임시 폴더로 빌드할 때도 저장소 보고서를 섞지 않게)
    reports = load_reports(problems, problems_dir.parent / "reports" if reports_dir is None else reports_dir)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copytree(ASSETS_DIR, out / "assets")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    (out / "problems.html").write_text(render_list(problems), encoding="utf-8")
    types = collect_type_notes(problems)
    (out / "index.html").write_text(render_dashboard(problems, types, reports), encoding="utf-8")
    (out / "types.html").write_text(render_types(problems, types), encoding="utf-8")
    (out / "data").mkdir()
    (out / "data" / "problems.json").write_text(
        json.dumps([list_fields(p) for p in problems], ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "data" / "types.json").write_text(json.dumps(types, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "reports.html").write_text(render_reports_index(reports), encoding="utf-8")
    for r in reports:
        page_dir = out / r["page"]
        page_dir.mkdir(parents=True)
        (page_dir / "index.html").write_text(render_report(r, problems), encoding="utf-8")
    for p in problems:
        page_dir = out / p["page"]
        page_dir.mkdir(parents=True)
        (page_dir / "index.html").write_text(render_problem(p, repo_url), encoding="utf-8")
    return problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--check", action="store_true", help="메타 검사만 하고 사이트는 만들지 않는다")
    args = ap.parse_args(argv)
    repo = os.environ.get("GITHUB_REPOSITORY")
    repo_url = f"https://github.com/{repo}" if repo else DEFAULT_REPO
    try:
        if args.check:
            problems = load_problems()
            load_reports(problems)
        else:
            problems = build(args.out, repo_url)
    except MetaError as e:
        print("메타 오류:\n" + str(e), file=sys.stderr)
        return 1
    for w in readme_todo_warnings(problems):
        print("경고:", w, file=sys.stderr)
    where = "검사 통과" if args.check else f"→ {args.out}"
    print(f"문제 {len(problems)}개 {where}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
