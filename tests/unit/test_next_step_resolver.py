"""Unit tests for next_step_resolver (natural-language flow router)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / ".claude" / "skills" / "thesis-orchestrator" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from next_step_resolver import resolve_next  # noqa: E402


def make_session(step, phase="phase1", research_type=None, checkpoint=None):
    return {
        "research": {"topic": "t", "type": research_type},
        "workflow": {"current_phase": phase, "current_step": step,
                     "last_checkpoint": checkpoint},
    }


class TestResolveNext:
    def test_no_session_returns_quick_start(self):
        assert resolve_next(None)["next_command"] == "/thesis:quick-start"

    def test_phase0_early_step_returns_approve_topic(self):
        r = resolve_next(make_session(3, phase="phase0"))
        assert r["next_command"] == "/thesis:approve-topic"

    @pytest.mark.parametrize("step", [10, 33, 49, 65, 73, 81])
    def test_phase1_steps_return_literature_review(self, step):
        r = resolve_next(make_session(step))
        assert r["next_command"] == "/thesis:run-literature-review"

    def test_step_82_no_checkpoint_returns_review_literature(self):
        r = resolve_next(make_session(82))
        assert r["next_command"] == "/thesis:review-literature"

    def test_step_82_after_hitl2_without_type_returns_set_research_type(self):
        r = resolve_next(make_session(82, checkpoint="HITL-2"))
        assert r["next_command"] == "/thesis:set-research-type"

    def test_step_82_after_hitl2_with_type_returns_research_design(self):
        r = resolve_next(make_session(82, research_type="quantitative",
                                      checkpoint="HITL-2"))
        assert r["next_command"] == "/thesis:run-research-design"

    @pytest.mark.parametrize("step", [83, 100, 107])
    def test_phase2_steps_return_research_design(self, step):
        r = resolve_next(make_session(step, phase="phase2",
                                      research_type="quantitative"))
        assert r["next_command"] == "/thesis:run-research-design"

    def test_step_108_returns_approve_design(self):
        r = resolve_next(make_session(108, phase="phase2"))
        assert r["next_command"] == "/thesis:approve-design"

    @pytest.mark.parametrize("step", [109, 110])
    def test_pre_outline_steps_return_run_writing(self, step):
        r = resolve_next(make_session(step, phase="phase3"))
        assert r["next_command"] == "/thesis:run-writing"

    def test_step_111_returns_approve_outline(self):
        r = resolve_next(make_session(111, phase="phase3"))
        assert r["next_command"] == "/thesis:approve-outline"

    @pytest.mark.parametrize("step", [112, 120, 124])
    def test_chapter_steps_return_run_writing(self, step):
        r = resolve_next(make_session(step, phase="phase3"))
        assert r["next_command"] == "/thesis:run-writing"

    @pytest.mark.parametrize("step", [125, 130])
    def test_publication_steps_return_run_publication(self, step):
        r = resolve_next(make_session(step, phase="phase4"))
        assert r["next_command"] == "/thesis:run-publication"

    def test_step_131_and_beyond_returns_finalize(self):
        r = resolve_next(make_session(131, phase="phase4"))
        assert r["next_command"] == "/thesis:finalize"

    def test_result_always_has_required_keys(self):
        for s in (None, make_session(1), make_session(150)):
            r = resolve_next(s)
            assert set(r) >= {"next_command", "description", "phase", "reason"}

    def test_corrupt_workflow_falls_back_to_quick_start(self):
        r = resolve_next({"workflow": "garbage"})
        assert r["next_command"] == "/thesis:quick-start"

    def test_missing_step_defaults_to_step_1(self):
        r = resolve_next({"workflow": {}, "research": {}})
        assert r["next_command"] == "/thesis:approve-topic"


class TestCli:
    def test_cli_no_session_dir_outputs_quick_start_json(self, tmp_path):
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "next_step_resolver.py"),
             "--session-dir", str(tmp_path / "nope")],
            capture_output=True, text=True, encoding="utf-8")
        assert proc.returncode == 0
        assert json.loads(proc.stdout)["next_command"] == "/thesis:quick-start"

    def test_cli_reads_session_json(self, tmp_path):
        sess = tmp_path / "s" / "00-session"
        sess.mkdir(parents=True)
        (sess / "session.json").write_text(json.dumps(
            {"research": {"type": None},
             "workflow": {"current_phase": "phase2", "current_step": 108}}),
            encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "next_step_resolver.py"),
             "--session-dir", str(tmp_path / "s")],
            capture_output=True, text=True, encoding="utf-8")
        assert proc.returncode == 0
        assert json.loads(proc.stdout)["next_command"] == "/thesis:approve-design"
