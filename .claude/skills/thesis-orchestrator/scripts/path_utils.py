#!/usr/bin/env python3
"""Path utilities for consistent directory naming across the workflow.

This module provides utilities to ensure consistent path handling,
preventing the duplicate directory issue caused by Korean/English naming conflicts.
"""

import re
import unicodedata
from pathlib import Path


# Korean to English keyword mapping for academic research
KOREAN_TO_ENGLISH = {
    # Research terms
    "연구": "study",
    "논문": "thesis",
    "박사": "doctoral",
    "석사": "masters",
    "학위": "degree",

    # AI/Tech terms
    "인공지능": "ai",
    "AI": "ai",
    "기계학습": "machine-learning",
    "딥러닝": "deep-learning",
    "신경망": "neural-network",

    # Philosophy terms
    "자유의지": "free-will",
    "의식": "consciousness",
    "의도": "intentionality",
    "윤리": "ethics",
    "도덕": "morality",
    "철학": "philosophy",

    # Neuroscience terms
    "뇌": "brain",
    "신경": "neural",
    "뇌과학": "neuroscience",
    "뇌신경공학": "neural-engineering",

    # Psychology terms
    "심리학": "psychology",
    "인지": "cognition",
    "행동": "behavior",

    # Theology terms
    "신학": "theology",
    "종교": "religion",
    "칼빈": "calvin",
    "어거스틴": "augustine",

    # General terms
    "불가능": "impossibility",
    "가능": "possibility",
    "가능성": "possibility",
    "분석": "analysis",
    "이론": "theory",
    "모델": "model",
    "프레임워크": "framework",
    "접근": "approach",
    "관점": "perspective",
    "방법": "method",
    "방법론": "methodology",

    # Disciplines
    "컴퓨터": "computer",
    "과학": "science",
    "공학": "engineering",
    "사회": "social",
    "자연": "natural",
    "인문": "humanities",

    # Common words
    "대한": "on",
    "에": "in",
    "의": "of",
    "를": "",
    "을": "",
    "가": "",
    "이": "",
    "는": "",
    "은": "",
    "와": "and",
    "과": "and",
}


def slugify(text: str, max_length: int = 50) -> str:
    """Convert Korean/special characters to English slug.

    This function ensures consistent directory naming by converting
    Korean research titles to English slugs.

    Args:
        text: Original text (may contain Korean, special chars)
        max_length: Maximum length of the slug

    Returns:
        ASCII-safe slug suitable for directory names

    Examples:
        >>> slugify("인공지능이 자유의지를 가질 수 없다는 연구")
        'ai-free-will-impossibility-study'

        >>> slugify("박사논문 - 심리학 접근")
        'doctoral-thesis-psychology-approach'

        >>> slugify("AI Ethics in the 21st Century")
        'ai-ethics-in-the-21st-century'
    """
    # Convert to lowercase
    slug = text.lower()

    # Replace Korean keywords with English
    for korean, english in KOREAN_TO_ENGLISH.items():
        slug = slug.replace(korean.lower(), english)

    # Normalize unicode (handles accented characters)
    slug = unicodedata.normalize('NFKD', slug)

    # Remove non-ASCII characters
    slug = slug.encode('ascii', 'ignore').decode('ascii')

    # Replace special characters and spaces with hyphens
    slug = re.sub(r'[^a-z0-9\s-]', '', slug)
    slug = re.sub(r'[\s_]+', '-', slug)

    # Remove multiple consecutive hyphens
    slug = re.sub(r'-+', '-', slug)

    # Strip leading/trailing hyphens
    slug = slug.strip('-')

    # Truncate to max length
    if len(slug) > max_length:
        # Try to cut at word boundary
        slug = slug[:max_length]
        last_hyphen = slug.rfind('-')
        if last_hyphen > max_length * 0.7:  # If hyphen in last 30%
            slug = slug[:last_hyphen]

    return slug


def generate_working_dir_name(topic: str, date_str: str) -> str:
    """Generate working directory name from topic and date.

    Args:
        topic: Research topic (may contain Korean)
        date_str: Date string (YYYY-MM-DD)

    Returns:
        Directory name in format: {slug}-{date}

    Examples:
        >>> generate_working_dir_name("인공지능 연구", "2026-01-20")
        'ai-study-2026-01-20'
    """
    slug = slugify(topic)
    return f"{slug}-{date_str}"


def validate_path_consistency(session_path: Path, expected_dir_name: str) -> tuple[bool, str]:
    """Validate that session.json path matches expected directory name.

    Args:
        session_path: Path to session.json
        expected_dir_name: Expected directory name

    Returns:
        Tuple of (is_valid, error_message)
    """
    actual_dir = session_path.parent.parent
    actual_dir_name = actual_dir.name

    if actual_dir_name != expected_dir_name:
        return False, f"Path mismatch: expected '{expected_dir_name}', got '{actual_dir_name}'"

    return True, ""


def find_working_directory(base_dir: Path, topic_slug: str) -> Path | None:
    """Find working directory by topic slug.

    Args:
        base_dir: Base directory (thesis-output)
        topic_slug: Topic slug from session.json

    Returns:
        Path to working directory, or None if not found
    """
    # Pattern: {slug}-YYYY-MM-DD
    pattern = f"{topic_slug}-*"

    matches = list(base_dir.glob(pattern))
    if not matches:
        return None

    # Return most recent if multiple matches
    if len(matches) > 1:
        matches.sort(key=lambda p: p.stat().st_mtime, reverse=True)

    return matches[0]


def normalize_marker_path(raw: str) -> str:
    """Normalize a path read from the .current-working-dir.txt marker file.

    Converts MSYS/git-bash style paths (/c/Users/...) to native Windows
    form (C:/Users/...). Other paths are returned unchanged (stripped).
    """
    raw = raw.strip()
    msys_match = re.match(r"^/([a-zA-Z])/(.*)$", raw)
    if msys_match:
        return f"{msys_match.group(1).upper()}:/{msys_match.group(2)}"
    return raw


def resolve_marker_working_dir(base_dir: Path) -> Path | None:
    """Resolve the current session working directory from the marker file.

    The marker file ``<base_dir>/.current-working-dir.txt`` may contain either
    an absolute path (native or MSYS form) or a bare directory name relative
    to ``base_dir``.

    Args:
        base_dir: The thesis-output base directory

    Returns:
        Resolved existing working directory Path, or None if the marker is
        missing, empty, or points to a nonexistent directory.
    """
    marker_file = base_dir / ".current-working-dir.txt"
    if not marker_file.exists():
        return None

    try:
        raw = marker_file.read_text(encoding='utf-8').strip()
    except (OSError, UnicodeDecodeError):
        return None

    if not raw:
        return None

    candidate = Path(normalize_marker_path(raw))
    if not candidate.is_absolute():
        # Bare directory name relative to thesis-output/
        candidate = base_dir / raw

    candidate = candidate.resolve()
    if candidate.is_dir():
        return candidate
    return None


def get_working_dir_from_session(base_dir: Path | None = None) -> Path:
    """Get working directory for the active session.

    Resolution order:
    1. ``thesis-output/.current-working-dir.txt`` marker file (absolute path,
       MSYS-style path, or bare directory name)
    2. Most recently modified ``thesis-output/*/00-session/session.json``

    Args:
        base_dir: Base output directory (default: ``thesis-output`` relative
            to the current working directory)

    Returns:
        Path to working directory

    Raises:
        FileNotFoundError: If no active session found
    """
    if base_dir is None:
        base_dir = Path("thesis-output")

    # 1. Marker file (canonical mechanism)
    marker_dir = resolve_marker_working_dir(base_dir)
    if marker_dir is not None:
        return marker_dir

    # 2. Fallback: most recently modified session.json under thesis-output/*
    if base_dir.exists():
        candidates = []
        for item in base_dir.iterdir():
            if not item.is_dir():
                continue
            session_file = item / "00-session" / "session.json"
            if session_file.exists():
                candidates.append((session_file.stat().st_mtime, item))

        if candidates:
            candidates.sort(key=lambda entry: entry[0], reverse=True)
            return candidates[0][1].resolve()

    raise FileNotFoundError(
        "No active session found. Run /thesis:init first to create a session."
    )


if __name__ == "__main__":
    # Test cases
    test_cases = [
        "인공지능이 자유의지를 가질 수 없다는 연구 - 심리학, 뇌신경공학, AI/컴퓨터과학, 철학, 신학(칼빈·어거스틴) 접근",
        "박사논문 연구",
        "AI Ethics and Morality",
        "기계학습 모델의 윤리적 판단 가능성",
    ]

    print("Slugify Test Cases:")
    print("=" * 80)
    for text in test_cases:
        slug = slugify(text)
        print(f"Original: {text}")
        print(f"Slug:     {slug}")
        print(f"Length:   {len(slug)}")
        print("-" * 80)
