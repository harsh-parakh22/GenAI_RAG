from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

from core.config import CHUNK_SIZE, CHUNK_OVERLAP, TOP_K_RETRIEVAL
from services.embeddings import GeminiEmbeddings


def build_index(pages: list[dict]) -> FAISS:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )

    texts: list[str] = []
    metadatas: list[dict] = []

    for page in pages:
        chunks = splitter.split_text(page["text"])
        for i, chunk in enumerate(chunks):
            texts.append(chunk)
            metadatas.append({
                "page": page["page"],
                "chunk_id": f"p{page['page']}:c{i}",
            })

    return FAISS.from_texts(
        texts=texts,
        embedding=GeminiEmbeddings(),
        metadatas=metadatas,
    )


def retrieve(index: FAISS, question: str, k: int = TOP_K_RETRIEVAL) -> list:
    return index.similarity_search_with_score(question, k=k)


def build_prompt(question: str, retrieved: list, chat_history: list | None = None, total_pages: int = 0) -> str:
    context_blocks = []
    for doc, score in retrieved:
        meta = doc.metadata
        context_blocks.append(
            f"[{meta['chunk_id']}] (page {meta['page']}):\n{doc.page_content}"
        )
    context = "\n\n".join(context_blocks)

    history_text = ""
    if chat_history:
        history_lines = []
        for q, a in chat_history[-2:]:
            history_lines.append(f"User: {q}\nAssistant: {a}")
        history_text = "\n\nPrevious conversation:\n" + "\n".join(history_lines)

    # Inject doc-level facts that RAG can't retrieve via similarity search
    doc_facts = f"Document facts: This PDF has {total_pages} page(s).\n" if total_pages else ""

    return f"""
You are a document-grounded assistant.

Answer the question using ONLY the context below.
If the answer is not present, say exactly:
"Not found in the document."

Be concise and direct. Do not add extra commentary.

{doc_facts}{history_text}

Context:
{context}

Question:
{question}
"""
