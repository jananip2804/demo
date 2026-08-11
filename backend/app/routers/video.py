from typing import Optional
from fastapi import APIRouter, File, UploadFile
from app.schemas import AnalysisResponse

router = APIRouter(prefix="/analyze", tags=["Video Deepfake Analysis"])


@router.post("/video", response_model=AnalysisResponse)
async def analyze_video(
    file: UploadFile = File(...)
):
    """
    Endpoint for temporal video deepfake & face-swap detection.
    Accepts video file upload (MP4, AVI, MOV, WEBM, MKV, etc.).
    Returns mock JSON response with confidence score (0-100) and short explanation.
    """
    filename = file.filename or "sample_video.mp4"
    content_type = file.content_type or "video/mp4"
    content = await file.read()
    file_size = len(content)

    lowered_name = filename.lower()
    is_deepfake = "deepfake" in lowered_name or "swap" in lowered_name or "fake" in lowered_name or "ai" in lowered_name

    if is_deepfake or file_size % 2 == 1:
        confidence_score = 98.2
        ai_prob = 96.5
        verdict = "FAKE"
        explanation = (
            "Mock video analysis: Temporal neural inspection detected facial seam boundary jitter, "
            "inter-frame illumination flickering, and audio-visual lip sync desynchronization."
        )
        metrics = [
            {"name": "FaceSwap Confidence", "value": "96.5%", "status": "BAD"},
            {"name": "Frame Flickering Index", "value": "Severe Jitter", "status": "BAD"},
            {"name": "Blink Rate Anomaly", "value": "Unnatural (0.2/min)", "status": "BAD"},
            {"name": "Audio-Lip Sync Error", "value": "+140ms Lead", "status": "WARN"},
        ]
        flags = [
            {
                "type": "danger",
                "title": "Temporal Seam Artifacts",
                "description": "Noticeable boundary warping detected around jawline during head rotation frames."
            },
            {
                "type": "danger",
                "title": "Unnatural Ocular Dynamics",
                "description": "Blinking cadence and iris reflection alignment fall outside natural human statistical ranges."
            },
            {
                "type": "warning",
                "title": "Inter-Frame Lighting Instability",
                "description": "Facial skin luminance fluctuates independently of background lighting context."
            }
        ]
    else:
        confidence_score = 94.9
        ai_prob = 2.8
        verdict = "AUTHENTIC"
        explanation = (
            "Mock video analysis: Continuous spatio-temporal facial integrity confirmed across all frames. "
            "Lip movement matches audio waveform with 100% temporal synchronization."
        )
        metrics = [
            {"name": "Spatio-Temporal Integrity", "value": "Authentic (100%)", "status": "GOOD"},
            {"name": "Blink Cadence", "value": "Natural (14/min)", "status": "GOOD"},
            {"name": "Audio-Visual Sync", "value": "Perfect Match (0ms)", "status": "GOOD"},
            {"name": "Deepfake Artifacts", "value": "0 Detected", "status": "GOOD"},
        ]
        flags = [
            {
                "type": "success",
                "title": "Continuous Head Pose Geometry",
                "description": "3D facial mesh tracks smoothly across profile rotations without mesh warping."
            },
            {
                "type": "success",
                "title": "Natural Biological Micro-Movements",
                "description": "Subtle involuntary eye micro-saccades and pulse-induced skin color variations detected."
            }
        ]

    return AnalysisResponse(
        modality="video",
        verdict=verdict,
        confidence_score=confidence_score,
        confidence=confidence_score,
        aiProbability=ai_prob,
        explanation=explanation,
        summary=explanation,
        filename=filename,
        content_type=content_type,
        file_size_bytes=file_size,
        metrics=metrics,
        flags=flags,
        details={
            "analyzed_frames": 240,
            "fps": 30,
            "face_swap_detected": is_deepfake,
            "mock_mode": True
        }
    )
