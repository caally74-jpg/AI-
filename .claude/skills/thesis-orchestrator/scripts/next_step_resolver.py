#!/usr/bin/env python3
"""Resolve the next workflow action from session state.

Used by /thesis:next so users can advance the workflow by saying
"다음" instead of memorizing HITL slash commands. Pure lookup over
session.json — never raises, never blocks (fail-safe: unknown or
missing state maps to /thesis:quick-start).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
from path_utils import resolve_marker_working_dir  # noqa: E402

QUICK_START = {
    "next_command": "/thesis:quick-start",
    "description": "진행 중인 세션이 없습니다. '시작하자'라고 입력하면 새 연구를 시작합니다.",
    "phase": "none",
    "reason": "no active session",
}


def _result(cmd: str, desc: str, phase: str, reason: str) -> Dict[str, str]:
    return {"next_command": cmd, "description": desc, "phase": phase,
            "reason": reason}


def resolve_next(session: Optional[Dict[str, Any]]) -> Dict[str, str]:
    """Map session state to the next recommended command (HITL-0~8 map)."""
    if not isinstance(session, dict):
        return dict(QUICK_START)
    workflow = session.get("workflow")
    if not isinstance(workflow, dict):
        return dict(QUICK_START)
    research = session.get("research")
    if not isinstance(research, dict):
        research = {}

    step = workflow.get("current_step")
    if not isinstance(step, int):
        step = 1
    phase = workflow.get("current_phase") or "phase0"
    research_type = research.get("type")
    checkpoint = (workflow.get("last_checkpoint") or "").upper()

    if step >= 131:
        return _result("/thesis:finalize",
                       "투고 패키지를 확인하고 워크플로우를 마무리합니다 (HITL-8).",
                       phase, f"step {step} >= 131")
    if step >= 125:
        return _result("/thesis:run-publication",
                       "학술지 선정과 투고 패키지 준비를 진행합니다 (Phase 4).",
                       phase, f"step {step} in [125,130]")
    if step >= 112:
        return _result("/thesis:run-writing",
                       "챕터 집필을 계속합니다. 완성된 챕터는 /thesis:review-chapter 로 검토합니다 (HITL-6~7).",
                       phase, f"step {step} in [112,124]")
    if step == 111:
        return _result("/thesis:approve-outline",
                       "논문 아웃라인을 검토하고 승인합니다 (HITL-5).",
                       phase, "step 111 (outline ready)")
    if step >= 109:
        return _result("/thesis:run-writing",
                       "논문 작성 파이프라인을 시작합니다 (Phase 3).",
                       phase, f"step {step} in [109,110]")
    if step == 108:
        return _result("/thesis:approve-design",
                       "연구설계를 검토하고 승인합니다 (HITL-4).",
                       phase, "step 108 (design ready)")
    if step >= 83:
        return _result("/thesis:run-research-design",
                       "연구설계 파이프라인을 진행합니다 (Phase 2).",
                       phase, f"step {step} in [83,107]")
    if step == 82:
        if "HITL-2" in checkpoint:
            if not research_type:
                return _result("/thesis:set-research-type",
                               "양적/질적/혼합 연구 유형을 선택합니다 (HITL-3).",
                               phase, "HITL-2 approved, type unset")
            return _result("/thesis:run-research-design",
                           "연구설계 파이프라인을 시작합니다 (Phase 2).",
                           phase, "HITL-2 approved, type set")
        return _result("/thesis:review-literature",
                       "문헌검토 결과를 검토하고 승인합니다 (HITL-2).",
                       phase, "step 82 (phase 1 complete)")
    if step >= 10:
        return _result("/thesis:run-literature-review",
                       "문헌검토 파이프라인(Wave 1~5)을 진행/재개합니다 (Phase 1).",
                       phase, f"step {step} in [10,81]")
    return _result("/thesis:approve-topic",
                   "주제 탐색 결과를 읽고 연구주제를 확정합니다 (HITL-1).",
                   phase, f"step {step} < 10 (phase 0)")


def load_session(session_dir: Optional[Path]) -> Optional[Dict[str, Any]]:
    """Load session.json from an explicit dir or the marker file. Never raises."""
    try:
        if session_dir is None:
            session_dir = resolve_marker_working_dir(Path("thesis-output"))
        if session_dir is None:
            return None
        session_file = Path(session_dir) / "00-session" / "session.json"
        if not session_file.exists():
            return None
        return json.loads(session_file.read_text(encoding="utf-8"))
    except Exception:
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Resolve next workflow action")
    parser.add_argument("--session-dir", type=Path, default=None)
    args = parser.parse_args()
    result = resolve_next(load_session(args.session_dir))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
