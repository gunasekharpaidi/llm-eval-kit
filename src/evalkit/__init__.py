"""evalkit - lightweight LLM evaluation framework."""

from evalkit.loader import load_suite
from evalkit.metrics import (
    METRICS,
    Metric,
    contains,
    contains_all,
    exact_match,
    llm_judge,
    regex_match,
    similarity,
)
from evalkit.models import EvalCase, EvalResult, EvalSuite
from evalkit.plugin import parametrize_from_yaml
from evalkit.report import render_html, write_report
from evalkit.runner import Provider, run_case, run_suite

__version__ = "0.1.0"

__all__ = [
    "METRICS",
    "EvalCase",
    "EvalResult",
    "EvalSuite",
    "Metric",
    "Provider",
    "__version__",
    "contains",
    "contains_all",
    "exact_match",
    "llm_judge",
    "load_suite",
    "parametrize_from_yaml",
    "regex_match",
    "render_html",
    "run_case",
    "run_suite",
    "similarity",
    "write_report",
]
