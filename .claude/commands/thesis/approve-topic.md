---
description: 연구주제 확정 승인 (HITL-1). 연구주제 탐색 후 사용자가 최종 주제를 확정합니다.
---

# 연구주제 승인 (HITL-1)

## 역할

이 커맨드는 **HITL-1 체크포인트**로, 연구주제 탐색(Phase 0) 완료 후 사용자가 최종 연구주제를 확정하는 단계입니다.

## 실행 조건

- Phase 0 (Topic Exploration) 완료
- topic-explorer 에이전트 결과 생성 완료
- `thesis-output/<세션 폴더>/_temp/00-topic-exploration.md` 존재

세션 폴더 경로는 `thesis-output/.current-working-dir.txt` 에 기록되어 있다.

## 프로세스

### Step 1: 현재 상태 확인

`thesis-output/<세션 폴더>/00-session/session.json`을 읽어:

```
- 입력 모드: [topic/question/review/learning]
- 초기 주제: [사용자 입력 주제]
- 탐색 상태: [완료/진행중]
```

### Step 2: 주제 탐색 결과 제시

`thesis-output/<세션 폴더>/_temp/00-topic-exploration.md`에서:

#### 2.1 주제 분석
- 주제의 학문적 범위
- 관련 학문 분야
- 핵심 개념/변수

#### 2.2 연구 가능성 평가
- 선행연구 존재 여부
- 데이터 접근성
- 연구의 실현가능성

#### 2.3 제안된 연구 방향
- 세부 주제 옵션 (2-3개)
- 각 옵션의 장단점

### Step 3: 사용자 확인 요청

다음 사항에 대해 사용자 결정 요청:

1. **연구 주제 최종 확정**
   - 제안된 세부 주제 중 선택
   - 또는 수정된 주제 입력

2. **연구 유형 선택** (해당 시)
   - 실증 연구
   - 이론 연구
   - 혼합 연구

3. **학문 분야 확정**
   - 주 학문분야
   - 관련 학문분야

### Step 4: 결정 사항

```
1. ✅ 확정: 선택한 주제로 Phase 1 진행
2. 🔄 수정: 주제 수정 후 재탐색
3. 📋 옵션 추가: 더 많은 세부 주제 제안 요청
```

### Step 5: 확정 처리

확정 시:
1. `session.json` 업데이트
   - research.topic → 확정된 주제
   - research.type → 연구 유형
   - research.discipline → 학문 분야
   - current_phase → phase1
2. HITL-1 체크포인트 완료 기록
3. Phase 1 시작 안내

## 출력 형식

```markdown
# 연구주제 확정 검토 (HITL-1)

## 1. 주제 탐색 결과
### 초기 주제
[사용자 입력 주제]

### 학문적 범위
[분석 결과]

### 핵심 개념
- [개념 1]
- [개념 2]

## 2. 세부 주제 옵션
### 옵션 A: [주제명]
- 장점: [...]
- 단점: [...]
- 권장도: ⭐⭐⭐⭐⭐

### 옵션 B: [주제명]
[동일 형식]

## 3. 확정 결정
[ ] 옵션 A 선택
[ ] 옵션 B 선택
[ ] 주제 수정 입력
[ ] 추가 탐색 요청
```

## 다음 단계

**다음 커맨드**: `/thesis:run-literature-review` (문헌검토 파이프라인 실행)

확정 후 Phase 1 (Literature Review)가 시작됩니다:
- Wave 1: 문헌 검색 및 핵심 연구 분석
- Wave 2: 이론/실증 분석
- Wave 3: 비판적 평가
