from pydantic import BaseModel, Field
from typing import Literal

class AnalysisResponse(BaseModel):
    modality: Literal["text", "image", "audio", "video"]
    prediction: Literal["Real", "Suspicious", "Manipulated"]
    confidence_score: int = Field(ge=0, le=100)
    risk_level: Literal["Low", "Medium", "High"]
    reasons: list[str]
    summary: str
