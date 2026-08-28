# -*- coding: utf-8 -*-
"""설치 환경 검증 스크립트.

박사논문 연구 워크플로우 시스템 실행에 필요한 도구가 모두 설치되었는지 점검합니다.

사용법:
    python scripts/check_setup.py        (Windows)
    python3 scripts/check_setup.py       (macOS/Linux)
"""

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

PASS = "[OK]"
FAIL = "[X] "
WARN = "[!] "

REPO_ROOT = Path(__file__).resolve().parent.parent

results = []  # (ok: bool | None, message: str) — None = 경고


def check(ok, message):
    results.append((ok, message))
    prefix = PASS if ok else (WARN if ok is None else FAIL)
    print(f"  {prefix} {message}")


def run_version(cmd):
    """명령의 --version 출력 첫 줄을 반환. 실패 시 None."""
    exe = shutil.which(cmd)
    if not exe:
        return None
    try:
        out = subprocess.run(
            [exe, "--version"], capture_output=True, text=True, timeout=30
        )
        return (out.stdout or out.stderr).strip().splitlines()[0]
    except Exception:
        return None


def main():
    print("=" * 60)
    print("  박사논문 연구 워크플로우 시스템 — 설치 환경 점검")
    print("=" * 60)

    # 1. Python 버전
    print("\n[1] Python")
    py = sys.version_info
    if py >= (3, 10):
        check(True, f"Python {py.major}.{py.minor}.{py.micro} (3.10+ 충족)")
    else:
        check(False, f"Python {py.major}.{py.minor} — 3.10 이상 필요. python.org에서 재설치하세요.")

    # 2. Python 패키지
    print("\n[2] Python 패키지")
    for module, pip_name in [
        ("yaml", "pyyaml"),
        ("jsonschema", "jsonschema"),
        ("pytest", "pytest"),
    ]:
        if importlib.util.find_spec(module):
            check(True, f"{pip_name} 설치됨")
        else:
            check(False, f"{pip_name} 없음 — 실행: pip install {pip_name}")

    # 3. Node.js
    print("\n[3] Node.js")
    node_ver = run_version("node")
    if node_ver:
        try:
            major = int(node_ver.lstrip("v").split(".")[0])
            if major >= 18:
                check(True, f"Node.js {node_ver} (18+ 충족)")
            else:
                check(False, f"Node.js {node_ver} — 18 이상 필요. nodejs.org에서 재설치하세요.")
        except ValueError:
            check(None, f"Node.js 버전 해석 실패: {node_ver}")
    else:
        check(False, "Node.js 없음 — nodejs.org에서 LTS 버전을 설치하세요.")

    # 4. npm 의존성 (DOCX 내보내기용)
    print("\n[4] npm 의존성")
    if (REPO_ROOT / "node_modules").exists():
        check(True, "node_modules 존재 (npm install 완료)")
    else:
        check(False, "node_modules 없음 — 저장소 폴더에서 실행: npm install")

    # 5. Claude Code CLI
    print("\n[5] Claude Code CLI")
    claude_ver = run_version("claude")
    if claude_ver:
        check(True, f"Claude Code 설치됨 ({claude_ver})")
    else:
        check(False, "claude 명령 없음 — 실행: npm install -g @anthropic-ai/claude-code")

    # 6. git
    print("\n[6] git")
    git_ver = run_version("git")
    if git_ver:
        check(True, git_ver)
    else:
        check(None, "git 없음 — 버전 관리를 쓰려면 git-scm.com에서 설치 (실행 자체에는 필수 아님)")

    # 요약
    failed = [m for ok, m in results if ok is False]
    print("\n" + "=" * 60)
    if failed:
        print(f"  결과: 미충족 {len(failed)}건 — 위 [X] 항목을 해결한 뒤 다시 실행하세요.")
        print("=" * 60)
        sys.exit(1)
    print("  결과: 모든 필수 항목 충족 ✓")
    print("  저장소 폴더에서 'claude' 실행 후 '시작하자'를 입력하세요.")
    print("=" * 60)
    sys.exit(0)


if __name__ == "__main__":
    main()
