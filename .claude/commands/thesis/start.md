---
description: 박사논문 연구 워크플로우 시작 (mode: topic|question|review|learning; 프로포절은 /thesis:start-proposal-upload 사용)
argument-hint: <mode> <input>
allowed-tools: Task(*), Read(*), Write(*), Bash(*)
context: fork
agent: general-purpose
---

# 박사논문 연구 워크플로우 시작

선택된 모드로 연구 워크플로우를 시작합니다.

## 입력 모드

| Mode | 설명 | 예시 |
|------|------|------|
| `topic` | 연구 주제로 시작 (기본) | `/thesis:start topic AI와 조직혁신` |
| `question` | 연구질문으로 시작 | `/thesis:start question "디지털 전환이 조직학습에 미치는 영향은?"` |
| `review` | 기존 문헌검토 활용 | `/thesis:start review` (user-resource/ 참조) |
| `learning` | 학습모드 시작 (연구방법론 학습) | `/thesis:start learning` |

> **Note**: 프로포절 업로드(Mode F)는 전용 커맨드 `/thesis:start-proposal-upload --proposal-path my-proposal.pdf` 를 사용하세요. (기존 `/thesis:start proposal` 표기는 하위 호환을 위해 동일하게 `/thesis:start-proposal-upload`로 연결됩니다.)

## 실행 원칙

```
┌─────────────────────────────────────────────────────────────┐
│  🎯 품질 최우선 원칙                                        │
├─────────────────────────────────────────────────────────────┤
│  1. 모든 Sub-agent는 opus 모델 사용                         │
│  2. 모든 실행은 순차(Sequential) 방식                       │
│  3. 모든 출력에 GRA Hook 검증 적용                          │
└─────────────────────────────────────────────────────────────┘
```

## 모드별 처리

### Mode A: topic (기본)
1. `@topic-explorer` 에이전트 호출
2. 연구 주제의 학술적 맥락 분석
3. 연구질문 후보 5-7개 도출
4. HITL-1 체크포인트로 이동

### Mode B: question
1. 입력된 연구질문 검증
2. 바로 문헌검토 단계 진입
3. Wave 1 시작

### Mode C: review
1. `user-resource/` 폴더의 문헌검토 파일 분석
2. `/thesis:run-literature-review` 파이프라인으로 라우팅 (`@literature-searcher` 체인 활용)
3. 기존 문헌검토 Gap 식별
4. 연구 방향 제안

### Mode D: learning
1. `@methodology-tutor` 에이전트 호출
2. 학습 트랙 선택 (8개 트랙: 연구설계 기초, 문헌검토 방법, 가설 개발, 표본설계, 통계분석 기초, 질적 자료분석, 학술글쓰기, 연구윤리)
3. 소크라테스식 문답 + 학습자 연구 주제 기반 실습 예제로 학습 진행
4. 진행 상황을 `thesis-output/<세션 폴더>/00-session/learning-progress.json`에 기록
5. 학습 완료 후 실전 모드(Mode A/B) 전환 안내

### Mode F: proposal
전용 커맨드 `/thesis:start-proposal-upload` 로 진행합니다:
1. 프로포절 파일 확인
2. `@proposal-analyzer` 에이전트 호출
3. 추출 결과 제시 + HITL (`/thesis:review-extracted-plan`)
4. 승인 후 Phase 1 진입 (Flag-and-Follow 정책 적용)

## 세션 상태 확인

워크플로우 시작 전 기존 세션 확인:
- `thesis-output/` 폴더에서 최근 세션 검색
- 기존 세션 발견 시 재개 여부 확인

## 다음 단계

- Mode A: HITL-1 → `/thesis:approve-topic`
- Mode B/C: Wave 1 → 문헌검토 시작 (`/thesis:run-literature-review`)
- Mode D: `@methodology-tutor` 학습 진행 → 완료 후 Mode A/B 전환 안내
- Mode F: `/thesis:start-proposal-upload` → `/thesis:review-extracted-plan` → Phase 1

$ARGUMENTS
