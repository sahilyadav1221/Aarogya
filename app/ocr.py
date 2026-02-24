from fastapi import UploadFile
from io import BytesIO
from typing import Dict, Any, List, Tuple
from PIL import Image
import pytesseract
import numpy as np
import cv2


async def ocr_image_to_text(file: UploadFile) -> str:
    """(deprecated simple wrapper)

    Kept for backward compatibility; prefer `preprocess_and_ocr` below.
    """
    raise NotImplementedError("Use preprocess_and_ocr(file_bytes) for advanced OCR")


def _pil_to_cv2(img: Image.Image) -> np.ndarray:
    """Convert PIL Image to OpenCV (numpy) BGR image."""
    arr = np.array(img)
    # PIL gives RGB; OpenCV expects BGR
    if arr.ndim == 2:
        return arr
    return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)


def _deskew(gray: np.ndarray) -> np.ndarray:
    """Estimate skew angle and rotate image to deskew."""
    coords = np.column_stack(np.where(gray < 255))
    if coords.size == 0:
        return gray
    rect = cv2.minAreaRect(coords)
    angle = rect[-1]
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle
    (h, w) = gray.shape[:2]
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(gray, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return rotated


def _split_columns_by_projection(gray: np.ndarray, min_col_width: int = 50) -> List[np.ndarray]:
    """Simple column splitter using vertical projection profile.

    Returns list of image segments (grayscale) ordered left-to-right.
    This is heuristic and aimed at multi-column scans.
    """
    h, w = gray.shape[:2]
    projection = np.mean(gray, axis=0)
    # normalize and find valleys
    norm = (projection - projection.min()) / (np.ptp(projection) + 1e-9)
    threshold = 0.97  # near-white columns are separators
    separators = np.where(norm > threshold)[0]

    # group contiguous separators
    splits = []
    if separators.size == 0:
        return [gray]

    groups = np.split(separators, np.where(np.diff(separators) != 1)[0] + 1)
    cut_positions = [int(g.mean()) for g in groups if g.size]
    # build column boundaries
    boundaries = [0] + cut_positions + [w]
    segments = []
    for i in range(len(boundaries) - 1):
        x0 = boundaries[i]
        x1 = boundaries[i + 1]
        if x1 - x0 < min_col_width:
            # merge with next
            continue
        seg = gray[:, x0:x1]
        segments.append(seg)
    if not segments:
        return [gray]
    return segments


def _extract_text_from_segment(seg: np.ndarray) -> Tuple[str, List[int]]:
    """Run pytesseract on a segment and return text and list of confidences."""
    # pytesseract accepts PIL or numpy in OpenCV BGR; convert to PIL
    pil = Image.fromarray(cv2.cvtColor(seg, cv2.COLOR_GRAY2RGB)) if seg.ndim == 2 else Image.fromarray(seg)
    # use a layout mode that works across columns; calling per-segment helps
    data = pytesseract.image_to_data(pil, output_type=pytesseract.Output.DICT)
    words = []
    confs: List[int] = []
    n_boxes = len(data.get('text', []))
    for i in range(n_boxes):
        text = (data['text'][i] or '').strip()
        try:
            conf = int(data['conf'][i])
        except Exception:
            try:
                conf = int(float(data['conf'][i]))
            except Exception:
                conf = -1
        if text:
            words.append(text)
            confs.append(conf)
    return ' '.join(words), confs


def _extract_table_using_lines(bin_img: np.ndarray, orig_gray: np.ndarray) -> List[List[Dict[str, Any]]]:
    """Attempt to detect table structure using morphological line detection.

    Returns a list of rows, each row is a list of dicts { "text": str, "conf": float, "bbox": (x,y,w,h) }
    or an empty list if no table-like structure found.
    """
    img = bin_img.copy()
    h, w = img.shape[:2]

    # Detect horizontal lines
    horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (max(10, w // 15), 1))
    detect_h = cv2.morphologyEx(img, cv2.MORPH_OPEN, horizontal_kernel, iterations=1)

    # Detect vertical lines
    vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(10, h // 20)))
    detect_v = cv2.morphologyEx(img, cv2.MORPH_OPEN, vertical_kernel, iterations=1)

    # Combine to get grid
    grid = cv2.add(detect_h, detect_v)

    # If grid is mostly empty, no table detected
    nonzero = cv2.countNonZero(grid)
    if nonzero < (w * h) * 0.0005:  # heuristic threshold
        return []

    # Find contours of table cells by finding intersections and contours
    joints = cv2.bitwise_and(detect_h, detect_v)
    contours, _ = cv2.findContours(joints, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)

    # If no joints found, fallback
    if not contours:
        return []

    # Find bounding boxes of connected components on the grid to approximate cell boxes
    # Use dilated grid to get enclosed boxes
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    dilated = cv2.dilate(grid, kernel, iterations=2)
    conts, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    boxes = [cv2.boundingRect(c) for c in conts]
    # Filter tiny boxes
    boxes = [b for b in boxes if b[2] > 20 and b[3] > 10]
    if not boxes:
        return []

    # Sort boxes top-to-bottom, left-to-right and group into rows
    boxes = sorted(boxes, key=lambda x: (x[1], x[0]))

    rows: List[List[Tuple[int, int, int, int]]] = []
    current_row = []
    last_y = None
    y_tol = max(10, h // 100)
    for b in boxes:
        x, y, bw, bh = b
        if last_y is None:
            current_row = [b]
            last_y = y
            continue
        if abs(y - last_y) <= y_tol:
            current_row.append(b)
            last_y = int((last_y + y) / 2)
        else:
            rows.append(current_row)
            current_row = [b]
            last_y = y
    if current_row:
        rows.append(current_row)

    # Sort each row by x position
    rows = [sorted(r, key=lambda x: x[0]) for r in rows]

    table: List[List[Dict[str, Any]]] = []
    # OCR each box using pytesseract with a page segmentation mode suitable for single line/word
    for r in rows:
        row_cells: List[Dict[str, Any]] = []
        for (x, y, bw, bh) in r:
            # expand a bit
            pad = 2
            x0 = max(0, x - pad)
            y0 = max(0, y - pad)
            x1 = min(w, x + bw + pad)
            y1 = min(h, y + bh + pad)
            crop = orig_gray[y0:y1, x0:x1]
            # OCR the crop
            try:
                pil_crop = Image.fromarray(crop)
                data = pytesseract.image_to_data(pil_crop, output_type=pytesseract.Output.DICT, config='--psm 6')
                words = []
                confs = []
                for i, t in enumerate(data.get('text', [])):
                    txt = (t or '').strip()
                    if not txt:
                        continue
                    try:
                        c = int(float(data.get('conf', [])[i]))
                    except Exception:
                        c = -1
                    words.append(txt)
                    if c >= 0:
                        confs.append(c)
                cell_text = ' '.join(words).strip()
                mean_conf = float(sum(confs) / len(confs)) if confs else None
            except Exception:
                cell_text = ''
                mean_conf = None

            row_cells.append({"text": cell_text, "conf": mean_conf, "bbox": (x0, y0, x1 - x0, y1 - y0)})
        table.append(row_cells)

    # Heuristic: require at least 2 rows and 2 columns to be considered a table
    if len(table) < 2 or any(len(r) < 2 for r in table):
        return []

    return table


async def preprocess_and_ocr(file: UploadFile, *, max_bytes: int = 10_000_000) -> Dict[str, Any]:
    """Preprocess an uploaded image and return extracted text with metadata.

    Steps:
    - read bytes and basic validation
    - convert to PIL -> OpenCV
    - grayscale, denoise (median), Otsu threshold
    - deskew
    - attempt simple multi-column split
    - OCR each segment and combine

    Returns dict with keys: 'text' (str), 'metadata' (dict)
    """
    contents = await file.read()
    if not contents:
        raise ValueError('Empty file contents')
    if len(contents) > max_bytes:
        raise ValueError(f'File too large ({len(contents)} bytes)')

    try:
        pil = Image.open(BytesIO(contents))
    except Exception as e:
        raise ValueError(f'Cannot open image: {e}')

    # convert to OpenCV BGR
    bgr = _pil_to_cv2(pil.convert('RGB'))
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

    # denoise
    gray = cv2.medianBlur(gray, 3)

    # adaptive threshold / Otsu
    _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # deskew
    deskewed = _deskew(th)

    # morphological opening to remove small speckles
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 1))
    opened = cv2.morphologyEx(deskewed, cv2.MORPH_OPEN, kernel)

    # try table extraction first (on the binary opened image) - pass original gray for crops
    table = _extract_table_using_lines(opened, gray)
    if table:
        # flatten confidences and compute metadata
        confs_all: List[int] = [int(c['conf']) for row in table for c in row if c.get('conf') is not None]
        metadata: Dict[str, Any] = {}
        if confs_all:
            metadata['mean_confidence'] = float(sum(confs_all)) / len(confs_all)
            metadata['min_confidence'] = int(min(confs_all))
            metadata['max_confidence'] = int(max(confs_all))
        else:
            metadata['mean_confidence'] = None
            metadata['min_confidence'] = None
            metadata['max_confidence'] = None
        metadata['word_count'] = sum(len(c.get('text','').split()) for row in table for c in row)
        metadata['segments'] = len(table)
        return {'text': '', 'metadata': metadata, 'table': table}

    # split into columns heuristically
    segments = _split_columns_by_projection(opened)

    all_text_segments: List[str] = []
    all_confs: List[int] = []
    for seg in segments:
        text_seg, confs = _extract_text_from_segment(seg)
        if text_seg:
            all_text_segments.append(text_seg)
        all_confs.extend([c for c in confs if c >= 0])

    combined_text = "\n\n".join(all_text_segments).strip()
    metadata: Dict[str, Any] = {}
    if all_confs:
        metadata['mean_confidence'] = float(sum(all_confs)) / len(all_confs)
        metadata['min_confidence'] = int(min(all_confs))
        metadata['max_confidence'] = int(max(all_confs))
    else:
        metadata['mean_confidence'] = None
        metadata['min_confidence'] = None
        metadata['max_confidence'] = None
    metadata['word_count'] = len(combined_text.split()) if combined_text else 0
    metadata['segments'] = len(segments)

    return {'text': combined_text, 'metadata': metadata}
