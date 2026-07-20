from typing import Any

import pytest

from evalkit import METRICS, contains, contains_all, exact_match, llm_judge, regex_match, similarity


def test_exact_match_pass() -> None:
    passed, score, _ = exact_match("Paris", "Paris")
    assert passed is True
    assert score == 1.0


def test_exact_match_fail() -> None:
    passed, score, _ = exact_match("Paris", "paris")
    assert passed is False
    assert score == 0.0


def test_contains_case_insensitive() -> None:
    passed, score, _ = contains("paris", "The capital is Paris.")
    assert passed is True
    assert score == 1.0


def test_contains_missing() -> None:
    passed, _, _ = contains("Berlin", "The capital is Paris.")
    assert passed is False


def test_contains_all_all_present() -> None:
    passed, score, _ = contains_all(["red", "blue", "yellow"], "colors: red, blue, and yellow.")
    assert passed is True
    assert score == 1.0


def test_contains_all_partial() -> None:
    passed, score, _ = contains_all(["red", "blue", "green"], "red and blue")
    assert passed is False
    assert score == pytest.approx(2 / 3)


def test_contains_all_expects_list() -> None:
    passed, _, detail = contains_all("not a list", "anything")
    assert passed is False
    assert "list" in detail


def test_regex_match_basic() -> None:
    passed, _, _ = regex_match(r"^(hi|hello)", "hello there")
    assert passed is True


def test_regex_match_fails() -> None:
    passed, _, _ = regex_match(r"^goodbye", "hello there")
    assert passed is False


def test_similarity_above_threshold() -> None:
    passed, score, _ = similarity("hello world", "hello world!", threshold=0.8)
    assert passed is True
    assert score > 0.8


def test_similarity_below_threshold() -> None:
    passed, _, _ = similarity("hello world", "completely different", threshold=0.8)
    assert passed is False


def test_registry_contains_all_builtins() -> None:
    expected = ["exact_match", "contains", "contains_all", "regex_match", "similarity", "llm_judge"]
    for name in expected:
        assert name in METRICS


# --- llm_judge --------------------------------------------------------------


class _FakeBlock:
    def __init__(self, text: str) -> None:
        self.text = text
        self.type = "text"


class _FakeResponse:
    def __init__(self, text: str) -> None:
        self.content = [_FakeBlock(text)]


class _FakeMessages:
    def __init__(self, response_text: str) -> None:
        self.response_text = response_text

    def create(self, **_: Any) -> _FakeResponse:
        return _FakeResponse(self.response_text)


class _FakeClient:
    def __init__(self, response_text: str) -> None:
        self.messages = _FakeMessages(response_text)


def test_llm_judge_parses_json_verdict() -> None:
    client = _FakeClient('{"passed": true, "score": 0.9, "reason": "friendly tone"}')
    passed, score, detail = llm_judge("friendly", "hi there friend!", client=client)
    assert passed is True
    assert score == pytest.approx(0.9)
    assert "friendly tone" in detail


def test_llm_judge_extracts_json_from_preamble() -> None:
    client = _FakeClient('Sure! {"passed": false, "score": 0.2, "reason": "rude"}')
    passed, _, _ = llm_judge("friendly", "go away", client=client)
    assert passed is False


def test_llm_judge_handles_malformed_response() -> None:
    client = _FakeClient("no json anywhere")
    passed, score, detail = llm_judge("x", "y", client=client)
    assert passed is False
    assert score == 0.0
    assert "parse error" in detail


def test_llm_judge_requires_client() -> None:
    with pytest.raises(ValueError, match="client"):
        llm_judge("x", "y")
