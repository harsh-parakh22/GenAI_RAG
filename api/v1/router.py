import os
import tempfile

from fastapi import APIRouter, UploadFile, File, HTTPException

from services.ingest import load_pdf
from services.rag import build_index, retrieve, build_prompt
from services.llm import call_llm
from core.state import rag_state
from api.v1.schemas import (
    AskRequest, AskResponse, RetrievedChunk,
    UploadResponse, StatusResponse, ClearResponse,
)

router = APIRouter(prefix="/api/v1", tags=["v1"])


@router.post("/upload", response_model=UploadResponse, summary="Upload and index a PDF")
async def upload_pdf(file: UploadFile = File(...)):
    # UploadFile.filename is str | None
    filename: str = file.filename or "uploaded.pdf"

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported (.pdf)")

    contents = await file.read()

    # 5 MB hard limit — larger files cause Gemini embedding connection resets
    if len(contents) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File too large. Maximum supported size is 5 MB.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(contents)
        tmp_path = tmp.name

    try:
        pages = load_pdf(tmp_path)
    finally:
        os.unlink(tmp_path)

    if not pages:
        raise HTTPException(status_code=422, detail="PDF has no extractable text")

    index = build_index(pages)
    chunk_count = index.index.ntotal

    rag_state.index = index
    rag_state.pages_loaded = len(pages)
    rag_state.chunk_count = chunk_count
    rag_state.filename = filename
    rag_state.is_indexed = True

    return UploadResponse(
        status="success",
        message="PDF loaded and indexed successfully",
        filename=filename,
        pages_loaded=len(pages),
        chunk_count=chunk_count,
    )


@router.post("/ask", response_model=AskResponse, summary="Ask a question about the loaded PDF")
def ask_question(body: AskRequest):
    if not rag_state.is_indexed:
        raise HTTPException(
            status_code=400,
            detail="No PDF indexed yet. POST to /api/v1/upload first."
        )

    assert rag_state.index is not None

    if not body.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    retrieved = retrieve(rag_state.index, body.question, k=5)

    prompt = build_prompt(
        question=body.question,
        retrieved=retrieved,
        chat_history=body.chat_history,
        total_pages=rag_state.pages_loaded,
    )

    try:
        answer = call_llm(prompt)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM call failed: {str(e)}")

    updated_history = list(body.chat_history) + [(body.question, answer)]

    chunks = [
        RetrievedChunk(
            chunk_id=doc.metadata["chunk_id"],
            page=doc.metadata["page"],
            score=round(float(score), 4),
            text=doc.page_content,
        )
        for doc, score in retrieved
    ]

    return AskResponse(
        answer=answer,
        retrieved_chunks=chunks,
        chat_history=updated_history,
    )


@router.get("/status", response_model=StatusResponse, summary="Check index status")
def get_status():
    return StatusResponse(
        index_loaded=rag_state.is_indexed,
        filename=rag_state.filename,
        pages_indexed=rag_state.pages_loaded,
        chunks_indexed=rag_state.chunk_count,
    )


@router.post("/clear", response_model=ClearResponse, summary="Clear the loaded index")
def clear_index():
    rag_state.reset()
    return ClearResponse(status="success", message="Index cleared. Ready for a new PDF.")
