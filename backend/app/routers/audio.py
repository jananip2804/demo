from typing import Optional
from fastapi import APIRouter, File, UploadFile
from app.schemas import AnalysisResponse

router = APIRouter(prefix="/analyze", tags=["Audio Cloning Analysis"])


@router.post("/audio", response_model=AnalysisResponse)
async def analyze_audio(
    file: UploadFile = File(...)
):
    """
    Endpoint for voice cloning & audio deepfake inspection.
    Accepts audio file upload (WAV, MP3, AAC, FLAC, OGG, etc.).
    Returns mock JSON response with confidence score (0-100) and short explanation.
    """
    filename = file.filename or "voice_recording.wav"
    content_type = file.content_type or "audio/wav"
    content = await file.read()
    file_size = len(content)

    lowered_name = filename.lower()
    is_cloned = "clone" in lowered_name or "fake" in lowered_name or "synthetic" in lowered_name or "tts" in lowered_name

    if is_cloned or file_size % 2 == 1:
        confidence_score = 96.1
        ai_prob = 91.8
        verdict = "FAKE"
        explanation = (
            "Mock audio analysis: Spectrogram feature inspection detected neural text-to-speech vocoder phase anomalies, "
            "pitch quantization steps, and unnatural silence phase truncation."
        )
        metrics = [
            {"name": "Neural Vocoder Match", "value": "91.8%", "status": "BAD"},
            {"name": "Spectrogram Continuity", "value": "Segmented", "status": "BAD"},
            {"name": "Pitch Quantization Delta", "value": "+4.2 Hz (Abnormal)", "status": "WARN"},
            {"name": "Background Room Impulse", "value": "Synthetic Zero-Noise", "status": "BAD"},
        ]
        flags = [
            {
                "type": "danger",
                "title": "Synthetic Pitch Steps",
                "description": "Fundamental frequency (F0) tracks show step-wise transitions characteristic of ElevenLabs/TTS models."
            },
            {
                "type": "danger",
                "title": "Phase Discontinuity",
                "description": "High-frequency audio spectrum lacks expected natural acoustic reverberation decay."
            },
            {
                "type": "warning",
                "title": "Codec Quantization Artifacts",
                "description": "Abnormal compression ratio detected across upper harmonics above 8kHz."
            }
        ]
    else:
        confidence_score = 92.4
        ai_prob = 3.6
        verdict = "AUTHENTIC"
        explanation = (
            "Mock audio analysis: Human vocal tract resonance verified. "
            "Spectrogram exhibits natural micro-tremors, continuous vocal cord harmonics, and organic ambient noise."
        )
        metrics = [
            {"name": "Vocal Tract Integrity", "value": "Human Organic", "status": "GOOD"},
            {"name": "Acoustic Noise Floor", "value": "Natural (-48 dB)", "status": "GOOD"},
            {"name": "Formant Dispersion", "value": "Natural Variance", "status": "GOOD"},
            {"name": "Vocoder Artifacts", "value": "0 Detected", "status": "GOOD"},
        ]
        flags = [
            {
                "type": "success",
                "title": "Organic Formant Transitions",
                "description": "Smooth continuous acoustic glides matching natural human larynx physiology."
            },
            {
                "type": "success",
                "title": "Consistent Room Acoustics",
                "description": "Ambient room reverberation profile remains uninterrupted across vocal pauses."
            }
        ]

    return AnalysisResponse(
        modality="audio",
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
            "sample_rate_hz": 44100,
            "estimated_duration_sec": round(max(1.0, file_size / 32000), 2),
            "spectrogram_processed": True,
            "mock_mode": True
        }
    )
