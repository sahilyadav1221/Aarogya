from typing import List, Dict

_NAME_MAP = {
    'hb': 'Hemoglobin',
    'hemoglobin': 'Hemoglobin',
    'glucose': 'Glucose',
    'blood sugar': 'Glucose',
    'wbc': 'WBC',
    'rbc': 'RBC',
    'platelet': 'Platelet Count',
    'hdl': 'HDL Cholesterol',
    'ldl': 'LDL Cholesterol',
    'triglycerides': 'Triglycerides',
    'creatinine': 'Creatinine',
    'urea': 'Urea',
    'alt': 'ALT',
    'ast': 'AST',
}

_REF_RANGES = {
    'Hemoglobin': 'M:13.5-17.5 g/dL, F:12.0-15.5 g/dL',
    'Glucose': '70-99 mg/dL (fasting)',
    'WBC': '4.0-11.0 x10^9/L',
    'Platelet Count': '150-450 x10^9/L',
    'Creatinine': '0.6-1.3 mg/dL',
}


def normalize_tests(parsed: List[Dict]) -> List[Dict]:
    """Map raw parsed tests to normalized structure with reference ranges.

    This function is intentionally minimal — extend mappings as needed.
    """
    out = []
    for item in parsed:
        raw_name = item.get('name', '').lower()
        # find best key in name map
        key = None
        for k in _NAME_MAP:
            if k in raw_name:
                key = _NAME_MAP[k]
                break

        normalized_name = key or item.get('name', '').title()
        reference = _REF_RANGES.get(normalized_name)

        out.append({
            'name': normalized_name,
            'value': item.get('value'),
            'unit': item.get('unit'),
            'reference_range': reference,
            'raw': item.get('raw'),
        })

    return out
