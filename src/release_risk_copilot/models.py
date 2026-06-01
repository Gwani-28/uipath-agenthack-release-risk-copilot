from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Requirement:
    id: str
    area: str
    text: str


@dataclass(frozen=True)
class ChangedFile:
    path: str
    additions: int = 0
    deletions: int = 0
    terms: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class TestCase:
    id: str
    name: str
    area: str
    criticality: int
    selectors: list[str]
    covered_requirements: list[str]
    last_status: str


@dataclass(frozen=True)
class FailedTest:
    test_id: str
    message: str


@dataclass(frozen=True)
class RiskItem:
    area: str
    severity: str
    score: int
    rationale: list[str]
    recommended_tests: list[str]
    brittle_selectors: list[str]
    requires_human_approval: bool
