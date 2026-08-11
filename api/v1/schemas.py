from pydantic import BaseModel, Field
from typing import List, Tuple


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1)
    chat_history: List[Tuple[str, str]] = Field(default=[])


class RetrievedChunk(BaseModel):
    chunk_id: str
    page: int
    score: float
    text: str


class AskResponse(BaseModel):
    answer: str
    retrieved_chunks: List[RetrievedChunk]
    chat_history: List[Tuple[str, str]]


class UploadResponse(BaseModel):
    status: str
    message: str
    filename: str
    pages_loaded: int
    chunk_count: int


class StatusResponse(BaseModel):
    index_loaded: bool
    filename: str
    pages_indexed: int
    chunks_indexed: int


class ClearResponse(BaseModel):
    status: str
    message: str


class HealthResponse(BaseModel):
    status: str
    api_version: str
