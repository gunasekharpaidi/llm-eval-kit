from pathlib import Path
from typing import Any

import pytest

from evalkit.plugin import _resolve_provider, parametrize_from_yaml


def test_resolve_provider_returns_none_when_env_unset(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EVALKIT_PROVIDER", raising=False)
    assert _resolve_provider() is None


def test_resolve_provider_rejects_malformed_spec(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EVALKIT_PROVIDER", "not_a_valid_spec")
    with pytest.raises(ValueError, match="module:function"):
        _resolve_provider()


def test_resolve_provider_imports_named_function(monkeypatch: pytest.MonkeyPatch) -> None:
    # os.getcwd is a real, importable callable — perfect stand-in for a provider.
    monkeypatch.setenv("EVALKIT_PROVIDER", "os:getcwd")
    resolved = _resolve_provider()
    import os

    assert resolved is os.getcwd


def test_parametrize_from_yaml_yields_marker(fixture_yaml: Path) -> None:
    mark = parametrize_from_yaml(fixture_yaml)
    # A pytest.mark.parametrize object exposes .args = (argname, values); ids is in kwargs.
    argname, values = mark.args
    assert argname == "case"
    names = [c.name for c in values]
    assert names == ["case_one", "case_two"]


def test_parametrize_from_yaml_usable_as_decorator(fixture_yaml: Path) -> None:
    """Sanity check: the returned marker actually decorates a test function."""

    @parametrize_from_yaml(fixture_yaml)
    def _fn(case: Any) -> None:
        pass

    # Decorated function still callable; parametrize attaches pytestmark.
    assert hasattr(_fn, "pytestmark")
