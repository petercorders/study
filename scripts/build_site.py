#!/usr/bin/env python3
"""problems/**/meta.json 을 모아 GitHub Pages 용 정적 사이트를 만든다.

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
ASSETS_DIR = ROOT / "site" / "assets"
DEFAULT_OUT = ROOT / "_site"
DEFAULT_REPO = "https://github.com/petercorders/study"

STATUSES = {"self": "혼자 풂", "hint": "힌트 참고", "retry": "다시 풀기"}
DIFFICULTIES = ["Easy", "Medium", "Hard", "Unrated"]
PLATFORMS = {"leetcode": "LeetCode", "programmers": "프로그래머스", "boj": "백준", "other": "기타"}
REQUIRED = ["platform", "id", "title", "url", "difficulty", "tags", "date", "language", "status"]
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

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


# ---------------------------------------------------------------- HTML

def esc(s) -> str:
    return html.escape(str(s), quote=True)


def json_for_script(data) -> str:
    """<script type=application/json> 안에 안전하게 넣는다."""
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")


def script_tag(name: str) -> str:
    url, sri = CDN[name]
    return f'<script src="{url}" integrity="{sri}" crossorigin="anonymous" defer></script>'


def layout(*, title: str, root: str, active: str, body: str, data, scripts: list[str], head_extra: str = "") -> str:
    nav = [("index.html", "dashboard", "대시보드"), ("problems.html", "problems", "문제 목록")]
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


def render_dashboard(problems: list[dict]) -> str:
    body = """
<h1 class="page-title">대시보드</h1>
<section class="tiles" id="tiles" aria-label="요약"></section>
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
<div class="grid-2">
  <section class="card"><div class="card-head"><h2>최근 풀이</h2><a href="problems.html">전체 보기</a></div><ul class="plist" id="recent"></ul></section>
  <section class="card"><div class="card-head"><h2>다시 풀 문제</h2><span class="muted">다시 풀기 · 힌트 참고</span></div><ul class="plist" id="retry"></ul></section>
</div>
"""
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
    data = {"readme": readme_body, "labels": labels()}
    return layout(title=f"{p['id']}. {p['title']} · 알고리즘 스터디", root=root, active="problems",
                  body=body, data=data, scripts=["common.js", "problem.js"], head_extra=head_extra)


def labels() -> dict:
    return {"status": STATUSES, "platform": PLATFORMS, "difficulty": DIFFICULTIES}


# ---------------------------------------------------------------- 빌드

def build(out: Path, repo_url: str, problems_dir: Path = PROBLEMS_DIR) -> list[dict]:
    problems = load_problems(problems_dir)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copytree(ASSETS_DIR, out / "assets")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    (out / "index.html").write_text(render_dashboard(problems), encoding="utf-8")
    (out / "problems.html").write_text(render_list(problems), encoding="utf-8")
    (out / "data").mkdir()
    (out / "data" / "problems.json").write_text(
        json.dumps([list_fields(p) for p in problems], ensure_ascii=False, indent=2), encoding="utf-8")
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
