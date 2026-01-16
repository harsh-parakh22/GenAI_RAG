from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings


def build_index(pages):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    texts = []
    metadatas = []

    for page in pages:
        chunks = splitter.split_text(page["text"])
        for i, chunk in enumerate(chunks):
            texts.append(chunk)
            metadatas.append({
                "page": page["page"],
                "chunk_id": f"p{page['page']}:c{i}"
            })

    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001"
    )

    vectorstore = FAISS.from_texts(
        texts=texts,
        embedding=embeddings,
        metadatas=metadatas
    )

    return vectorstore


def retrieve(index, question, k=5):
    """
    Returns list of (Document, score)
    """
    return index.similarity_search_with_score(question, k=k)


def build_prompt(question, retrieved, chat_history=None):
    """
    Builds a grounded prompt with citations.
    """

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

    return f"""
You are a document-grounded assistant.

Answer the question using ONLY the context below.
If the answer is not present, say exactly:
"Not found in the document."

{history_text}

Context:
{context}

Question:
{question}

Return:
- A short answer
- Citations like [pX] or [pX:cY]
"""
