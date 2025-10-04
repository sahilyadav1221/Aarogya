from fastapi import UploadFile
from io import BytesIO
from typing import Optional
from PIL import Image
import pytesseract


async def ocr_image_to_text(file: UploadFile) -> str:
    """Read an uploaded image file and return OCR-extracted text.

    Note: This function expects tesseract to be installed on the system and
    pytesseract to be configured correctly. It's intentionally minimal.
    """
    contents = await file.read()
    img = Image.open(BytesIO(contents))
    # convert to RGB to avoid some PIL mode issues
    img = img.convert('RGB')
    text = pytesseract.image_to_string(img)
    return text
