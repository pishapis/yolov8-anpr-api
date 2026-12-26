import io

import pytest

import app as api
import detector


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "UPLOAD_FOLDER", tmp_path / "uploads")
    monkeypatch.setattr(api, "RESULTS_FOLDER", tmp_path / "runs")
    return api.app.test_client()


def upload(client, name="car.jpg"):
    return client.post("/detect", data={"file": (io.BytesIO(b"image"), name)})


def test_health(client):
    assert client.get("/").get_json()["status"] == "SUCCESS"


def test_requires_a_file(client):
    assert client.post("/detect").status_code == 400


def test_rejects_other_file_types(client):
    assert upload(client, "notes.txt").status_code == 400


def test_returns_plate_text_and_removes_the_upload(client, monkeypatch, tmp_path):
    monkeypatch.setattr(
        detector, "detect_plates", lambda source, out: (["AB1234CD"], out / source.name)
    )
    response = upload(client)
    assert response.status_code == 200
    assert response.get_json()["ocr_results"] == ["AB1234CD"]
    assert list((tmp_path / "uploads").iterdir()) == []


def test_reports_a_missing_model(client, monkeypatch):
    monkeypatch.setattr(detector, "MODEL_PATH", "missing.pt")
    detector.get_model.cache_clear()
    assert upload(client).status_code == 503


def test_results_folder_cannot_be_escaped(client, tmp_path):
    (tmp_path / "secret.txt").write_text("secret")
    assert client.get("/runs/detect/..%2Fsecret.txt").status_code == 404


def test_pick_text_ignores_short_extra_lines():
    assert detector.pick_text([(None, "AB1234CD", 0.9), (None, "12-27", 0.9)]) == "AB1234CD"
