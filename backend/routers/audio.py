import os
import logging
from typing import Dict, Any
from fastapi import APIRouter, UploadFile, File, HTTPException
import mutagen

from backend.schemas.response import AnalysisResult
from backend.services.ai_service import ai_service
from backend.utils.media_validation import (
    save_upload_to_tempfile,
    validate_extension,
    validate_mime_type,
    safe_remove_file,
)

logger = logging.getLogger(__name__)

router = APIRouter()

ALLOWED_AUDIO_EXTENSIONS = {".wav", ".mp3", ".m4a"}
ALLOWED_AUDIO_MIMES = {"audio/wav", "audio/x-wav", "audio/mpeg", "audio/mp4", "audio/x-m4a"}
MAX_AUDIO_SIZE_BYTES = 20 * 1024 * 1024  # 20 MB limit


@router.post("/audio", response_model=AnalysisResult)
async def analyze_audio(file: UploadFile = File(...)) -> AnalysisResult:
    """
    POST /analyze/audio endpoint (prefix '/analyze' is added during router registration).
    Validates audio media, extracts metadata using mutagen, and invokes AI analyzer.
    """
    # Step 1 — Extension validation
    validate_extension(file.filename, ALLOWED_AUDIO_EXTENSIONS)
    _, ext = os.path.splitext(file.filename or "")

    tmp_path = None
    try:
        # Step 2 — Stream upload and size limit check (20 MB limit)
        # Note: save_upload_to_tempfile handles partial file deletion on 413
        tmp_path = save_upload_to_tempfile(file, MAX_AUDIO_SIZE_BYTES, suffix=ext.lower())

        # Step 3 — MIME content magic byte validation
        validate_mime_type(tmp_path, ALLOWED_AUDIO_MIMES, ext)

        # Step 4 — Media parsing via mutagen
        try:
            audio_info = mutagen.File(tmp_path)
            if audio_info is None or not hasattr(audio_info, "info"):
                raise ValueError("Unparseable audio format")

            duration = round(getattr(audio_info.info, "length", 0.0), 2)
            sample_rate = getattr(audio_info.info, "sample_rate", None)
            channels = getattr(audio_info.info, "channels", None)
            bitrate = getattr(audio_info.info, "bitrate", None)

            metadata: Dict[str, Any] = {
                "duration": duration,
                "sample_rate": sample_rate,
                "format": ext.lstrip(".").lower(),
                "channels": channels,
                "bitrate": bitrate,
            }
        except Exception as parse_err:
            logger.warning(f"Audio media parsing error for {file.filename}: {parse_err}")
            raise HTTPException(status_code=400, detail="Invalid or corrupted file")

        # Step 5 — AI Capability check & service invocation
        if not ai_service.supports_audio():
            logger.info("Configured AI provider does not support audio analysis. Returning fallback 200 response.")
            return AnalysisResult(
                modality="audio",
                prediction="Unsupported",
                confidence_score=0,
                risk_level="Unknown",
                reasons=[
                    "The configured AI analyzer does not currently support audio analysis."
                ],
                summary=(
                    f"Audio metadata was successfully validated (duration: {duration}s, format: {ext.lstrip('.').lower()}), "
                    "but audio AI analysis is currently unavailable."
                ),
            )

        try:
            result = ai_service.analyze_audio(tmp_path, metadata)
            return result
        except HTTPException:
            raise
        except Exception as ai_err:
            logger.error(f"AI analyzer call failed during audio analysis: {ai_err}")
            raise HTTPException(status_code=502, detail="AI analysis service unavailable")

    except HTTPException:
        raise
    except Exception as err:
        logger.exception(f"Unexpected internal error processing audio upload: {err}")
        raise HTTPException(status_code=500, detail="Internal processing error")
    finally:
        # Step 6 — Guarantee temp file cleanup on every path
        safe_remove_file(tmp_path)
