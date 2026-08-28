#!/usr/bin/env python3
"""Shared LLM client for the thesis-orchestrator scripts.

All script-based (non-agent) LLM execution in this skill goes through this
module. It wraps the official ``anthropic`` SDK and degrades gracefully when
no API access is available (missing package or missing ANTHROPIC_API_KEY).

Model facts (authoritative for this repo):
- Default model: ``claude-opus-5`` (override with env ``THESIS_LLM_MODEL``).
- Thinking is ON by default on claude-opus-5 — never pass a ``thinking``
  parameter.
- ``temperature`` / ``top_p`` / ``top_k`` are rejected (400) on this model —
  never pass them.
- Long outputs must use streaming (``client.messages.stream``).

Usage:
    from llm_client import generate, is_llm_available, LLMUnavailableError

    ok, reason = is_llm_available()
    text = generate(prompt, system=system_prompt, max_tokens=32000)

CLI (used by orchestrator.sh preflight):
    python llm_client.py --check   # exit 0 if available, 2 otherwise
"""

import os
import sys

DEFAULT_MODEL = "claude-opus-5"
DEFAULT_MAX_TOKENS = 32000

# Korean message shared by every caller when the API is unavailable.
UNAVAILABLE_MESSAGE = (
    "ANTHROPIC_API_KEY 미설정 — 에이전트 기반 실행(/thesis:start-paper-upload) 사용 권장"
)


class LLMUnavailableError(RuntimeError):
    """LLM 실행 불가 (anthropic 패키지 미설치 또는 API 키 미설정)."""


class LLMGenerationError(RuntimeError):
    """LLM 호출은 가능했으나 생성이 실패한 경우 (API 오류, 거부 응답 등)."""


def get_model() -> str:
    """Return the model ID to use (env override THESIS_LLM_MODEL)."""
    model = os.environ.get("THESIS_LLM_MODEL", "").strip()
    return model or DEFAULT_MODEL


def is_llm_available() -> tuple[bool, str]:
    """Check whether real LLM generation is possible.

    Returns:
        (available, reason) — ``reason`` explains why it is (not) available.
        An empty ANTHROPIC_API_KEY counts as missing.
    """
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False, (
            "anthropic 패키지가 설치되어 있지 않습니다. "
            "설치: pip install anthropic"
        )

    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        return False, UNAVAILABLE_MESSAGE

    return True, f"LLM 사용 가능 (model: {get_model()})"


def generate(prompt: str, system: str = None, max_tokens: int = DEFAULT_MAX_TOKENS) -> str:
    """Generate text with the Anthropic API (streaming).

    Args:
        prompt: User prompt (task instruction + input documents).
        system: Optional system prompt (expert agent definition body).
        max_tokens: Output token cap (streaming is always used).

    Returns:
        Generated text (all text blocks concatenated).

    Raises:
        LLMUnavailableError: API를 사용할 수 없는 환경.
        LLMGenerationError: API 호출/생성 실패 (rate limit, 연결 오류,
            서버 오류, 거부 응답, 빈 응답).
    """
    available, reason = is_llm_available()
    if not available:
        raise LLMUnavailableError(reason)

    import anthropic

    client = anthropic.Anthropic()

    kwargs = {
        "model": get_model(),
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        kwargs["system"] = system

    # NOTE: no `thinking`, no `temperature`/`top_p`/`top_k` — see module docstring.
    # The SDK already retries 429/5xx twice with backoff; no custom retry loop.
    try:
        with client.messages.stream(**kwargs) as stream:
            response = stream.get_final_message()
    except anthropic.RateLimitError as exc:
        raise LLMGenerationError(
            "API 사용량 한도 초과(429)입니다. 잠시 후 다시 시도하세요. "
            f"(상세: {exc})"
        ) from exc
    except anthropic.APIConnectionError as exc:
        raise LLMGenerationError(
            "API 서버에 연결할 수 없습니다. 네트워크 상태를 확인하세요. "
            f"(상세: {exc})"
        ) from exc
    except anthropic.APIStatusError as exc:
        raise LLMGenerationError(
            f"API 오류가 발생했습니다 (HTTP {exc.status_code}). "
            f"(상세: {getattr(exc, 'message', exc)})"
        ) from exc

    # Safety classifiers may decline the request with a normal HTTP 200 —
    # check the stop reason before reading content.
    if response.stop_reason == "refusal":
        raise LLMGenerationError(
            "모델이 안전상의 이유로 이 요청 처리를 거부했습니다. "
            "입력 논문/내용을 확인한 뒤 다시 시도하거나, "
            "에이전트 기반 실행(/thesis:start-paper-upload)을 사용하세요."
        )

    text = "".join(
        block.text for block in response.content if block.type == "text"
    )

    if not text.strip():
        raise LLMGenerationError(
            f"모델 응답에 텍스트가 없습니다 (stop_reason: {response.stop_reason})."
        )

    return text


def _main(argv: list[str]) -> int:
    """CLI entry point: availability preflight for orchestrator.sh."""
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if "--check" in argv or not argv:
        available, reason = is_llm_available()
        print(reason)
        return 0 if available else 2

    print("Usage: python llm_client.py --check", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
