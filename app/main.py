from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from typing import List, Optional

from app.models import TextInput, SimplifiedReport
from app.ocr import ocr_image_to_text
from app.parser import parse_tests_from_text
from app.normalizer import normalize_tests
from app.summarizer import summarize_report
from app.guardrails import validate_report


app = FastAPI(title="Aarogya Medical Report Simplifier")


@app.post('/simplify/text', response_model=SimplifiedReport)
async def simplify_text(body: TextInput):
    """Simplify a plain-text medical report."""
    raw_text = body.text
    if not raw_text or not raw_text.strip():
        raise HTTPException(status_code=400, detail="Empty text provided")

    parsed = parse_tests_from_text(raw_text)
    normalized = normalize_tests(parsed)
    summary = summarize_report(normalized)

    # guardrails may raise HTTPException for invalid reports
    validated = validate_report(normalized)

    result = {
        "original_text": raw_text,
        "tests": validated,
        "summary": summary,
    }
    return JSONResponse(content=result)


@app.post('/simplify/image', response_model=SimplifiedReport)
async def simplify_image(file: UploadFile = File(...)):
    """Accept an image, run OCR, then simplify."""
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="Uploaded file is not an image")

    try:
        text = await ocr_image_to_text(file)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR failed: {e}")

    parsed = parse_tests_from_text(text)
    normalized = normalize_tests(parsed)
    summary = summarize_report(normalized)
    validated = validate_report(normalized)

    result = {
        "original_text": text,
        "tests": validated,
        "summary": summary,
    }
    return JSONResponse(content=result)
