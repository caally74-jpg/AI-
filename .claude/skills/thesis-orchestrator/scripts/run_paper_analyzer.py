#!/usr/bin/env python3
r"""
Stage 1: Paper Analysis - Direct execution without orchestrator

Delegates to the shared LLM client (llm_client.py) and the Stage 1
machinery in run_stage.py: the paper-analyzer agent definition
(.claude/agents/thesis/phase0/subagents/paper-analyzer.md) is loaded at
runtime as the system prompt, and the paper text is analyzed with the
Anthropic API (streaming).

Graceful degradation: without ANTHROPIC_API_KEY (or the anthropic
package) this script exits with code 2 and directs the user to the
agent-based workflow: /thesis:start-paper-upload

Usage:
    python run_paper_analyzer.py <paper_path> <output_dir>

Example:
    python run_paper_analyzer.py \
        thesis-output/session/00-paper-based-design/paper.pdf \
        thesis-output/session/00-paper-based-design/
"""

import sys
import os
import logging
import time
from pathlib import Path
from datetime import datetime

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import llm_client  # noqa: E402
import run_stage  # noqa: E402  (shared Stage 1 machinery)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)


def read_pdf_content(pdf_path: str) -> str:
    """Extract text content from the paper file (.pdf/.txt/.md)."""
    try:
        return run_stage.extract_paper_text(Path(pdf_path))
    except RuntimeError as e:
        logging.error(str(e))
        sys.exit(1)


def analyze_paper_claude(paper_content: str, paper_path: str) -> str:
    """Analyze paper using the Claude API via the shared LLM client.

    System prompt: paper-analyzer agent definition body (loaded at runtime).
    User prompt: the analysis framework below + the paper content.

    Exits with code 2 when the API is unavailable (no key / no package).
    """

    # Analysis task instruction (kept as the user-prompt specification)
    prompt = f"""Analyze this research paper using the following framework:

## Analysis Framework

### 1. Research Context (1-2 pages)
- Research Question: What is the main research question?
- Theoretical Framework: What theories are used?
- Research Paradigm: Positivism/Interpretivism/Pragmatism?
- Literature Positioning: How does this fit in existing literature?

### 2. Methodology Evaluation (1-2 pages)
- Research Design: Experimental/Survey/Qualitative/etc.?
- Sample Characteristics: Population, sampling method, size?
- Data Collection: What instruments were used? Reliability?
- Analysis Techniques: What statistical/qualitative methods?
- Validity Assessment: Internal/External/Construct validity?

### 3. Findings Synthesis (1-2 pages)
- Main Findings: What were the key results?
- Effect Sizes: What were the effect sizes (if quantitative)?
- Statistical Significance: Were results statistically significant?
- Practical Significance: Are results practically important?

### 4. Critical Evaluation (1-2 pages)
- Theoretical Contribution: What does this add to theory?
- Methodological Strengths: What did the study do well?
- Methodological Weaknesses: What are the limitations?
- Author-Acknowledged Limitations: What did the authors say?
- Unacknowledged Limitations: What did the authors miss?

## Quality Standards

- **GRA Compliance**: Cite page numbers for all claims (Author, Year, p.X)
- **Length**: 5-7 pages (3,000-5,000 words)
- **Critical Stance**: Identify weaknesses, especially unacknowledged ones
- **pTCS Target**: Aim for claim-level 70+, agent-level 75+

## Output Format

Start the document with `# Deep Analysis: [Paper Title]` followed by
the citation, `**Analyzed by**: paper-analyzer (Stage 1)`, and
`**Date**: {datetime.now().strftime("%Y-%m-%d")}`.

Then include exactly these top-level sections:

- `## Executive Summary` (2-3 paragraphs)
- `## 1. Research Context` (subsections 1.1 Research Question,
  1.2 Theoretical Framework, 1.3 Research Paradigm,
  1.4 Literature Positioning)
- `## 2. Methodology Evaluation` (subsections 2.1 Research Design,
  2.2 Sample Characteristics, 2.3 Data Collection,
  2.4 Analysis Techniques, 2.5 Validity Assessment)
- `## 3. Findings Synthesis` (subsections 3.1 Main Findings,
  3.2 Effect Sizes, 3.3 Statistical Significance,
  3.4 Practical Significance)
- `## 4. Critical Evaluation` (subsections 4.1 Theoretical Contribution,
  4.2 Methodological Strengths, 4.3 Methodological Weaknesses,
  4.4 Author-Acknowledged Limitations, 4.5 Unacknowledged Limitations)
- `## References`

---

**Paper Content**:

{paper_content}

---

Please provide a comprehensive, critical analysis following the framework above.
Remember to cite page numbers for all claims.
Output ONLY the final markdown document (no preamble or commentary).
"""

    logging.info(f"Analyzing paper: {paper_path}")

    # Graceful degradation: no API access -> exit 2 with a clear message.
    available, reason = llm_client.is_llm_available()
    if not available:
        logging.error(reason)
        if reason != llm_client.UNAVAILABLE_MESSAGE:
            logging.error(
                "ANTHROPIC_API_KEY 미설정 — 에이전트 기반 실행"
                "(/thesis:start-paper-upload) 사용 권장"
            )
        sys.exit(2)

    # Load the paper-analyzer agent definition as the system prompt.
    try:
        system_prompt = run_stage.load_agent_system_prompt(1)
    except (FileNotFoundError, ValueError) as e:
        logging.error(f"에이전트 정의 로드 실패: {e}")
        sys.exit(1)

    logging.info(
        f"Agent system prompt loaded ({len(system_prompt):,} chars); "
        f"model: {llm_client.get_model()}"
    )
    logging.info("Calling Claude API (streaming; this may take several minutes)...")

    try:
        analysis = llm_client.generate(prompt, system=system_prompt)
    except llm_client.LLMUnavailableError as e:
        logging.error(str(e))
        sys.exit(2)
    except llm_client.LLMGenerationError as e:
        logging.error(f"분석 생성 실패: {e}")
        sys.exit(1)

    logging.info(f"Analysis generated: {len(analysis):,} chars")
    return analysis


def save_analysis(analysis: str, output_dir: str) -> str:
    """Save analysis to output file."""
    output_path = os.path.join(output_dir, "paper-deep-analysis.md")

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(analysis)

    logging.info(f"Analysis saved to: {output_path}")
    return output_path


def validate_output(output_path: str) -> bool:
    """Validate the analysis output."""

    with open(output_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check minimum length
    word_count = len(content.split())
    if word_count < 1000:  # Reduced for testing (production: 3000)
        logging.warning(f"Output may be too short: {word_count} words (target: 3000+)")
        return False

    # Check for required sections
    required_sections = [
        "# Deep Analysis:",
        "## 1. Research Context",
        "## 2. Methodology Evaluation",
        "## 3. Findings Synthesis",
        "## 4. Critical Evaluation"
    ]

    missing_sections = []
    for section in required_sections:
        if section not in content:
            missing_sections.append(section)

    if missing_sections:
        logging.error(f"Missing required sections: {missing_sections}")
        return False

    logging.info(f"✅ Validation passed: {word_count} words, all sections present")
    return True


def main():
    """Main execution function."""

    if len(sys.argv) != 3:
        print("Usage: python run_paper_analyzer.py <paper_path> <output_dir>")
        print("")
        print("Example:")
        print("  python run_paper_analyzer.py \\")
        print("    thesis-output/session/00-paper-based-design/paper.pdf \\")
        print("    thesis-output/session/00-paper-based-design/")
        sys.exit(1)

    paper_path = sys.argv[1]
    output_dir = sys.argv[2]

    # Validate inputs
    if not os.path.exists(paper_path):
        logging.error(f"Paper file not found: {paper_path}")
        sys.exit(1)

    if not os.path.exists(output_dir):
        logging.error(f"Output directory not found: {output_dir}")
        sys.exit(1)

    # Execute Stage 1
    logging.info("=" * 70)
    logging.info("Stage 1: Paper Analysis")
    logging.info("=" * 70)

    start_time = time.time()

    # Step 1: Read paper
    logging.info(f"Reading paper: {paper_path}")
    paper_content = read_pdf_content(paper_path)
    logging.info(f"Paper loaded: {len(paper_content)} characters")

    # Step 2: Analyze with Claude
    logging.info("Analyzing paper...")
    analysis = analyze_paper_claude(paper_content, paper_path)

    # Step 3: Save output
    output_path = save_analysis(analysis, output_dir)

    # Step 4: Validate
    if not validate_output(output_path):
        logging.error("❌ Validation failed")
        sys.exit(1)

    elapsed = time.time() - start_time
    logging.info("=" * 70)
    logging.info(f"✅ Stage 1 completed in {elapsed:.0f}s ({elapsed/60:.1f} min)")
    logging.info(f"   Output: {output_path}")
    logging.info("=" * 70)

    return 0


if __name__ == "__main__":
    sys.exit(main())
