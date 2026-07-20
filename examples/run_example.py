"""Run the bundled example eval suite against a deterministic mock provider.

No API key required. Demonstrates the full loader -> runner -> report pipeline.
"""

from pathlib import Path

from evalkit import load_suite, run_suite, write_report

_HERE = Path(__file__).parent
_REPORT = _HERE / "example.report.html"


def mock_provider(input_text: str, system: str | None) -> str:
    """Scripted responses that exercise every metric outcome."""
    text = input_text.lower()
    if "capital of france" in text:
        return "The capital of France is Paris."
    if "say hi" in text:
        return "hello"
    if "compute 2 + 2" in text:
        return "4"
    if "primary colors" in text:
        return "The primary colors are red, blue, and yellow."
    if "photosynthesis" in text:
        return "Plants use sunlight and chlorophyll to convert CO2 into energy."
    return "I don't know."


def main() -> None:
    suite = load_suite(_HERE / "example.eval.yaml")
    results = run_suite(suite, mock_provider)
    write_report(results, _REPORT, title=suite.name)

    passed = sum(1 for r in results if r.passed)
    total = len(results)
    print(f"{passed}/{total} passed")
    print(f"Report: {_REPORT}")


if __name__ == "__main__":
    main()
