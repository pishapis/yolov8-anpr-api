import os
import uuid
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

import detector

UPLOAD_FOLDER = Path(os.getenv("UPLOAD_FOLDER", "uploads"))
RESULTS_FOLDER = Path("runs/detect")
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg"}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_CONTENT_LENGTH", 16 * 1024 * 1024))


@app.get("/")
def index():
    return {"status": "SUCCESS", "message": "Service is up"}


@app.post("/detect")
def detect():
    file = request.files.get("file")
    if file is None:
        return jsonify({"error": "No file part"}), 400
    if not file.filename:
        return jsonify({"error": "No selected file"}), 400

    extension = Path(file.filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        return jsonify({"error": "Only PNG and JPEG images are supported"}), 400

    job = uuid.uuid4().hex
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    source = UPLOAD_FOLDER / f"{job}{extension}"
    file.save(source)

    try:
        texts, saved = detector.detect_plates(source, RESULTS_FOLDER / job)
    except detector.ModelNotFound as error:
        return jsonify({"error": str(error)}), 503
    finally:
        source.unlink(missing_ok=True)

    return jsonify({
        "ocr_results": texts or ["No text detected"],
        "image_files": [saved.as_posix()],
    })


@app.get("/runs/detect/<path:filename>")
def get_image(filename):
    return send_from_directory(RESULTS_FOLDER.resolve(), filename)


if __name__ == "__main__":
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "5000")))
