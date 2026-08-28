# Dissertation-system v5 전체 감사 보고서

> **[2026-08-25 갱신] P1 수정 완료 — v5.1 (마상욱 업그레이드)**
>
> 본 보고서의 P1 권고사항 전체 + P2 상당수가 적용되었습니다. 수정 결과:
> - 유저플로우 복구: Mode A 단절 해소, HITL 0~8 단일 체계 통일, 유령 커맨드·에이전트 참조 0건
> - 에이전트 레지스트리: 플랫/중첩 중복 47개 제거, 갈라진 7쌍 병합, `name:` 누락 6개 보정, `gap-identifier` 충돌 해소 → 고유 62개, 중복 0
> - 세션 경로 계약 통일: 에이전트 45개 + 커맨드 + 스크립트가 `thesis-output/<세션 폴더>/` 단일 규약 사용, 마커 파일 네이티브 경로화
> - 스크립트 수리: orchestrator.sh 구문 오류·정직화, path_utils/context_loader 세션 해석, run_writing_validated 경로 3종 통일, srcs_evaluator argparse, pTCS 역산 지표·버킷 수정, 인코딩 44개소 utf-8
> - 훅 계층: 9개 전체 stdin-JSON 프로토콜 재작성, fail-closed 게이트, 비대화형화, Windows 호환 — 비활성 유지(활성화 준비 설정 동봉)
> - 테스트: 96통과/1실패/54비활성 → **151개 전부 통과**
> - 문서: README 수치 재계수(62/41/47), v4→v5, pip 안내 수정, .gitattributes/.gitignore 정비, 버전 5.1.0 통일
>
> **[v5.2 갱신] 후속 과제 전체 완료 (2026-08-25):**
> - Mode D 학습모드 구현 (`methodology-tutor` 에이전트, 8개 학습 트랙) — 에이전트 63개
> - 통합 테스트 112개 + E2E 테스트 4개 작성 — **총 267개 전부 통과**
> - LLM API 실행 계층 구현: `llm_client.py`(claude-opus-5) + `run_stage.py`(Mode E Stage 1~6, 에이전트 정의를 시스템 프롬프트로 사용) + orchestrator.sh 실동작 재배선 + `run_research_design.py` API 생성 모드(키 없으면 템플릿 폴백, exit 2 정직 종료)
> - RLM 변형 파이프라인 연결 (run-literature-review/run-writing에 발동 기준표)
> - **훅 활성화 완료**: 11개 훅 커맨드 전부 실페이로드 라이브 테스트(전부 exit 0, ~0.13초) 후 settings.json `"hooks"` 활성. 다음 세션부터 적용.

- 감사일: 2026-08-25
- 감사 범위: 훅 시스템, 오케스트레이터/검증 스크립트, 에이전트·커맨드 유저플로우, 문서 정확성, 테스트
- 감사 방법: 4개 병렬 심층 조사 + 단위테스트 직접 실행 + 주요 스크립트 실제 실행 검증
- 목적: "마상욱 업그레이드 버전" 제작을 위한 사전 진단

---

## 0. 총평

이 시스템은 **"문서상으로는 완성, 실행 계층은 대부분 미완성"** 상태입니다.

- 설계 문서, 에이전트 정의, 커맨드 명세는 방대하고 정교하지만, 이를 연결하는 실행 계층(훅, 오케스트레이터, 검증 파이프라인)은 실제로 동작하지 않습니다.
- 주요 실행 진입점 2개(`orchestrator.sh`, `run_writing_validated.py`)를 직접 실행한 결과 둘 다 작업 시작 전에 즉사합니다.
- 훅 시스템은 `settings.json`의 `"hooks": {}`로 인해 100% 비활성 상태이며, 활성화해도 Claude Code 훅 프로토콜(stdin JSON)을 구현하지 않아 동작할 수 없습니다.
- 실제로 작동하는 것: 단위테스트 97개 중 96개(점수 모듈 수학), 에이전트 정의 문서 자체, run-* 파이프라인 커맨드의 명세 체인.
- 결론: 실제 논문 산출은 에이전트 정의 문서를 Claude가 직접 읽고 수행하는 방식으로 이루어졌고, 자동화 인프라(훅/게이트/검증)는 장식에 가깝습니다.

단위테스트 실측: **97개 중 96 통과, 1 실패** (`test_gra_validator.py::test_calculate_uncertainty_score` — 65 < 70).

---

## 1. 법적 선결 문제 (최우선)

`copyright.md`는 오픈소스 라이선스가 아니라 "All rights reserved" 독점 저작권 고지입니다.

| 행위 | 허용 여부 |
|---|---|
| 시스템 실행, 논문 생성 | 허용 (산출물 저작권은 이용자 귀속) |
| 생성된 논문을 본인 이름으로 출판 | 허용 |
| 시스템 수정("업그레이드 버전" 제작) | **사전 서면 동의 없이 금지** |
| 수정본 배포/재배포/상업적 이용 | **사전 서면 동의 없이 금지** |
| 구조·알고리즘·에이전트 설계·워크플로우 아키텍처 권리 주장 | **금지 (최윤식 귀속)** |

- 저작권자: 최윤식 (연락처: cysinsight@gmail.com, copyright.md 기재)
- 레포에 별도 LICENSE 파일 없음 — copyright.md가 유일한 규율 문서.
- "마상욱 업그레이드 버전" 제작·명명 전에 저작권자의 서면 동의 확보가 필요합니다. 사적 수정이라도 문면상 금지 행위에 해당합니다.

---

## 2. CRITICAL — 시스템이 동작하지 않는 근본 원인

### 2.1 훅 시스템 전체 비활성 + 프로토콜 미구현
- `.claude/settings.json:2` — `"hooks": {}`. 9개 훅 파일 전부 미등록. 정의는 `_disabled_hooks_reference` 아래 사장됨("timeout 문제로 임시 비활성" 주석).
- 9개 훅 파일 전부 stdin JSON을 읽지 않음 — `__main__` 블록이 하드코딩된 테스트 픽스처를 실행. 등록해도 가짜 이벤트로 동작.
- 페이로드 키 오류: `tool_output`/`working_directory` 사용 — 실제 키는 `tool_response`/`cwd`. 항상 빈 값.
- 셸 훅 3개(`pre-stage.sh`/`post-stage.sh`/`hitl-checkpoint.sh`)는 위치 인자 `$1/$2/$3` 의존 — Claude Code는 위치 인자를 전달하지 않음. `post-stage.sh`는 즉시 exit 1로 툴 호출 차단.
- `hitl-checkpoint.sh`의 대화형 `read -p`는 훅 컨텍스트에서 무한루프(EOF 가드 없음, 재현 확인됨).

### 2.2 오케스트레이터 사실상 미구현
- `orchestrator.sh:106-108` — 줄 연속이 `\` 아닌 `\\`로 잘못 생성되어 Stage 1 호출이 구문 파괴, `set -e`로 즉사 (실행 재현됨).
- Stage 2~6은 주석 처리된 no-op인데 마지막 배너는 "✅ All 6 stages completed successfully"를 출력 — 하지 않은 일을 완료로 보고.
- `run_paper_analyzer.py:211-257` — 실제 API 호출은 주석 처리, 입력과 무관하게 양자역학 논문에 대한 하드코딩 문자열 반환. 그마저 자체 검증기(1000단어 요구)에 걸려 실패.
- `run_research_design.py` — "에이전트 실행"이 아니라 `[Variable 1]`, `[Citation]` 플레이스홀더가 가득한 정적 템플릿을 쓰면서 세션 step을 전진시킴.

### 2.3 세션/경로 계약 삼중 불일치
- `path_utils.py:220` — `thesis-output/session.json`을 찾지만 그 파일은 어떤 코드도 생성하지 않음 (실제 위치: `<세션>/00-session/session.json`). `run_writing_validated.py` 실행 시 "No active session found"로 즉사 (재현됨).
- `run_writing_validated.py:76` vs `:213` — 아웃라인을 `03-thesis/`에 쓰고 `_temp/`에서 읽음. Phase 3은 구조적으로 진행 불가.
- `workflow_validator.py:39` — Phase 2 게이트 파일 `paradigm-statement.md`의 유일한 생성자는 테스트 픽스처. 실제 파이프라인에서는 게이트 항상 실패.
- 에이전트 출력 경로에 `<프로젝트>` 세그먼트 없음: 에이전트들은 `thesis-output/_temp/`에 쓰고, HITL 커맨드·검증기는 `<세션 폴더>/` 하위를 읽음. 최소 3개 폴더 레이아웃(에이전트 명세 / `create_folder_structure.py` / `run-literature-review.md`)이 서로 다름.
- 챕터 파일명 3중 불일치: writer `chapter-1-introduction.md` / export-docx `chapter1-introduction.md` / 폴더 스크립트 `05-drafts/chapters/`. `/thesis:export-docx`는 아무것도 못 찾음.
- `thesis-output/.current-working-dir.txt` — MSYS 경로(`/c/Users/...`)로 기록되어 Windows pathlib에서 존재하지 않는 `C:\c\...`로 해석. (감사 중 확인, 수정 필요)

### 2.4 유저플로우 단절 (신규 사용자가 막히는 순서)
1. **첫 체크포인트에서 즉시 단절**: 기본 경로(Mode A) `start.md:73`이 존재하지 않는 `/thesis:set-research-question`으로 안내. 실제 커맨드는 `/thesis:approve-topic`.
2. HITL 번호 체계 2개 공존: SKILL.md/autopilot/resume 계열(Scheme A)과 실제 커맨드 파일(Scheme B)이 충돌 — HITL-3 이중 배정, HITL-8 삼중 배정. autopilot 자동승인이 사용자가 보는 것과 다른 체크포인트를 승인.
3. `/thesis:review-literature`가 존재하지 않는 에이전트 3개(`@methodology-designer` 등)로 인계 안내.
4. Phase 3 진입 불가: `run-writing.md` Step 0이 존재하지 않는 `doctoral-writing` 스킬을 MANDATORY 게이트로 요구.
5. 문서화됐지만 존재하지 않는 커맨드 5개(`set-research-question`, `set-format`, `review-draft`, `journal-search`, `format-manuscript`) + 지원 문서의 유령 커맨드 9개 추가.
6. 존재하지 않는 에이전트 참조: `@literature-analyzer`, `@methodology-tutor`(Mode C/D — 구현 에이전트 전무), `@thesis-integrator`, `@reference-compiler`.
7. Mode E/F 진입점 삼중 정의 상충 (`init.md` vs `start.md` vs `quick-start.md`).

### 2.5 에이전트 레지스트리 오염
- **이중 트리**: 플랫(49개) + 중첩(65개) 두 벌 — 46개 이름 중복 등록. 어느 쪽이 로드될지 비결정적. `AGENT-STRUCTURE-FIX.md`가 미완성 마이그레이션의 증거(원본 삭제 단계 미수행).
- 중복 쌍 중 8개는 내용까지 갈라짐(최대 133줄 차이) — 로드 순서에 따라 동작 달라짐.
- `gap-identifier` 이름 하나에 의미가 다른 에이전트 2종(3파일) 바인딩 — `/thesis:identify-gaps` 비결정적 바인딩.
- `name:` 필드 없는 에이전트 7개(`academic-translator`, `simulation/*` 등) — 호출 불가인데 `/thesis:translate`, `/thesis:autopilot`가 의존.
- Mode E 서브에이전트 체인 전체가 미설치 플러그인 `scientific-skills:*`를 tools로 선언.
- RLM 변형 11종은 등록만 되고 어떤 커맨드도 호출하지 않음.

---

## 3. HIGH — Windows 호환성 (현재 머신에서 치명적)

- `python3` 하드코딩 10+개 커맨드 파일 + settings.json — Windows에서 Microsoft Store 스텁(3.13)으로 해석되거나 실패. 실제 인터프리터는 Anaconda 3.12.7. 다수가 `2>/dev/null || true`로 감싸져 **조용히** 실패.
- macOS 전용 명령: `date -j -f`(BSD) → 소요시간이 유닉스 에포크(~17억 초)로 기록, `stat -f%z`, `open`, `brew install pandoc` 안내, `which`(→ `shutil.which` 필요).
- `bc` 미설치 — 시간 계산 전부 빈 문자열.
- 인코딩: `read_text()`/`open('w')`에 `encoding='utf-8'` 누락 20+곳 — 한국어 Windows(cp949)에서 `UnicodeDecodeError`. 현재는 사용자 환경변수 `PYTHONUTF8=1` 덕에 우연히 동작하는 취약 상태.
- `.gitattributes` 부재 — `core.autocrlf=true`로 `.sh` CRLF 오염 대기 중(`bad interpreter: /bin/bash^M` 예정). 26개 파일의 모드 변경(755→644) 노이즈도 이 때문.
- 하드코딩 macOS 경로 잔존: `/Users/cys/Desktop/...v1` (`test_progressive_compressor.py:42`, README·문서 여러 곳).

---

## 4. MED — 품질 점수 로직 오류

- **pTCS 정의 2개 공존**: validation-checks SKILL.md는 0~1 스케일(임계 0.6, "Probabilistic Truth-Claim Score"), `ptcs_calculator.py`는 0~100(임계 75, "predicted Thesis Confidence Score"). `hitl-checkpoint.sh:111`은 0.6과 비교 — 100점 척도 값이 오면 항상 통과.
- `ptcs_calculator.py:510` — 교차참조 일관성 지표 **역산**: 동일 출처 3회 인용 = 1.0, 상이한 출처 3개 = 0.4. 학술적 근거의 정반대 보상.
- 신뢰도 버킷 경계 구멍(`ptcs_calculator.py:424-427`): 70.5, 85.5 점수는 어느 버킷에도 안 들어가 합계 불일치.
- 게이트가 실패할 수 없음: `gate-automation.py` — 표절 점수 8.7 하드코딩(placeholder), import 실패 시 85점 대체. fail-open 설계.
- `srcs_evaluator.py` — argparse 없음: `--session-dir` 플래그를 경로로 받아 `scripts/--session-dir/` 폴더에 리포트 오기록(실제 사고 흔적 커밋됨). 클레임 0건이어도 exit 0.
- `retry-enforcer.py` — 산문에서 'error:', 'timeout' 부분 문자열 검색으로 실패 판정 — 문헌검토 본문이 오탐 유발. 게다가 키 오류(#2.1)로 항상 "Output too short" → 에이전트당 3회 재시도 + `time.sleep(5)` 블로킹.
- 검증 토글 무력: `enable-validation.sh`는 서브셸에 export하고 죽음, 저장한 `validation.json`은 아무도 읽지 않음, 진입점은 `fail_fast=True` 하드코딩.
- 훅 상태 파일 전부 write-only: `progress.json`, `metrics/*.json`, 리뷰 JSON — 읽는 코드 0곳. resume/progress의 영속성 근거 없음.

---

## 5. 문서 대 실제 불일치

| 문서 주장 | 실제 |
|---|---|
| 에이전트 61개 | 고유 이름 57개 (파일은 116개 — 중복 포함) |
| 커맨드 46개 | 41개 (차이 5 = 문서화됐지만 미생성된 커맨드 수와 일치) |
| 스크립트 52개 | 실제 47개 (junk 폴더·백업 파일 포함 계수) |
| 품질 게이트 4개 | 정확 (단, PHASE_GATES 5개 별도 존재) |
| `cd Dissertation-system-main-v4` (README:42) | 폴더명은 v5 — 복붙 즉시 실패 |
| 단위/통합/E2E 테스트 | 단위만 존재. `integration/`=계획서 1장, `e2e/`=**부재**, validation 테스트 2개는 `.bak`으로 비활성 |
| `pip install -e ".[dev]"` | 빈 배포판 설치(패키지 정의 없음) — 테스트는 자체 sys.path 주입이라 설치 불필요 |
| USER_MANUAL의 `/thesis:start paper-upload` | 존재하지 않는 모드 (정답: `/thesis:start-paper-upload`) |
| 버전 표기 | README v5 / pyproject 1.0.0 / 테스트 기대값 2.3.0 — 3종 불일치 |
| USER_MANUAL 문서화율 | 41개 커맨드 중 22개만 문서화(54%) |

기타: `.DS_Store` 10개(비추적, 무해), `.claude/agents/`에 비에이전트 문서 5개 오염, 빈 커맨드 폴더 3개, `tests/unit/validation/tests/` 재귀 오복사 트리, `init_session.py.backup/.old` 커밋됨.

---

## 6. 우선순위 수정 로드맵

### P0 — 선결 (이것 없이는 진행 불가)
1. **저작권자 서면 동의 확보** (최윤식, cysinsight@gmail.com) — 수정·파생판 제작 허가.
2. 방향 결정: (a) 실행 계층을 진짜로 구현하는 "실동작 v6" vs (b) 에이전트 정의 중심의 "프롬프트 라이브러리"로 재정의하고 죽은 인프라 제거. 공수 차이 큼.

### P1 — 시스템을 실제로 돌게 만드는 최소 수정 (方向 (a) 선택 시)
1. `start.md:73` → `/thesis:approve-topic` (한 줄, 최대 효과).
2. HITL 번호 Scheme B로 통일 (7개 파일 수정).
3. 에이전트 이중 트리 해소: diff-merge 후 한쪽 삭제, `name:` 누락 7개 보정, `gap-identifier` 개명.
4. 세션 경로 단일화: `<세션 폴더>` 세그먼트를 모든 에이전트/커맨드/스크립트에 관철, 마커 파일 계약 통일, 챕터 파일명 표준화.
5. `orchestrator.sh` `\\` → `\`, Stage 2-6 정직화(SIMULATED 표기 또는 구현).
6. Windows 호환: `python3` → 명시 경로 또는 `python`, `date -j`/`stat -f`/`bc` 제거, `encoding='utf-8'` 전면 추가, `.gitattributes`(`*.sh text eol=lf`) 추가.
7. 훅: 재활성화한다면 stdin JSON 파싱 + `tool_response`/`cwd` 키 + 비대화형화 전면 재작성. 아니면 훅 폴더 제거하고 문서에서 자동 검증 주장 삭제.
8. `doctoral-writing` 스킬 생성 또는 게이트 해제.

### P2 — 품질·신뢰성
1. pTCS 정의 단일화(0-100, 임계 75 권장), 교차참조 지표 역산 수정, 버킷 경계 수정.
2. 게이트 fail-closed 전환(placeholder 점수 제거), `srcs_evaluator.py` argparse + 0건 시 exit≠0.
3. retry-enforcer 삭제 또는 `{"decision":"block"}` 프로토콜로 재작성.
4. 실패 단위테스트 1건 수정, `.bak` 테스트 복원, junk 정리(`--session-dir/`, `__pycache__`, 백업 파일, 재귀 테스트 트리, 빈 폴더).
5. README/USER_MANUAL 수치·경로·모드 표 전면 재계수, v4→v5, 버전 3종 통일.
6. 유령 커맨드/에이전트 참조 14곳 정리.

---

## 7. 실제로 건전한 부분 (보존 가치)

- 점수 모듈 수학(`ptcs_calculator`, `srcs_evaluator`, `dual_confidence_system`) — 단위테스트 96개 통과, import 청정. 파이프라인 연결만 안 됨.
- 에이전트 정의 문서 자체의 품질 — 역할·입출력 명세 상세.
- run-* 파이프라인 커맨드의 단계 체인 명세 — 일관됨.
- USER_MANUAL의 커맨드 참조 22개 전부 실존(유령 1건 제외).
- 단위테스트의 sys.path 주입 전략 — 설치 없이 이식 가능.
