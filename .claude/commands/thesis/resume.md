---
description: 컨텍스트 리셋 후 워크플로우 자동 재개
allowed-tools: Read(*), Task(*), Bash(python3:*)
---

# 워크플로우 자동 재개

컨텍스트 리셋 후 마지막 체크포인트에서 워크플로우를 재개합니다.

## 3-File Architecture 로드

컨텍스트 복구를 위해 다음 파일을 읽습니다:

1. **session.json**: 세션 상태, 옵션 설정, 마지막 체크포인트
2. **todo-checklist.md**: 150단계 진행 상태, 마지막 작업 지점
3. **research-synthesis.md**: 연구 결과 압축본 (있는 경우)

## 체크포인트별 로드 파일

| 리셋 포인트 | 로드 파일 | 진입 단계 |
|------------|----------|----------|
| HITL-2 후 | session.json, literature-synthesis.md, checklist | Research Design 진입 |
| HITL-4 후 | session.json, research-design.md, synthesis, checklist | Writing Phase 진입 |
| HITL-7 후 | session.json, thesis-draft.md, checklist | Revision/Submit 진입 |
| HITL-8 후 | session.json, thesis-final.md, checklist | 완료 확인 |

## 실행 순서

```bash
# 최근 세션 찾기
python3 .claude/skills/thesis-orchestrator/scripts/context_loader.py find-latest thesis-output/

# 세션 로드 및 상태 확인
python3 .claude/skills/thesis-orchestrator/scripts/context_loader.py load <session-path>
```

## 재개 프로세스

1. 마지막 완료된 체크포인트 확인
2. 해당 시점의 필수 파일 로드
3. 체크리스트에서 마지막 완료 단계 확인
4. 다음 단계부터 순차 실행 재개

## 자동 복구 확인 메시지

```
┌─────────────────────────────────────────────────────────────┐
│  🔄 워크플로우 재개                                         │
├─────────────────────────────────────────────────────────────┤
│  마지막 체크포인트: HITL-2 (문헌검토 완료)                  │
│  완료된 단계: 88 / 150                                      │
│  다음 단계: Phase 2 - 연구설계                              │
├─────────────────────────────────────────────────────────────┤
│  로드된 파일:                                               │
│  ✅ session.json                                            │
│  ✅ todo-checklist.md                                       │
│  ✅ research-synthesis.md                                   │
│  ✅ literature-review-package/                              │
└─────────────────────────────────────────────────────────────┘
```

## 다음 단계

재개 후 해당 Phase의 다음 작업을 자동으로 시작합니다.

$ARGUMENTS
