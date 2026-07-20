import json
from pathlib import Path

import pytest

from evalkit import EvalCase, load_suite


def test_load_yaml_suite(fixture_yaml: Path) -> None:
    suite = load_suite(fixture_yaml)
    assert suite.name == "Sample"
    assert len(suite.cases) == 2
    assert suite.cases[0].name == "case_one"
    assert suite.cases[0].metric == "exact_match"
    assert suite.cases[1].expected == ["wor", "orl"]


def test_load_json_suite(tmp_path: Path) -> None:
    p = tmp_path / "s.json"
    p.write_text(
        json.dumps(
            {
                "name": "JsonSuite",
                "cases": [{"name": "c1", "input": "hi", "expected": "hi"}],
            }
        ),
        encoding="utf-8",
    )
    suite = load_suite(p)
    assert suite.name == "JsonSuite"
    assert suite.cases[0] == EvalCase(name="c1", input="hi", expected="hi")


def test_load_unsupported_extension(tmp_path: Path) -> None:
    p = tmp_path / "s.txt"
    p.write_text("garbage", encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported"):
        load_suite(p)


def test_load_rejects_non_mapping_top(tmp_path: Path) -> None:
    p = tmp_path / "s.yaml"
    p.write_text("- just\n- a list", encoding="utf-8")
    with pytest.raises(ValueError, match="mapping"):
        load_suite(p)


def test_load_rejects_missing_name(tmp_path: Path) -> None:
    p = tmp_path / "s.yaml"
    p.write_text("name: X\ncases:\n  - input: hi\n", encoding="utf-8")
    with pytest.raises(ValueError, match="'name'"):
        load_suite(p)


def test_load_rejects_missing_input(tmp_path: Path) -> None:
    p = tmp_path / "s.yaml"
    p.write_text("name: X\ncases:\n  - name: c1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="input"):
        load_suite(p)


def test_load_defaults_apply(tmp_path: Path) -> None:
    p = tmp_path / "s.yaml"
    p.write_text("name: X\ncases:\n  - name: c1\n    input: hello\n", encoding="utf-8")
    suite = load_suite(p)
    c = suite.cases[0]
    assert c.metric == "exact_match"
    assert c.metric_config == {}
    assert c.system is None
    assert c.tags == []
