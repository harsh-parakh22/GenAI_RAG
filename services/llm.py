import requests

from core.config import GEMINI_API_KEY, LLM_MODEL

_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


def call_llm(prompt: str) -> str:
    url = f"{_BASE}/{LLM_MODEL}:generateContent?key={GEMINI_API_KEY}"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2},
    }
    r = requests.post(url, json=payload, timeout=60)
    if not r.ok:
        raise RuntimeError(f"LLM API error {r.status_code}: {r.text}")
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]
