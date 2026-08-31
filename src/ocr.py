"""PaddleOCR initialization and OCR parsing helpers."""

import re

import cv2
from paddleocr import PaddleOCR

from src.config import OUTPUT_DIR

def get_ocr():
    return PaddleOCR(
        lang="en",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,
    )

def normalize_text(text):
    text = text.strip()
    text = text.replace("x", "X")
    text = re.sub(r"\s+", "", text)
    return text

def parse_result(result):
    data = getattr(
        result,
        "json",
        None,
    )

    if callable(data):
        data = data()

    if not data:
        return []

    inner = data.get(
        "res",
        data,
    )

    texts = inner.get(
        "rec_texts",
        [],
    )

    scores = inner.get(
        "rec_scores",
        [],
    )

    return [
        {
            "text": normalize_text(text),
            "confidence": float(score),
        }
        for text, score in zip(
            texts,
            scores,
        )
    ]

def ocr_image(
    ocr,
    image,
    save_path,
):
    cv2.imwrite(
        str(save_path),
        image,
    )

    results = ocr.predict(
        str(save_path)
    )

    items = []

    for result in results:
        items.extend(
            parse_result(result)
        )

    return items

def best_item(items):
    if not items:
        return None

    return max(
        items,
        key=lambda item: item["confidence"],
    )

def split_cell(crop):
    h = crop.shape[0]

    split = int(
        h * 0.45
    )

    return (
        crop[:split, :],
        crop[split:, :],
    )

def extract_frame_cell(
    ocr,
    crop,
    base_name,
):
    upper, lower = split_cell(
        crop
    )

    roll_path = (
        OUTPUT_DIR
        / f"{base_name}_roll.png"
    )

    cumulative_path = (
        OUTPUT_DIR
        / f"{base_name}_cumulative.png"
    )

    roll_items = ocr_image(
        ocr,
        upper,
        roll_path,
    )

    cumulative_items = ocr_image(
        ocr,
        lower,
        cumulative_path,
    )

    roll = best_item(
        roll_items
    )

    cumulative_item = best_item(
        cumulative_items
    )

    cumulative = None

    if cumulative_item:
        text = cumulative_item["text"]

        if text.isdigit():
            cumulative = {
                "value": int(text),
                "confidence":
                    cumulative_item[
                        "confidence"
                    ],
            }

    return roll, cumulative

def extract_ttl(
    ocr,
    crop,
    base_name,
):
    path = (
        OUTPUT_DIR
        / f"{base_name}.png"
    )

    items = ocr_image(
        ocr,
        crop,
        path,
    )

    item = best_item(items)

    if not item:
        return None

    text = item["text"]

    if not text.isdigit():
        return None

    return {
        "value": int(text),
        "confidence":
            item["confidence"],
    }
