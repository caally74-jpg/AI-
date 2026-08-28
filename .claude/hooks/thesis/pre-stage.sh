#!/bin/bash
#
# Pre-Stage Hook for Mode E (Paper-based Research Design)
#
# Purpose: Validates inputs and environment before each stage execution
# Trigger: PreToolUse (Task). Claude Code passes ONE JSON object on stdin
#          (tool_name, tool_input, cwd, ...). Positional args
#          ($1=stage, $2=input file, $3=base dir) override stdin values
#          for manual invocation.
# Exit codes: 0 = allow/skip, 2 = block (stderr is fed back to Claude),
#             other = non-blocking error

set -e  # Exit on error

# ============================================================================
# Input: stdin JSON (Claude Code hook protocol) with positional overrides
# ============================================================================

HOOK_STDIN=""
if [ ! -t 0 ]; then
    HOOK_STDIN=$(cat 2>/dev/null || true)
fi

STDIN_STAGE=""
STDIN_INPUT=""
STDIN_CWD=""
if [ -n "${HOOK_STDIN}" ] && command -v jq >/dev/null 2>&1; then
    STDIN_STAGE=$(printf '%s' "${HOOK_STDIN}" | jq -r '.tool_input.subagent_type // empty' 2>/dev/null || true)
    STDIN_INPUT=$(printf '%s' "${HOOK_STDIN}" | jq -r '.tool_input.input_file // .tool_input.file_path // empty' 2>/dev/null || true)
    STDIN_CWD=$(printf '%s' "${HOOK_STDIN}" | jq -r '.cwd // empty' 2>/dev/null || true)
fi

STAGE_NAME="${1:-${STDIN_STAGE:-unknown}}"
INPUT_FILE="${2:-${STDIN_INPUT}}"

# ============================================================================
# Configuration (BASE_DIR resolved to an ABSOLUTE path:
# explicit $3 > $CLAUDE_PROJECT_DIR > stdin cwd > repo root from script path)
# ============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
PROJECT_DIR="${CLAUDE_PROJECT_DIR:-${STDIN_CWD:-$(cd "${SCRIPT_DIR}/../../.." >/dev/null 2>&1 && pwd)}}"
BASE_DIR="${3:-${PROJECT_DIR}/thesis-output}"

# Only Mode E stage agents are validated by this hook. Any other tool call
# (e.g. regular thesis workflow agents) is allowed through untouched, without
# creating any directories.
case "${STAGE_NAME}" in
    stage[1-6]|paper-analyzer|gap-identifier|hypothesis-generator|design-proposer|feasibility-assessor|proposal-integrator)
        ;;
    *)
        exit 0
        ;;
esac

LOG_DIR="${BASE_DIR}/logs"
TIMESTAMP=$(date +"%Y-%m-%d %H:%M:%S")

# Create log directory if not exists
mkdir -p "${LOG_DIR}"

LOG_FILE="${LOG_DIR}/pre-stage-${STAGE_NAME}-$(date +%Y%m%d-%H%M%S).log"

# ============================================================================
# Logging Functions (console copy on stderr; hooks reserve stdout)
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
# Validation Functions
# ============================================================================

validate_environment() {
    log_info "Validating environment..."

    # Check base directory exists (self-healed condition: not an error)
    if [ ! -d "${BASE_DIR}" ]; then
        log_info "Base directory not found: ${BASE_DIR}"
        log_info "Creating base directory..."
        mkdir -p "${BASE_DIR}"
    fi

    # Check required directories
    local required_dirs=(
        "${BASE_DIR}/stage1-analysis"
        "${BASE_DIR}/stage2-gaps"
        "${BASE_DIR}/stage3-hypotheses"
        "${BASE_DIR}/stage4-design"
        "${BASE_DIR}/stage5-feasibility"
        "${BASE_DIR}/stage6-proposal"
        "${BASE_DIR}/logs"
    )

    for dir in "${required_dirs[@]}"; do
        if [ ! -d "${dir}" ]; then
            log_info "Creating directory: ${dir}"
            mkdir -p "${dir}"
        fi
    done

    log_success "Environment validation passed"
    return 0
}

validate_input_file() {
    local stage="${1}"
    local input="${2}"

    log_info "Validating input file for ${stage}..."

    # Stage 1 requires PDF file
    if [ "${stage}" == "stage1" ] || [ "${stage}" == "paper-analyzer" ]; then
        if [ -z "${input}" ]; then
            log_error "Stage 1 requires PDF file path"
            return 1
        fi

        if [ ! -f "${input}" ]; then
            log_error "Input file not found: ${input}"
            return 1
        fi

        # Check file extension
        if [[ ! "${input}" =~ \.pdf$ ]]; then
            log_warn "Input file is not a PDF. Expected .pdf extension."
        fi

        # Check file size (warn if >50MB); wc -c is portable (GNU/BSD/git-bash)
        local file_size
        file_size=$(wc -c < "${input}" 2>/dev/null || echo "0")
        file_size=$(echo "${file_size}" | tr -d '[:space:]')
        file_size=${file_size:-0}
        local max_size=$((50 * 1024 * 1024))  # 50MB

        if [ "${file_size}" -gt "${max_size}" ]; then
            log_warn "Large file detected: $((file_size / 1024 / 1024))MB. Processing may take longer."
        fi

        log_success "Input file validated: ${input}"
    fi

    # Stages 2-6 require previous stage output
    if [ "${stage}" == "stage2" ] || [ "${stage}" == "gap-identifier" ]; then
        local required="${BASE_DIR}/stage1-analysis/stage1-paper-analysis.md"
        if [ ! -f "${required}" ]; then
            log_error "Stage 2 requires Stage 1 output: ${required}"
            log_info "Please run Stage 1 (paper-analyzer) first."
            return 1
        fi
        log_success "Stage 1 output found: ${required}"
    fi

    if [ "${stage}" == "stage3" ] || [ "${stage}" == "hypothesis-generator" ]; then
        local required="${BASE_DIR}/stage2-gaps/stage2-gap-analysis.md"
        if [ ! -f "${required}" ]; then
            log_error "Stage 3 requires Stage 2 output: ${required}"
            log_info "Please run Stage 2 (gap-identifier) first."
            return 1
        fi
        log_success "Stage 2 output found: ${required}"
    fi

    if [ "${stage}" == "stage4" ] || [ "${stage}" == "design-proposer" ]; then
        local required="${BASE_DIR}/stage3-hypotheses/stage3-hypotheses.md"
        if [ ! -f "${required}" ]; then
            log_error "Stage 4 requires Stage 3 output: ${required}"
            log_info "Please run Stage 3 (hypothesis-generator) first."
            return 1
        fi
        log_success "Stage 3 output found: ${required}"
    fi

    if [ "${stage}" == "stage5" ] || [ "${stage}" == "feasibility-assessor" ]; then
        local required="${BASE_DIR}/stage4-design/stage4-research-design.md"
        if [ ! -f "${required}" ]; then
            log_error "Stage 5 requires Stage 4 output: ${required}"
            log_info "Please run Stage 4 (design-proposer) first."
            return 1
        fi
        log_success "Stage 4 output found: ${required}"
    fi

    if [ "${stage}" == "stage6" ] || [ "${stage}" == "proposal-integrator" ]; then
        # Check all previous stages
        local required_files=(
            "${BASE_DIR}/stage1-analysis/stage1-paper-analysis.md"
            "${BASE_DIR}/stage2-gaps/stage2-gap-analysis.md"
            "${BASE_DIR}/stage3-hypotheses/stage3-hypotheses.md"
            "${BASE_DIR}/stage4-design/stage4-research-design.md"
            "${BASE_DIR}/stage5-feasibility/stage5-feasibility-assessment.md"
        )

        for file in "${required_files[@]}"; do
            if [ ! -f "${file}" ]; then
                log_error "Stage 6 requires all previous stages. Missing: ${file}"
                return 1
            fi
        done
        log_success "All previous stage outputs found"
    fi

    return 0
}

check_dependencies() {
    log_info "Checking dependencies..."

    # Check if Python is available (this machine: 'python' = Anaconda;
    # 'python3' resolves to a broken MS Store shim — do NOT use it)
    if command -v python >/dev/null 2>&1; then
        log_success "Python found: $(python --version 2>&1)"
    else
        log_warn "Python not found. Some validation features may be unavailable."
    fi

    # Check if jq is available (for JSON processing)
    if ! command -v jq >/dev/null 2>&1; then
        log_warn "jq not found. JSON processing may be limited."
    else
        log_success "jq found"
    fi

    return 0
}

estimate_duration() {
    local stage="${1}"

    case "${stage}" in
        "stage1"|"paper-analyzer")
            echo "10-15 minutes"
            ;;
        "stage2"|"gap-identifier")
            echo "8-12 minutes"
            ;;
        "stage3"|"hypothesis-generator")
            echo "15-20 minutes"
            ;;
        "stage4"|"design-proposer")
            echo "20-30 minutes"
            ;;
        "stage5"|"feasibility-assessor")
            echo "5-8 minutes"
            ;;
        "stage6"|"proposal-integrator")
            echo "5-10 minutes"
            ;;
        *)
            echo "Unknown"
            ;;
    esac
}

# ============================================================================
# Main Execution
# ============================================================================

main() {
    log_info "=========================================="
    log_info "Pre-Stage Hook Started"
    log_info "Stage: ${STAGE_NAME}"
    log_info "Input: ${INPUT_FILE:-N/A}"
    log_info "Base Directory: ${BASE_DIR}"
    log_info "=========================================="

    # Validate environment
    if ! validate_environment; then
        log_error "Environment validation failed"
        echo "pre-stage validation failed for ${STAGE_NAME}: environment could not be prepared (see ${LOG_FILE})" >&2
        exit 2  # block: stderr is fed back to Claude
    fi

    # Validate input file
    if ! validate_input_file "${STAGE_NAME}" "${INPUT_FILE}"; then
        log_error "Input file validation failed"
        echo "pre-stage validation failed for ${STAGE_NAME}: required input/previous-stage output is missing (see ${LOG_FILE})" >&2
        exit 2  # block: stderr is fed back to Claude
    fi

    # Check dependencies (non-blocking)
    check_dependencies

    # Estimate duration
    local duration
    duration=$(estimate_duration "${STAGE_NAME}")
    log_info "Estimated duration: ${duration}"

    # Create stage-specific log directory
    local stage_log_dir="${BASE_DIR}/logs/${STAGE_NAME}"
    mkdir -p "${stage_log_dir}"

    # Save metadata
    cat > "${stage_log_dir}/metadata.json" <<EOF
{
  "stage": "${STAGE_NAME}",
  "input_file": "${INPUT_FILE:-null}",
  "base_dir": "${BASE_DIR}",
  "start_time": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
  "estimated_duration": "${duration}",
  "validation_status": "passed"
}
EOF

    log_success "Pre-stage validation completed successfully"
    log_info "Stage ${STAGE_NAME} is ready to execute"
    log_info "Log file: ${LOG_FILE}"
    log_info "=========================================="

    exit 0
}

# Run main function
main
