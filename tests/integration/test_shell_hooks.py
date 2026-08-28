"""Integration tests for the Mode E shell hooks (.claude/hooks/thesis/).

Contract under test:
- All three hooks parse the Claude Code JSON payload from stdin via jq.
- Non-Mode-E agents are skipped silently (exit 0, no stdout).
- pre-stage exits 2 (block) when a Mode E agent lacks its prerequisite
  stage output.
- post-stage happy path writes a valid progress.json (no ``[""]`` artifact).
- hitl-checkpoint emits parseable pure-JSON on stdout and never blocks.

Skips cleanly when bash or jq is not available.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
THESIS_HOOKS = REPO_ROOT / ".claude" / "hooks" / "thesis"
PRE_STAGE = THESIS_HOOKS / "pre-stage.sh"
POST_STAGE = THESIS_HOOKS / "post-stage.sh"
HITL_CHECKPOINT = THESIS_HOOKS / "hitl-checkpoint.sh"


def _find_bash():
    """Locate a POSIX bash (git-bash/MSYS on Windows; never WSL's shim)."""
    candidates = []
    which_bash = shutil.which("bash")
    if which_bash:
        candidates.append(which_bash)
    if os.name == "nt":
        for c in (
            r"C:\Program Files\Git\usr\bin\bash.exe",
            r"C:\Program Files\Git\bin\bash.exe",
        ):
            if Path(c).exists():
                candidates.append(c)
    for c in candidates:
        if os.name == "nt" and "system32" in c.lower():
            continue  # WSL bash cannot execute repo hooks with Windows paths
        return c
    return None


BASH = _find_bash()


def _jq_available() -> bool:
    if not BASH:
        return False
    try:
        result = subprocess.run(
            [BASH, "-c", "command -v jq"],
            capture_output=True,
            timeout=30,
        )
        return result.returncode == 0
    except Exception:
        return False


JQ_OK = _jq_available()

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(BASH is None, reason="bash not available on PATH"),
    pytest.mark.skipif(not JQ_OK, reason="jq not available inside bash"),
]


def _posix(p: Path) -> str:
    """Forward-slash form MSYS bash handles reliably (C:/Users/...)."""
    return str(p).replace("\\", "/")


def run_shell_hook(script: Path, payload: dict, project_dir: Path,
                   stdin_raw: str | None = None):
    env = dict(os.environ)
    env["CLAUDE_PROJECT_DIR"] = _posix(project_dir)
    env["PYTHONIOENCODING"] = "utf-8"
    stdin_text = stdin_raw if stdin_raw is not None else json.dumps(payload)
    return subprocess.run(
        [BASH, str(script)],
        input=stdin_text,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(project_dir),
        env=env,
        timeout=180,
    )


def task_payload(project_dir: Path, subagent: str, extra_input: dict | None = None):
    tool_input = {"subagent_type": subagent, "prompt": "Run the stage."}
    if extra_input:
        tool_input.update(extra_input)
    return {
        "session_id": "shell-hook-test",
        "hook_event_name": "PostToolUse",
        "tool_name": "Task",
        "tool_input": tool_input,
        "cwd": _posix(project_dir),
    }


@pytest.fixture
def mode_e_project(tmp_path: Path) -> Path:
    """Tmp project dir with an empty thesis-output/ (Mode E base dir)."""
    project = tmp_path / "proj"
    (project / "thesis-output").mkdir(parents=True)
    return project


def _write_stage_output(project: Path, relpath: str, lines: int = 60,
                        extra: str = "") -> Path:
    target = project / "thesis-output" / relpath
    target.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(f"Content line {i} of the stage output document." for i in range(lines))
    target.write_text(f"# Stage Output\n\n{extra}\n{body}\n", encoding="utf-8")
    return target


# ============================================================================
# pre-stage.sh
# ============================================================================

class TestPreStage:

    def test_non_mode_e_agent_skips_silently(self, mode_e_project: Path):
        payload = task_payload(mode_e_project, "thesis-writer")
        result = run_shell_hook(PRE_STAGE, payload, mode_e_project)
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == ""
        # Skip happens before any directory creation
        assert not (mode_e_project / "thesis-output" / "logs").exists()

    def test_mode_e_agent_missing_prerequisite_blocks_with_exit_2(
        self, mode_e_project: Path
    ):
        # gap-identifier (Stage 2) requires stage1-paper-analysis.md
        payload = task_payload(mode_e_project, "gap-identifier")
        result = run_shell_hook(PRE_STAGE, payload, mode_e_project)
        assert result.returncode == 2, (
            f"Expected block (exit 2), got {result.returncode}\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert "pre-stage validation failed" in result.stderr

    def test_mode_e_agent_with_prerequisite_passes(self, mode_e_project: Path):
        _write_stage_output(mode_e_project, "stage1-analysis/stage1-paper-analysis.md")
        payload = task_payload(mode_e_project, "gap-identifier")
        result = run_shell_hook(PRE_STAGE, payload, mode_e_project)
        assert result.returncode == 0, result.stderr

        metadata_file = (
            mode_e_project / "thesis-output" / "logs" / "gap-identifier"
            / "metadata.json"
        )
        assert metadata_file.exists()
        with open(metadata_file, encoding="utf-8") as f:
            metadata = json.load(f)
        assert metadata["stage"] == "gap-identifier"
        assert metadata["validation_status"] == "passed"

    def test_later_stage_missing_chain_blocks(self, mode_e_project: Path):
        # design-proposer (Stage 4) requires stage3 hypotheses output
        payload = task_payload(mode_e_project, "design-proposer")
        result = run_shell_hook(PRE_STAGE, payload, mode_e_project)
        assert result.returncode == 2


# ============================================================================
# post-stage.sh
# ============================================================================

class TestPostStage:

    def test_non_mode_e_agent_skips_silently(self, mode_e_project: Path):
        payload = task_payload(mode_e_project, "synthesis-agent")
        result = run_shell_hook(POST_STAGE, payload, mode_e_project)
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == ""

    def test_missing_stage_output_blocks_with_exit_2(self, mode_e_project: Path):
        payload = task_payload(mode_e_project, "paper-analyzer")
        result = run_shell_hook(POST_STAGE, payload, mode_e_project)
        assert result.returncode == 2
        assert "post-stage validation failed" in result.stderr

    def test_happy_path_writes_valid_progress_json(self, mode_e_project: Path):
        _write_stage_output(
            mode_e_project,
            "stage1-analysis/stage1-paper-analysis.md",
            extra=(
                "## Theoretical Framework\n\n"
                "## Methodological Analysis\n\n"
                "## Critical Evaluation\n"
            ),
        )
        payload = task_payload(mode_e_project, "paper-analyzer")
        result = run_shell_hook(POST_STAGE, payload, mode_e_project)
        assert result.returncode == 0, result.stderr

        progress_file = mode_e_project / "thesis-output" / "progress.json"
        assert progress_file.exists()
        with open(progress_file, encoding="utf-8") as f:
            progress = json.load(f)  # must be valid JSON

        assert progress["completed_stages"] == ["stage1"]
        assert "" not in progress["completed_stages"], "No [\"\"] artifact allowed"
        assert progress["completed_count"] == 1
        assert progress["total_stages"] == 6
        assert progress["progress_percent"] == 16
        assert isinstance(progress["total_duration_seconds"], int)

    def test_happy_path_writes_metrics_json(self, mode_e_project: Path):
        output = _write_stage_output(
            mode_e_project, "stage1-analysis/stage1-paper-analysis.md"
        )
        payload = task_payload(mode_e_project, "paper-analyzer")
        result = run_shell_hook(POST_STAGE, payload, mode_e_project)
        assert result.returncode == 0, result.stderr

        metrics_file = (
            mode_e_project / "thesis-output" / "metrics"
            / "paper-analyzer-metrics.json"
        )
        assert metrics_file.exists()
        with open(metrics_file, encoding="utf-8") as f:
            metrics = json.load(f)
        assert metrics["stage"] == "paper-analyzer"
        assert metrics["file_metrics"]["size_bytes"] == output.stat().st_size
        assert metrics["validation_status"] == "passed"

    def test_progress_json_lists_multiple_completed_stages(
        self, mode_e_project: Path
    ):
        _write_stage_output(mode_e_project, "stage1-analysis/stage1-paper-analysis.md")
        _write_stage_output(mode_e_project, "stage2-gaps/stage2-gap-analysis.md")

        payload = task_payload(mode_e_project, "gap-identifier")
        result = run_shell_hook(POST_STAGE, payload, mode_e_project)
        assert result.returncode == 0, result.stderr

        progress_file = mode_e_project / "thesis-output" / "progress.json"
        with open(progress_file, encoding="utf-8") as f:
            progress = json.load(f)
        assert progress["completed_stages"] == ["stage1", "stage2"]
        assert progress["completed_count"] == 2
        assert progress["progress_percent"] == 33


# ============================================================================
# hitl-checkpoint.sh
# ============================================================================

class TestHitlCheckpoint:

    def test_non_target_agent_skips_silently(self, mode_e_project: Path):
        payload = task_payload(mode_e_project, "thesis-writer")
        result = run_shell_hook(HITL_CHECKPOINT, payload, mode_e_project)
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == ""

    def test_missing_proposal_reports_not_found_without_blocking(
        self, mode_e_project: Path
    ):
        payload = task_payload(mode_e_project, "proposal-integrator")
        result = run_shell_hook(HITL_CHECKPOINT, payload, mode_e_project)
        assert result.returncode == 0, result.stderr

        report = json.loads(result.stdout)  # stdout must be pure JSON
        assert report["checkpoint"] == "gate1"
        assert report["status"] == "proposal_not_found"

    def test_happy_path_emits_pure_json_checkpoint_report(
        self, mode_e_project: Path
    ):
        _write_stage_output(
            mode_e_project,
            "stage6-proposal/final-research-proposal.md",
            lines=120,
            extra=(
                "H1: The first hypothesis is testable.\n"
                "H2: The second hypothesis is falsifiable.\n\n"
                "GRA Compliance: 96%\npTCS: 0.82\n"
            ),
        )
        payload = task_payload(mode_e_project, "proposal-integrator")
        result = run_shell_hook(HITL_CHECKPOINT, payload, mode_e_project)
        assert result.returncode == 0, result.stderr

        # Entire stdout is exactly one JSON document — banners live on stderr
        report = json.loads(result.stdout)
        assert report["checkpoint"] == "gate1"
        assert report["status"] == "pending_user_review"
        assert "review-proposal" in report["message"]

    def test_happy_path_records_pending_review_decision(
        self, mode_e_project: Path
    ):
        _write_stage_output(
            mode_e_project, "stage6-proposal/final-research-proposal.md", lines=120
        )
        payload = task_payload(mode_e_project, "proposal-integrator")
        result = run_shell_hook(HITL_CHECKPOINT, payload, mode_e_project)
        assert result.returncode == 0, result.stderr

        report = json.loads(result.stdout)
        review_file = Path(report["review_file"])
        assert review_file.exists()
        with open(review_file, encoding="utf-8") as f:
            review = json.load(f)
        assert review["decision"] == "PENDING_USER_REVIEW"
        assert review["gate"] == "gate1"
