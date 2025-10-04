from typing import List, Dict


def summarize_report(tests: List[Dict]) -> str:
    """Produce a short plain-language summary from normalized tests.

    Rule-based: mention high/low values compared to available reference ranges.
    """
    notable = []
    for t in tests:
        name = t.get('name')
        val = t.get('value')
        ref = t.get('reference_range')

        if not val:
            continue

        # simple numeric compare when reference present and single numeric bounds
        if ref:
            # try to extract a numeric range like 70-99
            import re
            m = re.search(r"(\d+[.,]?\d*)\s*-\s*(\d+[.,]?\d*)", ref)
            try:
                if m:
                    low = float(m.group(1))
                    high = float(m.group(2))
                    val_num = float(val.replace(',', '.'))
                    if val_num < low:
                        notable.append(f"{name} is low ({val}{(' '+(t.get('unit') or '')).strip()}).")
                    elif val_num > high:
                        notable.append(f"{name} is high ({val}{(' '+(t.get('unit') or '')).strip()}).")
                # else: can't compare
            except Exception:
                pass

    if not notable:
        return "No notable abnormalities detected based on available reference ranges."

    return ' '.join(notable)
