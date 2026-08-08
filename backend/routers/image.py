from fastapi import APIRouter, HTTPException, UploadFile, File
from models.response import AnalysisResponse
from services.ai_analyzer import analyze_with_ai
from PIL import Image
import io

router = APIRouter(prefix="/analyze", tags=["analyze"])

MAX_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_FORMATS = {"PNG", "JPEG", "WEBP"}

@router.post("/image", response_model=AnalysisResponse)
async def analyze_image(file: UploadFile = File(...)):
    # Read the file
    content = await file.read()
    
    if len(content) > MAX_SIZE:
        raise HTTPException(status_code=413, detail="File too large (max 10MB)")
        
    # Verify image with Pillow
    try:
        img = Image.open(io.BytesIO(content))
        img.verify()  # verify checks the integrity
    except Exception:
        raise HTTPException(status_code=422, detail="Corrupt or unreadable image")
        
    # Re-open to get format since verify() might leave it in a closed/unreadable state
    try:
        img = Image.open(io.BytesIO(content))
        fmt = img.format
    except Exception:
        raise HTTPException(status_code=422, detail="Corrupt or unreadable image")

    if fmt not in ALLOWED_FORMATS:
        raise HTTPException(status_code=415, detail=f"Unsupported image format: {fmt}. Allowed: PNG, JPEG, WEBP")
        
    # Send image bytes to AI
    try:
        result = await analyze_with_ai(content, "image")
        return result
    except HTTPException as e:
        if "AI provider failure" in str(e.detail):
             # 502 is raised by the AI analyzer
             raise e
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Unexpected error during image analysis")
    finally:
        # Clean up the file
        await file.close()
