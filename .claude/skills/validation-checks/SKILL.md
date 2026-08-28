---
name: validation-checks
description: GRA 준수 검증 및 pTCS 점수 자동 계산. 연구 제안서와 논문의 품질 보증을 위한 자동화된 검증 도구를 제공합니다.
---

# Validation Checks Skill

**목적**: 연구 품질 보증을 위한 자동화된 검증 시스템

이 Skill은 proposal-integrator agent 및 품질 검증 작업에서 사용됩니다.

---

## 주요 기능

### 1. GRA (GroundedClaim) 준수 검증

**GRA Framework**: 모든 주장(claim)은 출처(source)로 근거되어야 함

#### 1-1. 인용 검증 (Citation Verification)

```python
def verify_gra_compliance(text):
    """
    Check if all claims are properly cited

    Returns:
        dict: GRA compliance report
    """
    import re

    # 1. 주장 문장 탐지 (Claim detection)
    claim_patterns = [
        r'(Previous research|Studies|Researchers) (found|showed|demonstrated|indicated)',
        r'(It has been|It is) (shown|found|demonstrated) that',
        r'(Evidence suggests|Research indicates)',
        r'(.*) found that',
        r'According to (.*),',
    ]

    claims = []
    for pattern in claim_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            claims.append({
                "text": match.group(0),
                "position": match.start()
            })

    # 2. 인용 탐지 (Citation detection)
    citation_patterns = [
        r'\(([A-Z][a-z]+(?:,? (?:&|and) [A-Z][a-z]+)*,? \d{4}[a-z]?)\)',  # APA in-text
        r'\[(\d+(?:,\s*\d+)*)\]',  # Numbered
    ]

    citations = []
    for pattern in citation_patterns:
        matches = re.finditer(pattern, text)
        for match in matches:
            citations.append({
                "citation": match.group(0),
                "position": match.start()
            })

    # 3. 매칭 검증 (Match claims with citations)
    uncited_claims = []
    for claim in claims:
        # 주장 후 50자 이내에 인용이 있는지 확인
        claim_pos = claim["position"]
        has_citation = any(
            claim_pos < cit["position"] < claim_pos + 50
            for cit in citations
        )
        if not has_citation:
            uncited_claims.append(claim["text"])

    # 4. GRA Compliance Score
    total_claims = len(claims)
    cited_claims = total_claims - len(uncited_claims)
    gra_score = (cited_claims / total_claims * 100) if total_claims > 0 else 0

    return {
        "total_claims": total_claims,
        "cited_claims": cited_claims,
        "uncited_claims": uncited_claims,
        "gra_compliance_score": gra_score,
        "status": "PASS" if gra_score >= 95 else "FAIL",
        "threshold": 95.0
    }
```

#### 1-2. 인용 형식 검증 (Citation Format Check)

```python
def check_citation_format(text, style="APA"):
    """
    Verify citation format consistency.

    Supports multiple citation styles: APA, Chicago, MLA, Harvard, IEEE.
    Style is read from session.json options.citation_style field.

    Args:
        text: Document text
        style: "APA" | "Chicago" | "MLA" | "Harvard" | "IEEE"

    Returns:
        dict: Format validation report
    """
    import re

    errors = []

    if style in ("APA", "apa7"):
        # APA 7th edition patterns
        # Check for common errors
        # 1. Missing comma before year
        wrong_pattern = r'\([A-Z][a-z]+ \d{4}\)'
        matches = re.finditer(wrong_pattern, text)
        for match in matches:
            errors.append({
                "type": "Missing comma before year",
                "found": match.group(0),
                "position": match.start(),
                "correction": "Add comma: (Author, Year)"
            })

        # 2. Wrong ampersand usage (APA uses & in parenthetical)
        wrong_and = r'\([A-Z][a-z]+ and [A-Z][a-z]+, \d{4}\)'
        matches = re.finditer(wrong_and, text)
        for match in matches:
            errors.append({
                "type": "Use '&' not 'and' in parenthetical citation",
                "found": match.group(0),
                "position": match.start(),
                "correction": "Use & instead of 'and'"
            })

    elif style in ("Chicago", "chicago17"):
        # Chicago 17th edition (footnote style)
        # Check for footnote markers
        footnote_pattern = r'\^\d+'
        footnotes = re.findall(footnote_pattern, text)
        if len(footnotes) == 0:
            errors.append({
                "type": "No footnote markers found",
                "found": "N/A",
                "position": 0,
                "correction": "Chicago style requires footnote markers (^1, ^2, etc.)"
            })

    elif style in ("MLA", "mla9"):
        # MLA 9th edition (Author Page)
        # Check for wrong format: (Author, Year) instead of (Author Page)
        wrong_mla = r'\([A-Z][a-z]+, \d{4}\)'
        matches = re.finditer(wrong_mla, text)
        for match in matches:
            errors.append({
                "type": "MLA uses (Author Page), not (Author, Year)",
                "found": match.group(0),
                "position": match.start(),
                "correction": "Use (Author Page) format, e.g., (Smith 42)"
            })

    elif style in ("Harvard", "harvard"):
        # Harvard (Author Year) - similar to APA but no comma
        # Check for comma between author and year (APA style in Harvard)
        wrong_harvard = r'\([A-Z][a-z]+, \d{4}\)'
        matches = re.finditer(wrong_harvard, text)
        for match in matches:
            errors.append({
                "type": "Harvard uses (Author Year), not (Author, Year)",
                "found": match.group(0),
                "position": match.start(),
                "correction": "Remove comma: (Author Year)"
            })

    elif style in ("IEEE", "ieee"):
        # IEEE uses numbered references [1], [2], etc.
        bracket_refs = re.findall(r'\[\d+\]', text)
        if len(bracket_refs) == 0:
            errors.append({
                "type": "No numbered references found",
                "found": "N/A",
                "position": 0,
                "correction": "IEEE style requires numbered references [1], [2], etc."
            })

    return {
        "style": style,
        "errors_found": len(errors),
        "errors": errors,
        "status": "PASS" if len(errors) == 0 else "FAIL"
    }
```

#### 1-3. 참고문헌 일치 검증 (Reference Matching)

```python
def verify_reference_completeness(text, references_section):
    """
    Check if all in-text citations appear in reference list

    Returns:
        dict: Reference completeness report
    """
    import re

    # 1. Extract in-text citations
    in_text_pattern = r'\(([A-Z][a-z]+(?:,? (?:&|and|et al\.) [A-Z][a-z]+)*, \d{4}[a-b]?)\)'
    in_text_citations = set(re.findall(in_text_pattern, text))

    # 2. Extract reference list entries
    ref_pattern = r'^([A-Z][a-z]+,.*?\(\d{4}\))'
    reference_entries = set(re.findall(ref_pattern, references_section, re.MULTILINE))

    # 3. Match
    missing_in_references = []
    for citation in in_text_citations:
        # Simple matching (can be improved)
        author_year = citation.strip()
        if not any(author_year in ref for ref in reference_entries):
            missing_in_references.append(citation)

    # 4. Report
    return {
        "total_in_text_citations": len(in_text_citations),
        "total_reference_entries": len(reference_entries),
        "missing_in_references": missing_in_references,
        "completeness_score": (1 - len(missing_in_references) / len(in_text_citations)) * 100 if len(in_text_citations) > 0 else 100,
        "status": "PASS" if len(missing_in_references) == 0 else "WARNING"
    }
```

---

### 2. pTCS (predicted Thesis Confidence Score) 계산

**pTCS Framework**: 각 주장(claim)의 신뢰도를 0-100 스케일로 정량화

**실제 구현체 (single source of truth)**:
`.claude/skills/thesis-orchestrator/scripts/ptcs_calculator.py` (`PTCSCalculator`)

> ⚠️ 참고: 과거 버전의 이 문서에는 0-1 스케일의 "Probabilistic Truth-Claim
> Score" 정의가 있었으나, 이는 실제 계산기와 모순되어 폐기되었습니다.
> pTCS는 아래의 0-100 스케일 정의만 사용합니다.

#### 2-1. pTCS 정의 (Claim-level)

- **스케일**: 0-100
- **통과 임계값**: **75점 이상** (≥75)
- **가중치 (합계 100)**:

| 구성 요소 | 배점 | 설명 |
|-----------|------|------|
| Source Quality | 40 | DOI 존재, PRIMARY 출처 수, 검증(verified) 여부 |
| Claim Type Appropriateness | 25 | 클레임 유형별 요구사항 충족 (FACTUAL→출처, EMPIRICAL→데이터 등) |
| Uncertainty Acknowledgment | 20 | uncertainty 필드 명시 + confidence 수준 |
| Grounding Depth | 15 | 출처 개수 (최대 4개 = 만점) |

- **색상 구간** (half-open, `ptcs_calculator.py`의 `THRESHOLDS`와 동일):

| 구간 | 색상 | 레벨 |
|------|------|------|
| 0 ≤ pTCS < 60 | 🔴 Red | low |
| 60 ≤ pTCS < 71 | 🟡 Yellow | medium |
| 71 ≤ pTCS < 86 | 🔵 Cyan | good |
| 86 ≤ pTCS | 🟢 Green | high |

#### 2-2. 실제 사용법 (real module)

```python
import sys
sys.path.insert(0, ".claude/skills/thesis-orchestrator/scripts")

from ptcs_calculator import PTCSCalculator

calc = PTCSCalculator()

claim = {
    "id": "LIT-001",
    "text": "Transformational leadership positively affects employee creativity",
    "claim_type": "EMPIRICAL",
    "sources": [
        {"type": "PRIMARY", "doi": "10.1234/example", "verified": True}
    ],
    "confidence": 85,
    "uncertainty": "Limited to Western organizational contexts",
}

result = calc.calculate_claim_ptcs(claim)
print(result.ptcs)               # 0-100
print(result.color)              # red | yellow | cyan | green
print(result.source_quality)     # /40
print(result.claim_type_appropriate)      # /25
print(result.uncertainty_acknowledgment)  # /20
print(result.grounding_depth)    # /15
```

#### 2-3. 상위 레벨 pTCS (Agent / Phase / Workflow)

동일 모듈이 4개 레벨을 모두 계산합니다 (모두 0-100):

- **Agent-level** (`calculate_agent_ptcs`): 평균 claim pTCS 50% + 커버리지 25% + 교차참조 일관성 15% + Hallucination Firewall 통과율 10%
- **Phase-level** (`calculate_phase_ptcs`): 평균 agent pTCS 60% + 산출물 완성도 25% + 의존성 충족 15%
- **Workflow-level** (`calculate_workflow_ptcs`): Phase 가중평균 70% + Phase 간 일관성 20% + SRCS 10%

---

### 3. 통합 품질 검증 (Integrated Quality Check)

> ⚠️ **참고용 의사코드(reference pseudocode)**: 아래 `run_full_validation`은
> 검증 절차의 설계 스펙이며, 이 이름의 모듈이 저장소에 존재하지는 않습니다.
> 실제 실행 가능한 검증 도구는 thesis-orchestrator 스크립트를 사용하세요:
> - pTCS: `.claude/skills/thesis-orchestrator/scripts/ptcs_calculator.py`
> - SRCS: `.claude/skills/thesis-orchestrator/scripts/srcs_evaluator.py`
> - GRA/환각 패턴: `.claude/skills/thesis-orchestrator/scripts/gra_validator.py`
> - 산출물 검증: `.claude/skills/thesis-orchestrator/scripts/workflow_validator.py`, `phase_validator.py`

```python
def run_full_validation(document_path, session_options=None):
    """
    Run complete validation suite (reference pseudocode)

    Args:
        document_path: Path to document JSON
        session_options: options dict from session.json (loaded below if None)

    Returns:
        dict: Comprehensive validation report
    """
    import json
    from pathlib import Path

    # 0. Load session options (citation style 등) if not provided
    if session_options is None:
        session_file = Path("thesis-output") / "current-session" / "00-session" / "session.json"
        if session_file.exists():
            with open(session_file, 'r', encoding='utf-8') as f:
                session_options = json.load(f).get("options", {})
        else:
            session_options = {}

    # 1. Read document
    with open(document_path, 'r', encoding='utf-8') as f:
        document = json.load(f)

    text = document.get("text", "")
    references = document.get("references", "")

    # 2. Run all checks
    gra_report = verify_gra_compliance(text)
    # Read citation style from session options, default to APA 7th
    citation_style = session_options.get("citation_style", "apa7")
    format_report = check_citation_format(text, style=citation_style)
    reference_report = verify_reference_completeness(text, references)
    # pTCS: use the real calculator (0-100 scale, threshold >= 75)
    ptcs_report = calculate_document_ptcs(document)  # aggregates PTCSCalculator.calculate_claim_ptcs

    # 3. Overall Quality Score
    quality_components = {
        "gra_compliance": gra_report["gra_compliance_score"] / 100,
        "citation_format": 1.0 if format_report["status"] == "PASS" else 0.7,
        "reference_completeness": reference_report["completeness_score"] / 100,
        "ptcs_average": ptcs_report["average_ptcs"] / 100,  # pTCS is 0-100
    }

    overall_quality = sum(quality_components.values()) / len(quality_components)

    # 4. Pass/Fail Determination
    passing_criteria = {
        "gra_compliance": gra_report["gra_compliance_score"] >= 95,
        "citation_format": format_report["status"] == "PASS",
        "reference_completeness": reference_report["completeness_score"] >= 95,
        "ptcs_threshold": ptcs_report["average_ptcs"] >= 75  # 0-100 scale
    }

    all_passed = all(passing_criteria.values())

    return {
        "document": document_path,
        "timestamp": "2026-01-28",
        "overall_quality_score": round(overall_quality, 3),
        "overall_status": "PASS" if all_passed else "FAIL",
        "component_scores": quality_components,
        "passing_criteria": passing_criteria,
        "detailed_reports": {
            "gra_compliance": gra_report,
            "citation_format": format_report,
            "reference_completeness": reference_report,
            "ptcs_analysis": ptcs_report
        },
        "critical_issues": _extract_critical_issues(gra_report, format_report, reference_report, ptcs_report),
        "recommendations": _compile_all_recommendations(gra_report, format_report, reference_report, ptcs_report)
    }

def _extract_critical_issues(gra, format_check, ref_check, ptcs):
    issues = []

    if gra["gra_compliance_score"] < 95:
        issues.append({
            "severity": "CRITICAL",
            "category": "GRA Compliance",
            "description": f"{len(gra['uncited_claims'])} claims lack proper citations"
        })

    if ptcs["average_ptcs"] < 75:  # pTCS is 0-100
        issues.append({
            "severity": "HIGH",
            "category": "Evidence Quality",
            "description": "Average pTCS below threshold (75)"
        })

    return issues

def _compile_all_recommendations(gra, format_check, ref_check, ptcs):
    recommendations = []

    # From GRA
    if gra["uncited_claims"]:
        recommendations.append("Add citations for uncited claims")

    # From format check
    if format_check["errors_found"] > 0:
        recommendations.append("Fix citation format errors")

    # From reference check
    if ref_check["missing_in_references"]:
        recommendations.append("Add missing references to reference list")

    # From pTCS
    recommendations.extend([rec["action"] for rec in ptcs.get("recommendations", [])])

    return recommendations
```

---

## 품질 기준 (Quality Standards)

### Acceptance Criteria

```yaml
quality_standards:
  gra_compliance:
    threshold: 95%
    description: "At least 95% of claims must have citations"
    severity: "CRITICAL"

  citation_format:
    errors_allowed: 0
    description: "All citations must follow APA 7th format"
    severity: "HIGH"

  reference_completeness:
    threshold: 95%
    description: "At least 95% of in-text citations must appear in references"
    severity: "HIGH"

  ptcs_average:
    threshold: 75    # pTCS is on a 0-100 scale
    description: "Average pTCS score must be ≥ 75 (0-100 scale)"
    severity: "HIGH"

  overall_quality:
    threshold: 0.75
    description: "Overall quality score must be ≥ 0.75"
    severity: "MEDIUM"
```

---

## 사용 예시 (Usage Examples)

### Example 1: 단일 주장 검증 (실제 모듈 사용)

```python
import sys
sys.path.insert(0, ".claude/skills/thesis-orchestrator/scripts")

from ptcs_calculator import PTCSCalculator

# GroundedClaim 형식의 주장
claim = {
    "id": "EX-001",
    "text": "Transformational leadership positively affects employee creativity",
    "claim_type": "EMPIRICAL",
    "sources": [
        {"type": "PRIMARY", "doi": "10.1234/example",
         "reference": "Author (2020), Journal", "verified": True}
    ],
    "confidence": 85,
    "uncertainty": "Effect sizes vary across cultural contexts",
}

# pTCS 계산 (0-100, 통과 기준 >= 75)
calc = PTCSCalculator()
result = calc.calculate_claim_ptcs(claim)

print(f"Claim: {result.claim_text}")
print(f"pTCS Score: {result.ptcs}/100")
print(f"Level: {result.confidence_level} ({result.color})")
```

### Example 2: 문서 전체 검증 (참고용 의사코드)

```python
# NOTE: reference pseudocode - run_full_validation은 이 문서의 설계 스펙이며
# importable 모듈로는 존재하지 않습니다 (Section 3 참조).

# 전체 검증 실행
report = run_full_validation("thesis-output/proposal.json")

# 결과 출력
print(f"Overall Quality: {report['overall_quality_score']}")
print(f"Status: {report['overall_status']}")

# 문제점 확인
if report['critical_issues']:
    print("\nCritical Issues:")
    for issue in report['critical_issues']:
        print(f"  - [{issue['severity']}] {issue['description']}")

# 권장사항 확인
print("\nRecommendations:")
for rec in report['recommendations']:
    print(f"  - {rec}")
```

### Example 3: GRA만 빠르게 검증 (참고용 의사코드)

```python
# NOTE: reference pseudocode - verify_gra_compliance는 Section 1-1의 설계
# 스펙입니다. 실행 가능한 환각 패턴/클레임 검증은 다음을 사용하세요:
#   .claude/skills/thesis-orchestrator/scripts/gra_validator.py
#   (detect_hallucination_patterns, validate_claim, generate_validation_report)

# 텍스트 읽기
with open("chapter-2.md", "r", encoding="utf-8") as f:
    text = f.read()

# GRA 검증
gra_report = verify_gra_compliance(text)

if gra_report["status"] == "FAIL":
    print(f"GRA Compliance: {gra_report['gra_compliance_score']:.1f}%")
    print(f"Uncited claims: {len(gra_report['uncited_claims'])}")
    for claim in gra_report['uncited_claims'][:5]:  # Show first 5
        print(f"  - {claim}")
```

---

## 자동화 스크립트 (Automation Scripts)

### 실제 실행 가능한 스크립트 (real modules)

이 저장소에서 실제로 실행 가능한 검증 스크립트는 다음과 같습니다
(`SCRIPTS = .claude/skills/thesis-orchestrator/scripts`):

```bash
# pTCS 계산기 자체 테스트
python $SCRIPTS/ptcs_calculator.py --test

# SRCS 평가 (클레임 수집 → 4축 평가 → 보고서)
python $SCRIPTS/srcs_evaluator.py <session_dir>

# GRA 클레임/환각 패턴 검증
python $SCRIPTS/gra_validator.py validate <claims.json>
python $SCRIPTS/gra_validator.py check "<text>"

# 워크플로우 산출물 검증
python $SCRIPTS/workflow_validator.py <working_dir> --all
python $SCRIPTS/phase_validator.py <working_dir> --phase 3
```

### validate_proposal.py (참고용 의사코드)

> ⚠️ **참고용 의사코드(reference pseudocode)**: `scripts/validate_proposal.py`
> 라는 파일은 저장소에 존재하지 않으며, `from skills.validation_checks import ...`
> 형태의 import도 동작하지 않습니다. 아래 코드는 향후 구현을 위한 설계
> 스펙으로만 유지됩니다. 실행 가능한 대안은 위의 real modules를 사용하세요.

```python
#!/usr/bin/env python3
"""
연구 제안서 자동 검증 스크립트 (reference pseudocode - not implemented)

Usage:
    python validate_proposal.py <proposal_file> [--output report.json]
"""
import sys
import json
import argparse
from pathlib import Path

# Import validation functions (pseudocode - this package does not exist;
# see Section 3 and the real modules in thesis-orchestrator/scripts)
from skills.validation_checks import run_full_validation

def main():
    parser = argparse.ArgumentParser(description="Validate research proposal")
    parser.add_argument("proposal_file", help="Path to proposal JSON file")
    parser.add_argument("--output", default="validation-report.json", help="Output report file")
    parser.add_argument("--strict", action="store_true", help="Strict mode (fail on warnings)")

    args = parser.parse_args()

    # Check file exists
    if not Path(args.proposal_file).exists():
        print(f"Error: File not found: {args.proposal_file}")
        sys.exit(1)

    print(f"Validating: {args.proposal_file}")
    print("=" * 60)

    # Run validation
    report = run_full_validation(args.proposal_file)

    # Display summary
    print(f"\n📊 Validation Results")
    print(f"Overall Quality Score: {report['overall_quality_score']:.3f}")
    print(f"Status: {report['overall_status']}")

    # Component scores
    print(f"\n📈 Component Scores:")
    for component, score in report['component_scores'].items():
        status = "✅" if report['passing_criteria'][component] else "❌"
        print(f"  {status} {component}: {score:.3f}")

    # Critical issues
    if report['critical_issues']:
        print(f"\n⚠️  Critical Issues ({len(report['critical_issues'])}):")
        for issue in report['critical_issues']:
            print(f"  - [{issue['severity']}] {issue['description']}")

    # Recommendations
    if report['recommendations']:
        print(f"\n💡 Recommendations:")
        for rec in report['recommendations'][:10]:  # Limit to 10
            print(f"  - {rec}")

    # Save report
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"\n📄 Full report saved to: {args.output}")

    # Exit code
    if report['overall_status'] == "FAIL":
        print("\n❌ Validation FAILED")
        sys.exit(1)
    else:
        print("\n✅ Validation PASSED")
        sys.exit(0)

if __name__ == "__main__":
    main()
```

---

## 사용하는 Agents

이 Skill을 사용하는 agents:
- `proposal-integrator` (Stage 6) - 주요 사용자
- `thesis-writer` (Phase 3) - 논문 작성 중 검증
- `plagiarism-checker` (Wave 5) - 인용 검증

---

## 버전 히스토리

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-01-28 | Initial release |
| 1.1.0 | 2026-08-25 | pTCS 정의를 실제 계산기(0-100, 임계값 ≥75, 가중치 40/25/20/15)와 통일; 미구현 코드 블록을 참고용 의사코드로 명시 |

---

**작성자**: Claude Code
**상태**: ✅ Ready for use
