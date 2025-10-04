# Aarogya Medical Report Simplifier (starter)

This is a minimal FastAPI skeleton that implements a Medical Report Simplifier API. It demonstrates a simple processing chain: OCR (for images) -> Parser -> Normalizer -> Summarizer -> Guardrails.

Files included:

- `main.py` - FastAPI app with two endpoints: `/simplify/text` and `/simplify/image`.
- `models.py` - Pydantic schemas for request/response validation.
- `ocr.py` - OCR helper using `pytesseract` + Pillow.
- `parser.py` - Minimal regex-based test/value extractor.
- `normalizer.py` - Map raw names to normalized names and attach reference ranges.
- `summarizer.py` - Rule-based plain-language summary generator.
- `guardrails.py` - Basic validation and filtering to reduce hallucinations.
- `requirements.txt` - Python dependencies.

Setup
-----

1. Create a virtual environment and activate it (Windows PowerShell):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Install Tesseract OCR on your system:

- Windows: download from https://github.com/tesseract-ocr/tesseract and add to PATH.

Run
---

Start the app with uvicorn:

```powershell
uvicorn main:app --reload
```

Usage examples
--------------

POST JSON to `/simplify/text` with body `{ "text": "...medical report text..." }`.

Upload an image to `/simplify/image` as form-data `file` (image/*), the API will run OCR first.

Notes and next steps
--------------------
- Expand parsing rules and mappings in `parser.py` and `normalizer.py`.
- Improve guardrails with allowlists and more strict schemas.
- Add unit tests and CI.
