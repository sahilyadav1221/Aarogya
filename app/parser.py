import re
from typing import List, Dict


def clean_text_for_parsing(text: str) -> str:
    """Basic cleaning for incoming text before parsing.

    - normalize newline formats
    - replace non-breaking spaces
    - collapse multiple spaces and blank lines
    - remove simple OCR hyphenation artifacts
    - strip control characters
    """
    if not text:
        return ''
    # normalize CRLF and CR
    text = re.sub(r"\r\n|\r", "\n", text)
    # non-breaking spaces
    text = text.replace('\u00A0', ' ')
    # collapse multiple spaces/tabs
    text = re.sub(r"[ \t]+", " ", text)
    # collapse multiple blank lines
    text = re.sub(r"\n{2,}", "\n\n", text)
    # fix common OCR hyphenation across line breaks: 'glu-\ncose' -> 'glucose'
    text = re.sub(r"-\n\s*", "", text)
    # remove C0 control chars except newline and tab
    text = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]+", "", text)
    return text.strip()


def normalize_line_breaks(text: str) -> List[str]:
    """Return a list of non-empty, cleaned lines ready for downstream parsing."""
    cleaned = clean_text_for_parsing(text)
    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    return lines


def parse_tests_from_text(text: str) -> List[Dict]:
    """Parse cleaned text and return candidate name/value/unit dicts.

    This parser is intentionally generic: it returns candidate records for
    downstream normalizers and guardrails to validate. It does not contain
    domain-specific allowlists or hardcoded test names.
    """
    text = clean_text_for_parsing(text)
    results: List[Dict] = []

    # pattern: <name-like> [:-]? <number> [unit]
    pattern = re.compile(
        r"(?P<name>[A-Za-z0-9%/\-\.\(\) ]+?)\s*[:\-]?\s*(?P<value>-?\d+[.,]?\d*)\s*(?P<unit>[A-Za-z/%µμmolLgIU\^\d\-\s\/]+)?",
        re.IGNORECASE,
    )

    for m in pattern.finditer(text):
        name_raw = m.group('name').strip()
        value = m.group('value')
        unit = (m.group('unit') or '').strip() or None
        results.append({'raw': m.group(0), 'name': name_raw, 'value': value, 'unit': unit})

    # If nothing found, try a line-by-line heuristic to capture value-bearing lines
    if not results:
        lines = normalize_line_breaks(text)
        for line in lines:
            num = re.search(r"-?\d+[.,]?\d*", line)
            if num:
                # attempt to find a unit-like token after the number
                unit_match = re.search(r"[A-Za-z/%µμmolLgIU\^\d\-\s\/]+", line[num.end():])
                results.append({
                    'raw': line,
                    'name': line,
                    'value': num.group(0),
                    'unit': unit_match.group(0).strip() if unit_match else None,
                })

    return results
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
