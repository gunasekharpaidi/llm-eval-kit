from pathlib import Path

from evalkit import EvalCase, EvalResult, render_html, write_report


def _sample_results() -> list[EvalResult]:
    return [
        EvalResult(
            case=EvalCase(name="pass_case", input="x", expected="x", metric="exact_match"),
            actual="x",
            passed=True,
            score=1.0,
            metric="exact_match",
            detail="ok",
        ),
        EvalResult(
            case=EvalCase(name="fail_case", input="y", expected="z", metric="exact_match"),
            actual="y",
            passed=False,
            score=0.0,
            metric="exact_match",
            detail="mismatch",
        ),
        EvalResult(
            case=EvalCase(name="error_case", input="q", metric="exact_match"),
            actual="",
            passed=False,
            score=0.0,
            metric="exact_match",
            error="boom",
        ),
    ]


def test_render_html_contains_summary() -> None:
    html = render_html(_sample_results(), title="MyTitle")
    assert "<title>MyTitle</title>" in html
    assert "Passed:</strong> 1/3" in html
    assert "Errors:</strong> 1" in html


def test_render_html_marks_each_case() -> None:
    html = render_html(_sample_results())
    assert 'class="case pass"' in html
    assert 'class="case fail"' in html
    assert 'class="case error"' in html


def test_render_html_escapes_special_characters() -> None:
    results = [
        EvalResult(
            case=EvalCase(
                name="html_in_input",
                input="<script>alert(1)</script>",
                metric="exact_match",
            ),
            actual="&amp;",
            passed=False,
            score=0.0,
            metric="exact_match",
        )
    ]
    html = render_html(results)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_write_report_writes_file(tmp_path: Path) -> None:
    out = tmp_path / "report.html"
    result_path = write_report(_sample_results(), out, title="X")
    assert result_path == out
    assert out.exists()
    text = out.read_text(encoding="utf-8")
    assert "<title>X</title>" in text


def test_render_html_empty_results() -> None:
    html = render_html([])
    assert "Passed:</strong> 0/0" in html
    assert "Mean score:</strong> 0.000" in html
