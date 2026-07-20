"""Dataclasses used across the library. No behavior, no I/O."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class EvalCase:
    name: str
    input: str
    expected: Any = None
    metric: str = "exact_match"
    metric_config: dict[str, Any] = field(default_factory=dict)
    system: str | None = None
    tags: list[str] = field(default_factory=list)


@dataclass
class EvalSuite:
    name: str
    cases: list[EvalCase] = field(default_factory=list)
    description: str = ""


@dataclass
class EvalResult:
    case: EvalCase
    actual: str
    passed: bool
    score: float
    metric: str
    detail: str = ""
    error: str | None = None
