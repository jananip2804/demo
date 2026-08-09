import logging
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse

from backend.routers import audio, video, text, image

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="VeriSight Backend API",
    description="Multimodal AI System for Text, Image, Audio, and Video Analysis",
    version="1.0.0",
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler (Section 21).
    - Preserves specific HTTP error codes (400, 413, 422, 502) without flattening.
    - Logs unhandled server errors and returns generic 500 without leaking stack traces or paths.
    """
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
            headers=getattr(exc, "headers", None),
        )

    logger.exception(f"Unhandled internal server exception on request {request.url.path}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal processing error"},
    )


# Register modality routers with /analyze prefix (Section 19)
app.include_router(text.router, prefix="/analyze", tags=["text"])
app.include_router(image.router, prefix="/analyze", tags=["image"])
app.include_router(audio.router, prefix="/analyze", tags=["audio"])
app.include_router(video.router, prefix="/analyze", tags=["video"])


@app.get("/")
async def root():
    return {
        "service": "VeriSight Backend API",
        "status": "online",
        "endpoints": [
            "/analyze/text",
            "/analyze/image",
            "/analyze/audio",
            "/analyze/video",
        ],
    }
