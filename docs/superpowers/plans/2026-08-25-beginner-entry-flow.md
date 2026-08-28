# 초보자 진입 플로우 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 새 세션 자동 환영 배너(SessionStart 훅)와 자연어 진행 라우터(`/thesis:next`)로 초보자가 슬래시 커맨드 없이 전체 워크플로우를 진행하게 한다.

**Architecture:** (1) `next_step_resolver.py` — session.json의 step/phase를 정적 테이블로 다음 HITL 커맨드에 매핑하는 순수 함수 + CLI. (2) `welcome.py` — SessionStart 훅, 세션 유무에 따라 "이어서 하자/시작하자" 배너 출력, fail-open. (3) 커맨드 `/thesis:next`와 문서 트리거 표가 자연어를 이 둘에 연결.

**Tech Stack:** Python 3.10+ (stdlib only), pytest, Claude Code hooks (stdin-JSON 프로토콜), 기존 `hook_utils.py`/`path_utils.py` 재사용.

## Global Constraints

- 스펙: `docs/superpowers/specs/2026-08-25-beginner-entry-flow-design.md`
- 두 신규 컴포넌트 모두 **fail-open**: 어떤 예외에서도 exit 0, 워크플로우 차단 금지.
- 기존 267개 테스트 회귀 통과 유지. 기존 커맨드·모드(A~G)·session.json 스키마 변경 금지.
- Python 훅은 `--self-test` 지원 (기존 관례). 훅 등록은 `python` (python3 아님 — 이 머신의 MS Store shim 고장).
- 완료 메시지 규약 문구(정확히): `다음으로 가려면 '다음'이라고 말하세요.`

---

### Task 1: next_step_resolver.py (상태 라우터)

**Files:**
- Create: `.claude/skills/thesis-orchestrator/scripts/next_step_resolver.py`
- Test: `tests/unit/test_next_step_resolver.py`

**Interfaces:**
- Produces: `resolve_next(session: dict | None) -> dict` — 반환 키 `next_command: str`, `description: str`, `phase: str`, `reason: str`. CLI: `python next_step_resolver.py [--session-dir PATH]` → stdout JSON (UTF-8, ensure_ascii=False).
- Consumes: `path_utils.resolve_marker_working_dir(base_dir: Path) -> Path | None` (기존).

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/unit/test_next_step_resolver.py`:

```python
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
```

- [ ] **Step 2: 실패 확인**

Run: `python -m pytest tests/unit/test_next_step_resolver.py -q`
Expected: FAIL — `ModuleNotFoundError: No module named 'next_step_resolver'`

- [ ] **Step 3: 구현**

`.claude/skills/thesis-orchestrator/scripts/next_step_resolver.py`:

```python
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
```

- [ ] **Step 4: 통과 확인**

Run: `python -m pytest tests/unit/test_next_step_resolver.py -q`
Expected: PASS (25 passed 내외)

- [ ] **Step 5: 커밋**

```bash
git add .claude/skills/thesis-orchestrator/scripts/next_step_resolver.py tests/unit/test_next_step_resolver.py
git commit -m "feat: next_step_resolver — 자연어 '다음'을 HITL 커맨드로 라우팅"
```

---

### Task 2: welcome.py (SessionStart 환영 훅)

**Files:**
- Create: `.claude/hooks/session-start/welcome.py`
- Test: `tests/integration/test_session_start_hook.py`

**Interfaces:**
- Consumes: `hook_utils.find_session_dir(working_dir: str) -> Optional[Path]`, `hook_utils.get_cwd(payload) -> str`, `hook_utils.read_stdin_payload() -> Optional[dict]` (기존).
- Produces: stdout 텍스트 배너 (SessionStart 컨텍스트 주입용). exit 항상 0. `--self-test` 지원.

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/integration/test_session_start_hook.py`:

```python
"""Integration tests for the SessionStart welcome hook (stdin-JSON protocol)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

REPO = Path(__file__).resolve().parents[2]
HOOK = REPO / ".claude" / "hooks" / "session-start" / "welcome.py"


def run_hook(payload, timeout=30):
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload), capture_output=True, text=True,
        encoding="utf-8", timeout=timeout)


def make_session(tmp_path, topic="LLM essay scoring", step=42):
    out = tmp_path / "thesis-output"
    sess = out / "my-session" / "00-session"
    sess.mkdir(parents=True)
    (sess / "session.json").write_text(json.dumps({
        "research": {"topic": topic, "type": None},
        "workflow": {"current_phase": "phase1", "current_step": step,
                     "last_checkpoint": None},
    }), encoding="utf-8")
    (out / ".current-working-dir.txt").write_text(
        str(out / "my-session"), encoding="utf-8")
    return out


class TestWelcomeHook:
    def test_active_session_prints_resume_guidance(self, tmp_path):
        make_session(tmp_path)
        proc = run_hook({"cwd": str(tmp_path)})
        assert proc.returncode == 0
        assert "이어서 하자" in proc.stdout
        assert "LLM essay scoring" in proc.stdout

    def test_no_session_prints_start_guidance(self, tmp_path):
        proc = run_hook({"cwd": str(tmp_path)})
        assert proc.returncode == 0
        assert "시작하자" in proc.stdout

    def test_showcase_folder_without_session_json_prints_start(self, tmp_path):
        out = tmp_path / "thesis-output"
        (out / "showcase-only").mkdir(parents=True)
        (out / ".current-working-dir.txt").write_text(
            str(out / "showcase-only"), encoding="utf-8")
        proc = run_hook({"cwd": str(tmp_path)})
        assert proc.returncode == 0
        assert "시작하자" in proc.stdout

    def test_empty_stdin_still_exits_zero(self):
        proc = subprocess.run(
            [sys.executable, str(HOOK)], input="", capture_output=True,
            text=True, encoding="utf-8", timeout=30)
        assert proc.returncode == 0

    def test_corrupt_session_json_fails_open(self, tmp_path):
        out = make_session(tmp_path)
        (out / "my-session" / "00-session" / "session.json").write_text(
            "{not json", encoding="utf-8")
        proc = run_hook({"cwd": str(tmp_path)})
        assert proc.returncode == 0

    def test_self_test_flag(self):
        proc = subprocess.run(
            [sys.executable, str(HOOK), "--self-test"],
            capture_output=True, text=True, encoding="utf-8", timeout=60)
        assert proc.returncode == 0
        assert "PASS" in proc.stdout
```

- [ ] **Step 2: 실패 확인**

Run: `python -m pytest tests/integration/test_session_start_hook.py -q`
Expected: FAIL — 훅 파일 부재로 전 테스트 에러

- [ ] **Step 3: 구현**

`.claude/hooks/session-start/welcome.py`:

```python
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
```

- [ ] **Step 4: 통과 확인**

Run: `python -m pytest tests/integration/test_session_start_hook.py -q`
Expected: PASS (6 passed)

- [ ] **Step 5: 커밋**

```bash
git add .claude/hooks/session-start/welcome.py tests/integration/test_session_start_hook.py
git commit -m "feat: SessionStart 환영 훅 — 세션 상태 기반 시작/재개 안내"
```

---

### Task 3: 훅 등록 + /thesis:next 커맨드

**Files:**
- Modify: `.claude/settings.json` (hooks 객체에 SessionStart 배열 추가)
- Create: `.claude/commands/thesis/next.md`

**Interfaces:**
- Consumes: Task 1의 CLI (`python .claude/skills/thesis-orchestrator/scripts/next_step_resolver.py` → JSON), Task 2의 훅.
- Produces: `/thesis:next` 슬래시 커맨드.

- [ ] **Step 1: settings.json에 SessionStart 등록**

`"hooks"` 객체 안, `"PreToolUse"` 앞에 추가:

```json
"SessionStart": [
  {
    "hooks": [
      {
        "type": "command",
        "command": "python .claude/hooks/session-start/welcome.py"
      }
    ]
  }
],
```

- [ ] **Step 2: `.claude/commands/thesis/next.md` 작성**

```markdown
---
description: 자연어 진행 라우터 — 세션 상태를 읽어 다음 단계 커맨드를 안내·실행 (트리거: "다음", "계속", "승인", "진행해")
allowed-tools: Bash(*), Read(*)
---

# /thesis:next — 다음 단계로 진행

사용자가 "다음", "계속", "승인", "좋아", "진행해" 등으로 진행 의사를 표현하면 이 커맨드가 실행됩니다.

## 실행 절차

1. 상태 라우터 실행:

   ```bash
   python .claude/skills/thesis-orchestrator/scripts/next_step_resolver.py
   ```

2. 출력 JSON의 `next_command`와 `description`을 사용자에게 한 줄로 안내합니다:

   ```
   ▶ 다음 단계: {description}
   ```

3. 곧바로 `next_command`에 해당하는 커맨드의 절차를 이어서 실행합니다 (사용자에게 커맨드를 다시 입력하라고 요구하지 않습니다).

4. `next_command`가 `/thesis:quick-start`이면 새 연구 시작 안내로 전환합니다.

## 규약

- 승인 성격의 발화("승인", "좋아", "OK")가 검토 체크포인트(HITL)에서 나오면 해당 검토 커맨드의 승인 경로로 처리합니다.
- "수정해줘 …" 형태의 발화는 이 커맨드가 아니라 현재 체크포인트 커맨드에 수정 피드백으로 전달합니다.
- 단계 완료를 보고할 때는 항상 마지막 줄에 다음 문구를 포함합니다:
  `다음으로 가려면 '다음'이라고 말하세요.`

$ARGUMENTS
```

- [ ] **Step 3: 수동 검증**

Run: `python .claude/skills/thesis-orchestrator/scripts/next_step_resolver.py`
Expected: exit 0, JSON 출력 (현재 레포는 전시용 세션 → `"next_command": "/thesis:quick-start"`)

Run: `python -c "import json; json.load(open('.claude/settings.json'))" && echo OK`
Expected: `OK` (JSON 유효)

- [ ] **Step 4: 커밋**

```bash
git add .claude/settings.json .claude/commands/thesis/next.md
git commit -m "feat: SessionStart 훅 등록 + /thesis:next 커맨드"
```

---

### Task 4: 자연어 매핑 문서 + 회귀 테스트

**Files:**
- Modify: `.claude/commands/thesis/quick-start.md` (자연어 트리거 섹션에 진행 트리거 표 추가)
- Modify: `.claude/skills/thesis-orchestrator/SKILL.md` (자연어 진행 규약 섹션 추가)
- Modify: `README.md` (주요 기능에 1줄), `USER_MANUAL.md` (3.1 시작하기에 자연어 진행 안내)

**Interfaces:**
- Consumes: `/thesis:next`, `/thesis:resume`, `/thesis:status` (기존 + Task 3).

- [ ] **Step 1: quick-start.md 트리거 표 추가**

"## 자연어 트리거 패턴" 섹션 끝(`### 도움 요청 표현` 목록 뒤)에 추가:

```markdown
### 진행/재개 표현 (세션 시작 후)

| 사용자 발화 | 실행 |
|---|---|
| "이어서 하자", "계속하던 거", "재개" | `/thesis:resume` |
| "다음", "계속", "진행해", "승인", "좋아", "OK" | `/thesis:next` |
| "상태", "어디까지 했어" | `/thesis:status` |
| "수정해줘 …", "바꿔줘 …" | 현재 체크포인트 커맨드에 수정 피드백 전달 |
```

- [ ] **Step 2: SKILL.md 규약 추가**

SKILL.md의 워크플로우 안내 섹션에 추가 (위와 동일한 표 + 완료 메시지 규약):

```markdown
## 자연어 진행 규약 (v5.3)

사용자는 슬래시 커맨드 없이 자연어로 워크플로우를 진행할 수 있다.

| 사용자 발화 | 실행 |
|---|---|
| "시작하자", "연구 시작" | `/thesis:quick-start` |
| "이어서 하자", "재개" | `/thesis:resume` |
| "다음", "계속", "진행해", "승인", "좋아" | `/thesis:next` |
| "상태", "어디까지 했어" | `/thesis:status` |
| "수정해줘 …" | 현재 체크포인트 커맨드에 수정 피드백 전달 |

**완료 메시지 규약**: 모든 Phase/단계 완료 안내의 마지막 줄은 반드시
`다음으로 가려면 '다음'이라고 말하세요.` 로 끝낸다.

**참고**: SessionStart 훅(`welcome.py`)은 settings.json 스냅샷 특성상
등록 후 다음 Claude Code 세션부터 발동한다.
```

- [ ] **Step 3: README.md / USER_MANUAL.md 갱신**

README.md "주요 기능" 목록에 추가:

```markdown
- **자연어 진행**: "시작하자 → 다음 → 승인"만으로 전 과정 진행 (`/thesis:next` 라우터 + 세션 시작 자동 안내)
```

USER_MANUAL.md "3.1 시뮬레이션 시작하기"의 명령어 블록 아래 추가:

```markdown
### 자연어로 진행하기 (초보자 권장)

슬래시 커맨드를 몰라도 됩니다. 세션을 열면 시스템이 먼저 상태를 안내합니다.

```
시작하자        → 새 연구 시작
이어서 하자     → 이전 세션 재개
다음 / 계속     → 다음 단계로 진행
승인 / 좋아     → 검토 결과 승인
수정해줘 ...    → 수정 요청
상태            → 진행 상황 확인
```
```

- [ ] **Step 4: 전체 회귀 실행**

Run: `python -m pytest tests/ -q`
Expected: 298 passed 내외 (기존 267 + 신규 ~31), 실패 0

Run: `python .claude/hooks/session-start/welcome.py --self-test`
Expected: `Welcome hook: PASS`

- [ ] **Step 5: 커밋**

```bash
git add .claude/commands/thesis/quick-start.md .claude/skills/thesis-orchestrator/SKILL.md README.md USER_MANUAL.md
git commit -m "docs: 자연어 진행 규약 — 트리거 표·완료 메시지 규약 (v5.3)"
```
