# llm-eval-kit

> Lightweight LLM evaluation framework. Declarative YAML test suites, six built-in metrics, HTML reports, pytest-native.

[![CI](https://github.com/gunasekharpaidi/llm-eval-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/gunasekharpaidi/llm-eval-kit/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/github/license/gunasekharpaidi/llm-eval-kit.svg)](https://github.com/gunasekharpaidi/llm-eval-kit/blob/main/LICENSE)

Write LLM eval suites in YAML. Run them with pytest or a plain Python script. Get a shareable HTML report. No LangChain, no external embedding APIs required.

## Install

```bash
pip install evalkit
# or from source
pip install git+https://github.com/gunasekharpaidi/llm-eval-kit
```

## 30-second quickstart

**1. Write a suite** (`evals/basic.eval.yaml`):

```yaml
name: Basic Sanity
cases:
  - name: capital
    input: "What is the capital of France?"
    expected: "Paris"
    metric: contains

  - name: greeting
    input: "Say hi in one word."
    expected: "^(hi|hello|hey)"
    metric: regex_match

  - name: math
    input: "Compute 2 + 2. Reply with just the number."
    expected: "4"
    metric: exact_match
```

**2. Run it** (`run_evals.py`):

```python
from evalkit import load_suite, run_suite, write_report

def my_provider(input_text: str, system: str | None) -> str:
    # Plug in Anthropic, OpenAI, a mock, whatever
    ...

suite = load_suite("evals/basic.eval.yaml")
results = run_suite(suite, my_provider)
write_report(results, "report.html", title=suite.name)

passed = sum(1 for r in results if r.passed)
print(f"{passed}/{len(results)} passed")
```

Open `report.html` — pass/fail per case with actual vs expected diffs.

## Metrics

| Metric | Passed when | Config |
|---|---|---|
| `exact_match` | `actual == expected` | — |
| `contains` | `expected` substring in `actual` (case-insensitive) | — |
| `contains_all` | every string in `expected` (a list) appears in `actual` | — |
| `regex_match` | `re.search(expected, actual)` matches | — |
| `similarity` | `SequenceMatcher(expected, actual).ratio() >= threshold` | `threshold` (default 0.8) |
| `llm_judge` | LLM judge model says passed | `client`, `model` |

Add your own metrics — see [`docs/metrics.md`](docs/metrics.md).

## pytest integration

**Option A — automatic discovery.** Any `*.eval.yaml` file becomes a set of pytest cases. Set the provider via env var:

```bash
export EVALKIT_PROVIDER=my_module:my_provider_func
pytest evals/
```

**Option B — explicit parametrization.** Use your normal pytest fixtures:

```python
from evalkit import parametrize_from_yaml, run_case

@parametrize_from_yaml("evals/basic.eval.yaml")
def test_basic(case, anthropic_provider):
    result = run_case(case, anthropic_provider)
    assert result.passed, result.detail
```

## LLM-as-judge

```yaml
- name: is the tone friendly?
  input: "Rewrite this rudely-worded email in a friendly tone."
  expected: "Sounds warm and collaborative."   # rubric, not exact text
  metric: llm_judge
```

Pass the judge client:

```python
import anthropic
results = run_suite(
    suite,
    my_provider,
    metric_kwargs={"client": anthropic.Anthropic(), "model": "claude-opus-4-8"},
)
```

## Layout

```
src/evalkit/
├── models.py     # EvalCase, EvalResult, EvalSuite
├── metrics.py    # six built-in metrics + registry
├── loader.py     # YAML/JSON -> EvalSuite
├── runner.py     # run_case, run_suite
├── report.py     # HTML report generator
└── plugin.py     # pytest plugin (pytest_collect_file)
```

## Stack

Python 3.11 · PyYAML · pytest · (optional) anthropic for `llm_judge`

## License

MIT
