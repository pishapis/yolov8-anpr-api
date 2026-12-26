"""Find licence plates with YOLOv8 and read them with EasyOCR."""
import os
from functools import lru_cache
from pathlib import Path

import cv2

MODEL_PATH = os.getenv("MODEL_PATH", "best.pt")
CONFIDENCE = float(os.getenv("MODEL_CONFIDENCE", "0.25"))
IOU = float(os.getenv("MODEL_IOU", "0.45"))
IMAGE_SIZE = int(os.getenv("MODEL_IMGSZ", "640"))


class ModelNotFound(Exception):
    pass


@lru_cache(maxsize=1)
def get_model():
    if not Path(MODEL_PATH).is_file():
        raise ModelNotFound(f"Model file not found: {MODEL_PATH}")
    from ultralytics import YOLO

    return YOLO(MODEL_PATH)


@lru_cache(maxsize=1)
def get_reader():
    import easyocr
    import torch

    return easyocr.Reader(["en"], gpu=torch.cuda.is_available(), verbose=False)


def pick_text(results):
    """Pick the plate number from EasyOCR results: (box, text, confidence)."""
    text = ""
    for _, candidate, confidence in results:
        if len(results) == 1 or (len(candidate) > 6 and confidence > 0.2):
            text = candidate
    return text


def detect_plates(source, output_dir):
    """Save an annotated copy of the image and return (texts, saved path)."""
    model = get_model()
    result = model.predict(
        str(source), conf=CONFIDENCE, iou=IOU, imgsz=IMAGE_SIZE, verbose=False
    )[0]

    image = result.orig_img.copy()
    texts = []
    for x1, y1, x2, y2 in result.boxes.xyxy.int().tolist():
        plate = cv2.cvtColor(result.orig_img[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY)
        text = pick_text(get_reader().readtext(plate))
        texts.append(text)
        cv2.rectangle(image, (x1, y1), (x2, y2), (254, 130, 123), 3)
        cv2.putText(
            image, text, (x1, max(y1 - 10, 25)),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (254, 130, 123), 2, cv2.LINE_AA,
        )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    saved = output_dir / Path(source).name
    cv2.imwrite(str(saved), image)
    return texts, saved
