import os
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

from routers import text, image

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Verify environment
api_key = os.getenv("AI_API_KEY")
model = os.getenv("AI_MODEL")

if not api_key:
    logger.error("AI_API_KEY environment variable is missing!")
    import sys
    sys.exit(1)
    
if not model:
    logger.error("AI_MODEL environment variable is missing!")
    import sys
    sys.exit(1)

app = FastAPI(title="VeriSight API", version="0.1.0")

# CORS setup
# NOTE: allow_origins=["*"] is used for the hackathon. This must be restricted before production deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(text.router)
app.include_router(image.router)

@app.get("/")
async def health_check():
    return {
        "status": "running",
        "message": "Fake News & Deepfake Detection API"
    }

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # Log the unexpected error server-side
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    # Return generic 500 error
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
