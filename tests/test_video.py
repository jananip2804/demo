import os
import tempfile
from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient


def test_video_valid_mp4(client: TestClient, valid_mp4_file: str):
    """Test POST /analyze/video with a valid MP4 video."""
    with open(valid_mp4_file, "rb") as f:
        response = client.post("/analyze/video", files={"file": ("sample.mp4", f, "video/mp4")})

    assert response.status_code == 200
    data = response.json()
    assert data["modality"] == "video"
    assert data["prediction"] in ["Authentic", "Suspicious", "Manipulated", "Unsupported"]
    assert 0 <= data["confidence_score"] <= 100
    assert data["risk_level"] in ["Low", "Medium", "High", "Unknown"]
    assert isinstance(data["reasons"], list)
    assert len(data["reasons"]) > 0
    assert isinstance(data["summary"], str)


def test_video_unsupported_extension(client: TestClient, dummy_txt_file: str):
    """Test POST /analyze/video with unsupported extension (.txt)."""
    with open(dummy_txt_file, "rb") as f:
        response = client.post("/analyze/video", files={"file": ("sample.txt", f, "text/plain")})

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported file type"


def test_video_renamed_text_file(client: TestClient, fake_renamed_mp4: str):
    """Test POST /analyze/video with a renamed text file (malicious.txt -> fake.mp4)."""
    with open(fake_renamed_mp4, "rb") as f:
        response = client.post("/analyze/video", files={"file": ("fake.mp4", f, "video/mp4")})

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported file type"


def test_video_oversized_file_and_temp_cleanup(client: TestClient):
    """
    Test POST /analyze/video exceeding 50 MB limit.
    Verifies HTTP 413 and verifies partial temp file deletion.
    """
    created_temp_files = []

    orig_named_temp = tempfile.NamedTemporaryFile

    def tracking_named_temp(*args, **kwargs):
        tf = orig_named_temp(*args, **kwargs)
        created_temp_files.append(tf.name)
        return tf

    oversized_bytes = b"0" * (51 * 1024 * 1024)

    with patch("tempfile.NamedTemporaryFile", side_effect=tracking_named_temp):
        response = client.post(
            "/analyze/video",
            files={"file": ("large.mp4", oversized_bytes, "video/mp4")}
        )

    assert response.status_code == 413
    assert response.json()["detail"] == "File too large"

    for path in created_temp_files:
        assert not os.path.exists(path), f"Temp file {path} was left behind on 413 abort path!"


def test_video_zero_fps_corrupted_metadata(client: TestClient, valid_mp4_file: str):
    """Test POST /analyze/video when video metadata reports 0 FPS / corrupted structure -> 400."""
    with patch("cv2.VideoCapture.get") as mock_get:
        # Mock CAP_PROP_FPS returning 0
        mock_get.return_value = 0.0
        with open(valid_mp4_file, "rb") as f:
            response = client.post("/analyze/video", files={"file": ("sample.mp4", f, "video/mp4")})

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid or corrupted file"


def test_video_zero_usable_frames_returns_422(client: TestClient, valid_mp4_file: str):
    """
    Test POST /analyze/video when metadata is valid but frame read fails for all frames.
    Must return HTTP 422 with detail 'Unable to extract frames from video'.
    """
    with patch("cv2.VideoCapture.read", return_value=(False, None)):
        with open(valid_mp4_file, "rb") as f:
            response = client.post("/analyze/video", files={"file": ("sample.mp4", f, "video/mp4")})

    assert response.status_code == 422
    assert response.json()["detail"] == "Unable to extract frames from video"


def test_video_ai_service_failure_returns_502(client: TestClient, valid_mp4_file: str):
    """Test POST /analyze/video returns HTTP 502 when AI service call fails."""
    with patch("backend.services.ai_service.ai_service.analyze_video_frames", side_effect=RuntimeError("Vision model error")):
        with open(valid_mp4_file, "rb") as f:
            response = client.post("/analyze/video", files={"file": ("sample.mp4", f, "video/mp4")})

    assert response.status_code == 502
    assert response.json()["detail"] == "AI analysis service unavailable"
