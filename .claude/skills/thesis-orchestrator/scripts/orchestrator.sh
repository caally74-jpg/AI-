#!/bin/bash
#
# Mode E Orchestrator - Sequential execution without context overhead
#
# Runs all 6 Mode E stages via run_stage.py (real LLM-backed execution
# using the anthropic SDK; each stage loads its expert agent definition
# from .claude/agents/thesis/phase0/subagents/ as the system prompt).
#
# Usage:
#   ./orchestrator.sh <output_dir> <paper_path>
#
# Example:
#   ./orchestrator.sh \
#     thesis-output/quantum-mechanics-and-human-free-will-2026-01-28 \
#     user-resource/uploaded-papers/paper.pdf
#
# Exit codes:
#   0 - all stages completed
#   1 - a stage failed (validation or API error)
#   2 - LLM unavailable (ANTHROPIC_API_KEY not set / anthropic not installed)
#
# Author: Claude Code
# Version: 2.0.0
# Date: 2026-08-25
#

set -e  # Exit on error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check arguments
if [ $# -lt 2 ]; then
    echo "Usage: $0 <output_dir> <paper_path>"
    echo ""
    echo "Example:"
    echo "  $0 thesis-output/session-2026-01-28 user-resource/paper.pdf"
    exit 1
fi

OUTPUT_DIR="$1"
PAPER_PATH="$2"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN="$(command -v python || command -v python3)"

if [ -z "$PYTHON_BIN" ]; then
    echo -e "${RED}Error: python not found on PATH${NC}"
    exit 1
fi

# Track which stage failed (if any)
FAILED_STAGE=""

# ============================================================================
# Preflight: LLM availability check (BEFORE creating any directories)
# ============================================================================

if ! "$PYTHON_BIN" "$SCRIPT_DIR/llm_client.py" --check; then
    echo ""
    echo "╔═══════════════════════════════════════════════════════════════╗"
    echo "║  ❌ LLM 실행 불가 - 워크플로우를 시작하지 않습니다            ║"
    echo "╠═══════════════════════════════════════════════════════════════╣"
    echo "║  ANTHROPIC_API_KEY 미설정 (또는 anthropic 패키지 미설치)      ║"
    echo "║                                                               ║"
    echo "║  해결 방법:                                                   ║"
    echo "║  1. export ANTHROPIC_API_KEY=... 후 재실행                    ║"
    echo "║  2. 또는 에이전트 기반 실행 사용 (권장):                      ║"
    echo "║     /thesis:start-paper-upload                                ║"
    echo "╚═══════════════════════════════════════════════════════════════╝"
    echo ""
    exit 2
fi

# Validate inputs
if [ ! -d "$OUTPUT_DIR" ]; then
    echo -e "${RED}Error: Output directory not found: $OUTPUT_DIR${NC}"
    exit 1
fi

if [ ! -f "$PAPER_PATH" ]; then
    echo -e "${RED}Error: Paper file not found: $PAPER_PATH${NC}"
    exit 1
fi

# Setup logging
LOG_FILE="$OUTPUT_DIR/00-session/progress.log"
mkdir -p "$(dirname "$LOG_FILE")"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1" | tee -a "$LOG_FILE"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1" | tee -a "$LOG_FILE"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1" | tee -a "$LOG_FILE"
}

log_stage() {
    echo -e "${YELLOW}[STAGE $1]${NC} $2" | tee -a "$LOG_FILE"
}

# Run one stage via run_stage.py; on failure print the honest failure
# banner and exit with the stage's exit code.
run_stage() {
    local stage_num="$1"
    shift

    local rc=0
    "$PYTHON_BIN" "$SCRIPT_DIR/run_stage.py" \
        --stage "$stage_num" \
        --session-dir "$OUTPUT_DIR" \
        "$@" || rc=$?

    if [ $rc -ne 0 ]; then
        FAILED_STAGE="$stage_num"
        echo ""
        echo "╔═══════════════════════════════════════════════════════════════╗"
        echo "║  ❌ WORKFLOW FAILED at Stage $stage_num"
        echo "╠═══════════════════════════════════════════════════════════════╣"
        echo "║  Stage $stage_num did NOT produce a valid output (exit $rc)."
        echo "║  Earlier stage outputs (if any) are preserved in:             ║"
        echo "║     $OUTPUT_DIR/00-paper-based-design/"
        echo "║                                                               ║"
        echo "║  세부 오류는 위 로그를 확인하세요. API 키/네트워크 문제라면   ║"
        echo "║  해결 후 같은 명령으로 재실행하거나, 에이전트 기반 실행       ║"
        echo "║  (/thesis:start-paper-upload)을 사용하세요.                   ║"
        echo "╚═══════════════════════════════════════════════════════════════╝"
        echo ""
        log_error "Stage $stage_num failed (exit $rc) - workflow aborted"
        exit $rc
    fi
}

# Print banner
echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                                                               ║"
echo "║         Mode E: Paper-Based Research Design Workflow         ║"
echo "║                                                               ║"
echo "╠═══════════════════════════════════════════════════════════════╣"
echo "║  Output Directory: $(basename "$OUTPUT_DIR")"
echo "║  Paper: $(basename "$PAPER_PATH")"
echo "║  Execution: Sequential (6 stages, LLM-backed)"
echo "║  Expected Duration: 30-90 minutes"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

log_info "Orchestrator started"
log_info "Output directory: $OUTPUT_DIR"
log_info "Paper path: $PAPER_PATH"
log_info "Python: $PYTHON_BIN"

START_TIME=$(date +%s)

# ============================================================================
# Stage 1: Paper Analysis (10-15 min)
# ============================================================================

log_stage "1" "Paper Analysis (10-15 min)"
STAGE_START=$(date +%s)

run_stage 1 --paper "$PAPER_PATH"

STAGE_END=$(date +%s)
log_success "Stage 1 completed in $((STAGE_END - STAGE_START))s"
echo ""

# ============================================================================
# Stage 2: Gap Identification (8-12 min)
# ============================================================================

log_stage "2" "Gap Identification (8-12 min)"
STAGE_START=$(date +%s)

run_stage 2

STAGE_END=$(date +%s)
log_success "Stage 2 completed in $((STAGE_END - STAGE_START))s"
echo ""

# ============================================================================
# Stage 3: Hypothesis Generation (15-20 min)
# ============================================================================

log_stage "3" "Hypothesis Generation (15-20 min)"
STAGE_START=$(date +%s)

run_stage 3

STAGE_END=$(date +%s)
log_success "Stage 3 completed in $((STAGE_END - STAGE_START))s"
echo ""

# ============================================================================
# Stage 4: Research Design Proposal (20-30 min)
# ============================================================================

log_stage "4" "Research Design Proposal (20-30 min)"
STAGE_START=$(date +%s)

run_stage 4

STAGE_END=$(date +%s)
log_success "Stage 4 completed in $((STAGE_END - STAGE_START))s"
echo ""

# ============================================================================
# Stage 5: Feasibility Assessment (5-8 min)
# ============================================================================

log_stage "5" "Feasibility Assessment (5-8 min)"
STAGE_START=$(date +%s)

run_stage 5

STAGE_END=$(date +%s)
log_success "Stage 5 completed in $((STAGE_END - STAGE_START))s"
echo ""

# ============================================================================
# Stage 6: Proposal Integration (5-10 min)
# ============================================================================

log_stage "6" "Proposal Integration (5-10 min)"
STAGE_START=$(date +%s)

run_stage 6

STAGE_END=$(date +%s)
log_success "Stage 6 completed in $((STAGE_END - STAGE_START))s"
echo ""

# ============================================================================
# Calculate total time
# ============================================================================

END_TIME=$(date +%s)
TOTAL_DURATION=$((END_TIME - START_TIME))
TOTAL_MINUTES=$(awk "BEGIN {printf \"%.1f\", $TOTAL_DURATION/60}")

log_info "All stages completed successfully"
log_info "Total time: ${TOTAL_DURATION}s ($TOTAL_MINUTES min)"

# ============================================================================
# HITL-1 Checkpoint: Present results to user
# ============================================================================

echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                                                               ║"
echo "║              📋 HITL-1 Checkpoint: Review Proposal            ║"
echo "║                                                               ║"
echo "╠═══════════════════════════════════════════════════════════════╣"
echo "║                                                               ║"
echo "║  ✅ All 6 stages completed successfully                       ║"
echo "║                                                               ║"
echo "║  📊 Generated Outputs:                                        ║"
echo "║  ├─ Stage 1: paper-deep-analysis.md                          ║"
echo "║  ├─ Stage 2: research-gaps.md                                ║"
echo "║  ├─ Stage 3: hypotheses.md                                   ║"
echo "║  ├─ Stage 4: research-design.md                              ║"
echo "║  ├─ Stage 5: feasibility-assessment.md                       ║"
echo "║  └─ Stage 6: integrated-proposal.md                          ║"
echo "║                                                               ║"
echo "║  📁 Output Directory:                                         ║"
echo "║     $OUTPUT_DIR/00-paper-based-design/"
echo "║                                                               ║"
echo "║  ⏱️  Total Time: $TOTAL_MINUTES minutes"
echo "║                                                               ║"
echo "║  🎯 Next Steps:                                               ║"
echo "║  1. Review the integrated research proposal                  ║"
echo "║  2. Select hypotheses to pursue (1-3 recommended)            ║"
echo "║  3. Choose research type (quantitative/qualitative/mixed)    ║"
echo "║  4. Run: /thesis:review-proposal                             ║"
echo "║                                                               ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

log_info "HITL-1 Checkpoint: Awaiting user review"

exit 0
