# yolov8-anpr-api

A small REST API that finds licence plates in a photo with YOLOv8 and reads their text with EasyOCR.

![A drawn car with its plate outlined and read as AB 1234 CD](docs/result.jpg)

<sub>Real output from this API. The car is a drawing and the plate number is made up.</sub>

## What you need

- Python 3.11 (the version this was tested with)
- A YOLO model trained to detect licence plates, saved as `best.pt` in the project folder. The repository does not include one. The [Ultralytics training guide](https://docs.ultralytics.com/modes/train/) explains how to train your own.

EasyOCR downloads its reading model the first time a plate is found, so the first request takes longer.

## Run it

```bash
git clone https://github.com/pishapis/yolov8-anpr-api.git
cd yolov8-anpr-api
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The API listens on `http://127.0.0.1:5000`. Try it with the example image:

```bash
curl -F "file=@docs/example.jpg" http://127.0.0.1:5000/detect
```

```json
{
  "image_files": ["runs/detect/9d3de95e.../9d3de95e....jpg"],
  "ocr_results": ["AB 1234 CD"]
}
```

Open `http://127.0.0.1:5000/` followed by the path in `image_files` to see the annotated photo.

## Endpoints

| Request | What it does |
|---|---|
| `GET /` | Reports that the service is up |
| `POST /detect` | Takes a PNG or JPEG in the `file` field, returns the plate texts and the annotated image path |
| `GET /runs/detect/<path>` | Returns an annotated image |

When no plate is found, `ocr_results` is `["No text detected"]`. A missing model returns status 503.

## Settings

Set these as environment variables.

| Name | Default | Meaning |
|---|---|---|
| `MODEL_PATH` | `best.pt` | Model file |
| `MODEL_CONFIDENCE` | `0.25` | Lowest detection confidence to accept |
| `MODEL_IOU` | `0.45` | Overlap limit when merging boxes |
| `MODEL_IMGSZ` | `640` | Image size used for detection |
| `MAX_CONTENT_LENGTH` | `16777216` | Largest upload, in bytes |
| `HOST`, `PORT` | `127.0.0.1`, `5000` | Address used by `python app.py` |

## Docker

Put `best.pt` in the project folder first, then:

```bash
docker compose up --build
```

The API is available on port 5000, and through Nginx on port 80.

## Before you put it online

There is no login or rate limit, and annotated images stay in `runs/` until you delete them. Licence plates can be personal data, so add access control and a clean-up schedule.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Licence

The code in this repository is [MIT](LICENSE.md). Ultralytics YOLO, which it depends on, is AGPL-3.0, so check its [licence terms](https://www.ultralytics.com/license) before commercial use.

Questions and bug reports are welcome in [Issues](https://github.com/pishapis/yolov8-anpr-api/issues).
