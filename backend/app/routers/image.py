from typing import Optional
from fastapi import APIRouter, File, UploadFile
from app.schemas import AnalysisResponse

router = APIRouter(prefix="/analyze", tags=["Image Forgery Analysis"])


@router.post("/image", response_model=AnalysisResponse)
async def analyze_image(
    file: UploadFile = File(...)
):
    """
    Endpoint for image forgery & deepfake portrait analysis.
    Accepts image file upload (JPEG, PNG, WEBP, etc.).
    Returns mock JSON response with confidence score (0-100) and short explanation.
    """
    filename = file.filename or "uploaded_image.jpg"
    content_type = file.content_type or "image/jpeg"
    content = await file.read()
    file_size = len(content)

    # Check filename hints for mock verdict customization
    lowered_name = filename.lower()
    is_fake = "fake" in lowered_name or "synthetic" in lowered_name or "ai" in lowered_name or "deepfake" in lowered_name

    if is_fake or file_size % 2 == 1:
        confidence_score = 97.4
        ai_prob = 95.2
        verdict = "FAKE"
        explanation = (
            "Mock image analysis: EfficientNet-B7 classifier identified key GAN facial artifact anomalies, "
            "pupil asymmetry, and Error Level Analysis (ELA) compression noise dispersion."
        )
        metrics = [
            {"name": "GAN Fingerprint Score", "value": "95.2%", "status": "BAD"},
            {"name": "Facial Boundary Integrity", "value": "Low", "status": "BAD"},
            {"name": "EXIF Camera Signature", "value": "Missing / Stripped", "status": "WARN"},
            {"name": "Frequency Domain Peak", "value": "Abnormal Peak", "status": "BAD"},
        ]
        flags = [
            {
                "type": "danger",
                "title": "Facial Asymmetry Inconsistency",
                "description": "Left pupil reflectance vector deviates from natural ambient light sources."
            },
            {
                "type": "danger",
                "title": "High-Frequency ELA Compression Noise",
                "description": "Error Level Analysis highlights artificial edge blending around hairline."
            },
            {
                "type": "warning",
                "title": "Stripped Metadata",
                "description": "No original EXIF hardware sensor serial number or ISO parameters present."
            }
        ]
    else:
        confidence_score = 93.8
        ai_prob = 4.1
        verdict = "AUTHENTIC"
        explanation = (
            "Mock image analysis: Image verified as authentic hardware camera capture. "
            "Sensor noise profile and specular reflection vectors conform to physical camera standards."
        )
        metrics = [
            {"name": "EXIF Integrity Score", "value": "100%", "status": "GOOD"},
            {"name": "Noise Pattern Variance", "value": "Natural Sensor Noise", "status": "GOOD"},
            {"name": "Color Channel Consistency", "value": "98.2%", "status": "GOOD"},
            {"name": "Synthetic Artifacts", "value": "0 Detected", "status": "GOOD"},
        ]
        flags = [
            {
                "type": "success",
                "title": "Valid Sensor Noise Signature",
                "description": "Prussian camera sensor fingerprint matches physical hardware CMOS parameters."
            },
            {
                "type": "success",
                "title": "Authentic Lighting Physics",
                "description": "Reflection vectors across specular highlights strictly conform to natural single-point light."
            }
        ]

    return AnalysisResponse(
        modality="image",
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
            "ela_heatmap_generated": True,
            "detected_resolution": "1920x1080",
            "mock_mode": True
        }
    )
