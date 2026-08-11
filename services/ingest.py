"""
services/ingest.py — PDF loading and page extraction.
"""

from pypdf import PdfReader


def load_pdf(pdf_path: str) -> list[dict]:
    """
    Extract text from each page of a PDF.

    Returns:
        List of dicts with keys: 'text' (str), 'page' (int, 1-indexed)
    """
    reader = PdfReader(pdf_path)
    pages = []

    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text and text.strip():
            pages.append({
                "text": text,
                "page": i + 1,
            })

    return pages
