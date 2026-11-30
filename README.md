# 🔍 VeriSight
### Multimodal Deepfake Detection & Misinformation Analysis Platform

**VeriSight** is a multimodal content verification platform designed to analyse digital media and identify potential manipulation, synthetic content, and misleading information across text, images, audio, and video.

With the increasing sophistication of AI-generated content, distinguishing authentic media from manipulated or misleading information has become increasingly challenging. VeriSight explores a unified analysis framework that brings multiple forms of content verification into a single platform.

---

## 🎯 Project Objective

To develop a unified platform that evaluates the credibility of digital content by identifying potential signs of manipulation, synthetic media generation, and misinformation across multiple modalities.

The project aims to explore how different content analysis techniques can be integrated to support more informed assessments of digital media authenticity.

## ✨ Key Features

### 1. Text Analysis
- Analyse textual content for potentially misleading claims.
- Identify suspicious narratives and misinformation patterns.
- Examine linguistic characteristics that may indicate manipulated or misleading information.

### 2. Image Analysis
- Identify potentially AI-generated images.
- Analyse visual inconsistencies and manipulation artifacts.
- Examine image characteristics that may indicate synthetic generation or editing.

### 3. Audio Analysis
- Analyse audio recordings for potential synthetic speech.
- Investigate indicators of AI-generated voices and voice cloning.
- Identify possible inconsistencies in audio characteristics.

### 4. Video Analysis
- Detect potential deepfake videos and face-swapping manipulations.
- Examine facial and visual inconsistencies across video frames.
- Analyse video content for possible synthetic or manipulated elements.

## ⚙️ System Workflow

VeriSight follows a multimodal analysis approach:

1. **Content Input:** Accept digital content in supported formats.
2. **Modality Identification:** Determine whether the submitted content is text, image, audio, or video.
3. **Content Analysis:** Process the submitted content through the corresponding modality-specific analysis module.
4. **Result Generation:** Generate structured findings and potential indicators of manipulation.
5. **Verification:** Present the results to help users make more informed judgments about digital content credibility.

## 🏗️ System Architecture

VeriSight is structured around four modality-specific analysis modules connected through a unified backend.

| Module | Primary Focus |
|---|---|
| Text Analysis | Misinformation and misleading claims |
| Image Analysis | AI-generated and manipulated images |
| Audio Analysis | Synthetic speech and voice cloning |
| Video Analysis | Deepfakes and visual manipulation |

### Architecture Overview

```text
                 VERISIGHT
                     |
                     v
               Content Input
                     |
                     v
             Modality Identification
                     |
          ┌──────────┼──────────┐
          |          |          |
          v          v          v
         Text      Image     Audio / Video
          |          |          |
          v          v          v
       Analysis   Analysis   Analysis
          |          |          |
          └──────────┼──────────┘
                     |
                     v
            Result Generation
                     |
                     v
           Structured Analysis
                     |
                     v
              User Interface
```

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React, JavaScript |
| Build Tool | Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| API Server | Uvicorn |
| AI Integration | Google Gemini API |
| Image Processing | OpenCV |
| Audio Metadata | Mutagen |
| Data Validation | Pydantic |
| Environment Configuration | python-dotenv |
| Testing | Pytest, HTTPX |
| Deployment | Railway |

## 📁 Project Structure

```text
VeriSight/
│
├── backend/
│   ├── main.py
│   ├── routers/
│   │   ├── text.py
│   │   ├── image.py
│   │   ├── audio.py
│   │   └── video.py
│   │
│   ├── services/
│   │   └── ai_service.py
│   │
│   ├── schemas/
│   │   └── response.py
│   │
│   └── utils/
│       └── media_validation.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── tests/
├── requirements.txt
├── .env.example
└── README.md
```

## 🌐 Live API & Documentation

The VeriSight backend is deployed on Railway and exposes its analysis functionality through REST API endpoints.

<details>
<summary><strong>View API details</strong></summary>

**API Base URL**

https://verisight-api-production-9fda202b.up.railway.app

**Interactive API Documentation (Swagger UI)**

[Explore VeriSight API Documentation](https://verisight-api-production-9fda202b.up.railway.app/docs)

The interactive documentation provides access to the available API routes, request parameters, supported inputs, and response structures.

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend service status |
| POST | `/analyze/text` | Text analysis |
| POST | `/analyze/image` | Image analysis |
| POST | `/analyze/audio` | Audio analysis |
| POST | `/analyze/video` | Video analysis |

</details>

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- Git
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/jananip2804/demo.git
cd demo
```

### 2. Set Up the Backend

Create a virtual environment:

```bash
py -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

Replace the placeholder with your actual API key.

**Important:** Never commit API keys or sensitive credentials to version control.

### 4. Start the Backend

From the project root:

```bash
py -m uvicorn backend.main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

Local API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Set Up the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the development URL displayed in the terminal to access the application.

### 6. Build for Production

```bash
npm run build
```

## 🧠 Core Areas of Investigation

- Deepfake Detection
- Synthetic Media Identification
- Multimodal Content Analysis
- Image Forensics
- Audio Authenticity Analysis
- Misinformation Detection
- Digital Media Verification

## 🔬 Potential Applications

- Digital media verification.
- Social media content assessment.
- Detection of AI-generated media.
- Identification of manipulated audiovisual content.
- Misinformation awareness and analysis.
- Digital journalism and fact-checking support.

## 📌 Project Status

VeriSight is an ongoing multimodal content analysis project.

Its modular architecture supports the independent development of text, image, audio, and video analysis components, with a unified interface for presenting analysis results.

The capabilities and depth of analysis may vary between modalities depending on the current implementation and configured analysis services.

## ⚠️ Disclaimer

VeriSight is intended as an assistive content analysis platform.

Automated detection results should be treated as indicators rather than definitive proof of manipulation or authenticity. Detection accuracy may vary depending on content quality, manipulation techniques, and the analysis methods employed.

Independent verification and human judgment remain essential.

---

<p align="center">
  <b>VeriSight — See Beyond What You See.</b>
  <br/>
  <i>Exploring a more informed and trustworthy digital environment through multimodal content analysis.</i>
</p>
