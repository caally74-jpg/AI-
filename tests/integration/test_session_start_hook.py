"""Integration tests for the SessionStart welcome hook (stdin-JSON protocol)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

REPO = Path(__file__).resolve().parents[2]
HOOK = REPO / ".claude" / "hooks" / "session-start" / "welcome.py"


def run_hook(payload, timeout=30):
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload), capture_output=True, text=True,
        encoding="utf-8", timeout=timeout)


def make_session(tmp_path, topic="LLM essay scoring", step=42):
    out = tmp_path / "thesis-output"
    sess = out / "my-session" / "00-session"
    sess.mkdir(parents=True)
    (sess / "session.json").write_text(json.dumps({
        "research": {"topic": topic, "type": None},
        "workflow": {"current_phase": "phase1", "current_step": step,
                     "last_checkpoint": None},
    }), encoding="utf-8")
    (out / ".current-working-dir.txt").write_text(
        str(out / "my-session"), encoding="utf-8")
    return out


class TestWelcomeHook:
    def test_active_session_prints_resume_guidance(self, tmp_path):
        make_session(tmp_path)
        proc = run_hook({"cwd": str(tmp_path)})
        assert proc.returncode == 0
        assert "이어서 하자" in proc.stdout
        assert "LLM essay scoring" in proc.stdout

    def test_no_session_prints_start_guidance(self, tmp_path):
        proc = run_hook({"cwd": str(tmp_path)})
        assert proc.returncode == 0
        assert "시작하자" in proc.stdout

    def test_showcase_folder_without_session_json_prints_start(self, tmp_path):
        out = tmp_path / "thesis-output"
        (out / "showcase-only").mkdir(parents=True)
        (out / ".current-working-dir.txt").write_text(
            str(out / "showcase-only"), encoding="utf-8")
        proc = run_hook({"cwd": str(tmp_path)})
        assert proc.returncode == 0
        assert "시작하자" in proc.stdout

    def test_empty_stdin_still_exits_zero(self):
        proc = subprocess.run(
            [sys.executable, str(HOOK)], input="", capture_output=True,
            text=True, encoding="utf-8", timeout=30)
        assert proc.returncode == 0

    def test_corrupt_session_json_fails_open(self, tmp_path):
        out = make_session(tmp_path)
        (out / "my-session" / "00-session" / "session.json").write_text(
            "{not json", encoding="utf-8")
        proc = run_hook({"cwd": str(tmp_path)})
        assert proc.returncode == 0

    def test_self_test_flag(self):
        proc = subprocess.run(
            [sys.executable, str(HOOK), "--self-test"],
            capture_output=True, text=True, encoding="utf-8", timeout=60)
        assert proc.returncode == 0
        assert "PASS" in proc.stdout
