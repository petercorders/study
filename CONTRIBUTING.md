# 매일 풀이 추가하기

## 한 줄 명령

```sh
python3 scripts/add_problem.py --platform leetcode --id 3 \
  --url https://leetcode.com/problems/longest-substring-without-repeating-characters/ \
  --file /path/to/code.py --difficulty Medium --tags "Hash Table,String,Sliding Window" \
  --date 2026-12-03 --time "O(n·k)" --space "O(k)"
```

만들어지는 것 — `problems/<platform>/<번호 4자리>-<slug>/`

| 파일 | 내용 |
|---|---|
| `solution.<확장자>` | 받은 코드 **그대로** (주석 · 공백 포함, 고치지 않는다) |
| `meta.json` | 대시보드가 읽는 유일한 데이터 |
| `README.md` | 분석 뼈대 (`TODO` 자리를 채운다) |

옵션

| 옵션 | 기본값 | 설명 |
|---|---|---|
| `--platform` | (필수) | `leetcode` · `programmers` · `boj` · `other` |
| `--id` | (필수) | 문제 번호. 숫자면 폴더에서 4자리로 채운다 |
| `--url` · `--file` | (필수) | 문제 링크 · 코드 파일 |
| `--title` | LeetCode 는 주소에서 | 다른 플랫폼은 필수. `--title-ko` 로 한국어 제목 추가 |
| `--difficulty` | `Unrated` | `Easy` · `Medium` · `Hard` · `Unrated` |
| `--tags` | 없음 | 쉼표로 구분. `hashtable` → `Hash Table` 처럼 흔한 표기는 맞춰 준다 |
| `--date` | 오늘 | 푼 날 `YYYY-MM-DD` (잔디 · 연속 일수 기준) |
| `--status` | `self` | `self` 혼자 풂 · `hint` 힌트 참고 · `retry` 다시 풀기 (`hint` · `retry` 는 대시보드 '다시 풀 문제' 에 나온다) |
| `--time` · `--space` | 빈 값 | 내 풀이의 복잡도 |
| `--language` | 확장자로 | `.py` → `python` 등 |

## 순서

1. 위 명령으로 폴더를 만든다.
2. `README.md` 의 `TODO` 를 짧게 채운다: 문제(한 줄) · 생각의 흐름(아래) · 내 풀이(3~4줄) · 복잡도(시간/공간) · 아쉬운 점(2~3개) · 개선 풀이(한 줄 + 코드 1개) · 배운 점(1~2줄) · 다음에 이 유형 보면(1~3줄). 케이스 표처럼 긴 건 `<details>` 로 접는다.
   - **생각의 흐름** — 문제를 보고 어디서 무엇을 보고 어떤 생각을 했어야 했나. 단서 → 생각 → 결정을 2~4쌍:
     `1. 👀 문제 본문 · 제약의 실제 문장/숫자 인용` → `- 💭 그 단서가 뜻하는 것` → `- ➡️ 그래서 고를 알고리즘 · 자료구조`.
     인용은 문제 페이지 원문 그대로(지어내지 않는다). 끝에 `> 🧭 내 풀이는:` 한 줄 — 코드 주석의 생각이 이 흐름에서 어디까지 왔고 무엇을 놓쳤나.
     '문제' 바로 다음에 둔다: 문제 문장에서 바로 이어 읽히고, 아래 내 풀이 · 개선 풀이를 읽을 기준이 된다.
   - **다음에 이 유형 보면** — 맨 끝. 이 문제에서 배운 것 중 같은 유형 다음 문제에 바로 확인할 체크포인트 1~3개.
     한 줄 = `- **유형**: 체크포인트` (예: `- **Hash Table**: 여러 그룹을 동시에 중복 체크하면 키를 (그룹, 값) 으로`).
     유형은 태그 이름 그대로 쓴다(대소문자 · 공백만 다르면 같은 유형). 태그에 없는 패턴(`Greedy` 등)도 된다.
     사이트 **유형별 노트**(`types.html`)가 모든 README 에서 자동으로 모아 유형별로 보여 주고, 줄마다 출처 문제를 잇는다.
     앞 문제와 **같은 문장**을 쓰면 한 줄로 합쳐지고 출처만 늘어난다 — 비슷한 체크포인트를 합치고 싶으면 앞 문제의 문장을 그대로 복사한다.
     따로 정리 파일을 두지 않는 이유: 풀 때 README 한 곳만 쓰면 되고, 맞춰 둘 파일이 없다.
     형식이 틀린 `- ` 줄은 `--check` 가 오류로 막는다(사이트에서 조용히 빠지지 않게).
3. 확인: `python3 scripts/build_site.py --check` (메타 오류면 실패, 남은 `TODO` 는 경고).
4. 브랜치에 커밋 → PR → main 에 머지되면 GitHub Actions 가 사이트를 다시 만들어 배포한다.

나중에 다시 풀어 상태가 바뀌면 `meta.json` 의 `status` 만 고친다.

## 점검 보고서 추가하기

여러 문제를 모아 다시 정리한 보고서는 `reports/<YYYY-MM-DD>-<이름>.json` 하나로 둔다 (예: `reports/2026-12-12-midterm.json` 을 복사해서 고친다).
빌드가 `reports.html`(최신 순 목록) · `reports/<파일 이름>/`(보고서 페이지)를 만들고, 대시보드에 최신 보고서 카드가 뜬다.

- 필수는 `title` · `date`. 나머지 칸(`period` · `lede` · `facts` · `conclusion` · `progress` · `habits` · `strengths` · `types` · `checklist` · `next` · `footnote`)은 없으면 그 섹션이 빠진다.
- 글 안에서는 `` `코드` `` · `**굵게**` 와 문제 번호 `[[347]]`(LeetCode) · `[[boj:1000]]` 을 쓸 수 있다. 번호는 사이트의 문제 페이지 링크가 된다.
- `progress` 한 줄 = `{"problem": "347", "label": "짧은 제목", "topic": "Heap", "percent": 66, "reach": "어디까지 왔나"}` — 난이도 · 날짜는 문제 `meta.json` 에서 가져온다.
- `problems/` 에 없는 번호 · 틀린 날짜 · 0~100 밖의 `percent` 는 `--check` 가 오류로 막는다.

## 로컬에서 사이트 보기

```sh
python3 scripts/build_site.py          # _site/ 생성
python3 -m http.server -d _site 8000   # http://localhost:8000
```

## meta.json 필드

| 필드 | 필수 | 예 |
|---|---|---|
| `platform` | ✓ | `"leetcode"` (폴더 이름과 같아야 한다) |
| `id` | ✓ | `"3"` |
| `title` | ✓ | `"Longest Substring Without Repeating Characters"` |
| `title_ko` | | `"중복 없는 가장 긴 부분 문자열"` |
| `url` | ✓ | 문제 링크 |
| `difficulty` | ✓ | `"Medium"` |
| `tags` | ✓ | `["Hash Table", "String"]` (빈 목록 가능) |
| `date` | ✓ | `"2026-12-03"` |
| `language` | ✓ | `"python"` |
| `status` | ✓ | `"self"` · `"hint"` · `"retry"` |
| `time_complexity` · `space_complexity` | | `"O(n)"` |
| `solution_file` | ✓ | `"solution.py"` |

## 테스트

```sh
python3 -m unittest discover -s tests
node tests/stats.test.js
```
