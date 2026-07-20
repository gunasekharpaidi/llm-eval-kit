from evalkit import EvalCase, EvalSuite, run_case, run_suite


def _echo_provider(text: str, _system: str | None) -> str:
    return text


def _crash_provider(_text: str, _system: str | None) -> str:
    raise RuntimeError("boom")


def test_run_case_success() -> None:
    case = EvalCase(name="c", input="hello", expected="hello", metric="exact_match")
    result = run_case(case, _echo_provider)
    assert result.passed is True
    assert result.actual == "hello"
    assert result.score == 1.0
    assert result.error is None


def test_run_case_provider_exception_captured() -> None:
    case = EvalCase(name="c", input="x", metric="exact_match")
    result = run_case(case, _crash_provider)
    assert result.passed is False
    assert result.error is not None
    assert "boom" in result.error


def test_run_case_unknown_metric() -> None:
    case = EvalCase(name="c", input="x", metric="does_not_exist")
    result = run_case(case, _echo_provider)
    assert result.passed is False
    assert result.error is not None
    assert "Unknown metric" in result.error


def test_run_case_metric_exception_captured() -> None:
    def _bad_metric(_expected: object, _actual: str, **_: object) -> tuple[bool, float, str]:
        raise ValueError("bad")

    case = EvalCase(name="c", input="x", metric="bad")
    result = run_case(case, _echo_provider, metrics={"bad": _bad_metric})
    assert result.passed is False
    assert result.error is not None
    assert "bad" in result.error


def test_run_case_passes_metric_config() -> None:
    case = EvalCase(
        name="c",
        input="hello",
        expected="hello_world",
        metric="similarity",
        metric_config={"threshold": 0.3},
    )
    result = run_case(case, _echo_provider)
    assert result.passed is True


def test_run_suite_returns_result_per_case() -> None:
    suite = EvalSuite(
        name="s",
        cases=[
            EvalCase(name="a", input="hi", expected="hi", metric="exact_match"),
            EvalCase(name="b", input="wrong", expected="right", metric="exact_match"),
        ],
    )
    results = run_suite(suite, _echo_provider)
    assert len(results) == 2
    assert results[0].passed is True
    assert results[1].passed is False


def test_metric_kwargs_override_case_config() -> None:
    calls: list[float] = []

    def _tracked(
        _expected: object,
        _actual: str,
        threshold: float = 0.0,
        **_: object,
    ) -> tuple[bool, float, str]:
        calls.append(threshold)
        return True, 1.0, ""

    case = EvalCase(
        name="c",
        input="x",
        metric="tracked",
        metric_config={"threshold": 0.1},
    )
    run_case(case, _echo_provider, metrics={"tracked": _tracked}, metric_kwargs={"threshold": 0.9})
    # metric_kwargs win over case metric_config
    assert calls == [0.9]
