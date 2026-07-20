"""Six built-in metrics + a mutable registry for user extensions."""

import json
import re
from collections.abc import Callable
from difflib import SequenceMatcher
from typing import Any

Metric = Callable[..., tuple[bool, float, str]]


def exact_match(expected: Any, actual: str, **_: Any) -> tuple[bool, float, str]:
    passed = str(expected) == actual
    detail = f"exact_match: expected={expected!r} actual={actual!r}"
    return passed, 1.0 if passed else 0.0, detail


def contains(expected: Any, actual: str, **_: Any) -> tuple[bool, float, str]:
    needle = str(expected).lower()
    passed = needle in actual.lower()
    return passed, 1.0 if passed else 0.0, f"contains: looking for {needle!r}"


def contains_all(expected: Any, actual: str, **_: Any) -> tuple[bool, float, str]:
    if not isinstance(expected, list):
        return False, 0.0, "contains_all: expected must be a list of strings"
    if not expected:
        return False, 0.0, "contains_all: expected list is empty"
    hay = actual.lower()
    hits = sum(1 for e in expected if str(e).lower() in hay)
    score = hits / len(expected)
    return hits == len(expected), score, f"contains_all: {hits}/{len(expected)} substrings found"


def regex_match(expected: Any, actual: str, **_: Any) -> tuple[bool, float, str]:
    pattern = str(expected)
    passed = re.search(pattern, actual) is not None
    return passed, 1.0 if passed else 0.0, f"regex_match: pattern={pattern!r}"


def similarity(
    expected: Any, actual: str, threshold: float = 0.8, **_: Any
) -> tuple[bool, float, str]:
    score = SequenceMatcher(None, str(expected), actual).ratio()
    return score >= threshold, score, f"similarity: {score:.3f} (threshold {threshold})"


_JUDGE_PROMPT = """Grade the following LLM output against the expected answer or rubric.
Reply with ONLY a JSON object of the form:
{{"passed": true|false, "score": 0.0-1.0, "reason": "one short sentence"}}

Expected: {expected}

Actual: {actual}"""


def llm_judge(
    expected: Any,
    actual: str,
    client: Any = None,
    model: str = "claude-opus-4-8",
    **_: Any,
) -> tuple[bool, float, str]:
    """Ask an LLM to grade the actual output against the expected rubric.

    Requires a client with an Anthropic-compatible `messages.create` interface.
    Pass via ``metric_kwargs={"client": anthropic.Anthropic(), "model": "..."}``.
    """
    if client is None:
        raise ValueError("llm_judge requires a 'client' kwarg (Anthropic-compatible)")
    prompt = _JUDGE_PROMPT.format(expected=expected, actual=actual)
    response = client.messages.create(
        model=model,
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}],
    )
    text = ""
    for block in response.content:
        if getattr(block, "type", None) == "text":
            text = block.text
            break
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end < 0 or end <= start:
        return False, 0.0, f"llm_judge parse error: no JSON object in {text[:120]!r}"
    try:
        parsed = json.loads(text[start : end + 1])
    except json.JSONDecodeError as e:
        return False, 0.0, f"llm_judge parse error: {e}"
    passed = bool(parsed.get("passed"))
    score = float(parsed.get("score", 0.0))
    reason = str(parsed.get("reason", ""))
    return passed, score, f"llm_judge: {reason}"


METRICS: dict[str, Metric] = {
    "exact_match": exact_match,
    "contains": contains,
    "contains_all": contains_all,
    "regex_match": regex_match,
    "similarity": similarity,
    "llm_judge": llm_judge,
}
