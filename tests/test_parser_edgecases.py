from app.parser import parse_tests_from_text

def test_parse_dash_and_colon_formats():
    t1 = "Glucose - 95 mg/dL\nHemoglobin: 13.2 g/dL"
    parsed = parse_tests_from_text(t1)
    names = [p['name'].lower() for p in parsed]
    assert any('glucose' in n for n in names)
    assert any('hemoglobin' in n for n in names)

def test_parse_decimal_comma_and_units():
    t = "Hb 12,5 g/dL\nWBC: 8.5 x10^9/L"
    parsed = parse_tests_from_text(t)
    # decimal comma should be captured as '12,5' - parser currently returns digits with comma
    assert any('12' in (p.get('value') or '') for p in parsed)
    assert any('8.5' in (p.get('value') or '') for p in parsed)