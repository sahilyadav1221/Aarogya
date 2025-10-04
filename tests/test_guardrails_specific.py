import pytest
from app.guardrails import validate_report
from fastapi import HTTPException

def test_guardrails_rejects_only_raw_without_value_or_ref():
    # no value and no reference_range -> should be filtered out
    with pytest.raises(HTTPException):
        validate_report([{'name': 'Unknown', 'raw': 'abc'}])

def test_guardrails_accepts_valid_entry():
    entries = [{'name': 'Hemoglobin', 'value': '13.0', 'unit': 'g/dL', 'reference_range': '12-15'}]
    out = validate_report(entries)
    assert len(out) == 1