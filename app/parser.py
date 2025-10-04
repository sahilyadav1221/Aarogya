import re
from typing import List, Dict

COMMON_TESTS = [
    'hemoglobin', 'hb', 'rbc', 'wbc', 'platelet', 'glucose', 'blood sugar', 'cholesterol',
    'hdl', 'ldl', 'triglycerides', 'creatinine', 'urea', 'bun', 'alt', 'ast', 'sgpt', 'sgot'
]


def parse_tests_from_text(text: str) -> List[Dict]:
    """Return a list of dicts with raw matches for test name/value/unit."""
    results = []

    # a simple pattern: test name ... number (optional unit)
    pattern = re.compile(r"(?P<name>[A-Za-z /]+?)\s*[:\-]?\s*(?P<value>-?\d+[.,]?\d*)\s*(?P<unit>[A-Za-z/%μμmolLngdl]+)?", re.IGNORECASE)

    for m in pattern.finditer(text):
        name = m.group('name').strip().lower()
        value = m.group('value')
        unit = m.group('unit') or None

        # heuristics: check if name contains a known test token
        if any(tok in name for tok in COMMON_TESTS):
            results.append({
                'raw': m.group(0),
                'name': name,
                'value': value,
                'unit': unit,
            })

    # fallback: try tokens separately (split by newlines)
    if not results:
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        for line in lines:
            for tok in COMMON_TESTS:
                if tok in line.lower():
                    # extract first number
                    num = re.search(r"-?\d+[.,]?\d*", line)
                    unit = re.search(r"(mg/dL|g/dL|mmol/L|%|IU/L|cells/µL|x10\^9/L)", line)
                    results.append({
                        'raw': line,
                        'name': tok,
                        'value': num.group(0) if num else None,
                        'unit': unit.group(0) if unit else None,
                    })
    return results
