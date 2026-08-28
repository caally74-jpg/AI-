#!/usr/bin/env python3
"""Generic Mode E stage runner (Stages 1-6) with real LLM-backed execution.

Each stage loads its expert agent definition (.claude/agents/thesis/phase0/
subagents/*.md) at runtime, uses the definition body as the system prompt,
builds a user prompt from the paper text and/or prior stage outputs, and
generates the stage output via llm_client.generate().

Stage map:
    1  paper-analyzer        -> paper-deep-analysis.md
    2  paper-gap-identifier  -> research-gaps.md
    3  hypothesis-generator  -> hypotheses.md
    4  design-proposer       -> research-design.md
    5  feasibility-assessor  -> feasibility-assessment.md
    6  proposal-integrator   -> integrated-proposal.md

Outputs are written under <session-dir>/00-paper-based-design/ and progress
is recorded in stage-status.json in the same directory.

Usage:
    python run_stage.py --stage N --session-dir PATH [--paper PATH]

Exit codes:
    0  success
    1  input/validation error (missing inputs, output too short, API failure)
    2  LLM unavailable (no ANTHROPIC_API_KEY / anthropic package)
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from llm_client import (  # noqa: E402
    LLMGenerationError,
    LLMUnavailableError,
    generate,
    get_model,
    is_llm_available,
)

# Repo root: scripts -> thesis-orchestrator -> skills -> .claude -> <root>
REPO_ROOT = SCRIPT_DIR.parents[3]
AGENT_DIR = REPO_ROOT / ".claude" / "agents" / "thesis" / "phase0" / "subagents"
DEFAULT_PAPER_DIR = REPO_ROOT / "user-resource" / "uploaded-papers"

OUTPUT_SUBDIR = "00-paper-based-design"
STATUS_FILE = "stage-status.json"

MIN_WORDS = 500          # minimum output length (whitespace-split words)
MAX_INPUT_CHARS = 150_000  # per input document cap fed into the prompt

PAPER_TEXT_SUFFIXES = (".txt", ".md", ".markdown")
PAPER_SUFFIXES = PAPER_TEXT_SUFFIXES + (".pdf",)

STAGES = {
    1: {
        "name": "paper-analyzer",
        "title": "논문 심층 분석 (Paper Deep Analysis)",
        "agent_file": "paper-analyzer.md",
        "output": "paper-deep-analysis.md",
        "inputs": [],
        "task": (
            "아래에 첨부된 선행연구 논문 전문을 4개 프레임워크(1. 연구 맥락, "
            "2. 방법론 평가, 3. 결과 종합, 4. 비판적 평가)로 박사급 수준에서 "
            "심층 분석하십시오. 단순 요약이 아닌 비판적 분석을 수행하고, 모든 "
            "주장에 근거(가능한 경우 페이지 번호)를 제시하십시오. 출력은 완결된 "
            "마크다운 문서 하나(`# Deep Analysis: ...`로 시작)여야 하며, 분량은 "
            "3,000단어 이상을 목표로 합니다."
        ),
    },
    2: {
        "name": "paper-gap-identifier",
        "title": "연구 갭 식별 (Research Gap Identification)",
        "agent_file": "paper-gap-identifier.md",
        "output": "research-gaps.md",
        "inputs": ["paper-deep-analysis.md"],
        "task": (
            "아래 Stage 1 논문 심층 분석 결과를 바탕으로 5가지 유형(이론적, "
            "방법론적, 맥락적, 실무적, 통합적)의 연구 갭을 전략적으로 식별하고 "
            "각 갭의 중요도/실행가능성 기준 우선순위를 매기십시오. 출력은 완결된 "
            "마크다운 문서 하나여야 합니다."
        ),
    },
    3: {
        "name": "hypothesis-generator",
        "title": "가설 생성 (Hypothesis Generation)",
        "agent_file": "hypothesis-generator.md",
        "output": "hypotheses.md",
        "inputs": ["paper-deep-analysis.md", "research-gaps.md"],
        "task": (
            "아래 논문 분석(Stage 1)과 연구 갭 식별 결과(Stage 2)를 바탕으로 "
            "명확하고 검증 가능한 새로운 연구 가설들을 도출하고 CTOSF 기준 "
            "(Clear, Testable, Original, Significant, Feasible)으로 각 가설을 "
            "평가하십시오. 출력은 완결된 마크다운 문서 하나여야 합니다."
        ),
    },
    4: {
        "name": "design-proposer",
        "title": "연구 설계 제안 (Research Design Proposal)",
        "agent_file": "design-proposer.md",
        "output": "research-design.md",
        "inputs": ["research-gaps.md", "hypotheses.md"],
        "task": (
            "아래 연구 갭(Stage 2)과 가설(Stage 3)을 바탕으로 상세한 연구 설계를 "
            "제안하십시오. 양적/질적/혼합연구 관점에서 적합한 설계를 비교·선택하고, "
            "표본, 측정, 자료수집, 분석 방법을 구체적으로 제시하십시오. 출력은 "
            "완결된 마크다운 문서 하나여야 합니다."
        ),
    },
    5: {
        "name": "feasibility-assessor",
        "title": "타당성 평가 (Feasibility Assessment)",
        "agent_file": "feasibility-assessor.md",
        "output": "feasibility-assessment.md",
        "inputs": ["hypotheses.md", "research-design.md"],
        "task": (
            "아래 가설(Stage 3)과 연구 설계(Stage 4)에 대해 자원, 시간, 윤리, "
            "위험 측면에서 실행가능성을 평가하고 완화 전략을 제시하십시오. 출력은 "
            "완결된 마크다운 문서 하나여야 합니다."
        ),
    },
    6: {
        "name": "proposal-integrator",
        "title": "제안서 통합 (Proposal Integration)",
        "agent_file": "proposal-integrator.md",
        "output": "integrated-proposal.md",
        "inputs": [
            "paper-deep-analysis.md",
            "research-gaps.md",
            "hypotheses.md",
            "research-design.md",
            "feasibility-assessment.md",
        ],
        "task": (
            "아래 Stage 1-5의 모든 산출물을 하나의 완결된 통합 연구 제안서로 "
            "통합하십시오. 서론(연구 배경/갭), 연구 가설, 연구 설계/방법론, "
            "실행가능성 및 윤리, 기대 기여를 논리적으로 연결된 단일 문서로 "
            "작성하십시오. 출력은 완결된 마크다운 문서 하나여야 합니다."
        ),
    },
}


def _configure_stdio() -> None:
    """Force UTF-8 stdout/stderr so Korean output survives on Windows."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def log(message: str) -> None:
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}")


def strip_frontmatter(text: str) -> str:
    """Remove YAML frontmatter (--- ... ---) and return the body."""
    if text.startswith("---"):
        lines = text.splitlines(keepends=True)
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                return "".join(lines[idx + 1:]).lstrip("\n")
    return text


def load_agent_system_prompt(stage: int) -> str:
    """Read a stage's agent definition and return its body as system prompt."""
    agent_path = AGENT_DIR / STAGES[stage]["agent_file"]
    if not agent_path.exists():
        raise FileNotFoundError(
            f"에이전트 정의 파일을 찾을 수 없습니다: {agent_path}"
        )
    text = agent_path.read_text(encoding="utf-8")
    body = strip_frontmatter(text).strip()
    if not body:
        raise ValueError(f"에이전트 정의가 비어 있습니다: {agent_path}")
    return body


def _truncate(text: str, label: str) -> str:
    if len(text) <= MAX_INPUT_CHARS:
        return text
    log(
        f"주의: {label} 길이가 {len(text):,}자여서 "
        f"{MAX_INPUT_CHARS:,}자로 잘라서 사용합니다."
    )
    return text[:MAX_INPUT_CHARS] + "\n\n[... 이하 생략 (입력 길이 제한) ...]"


def extract_paper_text(paper_path: Path) -> str:
    """Read paper content (.txt/.md directly, .pdf via pypdf/PyPDF2)."""
    suffix = paper_path.suffix.lower()

    if suffix in PAPER_TEXT_SUFFIXES:
        return paper_path.read_text(encoding="utf-8", errors="replace")

    if suffix == ".pdf":
        reader_cls = None
        try:
            from pypdf import PdfReader as reader_cls  # type: ignore
        except ImportError:
            try:
                from PyPDF2 import PdfReader as reader_cls  # type: ignore
            except ImportError:
                reader_cls = None

        if reader_cls is None:
            raise RuntimeError(
                "PDF 텍스트 추출 라이브러리(pypdf)가 설치되어 있지 않습니다. "
                "`pip install pypdf`를 실행하거나, 논문을 .txt/.md 파일로 "
                "변환하여 --paper 옵션으로 다시 제공해 주세요."
            )

        reader = reader_cls(str(paper_path))
        pages = []
        for page_num, page in enumerate(reader.pages, 1):
            page_text = page.extract_text() or ""
            pages.append(f"\n\n--- Page {page_num} ---\n\n{page_text}")
        text = "".join(pages)
        if not text.strip():
            raise RuntimeError(
                f"PDF에서 텍스트를 추출하지 못했습니다: {paper_path}\n"
                "스캔본(이미지) PDF일 수 있습니다. 논문을 .txt/.md 파일로 "
                "변환하여 --paper 옵션으로 제공해 주세요."
            )
        return text

    raise RuntimeError(
        f"지원하지 않는 논문 파일 형식입니다: {paper_path.suffix}\n"
        "지원 형식: .pdf, .txt, .md — 논문을 해당 형식으로 변환해 주세요."
    )


def find_paper(paper_arg: str = None) -> Path:
    """Resolve the paper path from --paper or user-resource/uploaded-papers/."""
    if paper_arg:
        paper_path = Path(paper_arg)
        if not paper_path.exists():
            raise FileNotFoundError(f"논문 파일을 찾을 수 없습니다: {paper_path}")
        return paper_path

    if DEFAULT_PAPER_DIR.is_dir():
        candidates = [
            p for p in DEFAULT_PAPER_DIR.iterdir()
            if p.is_file() and p.suffix.lower() in PAPER_SUFFIXES
        ]
        if candidates:
            candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            return candidates[0]

    raise FileNotFoundError(
        "분석할 논문을 찾을 수 없습니다. --paper 옵션으로 논문 경로를 "
        f"지정하거나, {DEFAULT_PAPER_DIR} 에 논문(.pdf/.txt/.md)을 "
        "업로드해 주세요."
    )


def build_user_prompt(stage: int, output_dir: Path, paper_arg: str = None) -> str:
    """Build the stage's user prompt (task + input documents)."""
    spec = STAGES[stage]
    sections = [spec["task"]]

    if stage == 1:
        paper_path = find_paper(paper_arg)
        log(f"논문 파일: {paper_path}")
        paper_text = extract_paper_text(paper_path)
        log(f"논문 텍스트 추출 완료: {len(paper_text):,}자")
        sections.append(
            f"## 입력 논문 ({paper_path.name})\n\n"
            + _truncate(paper_text, "논문 텍스트")
        )
    else:
        missing = [
            name for name in spec["inputs"]
            if not (output_dir / name).exists()
        ]
        if missing:
            raise FileNotFoundError(
                f"Stage {stage} 실행에 필요한 이전 단계 산출물이 없습니다: "
                f"{', '.join(missing)}\n"
                f"먼저 이전 Stage를 실행하세요 (경로: {output_dir})."
            )
        for name in spec["inputs"]:
            content = (output_dir / name).read_text(
                encoding="utf-8", errors="replace"
            )
            sections.append(
                f"## 이전 단계 산출물: {name}\n\n"
                + _truncate(content, name)
            )

    sections.append(
        "출력 규칙: 설명이나 사족 없이 최종 마크다운 문서 본문만 출력하십시오."
    )
    return "\n\n---\n\n".join(sections)


def validate_output(content: str, stage: int) -> None:
    """Fail if the generated output is too short (< MIN_WORDS words)."""
    word_count = len(content.split())
    if word_count < MIN_WORDS:
        raise ValueError(
            f"Stage {stage} 출력이 너무 짧습니다: {word_count}단어 "
            f"(최소 {MIN_WORDS}단어). 생성이 불완전한 것으로 판단되어 "
            "저장하지 않고 실패 처리합니다."
        )
    log(f"출력 검증 통과: {word_count:,}단어 (최소 {MIN_WORDS}단어)")


def update_stage_status(output_dir: Path, stage: int, output_file: str,
                        word_count: int) -> None:
    """Record stage completion in stage-status.json."""
    status_path = output_dir / STATUS_FILE
    status = {}
    if status_path.exists():
        try:
            status = json.loads(status_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            status = {}

    stages = status.setdefault("stages", {})
    stages[str(stage)] = {
        "name": STAGES[stage]["name"],
        "output": output_file,
        "words": word_count,
        "model": get_model(),
        "completed_at": datetime.now().isoformat(timespec="seconds"),
    }
    status["updated_at"] = datetime.now().isoformat(timespec="seconds")

    status_path.write_text(
        json.dumps(status, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def run_stage(stage: int, session_dir: Path, paper_arg: str = None) -> Path:
    """Execute one Mode E stage. Returns the output file path."""
    spec = STAGES[stage]

    log("=" * 70)
    log(f"Stage {stage}: {spec['title']}")
    log(f"에이전트: {spec['name']} / 모델: {get_model()}")
    log("=" * 70)

    output_dir = session_dir / OUTPUT_SUBDIR
    output_dir.mkdir(parents=True, exist_ok=True)

    system_prompt = load_agent_system_prompt(stage)
    log(f"에이전트 정의 로드 완료: {spec['agent_file']} "
        f"({len(system_prompt):,}자)")

    user_prompt = build_user_prompt(stage, output_dir, paper_arg)

    log("LLM 생성 시작 (수 분이 걸릴 수 있습니다)...")
    content = generate(user_prompt, system=system_prompt)
    log(f"LLM 생성 완료: {len(content):,}자")

    validate_output(content, stage)

    output_path = output_dir / spec["output"]
    output_path.write_text(content, encoding="utf-8")
    log(f"산출물 저장: {output_path}")

    update_stage_status(output_dir, stage, spec["output"], len(content.split()))

    return output_path


def main(argv: list[str] = None) -> int:
    _configure_stdio()

    parser = argparse.ArgumentParser(
        description="Mode E stage runner (Stages 1-6, LLM-backed)"
    )
    parser.add_argument("--stage", type=int, required=True,
                        choices=sorted(STAGES.keys()),
                        help="Stage number (1-6)")
    parser.add_argument("--session-dir", required=True,
                        help="Session directory (thesis-output/<slug>/)")
    parser.add_argument("--paper", default=None,
                        help="Paper file path (Stage 1; default: "
                             "user-resource/uploaded-papers/ 최신 파일)")
    args = parser.parse_args(argv)

    # Preflight: no API access -> exit 2 before touching anything else.
    available, reason = is_llm_available()
    if not available:
        print(reason, file=sys.stderr)
        return 2

    session_dir = Path(args.session_dir)
    if not session_dir.is_dir():
        print(f"세션 디렉토리를 찾을 수 없습니다: {session_dir}",
              file=sys.stderr)
        return 1

    try:
        run_stage(args.stage, session_dir, args.paper)
    except LLMUnavailableError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except (LLMGenerationError, FileNotFoundError, RuntimeError,
            ValueError) as exc:
        print(f"Stage {args.stage} 실패: {exc}", file=sys.stderr)
        return 1

    log(f"Stage {args.stage} 완료")
    return 0


if __name__ == "__main__":
    sys.exit(main())
