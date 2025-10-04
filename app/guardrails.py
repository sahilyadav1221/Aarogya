from typing import List, Dict
from fastapi import HTTPException


def validate_report(tests: List[Dict]) -> List[Dict]:
    """Basic guardrails:
    - Ensure we have at least one real test
    - Reject entries without a name
    - Optionally filter out hallucinated tests (very short/invalid names)
    """
    if not tests:
        raise HTTPException(status_code=400, detail="No tests found in report")

    filtered = []
    for t in tests:
        name = (t.get('name') or '').strip()
        if not name or len(name) < 2:
            # suspicious/hallucinated
            continue

        # require either a value or a reference range to include
        if not t.get('value') and not t.get('reference_range'):
            continue

        filtered.append(t)

    if not filtered:
        raise HTTPException(status_code=400, detail="Extracted tests were invalid or filtered out by guardrails")

    return filtered
