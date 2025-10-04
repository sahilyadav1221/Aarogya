from fastapi.testclient import TestClient
from main import app
import io
from unittest import mock

client = TestClient(app)

# monkeypatch approach to replace ocr_image_to_text
def fake_ocr(_):
    # return a text string that the parser can detect
    return "Glucose: 130 mg/dL\nHemoglobin: 14.0 g/dL"

def test_image_endpoint_with_mock(monkeypatch):
    # patch the ocr function imported in main (where it's used)
    monkeypatch.setattr('main.ocr_image_to_text', lambda file: fake_ocr(file))

    # create a fake image file (content doesn't matter because OCR is mocked)
    file_bytes = io.BytesIO(b"fakeimagecontent")
    files = {'file': ('fake.png', file_bytes, 'image/png')}
    r = client.post("/simplify/image", files=files)
    assert r.status_code == 200
    body = r.json()
    assert 'tests' in body and isinstance(body['tests'], list)
    # glucose 130 should appear in the tests
    assert any('Glucose' in t['name'] or 'glucose' in (t.get('name') or '').lower() for t in body['tests'])