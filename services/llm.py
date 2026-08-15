import time
import requests

from core.config import GEMINI_API_KEY, LLM_MODEL

_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

_RETRYABLE = {429, 503}
_MAX_RETRIES = 3


def call_llm(prompt: str) -> str:
    url = f"{_BASE}/{LLM_MODEL}:generateContent?key={GEMINI_API_KEY}"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2},
    }

    for attempt in range(_MAX_RETRIES):
        r = requests.post(url, json=payload, timeout=90)
        if r.ok:
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        if r.status_code not in _RETRYABLE or attempt == _MAX_RETRIES - 1:
            raise RuntimeError(f"LLM API error {r.status_code}: {r.text}")
        # Exponential backoff: 2s, 4s, 8s
        time.sleep(2 ** (attempt + 1))

    raise RuntimeError("LLM call failed after retries")
