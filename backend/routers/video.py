import os
import logging
from typing import Dict, Any, List
from fastapi import APIRouter, UploadFile, File, HTTPException
import cv2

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

ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi"}
ALLOWED_VIDEO_MIMES = {"video/mp4", "video/quicktime", "video/x-msvideo", "video/avi"}
MAX_VIDEO_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB limit
NUM_REPRESENTATIVE_FRAMES = 5


@router.post("/video", response_model=AnalysisResult)
async def analyze_video(file: UploadFile = File(...)) -> AnalysisResult:
    """
    POST /analyze/video endpoint (prefix '/analyze' is added during router registration).
    Validates video media, extracts metadata & ~5 representative frames via OpenCV, and aggregates AI verdicts.
    """
    # Step 1 — Extension validation
    validate_extension(file.filename, ALLOWED_VIDEO_EXTENSIONS)
    _, ext = os.path.splitext(file.filename or "")

    tmp_path = None
    try:
        # Step 2 — Stream upload and size limit check (50 MB limit)
        # Note: save_upload_to_tempfile handles partial file deletion on 413
        tmp_path = save_upload_to_tempfile(file, MAX_VIDEO_SIZE_BYTES, suffix=ext.lower())

        # Step 3 — MIME content magic byte validation
        validate_mime_type(tmp_path, ALLOWED_VIDEO_MIMES, ext)

        # Step 4 — OpenCV video metadata extraction & validation
        cap = cv2.VideoCapture(tmp_path)
        if not cap.isOpened():
            logger.warning(f"OpenCV failed to open video file {file.filename}")
            raise HTTPException(status_code=400, detail="Invalid or corrupted file")

        fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        # Guard against zero or corrupted metadata
        if fps <= 0 or frame_count <= 0 or width <= 0 or height <= 0:
            cap.release()
            logger.warning(f"Video file {file.filename} has invalid metadata (fps={fps}, frames={frame_count})")
            raise HTTPException(status_code=400, detail="Invalid or corrupted file")

        duration = frame_count / fps

        metadata: Dict[str, Any] = {
            "fps": fps,
            "frame_count": frame_count,
            "width": width,
            "height": height,
            "duration": round(duration, 2),
            "format": ext.lstrip(".").lower(),
        }

        # Step 5 — Representative frame extraction (~5 frames)
        if frame_count < NUM_REPRESENTATIVE_FRAMES:
            target_indices = list(range(frame_count))
        else:
            # Select interior positions evenly spaced across the video (e.g. ~10%, 30%, 50%, 70%, 90%)
            target_indices = [
                int(frame_count * (i + 1) / (NUM_REPRESENTATIVE_FRAMES + 1))
                for i in range(NUM_REPRESENTATIVE_FRAMES)
            ]

        encoded_frames: List[bytes] = []
        for idx in target_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            success, frame = cap.read()
            if success and frame is not None:
                # Encode frame to JPEG byte buffer
                encode_success, buffer = cv2.imencode(".jpg", frame)
                if encode_success:
                    encoded_frames.append(buffer.tobytes())

        cap.release()

        # Step 6 — Frame extraction safety check
        if not encoded_frames:
            logger.warning(f"No usable frames could be extracted from {file.filename}")
            raise HTTPException(status_code=422, detail="Unable to extract frames from video")

        # Step 7 — AI Analysis & Multi-frame aggregation
        try:
            result = ai_service.analyze_video_frames(encoded_frames, metadata)
            return result
        except HTTPException:
            raise
        except Exception as ai_err:
            logger.error(f"AI analyzer call failed during video frame analysis: {ai_err}")
            raise HTTPException(status_code=502, detail="AI analysis service unavailable")

    except HTTPException:
        raise
    except Exception as err:
        logger.exception(f"Unexpected internal error processing video upload: {err}")
        raise HTTPException(status_code=500, detail="Internal processing error")
    finally:
        # Step 8 — Guarantee temp file cleanup on every path
        safe_remove_file(tmp_path)
