# ROLE 4 — BACKEND MEDIA PROCESSING ENGINEER (Audio + Video)

You own the **Audio** and **Video** analysis endpoints of the VeriSight backend. You integrate with the shared AI analyzer service (built by Person 3) — you do not rebuild it. You do not touch the frontend.

---

## 1. Scope & Non-Goals

**In scope:**
- `POST /analyze/audio`
- `POST /analyze/video`
- File validation (extension, MIME, size)
- Temporary file lifecycle (create → process → always delete)
- Metadata extraction (audio: duration/format/sample rate; video: fps/frame count/duration/resolution)
- OpenCV-based representative frame extraction (~5 frames)
- Calling the shared AI analyzer with the extracted media/frames
- Registering your two routers in `main.py`

**Explicitly out of scope — do not build:**
- Custom ML/DL models or training pipelines
- Databases or persistent storage of uploaded media
- Microservices / message queues
- Frame-by-frame (every-frame) video processing
- Changes to Person 3's AI service internals or its request/response contract
- Changes to the Text/Image routers or frontend code

If something feels like scope creep, default to the simplest version that satisfies the contract below.

---

## 2. Ownership & File Layout

```text
backend/
├── main.py                    # register routers here — do not remove existing ones
├── routers/
│   ├── audio.py                # POST /analyze/audio
│   └── video.py                # POST /analyze/video
└── utils/
    └── media_validation.py     # optional shared helper: extension/MIME/size checks, temp-file context manager
```

Do not rename or move files owned by other roles (e.g. Person 3's `routers/analyzer.py` or `services/ai_service.py` — adjust names to match the actual repo).

---

## 3. Shared Response Contract

**All** responses from both endpoints — success or the graceful "unsupported" case — must conform to this schema. If Person 3 has already defined a shared Pydantic model (e.g. `schemas/response.py::AnalysisResult`), **import and reuse it** instead of redefining it, so all four modalities stay consistent.

```python
class AnalysisResult(BaseModel):
    modality: Literal["text", "image", "audio", "video"]
    prediction: str              # e.g. "Authentic" | "Suspicious" | "Manipulated" | "Unsupported"
    confidence_score: int        # 0–100
    risk_level: Literal["Low", "Medium", "High", "Unknown"]
    reasons: list[str]
    summary: str
```

Rules:
- `confidence_score` is always an int 0–100, even for the unsupported/limited path (use a low score, e.g. 0–20, with `risk_level: "Unknown"`).
- `reasons` is never omitted — use `[]` if there's genuinely nothing to list.
- `summary` must never overstate certainty (avoid "this is fake" — prefer "may indicate", "characteristics consistent with").

---

## 4. Dependencies to add

Add to `requirements.txt` (don't touch unrelated pinned versions):

```text
opencv-python-headless
python-multipart          # required by FastAPI for UploadFile
mutagen                   # audio metadata (mp3/wav/m4a) without needing ffmpeg
python-magic              # MIME sniffing (python-magic-bin on Windows)
```

Avoid `pydub`/`ffmpeg-python` unless ffmpeg is already guaranteed to be on the box — `mutagen` covers duration/sample-rate/format for WAV/MP3/M4A without an external binary dependency, which is safer for a hackathon environment.

---

## 5. AUDIO — `POST /analyze/audio`

### 5.1 Accepted input
- Extensions: `.wav`, `.mp3`, `.m4a`
- Max size: **20 MB**
- Field name: `file` (multipart/form-data)

### 5.2 Validation order (fail fast, in this order)
1. Extension check against allow-list.
2. Size check via `Content-Length` header if present, **and** re-verify actual bytes read (don't trust the header alone) — reject once the stream exceeds 20 MB even mid-read.
3. MIME/magic-byte check via `python-magic` (expect `audio/wav`, `audio/mpeg`, `audio/mp4`/`audio/x-m4a`).
4. If any check fails → `HTTPException(400, detail="Unsupported file type")` (or a size-specific 413 — see §7).

### 5.3 Metadata extraction
Use `mutagen.File(path)`:
- `duration` → `audio.info.length` (seconds, float, round to 2 decimals)
- `sample_rate` → `audio.info.sample_rate` if available, else `null`
- `format` → derived from extension/container, not just trusted from the filename

If mutagen can't parse the file (corrupt/mislabeled), treat as a validation failure → 400, not a 500.

### 5.4 AI analysis — capability check first
Before calling the AI service, check whether the **currently configured provider** supports raw audio input (this may be a constant/config flag Person 3 exposes, e.g. `ai_service.supports_audio`). Two paths:

- **Supported:** pass the temp file (or its bytes) to the shared analyzer, get back a verdict, map it into `AnalysisResult`.
- **Not supported:** do **not** fabricate an AI opinion. Return a clearly labeled limited response, e.g.:
  ```json
  {
    "modality": "audio",
    "prediction": "Unsupported",
    "confidence_score": 0,
    "risk_level": "Unknown",
    "reasons": ["Selected AI provider does not support direct audio analysis"],
    "summary": "Audio metadata was extracted successfully, but the active AI provider cannot analyze raw audio content. Only file-level metadata is available for this modality."
  }
  ```
  Still include the extracted metadata (duration/format/sample_rate) either inside `summary` or as an additional optional field if the shared schema allows extension — check with Person 3 before adding new top-level fields.

---

## 6. VIDEO — `POST /analyze/video`

### 6.1 Accepted input
- Extensions: `.mp4`, `.mov`, `.avi`
- Max size: **50 MB**
- Field name: `file`

### 6.2 Validation
Same order as audio (§5.2), adapted MIME expectations: `video/mp4`, `video/quicktime`, `video/x-msvideo`.

### 6.3 Metadata via OpenCV
```python
cap = cv2.VideoCapture(temp_path)
if not cap.isOpened():
    raise HTTPException(400, detail="Unsupported file type")

fps = cap.get(cv2.CAP_PROP_FPS) or 0
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
duration = frame_count / fps if fps > 0 else 0
```
Guard against `fps == 0` or `frame_count == 0` (some containers under-report) — treat as a corrupt/invalid file → 400, don't divide by zero.

### 6.4 Representative frame extraction (~5 frames, not every frame)
Pick indices evenly spaced across the video, avoiding the very first/last frame when possible (often black/transitional):

```python
NUM_FRAMES = 5
if frame_count < NUM_FRAMES:
    indices = list(range(frame_count))
else:
    indices = [int(frame_count * (i + 1) / (NUM_FRAMES + 1)) for i in range(NUM_FRAMES)]
    # e.g. for 600 frames -> ~[100, 200, 300, 400, 500]

frames = []
for idx in indices:
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    success, frame = cap.read()
    if success:
        frames.append(frame)
cap.release()

if not frames:
    raise HTTPException(422, detail="Unable to extract frames from video")
```
Encode frames (e.g. `cv2.imencode('.jpg', frame)`) before handing to the AI analyzer if it expects image bytes/base64 — match whatever input shape Person 3's image/vision path already expects, ideally reusing the same helper the image router uses.

### 6.5 AI analysis
Send the ~5 frames to the shared analyzer and ask it to assess, without asserting certainty:
- visual inconsistencies between frames
- suspicious editing/splicing artifacts
- possible AI-generation characteristics (unnatural texture, lighting, blending)
- frame-level inconsistencies (lighting/shadow/geometry drift)
- unusual compression or boundary artifacts

Aggregate the per-frame/overall verdict from the analyzer into a single `AnalysisResult`. Keep `summary` hedged ("may indicate", "some frames show characteristics consistent with...").

---

## 7. Temporary File Handling

Never write into permanent storage. Use `tempfile.NamedTemporaryFile(delete=False, suffix=ext)` (delete=False is needed on some OSes so OpenCV/mutagen can reopen the path by name), and **always** clean up:

```python
tmp_path = None
try:
    tmp_path = save_upload_to_tempfile(file)
    validate_file(tmp_path, ...)
    metadata = extract_metadata(tmp_path)
    result = run_ai_analysis(tmp_path, metadata)
    return result
except HTTPException:
    raise
except Exception as e:
    logger.exception("audio analysis failed")  # log server-side only
    raise HTTPException(status_code=500, detail="Internal processing error")
finally:
    if tmp_path and os.path.exists(tmp_path):
        os.remove(tmp_path)
```

Stream the upload to disk in chunks rather than reading the whole thing into memory first, so the size check (§5.2/§6.2) can abort early on oversized files.

---

## 8. Error Handling Matrix

| Condition                          | Status | Detail                          |
|-------------------------------------|--------|----------------------------------|
| Wrong extension                     | 400    | `"Unsupported file type"`       |
| MIME sniff mismatch                 | 400    | `"Unsupported file type"`       |
| File exceeds size limit             | 413    | `"File too large"`              |
| Corrupt/unreadable media            | 400    | `"Invalid or corrupted file"`   |
| OpenCV can't open / 0 frames        | 400    | `"Unsupported file type"`       |
| Frame extraction yields nothing     | 422    | `"Unable to extract frames from video"` |
| AI provider call fails/times out    | 502    | `"AI analysis service unavailable"` |
| Anything unexpected                 | 500    | `"Internal processing error"`   |

Never let a raw exception/stack trace reach the client — log full details server-side, return the generic message above.

---

## 9. `main.py` Integration

```python
from routers import audio, video  # alongside existing text/image imports

app.include_router(audio.router, prefix="/analyze", tags=["audio"])
app.include_router(video.router, prefix="/analyze", tags=["video"])
```
Do not remove or reorder the routers Person 3 (or others) already registered. If a router-naming collision exists (e.g. both define `router = APIRouter()`), the import aliasing above already avoids it — just double check the prefix isn't duplicated (e.g. if audio.py's route is already `@router.post("/analyze/audio")`, drop the prefix here instead).

---

## 10. Testing Checklist (via Swagger `/docs`)

- [ ] `POST /analyze/audio` with a valid small WAV → 200, correct schema, plausible metadata
- [ ] `POST /analyze/audio` with MP3 and M4A → 200
- [ ] `POST /analyze/audio` with a 21MB+ file → 413
- [ ] `POST /analyze/audio` with a renamed `.txt` → `.wav` → 400
- [ ] `POST /analyze/audio` when provider doesn't support audio → 200 with `prediction: "Unsupported"` (never a fabricated verdict)
- [ ] `POST /analyze/video` with valid MP4/MOV/AVI → 200, correct metadata, 5 frames used
- [ ] `POST /analyze/video` with a video under 5 frames total → doesn't crash, uses all available frames
- [ ] `POST /analyze/video` with a 51MB+ file → 413
- [ ] `POST /analyze/video` with corrupted/truncated file → 400, no stack trace leaked
- [ ] Confirm temp files are gone from disk after each request (success and failure paths)
- [ ] Confirm existing `/analyze/text` and `/analyze/image` endpoints still respond after your router registration
- [ ] Confirm response bodies validate against the shared `AnalysisResult` schema in all cases, including error/unsupported paths

---

## 11. Coordination Notes

- Confirm with Person 3 the exact function signature/import path for the shared AI analyzer before wiring calls (avoid guessing module paths).
- If the shared schema doesn't yet support an "Unsupported" prediction/Unknown risk level, raise that with the team rather than inventing a new top-level field unilaterally.
- Keep commits scoped to `routers/audio.py`, `routers/video.py`, `utils/media_validation.py`, and the router-registration lines in `main.py`.
