from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from .models import ChangedFile, FailedTest, Requirement, RiskItem, TestCase

AREA_KEYWORDS = {
    "checkout": {"checkout", "cart", "payment", "coupon", "order", "invoice"},
    "identity": {"login", "auth", "oauth", "session", "password", "user"},
    "test-cloud": {"test", "suite", "selector", "assertion", "report", "runner"},
    "notification": {"email", "webhook", "sms", "notification", "receipt"},
}

BRITTLE_SELECTOR_PATTERNS = [
    re.compile(r"nth-child", re.I),
    re.compile(r"//"),
    re.compile(r">\s*[^>]+>"),
    re.compile(r"_[0-9a-f]{5,}", re.I),
    re.compile(r":contains\(", re.I),
    re.compile(r"\[(style|class)=", re.I),
]


def parse_requirements(text: str) -> list[Requirement]:
    requirements: list[Requirement] = []
    pattern = re.compile(r"^(REQ-[0-9]+)\s+\[([^\]]+)\]\s+(.+)$")
    for raw_line in text.splitlines():
        line = raw_line.strip()
        match = pattern.match(line)
        if match:
            requirements.append(
                Requirement(id=match.group(1), area=match.group(2), text=match.group(3))
            )
    return requirements


def parse_diff(text: str) -> list[ChangedFile]:
    files: dict[str, dict[str, Any]] = {}
    current_path = ""
    for raw_line in text.splitlines():
        line = raw_line.rstrip("\n")
        if line.startswith("diff --git "):
            current_path = line.split(" b/")[-1]
            files.setdefault(current_path, {"additions": 0, "deletions": 0, "terms": set()})
            continue
        if not current_path:
            continue
        if line.startswith("+") and not line.startswith("+++"):
            files[current_path]["additions"] += 1
            files[current_path]["terms"].update(_terms(line))
        elif line.startswith("-") and not line.startswith("---"):
            files[current_path]["deletions"] += 1
            files[current_path]["terms"].update(_terms(line))

    return [
        ChangedFile(
            path=path,
            additions=data["additions"],
            deletions=data["deletions"],
            terms=data["terms"],
        )
        for path, data in files.items()
    ]


def load_test_inventory(text: str) -> list[TestCase]:
    raw_tests = json.loads(text)
    return [
        TestCase(
            id=item["id"],
            name=item["name"],
            area=item["area"],
            criticality=int(item.get("criticality", 1)),
            selectors=list(item.get("selectors", [])),
            covered_requirements=list(item.get("covered_requirements", [])),
            last_status=item.get("last_status", "unknown"),
        )
        for item in raw_tests
    ]


def parse_failed_tests(text: str) -> list[FailedTest]:
    failures: list[FailedTest] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or ":" not in line:
            continue
        test_id, message = line.split(":", 1)
        failures.append(FailedTest(test_id=test_id.strip(), message=message.strip()))
    return failures


def analyze_release(
    requirements_text: str,
    diff_text: str,
    test_inventory_text: str,
    failed_test_log_text: str,
) -> dict[str, Any]:
    requirements = parse_requirements(requirements_text)
    changed_files = parse_diff(diff_text)
    tests = load_test_inventory(test_inventory_text)
    failures = parse_failed_tests(failed_test_log_text)

    changed_areas = _infer_changed_areas(changed_files)
    tests_by_area = defaultdict(list)
    for test in tests:
        tests_by_area[test.area].append(test)

    failed_ids = {failure.test_id for failure in failures}
    areas = sorted({req.area for req in requirements} | set(changed_areas) | set(tests_by_area))
    risk_items = [
        _build_risk_item(area, changed_areas, tests_by_area[area], failed_ids)
        for area in areas
    ]
    risk_items.sort(key=lambda item: item.score, reverse=True)

    report = {
        "summary": {
            "risk_count": len(risk_items),
            "highest_severity": risk_items[0].severity if risk_items else "none",
            "changed_files": [file.path for file in changed_files],
            "requirements_seen": [req.id for req in requirements],
        },
        "risk_items": [_risk_to_dict(item) for item in risk_items],
        "test_plan": _build_test_plan(risk_items),
        "human_approval_queue": [
            _risk_to_dict(item) for item in risk_items if item.requires_human_approval
        ],
        "uipath_next_steps": [
            "Create a UiPath workflow that collects diff, requirement, test inventory, and CI log artifacts.",
            "Run this coded analysis step as a UiPath-governed agent action.",
            "Send the recommended test set to UiPath Test Cloud.",
            "Route high-severity findings to Action Center or equivalent human approval before release.",
            "Persist the JSON report as auditable release evidence.",
        ],
    }
    return report


def render_markdown_report(report: dict[str, Any]) -> str:
    lines = [
        "# Agentic Release Risk Report",
        "",
        f"Highest severity: **{report['summary']['highest_severity']}**",
        f"Risk areas: **{report['summary']['risk_count']}**",
        "",
        "## Risk Items",
        "",
    ]
    for item in report["risk_items"]:
        lines.extend(
            [
                f"### {item['area']} - {item['severity']} ({item['score']})",
                "",
                "Rationale:",
                *[f"- {reason}" for reason in item["rationale"]],
                "",
                "Recommended tests:",
                *[f"- {test}" for test in item["recommended_tests"]],
                "",
            ]
        )
        if item["brittle_selectors"]:
            lines.extend(["Brittle selectors:", *[f"- `{selector}`" for selector in item["brittle_selectors"]], ""])

    lines.extend(["## UiPath Integration Next Steps", ""])
    lines.extend(f"- {step}" for step in report["uipath_next_steps"])
    lines.append("")
    return "\n".join(lines)


def _build_risk_item(
    area: str,
    changed_areas: dict[str, int],
    tests: list[TestCase],
    failed_ids: set[str],
) -> RiskItem:
    score = 0
    rationale: list[str] = []
    if area in changed_areas:
        delta_score = min(35, 10 + changed_areas[area] * 5)
        score += delta_score
        rationale.append(f"Recent code changes touched this area (+{delta_score}).")

    criticality = max((test.criticality for test in tests), default=1)
    score += criticality * 8
    rationale.append(f"Maximum test criticality is {criticality}.")

    failed_tests = [test for test in tests if test.id in failed_ids]
    if failed_tests:
        score += 30
        rationale.append(
            "Recent failures exist: " + ", ".join(test.id for test in failed_tests) + "."
        )

    brittle_selectors = [
        selector
        for test in tests
        for selector in test.selectors
        if _is_brittle_selector(selector)
    ]
    if brittle_selectors:
        score += min(20, len(brittle_selectors) * 5)
        rationale.append("One or more UI selectors look brittle and should be healed.")

    if not tests:
        score += 20
        rationale.append("No matching test coverage was found for this area.")

    severity = "high" if score >= 65 else "medium" if score >= 35 else "low"
    recommended_tests = [f"{test.id}: {test.name}" for test in tests] or [
        f"Create regression scenario for {area}"
    ]
    return RiskItem(
        area=area,
        severity=severity,
        score=score,
        rationale=rationale,
        recommended_tests=recommended_tests,
        brittle_selectors=brittle_selectors,
        requires_human_approval=severity == "high",
    )


def _build_test_plan(risk_items: list[RiskItem]) -> list[dict[str, Any]]:
    plan = []
    for item in risk_items:
        plan.append(
            {
                "area": item.area,
                "priority": item.severity,
                "tests": item.recommended_tests,
                "approval_required": item.requires_human_approval,
            }
        )
    return plan


def _infer_changed_areas(changed_files: list[ChangedFile]) -> dict[str, int]:
    counts: dict[str, int] = defaultdict(int)
    for changed_file in changed_files:
        terms = set(changed_file.terms) | _terms(changed_file.path)
        for area, keywords in AREA_KEYWORDS.items():
            if terms & keywords:
                counts[area] += changed_file.additions + changed_file.deletions
    return dict(counts)


def _terms(text: str) -> set[str]:
    return {token.lower() for token in re.findall(r"[A-Za-z][A-Za-z0-9_-]+", text)}


def _is_brittle_selector(selector: str) -> bool:
    return any(pattern.search(selector) for pattern in BRITTLE_SELECTOR_PATTERNS)


def _risk_to_dict(item: RiskItem) -> dict[str, Any]:
    return {
        "area": item.area,
        "severity": item.severity,
        "score": item.score,
        "rationale": item.rationale,
        "recommended_tests": item.recommended_tests,
        "brittle_selectors": item.brittle_selectors,
        "requires_human_approval": item.requires_human_approval,
    }


def analyze_from_paths(
    requirements_path: Path,
    diff_path: Path,
    inventory_path: Path,
    failed_log_path: Path,
) -> dict[str, Any]:
    return analyze_release(
        requirements_path.read_text(),
        diff_path.read_text(),
        inventory_path.read_text(),
        failed_log_path.read_text(),
    )
