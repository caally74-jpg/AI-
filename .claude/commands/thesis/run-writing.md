---
description: 논문 작성 파이프라인 실행. 아웃라인 설계부터 장별 집필, 품질 검토까지 수행합니다.
context: fork
agent: general-purpose
---

# 논문 작성 파이프라인 실행

## 역할

이 커맨드는 **Phase 3 (Writing) 파이프라인**을 실행합니다.

## 전제 조건

- Phase 2 (Research Design) 완료
- HITL-4 (연구설계 승인, `/thesis:approve-design`) 완료
- 논문 형식/인용 스타일 선택 완료 (HITL-0 초기화 시 설정)

## 실행 순서

### Step 0: Load Doctoral-Writing Skill (OPTIONAL)

**doctoral-writing 스킬이 설치된 경우 로드하고, 미설치 시 에이전트 내장 지침으로 진행합니다.**

```bash
# doctoral-writing 스킬 설치 여부 확인 (미설치여도 계속 진행)
✅ doctoral-writing skill loaded (설치된 경우)
⚠️ 미설치 시: @thesis-writer/@thesis-reviewer 내장 작문 지침 사용
```

**설치된 경우, subsequent agents (@thesis-architect, @thesis-writer, @thesis-reviewer) inherit this skill context.**

**Purpose**:
- Ensures consistent writing quality across all chapters
- Provides foundational clarity and conciseness principles
- 미설치 시에도 thesis-reviewer가 동일한 작문 품질 기준(80+ threshold)으로 검토

**No user action required** - automatic system integration.

---

### Step 1: 아웃라인 설계
```
@thesis-architect → thesis-outline.md
```
→ HITL-5 (아웃라인 승인, `/thesis:approve-outline`)

### Step 2: 장별 집필 (반복)

**Each chapter follows this process:**

```
Chapter 1:
  @thesis-writer → chapter1-introduction.md
    ✅ Applies doctoral-writing principles:
       - Clarity: Clear subject-verb structure
       - Conciseness: Sentences <25 words (guideline)
       - Academic Rigor: Evidence-based claims
       - Logical Flow: Clear transitions
    ✅ References doctoral-writing/references/ as needed

  @thesis-reviewer → review-report-ch1.md
    ✅ Evaluates 6 criteria (including doctoral-writing compliance)
    ✅ Doctoral-Writing Compliance Score: must be 80+
    ✅ If < 80, automatic FAIL → revision required

  → HITL-6/7 (장 검토, `/thesis:review-chapter` — 1~3장: HITL-6, 4~5장: HITL-7)
    ✅ User reviews thesis-reviewer's report
    ✅ User verifies doctoral-writing compliance
    ✅ User approves or requests revision

Chapter 2:
  [Same process as Chapter 1]

Chapter 3:
  [Same process as Chapter 1]

Chapter 4:
  [Same process as Chapter 1]

Chapter 5:
  [Same process as Chapter 1]
```

**Quality Gates at Each Chapter:**
1. **Writer compliance**: thesis-writer applies doctoral-writing principles
2. **Reviewer verification**: thesis-reviewer scores doctoral-writing compliance (must be 80+)
3. **User approval**: HITL checkpoint confirms quality

**Pass Criteria per Chapter:**
- Doctoral-Writing Compliance ≥ 80 (NON-NEGOTIABLE)
- Overall Quality Score ≥ 75
- All 6 criteria meet individual thresholds

### Step 3: 최종 표절 검사
```
@plagiarism-checker → final-plagiarism-report.md
```

### Step 4: 최종 통합
```
모든 장 통합 → thesis-final.md
```
→ HITL-7 (전체 초안 검토, `/thesis:review-chapter`)

### Step 5: Word 문서 생성
```
/thesis:export-docx → 박사논문_<topic-slug>_전체.docx
```
모든 장을 하나의 Word 파일로 통합하여 다운로드 및 편집 가능하게 변환

## 품질 검증

**각 장 작성 후 6가지 기준으로 검증:**

### 기존 5개 기준 (MAINTAINED)
1. **학술적 엄밀성** (20% weight, threshold: 75+)
   - 주장의 근거 충분성
   - 출처의 신뢰성
   - 논증의 타당성

2. **논리적 일관성** (20% weight, threshold: 75+)
   - 장 간 연결성
   - 논증 흐름
   - 용어 일관성

3. **인용 정확성** (15% weight, threshold: 80+)
   - 형식 준수 (APA/Chicago/etc.)
   - 참고문헌 일치
   - 페이지 번호 정확성

4. **문체 및 표현** (15% weight, threshold: 70+)
   - 학술적 어조
   - 문법/맞춤법
   - 가독성

5. **형식 준수** (10% weight, threshold: 80+)
   - 제목/부제 형식
   - 표/그림 형식
   - 번호 체계

### ⭐ 신규 필수 기준 (NEW - MANDATORY)
6. **Doctoral-Writing Compliance** (20% weight, threshold: 80+)
   - 6.1 Sentence-Level Clarity (25%)
     - Clear subject-verb relationships
     - Appropriate sentence length
     - Active voice for research actions
   - 6.2 Word-Level Precision (20%)
     - Technical terms defined
     - Consistent terminology
     - Precise word choice
   - 6.3 Paragraph-Level Coherence (20%)
     - Clear topic sentences
     - One idea per paragraph
     - Effective transitions
   - 6.4 Conciseness (15%)
     - No redundancies
     - Wordy phrases eliminated
     - Nominalizations minimized
   - 6.5 Academic Rigor (10%)
     - Evidence-based claims
     - Proper citations
     - Scholarly tone
   - 6.6 Language-Specific (10%)
     - Korean/English specific checks

**CRITICAL**: If Doctoral-Writing Compliance < 80, automatic FAIL → chapter must be revised.

### Integration with GRA
- **SRCS 평가** (MAINTAINED)
  - Citation Score (CS)
  - Grounding Score (GS)
  - Uncertainty Score (US)
  - Verifiability Score (VS)

**Doctoral-writing principles enhance SRCS scores:**
- Clarity → improves Grounding Score
- Conciseness → improves Citation Score
- Academic Rigor → improves Verifiability Score

## RLM 모드 (대용량 처리)

다음 조건 중 하나라도 해당되면 해당 에이전트 대신 `-rlm` 변형을 호출합니다:

| 기준 | 임계값 |
|------|--------|
| 문헌검토 규모 | 200편 이상 |
| 챕터당 참조 파일 수 | 15개 이상 |
| 컨텍스트 한계 경고 | 발생 시 즉시 전환 |

Phase 3에서 `-rlm` 변형이 제공되는 에이전트:

| 기본 에이전트 | RLM 변형 | 용도 |
|--------------|----------|------|
| `@thesis-writer` | `@thesis-writer-rlm` | Full 모드 장별 집필 (선행 분석 파일 전체 참조) |
| (Quick 모드 집필) | `@thesis-writer-quick-rlm` | Quick 모드 압축 집필 (3-5페이지/장) |

챕터 검증 게이트에서도 동일 기준으로 `@cross-validator-rlm`을 사용합니다. RLM 변형은 출력 파일명/형식이 기본 에이전트와 동일하므로 이후 단계(HITL-6/7, 표절 검사, 통합)는 변경 없이 진행됩니다.

## 출력

```
thesis-output/<session-dir>/
├── 00-session/
│   └── session.json (updated with word_document path)
├── 03-thesis/
│   ├── chapter1-introduction.md
│   ├── chapter2-literature-review.md
│   ├── chapter3-methodology.md
│   ├── chapter4-results.md
│   ├── chapter5-conclusion.md
│   └── 박사논문_<topic-slug>_전체.docx ⭐ (NEW)
└── _temp/
    ├── thesis-outline.md
    └── review-report-ch[N].md
```

## 완료 후

HITL-7 승인 후 Phase 4 (Publication, `/thesis:run-publication`)로 진행
