"""Exercise generated commands in independent processes (no model or network)."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "kh.py"

class InstalledCLI(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve() / "한글 업무 폴더"
        self.root.mkdir()
        (self.root / "AGENTS.md").write_text("# 기존 업무 규칙\n", encoding="utf-8")
        self.run_json([sys.executable, str(SCRIPT), "--root", str(self.root), "init", "--hooks"])
        self.local = self.root / ".knowledge-harness" / "kh.py"
        self.config = json.loads((self.root / ".codex" / "hooks.json").read_text(encoding="utf-8"))

    def run_json(self, command, payload=None, shell=False):
        result = subprocess.run(command, cwd=self.root, shell=shell,
                                input=json.dumps(payload, ensure_ascii=False) if payload is not None else "",
                                encoding="utf-8", capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def cli(self, *args, payload=None):
        return self.run_json([sys.executable, str(self.local), "--root", str(self.root), *args], payload)

    def hook(self, event, session="session-1", turn="turn-1", **extra):
        command = self.config["hooks"][event][-1]["hooks"][0]["command"]
        data = {"cwd": str(self.root), "hook_event_name": event, "session_id": session,
                "turn_id": turn, "model": "offline-test", "permission_mode": "default",
                "transcript_path": None} | extra
        return self.run_json(command, data, shell=True)

    def test_two_sessions_and_installed_hook_command(self):
        event = self.hook("SessionStart")
        self.assertIn("additionalContext", event["hookSpecificOutput"])
        submit = self.hook("UserPromptSubmit", prompt="앞으로 목표 마진은 25%야")
        import re
        token = re.search(r"ack ([0-9a-f]{32})", submit["hookSpecificOutput"]["additionalContext"]).group(1)
        note = dict(key="rule/margin", title="목표 마진", summary="상품 마진 기준",
                    status="confirmed", as_of="2026-12-11", sources=["user:session-1/turn-1"],
                    entities=["상품"], aliases=["이익률"], related=[], body="목표 25%", expected=None)
        saved = self.cli("put", payload=note)
        self.cli("ack", token, "updated")
        self.assertEqual(self.hook("Stop", stop_hook_active=False, last_assistant_message=""), {})
        # A new process and simulated separate Codex session have no conversation state.
        self.hook("SessionStart", session="session-2")
        self.assertEqual(self.cli("find", "이익률")[0]["key"], "rule/margin")
        self.assertEqual(self.cli("get", "rule/margin")["body"], "목표 25%")
        second = self.hook("UserPromptSubmit", session="session-2", prompt="앞으로 목표 마진 30%")
        token2 = re.search(r"ack ([0-9a-f]{32})", second["hookSpecificOutput"]["additionalContext"]).group(1)
        self.assertNotEqual(token, token2)
        review = self.hook("Stop", session="session-2", stop_hook_active=False, last_assistant_message="")
        self.assertEqual(review["decision"], "block")
        self.assertNotIn("decision", self.hook("Stop", session="session-2", stop_hook_active=True, last_assistant_message=""))
        note.update(body="목표 30%", expected=saved["revision"], sources=["user:session-2/turn-1"])
        self.cli("put", payload=note)
        self.cli("ack", token2, "updated")
        self.assertEqual(self.cli("get", "rule/margin")["body"], "목표 30%")
        self.assertTrue(self.cli("lint")["ok"])
        self.assertEqual(self.hook("Stop", session="session-2", stop_hook_active=True, last_assistant_message=""), {})

if __name__ == "__main__":
    unittest.main()
