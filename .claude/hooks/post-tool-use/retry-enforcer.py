#!/usr/bin/env python3
"""
Retry Enforcer Hook

Detects genuinely failed subagent executions and asks Claude to retry them
(up to MAX_RETRIES times) via the Claude Code hook protocol: on a structured
failure this hook prints ``{"decision": "block", "reason": "..."}`` to stdout,
which feeds the reason back to Claude so it can re-run the Task.

Hook Event: PostToolUse
Triggers: After Task tool completion whose tool_response carries a structured
error indicator (success=false / is_error / error field)

Philosophy: MINIMALLY INVASIVE
- Does NOT modify workflow commands
- ONLY adds retry signalling for failed agents
- Never sleeps and never fakes a retry by mutating the payload
- All diagnostics go to stderr; stdout is reserved for the decision JSON
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

# Shared hook helpers (session dir resolution, payload keys, stdin protocol)
_HOOKS_DIR = Path(__file__).resolve().parent.parent
if str(_HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(_HOOKS_DIR))
from hook_utils import (
    find_session_dir,
    get_cwd,
    get_tool_response,
    normalize_agent,
    read_stdin_payload,
)

# Add scripts directory to path
SCRIPT_DIR = Path(__file__).resolve().parent.parent.parent / "skills" / "thesis-orchestrator" / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

# Retry configuration
MAX_RETRIES = 3

# Quality thresholds (advisory only — they never trigger a block)
MIN_CONFIDENCE_SCORE = 60
MIN_OUTPUT_LENGTH = 500  # characters


def _log(message: str) -> None:
    """All diagnostics go to stderr so stdout stays pure for decision JSON."""
    print(message, file=sys.stderr)


def load_retry_state(session_dir: Path, agent_name: str) -> Dict:
    """
    Load retry state for an agent.

    Returns:
        Dict with retry count and history
    """
    try:
        retry_file = session_dir / "00-session" / "retry-state.json"

        if not retry_file.exists():
            return {'count': 0, 'history': []}

        with open(retry_file, 'r', encoding='utf-8') as f:
            all_states = json.load(f)

        return all_states.get(agent_name, {'count': 0, 'history': []})

    except Exception:
        return {'count': 0, 'history': []}


def save_retry_state(session_dir: Path, agent_name: str, retry_state: Dict) -> None:
    """Save retry state for an agent."""
    try:
        retry_file = session_dir / "00-session" / "retry-state.json"

        # Load all states
        if retry_file.exists():
            with open(retry_file, 'r', encoding='utf-8') as f:
                all_states = json.load(f)
        else:
            all_states = {}

        # Update state for this agent
        all_states[agent_name] = retry_state

        # Save
        with open(retry_file, 'w', encoding='utf-8') as f:
            json.dump(all_states, f, indent=2, ensure_ascii=False)

    except Exception as e:
        _log(f"   ⚠️  Failed to save retry state: {e}")


def detect_failure(tool_response: Dict[str, Any]) -> Optional[str]:
    """
    Detect a GENUINE structured failure in the tool response.

    Only explicit error indicators count — prose substrings like 'error:' or
    'timeout' inside otherwise successful content are NOT treated as failures.

    Returns:
        Failure reason string if failed, None if success/unknown
    """
    if not isinstance(tool_response, dict) or not tool_response:
        return None  # empty/unknown response is not evidence of failure

    if tool_response.get('success') is False:
        return "tool_response reported success=false"

    if tool_response.get('is_error') is True or tool_response.get('isError') is True:
        return "tool_response reported an error flag"

    error = tool_response.get('error')
    if error:
        return f"tool_response error: {str(error)[:200]}"

    return None


def _response_text(tool_response: Dict[str, Any]) -> Optional[str]:
    """Extract textual content from a tool response, if any."""
    content = tool_response.get('content')
    if content is None:
        return None
    if isinstance(content, str):
        return content
    try:
        return json.dumps(content, ensure_ascii=False)
    except (TypeError, ValueError):
        return str(content)


def detect_low_quality(tool_response: Dict[str, Any], agent_name: str) -> Optional[str]:
    """
    Detect if output quality is below threshold (ADVISORY ONLY — never blocks).

    Returns:
        Quality issue string if low quality, None if acceptable/unknown
    """
    # Gate on a non-empty response: an empty dict {} carries no quality signal
    if not isinstance(tool_response, dict) or not tool_response:
        return None

    text = _response_text(tool_response)
    if text is None:
        return None

    if len(text) < MIN_OUTPUT_LENGTH:
        return f"Output too short: {len(text)} < {MIN_OUTPUT_LENGTH} chars"

    # Check for confidence score (if present in the output)
    if 'confidence' in text.lower():
        confidence_match = re.search(r'confidence[:\s]+(\d+)', text, re.IGNORECASE)
        if confidence_match:
            confidence = int(confidence_match.group(1))
            if confidence < MIN_CONFIDENCE_SCORE:
                return f"Confidence too low: {confidence} < {MIN_CONFIDENCE_SCORE}"

    return None


def build_block_reason(
    subagent_type: str,
    original_prompt: str,
    retry_count: int,
    failure_reason: str,
) -> str:
    """Build the reason string fed back to Claude via the block decision."""
    prompt_excerpt = original_prompt[:2000]
    return (
        f"Subagent '{subagent_type}' FAILED (retry {retry_count}/{MAX_RETRIES}): "
        f"{failure_reason}.\n"
        f"Please re-run the Task tool with subagent_type='{subagent_type}', "
        f"adjusting the approach to avoid the same failure. "
        f"Ensure the output is complete (≥ {MIN_OUTPUT_LENGTH} chars) and "
        f"well-structured (GroundedClaim YAML schema where applicable).\n\n"
        f"Original task prompt (excerpt):\n{prompt_excerpt}"
    )


def log_retry_attempt(session_dir: Path, agent_name: str, retry_info: Dict) -> None:
    """Log retry attempt."""
    try:
        log_dir = session_dir / "00-session"
        log_file = log_dir / "retry-log.txt"

        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"\n{'='*60}\n")
            f.write(f"Agent: {agent_name}\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write(f"Retry Attempt: {retry_info['retry_count']}/{MAX_RETRIES}\n")
            f.write(f"Reason: {retry_info.get('reason', 'Unknown')}\n")
            f.write(f"{'='*60}\n")

    except Exception:
        pass


def hook(context: Dict[str, Any]) -> Optional[Dict[str, str]]:
    """
    PostToolUse hook for automatic retry enforcement.

    Runs AFTER Task tool completion. When the tool_response carries a genuine
    structured failure indicator and the retry limit is not exceeded, returns
    a ``{"decision": "block", "reason": "..."}`` dict for the caller to print
    to stdout (the Claude Code way to feed a retry instruction back to
    Claude). Otherwise returns None (allow / exit 0).

    Args:
        context: Hook payload (tool_name, tool_input, tool_response, cwd, ...)

    Returns:
        Decision dict to emit on stdout, or None for no action
    """
    tool_name = context.get('tool_name', '')
    tool_input = context.get('tool_input', {})
    tool_response = get_tool_response(context)
    working_dir = get_cwd(context)

    # Only process Task tool completions
    if tool_name != 'Task':
        return None

    subagent_type = tool_input.get('subagent_type', '')
    original_prompt = tool_input.get('prompt', '')

    # Normalize agent name (remove suffixes)
    normalized_agent = normalize_agent(subagent_type)
    if not normalized_agent:
        return None

    # Find session directory
    session_dir = find_session_dir(working_dir)
    if not session_dir:
        return None

    # Detect genuine structured failure; quality issues are advisory only
    failure_reason = detect_failure(tool_response)
    quality_issue = detect_low_quality(tool_response, subagent_type)

    if quality_issue and not failure_reason:
        _log(f"ℹ️  retry-enforcer: quality note for {subagent_type}: {quality_issue} (advisory, no retry)")

    if not failure_reason:
        return None

    # Load retry state and enforce the limit
    retry_state = load_retry_state(session_dir, normalized_agent)
    if retry_state['count'] >= MAX_RETRIES:
        _log(f"\n⚠️  Agent {subagent_type} failed after {MAX_RETRIES} retries")
        _log(f"   Last reason: {failure_reason}")
        _log(f"   💡 Manual intervention required\n")
        return None

    retry_count = retry_state['count'] + 1

    _log(f"\n{'='*60}")
    _log(f"🔄 Retry Enforcer: {normalized_agent}")
    _log(f"{'='*60}")
    _log(f"   Attempt: {retry_count}/{MAX_RETRIES}")
    _log(f"   Reason: {failure_reason}")
    _log(f"{'='*60}\n")

    # Update retry state
    retry_state['count'] = retry_count
    retry_state['history'].append({
        'attempt': retry_count,
        'timestamp': datetime.now().isoformat(),
        'reason': failure_reason
    })

    save_retry_state(session_dir, normalized_agent, retry_state)
    log_retry_attempt(session_dir, normalized_agent, {
        'retry_count': retry_count,
        'reason': failure_reason
    })

    # Real retry signal per the hook protocol: block with a reason so Claude
    # re-runs the Task (no context mutation, no sleeping)
    return {
        'decision': 'block',
        'reason': build_block_reason(subagent_type, original_prompt, retry_count, failure_reason),
    }


def _self_test() -> None:
    """Run the legacy hardcoded fixture (dev use only: --self-test)."""
    test_context = {
        'tool_name': 'Task',
        'tool_input': {
            'subagent_type': 'literature-searcher',
            'prompt': 'Search for literature...'
        },
        'tool_response': {
            'success': False,
            'error': 'API timeout'
        },
        'cwd': os.getcwd()
    }

    decision = hook(test_context)
    _log("\n=== Test Result ===")
    _log(f"Retry requested: {decision is not None}")
    if decision:
        _log(f"Decision: {decision['decision']}")
        _log(f"Reason (first 120 chars): {decision['reason'][:120]}")


def main() -> int:
    """Claude Code hook entrypoint: read ONE JSON payload from stdin."""
    if '--self-test' in sys.argv[1:]:
        _self_test()
        return 0

    payload = read_stdin_payload()
    if payload is None:
        return 0  # empty/unparseable stdin must never block the tool call

    try:
        decision = hook(payload)
    except Exception as exc:
        print(f"retry-enforcer error (non-blocking): {exc}", file=sys.stderr)
        return 0

    if decision:
        # stdout carries ONLY the structured decision JSON
        print(json.dumps(decision, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
