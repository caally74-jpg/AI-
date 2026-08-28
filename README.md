# Dissertation Research Workflow System v5

AI 기반 박사논문 연구 워크플로우 시뮬레이션 시스템

> 연구 아이디어 입력 → 150페이지 완성 논문 출력

## 개요

본 시스템은 박사논문 연구의 전 과정을 시뮬레이션하는 AI 워크플로우 시스템입니다. 연구 주제 탐색부터 문헌검토, 연구설계, 논문 작성, 학술지 투고 전략까지 전 과정을 63개의 전문 AI 에이전트가 수행합니다.

## ⚠️ 학술 윤리 지침 (반드시 읽어주세요)

본 시스템은 **연구방법론 학습·시뮬레이션 도구**입니다. 논문 대필 도구가 아닙니다.

- 본 시스템이 생성한 논문·문헌검토·연구설계를 **그대로 본인의 학위논문·과제로 제출하는 것은 연구부정행위(표절·대필)에 해당**할 수 있습니다.
- 올바른 사용법: 연구 전 과정의 구조 학습, 연구설계 방법론 훈련, 본인 연구 계획과의 비교·검토, 문헌검토 전략 학습.
- AI가 생성한 문헌 인용은 반드시 원문을 직접 확인해야 합니다. 실존하지 않거나 부정확한 인용이 포함될 수 있습니다.
- 소속 대학·기관의 **생성형 AI 사용 규정과 연구윤리 지침**을 우선 확인하고 준수할 책임은 사용자 본인에게 있습니다.
- 본 시스템을 연구 보조 도구로 활용한 경우, 소속 기관 규정에 따라 AI 사용 사실을 명시(disclosure)하는 것을 권장합니다.

## 주요 기능

- **7가지 입력 모드**: 연구 주제, 연구질문, 논문 업로드, 프로포절 업로드, 학습모드(연구방법론 튜터링), 자유입력 등
- **4단계 연구 파이프라인**: 초기화 → 문헌검토 → 연구설계 → 논문작성
- **3가지 연구 유형 지원**: 양적연구, 질적연구, 혼합연구
- **GRA 아키텍처**: 3중 품질보증 시스템으로 학술적 환각(hallucination) 방지
- **RLM 모드**: 대용량 처리 지원 (문헌 200편 이상, 참조 파일 15개 이상 시 `-rlm` 에이전트 변형으로 자동 전환)
- **시뮬레이션 모드**: Quick(20-30쪽) / Full(150쪽+) 선택 가능
- **Autopilot 모드**: 불확실성 기반 자동/수동 전환
- **자연어 진행**: "시작하자 → 다음 → 승인"만으로 전 과정 진행 (`/thesis:next` 라우터 + 세션 시작 자동 안내)
- **이중 언어 출력**: 영어 연구 + 한국어 번역

## 시스템 구성

| 구성 요소         | 수량 | 설명                                          |
| ----------------- | ---- | --------------------------------------------- |
| AI 에이전트       | 63개 | 문헌검색, 가설생성, 연구설계 등 전문 에이전트 |
| 인터랙티브 커맨드 | 41개 | 워크플로우 제어 슬래시 커맨드                 |
| 핵심 스크립트     | 47개 | 검증, 게이트 관리, 품질 평가 등               |
| 품질 게이트       | 4개  | Wave 간 교차 검증 (+ Phase 게이트 5개)        |

## 🎓 학생용 빠른시작 (처음 사용하는 분)

Claude Code를 처음 접하는 학생을 위한 단계별 안내입니다. 명령어를 몰라도 자연어만으로 전 과정을 진행할 수 있습니다.

### 1단계: 설치 (최초 1회)

> **권장: 내 저장소로 복사 후 시작** — 이 페이지 우측 상단의 **"Use this template" → "Create a new repository"**를 눌러 본인 계정에 **Private 저장소**로 복사하세요. 본인의 연구 내용을 공개하지 않고 버전 관리할 수 있습니다. (단순 실습만 할 경우 아래처럼 바로 clone해도 됩니다.)

```bash
# 1. Claude Code CLI 설치 (Node.js 18+ 필요)
npm install -g @anthropic-ai/claude-code

# 2. 저장소 복제 (template로 만든 본인 저장소 또는 원본)
git clone https://github.com/SANGUKMA/Dissertation-system-main-v5.git
cd Dissertation-system-main-v5

# 3. 의존성 설치
pip install pyyaml jsonschema pytest pytest-cov ruff
npm install

# 4. 설치 검증 (모든 항목 [OK]인지 확인)
python scripts/check_setup.py
```

> Windows에서 `python`이 안 되면 `py scripts/check_setup.py`, macOS/Linux에서는 `python3 scripts/check_setup.py`를 사용하세요.

> Claude Code 사용에는 Anthropic 계정(Claude Pro/Max 구독 또는 API 키)이 필요합니다. 최초 실행 시 로그인 안내가 표시됩니다.

### 비용·소요시간 미리 알기

| 항목 | 안내 |
| --- | --- |
| 필요 구독 | Claude Pro(월 $20) 이상. 전체 워크플로우(Full)는 토큰 소모가 크므로 Max 권장 |
| Quick 모드 | 논문 20-30쪽. **수업 과제용 권장**. 구독 한도 내에서 무리 없이 실행 가능 |
| Full 모드 | 논문 150쪽+. 문헌검토(Phase 1)만 2-3시간, 전체 6-9시간. 구독 한도에 걸리면 중단 후 `이어서 하자`로 재개 |
| 학습모드 | 토큰 소모 적음. 방법론 학습만 원하면 가장 경제적 |

> 구독 사용량 한도에 도달하면 작업이 일시 중단될 수 있습니다. 세션 상태는 자동 저장되므로 한도 갱신 후 `이어서 하자`로 이어서 진행하면 됩니다.

### 2단계: 실행

```bash
# 프로젝트 폴더 안에서 Claude Code 실행
claude
```

### 3단계: 자연어로 진행

Claude Code 대화창에 아래와 같이 입력만 하면 됩니다. 슬래시 커맨드를 외울 필요가 없습니다.

| 입력하는 말 | 시스템 동작 |
| --- | --- |
| `시작하자` | 워크플로우 시작 — 연구 모드 선택 안내가 표시됨 |
| `다음` / `계속` / `진행해` | 다음 단계로 진행 |
| `승인` / `좋아` | 현재 체크포인트 승인 후 진행 |
| `상태` | 현재 진행 상황 확인 |
| `이어서 하자` | 이전 세션 재개 (컴퓨터를 껐다 켜도 이어짐) |
| `수정해줘 ...` | 현재 단계 결과물에 수정 요청 |

### 4단계: 결과물 확인 및 과제 제출

생성된 논문과 중간 산출물은 `thesis-output/<연구제목-날짜>/` 폴더에 단계별로 저장됩니다.

과제로 제출할 때는 다음 순서를 권장합니다:

1. `/thesis:export-docx` 입력 — 최종 논문을 Word 문서(.docx)로 내보내기
2. `/thesis:calculate-ptcs` 및 `/thesis:evaluate-srcs` 입력 — 품질 점수 리포트 생성
3. Word 문서 + 품질 리포트를 함께 LMS(또는 지정된 방법)로 제출
4. 과정 평가가 필요한 과제라면 `thesis-output/<세션 폴더>/` 전체를 zip으로 압축하여 제출 (단계별 산출물·승인 이력이 모두 포함됨)

> 제출물에는 소속 기관 규정에 따라 AI 활용 사실을 명시하세요 (위 "학술 윤리 지침" 참조).

### 자주 묻는 질문

- **어디서부터 시작해야 할지 모르겠어요** → `시작하자` 입력 후 "학습모드"를 선택하면 연구방법론을 8개 트랙으로 학습할 수 있습니다.
- **연구 주제만 있고 계획이 없어요** → "새로운 연구 시작 → 연구 주제 입력"을 선택하면 AI가 연구질문 도출부터 도와줍니다.
- **이미 프로포절이 있어요** → 파일을 `user-resource/` 폴더에 넣고 "자료 기반 시작"을 선택하세요.
- **중간에 멈췄어요** → 다시 `claude` 실행 후 `이어서 하자`를 입력하면 마지막 지점부터 재개됩니다.
- **설치가 잘 안 돼요** → `python scripts/check_setup.py` 실행 결과에서 `[X]` 항목의 안내대로 해결하세요. 그래도 안 되면 점검 결과 화면을 캡처하여 저장소 Discussions에 질문을 올려주세요.

## 빠른 시작

### 사전 요구사항

- [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code) 설치
- Python 3.10+
- Node.js 18+

### 실행

```bash
# 프로젝트 디렉토리 진입
cd Dissertation-system-main-v5

# 의존성 설치
pip install pyyaml jsonschema pytest pytest-cov ruff
npm install

# Claude Code에서 워크플로우 시작
# 방법 1: 슬래시 커맨드
/thesis:start

# 방법 2: 빠른 시작
/thesis:quick-start

# 방법 3: 논문 업로드 기반
/thesis:start-paper-upload

# 방법 4: 프로포절 업로드 기반
/thesis:start-proposal-upload
```

## 워크플로우 구조

```text
Phase 0: 초기화
  └─ 입력 모드 선택 (A~G) → 연구유형 설정

Phase 1: 문헌검토 (5 Waves)
  ├─ Wave 1: 문헌검색 · 핵심문헌 · 트렌드 · 방법론 스캔
  ├─ Wave 2: 이론적 프레임워크 · 실증분석 · 갭 식별 · 변수관계
  ├─ Wave 3: 비판적 검토 · 방법론 비평 · 한계점 · 미래방향
  ├─ Wave 4: 종합 · 개념모델 구축
  └─ Wave 5: 표절검사 · SRCS 평가 · 최종 종합

Phase 2: 연구설계
  ├─ 양적연구: 가설개발 → 연구모델 → 표본설계 → 통계계획
  ├─ 질적연구: 패러다임 → 참여자선정 → 자료수집 → 분석전략
  └─ 혼합연구: 설계유형 → 양적+질적 → 통합전략

Phase 3: 논문작성
  └─ 아웃라인 설계 → 챕터별 집필 → 품질검토

Phase 4: 출판전략
  └─ 학술지 선정 → 원고 포맷팅
```

## 품질 보증

- **GRA (Grounded Research Architecture)**: 3중 환각 방지 아키텍처
- **pTCS (Predictive Thesis Completion Score)**: 논문 완성도 예측 점수
- **SRCS (Systematic Reasoning & Claim Scoring)**: 체계적 추론 및 주장 점수
- **교차 검증 게이트**: 각 Phase 완료 시 품질 검증

> 참고: 훅(hook) 기반 자동 검증은 현재 비활성 상태입니다 (수동 검증: `/thesis:evaluate-srcs`). 훅 코드는 stdin-JSON 프로토콜로 재작성되어 활성화 준비 상태입니다.

## 기술 스택

- **AI 프레임워크**: Claude Code CLI (Agents, Skills, Commands)
- **백엔드**: Python 3.10+, Node.js (DOCX 내보내기 전용)
- **품질 관리**: Ruff, pre-commit hooks, pytest
- **CI/CD**: GitHub Actions

## 프로젝트 구조

```text
.claude/
  ├─ agents/thesis/      # 62개 전문 AI 에이전트 (+ 독립 에이전트 1개)
  ├─ commands/thesis/     # 41개 인터랙티브 커맨드
  ├─ skills/              # 핵심 스킬 및 오케스트레이터
  └─ hooks/               # 사전/사후 검증 훅 (현재 비활성, 활성화 준비 상태)
prompt/                   # 워크플로우 설계 문서
tests/                    # 단위 + 통합 + E2E 테스트
user-resource/            # 사용자 업로드 자료
thesis-output/            # 생성된 논문 출력물
```

## 상세 매뉴얼

- 사용법: [USER_MANUAL.md](./USER_MANUAL.md)
- 파이프라인 연결 구조: [docs/PIPELINE-ARCHITECTURE.md](./docs/PIPELINE-ARCHITECTURE.md)

## 업그레이드 이력

- **v5.2 (2026-08-25)** — 마상욱 업그레이드
  - Mode D 학습모드 구현 (`@methodology-tutor`, 8개 학습 트랙)
  - RLM 파이프라인 연결 (대용량 처리 시 `-rlm` 에이전트 변형 호출)
  - 통합/E2E 테스트 추가
  - LLM API 기반 스테이지 러너 구현
- **v5.1 (2026-08-25)** — 마상욱 업그레이드
  - 유저플로우 복구 (HITL 체크포인트 0~8 통일)
  - 에이전트 레지스트리 중복 제거 (62개)
  - 세션 경로 계약 통일
  - Windows 호환화
  - 훅 stdin-JSON 프로토콜 재작성
  - 테스트 151개 전부 통과
- **v5.0** — 최윤식 (Yoonsik, Choi) 원 시스템 개발

자세한 저작권 정보는 [copyright.md](./copyright.md)를 참조하세요.

## 저작권

Copyright (c) 2025-2026 최윤식 (Yoonsik, Choi). All rights reserved.

자세한 내용은 [copyright.md](./copyright.md)를 참조하세요.
