import os
import json
import logging
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

from backend.schemas.response import AnalysisResult

# Load environment variables from .env file if present
load_dotenv()

logger = logging.getLogger(__name__)

# Import official google-genai SDK
try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    genai = None
    types = None
    GENAI_AVAILABLE = False


class AIService:
    """
    VeriSight Multimodal AI Service integrating Google Gemini API via official google-genai SDK.
    Handles real audio analysis, representative video frame analysis, and result validation.
    """

    def __init__(self, audio_supported: bool = True):
        self._audio_supported = audio_supported

    def _get_genai_client(self) -> Optional[Any]:
        """
        Initializes and returns the official Gemini API client using GEMINI_API_KEY.
        Returns None if key is not configured or SDK is unavailable.
        """
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or api_key == "your_gemini_api_key_here":
            logger.warning("GEMINI_API_KEY is missing or unconfigured in environment.")
            return None

        if not GENAI_AVAILABLE:
            logger.error("google-genai SDK is not installed.")
            return None

        try:
            return genai.Client(api_key=api_key)
        except Exception as e:
            logger.error(f"Failed to initialize Gemini Client: {e}")
            return None

    def supports_audio(self) -> bool:
        """Returns True if raw audio analysis capability is supported/enabled."""
        return self._audio_supported

    def set_audio_supported(self, supported: bool) -> None:
        """Toggles audio capability flag for testing capability fallbacks."""
        self._audio_supported = supported

    def analyze_audio(self, file_path: str, metadata: Dict[str, Any]) -> AnalysisResult:
        """
        Analyzes audio recording using Google Gemini multimodal model.
        Raises RuntimeError on API failure, timeout, or missing credentials (mapped to HTTP 502).
        """
        if not self._audio_supported:
            raise RuntimeError("Audio analysis is not supported by current provider capability setting.")

        client = self._get_genai_client()
        if not client:
            raise RuntimeError("GEMINI_API_KEY is not configured or Gemini client unavailable.")

        model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

        try:
            with open(file_path, "rb") as f:
                audio_bytes = f.read()

            ext = metadata.get("format", "wav").lower()
            mime_map = {
                "wav": "audio/wav",
                "mp3": "audio/mpeg",
                "m4a": "audio/mp4",
            }
            mime_type = mime_map.get(ext, "audio/wav")

            audio_part = types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)

            prompt = (
                "You are VeriSight, an expert multimodal AI media authenticity analyzer.\n"
                "Analyze the provided audio recording for indicators of manipulation or synthetic AI generation.\n"
                "Assess indicators such as:\n"
                "- AI-generated speech, voice cloning, or synthetic voice signatures\n"
                "- Phase discontinuities, unnatural pitch, or robotic acoustic artifacts\n"
                "- Editing, splicing, or background noise inconsistencies\n\n"
                f"Audio metadata context: Duration: {metadata.get('duration', 0)}s, Format: {ext}, "
                f"Sample Rate: {metadata.get('sample_rate', 'unknown')} Hz.\n\n"
                "Provide evidence-based indicators without claiming absolute mathematical proof.\n"
                "Return your verdict strictly as JSON matching this schema:\n"
                "{\n"
                '  "modality": "audio",\n'
                '  "prediction": "Authentic" | "Suspicious" | "Manipulated" | "Unsupported",\n'
                '  "confidence_score": integer (0-100),\n'
                '  "risk_level": "Low" | "Medium" | "High" | "Unknown",\n'
                '  "reasons": ["concise reason 1", "concise reason 2"],\n'
                '  "summary": "concise summary text"\n'
                "}"
            )

            config = types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=AnalysisResult,
            )

            response = client.models.generate_content(
                model=model_name,
                contents=[prompt, audio_part],
                config=config,
            )

            return self._parse_and_validate_response(response.text, "audio")

        except Exception as err:
            logger.error(f"Gemini API audio analysis failed: {err}")
            raise RuntimeError(f"AI service call failed: {err}")

    def analyze_video_frames(self, frames: List[bytes], metadata: Dict[str, Any]) -> AnalysisResult:
        """
        Analyzes representative video JPEG frames using Google Gemini vision model.
        Raises RuntimeError on API failure, timeout, or missing credentials (mapped to HTTP 502).
        """
        if not frames:
            raise ValueError("No frames provided for video analysis.")

        client = self._get_genai_client()
        if not client:
            raise RuntimeError("GEMINI_API_KEY is not configured or Gemini client unavailable.")

        model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

        try:
            image_parts = [
                types.Part.from_bytes(data=frame_bytes, mime_type="image/jpeg")
                for frame_bytes in frames
            ]

            fps = metadata.get("fps", 0.0)
            frame_count = metadata.get("frame_count", 0)
            resolution = f"{metadata.get('width', 0)}x{metadata.get('height', 0)}"
            duration = metadata.get("duration", 0.0)

            prompt = (
                "You are VeriSight, an expert multimodal AI media authenticity analyzer.\n"
                "These representative image frames are sampled evenly across a single video clip.\n"
                "Analyze them collectively for potential indicators of video manipulation or AI generation:\n"
                "- Facial inconsistencies, unnatural facial boundaries, or synthetic blurring\n"
                "- Lighting, shadow, or color temperature anomalies across frames\n"
                "- Temporal identity drift, unnatural expressions, or gaze inconsistencies\n"
                "- Visual artifacts, background warping, or deepfake synthesis traits\n\n"
                f"Video context: Sampled Frames: {len(frames)}, Total Frames: {frame_count}, "
                f"FPS: {fps:.1f}, Resolution: {resolution}, Duration: {duration}s.\n\n"
                "Use conservative reasoning. Do not treat isolated single visual artifacts as definitive proof.\n"
                "Return your verdict strictly as JSON matching this schema:\n"
                "{\n"
                '  "modality": "video",\n'
                '  "prediction": "Authentic" | "Suspicious" | "Manipulated" | "Unsupported",\n'
                '  "confidence_score": integer (0-100),\n'
                '  "risk_level": "Low" | "Medium" | "High" | "Unknown",\n'
                '  "reasons": ["concise reason 1", "concise reason 2"],\n'
                '  "summary": "concise summary text"\n'
                "}"
            )

            config = types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=AnalysisResult,
            )

            response = client.models.generate_content(
                model=model_name,
                contents=[prompt, *image_parts],
                config=config,
            )

            return self._parse_and_validate_response(response.text, "video")

        except Exception as err:
            logger.error(f"Gemini API video frame analysis failed: {err}")
            raise RuntimeError(f"AI service call failed: {err}")

    def _parse_and_validate_response(self, raw_response_text: str, expected_modality: str) -> AnalysisResult:
        """
        Parses raw JSON response from Gemini API and validates adhering to AnalysisResult schema.
        Raises ValueError/KeyError if validation fails.
        """
        if not raw_response_text:
            raise ValueError("Empty response received from Gemini API.")

        try:
            data = json.loads(raw_response_text)
        except Exception as e:
            logger.error(f"Failed to parse Gemini JSON output: {raw_response_text}")
            raise ValueError(f"Invalid JSON output from AI provider: {e}")

        # Ensure correct modality field
        data["modality"] = expected_modality

        # Validate prediction
        allowed_predictions = {"Authentic", "Suspicious", "Manipulated", "Unsupported"}
        if data.get("prediction") not in allowed_predictions:
            data["prediction"] = "Suspicious"

        # Validate confidence_score range
        confidence = data.get("confidence_score", 50)
        try:
            confidence = int(confidence)
            confidence = max(0, min(100, confidence))
        except (ValueError, TypeError):
            confidence = 50
        data["confidence_score"] = confidence

        # Validate risk_level
        allowed_risks = {"Low", "Medium", "High", "Unknown"}
        if data.get("risk_level") not in allowed_risks:
            data["risk_level"] = "Medium"

        # Validate reasons
        reasons = data.get("reasons")
        if not isinstance(reasons, list) or not reasons:
            data["reasons"] = ["AI analysis completed."]
        else:
            data["reasons"] = [str(r) for r in reasons]

        # Validate summary
        summary = data.get("summary")
        if not summary or not isinstance(summary, str):
            data["summary"] = f"{expected_modality.capitalize()} content evaluated by VeriSight AI model."

        return AnalysisResult(**data)


# Global shared instance of AI Service
ai_service = AIService()
