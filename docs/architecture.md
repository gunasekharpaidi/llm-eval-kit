# Architecture

Four modules, each with one job:

```mermaid
flowchart LR
    YAML[*.eval.yaml] -->|loader| Suite[EvalSuite]
    Suite -->|runner| Results[list of EvalResult]
    Provider[user provider fn] --> Runner[run_case]
    Metrics[metrics.py] --> Runner
    Results -->|report| HTML[report.html]
    Results -->|pytest plugin| PytestReport[pytest output]
```

- **`models.py`** — plain dataclasses (`EvalCase`, `EvalResult`, `EvalSuite`). No behavior.
- **`loader.py`** — reads YAML/JSON, returns `EvalSuite`. No metric awareness.
- **`metrics.py`** — dictionary of pure functions. Signature: `(expected, actual, **kwargs) -> (passed, score, detail)`.
- **`runner.py`** — glues the three: takes a case, calls the user's provider, looks up the metric, returns `EvalResult`.
- **`report.py`** — pure function `results -> html string`. No I/O beyond `write_report`.
- **`plugin.py`** — pytest hook layer. Optional; skip if you use `parametrize_from_yaml` in your own tests.

## Provider contract

```python
Provider = Callable[[str, str | None], str]
```

Takes `(input, system_prompt)` and returns the model's raw output text. Whether it's Anthropic, OpenAI, local llama.cpp, or a hardcoded fake — the framework doesn't care.

## Why not sentence-transformers for similarity?

The `similarity` metric uses `difflib.SequenceMatcher`. This isn't semantic similarity — it's character-level. Real semantic sim would need `sentence-transformers` (~400MB) or an embedding API (external dep, latency, cost). The trade-off: this library stays tiny and fully offline. Users who need semantic sim can register their own metric (see `docs/metrics.md`).
