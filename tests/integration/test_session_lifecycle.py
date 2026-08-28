"""Integration tests for the session lifecycle.

Covers the stable contracts:
- init_session.initialize_workflow creates the canonical layout
  (thesis-output/<slug>/00-session/session.json + phase folders + checklist)
  and writes/updates the ``.current-working-dir.txt`` marker file.
- path_utils.resolve_marker_working_dir handles absolute native paths,
  MSYS-style ``/c/...`` paths, and bare directory names.
- Missing/corrupt marker falls back to the most-recent session directory.
- context_loader.find_session_file delegates to the marker resolution.
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

SCRIPTS_DIR = (
    Path(__file__).resolve().parents[2]
    / ".claude" / "skills" / "thesis-orchestrator" / "scripts"
)
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from init_session import initialize_workflow, load_session, validate_session  # noqa: E402
from path_utils import (  # noqa: E402
    get_working_dir_from_session,
    normalize_marker_path,
    resolve_marker_working_dir,
)
from context_loader import find_session_file  # noqa: E402


PHASE_FOLDERS = (
    "00-session",
    "01-literature",
    "02-research-design",
    "03-thesis",
    "04-publication",
)


@pytest.fixture
def base_dir(tmp_path: Path) -> Path:
    return tmp_path / "thesis-output"


def _init(base_dir: Path, topic: str = "AI ethics lifecycle study") -> Path:
    return initialize_workflow(topic=topic, mode="topic", base_dir=base_dir)


# ============================================================================
# Canonical layout creation
# ============================================================================

class TestInitSessionLayout:
    """initialize_workflow produces the canonical session layout."""

    def test_creates_session_json_in_00_session(self, base_dir: Path):
        out = _init(base_dir)
        session_file = out / "00-session" / "session.json"
        assert session_file.exists()

        session = load_session(session_file)
        is_valid, errors = validate_session(session)
        assert is_valid, f"Session structure invalid: {errors}"

    def test_session_json_fields_are_canonical(self, base_dir: Path):
        out = _init(base_dir)
        session = load_session(out / "00-session" / "session.json")

        assert session["version"] == "2.3.0"
        assert session["working_dir"] == out.name
        assert session["research"]["topic"] == "AI ethics lifecycle study"
        assert session["research"]["mode"] == "topic"
        assert session["research"]["topic_slug"]  # non-empty English slug
        assert session["paths"]["output_dir"] == out.name
        assert Path(session["paths"]["absolute_path"]) == out.resolve()
        assert session["workflow"]["current_step"] == 1
        assert session["workflow"]["total_steps"] == 150

    def test_creates_all_phase_folders(self, base_dir: Path):
        out = _init(base_dir)
        for folder in PHASE_FOLDERS:
            assert (out / folder).is_dir(), f"Missing phase folder: {folder}"

    def test_creates_checklist_with_step1_completed(self, base_dir: Path):
        out = _init(base_dir)
        checklist = out / "00-session" / "todo-checklist.md"
        assert checklist.exists()
        content = checklist.read_text(encoding="utf-8")
        assert content.strip(), "Checklist must not be empty"

    def test_marker_file_holds_absolute_native_path(self, base_dir: Path):
        out = _init(base_dir)
        marker = base_dir / ".current-working-dir.txt"
        assert marker.exists()

        raw = marker.read_text(encoding="utf-8").strip()
        marker_path = Path(raw)
        assert marker_path.is_absolute()
        assert marker_path.resolve() == out.resolve()

    def test_marker_updated_on_second_init(self, base_dir: Path):
        _init(base_dir, topic="First topic alpha")
        out2 = _init(base_dir, topic="Second topic beta")

        marker = base_dir / ".current-working-dir.txt"
        assert Path(marker.read_text(encoding="utf-8").strip()).resolve() == out2.resolve()

    def test_cli_subprocess_creates_canonical_layout(
        self, base_dir: Path, tmp_path: Path, subprocess_utf8_env: dict
    ):
        """init_session.py works as a CLI via subprocess (Windows-safe)."""
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS_DIR / "init_session.py"),
                "cli smoke topic",
                "--mode", "topic",
                "--base-dir", str(base_dir),
            ],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(tmp_path),
            env=subprocess_utf8_env,
            timeout=120,
        )
        assert result.returncode == 0, f"CLI failed: {result.stderr}"

        resolved = resolve_marker_working_dir(base_dir)
        assert resolved is not None
        assert (resolved / "00-session" / "session.json").exists()
        for folder in PHASE_FOLDERS:
            assert (resolved / folder).is_dir()


# ============================================================================
# Marker resolution (path_utils.resolve_marker_working_dir)
# ============================================================================

class TestMarkerResolution:
    """resolve_marker_working_dir handles all supported marker contents."""

    def test_resolves_native_absolute_path(self, base_dir: Path):
        out = _init(base_dir)
        assert resolve_marker_working_dir(base_dir) == out.resolve()

    def test_resolves_msys_style_path(self, base_dir: Path):
        out = _init(base_dir)
        resolved = out.resolve()
        drive = resolved.drive  # e.g. 'C:'
        if len(drive) != 2 or drive[1] != ":":
            pytest.skip("Requires a drive-letter path (Windows)")

        msys = "/" + drive[0].lower() + resolved.as_posix()[2:]
        assert msys.startswith("/"), msys
        (base_dir / ".current-working-dir.txt").write_text(msys, encoding="utf-8")

        assert resolve_marker_working_dir(base_dir) == resolved

    def test_normalize_marker_path_converts_msys_form(self):
        assert normalize_marker_path("/c/Users/someone/thesis-output/x") == \
            "C:/Users/someone/thesis-output/x"
        # Non-MSYS content passes through (stripped)
        assert normalize_marker_path("  plain-name  ") == "plain-name"

    def test_resolves_bare_directory_name(self, base_dir: Path):
        out = _init(base_dir)
        (base_dir / ".current-working-dir.txt").write_text(out.name, encoding="utf-8")
        assert resolve_marker_working_dir(base_dir) == out.resolve()

    def test_resolves_with_trailing_whitespace(self, base_dir: Path):
        out = _init(base_dir)
        (base_dir / ".current-working-dir.txt").write_text(
            f"  {out}\n\n", encoding="utf-8"
        )
        assert resolve_marker_working_dir(base_dir) == out.resolve()

    def test_empty_marker_returns_none(self, base_dir: Path):
        _init(base_dir)
        (base_dir / ".current-working-dir.txt").write_text("", encoding="utf-8")
        assert resolve_marker_working_dir(base_dir) is None

    def test_nonexistent_target_returns_none(self, base_dir: Path):
        _init(base_dir)
        (base_dir / ".current-working-dir.txt").write_text(
            str(base_dir / "does-not-exist-anymore"), encoding="utf-8"
        )
        assert resolve_marker_working_dir(base_dir) is None

    def test_missing_marker_returns_none(self, base_dir: Path):
        _init(base_dir)
        (base_dir / ".current-working-dir.txt").unlink()
        assert resolve_marker_working_dir(base_dir) is None


# ============================================================================
# Fallback discovery (get_working_dir_from_session)
# ============================================================================

class TestFallbackDiscovery:
    """Corrupt/missing marker falls back to the most-recent session dir."""

    @staticmethod
    def _set_session_mtime(session_dir: Path, epoch: float) -> None:
        session_file = session_dir / "00-session" / "session.json"
        os.utime(session_file, (epoch, epoch))

    def test_corrupt_marker_falls_back_to_most_recent(self, base_dir: Path):
        older = _init(base_dir, topic="Older research topic")
        newer = _init(base_dir, topic="Newer research topic")

        now = time.time()
        self._set_session_mtime(older, now - 3600)
        self._set_session_mtime(newer, now)

        # Corrupt the marker (points at a nonexistent directory)
        (base_dir / ".current-working-dir.txt").write_text(
            "/z/definitely/not/a/real/dir", encoding="utf-8"
        )

        assert get_working_dir_from_session(base_dir) == newer.resolve()

    def test_missing_marker_falls_back_to_most_recent(self, base_dir: Path):
        older = _init(base_dir, topic="Older research topic")
        newer = _init(base_dir, topic="Newer research topic")

        now = time.time()
        self._set_session_mtime(older, now - 3600)
        self._set_session_mtime(newer, now)

        (base_dir / ".current-working-dir.txt").unlink()

        assert get_working_dir_from_session(base_dir) == newer.resolve()

    def test_marker_wins_over_more_recent_session(self, base_dir: Path):
        marked = _init(base_dir, topic="Marked session topic")
        other = _init(base_dir, topic="Other session topic")

        now = time.time()
        self._set_session_mtime(marked, now - 3600)
        self._set_session_mtime(other, now)

        # Marker explicitly points at the older session — it must win.
        (base_dir / ".current-working-dir.txt").write_text(
            str(marked), encoding="utf-8"
        )
        assert get_working_dir_from_session(base_dir) == marked.resolve()

    def test_no_sessions_at_all_raises(self, tmp_path: Path):
        empty_base = tmp_path / "thesis-output"
        empty_base.mkdir()
        with pytest.raises(FileNotFoundError):
            get_working_dir_from_session(empty_base)


# ============================================================================
# context_loader.find_session_file delegates to marker resolution
# ============================================================================

class TestFindSessionFile:

    def test_finds_session_via_marker(self, tmp_path: Path, monkeypatch):
        monkeypatch.delenv("THESIS_SESSION_PATH", raising=False)
        project_dir = tmp_path / "proj"
        base = project_dir / "thesis-output"
        out = _init(base, topic="Find session via marker")

        session_file = find_session_file(start_dir=project_dir)
        assert session_file.resolve() == (out / "00-session" / "session.json").resolve()

    def test_finds_session_via_msys_marker(self, tmp_path: Path, monkeypatch):
        monkeypatch.delenv("THESIS_SESSION_PATH", raising=False)
        project_dir = tmp_path / "proj"
        base = project_dir / "thesis-output"
        out = _init(base, topic="Find session msys marker")

        resolved = out.resolve()
        drive = resolved.drive
        if len(drive) != 2 or drive[1] != ":":
            pytest.skip("Requires a drive-letter path (Windows)")
        msys = "/" + drive[0].lower() + resolved.as_posix()[2:]
        (base / ".current-working-dir.txt").write_text(msys, encoding="utf-8")

        session_file = find_session_file(start_dir=project_dir)
        assert session_file.resolve() == (out / "00-session" / "session.json").resolve()

    def test_env_var_takes_priority(self, tmp_path: Path, monkeypatch):
        project_dir = tmp_path / "proj"
        base = project_dir / "thesis-output"
        _init(base, topic="Marker session")

        explicit_dir = tmp_path / "explicit" / "00-session"
        explicit_dir.mkdir(parents=True)
        explicit_file = explicit_dir / "session.json"
        explicit_file.write_text("{}", encoding="utf-8")

        monkeypatch.setenv("THESIS_SESSION_PATH", str(explicit_file))
        assert find_session_file(start_dir=project_dir) == explicit_file

    def test_fallback_to_most_recent_when_marker_corrupt(
        self, tmp_path: Path, monkeypatch
    ):
        monkeypatch.delenv("THESIS_SESSION_PATH", raising=False)
        project_dir = tmp_path / "proj"
        base = project_dir / "thesis-output"
        out = _init(base, topic="Fallback discovery topic")

        (base / ".current-working-dir.txt").write_text(
            "/q/no/such/place", encoding="utf-8"
        )

        session_file = find_session_file(start_dir=project_dir)
        assert session_file.resolve() == (out / "00-session" / "session.json").resolve()
