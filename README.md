# study
매일 알고리즘 풀이 기록 · 분석 · 대시보드 (GitHub Pages)

**사이트: https://petercorders.github.io/study/**

- `problems/<platform>/<번호>-<slug>/` — 문제 하나당 폴더 하나: 원본 코드(`solution.*`), 분석(`README.md`), 메타(`meta.json`)
- `scripts/add_problem.py` — 새 풀이 폴더 만들기 ([CONTRIBUTING.md](CONTRIBUTING.md))
- `scripts/build_site.py` — 메타를 모아 `_site/` 정적 사이트 생성 (main 머지 시 GitHub Actions 가 배포)
- `site/assets/` — 대시보드 · 목록 · 문제 페이지의 CSS/JS

풀이 목록 · 통계(잔디 · 연속 일수 · 유형별 분포)는 사이트에서 본다.
유형별로 '다음에 볼 때 유의할 점' 은 [유형별 노트](https://petercorders.github.io/study/types.html) 에 모인다(각 문제 README 의 `## 다음에 이 유형 보면` 에서 자동 수집).
