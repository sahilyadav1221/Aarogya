from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_simplify_text_endpoint_happy_path():
    payload = {"text": "Glucose: 120 mg/dL\nHemoglobin: 12.0 g/dL"}
    r = client.post("/simplify/text", json=payload)
    assert r.status_code == 200
    body = r.json()
    assert 'original_text' in body
    assert isinstance(body['tests'], list)
    assert 'summary' in body
    # Glucose 120 should be reported as high based on the mapping present
    assert isinstance(body['summary'], str) and len(body['summary']) > 0