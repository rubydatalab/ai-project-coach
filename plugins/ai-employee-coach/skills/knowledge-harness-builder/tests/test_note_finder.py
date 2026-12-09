import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "find_workspace_notes.py"


class FinderTest(unittest.TestCase):
    def setUp(self):
        self.sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(self.sandbox.cleanup)
        self.root = Path(self.sandbox.name) / "work"
        self.root.mkdir()
        for name in ("지식", "장부", "광고"):
            (self.root / f"{name}.md").write_text("문서 본문 미리 읽기 금지", encoding="utf-8")
        self.write_index([
            ("광고.md", "광고", "주간 광고 보고서"),
            ("지식.md", "재고", "일반 재고 지식"),
            ("장부.md", "재고 발주", "현재 재고와 발주 판단"),
        ])

    def write_index(self, rows):
        with (self.root / "목차.tsv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t")
            writer.writerow(("path", "tags", "summary"))
            writer.writerows(rows)

    def invoke(self, query, *args, index="목차.tsv"):
        return subprocess.run(
            [sys.executable, str(SCRIPT), index, query, "--root", str(self.root), *args],
            capture_output=True, text=True, encoding="utf-8", check=False,
        )

    def test_specific_match_ranks_first_without_reading_body(self):
        result = self.invoke("재고 발주")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([hit["path"] for hit in json.loads(result.stdout)], ["장부.md", "지식.md"])
        self.assertNotIn("문서 본문", result.stdout)

    def test_no_match_and_limit(self):
        self.assertEqual(json.loads(self.invoke("인테리어").stdout), [])
        self.assertEqual(len(json.loads(self.invoke("재고", "--limit", "1").stdout)), 1)

    def test_unicode_normalization(self):
        self.write_index([("장부.md", "ＤＥＭＯ", "판매 현황")])
        self.assertEqual(json.loads(self.invoke("demo").stdout)[0]["path"], "장부.md")

    def test_unsafe_paths_are_refused(self):
        outer = self.root.parent / "private.md"
        outer.write_text("외부 자료", encoding="utf-8")
        self.write_index([("../private.md", "재고", "외부 파일")])
        self.assertEqual(self.invoke("재고").returncode, 2)
        self.assertEqual(self.invoke("재고", index="../목차.tsv").returncode, 2)

    def test_duplicate_match_is_flagged(self):
        self.write_index([("장부.md", "재고", "첫째"), ("장부.md", "재고", "둘째")])
        result = self.invoke("재고")
        self.assertEqual(result.returncode, 2)
        self.assertIn("중복", result.stderr)


if __name__ == "__main__":
    unittest.main()
