"""Pytest configuration and fixtures for thesis workflow tests."""

import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Generator

import pytest
import yaml


# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent
SCRIPTS_DIR = PROJECT_ROOT / ".claude" / "skills" / "thesis-orchestrator" / "scripts"
FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test outputs."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def temp_thesis_output(temp_dir: Path) -> Path:
    """Create a temporary thesis-output directory structure."""
    output_dir = temp_dir / "thesis-output" / "test-research-2026-01-18"
    output_dir.mkdir(parents=True)
    (output_dir / "_temp").mkdir()
    return output_dir


@pytest.fixture
def sample_session() -> dict:
    """Return a sample session.json structure."""
    return {
        "version": "2.3.0",
        "created_at": "2026-01-18T10:00:00Z",
        "updated_at": "2026-01-18T10:00:00Z",
        "working_dir": "ai-organizational-innovation-2026-01-18",
        "research": {
            "topic": "AI와 조직혁신의 상관관계 연구",
            "mode": "topic",
            "type": None,
            "discipline": None,
            "research_questions": [],
            "hypotheses": []
        },
        "workflow": {
            "current_phase": "phase0",
            "current_step": 1,
            "total_steps": 150,
            "last_checkpoint": None,
            "last_agent": None
        },
        "paths": {
            "output_dir": "thesis-output/ai-organizational-innovation-2026-01-18",
            "absolute_path": "/tmp/thesis-output/ai-organizational-innovation-2026-01-18",
        },
        "options": {
            "literature_depth": "comprehensive",
            "theoretical_framework": "existing",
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
            "language": "korean",
            "thesis_format": "traditional_5chapter"
        },
        "quality": {
            "srcs_scores": [],
            "gra_validations": [],
            "plagiarism_checks": []
        },
        "context_snapshots": []
    }


@pytest.fixture
def sample_claims() -> list[dict]:
    """Return sample GroundedClaim data for testing."""
    return [
        {
            "id": "LIT-001",
            "text": "조직 몰입과 직무 성과 간에는 정적 상관관계가 있다",
            "claim_type": "EMPIRICAL",
            "sources": [
                {
                    "type": "PRIMARY",
                    "reference": "Meyer & Allen (1991), Journal of Applied Psychology",
                    "doi": "10.1037/0021-9010.76.6.733",
                    "verified": True
                }
            ],
            "confidence": 92,
            "uncertainty": "개인 수준 분석에 한정"
        },
        {
            "id": "LIT-002",
            "text": "변혁적 리더십은 조직 혁신에 긍정적 영향을 미친다",
            "claim_type": "EMPIRICAL",
            "sources": [
                {
                    "type": "PRIMARY",
                    "reference": "Bass & Avolio (1994), Improving Organizational Effectiveness",
                    "doi": "10.4135/9781452204932",
                    "verified": True
                }
            ],
            "confidence": 88,
            "uncertainty": "문화적 맥락에 따른 차이 존재"
        }
    ]


@pytest.fixture
def sample_checklist_items() -> list[dict]:
    """Return sample checklist items."""
    return [
        {"step": 1, "phase": "phase0", "task": "세션 초기화", "status": "completed"},
        {"step": 2, "phase": "phase0", "task": "연구유형 선택", "status": "in_progress"},
        {"step": 3, "phase": "phase0", "task": "학문분야 선택", "status": "pending"},
    ]


@pytest.fixture
def hallucination_patterns() -> list[dict]:
    """Return hallucination detection patterns (aligned with gra_validator.py)."""
    return [
        {"level": "BLOCK", "patterns": ["모든 연구가 일치", "항상", "절대로", "완벽하게", "전혀 없", "모두 동의"]},
        {"level": "REQUIRE_SOURCE", "patterns": [r"p\s*[<>=]\s*\.\d+", r"효과크기\s*[dr]\s*="]},
        {"level": "SOFTEN", "patterns": ["100%", "예외 없이", "확실히", "명백히", "분명히", "틀림없이"]},
        {"level": "VERIFY", "patterns": ["일반적으로", "대부분", "많은 연구"]},
    ]


def load_fixture(filename: str) -> dict | list:
    """Load a fixture file (JSON or YAML)."""
    filepath = FIXTURES_DIR / filename
    if filepath.suffix == ".json":
        with open(filepath, encoding='utf-8') as f:
            return json.load(f)
    elif filepath.suffix in (".yaml", ".yml"):
        with open(filepath, encoding='utf-8') as f:
            return yaml.safe_load(f)
    raise ValueError(f"Unsupported fixture format: {filepath.suffix}")


def write_fixture(filepath: Path, data: dict | list) -> None:
    """Write data to a fixture file."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    if filepath.suffix == ".json":
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    elif filepath.suffix in (".yaml", ".yml"):
        with open(filepath, "w", encoding="utf-8") as f:
            yaml.dump(data, f, allow_unicode=True, default_flow_style=False)


# ===========================================================================
# Shared fixtures for integration / e2e tiers (ADDITIVE ONLY — everything
# above this banner is the pre-existing unit-test surface and is unchanged).
# ===========================================================================

HOOKS_DIR = PROJECT_ROOT / ".claude" / "hooks"

# Canonical per-session folder layout (mirrors init_session.create_output_structure)
SESSION_PHASE_FOLDERS = (
    "00-session",
    "01-literature",
    "02-research-design",
    "03-thesis",
    "04-publication",
)


def make_canonical_session(
    project_dir: Path,
    slug: str = "hook-fixture-research-2026-08-25",
    topic: str = "Hook fixture research topic",
) -> dict:
    """Create a canonical thesis session layout under ``project_dir``.

    Layout produced (stable contract):
        project_dir/thesis-output/<slug>/00-session/session.json
        project_dir/thesis-output/.current-working-dir.txt  (absolute native path)
        plus the five numbered phase folders.

    Returns:
        Dict with keys: project_dir, base_dir, session_dir, session_file, marker_file
    """
    base_dir = project_dir / "thesis-output"
    session_dir = base_dir / slug
    for folder in SESSION_PHASE_FOLDERS:
        (session_dir / folder).mkdir(parents=True, exist_ok=True)

    session = {
        "version": "2.3.0",
        "working_dir": slug,
        "created_at": "2026-08-25T00:00:00Z",
        "updated_at": "2026-08-25T00:00:00Z",
        "research": {
            "topic": topic,
            "topic_slug": slug.rsplit("-2026-", 1)[0],
            "mode": "topic",
            "type": None,
            "discipline": None,
            "research_questions": [],
            "hypotheses": [],
        },
        "workflow": {
            "current_phase": "phase0",
            "current_step": 1,
            "total_steps": 150,
            "last_checkpoint": None,
            "last_agent": None,
        },
        "paths": {
            "base_dir": str(base_dir.resolve()),
            "output_dir": slug,
            "absolute_path": str(session_dir.resolve()),
        },
        "options": {
            "literature_depth": "comprehensive",
            "theoretical_framework": "existing",
            "citation_style": "apa7",
            "language": "korean",
            "thesis_format": "traditional_5chapter",
        },
        "quality": {
            "srcs_scores": [],
            "gra_validations": [],
            "plagiarism_checks": [],
        },
        "context_snapshots": [],
    }

    session_file = session_dir / "00-session" / "session.json"
    with open(session_file, "w", encoding="utf-8") as f:
        json.dump(session, f, ensure_ascii=False, indent=2)

    marker_file = base_dir / ".current-working-dir.txt"
    marker_file.write_text(str(session_dir.resolve()), encoding="utf-8")

    return {
        "project_dir": project_dir,
        "base_dir": base_dir,
        "session_dir": session_dir,
        "session_file": session_file,
        "marker_file": marker_file,
    }


@pytest.fixture
def canonical_session_workspace(tmp_path: Path) -> dict:
    """A tmp project dir containing one canonical session + marker file."""
    project_dir = tmp_path / "proj"
    project_dir.mkdir()
    return make_canonical_session(project_dir)


@pytest.fixture
def subprocess_utf8_env() -> dict:
    """Environment for Windows-safe UTF-8 subprocess I/O, with thesis env
    variables that could leak state from the developer machine removed."""
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    env.pop("THESIS_SESSION_PATH", None)
    env.pop("USE_VALIDATION", None)
    env.pop("CLAUDE_PROJECT_DIR", None)
    return env
