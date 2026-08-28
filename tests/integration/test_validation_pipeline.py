"""Integration tests for the validation pipeline.

Covers the stable contracts:
- workflow_validator step 108 accepts ``02-research-design/research-design-final.md``
  OR any ``2*-*.md`` numbered output (nested-list OR semantics).
- validate_phase(2) reflects those semantics.
- gate_controller WAVE_GATES / PHASE_GATES definitions load and evaluate
  against fixture files (via WorkflowValidator) and via GateController's
  dual-confidence gate validation.
- validated_executor.should_use_validation checks the env var first, then the
  persisted ``~/.thesis-orchestrator/validation.json`` config (module constant
  VALIDATION_CONFIG_FILE is monkeypatchable).
"""

import json
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

SCRIPTS_DIR = (
    Path(__file__).resolve().parents[2]
    / ".claude" / "skills" / "thesis-orchestrator" / "scripts"
)
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from workflow_validator import (  # noqa: E402
    REQUIRED_OUTPUTS,
    WorkflowValidator,
)
import validated_executor  # noqa: E402
from validated_executor import should_use_validation  # noqa: E402
from gate_controller import GateController  # noqa: E402


PHASE_FOLDERS = (
    "00-session",
    "01-literature",
    "02-research-design",
    "03-thesis",
    "04-publication",
)


@pytest.fixture
def fixture_session(tmp_path: Path) -> Path:
    """A bare fixture session directory with the five phase folders."""
    session_dir = tmp_path / "fixture-research-2026-08-25"
    for folder in PHASE_FOLDERS:
        (session_dir / folder).mkdir(parents=True)
    return session_dir


def _write(session_dir: Path, relpath: str, content: str = "# fixture\n\ncontent\n"):
    target = session_dir / relpath
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return target


# ============================================================================
# Phase 2 / step 108 OR-semantics
# ============================================================================

class TestPhase2Validation:

    def test_step_108_passes_with_research_design_final(self, fixture_session: Path):
        _write(fixture_session, "02-research-design/research-design-final.md")
        validator = WorkflowValidator(fixture_session)
        success, missing = validator.validate_step(108)
        assert success
        assert missing == []

    def test_step_108_passes_with_only_numbered_output(self, fixture_session: Path):
        _write(fixture_session, "02-research-design/20-hypotheses.md")
        validator = WorkflowValidator(fixture_session)
        success, missing = validator.validate_step(108)
        assert success
        assert missing == []

    def test_step_108_passes_with_other_numbered_pattern(self, fixture_session: Path):
        _write(fixture_session, "02-research-design/21-research-model.md")
        validator = WorkflowValidator(fixture_session)
        success, _ = validator.validate_step(108)
        assert success

    def test_step_108_fails_with_neither(self, fixture_session: Path):
        validator = WorkflowValidator(fixture_session)
        success, missing = validator.validate_step(108)
        assert not success
        assert len(missing) == 1
        # OR alternatives are joined into a single missing entry
        assert "OR" in missing[0]
        assert "research-design-final.md" in missing[0]

    def test_step_108_fails_with_non_matching_file(self, fixture_session: Path):
        _write(fixture_session, "02-research-design/notes.md")
        validator = WorkflowValidator(fixture_session)
        success, _ = validator.validate_step(108)
        assert not success

    def test_required_outputs_definition_uses_nested_or_list(self):
        entry = REQUIRED_OUTPUTS[108]
        assert len(entry) == 1
        assert isinstance(entry[0], (list, tuple))
        assert "02-research-design/research-design-final.md" in entry[0]
        assert "02-research-design/2*-*.md" in entry[0]

    def test_validate_phase_2_passes_with_final_design(self, fixture_session: Path):
        _write(fixture_session, "02-research-design/research-design-final.md")
        validator = WorkflowValidator(fixture_session)
        assert validator.validate_phase(2) == {}

    def test_validate_phase_2_passes_with_numbered_only(self, fixture_session: Path):
        _write(fixture_session, "02-research-design/20-hypotheses.md")
        validator = WorkflowValidator(fixture_session)
        assert validator.validate_phase(2) == {}

    def test_validate_phase_2_fails_with_neither(self, fixture_session: Path):
        validator = WorkflowValidator(fixture_session)
        failures = validator.validate_phase(2)
        assert 108 in failures


# ============================================================================
# Gate controller definitions evaluated against fixture files
# ============================================================================

class TestGateDefinitions:

    def test_wave_gates_definition_loads(self):
        assert set(GateController.WAVE_GATES.keys()) == {1, 2, 3, 4}
        for gate_num, config in GateController.WAVE_GATES.items():
            assert config["wave"] == gate_num
            assert config["name"]
            assert config["description"]

    def test_phase_gates_definition_loads(self):
        assert set(GateController.PHASE_GATES.keys()) == {0, 1, 2, 3, 4}
        for config in GateController.PHASE_GATES.values():
            assert config["name"]
            assert isinstance(config["critical_steps"], list)
            assert config["critical_steps"]

    def test_phase_gate_critical_steps_evaluate_against_fixture(
        self, fixture_session: Path
    ):
        """Phase 0 critical steps validate once fixture files exist."""
        validator = WorkflowValidator(fixture_session)
        steps = [
            s for s in GateController.PHASE_GATES[0]["critical_steps"]
            if s in REQUIRED_OUTPUTS
        ]
        assert steps == [1, 7]

        # Before fixture files: both fail
        for step in steps:
            success, _ = validator.validate_step(step)
            assert not success

        _write(fixture_session, "00-session/session.json", "{}")
        _write(fixture_session, "00-session/todo-checklist.md", "- [x] step 1\n")

        for step in steps:
            success, _ = validator.validate_step(step)
            assert success, f"Phase 0 critical step {step} should pass"

    def test_phase_2_gate_critical_steps_match_or_contract(
        self, fixture_session: Path
    ):
        assert GateController.PHASE_GATES[2]["critical_steps"] == [108]
        _write(fixture_session, "02-research-design/20-hypotheses.md")
        validator = WorkflowValidator(fixture_session)
        success, _ = validator.validate_step(108)
        assert success

    def test_phase_3_gate_critical_steps_have_required_outputs(self):
        for step in GateController.PHASE_GATES[3]["critical_steps"]:
            assert step in REQUIRED_OUTPUTS, (
                f"Phase 3 critical step {step} has no REQUIRED_OUTPUTS entry"
            )


class TestGateControllerEvaluation:

    def test_wave_gate_passes_with_good_scores(self, fixture_session: Path):
        controller = GateController(working_dir=fixture_session, verbose=False)
        decision = controller.validate_wave_gate(
            gate_number=1, wave_ptcs=82, wave_srcs=78, auto_retry=False
        )
        assert decision.passed
        assert controller.get_gate_status("wave-1").status == "passed"

    def test_wave_gate_fails_when_ptcs_below_threshold(self, fixture_session: Path):
        controller = GateController(working_dir=fixture_session, verbose=False)
        with pytest.raises(RuntimeError):
            controller.validate_wave_gate(
                gate_number=2, wave_ptcs=68, wave_srcs=80, auto_retry=False
            )
        assert controller.get_gate_status("wave-2").status == "failed"

    def test_phase_gate_passes_with_good_scores(self, fixture_session: Path):
        controller = GateController(working_dir=fixture_session, verbose=False)
        decision = controller.validate_phase_gate(
            phase_number=0, phase_ptcs=85, phase_srcs=80, auto_retry=False
        )
        assert decision.decision == "PASS"
        assert controller.get_gate_status("phase-0").status == "passed"

    def test_phase_gate_manual_review_when_srcs_low(self, fixture_session: Path):
        controller = GateController(working_dir=fixture_session, verbose=False)
        decision = controller.validate_phase_gate(
            phase_number=1, phase_ptcs=80, phase_srcs=60, auto_retry=False
        )
        assert decision.decision == "MANUAL_REVIEW"
        # MANUAL_REVIEW allows the workflow to continue
        assert controller.get_gate_status("phase-1").status == "passed"

    def test_workflow_status_report_saved_as_json(self, fixture_session: Path):
        controller = GateController(working_dir=fixture_session, verbose=False)
        controller.validate_wave_gate(
            gate_number=1, wave_ptcs=82, wave_srcs=78, auto_retry=False
        )

        status_path = fixture_session / "00-session" / "gate-status.json"
        controller.save_workflow_status("fixture-project", status_path)

        with open(status_path, encoding="utf-8") as f:
            report = json.load(f)

        assert report["total_gates"] == 9  # 4 wave gates + 5 phase gates
        assert report["passed_gates"] == 1
        assert report["workflow_status"] == "in_progress"
        gate_ids = {g["gate_id"] for g in report["gates"]}
        assert {"wave-1", "wave-2", "wave-3", "wave-4"} <= gate_ids
        assert {f"phase-{n}" for n in range(5)} <= gate_ids


# ============================================================================
# should_use_validation: env var first, then persisted config
# ============================================================================

class TestShouldUseValidation:

    @pytest.fixture(autouse=True)
    def _isolate_config(self, tmp_path: Path, monkeypatch):
        """Point the persisted-config constant at a tmp file and clear env."""
        self.config_file = tmp_path / "validation.json"
        monkeypatch.setattr(
            validated_executor, "VALIDATION_CONFIG_FILE", self.config_file
        )
        monkeypatch.delenv("USE_VALIDATION", raising=False)

    def _persist(self, value):
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump({"USE_VALIDATION": value}, f)

    def test_default_is_false(self):
        assert should_use_validation() is False

    def test_env_var_true_enables(self, monkeypatch):
        monkeypatch.setenv("USE_VALIDATION", "true")
        assert should_use_validation() is True

    @pytest.mark.parametrize("value", ["true", "1", "yes", "TRUE", "Yes"])
    def test_env_var_truthy_variants(self, monkeypatch, value):
        monkeypatch.setenv("USE_VALIDATION", value)
        assert should_use_validation() is True

    def test_env_var_false_overrides_persisted_true(self, monkeypatch):
        self._persist("true")
        monkeypatch.setenv("USE_VALIDATION", "false")
        assert should_use_validation() is False

    def test_persisted_config_true_enables(self):
        self._persist("true")
        assert should_use_validation() is True

    def test_persisted_config_false_disables(self):
        self._persist("false")
        assert should_use_validation() is False

    def test_persisted_config_boolean_value(self):
        self._persist(True)  # JSON boolean, not string
        assert should_use_validation() is True

    def test_corrupt_persisted_config_falls_back_to_default(self):
        self.config_file.write_text("{not valid json", encoding="utf-8")
        assert should_use_validation() is False

    def test_create_executor_returns_none_when_disabled(
        self, tmp_path: Path
    ):
        working = tmp_path / "wd"
        working.mkdir()
        assert validated_executor.create_executor(working) is None

    def test_create_executor_returns_executor_when_enabled(
        self, tmp_path: Path, monkeypatch
    ):
        monkeypatch.setenv("USE_VALIDATION", "true")
        working = tmp_path / "wd"
        working.mkdir()
        executor = validated_executor.create_executor(working)
        assert executor is not None
        assert executor.working_dir == working
