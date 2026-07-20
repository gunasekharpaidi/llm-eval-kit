"""Single-file HTML report generation. Pure string manipulation, no external CSS."""

from pathlib import Path

from evalkit.models import EvalResult

_HTML_TEMPLATE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>
body {{
  font-family: system-ui, sans-serif;
  max-width: 1000px;
  margin: 2em auto;
  padding: 0 1em;
  color: #222;
}}
.summary {{
  background: #f4f4f4;
  padding: 1em;
  border-radius: 6px;
  margin-bottom: 2em;
}}
.summary div {{ margin: 0.2em 0; }}
.case {{
  border: 1px solid #ddd;
  border-radius: 6px;
  padding: 1em;
  margin-bottom: 1em;
  background: #fff;
}}
.case.pass {{ border-left: 4px solid #4c8; }}
.case.fail {{ border-left: 4px solid #e64; }}
.case.error {{ border-left: 4px solid #c24; background: #fff0f0; }}
.name {{ font-weight: 600; font-size: 1.05em; }}
.tag {{ font-family: monospace; color: #666; font-size: 0.9em; margin-left: 0.5em; }}
.field {{ margin-top: 0.5em; }}
.field strong {{ display: inline-block; min-width: 5em; }}
pre {{
  background: #f7f7f7;
  padding: 0.5em 0.7em;
  border-radius: 4px;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-word;
  margin: 0.2em 0;
  font-size: 0.9em;
}}
</style></head><body>
<h1>{title}</h1>
<div class="summary">
  <div><strong>Passed:</strong> {passed}/{total} ({pct:.1f}%)</div>
  <div><strong>Errors:</strong> {errors}</div>
  <div><strong>Mean score:</strong> {mean_score:.3f}</div>
</div>
{cases_html}
</body></html>"""

_CASE_TEMPLATE = """<div class="case {css_class}">
  <div class="name">{name}<span class="tag">[{metric}: {score:.2f}]</span></div>
  <div class="field"><strong>Input:</strong><pre>{input}</pre></div>
  {expected_html}
  <div class="field"><strong>Actual:</strong><pre>{actual}</pre></div>
  <div class="field"><strong>Detail:</strong> {detail}</div>
</div>"""


def _escape(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def render_html(results: list[EvalResult], title: str = "Eval Report") -> str:
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    errors = sum(1 for r in results if r.error is not None)
    mean_score = sum(r.score for r in results) / total if total else 0.0
    pct = (passed / total * 100) if total else 0.0

    parts: list[str] = []
    for r in results:
        css = "error" if r.error else ("pass" if r.passed else "fail")
        expected_html = ""
        if r.case.expected is not None:
            expected_html = (
                f'<div class="field"><strong>Expected:</strong>'
                f"<pre>{_escape(str(r.case.expected))}</pre></div>"
            )
        detail_html = _escape(r.error) if r.error else _escape(r.detail)
        parts.append(
            _CASE_TEMPLATE.format(
                css_class=css,
                name=_escape(r.case.name),
                metric=r.metric,
                score=r.score,
                input=_escape(r.case.input),
                expected_html=expected_html,
                actual=_escape(r.actual),
                detail=detail_html,
            )
        )

    return _HTML_TEMPLATE.format(
        title=_escape(title),
        passed=passed,
        total=total,
        pct=pct,
        errors=errors,
        mean_score=mean_score,
        cases_html="\n".join(parts),
    )


def write_report(
    results: list[EvalResult], output_path: str | Path, title: str = "Eval Report"
) -> Path:
    p = Path(output_path)
    p.write_text(render_html(results, title=title), encoding="utf-8")
    return p
