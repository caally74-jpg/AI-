#!/bin/bash
#
# HITL Checkpoint Hook for Mode E (Paper-based Research Design)
#
# Purpose: Announces the Human-in-the-Loop review point after Stage 6
#          (proposal integration - Gate 1) and emits a checkpoint report.
#
# NON-INTERACTIVE BY DESIGN: Claude Code hooks cannot prompt the user
# (stdin carries the hook payload and is then closed). This hook therefore
# NEVER calls `read`. It renders the review summary on stderr, records a
# PENDING_USER_REVIEW decision file, prints a checkpoint-report JSON on
# stdout, and exits 0. The actual decision is made by the user via
# /thesis:review-proposal.
#
# Trigger: PostToolUse (Task, after proposal-integrator). Claude Code passes
#          ONE JSON object on stdin. Positional args ($1=gate, $2=proposal
#          file, $3=base dir) override stdin values for manual invocation.
# Exit codes: 0 = report emitted (always non-blocking),
#             other = non-blocking error

set -e  # Exit on error

# ============================================================================
# Input: stdin JSON (Claude Code hook protocol) with positional overrides
# ============================================================================

HOOK_STDIN=""
if [ ! -t 0 ]; then
    HOOK_STDIN=$(cat 2>/dev/null || true)
fi

STDIN_AGENT=""
STDIN_PROPOSAL=""
STDIN_CWD=""
if [ -n "${HOOK_STDIN}" ] && command -v jq >/dev/null 2>&1; then
    STDIN_AGENT=$(printf '%s' "${HOOK_STDIN}" | jq -r '.tool_input.subagent_type // empty' 2>/dev/null || true)
    STDIN_PROPOSAL=$(printf '%s' "${HOOK_STDIN}" | jq -r '.tool_input.proposal_file // empty' 2>/dev/null || true)
    STDIN_CWD=$(printf '%s' "${HOOK_STDIN}" | jq -r '.cwd // empty' 2>/dev/null || true)
fi

# When driven by a hook payload, only proposal-integrator completions reach
# the HITL gate; every other tool call passes through untouched.
if [ -n "${STDIN_AGENT}" ] && [ "${STDIN_AGENT}" != "proposal-integrator" ] && [ -z "${1:-}" ]; then
    exit 0
fi

GATE_NAME="${1:-gate1}"

# ============================================================================
# Configuration (BASE_DIR resolved to an ABSOLUTE path:
# explicit $3 > $CLAUDE_PROJECT_DIR > stdin cwd > repo root from script path)
# ============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
PROJECT_DIR="${CLAUDE_PROJECT_DIR:-${STDIN_CWD:-$(cd "${SCRIPT_DIR}/../../.." >/dev/null 2>&1 && pwd)}}"
BASE_DIR="${3:-${PROJECT_DIR}/thesis-output}"

PROPOSAL_FILE="${2:-${STDIN_PROPOSAL:-${BASE_DIR}/stage6-proposal/final-research-proposal.md}}"
LOG_DIR="${BASE_DIR}/logs"
REVIEW_DIR="${BASE_DIR}/reviews"
TIMESTAMP=$(date +"%Y-%m-%d %H:%M:%S")

# Create directories
mkdir -p "${LOG_DIR}" "${REVIEW_DIR}"

LOG_FILE="${LOG_DIR}/hitl-${GATE_NAME}-$(date +%Y%m%d-%H%M%S).log"
REVIEW_FILE="${REVIEW_DIR}/${GATE_NAME}-review-$(date +%Y%m%d-%H%M%S).json"

# ============================================================================
# Logging Functions
# All diagnostics go to STDERR (and the log file). Stdout is reserved for
# the checkpoint-report JSON so command-substitution capture and the hook
# transcript never get polluted by banners or log lines.
# ============================================================================

log_info() {
    echo "[${TIMESTAMP}] [INFO] $*" | tee -a "${LOG_FILE}" >&2
}

log_warn() {
    echo "[${TIMESTAMP}] [WARN] $*" | tee -a "${LOG_FILE}" >&2
}

log_error() {
    echo "[${TIMESTAMP}] [ERROR] $*" | tee -a "${LOG_FILE}" >&2
}

log_success() {
    echo "[${TIMESTAMP}] [SUCCESS] $*" | tee -a "${LOG_FILE}" >&2
}

# ============================================================================
# Display Functions (all output on stderr)
# ============================================================================

display_banner() {
    {
        echo ""
        echo "┌─────────────────────────────────────────────────────────────┐"
        echo "│  🎓 HITL Checkpoint - Research Proposal Review              │"
        echo "├─────────────────────────────────────────────────────────────┤"
        echo "│                                                              │"
        echo "│  All 6 stages have been completed!                          │"
        echo "│  Please review the final research proposal.                 │"
        echo "│                                                              │"
        echo "└─────────────────────────────────────────────────────────────┘"
        echo ""
    } >&2
}

display_proposal_summary() {
    local proposal="${1}"

    log_info "Generating proposal summary..."

    # Extract key information
    local title word_count page_count h_count
    title=$(grep -m 1 "^# " "${proposal}" | sed 's/^# //' || echo "Untitled")
    word_count=$(wc -w < "${proposal}")
    word_count=$(echo "${word_count}" | tr -d '[:space:]')
    page_count=$((word_count / 500))
    # '|| true' keeps grep's own "0" output clean ('|| echo 0' would
    # produce "0\n0" and break numeric printf/-eq usage)
    h_count=$(grep -c "^H[0-9]:" "${proposal}" || true)
    h_count=${h_count:-0}

    {
        echo "┌─────────────────────────────────────────────────────────────┐"
        echo "│  Proposal Summary                                            │"
        echo "├─────────────────────────────────────────────────────────────┤"
        echo "│                                                              │"
        printf "│  Title: %-53s │\n" "${title:0:53}"
        printf "│  Pages: ~%-3d                                              │\n" "${page_count}"
        printf "│  Hypotheses: %-3d                                          │\n" "${h_count}"
        printf "│  File: %-50s │\n" "$(basename "${proposal}")"
        echo "│                                                              │"
        echo "└─────────────────────────────────────────────────────────────┘"
        echo ""
    } >&2
}

display_quality_metrics() {
    local proposal="${1}"

    log_info "Displaying quality metrics..."

    # Check if validation report exists
    local validation_file="${BASE_DIR}/validation-report.json"
    if [ -f "${validation_file}" ]; then
        {
            echo "┌─────────────────────────────────────────────────────────────┐"
            echo "│  Quality Metrics                                             │"
            echo "├─────────────────────────────────────────────────────────────┤"
            echo "│                                                              │"
        } >&2

        # Extract metrics using jq
        if command -v jq >/dev/null 2>&1; then
            local gra ptcs format_errors missing_refs overall
            gra=$(jq -r '.gra_compliance_score // "N/A"' "${validation_file}" 2>/dev/null || echo "N/A")
            ptcs=$(jq -r '.ptcs_average // "N/A"' "${validation_file}" 2>/dev/null || echo "N/A")
            format_errors=$(jq -r '.citation_format_errors // "N/A"' "${validation_file}" 2>/dev/null || echo "N/A")
            missing_refs=$(jq -r '.missing_references // "N/A"' "${validation_file}" 2>/dev/null || echo "N/A")
            overall=$(jq -r '.overall_quality_score // "N/A"' "${validation_file}" 2>/dev/null || echo "N/A")

            {
                printf "│  GRA Compliance: %-6s %-35s │\n" "${gra}%" "$([ "${gra}" != "N/A" ] && [ "${gra%.*}" -ge 95 ] 2>/dev/null && echo "✅" || echo "⚠️ ")"
                printf "│  pTCS Average: %-8s %-33s │\n" "${ptcs}" "$([ "${ptcs}" != "N/A" ] && awk "BEGIN {exit !(${ptcs} >= 0.6)}" 2>/dev/null && echo "✅" || echo "⚠️ ")"
                printf "│  Citation Format Errors: %-3s %-28s │\n" "${format_errors}" "$([ "${format_errors}" == "0" ] && echo "✅" || echo "⚠️ ")"
                printf "│  Missing References: %-3s %-32s │\n" "${missing_refs}" "$([ "${missing_refs}" == "0" ] && echo "✅" || echo "⚠️ ")"
                printf "│  Overall Quality: %-5s/5.0 %-28s │\n" "${overall}" "$([ "${overall}" != "N/A" ] && awk "BEGIN {exit !(${overall} >= 4.0)}" 2>/dev/null && echo "✅" || echo "⚠️ ")"
            } >&2
        else
            echo "│  (Install 'jq' to view detailed metrics)                    │" >&2
        fi

        {
            echo "│                                                              │"
            echo "└─────────────────────────────────────────────────────────────┘"
            echo ""
        } >&2
    else
        {
            echo "⚠️  Validation report not found. Run validation manually."
            echo ""
        } >&2
    fi
}

display_stage_summary() {
    log_info "Displaying stage completion summary..."

    {
        echo "┌─────────────────────────────────────────────────────────────┐"
        echo "│  Stage Completion                                            │"
        echo "├─────────────────────────────────────────────────────────────┤"
        echo "│                                                              │"
    } >&2

    local stages=(
        "Stage 1: Paper Analysis"
        "Stage 2: Gap Identification"
        "Stage 3: Hypothesis Generation"
        "Stage 4: Research Design"
        "Stage 5: Feasibility Assessment"
        "Stage 6: Proposal Integration"
    )

    local files=(
        "${BASE_DIR}/stage1-analysis/stage1-paper-analysis.md"
        "${BASE_DIR}/stage2-gaps/stage2-gap-analysis.md"
        "${BASE_DIR}/stage3-hypotheses/stage3-hypotheses.md"
        "${BASE_DIR}/stage4-design/stage4-research-design.md"
        "${BASE_DIR}/stage5-feasibility/stage5-feasibility-assessment.md"
        "${BASE_DIR}/stage6-proposal/final-research-proposal.md"
    )

    for i in "${!stages[@]}"; do
        local stage="${stages[$i]}"
        local file="${files[$i]}"
        local status="⏳"
        local duration=""

        if [ -f "${file}" ]; then
            status="✅"
            # Get duration from metrics
            local stage_num=$((i + 1))
            local metrics_file="${BASE_DIR}/metrics/stage${stage_num}-metrics.json"
            if [ -f "${metrics_file}" ] && command -v jq >/dev/null 2>&1; then
                duration=$(jq -r '.duration_formatted // ""' "${metrics_file}" 2>/dev/null || true)
            fi
        fi

        {
            printf "│  ${status} %-44s" "${stage}"
            if [ -n "${duration}" ]; then
                printf " %-10s" "${duration}"
            fi
            echo " │"
        } >&2
    done

    {
        echo "│                                                              │"
        echo "└─────────────────────────────────────────────────────────────┘"
        echo ""
    } >&2
}

display_review_options() {
    {
        echo "┌─────────────────────────────────────────────────────────────┐"
        echo "│  Review Options (record via /thesis:review-proposal)         │"
        echo "├─────────────────────────────────────────────────────────────┤"
        echo "│                                                              │"
        echo "│  1. ✅ APPROVE - Excellent, proceed to next phase           │"
        echo "│                                                              │"
        echo "│  2. ✏️  APPROVE with Minor Edits - Fix quality issues       │"
        echo "│                                                              │"
        echo "│  3. 🔄 REVISE Stage 6 - Re-integrate proposal                │"
        echo "│                                                              │"
        echo "│  4. 🔄🔄 REVISE Stages 4-6 - Revise methodology              │"
        echo "│                                                              │"
        echo "│  5. 🔄🔄🔄 REVISE Stages 3-6 - Revise hypotheses              │"
        echo "│                                                              │"
        echo "│  6. 🔄🔄🔄🔄 REVISE All Stages - Major revision                │"
        echo "│                                                              │"
        echo "│  7. ❌ REJECT - Not acceptable                               │"
        echo "│                                                              │"
        echo "└─────────────────────────────────────────────────────────────┘"
        echo ""
    } >&2
}

# ============================================================================
# Decision Recording (non-interactive)
# ============================================================================

save_review_decision() {
    local decision="${1}"
    local notes="${2}"

    log_info "Saving review decision..."

    cat > "${REVIEW_FILE}" <<EOF
{
  "gate": "${GATE_NAME}",
  "proposal_file": "${PROPOSAL_FILE}",
  "timestamp": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
  "decision": "${decision}",
  "revision_notes": "${notes}",
  "reviewer": "${USER:-unknown}"
}
EOF

    log_success "Review decision saved: ${REVIEW_FILE}"
}

# Checkpoint report: the ONLY thing this hook writes to stdout
emit_report() {
    local status="${1}"

    cat <<EOF
{
  "checkpoint": "${GATE_NAME}",
  "status": "${status}",
  "proposal_file": "${PROPOSAL_FILE}",
  "review_file": "${REVIEW_FILE}",
  "message": "HITL checkpoint reached. Hooks cannot prompt the user interactively. Please review the proposal and record a decision with /thesis:review-proposal (approve / approve-with-edits / revise stage6 / revise stages 4-6 / revise stages 3-6 / revise all / reject)."
}
EOF
}

# ============================================================================
# Main Execution
# ============================================================================

main() {
    local exit_code=0

    log_info "=========================================="
    log_info "HITL Checkpoint Started (non-interactive)"
    log_info "Gate: ${GATE_NAME}"
    log_info "Proposal: ${PROPOSAL_FILE}"
    log_info "=========================================="

    # Validate proposal file (missing file is reported, never blocks)
    if [ ! -f "${PROPOSAL_FILE}" ]; then
        log_warn "Proposal file not found: ${PROPOSAL_FILE}"
        emit_report "proposal_not_found" || exit_code=$?
        log_info "HITL Checkpoint Completed (proposal missing)"
        exit 0
    fi

    # Render the review interface on stderr. Guard each step so a display
    # failure can never abort before the decision file and report are written
    # (set -e + unguarded non-zero returns used to kill the script here).
    display_banner || exit_code=$?
    display_proposal_summary "${PROPOSAL_FILE}" || exit_code=$?
    display_quality_metrics "${PROPOSAL_FILE}" || exit_code=$?
    display_stage_summary || exit_code=$?
    display_review_options || exit_code=$?

    # Record that the checkpoint is awaiting the user's decision
    save_review_decision "PENDING_USER_REVIEW" "Hook cannot prompt interactively; decide via /thesis:review-proposal" || exit_code=$?

    # Emit the checkpoint report (stdout)
    emit_report "pending_user_review" || exit_code=$?

    log_info "=========================================="
    log_info "HITL Checkpoint Completed"
    log_info "Decision: $(jq -r '.decision' "${REVIEW_FILE}" 2>/dev/null || echo "PENDING_USER_REVIEW")"
    log_info "Log: ${LOG_FILE}"
    log_info "Review: ${REVIEW_FILE}"
    if [ "${exit_code}" -ne 0 ]; then
        log_warn "Non-fatal issues occurred while rendering the checkpoint (code ${exit_code})"
    fi
    log_info "=========================================="

    exit 0
}

# Run main function
main
