from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field


class AnalysisMetric(BaseModel):
    name: str = Field(..., example="LLM Generation Risk")
    value: str = Field(..., example="88%")
    status: Literal["GOOD", "BAD", "WARN"] = Field(..., example="BAD")


class AnalysisFlag(BaseModel):
    type: Literal["danger", "warning", "success"] = Field(..., example="danger")
    title: str = Field(..., example="Unsubstantiated Claim Alert")
    description: str = Field(..., example="Mentions orbital lasers & weather control without citations.")


class AnalysisResponse(BaseModel):
    modality: str = Field(..., example="text", description="Type of analysis: text, image, audio, video")
    verdict: Literal["AUTHENTIC", "SUSPICIOUS", "FAKE"] = Field(..., example="FAKE", description="Overall analysis verdict")
    confidence_score: float = Field(..., ge=0, le=100, example=94.5, description="Confidence score from 0 to 100")
    confidence: float = Field(..., ge=0, le=100, example=94.5, description="Confidence score from 0 to 100 (alias for compatibility)")
    aiProbability: float = Field(..., ge=0, le=100, example=88.0, description="Estimated AI/synthetic probability percentage (0-100)")
    explanation: str = Field(..., example="Mock analysis completed successfully.", description="Short explanation of analysis results")
    summary: str = Field(..., example="Mock analysis summary.", description="Summary snippet of the analysis result")
    filename: Optional[str] = Field(None, example="sample.txt", description="Name of the analyzed file if applicable")
    content_type: Optional[str] = Field(None, example="text/plain", description="MIME content type of analyzed file")
    file_size_bytes: Optional[int] = Field(None, example=1024, description="Size of uploaded file in bytes")
    metrics: List[AnalysisMetric] = Field(default_factory=list, description="Structured metrics list")
    flags: List[AnalysisFlag] = Field(default_factory=list, description="Forensic inspection flags")
    details: Dict[str, Any] = Field(default_factory=dict, description="Additional modality-specific metadata")


class TextAnalysisRequest(BaseModel):
    text: Optional[str] = Field(None, example="Sample text article to analyze for fake news detection.")
