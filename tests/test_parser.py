from app.parser import parse_tests_from_text


def test_parse_simple_hemoglobin():
    text = "Hemoglobin: 12.5 g/dL"
    parsed = parse_tests_from_text(text)
    assert isinstance(parsed, list)
    assert len(parsed) >= 1
    p = parsed[0]
    assert 'hemoglobin' in p['name'].lower()
    assert p['value'] == '12.5'
    text = "Hemoglobin: 12.5 g/dL"
    parsed = parse_tests_from_text(text)
    assert isinstance(parsed, list)
    assert len(parsed) >= 1
    p = parsed[0]
    assert 'hemoglobin' in p['name'].lower()
    assert p['value'] == '12.5'
