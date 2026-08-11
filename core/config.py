import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

EMBEDDING_MODEL: str = "gemini-embedding-001"
LLM_MODEL: str = "gemini-flash-latest"

# RAG tuning
CHUNK_SIZE: int = 800
CHUNK_OVERLAP: int = 150
TOP_K_RETRIEVAL: int = 5
