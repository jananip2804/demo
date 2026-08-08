from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, constr
from models.response import AnalysisResponse
from services.ai_analyzer import analyze_with_ai

router = APIRouter(prefix="/analyze", tags=["analyze"])

class TextRequest(BaseModel):
    text: constr(min_length=1)

@router.post("/text", response_model=AnalysisResponse)
async def analyze_text(request: TextRequest = Body(...)):
    if not request.text.strip():
        raise HTTPException(status_code=422, detail="Text cannot be empty or whitespace only")
    if len(request.text) > 20000:
        raise HTTPException(status_code=422, detail="Text is too long (max 20,000 characters)")
        
    return await analyze_with_ai(request.text, "text")
