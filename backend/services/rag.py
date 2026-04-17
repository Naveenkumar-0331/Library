import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List

import numpy as np
from django.conf import settings
from django.db import transaction
from django.utils import timezone

from books.models import Book, BookChunk, QAHistory
from .ai import LMStudioAIService
from .chunking import build_book_document, chunk_text
from .embeddings import EmbeddingService

try:
    import faiss
except Exception:  # pragma: no cover - optional dependency failure
    faiss = None


class VectorStoreService:
    def __init__(self) -> None:
        self.index_path = Path(settings.VECTOR_STORE_DIR) / "books.index"
        self.metadata_path = Path(settings.VECTOR_STORE_DIR) / "books_metadata.json"

    def rebuild(self) -> None:
        chunks = [chunk for chunk in BookChunk.objects.select_related("book").all() if chunk.embedding]
        metadata: List[dict] = []
        if not chunks:
            if self.metadata_path.exists():
                self.metadata_path.unlink()
            if self.index_path.exists():
                self.index_path.unlink()
            return

        matrix = np.array([chunk.embedding for chunk in chunks], dtype=np.float32)
        if matrix.ndim != 2 or matrix.shape[0] == 0:
            return

        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        matrix = matrix / norms

        if faiss is not None:
            index = faiss.IndexFlatIP(matrix.shape[1])
            index.add(matrix)
            faiss.write_index(index, str(self.index_path))

        for row_index, chunk in enumerate(chunks):
            metadata.append(
                {
                    "row_index": row_index,
                    "chunk_id": chunk.id,
                    "book_id": chunk.book_id,
                    "chunk_index": chunk.chunk_index,
                    "title": chunk.book.title,
                    "content": chunk.content,
                }
            )

        self.metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    def search(self, query_embedding: List[float], book_id: int | None = None, top_k: int = 4) -> List[Dict]:
        query = np.array(query_embedding, dtype=np.float32)
        if query.size == 0:
            return []
        query_norm = np.linalg.norm(query)
        if query_norm != 0:
            query = query / query_norm

        queryset = BookChunk.objects.select_related("book")
        if book_id:
            queryset = queryset.filter(book_id=book_id)
        chunks = [chunk for chunk in queryset if chunk.embedding]
        if not chunks:
            return []

        matrix = np.array([chunk.embedding for chunk in chunks], dtype=np.float32)
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        matrix = matrix / norms
        scores = matrix @ query
        ranked_indices = np.argsort(scores)[::-1][:top_k]
        results = []
        for index in ranked_indices:
            chunk = chunks[int(index)]
            results.append(
                {
                    "chunk_id": chunk.id,
                    "book_id": chunk.book_id,
                    "title": chunk.book.title,
                    "chunk_index": chunk.chunk_index,
                    "content": chunk.content,
                    "score": float(scores[int(index)]),
                }
            )
        return results


class BookProcessingService:
    def __init__(self) -> None:
        self.embedding_service = EmbeddingService()
        self.ai_service = LMStudioAIService()
        self.vector_store = VectorStoreService()

    def _content_hash(self, content: str) -> str:
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    @transaction.atomic
    def process_book(self, book: Book, force: bool = False) -> Book:
        document = build_book_document(book)
        content_hash = self._content_hash(document)
        if not force and book.content_hash == content_hash and book.processed_at and book.chunks.exists():
            return book

        insights = self.ai_service.generate_insights(book)
        chunks = chunk_text(
            document,
            max_chars=settings.BOOK_CHUNK_SIZE,
            overlap=settings.BOOK_CHUNK_OVERLAP,
        )
        chunk_texts = [chunk["content"] for chunk in chunks]
        chunk_embeddings = self.embedding_service.embed_texts(chunk_texts)
        search_embedding = self.embedding_service.embed_query(
            " ".join(
                [
                    book.title,
                    book.author,
                    book.description,
                    insights.get("summary", ""),
                    insights.get("genre", ""),
                ]
            )
        )

        book.summary = insights.get("summary", "")
        book.genre = insights.get("genre", "")
        book.recommendation_blurb = insights.get("recommendation_blurb", "")
        book.sentiment = insights.get("sentiment", "")
        book.content_hash = content_hash
        book.search_embedding = search_embedding
        book.processed_at = timezone.now()
        book.save()

        book.chunks.all().delete()
        chunk_objects = []
        for index, chunk in enumerate(chunks):
            chunk_objects.append(
                BookChunk(
                    book=book,
                    chunk_index=index,
                    content=chunk["content"],
                    content_hash=self._content_hash(chunk["content"]),
                    embedding=chunk_embeddings[index] if index < len(chunk_embeddings) else [],
                    vector_id=f"book-{book.id}-chunk-{index}",
                    metadata={
                        "start_char": chunk["start_char"],
                        "end_char": chunk["end_char"],
                        "embedding_backend": self.embedding_service.backend_name,
                    },
                )
            )
        BookChunk.objects.bulk_create(chunk_objects)
        self.vector_store.rebuild()
        return book

    def ingest_books(self, payloads: List[dict], reprocess: bool = False) -> List[Book]:
        books: List[Book] = []
        for payload in payloads:
            metadata = payload.get("metadata") or {}
            defaults = {
                "title": payload["title"],
                "author": payload.get("author") or "Unknown Author",
                "rating": payload.get("rating"),
                "review_count": payload.get("review_count"),
                "price": payload.get("price", ""),
                "description": payload.get("description", ""),
                "reviews_text": payload.get("reviews_text", ""),
                "source_site": payload.get("source_site", "manual"),
                "metadata": metadata,
            }
            book, created = Book.objects.update_or_create(
                book_url=payload["book_url"],
                defaults=defaults,
            )
            books.append(self.process_book(book, force=reprocess or created))
        return books

    def recommend_related(self, book: Book, limit: int = 3) -> List[Dict]:
        others = Book.objects.exclude(id=book.id)
        results = []
        for candidate in others:
            if not candidate.search_embedding:
                continue
            score = self.embedding_service.cosine_similarity(book.search_embedding, candidate.search_embedding)
            if book.genre and candidate.genre and book.genre == candidate.genre:
                score += 0.05
            results.append({"book": candidate, "similarity": round(score, 4)})
        results.sort(key=lambda item: item["similarity"], reverse=True)
        return results[:limit]

    def answer_question(self, question: str, book_id: int | None = None, top_k: int = 4) -> Dict:
        query_embedding = self.embedding_service.embed_query(question)
        retrieved = self.vector_store.search(query_embedding, book_id=book_id, top_k=top_k)
        context_blocks = []
        sources = []
        for index, item in enumerate(retrieved, start=1):
            excerpt = item["content"][:280].strip()
            context_blocks.append(f"[{index}] {item['title']} (chunk {item['chunk_index']}): {item['content']}")
            sources.append(
                {
                    "label": f"[{index}]",
                    "book_id": item["book_id"],
                    "title": item["title"],
                    "chunk_index": item["chunk_index"],
                    "score": round(item["score"], 4),
                    "excerpt": excerpt,
                }
            )

        answer = self.ai_service.answer_question(question, context_blocks, sources)
        book = Book.objects.filter(id=book_id).first() if book_id else None
        QAHistory.objects.create(
            book=book,
            question=question,
            answer=answer,
            sources=sources,
            answer_hash=self._content_hash(f"{question}:{answer}:{json.dumps(sources)}"),
        )

        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "book_id": book_id,
            "retrieved_chunks": len(retrieved),
            "answered_at": datetime.utcnow().isoformat() + "Z",
        }
