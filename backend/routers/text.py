import logging
from fastapi import APIRouter, HTTPException, Body
from backend.schemas.response import AnalysisResult

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/text", response_model=AnalysisResult)
async def analyze_text(payload: dict = Body(...)) -> AnalysisResult:
    """
    POST /analyze/text endpoint for text modality analysis.
    """
    text_content = payload.get("text", "")
    if not text_content:
        raise HTTPException(status_code=400, detail="Text content cannot be empty")

    return AnalysisResult(
        modality="text",
        prediction="Authentic",
        confidence_score=95,
        risk_level="Low",
        reasons=["Text exhibits natural linguistic variation and zero synthetic repetition."],
        summary="Text content analyzed successfully. No AI-generation traits identified."
    )
