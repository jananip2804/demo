from fastapi import APIRouter
from app.schemas import AnalysisResponse, TextAnalysisRequest

router = APIRouter(prefix="/analyze", tags=["Text Analysis"])


@router.post("/text", response_model=AnalysisResponse)
async def analyze_text(
    payload: TextAnalysisRequest
):
    """
    Endpoint for text analysis & fact-checking.
    Accepts simple JSON body like {"text": "some text"}.
    Returns mock JSON response with confidence score (0-100) and short explanation.
    """
    raw_text = payload.text or ""
    filename = None
    content_type = "text/plain" if raw_text else None
    file_size = len(raw_text.encode("utf-8")) if raw_text else 0

    # Check text content for keyword hints to produce dynamic mock results
    lowered = raw_text.lower()
    is_fake_keyword = any(kw in lowered for kw in [
        "secret", "laser", "conspiracy", "taken down", "unverified", "magic", "fake", "alien"
    ])

    if is_fake_keyword:
        confidence_score = 94.2
        ai_prob = 89.0
        verdict = "FAKE"
        explanation = (
            "Mock text analysis: High probability of fabricated sensationalist content. "
            "NLP models detected excessive emotional manipulation tokens, clickbait structural patterns, "
            "and unverified conspiracy tropes."
        )
        metrics = [
            {"name": "LLM Generation Risk", "value": "89%", "status": "BAD"},
            {"name": "Source Reputation", "value": "Low / Unknown", "status": "BAD"},
            {"name": "Sensationalism Index", "value": "9.2 / 10", "status": "BAD"},
            {"name": "Factual Cross-Check", "value": "0 / 5 Match", "status": "BAD"},
        ]
        flags = [
            {
                "type": "danger",
                "title": "Unsubstantiated Claim Alert",
                "description": "Text contains unverified conspiracy tropes without citations to accredited research."
            },
            {
                "type": "danger",
                "title": "Sensationalist Urgency",
                "description": "Detected emotional pressure keywords designed to incentivize viral sharing."
            },
            {
                "type": "warning",
                "title": "Synthetic Perplexity Pattern",
                "description": "Syntactic structure matches fine-tuned LLM generator output templates."
            }
        ]
    else:
        confidence_score = 96.5
        ai_prob = 5.0
        verdict = "AUTHENTIC"
        explanation = (
            "Mock text analysis: Article content exhibits high factual alignment with verified news wire archives. "
            "Syntactic distribution aligns with professional journalism standards."
        )
        metrics = [
            {"name": "Factual Accuracy Score", "value": "96.5%", "status": "GOOD"},
            {"name": "Publisher Authority", "value": "Verified Tier-1", "status": "GOOD"},
            {"name": "Objectivity Score", "value": "8.8 / 10", "status": "GOOD"},
            {"name": "Cross-Source Matches", "value": "14 Outlets", "status": "GOOD"},
        ]
        flags = [
            {
                "type": "success",
                "title": "Cross-Referenced Sources",
                "description": "Claims verified against international press wires & open data archives."
            },
            {
                "type": "success",
                "title": "Neutral Tone Profile",
                "description": "Balanced vocabulary usage with zero clickbait triggers detected."
            }
        ]

    return AnalysisResponse(
        modality="text",
        verdict=verdict,
        confidence_score=confidence_score,
        confidence=confidence_score,
        aiProbability=ai_prob,
        explanation=explanation,
        summary=explanation,
        filename=filename,
        content_type=content_type or ("text/plain" if raw_text else None),
        file_size_bytes=file_size or (len(raw_text.encode("utf-8")) if raw_text else 0),
        metrics=metrics,
        flags=flags,
        details={
            "analyzed_length_chars": len(raw_text),
            "language": "en",
            "mock_mode": True
        }
    )
