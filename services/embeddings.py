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
        payload = {
            "requests": [
                {
                    "model": f"models/{self.model}",
                    "content": {"parts": [{"text": t}]},
                    "taskType": "RETRIEVAL_DOCUMENT",
                }
                for t in texts
            ]
        }
        r = requests.post(url, json=payload, timeout=120)
        if not r.ok:
            raise RuntimeError(f"Embedding API error {r.status_code}: {r.text}")
        return [emb["values"] for emb in r.json()["embeddings"]]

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
