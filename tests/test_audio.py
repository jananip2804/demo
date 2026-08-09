import os
import tempfile
from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient

from backend.services.ai_service import ai_service


def test_audio_valid_wav(client: TestClient, valid_wav_file: str):
    """Test POST /analyze/audio with a valid WAV file."""
    with open(valid_wav_file, "rb") as f:
        response = client.post("/analyze/audio", files={"file": ("sample.wav", f, "audio/wav")})

    assert response.status_code == 200
    data = response.json()
    assert data["modality"] == "audio"
    assert data["prediction"] in ["Authentic", "Suspicious", "Manipulated", "Unsupported"]
    assert 0 <= data["confidence_score"] <= 100
    assert data["risk_level"] in ["Low", "Medium", "High", "Unknown"]
    assert isinstance(data["reasons"], list)
    assert isinstance(data["summary"], str)


def test_audio_m4a_with_mp4_mime(client: TestClient, valid_wav_file: str):
    """
    Test POST /analyze/audio with .m4a extension when MIME detector returns audio/mp4.
    Confirms M4A ISO container exception is accepted without false 400 rejection.
    """
    with open(valid_wav_file, "rb") as f:
        with patch("magic.Magic.from_file", return_value="audio/mp4"):
            response = client.post("/analyze/audio", files={"file": ("sample.m4a", f, "audio/mp4")})

    assert response.status_code == 200
    data = response.json()
    assert data["modality"] == "audio"


def test_audio_unsupported_extension(client: TestClient, dummy_txt_file: str):
    """Test POST /analyze/audio with unsupported extension (.txt)."""
    with open(dummy_txt_file, "rb") as f:
        response = client.post("/analyze/audio", files={"file": ("sample.txt", f, "text/plain")})

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported file type"


def test_audio_renamed_text_file(client: TestClient, fake_renamed_wav: str):
    """Test POST /analyze/audio with a renamed text file (malicious.txt -> malicious.wav)."""
    with open(fake_renamed_wav, "rb") as f:
        response = client.post("/analyze/audio", files={"file": ("malicious.wav", f, "audio/wav")})

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported file type"


def test_audio_oversized_file_and_temp_cleanup(client: TestClient):
    """
    Test POST /analyze/audio exceeding 20 MB size limit.
    Verifies HTTP 413 and verifies the partial temp file was cleaned up inside save_upload_to_tempfile.
    """
    created_temp_files = []

    # Intercept tempfile creation to track created paths
    orig_named_temp = tempfile.NamedTemporaryFile

    def tracking_named_temp(*args, **kwargs):
        tf = orig_named_temp(*args, **kwargs)
        created_temp_files.append(tf.name)
        return tf

    # Create dummy 21 MB payload stream
    chunk_size = 1024 * 1024
    oversized_bytes = b"0" * (21 * chunk_size)

    with patch("tempfile.NamedTemporaryFile", side_effect=tracking_named_temp):
        response = client.post(
            "/analyze/audio",
            files={"file": ("large.wav", oversized_bytes, "audio/wav")}
        )

    assert response.status_code == 413
    assert response.json()["detail"] == "File too large"

    # Assert that all temporary files created during the streaming upload were deleted
    for path in created_temp_files:
        assert not os.path.exists(path), f"Temp file {path} was left behind on 413 abort path!"


def test_audio_corrupt_file(client: TestClient, tmp_path):
    """Test POST /analyze/audio with corrupt audio content that fails mutagen parsing."""
    corrupt_path = os.path.join(tmp_path, "corrupt.wav")
    # Write RIFF header bytes but corrupt payload
    with open(corrupt_path, "wb") as f:
        f.write(b"RIFF\x00\x00\x00\x00WAVEfmt \x10\x00\x00\x00")

    with open(corrupt_path, "rb") as f:
        with patch("magic.Magic.from_file", return_value="audio/wav"):
            response = client.post("/analyze/audio", files={"file": ("corrupt.wav", f, "audio/wav")})

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid or corrupted file"


def test_audio_unsupported_ai_capability(client: TestClient, valid_wav_file: str):
    """Test POST /analyze/audio when AI service supports_audio() returns False."""
    ai_service.set_audio_supported(False)

    with open(valid_wav_file, "rb") as f:
        response = client.post("/analyze/audio", files={"file": ("sample.wav", f, "audio/wav")})

    assert response.status_code == 200
    data = response.json()
    assert data["modality"] == "audio"
    assert data["prediction"] == "Unsupported"
    assert data["confidence_score"] == 0
    assert data["risk_level"] == "Unknown"
    assert "not currently support audio analysis" in data["reasons"][0]


def test_audio_ai_service_failure_returns_502(client: TestClient, valid_wav_file: str):
    """Test POST /analyze/audio returns HTTP 502 when AI service call fails."""
    with patch("backend.services.ai_service.ai_service.analyze_audio", side_effect=RuntimeError("Provider outage")):
        with open(valid_wav_file, "rb") as f:
            response = client.post("/analyze/audio", files={"file": ("sample.wav", f, "audio/wav")})

    assert response.status_code == 502
    assert response.json()["detail"] == "AI analysis service unavailable"
