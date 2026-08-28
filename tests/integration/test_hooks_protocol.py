"""Integration tests for the Claude Code hook protocol compliance.

Contract under test (all Python hooks in .claude/hooks/{pre,post}-tool-use/):
- Each hook reads ONE JSON payload from stdin (keys: tool_name, tool_input,
  tool_response, cwd, ...).
- Exit 0 on a normal/success payload.
- Exit 0 on malformed JSON and on empty stdin (bad input must never crash or
  block the tool call).
- ``--self-test`` runs the embedded fixture and exits 0.
- retry-enforcer specifically: a tool_response with ``"success": false``
  yields exit 0 with a pure-JSON ``{"decision": "block", ...}`` on stdout;
  a success payload yields no block decision.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

REPO_ROOT = Path(__file__).resolve().parents[2]
HOOKS_ROOT = REPO_ROOT / ".claude" / "hooks"
PRE_HOOKS = sorted((HOOKS_ROOT / "pre-tool-use").glob("*.py"))
POST_HOOKS = sorted((HOOKS_ROOT / "post-tool-use").glob("*.py"))
ALL_HOOKS = PRE_HOOKS + POST_HOOKS
RETRY_ENFORCER = HOOKS_ROOT / "post-tool-use" / "retry-enforcer.py"


def _hook_env() -> dict:
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    env.pop("THESIS_SESSION_PATH", None)
    env.pop("USE_VALIDATION", None)
    return env


def run_hook(hook_path: Path, stdin_text: str, cwd: Path, args=()):
    """Pipe ``stdin_text`` into a hook exactly like Claude Code does."""
    return subprocess.run(
        [sys.executable, str(hook_path), *args],
        input=stdin_text,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(cwd),
        env=_hook_env(),
        timeout=120,
    )


def build_payload(hook_path: Path, project_dir: Path,
                  subagent="literature-searcher",
                  prompt="Search for relevant literature on AI ethics.",
                  tool_response=None) -> dict:
    is_post = "post-tool-use" in str(hook_path)
    payload = {
        "session_id": "integration-test-session",
        "hook_event_name": "PostToolUse" if is_post else "PreToolUse",
        "tool_name": "Task",
        "tool_input": {
            "subagent_type": subagent,
            "description": "Integration test task",
            "prompt": prompt,
        },
        "cwd": str(project_dir),
    }
    if is_post:
        payload["tool_response"] = tool_response if tool_response is not None else {
            "success": True,
            "content": (
                "Task completed successfully. Results were written to the "
                "session output directory. Confidence: 88"
            ),
        }
    return payload


def test_hooks_were_discovered():
    """Sanity: the hook inventory this suite runs against is non-empty."""
    assert len(PRE_HOOKS) >= 2, f"Expected pre-tool-use hooks, found {PRE_HOOKS}"
    assert len(POST_HOOKS) >= 5, f"Expected post-tool-use hooks, found {POST_HOOKS}"
    assert RETRY_ENFORCER in POST_HOOKS


@pytest.mark.parametrize("hook_path", ALL_HOOKS, ids=lambda p: p.name)
class TestHookProtocol:
    """Every Python hook obeys the stdin-JSON / exit-0 protocol."""

    def test_success_payload_exits_zero(
        self, hook_path: Path, canonical_session_workspace: dict
    ):
        ws = canonical_session_workspace
        payload = build_payload(hook_path, ws["project_dir"])
        result = run_hook(hook_path, json.dumps(payload), ws["project_dir"])
        assert result.returncode == 0, (
            f"{hook_path.name} exited {result.returncode}\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )

    def test_malformed_json_exits_zero(
        self, hook_path: Path, canonical_session_workspace: dict
    ):
        ws = canonical_session_workspace
        result = run_hook(hook_path, "{this is not : valid json", ws["project_dir"])
        assert result.returncode == 0, (
            f"{hook_path.name} must never crash on malformed JSON\n"
            f"stderr: {result.stderr}"
        )

    def test_non_dict_json_exits_zero(
        self, hook_path: Path, canonical_session_workspace: dict
    ):
        ws = canonical_session_workspace
        result = run_hook(hook_path, '["a", "list", "payload"]', ws["project_dir"])
        assert result.returncode == 0, (
            f"{hook_path.name} must tolerate non-dict JSON payloads\n"
            f"stderr: {result.stderr}"
        )

    def test_empty_stdin_exits_zero(
        self, hook_path: Path, canonical_session_workspace: dict
    ):
        ws = canonical_session_workspace
        result = run_hook(hook_path, "", ws["project_dir"])
        assert result.returncode == 0, (
            f"{hook_path.name} must never crash on empty stdin\n"
            f"stderr: {result.stderr}"
        )

    def test_self_test_flag_exits_zero(
        self, hook_path: Path, canonical_session_workspace: dict
    ):
        ws = canonical_session_workspace
        result = run_hook(hook_path, "", ws["project_dir"], args=("--self-test",))
        assert result.returncode == 0, (
            f"{hook_path.name} --self-test failed\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )


class TestRetryEnforcer:
    """retry-enforcer emits a pure-JSON block decision only on real failures."""

    def _failure_payload(self, project_dir: Path, subagent="literature-searcher"):
        return build_payload(
            RETRY_ENFORCER,
            project_dir,
            subagent=subagent,
            tool_response={"success": False, "error": "API timeout"},
        )

    def test_failure_emits_pure_json_block_decision(
        self, canonical_session_workspace: dict
    ):
        ws = canonical_session_workspace
        payload = self._failure_payload(ws["project_dir"])
        result = run_hook(RETRY_ENFORCER, json.dumps(payload), ws["project_dir"])

        assert result.returncode == 0
        # stdout must be EXACTLY one JSON object (diagnostics go to stderr)
        decision = json.loads(result.stdout)
        assert decision["decision"] == "block"
        assert "reason" in decision and decision["reason"]
        assert "literature-searcher" in decision["reason"]
        assert "retry 1/3" in decision["reason"]

    def test_failure_persists_retry_state_in_session(
        self, canonical_session_workspace: dict
    ):
        ws = canonical_session_workspace
        payload = self._failure_payload(ws["project_dir"])
        result = run_hook(RETRY_ENFORCER, json.dumps(payload), ws["project_dir"])
        assert result.returncode == 0

        retry_file = ws["session_dir"] / "00-session" / "retry-state.json"
        assert retry_file.exists(), "retry-state.json must land in the tmp session"
        with open(retry_file, encoding="utf-8") as f:
            state = json.load(f)
        assert state["literature-searcher"]["count"] == 1
        assert len(state["literature-searcher"]["history"]) == 1

    def test_second_failure_increments_retry_count(
        self, canonical_session_workspace: dict
    ):
        ws = canonical_session_workspace
        payload = json.dumps(self._failure_payload(ws["project_dir"]))
        run_hook(RETRY_ENFORCER, payload, ws["project_dir"])
        result = run_hook(RETRY_ENFORCER, payload, ws["project_dir"])

        decision = json.loads(result.stdout)
        assert "retry 2/3" in decision["reason"]

        retry_file = ws["session_dir"] / "00-session" / "retry-state.json"
        with open(retry_file, encoding="utf-8") as f:
            state = json.load(f)
        assert state["literature-searcher"]["count"] == 2

    def test_agent_suffix_is_normalized_in_state(
        self, canonical_session_workspace: dict
    ):
        ws = canonical_session_workspace
        payload = self._failure_payload(
            ws["project_dir"], subagent="literature-searcher-rlm"
        )
        result = run_hook(RETRY_ENFORCER, json.dumps(payload), ws["project_dir"])
        assert result.returncode == 0
        assert json.loads(result.stdout)["decision"] == "block"

        retry_file = ws["session_dir"] / "00-session" / "retry-state.json"
        with open(retry_file, encoding="utf-8") as f:
            state = json.load(f)
        assert "literature-searcher" in state  # -rlm suffix stripped

    def test_success_payload_yields_no_block_decision(
        self, canonical_session_workspace: dict
    ):
        ws = canonical_session_workspace
        payload = build_payload(
            RETRY_ENFORCER,
            ws["project_dir"],
            tool_response={"success": True, "content": "All good. " * 100},
        )
        result = run_hook(RETRY_ENFORCER, json.dumps(payload), ws["project_dir"])
        assert result.returncode == 0
        assert result.stdout.strip() == "", (
            f"No decision expected on success, got: {result.stdout}"
        )

    def test_non_task_tool_is_ignored(self, canonical_session_workspace: dict):
        ws = canonical_session_workspace
        payload = self._failure_payload(ws["project_dir"])
        payload["tool_name"] = "Bash"
        result = run_hook(RETRY_ENFORCER, json.dumps(payload), ws["project_dir"])
        assert result.returncode == 0
        assert result.stdout.strip() == ""

    def test_retry_limit_reached_yields_no_block(
        self, canonical_session_workspace: dict
    ):
        ws = canonical_session_workspace
        retry_file = ws["session_dir"] / "00-session" / "retry-state.json"
        with open(retry_file, "w", encoding="utf-8") as f:
            json.dump({"literature-searcher": {"count": 3, "history": []}}, f)

        payload = self._failure_payload(ws["project_dir"])
        result = run_hook(RETRY_ENFORCER, json.dumps(payload), ws["project_dir"])
        assert result.returncode == 0
        assert result.stdout.strip() == "", (
            "After MAX_RETRIES the hook must stop blocking (manual intervention)"
        )
