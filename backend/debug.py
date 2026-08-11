import os
import httpx
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def main():
    api_key = os.getenv("AI_API_KEY")
    model = os.getenv("AI_MODEL")
    
    if not api_key or api_key == "dummy":
        print("Real API key not found in .env. Please provide a real key for testing.")
        return

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json"
    }
    
    # Exact payload from ai_analyzer.py for text
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": "You are a media authenticity analyzer..."},
                    {"text": "A valid text sample."}
                ]
            }
        ]
    }
    
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, headers=headers, json=payload)
        print(f"Status: {resp.status_code}")
        print(f"Response Body: {resp.text}")

if __name__ == "__main__":
    asyncio.run(main())
