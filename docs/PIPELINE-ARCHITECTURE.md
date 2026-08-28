# 파이프라인 아키텍처 (v5.2)

본 문서는 Dissertation Research Workflow System v5.2의 파이프라인이 어떻게 연결되어 있는지를 설명합니다. v5.1~v5.2 업그레이드(마상욱)에서 정비된 실제 연결 구조 기준입니다.

- 대상 버전: v5.2 (2026-08-25)
- 관련 문서: [README.md](../README.md) · [USER_MANUAL.md](../USER_MANUAL.md) · [UPGRADE-AUDIT-REPORT.md](../UPGRADE-AUDIT-REPORT.md)

---

## 1. 전체 흐름 한눈에 보기

```mermaid
flowchart TD
    A["Phase 0: 초기화\n입력 모드 A~G 선택"] --> H0["HITL-0: /thesis:init\n연구유형·모드 확정"]
    H0 --> B["Phase 1: 문헌검토\nWave 1~5 + 게이트 1~4"]
    B --> H2["HITL-2: /thesis:review-literature"]
    H2 --> H3["HITL-3: /thesis:set-research-type"]
    H3 --> C["Phase 2: 연구설계\n양적/질적/혼합/철학 분기"]
    C --> H4["HITL-4: /thesis:approve-design"]
    H4 --> D["Phase 3: 논문작성\n아웃라인 → 챕터 → 검토"]
    D --> H5["HITL-5: /thesis:approve-outline"]
    H5 --> D2["챕터별 집필"]
    D2 --> H67["HITL-6/7: /thesis:review-chapter"]
    H67 --> E["Phase 4: 출판전략\n학술지 선정 → 원고 포맷팅"]
    E --> H8["HITL-8: /thesis:finalize"]
```

핵심 원리 세 가지:

1. **에이전트 체인**: 각 Phase는 전문 에이전트들의 순차/병렬 체인으로 구성되며, 앞 에이전트의 출력 파일이 뒤 에이전트의 입력이 됩니다.
2. **HITL 체크포인트**: 자동 실행 구간 사이에 사용자 승인 지점(HITL-0~8)이 있어 방향을 확정합니다.
3. **품질 게이트**: Wave/Phase 경계마다 자동 검증(pTCS·SRCS·교차검증·표절)이 걸립니다.

---

## 2. 실행 모델: 두 개의 실행 경로

시스템은 같은 에이전트 정의(`.claude/agents/thesis/**`)를 두 방식으로 실행합니다.

| 구분 | 에이전트 경로 (기본) | API 스크립트 경로 (Mode E 자동화) |
|---|---|---|
| 실행 주체 | Claude Code가 Task 도구로 서브에이전트 호출 | `orchestrator.sh` → `run_stage.py` → Anthropic API |
| 트리거 | `/thesis:*` 슬래시 커맨드 | 셸에서 직접 실행 |
| 에이전트 정의 활용 | Claude Code가 등록된 에이전트로 로드 | `.md` 본문을 시스템 프롬프트로 읽어 API 호출 |
| API 키 | 불필요 (Claude Code 세션 내 실행) | `ANTHROPIC_API_KEY` 필요 (기본 모델 `claude-opus-5`, `THESIS_LLM_MODEL`로 교체) |
| 키 없을 때 | 정상 동작 | exit 2 + "에이전트 기반 실행 사용 권장" 안내 |
| 훅 발동 | 발동 (Task 훅 체인) | 미발동 (스크립트 자체 검증 사용) |

두 경로 모두 동일한 세션 폴더 구조에 출력을 기록하므로 산출물은 호환됩니다.

---

## 3. 세션 계약 (모든 파이프라인의 공통 기반)

모든 에이전트·커맨드·스크립트·훅은 하나의 경로 규약을 공유합니다.

```text
thesis-output/
├── .current-working-dir.txt        ← 마커 파일: 현재 세션 폴더의 절대 경로 (네이티브 Windows 경로)
└── <세션 폴더>/                     ← 예: llm-essay-scoring-2026-08-25/
    ├── 00-session/
    │   ├── session.json            ← 세션 상태 (모드, 연구유형, current_step 등)
    │   ├── research-synthesis.md   ← Phase 1 최종 산출물 (Phase 2·3의 입력)
    │   └── learning-progress.json  ← Mode D 학습 진도
    ├── _temp/                      ← Wave 중간 산출물 (01~15번 파일)
    ├── 01-literature/              ← 문헌검토 확정본
    ├── 02-research-design/         ← 연구설계 (research-design-final.md 등)
    ├── 03-thesis/                  ← 논문 본문 (thesis-outline.md, chapter1~5-*.md)
    ├── 04-publication/             ← 투고 패키지
    └── 00-paper-based-design/      ← Mode E 스크립트 경로 출력 (Stage 1~6)
```

경로 해석 순서 (`path_utils.resolve_marker_working_dir()`):

1. 환경변수 `THESIS_SESSION_PATH` (있으면 최우선)
2. 마커 파일 내용 (절대 경로 또는 폴더명, MSYS `/c/...` 형식 자동 변환)
3. 폴백: `thesis-output/*/00-session/session.json` 중 최근 수정 세션

---

## 4. Phase 0: 입력 모드 라우팅

`/thesis:quick-start` 또는 `/thesis:init`(HITL-0)에서 7가지 모드로 분기합니다.

| 모드 | 입력 | 진입 커맨드 | 다음 연결 |
|---|---|---|---|
| A | 연구 주제 | `/thesis:start topic "..."` | `@topic-explorer` → HITL-1 `/thesis:approve-topic` → Phase 1 |
| B | 연구 질문 | `/thesis:start question "..."` | 질문 검증 → Phase 1 |
| C | 문헌검토만 | `/thesis:run-literature-review` | Phase 1만 실행 |
| D | 학습모드 | `/thesis:start learning` | `@methodology-tutor` (8개 트랙 튜터링, 진도는 learning-progress.json) |
| E | 논문 업로드 | `/thesis:start-paper-upload` | Stage 1~6 파이프라인 (7절 참조) |
| F | 프로포절 업로드 | `/thesis:start-proposal-upload` | `@proposal-analyzer` → 추출 계획 검토 → 해당 Phase로 점프 |
| G | 자유 입력 | quick-start 자연어 | `@custom-input-parser`가 A~F 중 적합 모드로 라우팅 |

---

## 5. Phase 1: 문헌검토 (Wave 1~5)

`/thesis:run-literature-review`가 17개 에이전트를 Wave 단위로 실행합니다. 각 에이전트는 `<세션>/_temp/NN-*.md`에 쓰고, 다음 에이전트가 그 파일을 읽습니다.

```text
Wave 1 (순차)                          출력 (_temp/)
  literature-searcher                → 01-literature-search-strategy.md
  seminal-works-analyst              → 02-seminal-works-analysis.md
  trend-analyst                      → 03-research-trend-analysis.md
  methodology-scanner                → 04-methodology-scan.md
  ── Gate 1 (step 33): Wave 1 교차검증 ──

Wave 2 (Wave 1 전체 결과 참조)
  theoretical-framework-analyst      → 05-theoretical-framework.md
  empirical-evidence-analyst         → 06-empirical-evidence-synthesis.md
  gap-identifier                     → 07-research-gap-analysis.md
  variable-relationship-analyst      → 08-variable-relationship-analysis.md
  ── Gate 2 (step 49) ──

Wave 3 (Wave 1~2 전체 결과 참조)
  critical-reviewer                  → 09-critical-review.md
  methodology-critic                 → 10-methodology-critique.md
  limitation-analyst                 → 11-limitation-analysis.md
  future-direction-analyst           → 12-future-research-directions.md
  ── Gate 3 (step 65) ──

Wave 4 (종합)
  synthesis-agent                    → 13-literature-synthesis.md
  conceptual-model-builder           → 14-conceptual-model.md
  ── Gate 4 (step 73) ──

Wave 5 (품질 보증)
  plagiarism-checker                 → 15-plagiarism-report.md (유사도 <15% 필수)
  unified-srcs-evaluator             → srcs-summary.json, quality-report.md
  research-synthesizer               → 00-session/research-synthesis.md  ★ Phase 1 최종 산출물
```

완료 후 HITL-2(`/thesis:review-literature`) → HITL-3(`/thesis:set-research-type`)으로 연결됩니다.

---

## 6. Phase 2: 연구설계 (연구 유형별 분기)

HITL-3에서 선택한 유형에 따라 `/thesis:run-research-design`이 에이전트 체인을 분기합니다. 모든 체인의 입력은 `research-synthesis.md`입니다.

| 유형 | 에이전트 체인 (순차) |
|---|---|
| 양적 | hypothesis-developer → research-model-developer → sampling-designer → statistical-planner |
| 질적 | paradigm-consultant → participant-selector → qualitative-data-designer → qualitative-analysis-planner |
| 혼합 | mixed-methods-designer → (양적+질적 체인 축약 실행) → integration-strategist |
| 철학적 | philosophical-method-designer → source-text-selector → argument-construction-designer → philosophical-analysis-planner |

최종 산출물: `02-research-design/research-design-final.md` (검증 파이프라인 step 108의 게이트 파일 — `2*-*.md` 중간 파일로도 통과 가능). 완료 후 HITL-4(`/thesis:approve-design`).

스크립트 경로: `run_research_design.py`는 API 가용 시 위 체인의 에이전트 정의를 시스템 프롬프트로 실제 생성(`status: GENERATED` 마커), 불가 시 템플릿 출력(`status: TEMPLATE` 마커 + 경고).

---

## 7. Phase 3: 논문작성 (검증 파이프라인)

`/thesis:run-writing`(또는 검증 강제형 `/thesis:run-writing-validated`)이 실행합니다. 검증형은 `validated_executor.py`가 각 단계 전후로 `workflow_validator.py`의 단계별 필수 산출물 검사를 강제합니다.

```text
step 111  thesis-architect        → 03-thesis/thesis-outline.md
          ── HITL-5: /thesis:approve-outline ──
step 115~ thesis-writer (반복)    → 03-thesis/chapter1-introduction.md
                                    chapter2-literature-review.md
                                    chapter3-methodology.md
                                    chapter4-*.md
                                    chapter5-conclusion.md
          ── HITL-6 (1~3장) / HITL-7 (4~5장): /thesis:review-chapter ──
step 125  thesis-reviewer         → 품질 검토 (통과 시 DOCX 내보내기 훅 트리거)
step 129  thesis-reviewer (통합)  → 03-thesis/thesis-final.md
step 130  manuscript-formatter    → 03-thesis/references.md
```

- 각 챕터는 선행 챕터 존재를 전제로 함 (의존성 위반 시 `DependencyError`).
- 검증 활성화 제어: 환경변수 `USE_VALIDATION` → 영속 설정 `~/.thesis-orchestrator/validation.json` (`enable-validation.sh`/`disable-validation.sh`).
- DOCX 변환: `/thesis:export-docx` (`export_to_docx.js`, `03-thesis/chapter*.md` 수집).

---

## 8. Phase 4: 출판전략

`/thesis:run-publication` (HITL-7 이후):

```text
publication-strategist  → 학술지 후보 선정·투고 전략     → 04-publication/
manuscript-formatter    → 선택 학술지 형식으로 원고 변환  → 04-publication/submission-package/
```

완료 후 HITL-8(`/thesis:finalize`)로 워크플로우 종료.

---

## 9. HITL 체크포인트 맵 (단일 체계, v5.1 통일)

| HITL | 커맨드 | 시점 | 다음 커맨드 |
|---|---|---|---|
| 0 | `/thesis:init` | 시작 — 모드·연구유형 선택 | 모드별 진입 커맨드 |
| 1 | `/thesis:approve-topic` | 주제 탐색 후 | `/thesis:run-literature-review` |
| 2 | `/thesis:review-literature` | Phase 1 완료 후 | `/thesis:set-research-type` |
| 3 | `/thesis:set-research-type` | 연구 유형 선택 | `/thesis:run-research-design` |
| 4 | `/thesis:approve-design` | Phase 2 완료 후 | `/thesis:run-writing` |
| 5 | `/thesis:approve-outline` | 아웃라인 설계 후 | `/thesis:run-writing` 계속 |
| 6 | `/thesis:review-chapter` | 1~3장 완료 후 | 집필 계속 |
| 7 | `/thesis:review-chapter` | 4~5장/전체 초안 후 | `/thesis:run-publication` |
| 8 | `/thesis:finalize` | 투고 패키지 확인 | 종료 |

Autopilot 모드(`/thesis:autopilot`)는 이 체크포인트들을 자동 승인하며, 품질 점수 미달 시 일시정지합니다.

---

## 10. 훅 계층 (v5.2에서 활성화)

`.claude/settings.json`에 등록된 훅이 Claude Code 도구 호출 전후로 자동 발동합니다 (stdin JSON 프로토콜, 세션 시작 시 스냅샷 — 설정 변경은 다음 세션부터).

```text
[에이전트 호출 (Task) 시]

  PreToolUse ──┬─ context-recovery.py      : /thesis:resume 시 세션 컨텍스트 주입
               ├─ rlm-context-monitor.py   : 대용량 입력 감지 → RLM 변형 권고
               └─ pre-stage.sh             : Mode E 전제조건 검증 (미충족 시 exit 2로 차단)

  (에이전트 실행)

  PostToolUse ─┬─ thesis-workflow-automation.py : 에이전트명 → step 번호 매핑, session.json 전진
               ├─ gate-automation.py            : 게이트 지점(step 33/49/65/73/82) 도달 시 자동 검증
               │                                  (평가기 불가 시 fail-closed — 통과 처리 안 함)
               ├─ cross-wave-validator.py       : Wave 종료 시 이전 Wave 산출물과 모순 검사
               ├─ retry-enforcer.py             : 구조화된 실패 신호 감지 시 {"decision":"block"} 재시도 유도 (최대 3회)
               ├─ word-export-trigger.py        : step 125(thesis-reviewer) 통과 시 pandoc DOCX 내보내기
               ├─ post-stage.sh                 : Mode E 스테이지 산출물 검증 + progress.json/메트릭 기록
               └─ hitl-checkpoint.sh            : proposal-integrator 완료 시 검토 대기 리포트 생성

[파일 쓰기 (Write|Edit) 시]
  Pre + Post ── gra_validator.py hook     : GRA(환각 방지) 검증
```

공용 헬퍼: `.claude/hooks/hook_utils.py` (세션 탐색, MSYS 경로 변환, 페이로드 키 폴백). 전 훅 `--self-test` 지원, 통합 테스트 56개로 커버.

---

## 11. 품질 보증 연결

| 장치 | 위치 | 기준 |
|---|---|---|
| Wave 게이트 4개 | Wave 1~4 종료 시 (`gate_controller.py`) | 교차검증 + 신뢰도 점수 |
| Phase 게이트 5개 | Phase 0~4 경계 (`PHASE_GATES`) | 단계별 필수 산출물 |
| pTCS | `ptcs_calculator.py` | 0~100 스케일, 임계 75 (v5.1에서 단일 정의로 통일) |
| SRCS | `srcs_evaluator.py` | 4축(인용·근거·불확실성·검증가능성), 클레임 0건 시 실패 처리 |
| 표절 검사 | Wave 5 `plagiarism-checker` | 유사도 15% 미만 |
| 단계 검증 | `workflow_validator.py` + `validated_executor.py` | step별 필수 출력 파일 존재 |

수동 실행: `/thesis:validate-all`, `/thesis:validate-phase`, `/thesis:validate-gate`, `/thesis:evaluate-srcs`, `/thesis:calculate-ptcs`, `/thesis:monitor-confidence`.

---

## 12. Mode E 스크립트 파이프라인 (v5.2 신설)

논문 업로드 기반 연구설계를 API로 전자동 실행하는 경로입니다.

```text
orchestrator.sh <세션 폴더> <논문 경로>
  │
  ├─ 사전 점검: llm_client.py --check  (API 불가 → exit 2, 폴더 생성 없이 종료)
  │
  ├─ Stage 1  run_stage.py --stage 1   paper-analyzer.md      → paper-deep-analysis.md
  ├─ Stage 2  run_stage.py --stage 2   paper-gap-identifier.md → research-gaps.md
  ├─ Stage 3  run_stage.py --stage 3   hypothesis-generator.md → hypotheses.md
  ├─ Stage 4  run_stage.py --stage 4   design-proposer.md      → research-design.md
  ├─ Stage 5  run_stage.py --stage 5   feasibility-assessor.md → feasibility-assessment.md
  └─ Stage 6  run_stage.py --stage 6   proposal-integrator.md  → integrated-proposal.md
```

- 각 Stage는 해당 에이전트 `.md`의 본문을 시스템 프롬프트로, 논문 원문(Stage 1) 또는 선행 Stage 산출물(Stage 2~6)을 사용자 프롬프트로 API 호출.
- 출력: `<세션>/00-paper-based-design/` + `stage-status.json` (완료 이력 — 중단 시 재개 근거).
- 검증: 산출물 500단어 미만이면 exit 1 (저장 안 함).
- PDF는 `pypdf`로 텍스트 추출, 실패 시 `.txt`/`.md` 제공 안내.
- 개별 Stage 재실행: `python run_stage.py --stage N --session-dir <세션>`.

에이전트 경로 등가물: `/thesis:start-paper-upload` (HITL 개입 포함, API 키 불필요). 재개: `--resume-from stageN`.

---

## 13. RLM 모드 (대용량 처리)

발동 기준 (run-literature-review.md / run-writing.md에 명시):

- 문헌 200편 이상
- 챕터당 참조 파일 15개 이상
- `rlm-context-monitor` 훅의 컨텍스트 한계 경고

해당 시 기본 에이전트 대신 `-rlm` 변형 호출:

| 파이프라인 | RLM 변형 |
|---|---|
| Phase 1 | literature-searcher-rlm, variable-relationship-analyst-rlm, conceptual-model-builder-rlm, synthesis-agent-rlm, plagiarism-checker-rlm, unified-srcs-evaluator-rlm |
| Phase 3 | thesis-writer-rlm, thesis-writer-quick-rlm |
| 게이트 | cross-validator-rlm |

출력 파일명은 기본 변형과 동일 — 다운스트림 연결 불변.

---

## 14. 테스트 계층 매핑

| 계층 | 위치 | 개수 | 검증 대상 |
|---|---|---|---|
| 단위 | `tests/unit/` | 151 | 점수 모듈(pTCS/SRCS/GRA), 세션 초기화, 교차검증, 검증 실행기 |
| 통합 | `tests/integration/` | 112 | 세션 라이프사이클(23), 검증 파이프라인(33), 훅 프로토콜(43), 셸 훅(13) |
| E2E | `tests/e2e/` | 4 | Phase 3 작성 파이프라인 전체 (step 111→130) |

실행: `python -m pytest tests/ -q` (전체 267개), `-m integration`, `-m e2e` 로 계층 선택.
