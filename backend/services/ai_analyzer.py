import os
import json
import httpx
from fastapi import HTTPException
from models.response import AnalysisResponse

# Module-level HTTP client singleton for reuse
_client = httpx.AsyncClient(timeout=30.0)

BASE_PROMPT = """You are a media authenticity analyzer.

Analyze the provided content for signs of misinformation,
manipulation, AI generation, editing, or suspicious characteristics.

Assess the content carefully and probabilistically.

Return ONLY valid JSON containing:

prediction
confidence_score
risk_level
reasons
summary

Prediction must be one of:

Real
Suspicious
Manipulated

Risk level must be one of:

Low
Medium
High

confidence_score must be an integer from 0 to 100.

Do not claim certainty.

Clearly communicate that the result is an AI-based assessment."""

TEXT_GUIDANCE = """
Consider: sensational language, unverifiable claims, internal contradictions, unsupported claims, known misinformation patterns."""

IMAGE_GUIDANCE = """
Consider: lighting inconsistencies, shadow inconsistencies, anatomy inconsistencies, background artifacts, compression/editing artifacts, unnatural textures, repeated patterns, impossible geometry, possible AI-generation signatures."""

def get_modality_guidance(modality: str) -> str:
    if modality == "text":
        return TEXT_GUIDANCE
    elif modality == "image":
        return IMAGE_GUIDANCE
    return ""

def _parse_ai_json(text: str) -> dict:
    text = text.strip()
    # Strip markdown fences if present
    if text.startswith("```json"):
        text = text[len("```json"):]
    elif text.startswith("```"):
        text = text[len("```"):]
    
    if text.endswith("```"):
        text = text[:-3]
        
    return json.loads(text.strip())

async def _call_gemini_api(contents: list, retry: bool = False) -> str:
    api_key = os.getenv("AI_API_KEY")
    model = os.getenv("AI_MODEL")
    
    if not api_key or not model:
        raise HTTPException(status_code=500, detail="Server configuration error")
        
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json"
    }
    
    payload = {
        "contents": contents
    }
    
    try:
        response = await _client.post(url, headers=headers, json=payload)
        
        # --- TEMPORARY DEBUGGING ---
        if response.status_code >= 400:
            try:
                err_body = response.json().get("error", {})
                print(f"\nDEBUG - HTTP Status Code: {response.status_code}")
                print(f"DEBUG - Gemini error.status: {err_body.get('status')}")
                print(f"DEBUG - Gemini error.message: {err_body.get('message')}\n")
            except Exception:
                pass
        # ---------------------------
        
        response.raise_for_status()
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        # We don't expose the raw error to the client, but log it server-side?
        # (Logging is handled by FastAPI/uvicorn typically, but we should raise 502)
        raise HTTPException(status_code=502, detail="AI provider failure or timeout")

async def analyze_with_ai(content, modality: str) -> AnalysisResponse:
    prompt = BASE_PROMPT + get_modality_guidance(modality)
    
    # Construct Gemini contents payload
    if modality == "text":
        contents = [{"role": "user", "parts": [{"text": f"{prompt}\n\n{content}"}]}]
    elif modality == "image":
        import base64
        import io
        from PIL import Image
        
        # Determine actual mime type
        try:
            img = Image.open(io.BytesIO(content))
            img_format = img.format.lower()
            if img_format == "jpeg":
                mime_type = "image/jpeg"
            elif img_format == "png":
                mime_type = "image/png"
            elif img_format == "webp":
                mime_type = "image/webp"
            else:
                mime_type = f"image/{img_format}"
        except Exception:
            mime_type = "image/jpeg"
            
        b64_data = base64.b64encode(content).decode("utf-8")
        contents = [{"role": "user", "parts": [
            {"text": prompt}, 
            {"inlineData": {"mimeType": mime_type, "data": b64_data}}
        ]}]
    else:
        contents = [{"role": "user", "parts": [{"text": prompt}]}]
        
    raw_text = ""
    try:
        raw_text = await _call_gemini_api(contents)
        parsed_json = _parse_ai_json(raw_text)
    except (json.JSONDecodeError, KeyError, IndexError):
        # Retry once with stricter instruction
        strict_prompt = prompt + "\n\nReturn ONLY valid JSON. Do not include markdown, explanation, or prose."
        if modality == "text":
            contents[0]["parts"][0]["text"] = f"{strict_prompt}\n\n{content}"
        elif modality == "image":
            contents[0]["parts"][0]["text"] = strict_prompt
        else:
            contents[0]["parts"][0]["text"] = strict_prompt
            
        try:
            raw_text = await _call_gemini_api(contents, retry=True)
            parsed_json = _parse_ai_json(raw_text)
        except Exception:
            # Fallback
            return AnalysisResponse(
                modality=modality,
                prediction="Suspicious",
                confidence_score=50,
                risk_level="Medium",
                reasons=["AI response could not be fully validated."],
                summary="The analysis encountered an error parsing the AI response."
            )
            
    # Validate and clean up
    try:
        # Clamp confidence
        conf = int(parsed_json.get("confidence_score", 50))
        conf = max(0, min(100, conf))
        parsed_json["confidence_score"] = conf
        parsed_json["modality"] = modality
        
        return AnalysisResponse(**parsed_json)
    except Exception:
        # Fallback on validation failure
        return AnalysisResponse(
            modality=modality,
            prediction="Suspicious",
            confidence_score=50,
            risk_level="Medium",
            reasons=["AI response could not be fully validated."],
            summary="The analysis encountered an error validating the AI response schema."
        )
