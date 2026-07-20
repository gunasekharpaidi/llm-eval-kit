from pathlib import Path

import pytest


@pytest.fixture
def fixture_yaml(tmp_path: Path) -> Path:
    p = tmp_path / "sample.eval.yaml"
    p.write_text(
        "name: Sample\n"
        "cases:\n"
        "  - name: case_one\n"
        "    input: hello\n"
        "    expected: hello\n"
        "    metric: exact_match\n"
        "  - name: case_two\n"
        "    input: world\n"
        "    expected: [wor, orl]\n"
        "    metric: contains_all\n",
        encoding="utf-8",
    )
    return p
