import os
import wave
import struct
import tempfile
from unittest.mock import MagicMock, patch
import pytest
import cv2
import numpy as np
from fastapi.testclient import TestClient

from backend.main import app
from backend.services.ai_service import ai_service


@pytest.fixture
def client():
    """FastAPI TestClient fixture."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def mock_gemini_client():
    """
    Autouse fixture that mocks google-genai Client in ai_service
    so test suite passes deterministically without requiring a live GEMINI_API_KEY.
    """
    ai_service.set_audio_supported(True)

    mock_client = MagicMock()

    def mock_generate_content(model, contents, config=None):
        mock_resp = MagicMock()

        # Check content prompt to distinguish audio vs video
        prompt_str = str(contents[0]) if contents else ""

        if "modality\": \"audio" in prompt_str or "Audio metadata" in prompt_str:
            mock_resp.text = '''{
                "modality": "audio",
                "prediction": "Authentic",
                "confidence_score": 92,
                "risk_level": "Low",
                "reasons": [
                    "Audio spectrum analysis shows consistent acoustic background noise",
                    "No phase discontinuities or voice cloning artifacts detected"
                ],
                "summary": "Audio analysis completed. Acoustic signatures appear natural."
            }'''
        else:
            mock_resp.text = '''{
                "modality": "video",
                "prediction": "Authentic",
                "confidence_score": 88,
                "risk_level": "Low",
                "reasons": [
                    "Frame 1: Natural lighting and facial alignment verified",
                    "Frame 2: No visual artifacts or synthetic blurring"
                ],
                "summary": "Analyzed representative video frames. Visual patterns are authentic."
            }'''
        return mock_resp

    mock_client.models.generate_content.side_effect = mock_generate_content

    with patch.object(ai_service, "_get_genai_client", return_value=mock_client):
        yield mock_client


@pytest.fixture
def valid_wav_file(tmp_path):
    """Generates a valid 1-second 44.1kHz mono WAV audio file."""
    wav_path = os.path.join(tmp_path, "sample.wav")
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        sample_rate = 44100
        for i in range(sample_rate):
            val = int(32767.0 * 0.5 * np.sin(2.0 * np.pi * 440.0 * i / sample_rate))
            wf.writeframes(struct.pack("<h", val))
    return wav_path


@pytest.fixture
def valid_mp4_file(tmp_path):
    """Generates a valid 1-second 10 FPS 320x240 MP4 video file using OpenCV."""
    mp4_path = os.path.join(tmp_path, "sample.mp4")
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(mp4_path, fourcc, 10.0, (320, 240))
    for i in range(10):
        frame = np.full((240, 320, 3), (i * 20, 100, 200), dtype=np.uint8)
        cv2.putText(frame, f"Frame {i}", (50, 120), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        out.write(frame)
    out.release()
    return mp4_path


@pytest.fixture
def dummy_txt_file(tmp_path):
    """Generates a text file."""
    txt_path = os.path.join(tmp_path, "sample.txt")
    with open(txt_path, "w") as f:
        f.write("This is a plain text file, not media.")
    return txt_path


@pytest.fixture
def fake_renamed_wav(tmp_path):
    """Generates a text file incorrectly renamed with a .wav extension."""
    fake_path = os.path.join(tmp_path, "malicious.wav")
    with open(fake_path, "w") as f:
        f.write("Text payload pretending to be a wav file.")
    return fake_path


@pytest.fixture
def fake_renamed_mp4(tmp_path):
    """Generates a text file incorrectly renamed with a .mp4 extension."""
    fake_path = os.path.join(tmp_path, "malicious.mp4")
    with open(fake_path, "w") as f:
        f.write("Text payload pretending to be an mp4 video file.")
    return fake_path
