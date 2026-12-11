"""Offline regression tests for the project-local knowledge lifecycle."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("kh", Path(__file__).resolve().parents[1] / "scripts" / "kh.py")
kh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kh)

class Lifecycle(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "업무"
        self.root.mkdir()
        (self.root / "AGENTS.md").write_text("# Existing rules\n", encoding="utf-8")
        kh.init(self.root, hooks=True)

    def payload(self, key="rule/margin", **kwargs):
        return dict(key=key, title="목표 마진", summary="상품 목표 마진율", status="confirmed", as_of="2026-12-11",
                    sources=["user:2026-12-11"], entities=["상품"], aliases=["이익률"], related=[],
                    body="목표 25%", expected=None, **{}) | kwargs

    def event(self, name, **kwargs):
        return dict(cwd=str(self.root), hook_event_name=name, session_id="s", turn_id="t") | kwargs

    def test_init_preserves_and_repeats(self):
        old = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("# Existing rules", old)
        kh.init(self.root, hooks=True)
        self.assertEqual(old, (self.root / "AGENTS.md").read_text(encoding="utf-8"))
        hooks = json.loads((self.root / ".codex/hooks.json").read_text(encoding="utf-8"))
        self.assertEqual(len(hooks["hooks"]["Stop"]), 1)
        self.assertTrue((self.root / ".agents/skills/knowledge-update/SKILL.md").is_file())
        self.assertTrue(kh.lint(self.root)["ok"])

    def test_existing_hook_preserved(self):
        p = self.root / ".codex/hooks.json"
        cfg = json.loads(p.read_text(encoding="utf-8"))
        custom = {"hooks": [{"type": "command", "command": "echo custom"}]}
        cfg["hooks"]["Stop"].append(custom)
        p.write_text(json.dumps(cfg), encoding="utf-8")
        kh.init(self.root, hooks=True)
        self.assertIn(custom, json.loads(p.read_text(encoding="utf-8"))["hooks"]["Stop"])

    def test_duplicate_revision_history_and_search(self):
        a = kh.put(self.root, self.payload())
        self.assertEqual(kh.put(self.root, self.payload())["result"], "unchanged")
        self.assertEqual(kh.find(self.root, "이익률")[0]["key"], "rule/margin")
        with self.assertRaises(ValueError):
            kh.put(self.root, self.payload(body="목표 30%"))
        b = kh.put(self.root, self.payload(body="목표 30%", expected=a["revision"]))
        self.assertNotEqual(a["revision"], b["revision"])
        self.assertTrue((self.root / ".knowledge-harness/history/rule/margin" / (a["revision"] + ".md")).is_file())
        self.assertTrue(kh.lint(self.root)["ok"])

    def test_links_and_index_repair(self):
        kh.put(self.root, self.payload())
        with self.assertRaises(ValueError):
            kh.put(self.root, self.payload(key="decision/test", related=["entity/missing"]))
        kh.put(self.root, self.payload(key="decision/test", related=["rule/margin"]))
        p = self.root / "지식/harness/decision/INDEX.json"
        p.write_text("{}", encoding="utf-8")
        self.assertFalse(kh.lint(self.root)["ok"])
        self.assertTrue(kh.lint(self.root, repair=True)["ok"])
        self.assertEqual(kh.find(self.root, kind="decision")[0]["related"], ["rule/margin"])

    def test_source_duplicate_and_scope(self):
        (self.root / "report.csv").write_text("a,b\n1,2\n", encoding="utf-8")
        (self.root / "other.csv").write_text("a,b\n1,2\n", encoding="utf-8")
        self.assertFalse(kh.source(self.root, "report.csv")["duplicate"])
        self.assertTrue(kh.source(self.root, "other.csv")["duplicate"])
        with self.assertRaises(ValueError):
            kh.source(self.root, "../private.csv")

    def test_history_project_scope(self):
        home = Path(self.tmp.name) / "codex"
        folder = home / "sessions"
        folder.mkdir(parents=True)
        for name, cwd in (("right", self.root), ("wrong", self.root.parent / "other"), ("nested", self.root / "sub")):
            (folder / (name + ".jsonl")).write_text(json.dumps({"type":"session_meta","payload":{"cwd":str(cwd),"id":name}}) + "\n", encoding="utf-8")
        self.assertEqual([x["session_id"] for x in kh.history(self.root, home=home)["candidates"]], ["right"])
        self.assertEqual(len(kh.history(self.root, include_subdirs=True, home=home)["candidates"]), 2)

    def test_hook_receipt_retry_and_scope(self):
        submit = self.event("UserPromptSubmit", prompt="민감한 원문은 저장하지 않는다")
        result = kh.hook(self.root, submit)
        token = kh.token_of(submit)
        self.assertIn(token, result["hookSpecificOutput"]["additionalContext"])
        self.assertNotIn("민감한 원문", kh.receipt(self.root, token).read_text(encoding="utf-8"))
        self.assertEqual(kh.hook(self.root, self.event("Stop"))["decision"], "block")
        self.assertNotIn("decision", kh.hook(self.root, self.event("Stop", stop_hook_active=True)))
        kh.ack(self.root, token, "no-change")
        self.assertEqual(kh.hook(self.root, self.event("Stop")), {})
        self.assertEqual(kh.hook(self.root, self.event("UserPromptSubmit", cwd=str(self.root.parent))), {})

    def test_interrupt_checkpoint_and_updated_lint(self):
        kh.put(self.root, self.payload(key="state/daily", body="다음: 재고 확인"))
        event = self.event("UserPromptSubmit")
        kh.hook(self.root, event)
        token = kh.token_of(event)
        kh.hook(self.root, self.event("Interrupt"))
        self.assertEqual(kh.read_json(kh.receipt(self.root, token))["status"], "interrupted")
        self.assertEqual(kh.find(self.root, kind="state")[0]["key"], "state/daily")
        kh.ack(self.root, token, "updated")
        self.assertEqual(kh.read_json(kh.receipt(self.root, token))["status"], "updated")

if __name__ == "__main__":
    unittest.main()
