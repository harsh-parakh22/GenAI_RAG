import sys
from services.ingest import load_pdf
from services.rag import build_index, retrieve, build_prompt
from services.llm import call_llm

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py AEL_Earnings_Presentation_Q2-FY26.pdf")
        sys.exit(1)

    pdf_path = sys.argv[1]

    print("Loading PDF...")
    pages = load_pdf(pdf_path)

    print(f"Loaded {len(pages)} pages")

    print("Building index...")
    index = build_index(pages)

    print("\nRAG system ready. Type 'exit' to quit.")

    chat_history = []

    while True:
        question = input("\nAsk a question: ").strip()
        if question.lower() == "exit":
            break

        retrieved = retrieve(index, question, k=5)

        print("\nRetrieved chunks:")
        for doc, score in retrieved:
            meta = doc.metadata
            print(f"- [{meta['chunk_id']}] page={meta['page']} score={score:.3f}")

        prompt = build_prompt(
            question=question,
            retrieved=retrieved,
            chat_history=chat_history
        )

        answer = call_llm(prompt)

        print("\nAnswer:\n")
        print(answer)

        chat_history.append((question, answer))

if __name__ == "__main__":
    main()
