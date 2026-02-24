from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any

from app.models import TextInput, validate_upload_file, ImageValidationOptions
from app.ocr import preprocess_and_ocr
from app.parser import clean_text_for_parsing, normalize_line_breaks


app = FastAPI(title="Aarogya Medical Report Simplifier - Extraction API")

# CORS: allow the frontend dev server during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.post('/extract/text')
async def extract_text(body: TextInput) -> Dict[str, Any]:
    """Validate and return cleaned/structured text ready for parsing.

    Response JSON: { 'clean_text': str, 'lines': [str] }
    """
    raw_text = body.text
    try:
        cleaned = clean_text_for_parsing(raw_text)
        lines = normalize_line_breaks(cleaned)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f'Text cleaning failed: {e}')

    return JSONResponse(content={"clean_text": cleaned, "lines": lines})


@app.post('/extract/image')
async def extract_image(file: UploadFile = File(...)) -> Dict[str, Any]:
    """Accept an image, preprocess it, and return OCR-extracted text and metadata.

    Response JSON: { 'text': str, 'metadata': {...} }
    """
    # validate basic upload
    try:
        validate_upload_file(file, ImageValidationOptions())
    except HTTPException:
        # re-raise to preserve status code/message
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        ocr_result = await preprocess_and_ocr(file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f'OCR processing failed: {e}')

    return JSONResponse(content=ocr_result)

