# 초보자 진입 플로우 개선 설계 (v5.3)

- 날짜: 2026-08-25
- 상태: 승인됨 (접근 1: SessionStart 훅 + `/thesis:next` 상태 라우터)
- 배경: 초보자의 두 가지 장벽 — (1) 진입점 발견(무엇을 입력해야 시작되는지 모름), (2) 시작 후 조작(HITL 슬래시 커맨드를 알아야 진행 가능) — 을 해소한다. 모드 체계(A~G)와 기존 커맨드는 변경하지 않는다.

## 1. 목표

1. 새 세션을 열면 시스템이 먼저 인사하고, 현재 상태에 맞는 다음 행동을 한 문장으로 안내한다.
2. 사용자는 슬래시 커맨드를 몰라도 "시작하자 / 이어서 하자 / 다음 / 승인 / 수정해줘"만으로 전체 워크플로우를 진행할 수 있다.
3. 기존 커맨드·모드·테스트 267개는 그대로 유지된다 (순수 추가).

## 2. 컴포넌트

### 2.1 SessionStart 환영 훅 — `.claude/hooks/session-start/welcome.py`

- `settings.json`의 `SessionStart` 이벤트에 기존 형식(`{"type": "command", "command": "python ..."}`)으로 등록한다.
- 동작:
  1. `path_utils.resolve_marker_working_dir()`로 활성 세션을 탐색한다.
  2. **진행 중 세션** (`00-session/session.json` 존재): 주제·`current_phase`·`current_step`·진행률 요약과 함께 "'이어서 하자'라고 입력하면 재개합니다"를 출력한다.
  3. **세션 없음 또는 전시용 폴더** (session.json 부재): "'시작하자'라고 입력하면 연구를 시작합니다" 3줄 안내를 출력한다.
- 출력 말미에 Claude 지시문 1줄을 포함한다: "위 안내를 첫 응답에서 사용자에게 그대로 보여줄 것."
- stdin으로 SessionStart JSON 페이로드를 읽되, 파싱 실패는 무시한다 (페이로드에 의존하지 않는다).
- **fail-open**: 모든 예외에서 exit 0 + 무출력. 세션 진입을 절대 막지 않는다.
- `--self-test` 플래그 지원 (기존 훅 관례).

### 2.2 상태 라우터 — `.claude/skills/thesis-orchestrator/scripts/next_step_resolver.py`

- 입력: 활성 세션의 `session.json` (`workflow.current_phase`, `workflow.current_step`, `workflow.last_checkpoint`).
- 정적 테이블로 step 구간 → 다음 액션을 결정한다 (HITL-0~8 맵 준수):

| 조건 (current_step) | next_command | 설명 |
|---|---|---|
| 세션 없음 | `/thesis:quick-start` | "시작하자"로 신규 시작 |
| phase0, step < 10 | `/thesis:approve-topic` | 주제 탐색 결과 승인 (HITL-1) |
| 10 ≤ step < 82 | `/thesis:run-literature-review` 진행/재개 | Phase 1 Wave 1~5 |
| step 82 도달 (Phase 1 완료) | `/thesis:review-literature` | HITL-2 |
| HITL-2 승인됨, 연구유형 미설정 | `/thesis:set-research-type` | HITL-3 |
| 83 ≤ step < 108 | `/thesis:run-research-design` 진행/재개 | Phase 2 |
| step 108 도달 | `/thesis:approve-design` | HITL-4 |
| 109 ≤ step < 111 | `/thesis:run-writing` | Phase 3 시작 |
| step 111 완료 (아웃라인 존재) | `/thesis:approve-outline` | HITL-5 |
| 112 ≤ step < 125 | `/thesis:run-writing` 계속 / `/thesis:review-chapter` | HITL-6~7 |
| 125 ≤ step < 131 | `/thesis:run-publication` | Phase 4 |
| step ≥ 131 | `/thesis:finalize` | HITL-8 |

- 출력(JSON, stdout): `{"next_command": "...", "description": "...", "phase": "...", "reason": "..."}`.
- 세션 부재·session.json 손상 시 에러가 아니라 `next_command: "/thesis:quick-start"`를 반환한다 (fail-safe).
- CLI: `python next_step_resolver.py [--session-dir PATH]` (기본: 마커 해석).

### 2.3 커맨드 — `.claude/commands/thesis/next.md` (`/thesis:next`)

- `next_step_resolver.py`를 실행하고 결과 JSON의 `next_command`를 사용자에게 안내한 뒤 해당 커맨드의 절차를 즉시 이어서 실행한다.
- 자연어 트리거: "다음", "계속", "진행해", "승인", "좋아" (아래 2.4).

### 2.4 자연어 매핑 (문서 계층)

`quick-start.md`와 `thesis-orchestrator/SKILL.md`에 트리거 표를 추가한다:

| 사용자 발화 | 매핑 |
|---|---|
| "시작하자", "연구 시작" 등 (기존) | `/thesis:quick-start` |
| "이어서 하자", "계속하던 거", "재개" | `/thesis:resume` |
| "다음", "계속", "진행해", "승인", "좋아", "OK" | `/thesis:next` |
| "수정해줘 …", "바꿔줘 …" | 현재 체크포인트 커맨드에 수정 피드백으로 전달 |
| "상태", "어디까지 했어" | `/thesis:status` |

- **완료 메시지 규약**: 모든 Phase/단계 완료 안내의 마지막 줄을 "다음으로 가려면 '다음'이라고 말하세요."로 고정한다 (SKILL.md에 규약 명시).

## 3. 데이터 흐름

```
[세션 시작] → welcome.py (SessionStart)
              ├─ 세션 있음 → "이어서 하자" 안내 → 사용자 발화 → /thesis:resume
              └─ 세션 없음 → "시작하자" 안내  → 사용자 발화 → /thesis:quick-start
[단계 완료] → 완료 메시지 + "'다음'이라고 말하세요"
              → 사용자 "다음" → /thesis:next → next_step_resolver.py → next_command 실행
```

## 4. 에러 처리

- welcome.py: 예외 → exit 0, 무출력 (fail-open). 마커가 가리키는 폴더에 session.json이 없으면 "신규 시작" 분기로 처리.
- next_step_resolver.py: 세션 부재/JSON 손상 → `/thesis:quick-start` 반환, exit 0. 알 수 없는 step 값 → 가장 가까운 하위 구간으로 매핑.
- settings.json은 세션 시작 시 스냅샷된다 → 훅은 **다음 Claude Code 세션부터** 발동. 문서에 명시.

## 5. 테스트

- 단위 (`tests/unit/test_next_step_resolver.py`): 표의 전 구간 + 경계값(step 33/49/65/73/82/108/111/125/131), 세션 부재, 손상 JSON, 마커 폴백 — 약 12 케이스.
- 통합 (`tests/integration/test_hooks_protocol.py` 확장 또는 신규): welcome.py의 (a) 세션 있음 출력, (b) 세션 없음 출력, (c) 손상 환경 exit 0, (d) `--self-test` — 기존 stdin-JSON 패턴 준수.
- 회귀: 기존 267개 전부 통과 유지.

## 6. 범위 외 (YAGNI)

- 모드 A~G 축소·용어 변경 (사용자가 장벽으로 지목하지 않음)
- 버튼식 HITL UI (전면 자연어 선택됨)
- autopilot 동작 변경
