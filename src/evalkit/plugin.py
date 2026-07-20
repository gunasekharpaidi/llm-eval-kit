"""pytest plugin.

Two integration paths:

1. Automatic discovery: any ``*.eval.yaml`` file becomes a collection of pytest
   items. The provider is resolved via the ``EVALKIT_PROVIDER`` env var
   (``module:function`` form).

2. Explicit parametrization: ``parametrize_from_yaml(path)`` returns a
   ``@pytest.mark.parametrize`` decorator. Users combine it with their own
   fixture-injected provider.
"""

from __future__ import annotations

import importlib
import os
from pathlib import Path
from typing import Any

import pytest

from evalkit.loader import load_suite
from evalkit.runner import Provider, run_case


def _resolve_provider() -> Provider | None:
    spec = os.environ.get("EVALKIT_PROVIDER")
    if not spec:
        return None
    module_name, sep, func_name = spec.partition(":")
    if not sep or not module_name or not func_name:
        raise ValueError(
            f"EVALKIT_PROVIDER must be 'module:function', got {spec!r}"
        )
    module = importlib.import_module(module_name)
    return getattr(module, func_name)  # type: ignore[no-any-return]


def pytest_collect_file(parent: pytest.Collector, file_path: Path) -> pytest.Collector | None:
    if file_path.suffix in (".yaml", ".yml") and file_path.name.endswith(".eval.yaml"):
        return EvalFile.from_parent(parent, path=file_path)
    return None


class EvalFile(pytest.File):
    def collect(self) -> Any:
        suite = load_suite(self.path)
        for case in suite.cases:
            yield EvalItem.from_parent(self, name=case.name, case=case)


class EvalItem(pytest.Item):
    def __init__(self, *, case: Any, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.case = case

    def runtest(self) -> None:
        provider = _resolve_provider()
        if provider is None:
            pytest.skip("EVALKIT_PROVIDER not set; skipping eval discovery")
        result = run_case(self.case, provider)
        if result.error:
            raise AssertionError(f"eval error: {result.error}")
        if not result.passed:
            raise AssertionError(
                f"{result.metric} failed: {result.detail}\nActual: {result.actual!r}"
            )

    def repr_failure(self, excinfo: pytest.ExceptionInfo[BaseException], style: Any = None) -> str:
        return str(excinfo.value)

    def reportinfo(self) -> tuple[Path, int, str]:
        return self.path, 0, f"eval: {self.case.name}"


def parametrize_from_yaml(path: str | Path) -> Any:
    """Return a pytest.mark.parametrize decorator that supplies the suite's cases.

    Usage::

        @parametrize_from_yaml("evals/mysuite.eval.yaml")
        def test_evals(case, my_provider):
            result = run_case(case, my_provider)
            assert result.passed, result.detail
    """
    suite = load_suite(path)
    return pytest.mark.parametrize("case", suite.cases, ids=[c.name for c in suite.cases])
