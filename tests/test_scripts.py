"""add_problem.py · build_site.py 테스트. 실행: python3 -m unittest discover -s tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import add_problem  # noqa: E402
import build_site  # noqa: E402


class AddProblemTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.code = self.root / "my.py"
        # 주석 · 끝 공백 · 한글이 그대로 남는지 본다
        self.code.write_text("class Solution:  \n    ##한글 주석 \n    pass\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_add(self, *extra):
        argv = ["--platform", "leetcode", "--url", "https://leetcode.com/problems/two-sum/",
                "--id", "1", "--file", str(self.code), "--date", "2026-12-01", "--root", str(self.root), *extra]
        return add_problem.add_problem(add_problem.parse_args(argv))

    def test_creates_folder_meta_readme_and_copies_code_verbatim(self):
        folder = self.run_add("--tags", "array, hashtable ,Array", "--difficulty", "Easy")
        self.assertEqual(folder, self.root / "problems/leetcode/0001-two-sum")
        self.assertEqual((folder / "solution.py").read_bytes(), self.code.read_bytes())
        meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["title"], "Two Sum")
        self.assertEqual(meta["language"], "python")
        self.assertEqual(meta["tags"], ["Array", "Hash Table"])  # 별칭 정리 + 중복 제거
        self.assertEqual(meta["status"], "self")
        self.assertIn("TODO", (folder / "README.md").read_text(encoding="utf-8"))

    def test_readme_template_is_short_and_fills_known_values(self):
        folder = self.run_add("--difficulty", "Easy", "--time", "O(n)")
        readme = (folder / "README.md").read_text(encoding="utf-8")
        heads = [l for l in readme.splitlines() if l.startswith("## ")]
        self.assertEqual(heads, ["## 문제", "## 생각의 흐름", "## 내 풀이", "## 복잡도", "## 아쉬운 점", "## 개선 풀이", "## 배운 점",
                                 "## 다음에 이 유형 보면"])
        self.assertIn("[LeetCode](https://leetcode.com/problems/two-sum/) · Easy · 2026-12-01", readme)
        self.assertIn("- 시간: O(n)", readme)
        self.assertIn("- 공간: TODO", readme)
        self.assertIn("```python", readme)
        # 생각의 흐름: 단서(👀) → 생각(💭) → 결정(➡️) 한 쌍과 '내 풀이는' 한 줄
        flow = readme.split("## 생각의 흐름", 1)[1].split("## 내 풀이", 1)[0]
        self.assertLess(flow.index("1. 👀"), flow.index("- 💭"))
        self.assertLess(flow.index("- 💭"), flow.index("- ➡️"))
        self.assertIn("> 🧭 내 풀이는:", flow)
        self.assertNotIn("### 이렇게 풀었어야", readme)

    def test_readme_template_type_notes_use_first_tag_and_stay_off_site_until_filled(self):
        folder = self.run_add("--tags", "hashtable,Array")
        readme = (folder / "README.md").read_text(encoding="utf-8")
        notes = readme.split("## 다음에 이 유형 보면", 1)[1]
        self.assertIn("- **Hash Table**: TODO", notes)
        # 뼈대 줄은 형식은 맞지만(오류 아님) TODO 라 사이트에 모이지 않는다
        self.assertEqual(build_site.parse_type_notes(readme), ([], []))
        folder2 = self.run_add("--force", "--tags", "")
        self.assertIn("- **유형**: TODO", (folder2 / "README.md").read_text(encoding="utf-8"))

    def test_title_from_slug_keeps_leetcode_style(self):
        self.assertEqual(add_problem.title_from_slug("longest-substring-without-repeating-characters"),
                         "Longest Substring Without Repeating Characters")
        self.assertEqual(add_problem.title_from_slug("median-of-two-sorted-arrays"), "Median of Two Sorted Arrays")

    def test_refuses_to_overwrite_existing_folder(self):
        self.run_add()
        with self.assertRaises(SystemExit):
            self.run_add()

    def test_rejects_bad_date_without_creating_folder(self):
        with self.assertRaises(SystemExit):
            self.run_add("--date", "2026-13-01")
        self.assertFalse((self.root / "problems").exists())

    def test_non_leetcode_needs_title(self):
        argv = ["--platform", "boj", "--url", "https://www.acmicpc.net/problem/1000", "--id", "1000",
                "--file", str(self.code), "--root", str(self.root)]
        with self.assertRaises(SystemExit):
            add_problem.add_problem(add_problem.parse_args(argv))
        folder = add_problem.add_problem(add_problem.parse_args(argv + ["--title", "A+B"]))
        self.assertEqual(folder.name, "1000-a-b")


class BuildSiteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.problems = self.root / "problems"

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, folder, **meta):
        d = self.problems / folder
        d.mkdir(parents=True)
        base = {"platform": folder.split("/")[0], "id": "1", "title": "T", "url": "https://x", "difficulty": "Easy",
                "tags": ["Array"], "date": "2026-12-01", "language": "python", "status": "self",
                "solution_file": "solution.py"}
        base.update(meta)
        (d / "meta.json").write_text(json.dumps(base), encoding="utf-8")
        (d / "solution.py").write_text("print('</script><script>alert(1)</script>')\n", encoding="utf-8")
        (d / "README.md").write_text("# T\n\n## 문제 요약\n</script>\n", encoding="utf-8")
        return d

    def test_builds_all_pages_and_escapes_script_breakout(self):
        self.make("leetcode/0001-t")
        self.make("boj/1000-a", id="1000", date="2026-12-02", status="retry")
        out = self.root / "_site"
        problems = build_site.build(out, "https://github.com/o/r", self.problems)
        self.assertEqual(len(problems), 2)
        for rel in ["index.html", "problems.html", "data/problems.json", "assets/stats.js",
                    "p/leetcode/0001-t/index.html", "p/boj/1000-a/index.html"]:
            self.assertTrue((out / rel).is_file(), rel)
        page = (out / "p/leetcode/0001-t/index.html").read_text(encoding="utf-8")
        # 코드 · README 의 </script> 가 페이지 스크립트를 끊지 않는다
        self.assertEqual(page.count("</script>"), page.count("<script"))
        self.assertIn("&lt;/script&gt;&lt;script&gt;alert(1)", page)
        data = json.loads((out / "data/problems.json").read_text(encoding="utf-8"))
        self.assertEqual({p["page"] for p in data}, {"p/leetcode/0001-t/", "p/boj/1000-a/"})
        self.assertNotIn("_dir", data[0])  # 로컬 경로가 공개 데이터에 새지 않는다

    def test_page_data_survives_html_comment_and_script_close(self):
        d = self.make("leetcode/0001-t")
        (d / "README.md").write_text("## 문제\n\n<!-- 메모 -->\n</script><!--\n", encoding="utf-8")
        out = self.root / "_site"
        build_site.build(out, "https://github.com/o/r", self.problems)
        page = (out / "p/leetcode/0001-t/index.html").read_text(encoding="utf-8")
        raw = page.split('id="study-data">')[1].split("</script>")[0]
        self.assertNotIn("<", raw)
        self.assertNotIn("\\!", raw)  # JSON 에 없는 이스케이프 → 브라우저 JSON.parse 실패
        self.assertEqual(json.loads(raw)["readme"], "## 문제\n\n<!-- 메모 -->\n</script><!--\n")

    def test_problem_page_drops_readme_title_and_link_line(self):
        d = self.make("leetcode/0001-t")
        (d / "README.md").write_text("# 1. T\n\n[LeetCode](https://x) · Easy\n\n## 문제\n\n요약\n", encoding="utf-8")
        out = self.root / "_site"
        build_site.build(out, "https://github.com/o/r", self.problems)
        page = (out / "p/leetcode/0001-t/index.html").read_text(encoding="utf-8")
        data = json.loads(page.split('id="study-data">')[1].split("</script>")[0])
        self.assertEqual(data["readme"], "## 문제\n\n요약\n")
        self.assertNotIn("# 1. T", page.split('id="readme"')[1])
        # 제목 줄이 없으면 그대로 둔다
        self.assertEqual(build_site.strip_readme_head("## 문제\nx"), "## 문제\nx")
        self.assertEqual(build_site.strip_readme_head("# 제목만"), "# 제목만")

    def test_invalid_meta_fails_with_all_errors(self):
        self.make("leetcode/0001-t", status="done", date="2026-02-30")
        self.make("leetcode/0002-u", id="2", tags="Array")  # 목록이 아닌 문자열
        with self.assertRaises(build_site.MetaError) as cm:
            build_site.load_problems(self.problems)
        msg = str(cm.exception)
        self.assertIn("status 'done'", msg)
        self.assertIn("없는 날짜", msg)
        self.assertIn("0002-u: tags", msg)

    def test_platform_must_match_folder_and_ids_unique(self):
        self.make("leetcode/0001-t", platform="boj")
        with self.assertRaises(build_site.MetaError):
            build_site.load_problems(self.problems)

    def test_duplicate_problem_rejected(self):
        self.make("leetcode/0001-t")
        self.make("leetcode/0001-t-copy")
        with self.assertRaises(build_site.MetaError) as cm:
            build_site.load_problems(self.problems)
        self.assertIn("겹친다", str(cm.exception))


class TypeNotesTest(unittest.TestCase):
    README = ("# 1. T\n\n## 문제\n\n- **가짜**: 다른 섹션 줄은 안 모은다\n\n## 다음에 이 유형 보면\n\n"
              "<!-- 설명 -->\n설명 줄은 무시\n\n- **Hash Table**: `set` 으로 **본 적** 있나\n"
              "- **Matrix** : 박스 번호 `(r//3, c//3)`\n\n## 뒤 섹션\n\n- **가짜**: 안 모은다\n")

    def test_parses_only_the_section_bullets(self):
        notes, errors = build_site.parse_type_notes(self.README)
        self.assertEqual(errors, [])
        self.assertEqual(notes, [{"type": "Hash Table", "text": "`set` 으로 **본 적** 있나"},
                                 {"type": "Matrix", "text": "박스 번호 `(r//3, c//3)`"}])
        self.assertEqual(build_site.parse_type_notes("# 1\n\n## 문제\n"), ([], []))

    def test_malformed_bullet_is_an_error_not_silently_dropped(self):
        for bad in ["- Hash Table: 굵게 없음", "- **Hash Table** 콜론 없음", "- **Hash Table**:   "]:
            notes, errors = build_site.parse_type_notes(f"## 다음에 이 유형 보면\n\n{bad}\n")
            self.assertEqual(notes, [], bad)
            self.assertEqual(len(errors), 1, bad)

    def collect(self, *problems):
        ps = []
        for i, (date, tags, notes) in enumerate(problems, 1):
            ps.append({"id": str(i), "title": f"T{i}", "page": f"p/leetcode/{i}/", "date": date, "platform": "leetcode",
                       "tags": tags, "_notes": [{"type": t, "text": x} for t, x in notes]})
        return build_site.collect_type_notes(ps)

    def test_same_sentence_merges_sources_and_type_spelling_follows_tag(self):
        types = self.collect(
            ("2026-12-02", ["Hash Table"], [("hash table", "본 적  있나는 set"), ("Greedy", "큰 것부터")]),
            ("2026-12-01", ["Hash Table", "Array"], [("Hash Table", "본 적 있나는 set"), ("Hash Table", "키는 튜플로")]),
        )
        self.assertEqual([t["name"] for t in types], ["Hash Table", "Greedy"])  # 많은 순
        ht = types[0]
        self.assertEqual(ht["anchor"], "hash-table")
        self.assertTrue(ht["is_tag"])
        self.assertEqual(ht["problem_count"], 2)
        self.assertEqual([n["text"] for n in ht["notes"]], ["본 적 있나는 set", "키는 튜플로"])  # 먼저 푼 문제 문장이 남는다
        self.assertEqual([s["id"] for s in ht["notes"][0]["sources"]], ["2", "1"])
        self.assertFalse(types[1]["is_tag"])  # 태그가 아닌 패턴 이름도 받는다

    def test_build_writes_types_page_with_source_links_and_escapes(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        d = root / "problems/leetcode/0001-t"
        d.mkdir(parents=True)
        (d / "meta.json").write_text(json.dumps({
            "platform": "leetcode", "id": "1", "title": "T<b>", "url": "https://x", "difficulty": "Easy",
            "tags": ["Hash Table"], "date": "2026-12-01", "language": "python", "status": "self",
            "solution_file": "solution.py"}), encoding="utf-8")
        (d / "solution.py").write_text("pass\n", encoding="utf-8")
        (d / "README.md").write_text(self.README.replace("본 적", "<script>본 적</script>"), encoding="utf-8")
        out = root / "_site"
        build_site.build(out, "https://github.com/o/r", root / "problems")
        page = (out / "types.html").read_text(encoding="utf-8")
        self.assertIn('id="hash-table"', page)
        self.assertIn('<a class="src" href="p/leetcode/0001-t/" title="T&lt;b&gt;">1. T&lt;b&gt;</a>', page)
        self.assertIn("<code>set</code> 으로 <strong>&lt;script&gt;본 적&lt;/script&gt;</strong> 있나", page)
        self.assertEqual(page.count("</script>"), page.count("<script"))
        self.assertNotIn("가짜", page)
        self.assertIn('href="types.html#hash-table"', (out / "index.html").read_text(encoding="utf-8"))
        self.assertIn('href="types.html"', (out / "problems.html").read_text(encoding="utf-8"))  # 네비
        prob = (out / "p/leetcode/0001-t/index.html").read_text(encoding="utf-8")
        data = json.loads(prob.split('id="study-data">')[1].split("</script>")[0])
        self.assertEqual(data["type_links"]["Hash Table"], "../../../types.html#hash-table")
        types = json.loads((out / "data/types.json").read_text(encoding="utf-8"))
        self.assertEqual({t["name"] for t in types}, {"Hash Table", "Matrix"})

    def test_malformed_bullet_fails_load(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        d = Path(tmp.name) / "problems/leetcode/0001-t"
        d.mkdir(parents=True)
        (d / "meta.json").write_text(json.dumps({
            "platform": "leetcode", "id": "1", "title": "T", "url": "https://x", "difficulty": "Easy",
            "tags": [], "date": "2026-12-01", "language": "python", "status": "self",
            "solution_file": "solution.py"}), encoding="utf-8")
        (d / "solution.py").write_text("pass\n", encoding="utf-8")
        (d / "README.md").write_text("## 다음에 이 유형 보면\n\n- Hash Table 굵게 없음\n", encoding="utf-8")
        with self.assertRaises(build_site.MetaError) as cm:
            build_site.load_problems(Path(tmp.name) / "problems")
        self.assertIn("0001-t: README.md: '다음에 이 유형 보면' 줄 형식", str(cm.exception))


class ReportsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        d = self.root / "problems/leetcode/0347-top-k"
        d.mkdir(parents=True)
        (d / "meta.json").write_text(json.dumps({
            "platform": "leetcode", "id": "347", "title": "Top K", "url": "https://x", "difficulty": "Medium",
            "tags": ["Heap"], "date": "2026-12-11", "language": "python", "status": "self",
            "solution_file": "solution.py"}), encoding="utf-8")
        (d / "solution.py").write_text("pass\n", encoding="utf-8")
        (d / "README.md").write_text("## 문제\n", encoding="utf-8")
        self.reports = self.root / "reports"
        self.reports.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, **r):
        base = {"title": "점검", "date": "2026-12-12"}
        base.update(r)
        (self.reports / name).write_text(json.dumps(base, ensure_ascii=False), encoding="utf-8")

    def test_builds_report_pages_nav_and_dashboard_link(self):
        self.write("2026-12-01-old.json", title="옛 점검", date="2026-12-01")
        self.write("2026-12-12-mid.json", period="12-03 ~ 12-11",
                   progress=[{"problem": "347", "label": "Top K", "percent": 66, "reach": "`sorted` <b>"}],
                   habits=[{"title": "제약 먼저", "evidence": ["[[347]]: Follow up"], "fix": "**n 최대**"}],
                   strengths=["[[347]] 빈도"], types=[{"type": "Heap", "problems": "[[347]]"}],
                   checklist=["하나"], next=["438"])
        out = self.root / "_site"
        build_site.build(out, "https://github.com/o/r", self.root / "problems")
        page = (out / "reports/2026-12-12-mid/index.html").read_text(encoding="utf-8")
        self.assertIn('<a class="pref" href="../../p/leetcode/0347-top-k/" title="Top K">347</a>: Follow up', page)
        self.assertIn('href="../../p/leetcode/0347-top-k/" title="Top K">347. Top K</a>', page)  # 칩
        self.assertIn('style="width:66%"', page)
        self.assertIn("<code>sorted</code> &lt;b&gt;", page)  # 글은 이스케이프
        self.assertIn("<strong>n 최대</strong>", page)
        self.assertNotIn("[[", page)
        self.assertIn('<a href="../../reports.html" aria-current="page">보고서</a>', page)
        idx = (out / "reports.html").read_text(encoding="utf-8")
        self.assertLess(idx.index("reports/2026-12-12-mid/"), idx.index("reports/2026-12-01-old/"))  # 최신 먼저
        dash = (out / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="reports/2026-12-12-mid/"', dash.split("최신 보고서")[1])
        self.assertIn('href="reports.html"', (out / "problems.html").read_text(encoding="utf-8"))  # 네비

    def test_no_reports_dir_still_builds_without_dashboard_card(self):
        self.reports.rmdir()
        out = self.root / "_site"
        build_site.build(out, "https://github.com/o/r", self.root / "problems")
        self.assertNotIn("최신 보고서", (out / "index.html").read_text(encoding="utf-8"))
        self.assertIn("아직 없음", (out / "reports.html").read_text(encoding="utf-8"))

    def test_unknown_problem_ref_and_bad_fields_fail(self):
        self.write("a.json", date="2026-13-01", strengths=["[[9999]] 없음"])
        self.write("b.json", progress=[{"problem": "1", "percent": 120}], checklist=["[[boj:1]]"])
        with self.assertRaises(build_site.MetaError) as cm:
            build_site.build(self.root / "_site", "https://github.com/o/r", self.root / "problems")
        msg = str(cm.exception)
        self.assertIn("reports/a.json: date", msg)
        self.assertIn("reports/b.json: progress[0]: 문제 '1'", msg)
        self.assertIn("percent", msg)
        self.write("a.json", strengths=["[[9999]] 없음"])
        self.write("b.json", checklist=["[[boj:1]]"])
        with self.assertRaises(build_site.MetaError) as cm:
            build_site.build(self.root / "_site", "https://github.com/o/r", self.root / "problems")
        self.assertIn("[[9999]] 가 problems/ 에 없다", str(cm.exception))
        self.assertIn("[[boj:1]] 가 problems/ 에 없다", str(cm.exception))


class RepoProblemsTest(unittest.TestCase):
    def test_repo_problems_are_valid(self):
        self.assertGreaterEqual(len(build_site.load_problems()), 1)

    def test_repo_reports_are_valid(self):
        self.assertGreaterEqual(len(build_site.load_reports(build_site.load_problems())), 1)

    def test_every_repo_problem_has_type_notes(self):
        for p in build_site.load_problems():
            self.assertTrue(p["_notes"], f"{p['path']}: '다음에 이 유형 보면' 이 비어 있다")


if __name__ == "__main__":
    unittest.main()
