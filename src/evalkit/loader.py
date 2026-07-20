"""Load an EvalSuite from a YAML or JSON file."""

import json
from pathlib import Path
from typing import Any

import yaml

from evalkit.models import EvalCase, EvalSuite


def load_suite(path: str | Path) -> EvalSuite:
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    data: Any
    if p.suffix in (".yaml", ".yml"):
        data = yaml.safe_load(text)
    elif p.suffix == ".json":
        data = json.loads(text)
    else:
        raise ValueError(f"Unsupported suite file extension: {p.suffix}")

    if not isinstance(data, dict):
        raise ValueError(
            f"Suite file must contain a mapping at the top level; got {type(data).__name__}"
        )

    raw_cases = data.get("cases", [])
    if not isinstance(raw_cases, list):
        raise ValueError("'cases' must be a list")

    cases: list[EvalCase] = []
    for i, raw in enumerate(raw_cases):
        if not isinstance(raw, dict):
            raise ValueError(f"case {i} must be a mapping, got {type(raw).__name__}")
        if "name" not in raw:
            raise ValueError(f"case {i} is missing 'name'")
        if "input" not in raw:
            raise ValueError(f"case {raw['name']!r} is missing 'input'")
        cases.append(
            EvalCase(
                name=str(raw["name"]),
                input=str(raw["input"]),
                expected=raw.get("expected"),
                metric=str(raw.get("metric", "exact_match")),
                metric_config=dict(raw.get("metric_config") or {}),
                system=raw.get("system"),
                tags=list(raw.get("tags") or []),
            )
        )

    return EvalSuite(
        name=str(data.get("name", p.stem)),
        description=str(data.get("description", "")),
        cases=cases,
    )
