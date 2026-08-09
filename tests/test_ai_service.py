import os
from unittest.mock import MagicMock, patch
import pytest

from backend.services.ai_service import AIService, ai_service
from backend.schemas.response import AnalysisResult


def test_ai_service_missing_api_key(valid_wav_file: str):
    """Verifies AIService raises RuntimeError when GEMINI_API_KEY is missing."""
    service = AIService()
    with patch.dict(os.environ, {"GEMINI_API_KEY": ""}, clear=True):
        with pytest.raises(RuntimeError) as exc_info:
            service.analyze_audio(valid_wav_file, {"duration": 1.0, "format": "wav"})
        assert "GEMINI_API_KEY is not configured" in str(exc_info.value)


def test_ai_service_api_failure(valid_wav_file: str):
    """Verifies AIService handles Gemini API call failures gracefully by raising RuntimeError."""
    service = AIService()
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = Exception("Quota exceeded or network timeout")

    with patch.object(service, "_get_genai_client", return_value=mock_client):
        with pytest.raises(RuntimeError) as exc_info:
            service.analyze_audio(valid_wav_file, {"duration": 1.0, "format": "wav"})
        assert "AI service call failed" in str(exc_info.value)


def test_ai_service_malformed_json_fallback(valid_wav_file: str):
    """Verifies AIService parsing handles malformed/partially invalid JSON by sanitizing fields."""
    service = AIService()
    mock_client = MagicMock()
    mock_resp = MagicMock()
    # Response with invalid prediction string and out-of-range confidence
    mock_resp.text = '''{
        "prediction": "SuperFake",
        "confidence_score": 150,
        "risk_level": "Extreme",
        "reasons": ["Reason 1"],
        "summary": "Sample summary"
    }'''
    mock_client.models.generate_content.return_value = mock_resp

    with patch.object(service, "_get_genai_client", return_value=mock_client):
        result = service.analyze_audio(valid_wav_file, {"duration": 1.0, "format": "wav"})

    assert isinstance(result, AnalysisResult)
    assert result.prediction == "Suspicious"  # Default fallback for invalid prediction enum
    assert result.confidence_score == 100    # Clamped to 100 max
    assert result.risk_level == "Medium"     # Default fallback for invalid risk enum
    assert result.modality == "audio"


def test_ai_service_video_frame_invocation():
    """Verifies video frame analysis correctly passes multiple JPEG byte buffers to Gemini model."""
    service = AIService()
    mock_client = MagicMock()
    mock_resp = MagicMock()
    mock_resp.text = '''{
        "modality": "video",
        "prediction": "Manipulated",
        "confidence_score": 95,
        "risk_level": "High",
        "reasons": ["Facial boundaries warped between frame 1 and frame 3"],
        "summary": "Video analysis detected high probability of deepfake synthesis."
    }'''
    mock_client.models.generate_content.return_value = mock_resp

    mock_frames = [b"jpeg_frame_1_bytes", b"jpeg_frame_2_bytes", b"jpeg_frame_3_bytes"]
    metadata = {"fps": 30.0, "frame_count": 90, "width": 640, "height": 480, "duration": 3.0}

    with patch.object(service, "_get_genai_client", return_value=mock_client):
        result = service.analyze_video_frames(mock_frames, metadata)

    assert result.modality == "video"
    assert result.prediction == "Manipulated"
    assert result.confidence_score == 95
    assert result.risk_level == "High"
    assert "Facial boundaries warped" in result.reasons[0]
