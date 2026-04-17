import hashlib
import math
from typing import Iterable, List

import numpy as np
from django.conf import settings

try:
    from openai import OpenAI
except Exception:  # pragma: no cover - optional dependency failure
    OpenAI = None

try:
    from sentence_transformers import SentenceTransformer
except Exception:  # pragma: no cover - optional dependency failure
    SentenceTransformer = None


def _normalize_rows(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return matrix / norms


class EmbeddingService:
    def __init__(self) -> None:
        self._sentence_model = None
        self._lmstudio_client = None
        self._last_backend = None

    @property
    def backend_name(self) -> str:
        if self._last_backend:
            return self._last_backend
        if settings.LMSTUDIO_EMBEDDING_MODEL and OpenAI is not None:
            return f"lmstudio:{settings.LMSTUDIO_EMBEDDING_MODEL}"
        if SentenceTransformer is not None:
            return f"sentence-transformers:{settings.SENTENCE_TRANSFORMER_MODEL}"
        return "hash-fallback"

    def _get_lmstudio_client(self):
        if self._lmstudio_client is None and OpenAI is not None:
            self._lmstudio_client = OpenAI(
                base_url=settings.LMSTUDIO_BASE_URL,
                api_key=settings.LMSTUDIO_API_KEY,
            )
        return self._lmstudio_client

    def _get_sentence_model(self):
        if self._sentence_model is None and SentenceTransformer is not None:
            self._sentence_model = SentenceTransformer(settings.SENTENCE_TRANSFORMER_MODEL)
        return self._sentence_model

    def embed_texts(self, texts: Iterable[str]) -> List[List[float]]:
        text_list = [text or "" for text in texts]
        if not text_list:
            return []

        if settings.LMSTUDIO_EMBEDDING_MODEL and OpenAI is not None:
            try:
                client = self._get_lmstudio_client()
                response = client.embeddings.create(
                    model=settings.LMSTUDIO_EMBEDDING_MODEL,
                    input=text_list,
                )
                vectors = np.array([item.embedding for item in response.data], dtype=np.float32)
                self._last_backend = f"lmstudio:{settings.LMSTUDIO_EMBEDDING_MODEL}"
                return _normalize_rows(vectors).tolist()
            except Exception:
                pass

        if SentenceTransformer is not None:
            model = self._get_sentence_model()
            vectors = model.encode(
                text_list,
                normalize_embeddings=True,
                batch_size=16,
                show_progress_bar=False,
            )
            self._last_backend = f"sentence-transformers:{settings.SENTENCE_TRANSFORMER_MODEL}"
            return np.asarray(vectors, dtype=np.float32).tolist()

        self._last_backend = "hash-fallback"
        return [self._hash_embedding(text) for text in text_list]

    def embed_query(self, text: str) -> List[float]:
        vectors = self.embed_texts([text])
        return vectors[0] if vectors else []

    def cosine_similarity(self, left: List[float], right: List[float]) -> float:
        if not left or not right:
            return 0.0
        left_vector = np.array(left, dtype=np.float32)
        right_vector = np.array(right, dtype=np.float32)
        denominator = float(np.linalg.norm(left_vector) * np.linalg.norm(right_vector))
        if denominator == 0:
            return 0.0
        return float(np.dot(left_vector, right_vector) / denominator)

    def _hash_embedding(self, text: str, dimensions: int = 256) -> List[float]:
        vector = np.zeros(dimensions, dtype=np.float32)
        for token in (text or "").lower().split():
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            for index in range(0, len(digest), 2):
                slot = digest[index] % dimensions
                vector[slot] += (digest[index + 1] / 255.0) - 0.5
        norm = math.sqrt(float(np.dot(vector, vector)))
        if norm > 0:
            vector /= norm
        return vector.tolist()
