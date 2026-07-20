"""Run cases and suites against a user-supplied provider."""

from collections.abc import Callable
from typing import Any

from evalkit.metrics import METRICS, Metric
from evalkit.models import EvalCase, EvalResult, EvalSuite

Provider = Callable[[str, str | None], str]


def run_case(
    case: EvalCase,
    provider: Provider,
    metrics: dict[str, Metric] | None = None,
    metric_kwargs: dict[str, Any] | None = None,
) -> EvalResult:
    metrics = metrics if metrics is not None else METRICS

    try:
        actual = provider(case.input, case.system)
    except Exception as e:
        return EvalResult(
            case=case,
            actual="",
            passed=False,
            score=0.0,
            metric=case.metric,
            error=f"{type(e).__name__}: {e}",
        )

    if case.metric not in metrics:
        return EvalResult(
            case=case,
            actual=actual,
            passed=False,
            score=0.0,
            metric=case.metric,
            error=f"Unknown metric: {case.metric!r}",
        )

    metric = metrics[case.metric]
    kwargs = {**case.metric_config, **(metric_kwargs or {})}
    try:
        passed, score, detail = metric(case.expected, actual, **kwargs)
    except Exception as e:
        return EvalResult(
            case=case,
            actual=actual,
            passed=False,
            score=0.0,
            metric=case.metric,
            error=f"metric {case.metric!r} raised: {type(e).__name__}: {e}",
        )

    return EvalResult(
        case=case, actual=actual, passed=passed, score=score, metric=case.metric, detail=detail
    )


def run_suite(
    suite: EvalSuite,
    provider: Provider,
    metric_kwargs: dict[str, Any] | None = None,
) -> list[EvalResult]:
    return [run_case(c, provider, metric_kwargs=metric_kwargs) for c in suite.cases]
