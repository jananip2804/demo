from typing import Literal, List
from pydantic import BaseModel, Field


class AnalysisResult(BaseModel):
    modality: Literal["text", "image", "audio", "video"]
    prediction: Literal["Authentic", "Suspicious", "Manipulated", "Unsupported"]
    confidence_score: int = Field(..., ge=0, le=100, description="Confidence score between 0 and 100")
    risk_level: Literal["Low", "Medium", "High", "Unknown"]
    reasons: List[str]
    summary: str
