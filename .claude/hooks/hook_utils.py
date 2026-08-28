#!/usr/bin/env python3
"""Shared helpers for the thesis Claude Code hooks.

Every Python hook in .claude/hooks/{pre-tool-use,post-tool-use}/ imports from
this module so that path resolution and payload-key handling stay consistent
(single source of truth instead of five drifting copies of find_session_dir).

Claude Code hook protocol (all hooks align to this):
- The hook receives ONE JSON object on stdin with keys such as
  ``tool_name``, ``tool_input``, ``tool_response`` (PostToolUse only),
  ``cwd``, ``session_id``, ``hook_event_name``.
- Exit 0  = allow/continue (stdout is shown in the transcript).
- Exit 2  = block (stderr is fed back to Claude).
- Other   = non-blocking error.
- Structured control: print JSON to stdout, e.g.
  ``{"decision": "block", "reason": "..."}``.
- Hooks can NEVER prompt the user interactively.
"""

import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, Optional

# Windows consoles/pipes may default to cp949; force UTF-8 hook I/O so Korean
# content and emoji never raise UnicodeEncodeError/UnicodeDecodeError.
for _stream in (sys.stdin, sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

# Suffixes appended to subagent names that map back to a base agent
AGENT_SUFFIXES = ('-rlm', '-validated', '-parallel')

_MSYS_PATH_RE = re.compile(r'^/([A-Za-z])/(.*)$')


def to_windows_path(path_str: str) -> str:
    """Convert an MSYS/git-bash style path (``/c/Users/...``) to a native
    Windows path (``C:/Users/...``). Other paths are returned unchanged."""
    match = _MSYS_PATH_RE.match(path_str)
    if match and os.name == 'nt':
        return f"{match.group(1).upper()}:/{match.group(2)}"
    return path_str


def get_cwd(payload: Dict[str, Any]) -> str:
    """Working directory from the hook payload.

    ``cwd`` is the protocol key; ``working_directory`` is kept as a legacy
    fallback for older payload shapes."""
    return payload.get('cwd') or payload.get('working_directory') or os.getcwd()


def get_tool_response(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Tool response from the hook payload (PostToolUse).

    ``tool_response`` is the protocol key; ``tool_output`` is kept as a
    legacy fallback. Non-dict responses are wrapped under 'content'."""
    response = payload.get('tool_response', payload.get('tool_output', {}))
    if isinstance(response, dict):
        return response
    if response is None:
        return {}
    return {'content': response}


def normalize_agent(subagent_type: str) -> str:
    """Strip known suffixes (-rlm, -validated, -parallel) from an agent name."""
    for suffix in AGENT_SUFFIXES:
        if subagent_type.endswith(suffix):
            return subagent_type[:-len(suffix)]
    return subagent_type


def find_session_dir(working_dir: str) -> Optional[Path]:
    """Find the current thesis session directory.

    Resolution order:
    1. ``thesis-output/.current-working-dir.txt`` marker file (read as UTF-8;
       MSYS-style paths are converted; the target must actually exist,
       otherwise fall through to discovery).
    2. Most recently modified directory under ``thesis-output/``
       (excluding ``_temp``, ``logs``, ``metrics``).
    """
    working_path = Path(to_windows_path(str(working_dir)))

    marker_file = working_path / "thesis-output" / ".current-working-dir.txt"
    if marker_file.exists():
        try:
            raw = marker_file.read_text(encoding='utf-8').strip()
        except (OSError, UnicodeDecodeError):
            raw = ""
        if raw:
            session_dir = Path(to_windows_path(raw))
            if session_dir.is_dir():
                return session_dir
            # Stale or foreign-machine marker: fall through to discovery.

    thesis_output = working_path / "thesis-output"
    if not thesis_output.is_dir():
        return None

    excluded = {'_temp', 'logs', 'metrics'}
    try:
        session_dirs = [d for d in thesis_output.iterdir()
                        if d.is_dir() and d.name not in excluded]
    except OSError:
        return None
    if not session_dirs:
        return None

    return max(session_dirs, key=lambda d: d.stat().st_mtime)


def read_stdin_payload() -> Optional[Dict[str, Any]]:
    """Read the single JSON payload Claude Code sends on stdin.

    Returns None when stdin is empty or unparseable — the caller must then
    exit 0 so a malformed payload never blocks the tool call."""
    try:
        data = json.load(sys.stdin)
    except Exception:
        return None
    return data if isinstance(data, dict) else None
