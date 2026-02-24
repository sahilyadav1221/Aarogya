from pydantic import BaseModel, Field, validator
from typing import Optional
from fastapi import UploadFile, HTTPException


class TextInput(BaseModel):
    text: str = Field(..., description="Raw medical report text")

    @validator('text')
    def must_not_be_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('text must not be blank')
        return v.strip()


class ImageValidationOptions(BaseModel):
    allowed_types: Optional[list] = Field(default_factory=lambda: ['image/png', 'image/jpeg', 'image/jpg', 'image/tiff'])
    max_bytes: int = Field(10_000_000, description='Maximum allowed file size in bytes')


def validate_upload_file(file: UploadFile, opts: ImageValidationOptions = ImageValidationOptions()):
    """Validate an UploadFile for type and size. Raises HTTPException on failure."""
    if not file:
        raise HTTPException(status_code=400, detail='No file uploaded')
    if file.content_type not in opts.allowed_types:
        raise HTTPException(status_code=415, detail=f'Unsupported media type: {file.content_type}')

    # size check: UploadFile doesn't expose size directly; we rely on reading to enforce size in OCR helper
    return True
from pydantic import BaseModel, Field, validator
from typing import List, Optional


class TestResult(BaseModel):
    name: str = Field(..., description="Normalized test name")
    value: Optional[str] = Field(None, description="Measured value as string")
    unit: Optional[str] = Field(None, description="Unit for the measured value")
    reference_range: Optional[str] = Field(None, description="Normal reference range if known")
    raw: Optional[str] = Field(None, description="Raw text snippet extracted from report")


class SimplifiedReport(BaseModel):
    original_text: str = Field(..., description="Original extracted or provided text")
    tests: List[TestResult] = Field(..., description="List of extracted and normalized tests")
    summary: str = Field(..., description="Plain-language summary of notable findings")


class TextInput(BaseModel):
    text: str

    @validator('text')
    def must_not_be_blank(cls, v):
        if not v or not v.strip():
            raise ValueError('text must not be blank')
        return v
