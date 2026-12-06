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
        self.assertEqual(heads, ["## 문제", "## 생각의 흐름", "## 내 풀이", "## 복잡도", "## 아쉬운 점", "## 개선 풀이", "## 배운 점"])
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


class RepoProblemsTest(unittest.TestCase):
    def test_repo_problems_are_valid(self):
        self.assertGreaterEqual(len(build_site.load_problems()), 1)


if __name__ == "__main__":
    unittest.main()
