#!/usr/bin/env python3
"""SessionStart welcome hook.

Prints a short status banner when a Claude Code session starts so
beginners immediately know what to type ("시작하자" or "이어서 하자").
Fail-open by design: any error exits 0 with no output — this hook must
never interfere with session startup.

Hook Event: SessionStart
"""
import json
import sys
from pathlib import Path

_HOOKS_DIR = Path(__file__).resolve().parent.parent
if str(_HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(_HOOKS_DIR))
from hook_utils import find_session_dir, get_cwd, read_stdin_payload  # noqa: E402

CLAUDE_DIRECTIVE = "(Claude: 위 안내를 첫 응답에서 사용자에게 그대로 보여줄 것)"


def load_session(session_dir: Path) -> dict | None:
    session_file = session_dir / "00-session" / "session.json"
    if not session_file.exists():
        return None
    try:
        data = json.loads(session_file.read_text(encoding="utf-8"))
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def build_banner(working_dir: str) -> str:
    session_dir = find_session_dir(working_dir)
    session = load_session(session_dir) if session_dir else None
    if session:
        research = session.get("research") or {}
        workflow = session.get("workflow") or {}
        topic = research.get("topic") or "(제목 없음)"
        phase = workflow.get("current_phase") or "phase0"
        step = workflow.get("current_step") or 1
        return "\n".join([
            "🎓 박사논문 연구 시스템",
            f"진행 중인 연구: {topic}",
            f"현재 단계: {phase} (step {step}/150)",
            "▶ '이어서 하자'라고 입력하면 재개합니다. 진행 상황은 '상태'라고 입력하세요.",
            CLAUDE_DIRECTIVE,
        ])
    return "\n".join([
        "🎓 박사논문 연구 시스템",
        "아직 진행 중인 연구가 없습니다.",
        "▶ '시작하자'라고 입력하면 연구를 시작합니다.",
        CLAUDE_DIRECTIVE,
    ])


def self_test() -> int:
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        no_session = build_banner(tmp)
        assert "시작하자" in no_session, "start guidance missing"
        out = Path(tmp) / "thesis-output"
        sess = out / "t" / "00-session"
        sess.mkdir(parents=True)
        (sess / "session.json").write_text(json.dumps({
            "research": {"topic": "demo"},
            "workflow": {"current_phase": "phase1", "current_step": 5},
        }), encoding="utf-8")
        (out / ".current-working-dir.txt").write_text(str(out / "t"),
                                                      encoding="utf-8")
        active = build_banner(tmp)
        assert "이어서 하자" in active and "demo" in active, "resume guidance missing"
    print("=== Test Result ===")
    print("Welcome hook: PASS")
    return 0


def main() -> int:
    if "--self-test" in sys.argv:
        return self_test()
    try:
        payload = read_stdin_payload() or {}
        print(build_banner(get_cwd(payload)))
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
