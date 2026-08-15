import time
import requests
from typing import List
from langchain_core.embeddings import Embeddings

from core.config import GEMINI_API_KEY, EMBEDDING_MODEL

# Using REST directly because both google-generativeai and google-genai SDKs
# route embedding calls through v1beta gRPC which fails with newer package versions.
_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiEmbeddings(Embeddings):

    def __init__(self, model: str = EMBEDDING_MODEL):
        self.model = model
        self.api_key = GEMINI_API_KEY

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        url = f"{_BASE}/{self.model}:batchEmbedContents?key={self.api_key}"
        all_embeddings: List[List[float]] = []

        # Free tier: 100 embed requests/min. Small batches + retry-on-429 keeps us within quota.
        batch_size = 20
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            payload = {
                "requests": [
                    {
                        "model": f"models/{self.model}",
                        "content": {"parts": [{"text": t}]},
                        "taskType": "RETRIEVAL_DOCUMENT",
                    }
                    for t in batch
                ]
            }

            for attempt in range(5):
                try:
                    r = requests.post(url, json=payload, timeout=120)
                except requests.exceptions.ConnectionError:
                    if attempt == 4:
                        raise
                    time.sleep(2 ** attempt)
                    continue

                if r.ok:
                    break

                if r.status_code == 429:
                    # Parse the suggested retry delay from the API response
                    retry_after = 20  # default fallback
                    try:
                        details = r.json().get("error", {}).get("details", [])
                        for d in details:
                            if d.get("@type", "").endswith("RetryInfo"):
                                delay_str = d.get("retryDelay", "20s")
                                retry_after = int(delay_str.rstrip("s")) + 2
                                break
                    except Exception:
                        pass
                    print(f"Rate limited. Waiting {retry_after}s before retry...")
                    time.sleep(retry_after)
                    continue

                raise RuntimeError(f"Embedding API error {r.status_code}: {r.text}")
            else:
                raise RuntimeError("Embedding failed after 5 retries (rate limit)")

            all_embeddings.extend(emb["values"] for emb in r.json()["embeddings"])

        return all_embeddings

    def embed_query(self, text: str) -> List[float]:
        url = f"{_BASE}/{self.model}:embedContent?key={self.api_key}"
        payload = {
            "model": f"models/{self.model}",
            "content": {"parts": [{"text": text}]},
            "taskType": "RETRIEVAL_QUERY",
        }
        r = requests.post(url, json=payload, timeout=30)
        if not r.ok:
            raise RuntimeError(f"Embedding API error {r.status_code}: {r.text}")
        return r.json()["embedding"]["values"]
