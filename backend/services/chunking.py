import re
from typing import List


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())


def sentence_chunks(text: str) -> List[str]:
    cleaned = normalize_text(text)
    if not cleaned:
        return []
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    return [part.strip() for part in parts if part.strip()]


def chunk_text(text: str, max_chars: int = 850, overlap: int = 140) -> List[dict]:
    sentences = sentence_chunks(text)
    if not sentences:
        return []

    chunks: List[dict] = []
    current = ""
    start_index = 0

    for sentence in sentences:
        candidate = f"{current} {sentence}".strip()
        if current and len(candidate) > max_chars:
            chunks.append(
                {
                    "content": current.strip(),
                    "start_char": start_index,
                    "end_char": start_index + len(current.strip()),
                }
            )
            overlap_text = current[-overlap:] if overlap > 0 else ""
            start_index = max(start_index + len(current.strip()) - len(overlap_text), 0)
            current = f"{overlap_text} {sentence}".strip()
        else:
            current = candidate

    if current:
        chunks.append(
            {
                "content": current.strip(),
                "start_char": start_index,
                "end_char": start_index + len(current.strip()),
            }
        )

    return chunks


def build_book_document(book) -> str:
    metadata_pairs = []
    for key, value in (book.metadata or {}).items():
        if value not in (None, "", [], {}):
            metadata_pairs.append(f"{key}: {value}")

    parts = [
        f"Title: {book.title}",
        f"Author: {book.author}",
        f"Rating: {book.rating}" if book.rating is not None else "",
        f"Review count: {book.review_count}" if book.review_count is not None else "",
        f"Price: {book.price}" if book.price else "",
        f"Description: {book.description}" if book.description else "",
        f"Reviews: {book.reviews_text}" if book.reviews_text else "",
        f"Metadata: {' | '.join(metadata_pairs)}" if metadata_pairs else "",
    ]
    return "\n".join(part for part in parts if part)
