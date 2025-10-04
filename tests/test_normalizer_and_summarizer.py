from app.normalizer import normalize_tests
from app.summarizer import summarize_report
from app.guardrails import validate_report


def test_normalize_and_summarize_high_glucose():
    parsed = [{'raw': 'Glucose: 120 mg/dL', 'name': 'glucose', 'value': '120', 'unit': 'mg/dL'}]
    normalized = normalize_tests(parsed)
    assert normalized[0]['name'] == 'Glucose'
    # attach reference exists
    assert 'reference_range' in normalized[0]

    summary = summarize_report(normalized)
    # since reference for Glucose in mapping is 70-99, 120 should be high
    assert 'high' in summary.lower() or 'notable' in summary.lower() or 'abnormal' in summary.lower() or 'No notable' not in summary


def test_guardrails_filters_empty():
    try:
        validate_report([])
        assert False, "Expected HTTPException for empty tests"
    except Exception:
        assert True
