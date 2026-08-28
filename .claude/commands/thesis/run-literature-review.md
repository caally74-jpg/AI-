---
description: 문헌검토 파이프라인 실행. Wave 1-5를 순차적으로 실행하여 문헌검토를 완료합니다.
context: fork
agent: general-purpose
---

# 문헌검토 파이프라인 실행

## 역할

이 커맨드는 **Phase 1 (Literature Review) 전체 파이프라인**을 순차적으로 실행합니다.

## 전제 조건

- `/thesis:init` 완료
- `/thesis:start` 완료 (모드 선택)
- HITL-1 (연구주제 확정) 완료

## 실행 순서

### Wave 1: 문헌 탐색 (4 agents)
```
1. @literature-searcher → 01-literature-search-strategy.md
2. @seminal-works-analyst → 02-seminal-works-analysis.md
3. @trend-analyst → 03-research-trend-analysis.md
4. @methodology-scanner → 04-methodology-scan.md
```
→ Cross-Validation Gate 1

### Wave 2: 심층 분석 (4 agents)
```
5. @theoretical-framework-analyst → 05-theoretical-framework.md
6. @empirical-evidence-analyst → 06-empirical-evidence-synthesis.md
7. @gap-identifier → 07-research-gap-analysis.md
8. @variable-relationship-analyst → 08-variable-relationship-analysis.md
```
→ Cross-Validation Gate 2

### Wave 3: 비판적 평가 (4 agents)
```
9. @critical-reviewer → 09-critical-review.md
10. @methodology-critic → 10-methodology-critique.md
11. @limitation-analyst → 11-limitation-analysis.md
12. @future-direction-analyst → 12-future-research-directions.md
```
→ Cross-Validation Gate 3

### Wave 4: 종합 (2 agents)
```
13. @synthesis-agent → 13-literature-synthesis.md
14. @conceptual-model-builder → 14-conceptual-model.md
```
→ Full SRCS Evaluation

### Wave 5: 품질 보증 (3 agents)
```
15. @plagiarism-checker → 15-plagiarism-report.md
16. @unified-srcs-evaluator → srcs-summary.json, quality-report.md
17. @research-synthesizer → research-synthesis.md (최종)
```

## 품질 게이트

### Cross-Validation Gates (Wave 1-3)
- 일관성 점수: 75점 이상 필수
- 불일치 발견 시 경고/중단

### Full SRCS Evaluation (Wave 4)
- SRCS 종합 점수: 75점 이상 필수
- 등급 C 이상 필수

### Plagiarism Check (Wave 5)
- 유사도: 15% 미만 필수
- 초과 시 작업 중단

## RLM 모드 (대용량 처리)

다음 조건 중 하나라도 해당되면 해당 에이전트 대신 `-rlm` 변형을 호출합니다:

| 기준 | 임계값 |
|------|--------|
| 검색된 문헌 규모 | 200편 이상 |
| 챕터/에이전트당 참조 파일 수 | 15개 이상 |
| 컨텍스트 한계 경고 | 발생 시 즉시 전환 |

Phase 1에서 `-rlm` 변형이 제공되는 에이전트:

| 기본 에이전트 | RLM 변형 | 위치 |
|--------------|----------|------|
| `@literature-searcher` | `@literature-searcher-rlm` | Wave 1 |
| `@variable-relationship-analyst` | `@variable-relationship-analyst-rlm` | Wave 2 |
| `@conceptual-model-builder` | `@conceptual-model-builder-rlm` | Wave 4 |
| `@synthesis-agent` | `@synthesis-agent-rlm` | Wave 4 |
| `@plagiarism-checker` | `@plagiarism-checker-rlm` | Wave 5 |
| `@unified-srcs-evaluator` | `@unified-srcs-evaluator-rlm` | Wave 5 |

Cross-Validation Gate 검증 시에도 동일 기준으로 `@cross-validator-rlm`을 사용합니다. RLM 변형은 출력 파일명/형식이 기본 에이전트와 동일하므로 이후 파이프라인은 변경 없이 진행됩니다.

## 출력

에이전트 실행 시 `_temp/`에 파일이 생성되며, `reorganize_outputs.py`로 정규 디렉토리에 정리합니다.

```
thesis-output/{session-dir}/
├── _temp/                          ← 런타임 에이전트 출력 (원본)
│   ├── 01-literature-search-strategy.md
│   ├── 02-seminal-works-analysis.md
│   ├── ... (15개 파일)
│   ├── cross-validation-result.json
│   ├── srcs-summary.json
│   └── quality-report.md
├── 01-literature/                  ← 정규 디렉토리 (reorganize 후)
│   ├── 01-literature-search-strategy.md
│   ├── 02-seminal-works-analysis.md
│   └── ... (동일 파일, 정리된 구조)
└── 00-session/
    └── session.json                ← SOT (workflow state 추적)
```

## 실행 방법

1. 각 에이전트를 Task 도구로 순차 호출
2. 각 Wave 완료 후 cross_validator.py 실행
3. Wave 4 완료 후 srcs_evaluator.py 실행
4. 모든 품질 게이트 통과 시 완료

## 완료 후

HITL-2 (`/thesis:review-literature`)로 사용자 승인 요청
