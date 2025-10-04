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
