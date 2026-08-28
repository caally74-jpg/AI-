"""End-to-end test of the validated Phase 3 (thesis writing) pipeline.

Flow under test (public APIs only — no run_writing_validated.py internals):
1. init_session.initialize_workflow creates a real session in tmp_path.
2. Prerequisite fixtures are written (research-synthesis, research-design-final,
   thesis-outline).
3. ValidatedExecutor drives the chapter-writing steps (115-123), the final
   thesis integration (129), and references (130), enforcing dependencies
   before each step and required outputs after each step.
4. workflow_validator.validate_phase(3) passes and all 03-thesis/chapter*.md
   files exist.
"""

import sys
from pathlib import Path

import pytest

pytestmark = [pytest.mark.e2e, pytest.mark.slow]

SCRIPTS_DIR = (
    Path(__file__).resolve().parents[2]
    / ".claude" / "skills" / "thesis-orchestrator" / "scripts"
)
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from init_session import initialize_workflow  # noqa: E402
from path_utils import resolve_marker_working_dir  # noqa: E402
from validated_executor import ValidatedExecutor, create_executor  # noqa: E402
from workflow_validator import (  # noqa: E402
    DependencyError,
    ValidationError,
    WorkflowValidator,
)


CHAPTER_STEPS = {
    115: (1, "introduction"),
    117: (2, "literature-review"),
    119: (3, "methodology"),
    121: (4, "results"),
    123: (5, "discussion-conclusion"),
}


def _chapter_writer(thesis_dir: Path, number: int, title: str):
    """Simulated thesis-writer agent: writes one chapter file."""
    def _agent():
        target = thesis_dir / f"chapter{number}-{title}.md"
        body = f"# Chapter {number}: {title.replace('-', ' ').title()}\n\n"
        body += ("This is a simulated paragraph of dissertation prose used to "
                 "exercise the validated writing pipeline end to end. ") * 40
        target.write_text(body, encoding="utf-8")
        return {"status": "completed", "chapter": number}
    return _agent


def _file_writer(target: Path, content: str):
    def _agent():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return {"status": "completed"}
    return _agent


@pytest.fixture
def writing_session(tmp_path: Path) -> dict:
    """A real session (via init_session) with Phase 1/2 prerequisites written."""
    base_dir = tmp_path / "thesis-output"
    working_dir = initialize_workflow(
        topic="E2E validated writing pipeline research",
        mode="topic",
        base_dir=base_dir,
    )

    # Phase 1 output (step 88): research synthesis
    (working_dir / "00-session" / "research-synthesis.md").write_text(
        "# Research Synthesis\n\nSynthesized insights from the literature.\n",
        encoding="utf-8",
    )
    # Phase 2 output (step 108): final research design
    (working_dir / "02-research-design" / "research-design-final.md").write_text(
        "# Research Design (Final)\n\nQuantitative survey design.\n",
        encoding="utf-8",
    )
    # Phase 3 outline (step 111)
    (working_dir / "03-thesis" / "thesis-outline.md").write_text(
        "# Thesis Outline\n\n1. Introduction\n2. Literature Review\n"
        "3. Methodology\n4. Results\n5. Discussion & Conclusion\n",
        encoding="utf-8",
    )
    return {"base_dir": base_dir, "working_dir": working_dir}


class TestFullWritingPipeline:

    def test_full_validated_writing_pipeline(self, writing_session, monkeypatch):
        base_dir = writing_session["base_dir"]
        working_dir = writing_session["working_dir"]
        thesis_dir = working_dir / "03-thesis"

        # Validation opt-in via the stable env-var contract
        monkeypatch.setenv("USE_VALIDATION", "true")
        executor = create_executor(working_dir)
        assert executor is not None, "USE_VALIDATION=true must yield an executor"

        # --- Chapters 1-5 in dependency order -----------------------------
        for step in sorted(CHAPTER_STEPS):
            number, title = CHAPTER_STEPS[step]
            result = executor.execute_step(
                step=step,
                agent_function=_chapter_writer(thesis_dir, number, title),
                agent_name=f"thesis-writer-ch{number}",
            )
            assert result.success, f"Step {step} failed: {result.error}"
            assert result.pre_validation.success
            assert result.post_validation.success

        # --- Final thesis (129) and references (130) -----------------------
        chapters = sorted(thesis_dir.glob("chapter*.md"))
        final_content = "# Doctoral Dissertation (Final)\n\n" + "\n\n---\n\n".join(
            c.read_text(encoding="utf-8") for c in chapters
        )
        result = executor.execute_step(
            step=129,
            agent_function=_file_writer(thesis_dir / "thesis-final.md", final_content),
            agent_name="thesis-integrator",
        )
        assert result.success

        result = executor.execute_step(
            step=130,
            agent_function=_file_writer(
                thesis_dir / "references.md",
                "# References\n\nDoe, J. (2026). A study. Journal of Studies.\n",
            ),
            agent_name="reference-builder",
        )
        assert result.success

        # --- Phase 3 validation passes end-to-end --------------------------
        validator = WorkflowValidator(working_dir)
        failures = validator.validate_phase(3)
        assert failures == {}, f"Phase 3 validation failures: {failures}"

        # All expected chapter files exist and are non-empty
        for number in range(1, 6):
            matches = list(thesis_dir.glob(f"chapter{number}-*.md"))
            assert matches, f"chapter{number}-*.md missing"
            assert matches[0].stat().st_size > 0

        assert (thesis_dir / "thesis-final.md").exists()
        assert (thesis_dir / "references.md").exists()

        # Executor statistics reflect a clean run
        stats = executor.get_statistics()
        assert stats["total_steps"] == 7
        assert stats["successful_steps"] == 7
        assert stats["failed_steps"] == 0

        # The session created by init_session is still the marker-resolved one
        assert resolve_marker_working_dir(base_dir) == working_dir.resolve()

        # Prerequisite steps written as fixtures also validate (88, 108, 111)
        for step in (88, 108, 111):
            success, missing = validator.validate_step(step)
            assert success, f"Step {step} should validate, missing: {missing}"

    def test_out_of_order_chapter_is_blocked_by_dependencies(self, writing_session):
        working_dir = writing_session["working_dir"]
        thesis_dir = working_dir / "03-thesis"
        executor = ValidatedExecutor(working_dir, fail_fast=True)

        # Chapter 2 (step 117) requires chapter 1 (step 115) — must block
        with pytest.raises(DependencyError):
            executor.execute_step(
                step=117,
                agent_function=_chapter_writer(thesis_dir, 2, "literature-review"),
                agent_name="thesis-writer-ch2",
            )
        # Nothing was written
        assert list(thesis_dir.glob("chapter2-*.md")) == []

    def test_agent_producing_no_output_fails_post_validation(self, writing_session):
        working_dir = writing_session["working_dir"]
        executor = ValidatedExecutor(working_dir, fail_fast=True)

        def _lazy_agent():
            return {"status": "completed"}  # writes nothing

        with pytest.raises(ValidationError):
            executor.execute_step(
                step=115,
                agent_function=_lazy_agent,
                agent_name="lazy-writer",
            )

        stats = executor.get_statistics()
        assert stats["failed_steps"] == 1

    def test_non_fail_fast_records_failure_and_continues(self, writing_session):
        working_dir = writing_session["working_dir"]
        thesis_dir = working_dir / "03-thesis"
        executor = ValidatedExecutor(working_dir, fail_fast=False)

        bad = executor.execute_step(
            step=115,
            agent_function=lambda: {"status": "completed"},  # writes nothing
            agent_name="lazy-writer",
        )
        assert not bad.success

        good = executor.execute_step(
            step=115,
            agent_function=_chapter_writer(thesis_dir, 1, "introduction"),
            agent_name="thesis-writer-ch1",
        )
        assert good.success

        stats = executor.get_statistics()
        assert stats["total_steps"] == 2
        assert stats["successful_steps"] == 1
        assert stats["failed_steps"] == 1
