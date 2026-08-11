# VeriFact AI Backend (FastAPI Mock Server)

This directory contains the FastAPI backend for **VeriFact AI**, providing mock API endpoints for text, image, audio, and video fake news and deepfake detection.

---

## 🚀 Endpoints Summary

All endpoints return structured JSON with confidence score (0-100), verdict (`AUTHENTIC`, `SUSPICIOUS`, `FAKE`), short explanation, metrics, and flags.

| Endpoint | Method | Input Type | Description |
| :--- | :--- | :--- | :--- |
| `GET /` | `GET` | None | API Root status & endpoints list |
| `GET /health` | `GET` | None | Health check endpoint |
| `POST /analyze/text` | `POST` | JSON `{"text": "..."}` | Text article fact-checking & NLP verification |
| `POST /analyze/image` | `POST` | `multipart/form-data` (`file`) | Image forgery & deepfake portrait analysis |
| `POST /analyze/audio` | `POST` | `multipart/form-data` (`file`) | Voice cloning & spectrogram feature inspection |
| `POST /analyze/video` | `POST` | `multipart/form-data` (`file`) | Spatio-temporal video deepfake & face-swap detection |

---

## 🛠️ Setup & Running Instructions

### 1. Prerequisites
Ensure Python 3.9+ is installed on your system.

### 2. Create Virtual Environment & Install Dependencies

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Start Server

You can start the FastAPI server using either command:

```bash
# Option A: Using run.py helper
python run.py

# Option B: Using Uvicorn CLI
uvicorn app.main:app --reload --port 8000
```

The API will be available at:
- **Base URL:** `http://localhost:8000`
- **Interactive Swagger Docs:** `http://localhost:8000/docs`
- **ReDoc Documentation:** `http://localhost:8000/redoc`

---

## 🧪 Example API Calls

### Text Analysis
```bash
curl -X POST "http://localhost:8000/analyze/text" \
     -H "Content-Type: application/json" \
     -d '{"text": "BREAKING: Secret government lasers caused hurricane!"}'
```

### Image Analysis
```bash
curl -X POST "http://localhost:8000/analyze/image" \
     -F "file=@/path/to/sample_image.jpg"
```

### Audio Analysis
```bash
curl -X POST "http://localhost:8000/analyze/audio" \
     -F "file=@/path/to/sample_audio.wav"
```

### Video Analysis
```bash
curl -X POST "http://localhost:8000/analyze/video" \
     -F "file=@/path/to/sample_video.mp4"
```

---

## 📋 Sample Response Format

```json
{
  "modality": "text",
  "verdict": "FAKE",
  "confidence_score": 94.2,
  "confidence": 94.2,
  "aiProbability": 89.0,
  "explanation": "Mock text analysis: High probability of fabricated sensationalist content. NLP models detected excessive emotional manipulation tokens, clickbait structural patterns, and unverified conspiracy tropes.",
  "summary": "Mock text analysis: High probability of fabricated sensationalist content.",
  "filename": null,
  "content_type": "text/plain",
  "file_size_bytes": 62,
  "metrics": [
    {
      "name": "LLM Generation Risk",
      "value": "89%",
      "status": "BAD"
    }
  ],
  "flags": [
    {
      "type": "danger",
      "title": "Unsubstantiated Claim Alert",
      "description": "Text contains unverified conspiracy tropes without citations to accredited research."
    }
  ],
  "details": {
    "analyzed_length_chars": 62,
    "language": "en",
    "mock_mode": true
  }
}
```
