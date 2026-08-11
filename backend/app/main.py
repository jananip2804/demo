from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import text, image, audio, video

app = FastAPI(
    title="VeriFact AI - Multimodal Detection API",
    description="FastAPI backend providing mock endpoints for testing text, image, audio, and video fake news & deepfake detection.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS Middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows requests from Vite (http://localhost:5173), Next.js, or any frontend host
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Modality Routers
app.include_router(text.router)
app.include_router(image.router)
app.include_router(audio.router)
app.include_router(video.router)


@app.get("/", tags=["Health & Info"])
async def root():
    """Root status endpoint returning API details and available endpoints."""
    return {
        "status": "online",
        "service": "VeriFact AI Multimodal Detection API",
        "version": "1.0.0",
        "endpoints": {
            "text_analysis": "/analyze/text",
            "image_analysis": "/analyze/image",
            "audio_analysis": "/analyze/audio",
            "video_analysis": "/analyze/video",
            "swagger_docs": "/docs"
        }
    }


@app.get("/health", tags=["Health & Info"])
async def health_check():
    """Health check endpoint for status monitoring."""
    return {"status": "healthy"}
