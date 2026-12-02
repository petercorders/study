#!/usr/bin/env python3
"""새 풀이 폴더(코드 · meta.json · README 뼈대)를 만든다. 표준 라이브러리만 쓴다.

예:
    python3 scripts/add_problem.py --platform leetcode \\
        --url https://leetcode.com/problems/two-sum/ --id 1 \\
        --file ~/Downloads/two_sum.py --difficulty Easy --tags "Array,Hash Table"

- 제목은 --title 이 없으면 LeetCode 주소의 slug 로 만든다(two-sum → Two Sum).
- 날짜는 --date 가 없으면 오늘, 언어는 --language 가 없으면 파일 확장자로 정한다.
- 이미 있는 폴더는 덮어쓰지 않는다(--force 로만).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_site import DIFFICULTIES, PLATFORMS, STATUSES, validate_meta  # noqa: E402

EXT_LANG = {".py": "python", ".java": "java", ".kt": "kotlin", ".cpp": "cpp", ".cc": "cpp", ".c": "c",
            ".js": "javascript", ".ts": "typescript", ".go": "go", ".swift": "swift", ".rs": "rust",
            ".dart": "dart", ".sql": "sql"}

# 흔한 표기를 LeetCode 태그 이름으로 맞춘다(대시보드 분포가 갈라지지 않게).
TAG_ALIASES = {"hashtable": "Hash Table", "hash table": "Hash Table", "hashmap": "Hash Table",
               "sliding window": "Sliding Window", "two pointers": "Two Pointers", "dp": "Dynamic Programming",
               "dynamic programming": "Dynamic Programming", "bfs": "Breadth-First Search",
               "dfs": "Depth-First Search", "binary search": "Binary Search", "string": "String",
               "array": "Array", "greedy": "Greedy", "sorting": "Sorting", "stack": "Stack",
               "heap": "Heap (Priority Queue)", "graph": "Graph", "tree": "Tree", "math": "Math"}

README_TEMPLATE = """# {id}. {title}

- 문제: {url}
- 난이도: {difficulty} · 푼 날: {date} · 언어: {language} · 상태: {status_label}

## 문제 요약

TODO: 입력 · 출력 · 제약을 두세 줄로.

## 내 접근

TODO: 코드의 생각 흐름(주석 포함)을 풀어서.

## 복잡도

| | 내 풀이 |
|---|---|
| 시간 | TODO |
| 공간 | TODO |

## 정답 여부 · 확인한 케이스

TODO: 실제로 돌려 본 입력과 결과.

## 엣지 케이스

TODO

## 더 나은 풀이

TODO: 코드와 함께, 무엇이 왜 나아지는지.

## 배운 점

TODO

## 태그

{tags_line}
"""


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s


def leetcode_slug(url: str) -> str | None:
    m = re.search(r"/problems/([a-z0-9-]+)", urlparse(url).path)
    return m.group(1) if m else None


def title_from_slug(slug: str) -> str:
    small = {"a", "an", "and", "of", "the", "in", "on", "to", "or", "for", "by", "at"}
    words = slug.split("-")
    return " ".join(w if (i and w in small) else w.capitalize() for i, w in enumerate(words))


def normalize_tags(raw: str) -> list[str]:
    out = []
    for t in raw.split(","):
        t = t.strip()
        if not t:
            continue
        t = TAG_ALIASES.get(t.lower(), t)
        if t not in out:
            out.append(t)
    return out


def folder_name(platform: str, pid: str, slug: str) -> str:
    num = pid.zfill(4) if pid.isdigit() else slugify(pid)
    return f"{num}-{slug}" if slug else num


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--platform", required=True, choices=list(PLATFORMS))
    ap.add_argument("--url", required=True, help="문제 링크")
    ap.add_argument("--file", required=True, type=Path, help="풀이 코드 파일 (그대로 복사한다)")
    ap.add_argument("--id", required=True, help="문제 번호 (LeetCode 3 → 3)")
    ap.add_argument("--title", help="제목 (LeetCode 는 생략하면 주소에서 만든다)")
    ap.add_argument("--title-ko", help="한국어 제목 (선택)")
    ap.add_argument("--slug", help="폴더 이름 뒷부분 (생략하면 제목에서)")
    ap.add_argument("--difficulty", default="Unrated", choices=DIFFICULTIES)
    ap.add_argument("--tags", default="", help='쉼표로 구분: "Hash Table,String"')
    ap.add_argument("--date", default=date.today().isoformat(), help="푼 날 YYYY-MM-DD (기본 오늘)")
    ap.add_argument("--language", help="생략하면 확장자로")
    ap.add_argument("--status", default="self", choices=list(STATUSES),
                    help="self=스스로 풂, hint=힌트 봄, retry=다시 풀기")
    ap.add_argument("--time", dest="time_complexity", default="", help='시간 복잡도 예: "O(n)"')
    ap.add_argument("--space", dest="space_complexity", default="", help='공간 복잡도 예: "O(1)"')
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)  # 시험용
    ap.add_argument("--force", action="store_true", help="이미 있는 폴더를 덮어쓴다")
    return ap.parse_args(argv)


def add_problem(args) -> Path:
    src = args.file.expanduser()
    if not src.is_file():
        raise SystemExit(f"코드 파일이 없다: {src}")

    title = args.title
    lc_slug = leetcode_slug(args.url) if args.platform == "leetcode" else None
    if not title:
        if not lc_slug:
            raise SystemExit("--title 이 필요하다 (주소에서 제목을 만들 수 없다)")
        title = title_from_slug(lc_slug)
    slug = args.slug or lc_slug or slugify(title)

    language = args.language or EXT_LANG.get(src.suffix.lower())
    if not language:
        raise SystemExit(f"확장자 {src.suffix!r} 로 언어를 모른다 — --language 를 주세요")

    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
            raise ValueError
        date.fromisoformat(args.date)
    except ValueError:
        raise SystemExit(f"--date 는 YYYY-MM-DD 여야 한다: {args.date!r}")

    pid = str(args.id).strip()
    folder = args.root / "problems" / args.platform / folder_name(args.platform, pid, slug)
    if folder.exists() and not args.force:
        raise SystemExit(f"이미 있다: {folder.relative_to(args.root)} (덮어쓰려면 --force)")

    tags = normalize_tags(args.tags)
    solution_file = "solution" + src.suffix.lower()
    meta = {
        "platform": args.platform,
        "id": pid,
        "title": title,
        "url": args.url,
        "difficulty": args.difficulty,
        "tags": tags,
        "date": args.date,
        "language": language,
        "status": args.status,
        "time_complexity": args.time_complexity,
        "space_complexity": args.space_complexity,
        "solution_file": solution_file,
    }
    if args.title_ko:
        meta["title_ko"] = args.title_ko

    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, folder / solution_file)  # 원본 그대로 (주석 · 공백 포함)
    readme = folder / "README.md"
    if not readme.exists() or args.force:
        readme.write_text(README_TEMPLATE.format(
            id=pid, title=title, url=args.url, difficulty=args.difficulty, date=args.date,
            language=language, status_label=STATUSES[args.status],
            tags_line=" ".join(f"`{t}`" for t in tags) or "TODO"), encoding="utf-8")
    (folder / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    errors = validate_meta(meta, folder)
    if errors:
        raise SystemExit("meta 오류: " + "; ".join(errors))
    if not tags:
        print("경고: 태그가 비어 있다 — 대시보드 유형별 분포에 안 잡힌다", file=sys.stderr)
    return folder


def main(argv=None) -> int:
    args = parse_args(argv)
    folder = add_problem(args)
    print(f"만들었다: {folder.relative_to(args.root.resolve()) if folder.is_relative_to(args.root.resolve()) else folder}")
    print("다음: README.md 의 TODO 를 채우고 meta.json 의 time/space 복잡도를 확인한 뒤 커밋.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
