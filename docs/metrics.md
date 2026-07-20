# Metrics

Every metric is a callable:

```python
Metric = Callable[[Any, str, ...], tuple[bool, float, str]]
#                  expected  actual  **cfg    passed  score  detail
```

- `passed: bool` — did the case pass?
- `score: float` — a scalar in `[0.0, 1.0]` for aggregate reporting
- `detail: str` — one-line explanation shown in the report

## Built-in metrics

| Name | Purpose | Notes |
|---|---|---|
| `exact_match` | `actual == expected` | Case-sensitive |
| `contains` | Substring check | Case-insensitive |
| `contains_all` | Every string in `expected` (list) appears in `actual` | Score = fraction found |
| `regex_match` | `re.search(expected, actual)` | Full Python regex |
| `similarity` | `SequenceMatcher(expected, actual).ratio()` | Character-level, not semantic |
| `llm_judge` | Uses an LLM to grade against rubric | Requires `client` in `metric_kwargs` |

## Custom metrics

Register your own:

```python
from evalkit import METRICS

def levenshtein_close(expected: str, actual: str, max_dist: int = 3, **_) -> tuple[bool, float, str]:
    dist = levenshtein(expected, actual)
    passed = dist <= max_dist
    score = max(0.0, 1.0 - dist / max(len(expected), 1))
    return passed, score, f"levenshtein distance: {dist} (allow <= {max_dist})"

METRICS["levenshtein_close"] = levenshtein_close
```

Then use it in a YAML case:

```yaml
- name: fuzzy_match
  input: "..."
  expected: "The quick brown fox"
  metric: levenshtein_close
  metric_config:
    max_dist: 5
```

## LLM judge details

The judge prompts a model with the expected rubric + actual output and asks for JSON `{"passed": bool, "score": float, "reason": str}`. It's opinionated but works well for open-ended evals (tone, format, "is this helpful?").

Trade-offs:
- **Cost**: each case costs a model call
- **Non-determinism**: identical inputs may score differently across runs (use `similarity` for exact-shape checks)
- **Circularity**: judging a model with the same model has known biases — use a different judge model where possible
