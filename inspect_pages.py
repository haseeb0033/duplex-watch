"""Visual triage only. Coordinates are in the normalized raster."""
from threading import Lock
import math

import cv2 as cv
import numpy as np
import pypdfium2 as pdf

cv.setNumThreads(1)
PDF_LOCK = Lock()


def render(data):
    # PDFium is not thread safe. Copy each bitmap before closing the handle.
    with PDF_LOCK, pdf.PdfDocument(data) as doc:
        if not 1 <= len(doc) <= 24:
            raise ValueError("Use 1–24 pages")
        for i in range(len(doc)):
            page = doc[i]
            try:
                w, h = page.get_size()
                if not (math.isfinite(w+h) and min(w,h)>0 and max(w,h)/min(w,h)<5):
                    raise ValueError("Unsupported dimensions")
                bitmap = page.render(scale=960/max(w,h), draw_annots=True)
                try:
                    image = np.array(bitmap.to_pil().convert("RGB"))
                finally:
                    bitmap.close()
            finally:
                page.close()
            yield image


def analyze(image):
    gray = cv.cvtColor(image, cv.COLOR_RGB2GRAY)
    h, w = gray.shape
    # Compare with local paper on two scales. The larger kernel retains broad strokes.
    residual = np.maximum.reduce([
        cv.subtract(cv.morphologyEx(gray, cv.MORPH_CLOSE, cv.getStructuringElement(
            cv.MORPH_ELLIPSE, (k,k))), gray) for k in (9, 35)])
    noise = float(np.median(cv.absdiff(gray, cv.medianBlur(gray, 3))))
    saturation = np.ptp(image, axis=2)
    mask = ((residual >= max(12, 6*noise)) | (saturation > 42)).astype(np.uint8)
    count, _, stats, _ = cv.connectedComponentsWithStats(mask)
    boxes, pixels, border = [], 0, 0
    for x,y,bw,bh,area in stats[1:].tolist():
        if area < 6:
            continue
        if x+bw <= .025*w or x >= .975*w or y+bh <= .025*h or y >= .975*h:
            border += area
            continue
        boxes.append([x,y,bw,bh,area])
        pixels += area
    boxes.sort(key=lambda b:-b[-1])
    density = pixels / (w*h)
    if density > .35 or noise > 5 or np.median(gray) < 175:
        label, reason = "Review", "Unreliable background"
    elif density >= .004 and len(boxes) >= 5:
        label, reason = "Content", "Multiple structured marks"
    elif boxes or border or mask.mean() > .003:
        label, reason = "Review", "Sparse marks" if boxes else "Edge marks or noise"
    else:
        label, reason = "Blank candidate", "No strong components"
    return dict(label=label, reason=reason, ink_pct=round(100*density,4),
                components=len(boxes), edge_pixels=border, boxes=boxes[:32],
                width=w, height=h)
