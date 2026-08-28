#!/usr/bin/env python3
"""Test script for run_writing_validated.py

Creates a mock session in the canonical layout
(``<base>/thesis-output/<slug>/00-session/session.json`` plus the
``.current-working-dir.txt`` marker) and then actually executes
``run_phase3_validated()`` against the fixture, asserting success.

Usage:
    python test_run_writing_validated.py [--keep]

By default the fixture is created in a temporary directory and removed
afterwards; pass --keep to leave it in place for manual inspection.
"""

import os
import sys
from pathlib import Path
import json
import shutil
import tempfile

# Add scripts to path
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from phase_validator import PhaseValidator


def create_test_session(base_root: Path) -> Path:
    """Create a test session in the canonical layout under base_root.

    Layout:
        <base_root>/thesis-output/.current-working-dir.txt
        <base_root>/thesis-output/test-ai-study-2026-01-20/00-session/session.json
        ... (Phase 0-2 prerequisite outputs)
    """
    base_dir = base_root / "thesis-output"
    working_dir = base_dir / "test-ai-study-2026-01-20"
    working_dir.mkdir(parents=True, exist_ok=True)

    session_data = {
        "working_dir": str(working_dir.resolve()),
        "topic": "Test AI Study",
        "research_type": "empirical",
        "thesis_format": "traditional-5-chapter",
        "created_at": "2026-01-20T10:00:00",
        "options": {
            "citation_style": "apa7",
            "citation_config": {
                "style_key": "apa7",
                "display_name": "APA 7th Edition",
                "note_type": "endnotes",
                "in_text_format": "author_year_parenthetical",
                "in_text_example": "(Smith, 2024) or Smith (2024)",
                "bibliography_title": "References",
                "bibliography_title_ko": "참고문헌"
            },
            "thesis_format": "traditional_5chapter"
        }
    }

    # Marker file: absolute native path of the current session dir
    (base_dir / ".current-working-dir.txt").write_text(
        working_dir.resolve().as_posix() + "\n",
        encoding='utf-8'
    )

    # Phase 0 outputs (canonical: 00-session/)
    session_dir = working_dir / "00-session"
    session_dir.mkdir(exist_ok=True)

    (session_dir / "session.json").write_text(
        json.dumps(session_data, indent=2, ensure_ascii=False),
        encoding='utf-8'
    )

    (session_dir / "todo-checklist.md").write_text(
        "# TODO Checklist\n\n- [x] Phase 0 complete\n",
        encoding='utf-8'
    )

    # Phase 1 outputs (minimal)
    lit_dir = working_dir / "01-literature"
    lit_dir.mkdir(exist_ok=True)

    (lit_dir / "wave1-literature-search.yaml").write_text(
        "# Literature Search Results\n",
        encoding='utf-8'
    )

    (lit_dir / "wave1-seminal-works.yaml").write_text(
        "# Seminal Works\n",
        encoding='utf-8'
    )

    (lit_dir / "wave5-srcs-evaluation.yaml").write_text(
        "# SRCS Evaluation\n",
        encoding='utf-8'
    )

    (session_dir / "research-synthesis.md").write_text(
        "# Research Synthesis\n\nTest synthesis.\n",
        encoding='utf-8'
    )

    # Phase 2 outputs (canonical final output)
    design_dir = working_dir / "02-research-design"
    design_dir.mkdir(exist_ok=True)

    (design_dir / "research-design-final.md").write_text(
        "# Research Design Final Synthesis\n\nTest design.\n",
        encoding='utf-8'
    )

    print(f"✅ Test session created at: {working_dir}")
    print(f"   Session file: {session_dir / 'session.json'}")
    print(f"   Marker file:  {base_dir / '.current-working-dir.txt'}")

    return working_dir


def validate_test_session(working_dir: Path) -> bool:
    """Validate that prerequisites are satisfied."""
    print("\nValidating test session prerequisites...")

    validator = PhaseValidator(working_dir)

    for phase in [0, 1, 2]:
        report = validator.validate_phase_verbose(phase)
        if report.all_passed:
            print(f"✅ Phase {phase} validated")
        else:
            print(f"❌ Phase {phase} validation failed:")
            print(report.summary())
            return False

    print("\n✅ All prerequisites satisfied for Phase 3\n")
    return True


def run_pipeline_against_fixture(base_root: Path, working_dir: Path) -> bool:
    """Actually execute run_phase3_validated() against the fixture."""
    from run_writing_validated import run_phase3_validated

    original_cwd = Path.cwd()
    try:
        # run_phase3_validated resolves the session via
        # <cwd>/thesis-output/.current-working-dir.txt
        os.chdir(base_root)
        exit_code = run_phase3_validated()
    finally:
        os.chdir(original_cwd)

    if exit_code != 0:
        print(f"\n❌ run_phase3_validated() returned exit code {exit_code}")
        return False

    # Assert the canonical Phase 3 outputs exist
    expected = [
        working_dir / "03-thesis" / "thesis-outline.md",
        working_dir / "03-thesis" / "chapter1-introduction.md",
        working_dir / "03-thesis" / "chapter2-literature-review.md",
        working_dir / "03-thesis" / "chapter3-methodology.md",
        working_dir / "03-thesis" / "chapter4-results.md",
        working_dir / "03-thesis" / "chapter5-conclusion.md",
        working_dir / "03-thesis" / "thesis-final.md",
        working_dir / "03-thesis" / "references.md",
    ]
    missing = [p for p in expected if not p.exists()]
    if missing:
        print("\n❌ Missing expected Phase 3 outputs:")
        for p in missing:
            print(f"   - {p}")
        return False

    print("\n✅ run_phase3_validated() succeeded and all Phase 3 outputs exist")
    return True


def main():
    """Run test."""
    print("=" * 70)
    print("Testing run_writing_validated.py")
    print("=" * 70 + "\n")

    keep = "--keep" in sys.argv

    base_root = Path(tempfile.mkdtemp(prefix="test-run-writing-"))

    try:
        # Create test session (canonical layout)
        working_dir = create_test_session(base_root)

        # Validate prerequisites
        if not validate_test_session(working_dir):
            print("\n❌ Test failed: Prerequisites not satisfied")
            return 1

        # Actually run the validated Phase 3 pipeline against the fixture
        if not run_pipeline_against_fixture(base_root, working_dir):
            print("\n❌ Test failed: validated pipeline did not complete")
            return 1

        print("=" * 70)
        print("✅ Test PASSED")
        print("=" * 70)
        print(f"\nFixture base: {base_root}")
        print("\nTo run the pipeline manually against a real session:")
        print("1. cd <project root containing thesis-output/>")
        print(f"2. python {SCRIPT_DIR / 'run_writing_validated.py'}")
        print("\nOr run: /thesis:run-writing-validated")
        print("\n" + "=" * 70)
        return 0

    finally:
        if keep:
            print(f"\nNote: fixture kept at {base_root} (--keep)")
        else:
            shutil.rmtree(base_root, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
