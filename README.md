# PDF RAG Conversational Agent

A context-aware conversational AI that answers questions strictly grounded in uploaded PDF documents. Built with a FastAPI backend, FAISS vector search, and Gemini API — served via a versioned REST API with a real-time web UI.

---

## Features

- Upload any PDF and index it in seconds
- Ask multi-turn questions in a chat interface
- Answers grounded strictly in the document — explicit refusal when information isn't present
- Versioned REST API (`/api/v1/`) for programmatic access
- No hallucination by design

**Note on Limits**: 
- **File Size**: Maximum supported PDF upload size is 5 MB.
- **Rate Limits**: The app uses the Gemini Free Tier API which limits embedding requests (100 per minute). Large PDFs may take longer to index as the system automatically pauses and retries when rate-limited.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| Vector Search | FAISS (via LangChain) |
| Embeddings | Gemini REST API (`gemini-embedding-001`) |
| LLM | Gemini REST API (`gemini-flash-latest`) |
| PDF Parsing | PyPDF |
| Frontend | Vanilla HTML / CSS / JS |

## Project Structure

```
├── core/
│   ├── config.py       # env vars and model config
│   └── state.py        # in-memory index state
├── services/
│   ├── ingest.py       # PDF text extraction
│   ├── embeddings.py   # Gemini embedding client
│   ├── rag.py          # chunking, indexing, retrieval, prompting
│   └── llm.py          # Gemini LLM client
├── api/v1/
│   ├── router.py       # REST endpoints
│   └── schemas.py      # Pydantic request/response models
├── static/
│   └── index.html      # web UI
├── app.py              # FastAPI entry point
├── main.py             # CLI entry point
└── requirements.txt
```

## Setup

**1. Clone and install dependencies**

```bash
git clone https://github.com/harsh-parakh22/GenAI_RAG.git
cd GenAI_RAG
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac / Linux
pip install -r requirements.txt
```

**2. Set your Gemini API key**

```bash
cp .env.example .env
# then edit .env and add your key
```

```
GEMINI_API_KEY=your_api_key_here
```

Get a key at [Google AI Studio](https://aistudio.google.com/apikey).

## Running

**Web UI (recommended)**

```bash
uvicorn app:app --reload --port 8000
```

Then open [http://localhost:8000](http://localhost:8000) in your browser.

**CLI**

```bash
python main.py path/to/document.pdf
```

## API Reference

Base URL: `http://localhost:8000/api/v1`

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/upload` | Upload and index a PDF |
| `POST` | `/ask` | Ask a question about the loaded PDF |
| `GET` | `/status` | Check if a PDF is indexed |
| `POST` | `/clear` | Clear the current index |

Interactive docs available at [http://localhost:8000/docs](http://localhost:8000/docs).

### POST /upload

```bash
curl -X POST -F "file=@document.pdf" http://localhost:8000/api/v1/upload
```

### POST /ask

```bash
curl -X POST http://localhost:8000/api/v1/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the key findings?", "chat_history": []}'
```
