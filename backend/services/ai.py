import hashlib
import json
import re
from typing import Dict, List

from django.conf import settings

from books.models import AIResponseCache

try:
    from openai import OpenAI
except Exception:  # pragma: no cover - optional dependency failure
    OpenAI = None


def _make_cache_key(task_type: str, payload: str) -> str:
    return hashlib.sha256(f"{task_type}:{payload}".encode("utf-8")).hexdigest()


def _first_sentences(text: str, count: int = 2) -> str:
    sentences = re.split(r"(?<=[.!?])\s+", (text or "").strip())
    picked = [sentence.strip() for sentence in sentences if sentence.strip()][:count]
    return " ".join(picked)[:500] if picked else ""


def _guess_genre(text: str) -> str:
    lowered = (text or "").lower()
    keywords = {
        "Fantasy": ["magic", "dragon", "kingdom", "quest", "sorcerer"],
        "Science Fiction": ["space", "future", "robot", "alien", "technology", "galaxy"],
        "Mystery": ["murder", "detective", "investigation", "crime", "clue"],
        "Romance": ["love", "romance", "heart", "relationship"],
        "Thriller": ["danger", "suspense", "conspiracy", "survival"],
        "Historical Fiction": ["war", "empire", "century", "historical", "victorian"],
        "Non-fiction": ["guide", "history", "biography", "memoir", "research"],
        "Young Adult": ["school", "teen", "coming of age", "friendship"],
    }
    best_label = "General Fiction"
    best_score = 0
    for label, terms in keywords.items():
        score = sum(term in lowered for term in terms)
        if score > best_score:
            best_label = label
            best_score = score
    return best_label


def _guess_sentiment(text: str) -> str:
    lowered = (text or "").lower()
    positive = sum(word in lowered for word in ["beautiful", "uplifting", "warm", "hopeful", "funny", "inspiring"])
    negative = sum(word in lowered for word in ["dark", "grim", "violent", "sad", "tragic", "haunting"])
    if positive > negative:
        return "Positive / hopeful"
    if negative > positive:
        return "Dark / intense"
    return "Balanced / neutral"


class LMStudioAIService:
    def __init__(self) -> None:
        self._client = None

    def _get_client(self):
        if self._client is None and OpenAI is not None:
            self._client = OpenAI(
                base_url=settings.LMSTUDIO_BASE_URL,
                api_key=settings.LMSTUDIO_API_KEY,
            )
        return self._client

    def _chat_json(self, task_type: str, system_prompt: str, user_prompt: str, fallback: Dict) -> Dict:
        payload = f"{system_prompt}\n{user_prompt}"
        cache_key = _make_cache_key(task_type, payload)
        cached = AIResponseCache.objects.filter(cache_key=cache_key).first()
        if cached and cached.response_json:
            return cached.response_json

        if OpenAI is not None:
            try:
                client = self._get_client()
                
                system_with_instructions = (
                    f"{system_prompt}\n"
                    "IMPORTANT: You must return ONLY valid, parsable JSON and nothing else. "
                    "Do not wrap your response in markdown backticks."
                )
                
                response = client.chat.completions.create(
                    model=settings.LMSTUDIO_CHAT_MODEL,
                    temperature=0.2,
                    messages=[
                        {"role": "system", "content": system_with_instructions},
                        {"role": "user", "content": user_prompt},
                    ],
                )
                content = response.choices[0].message.content or "{}"
                
                # Gracefully handle markdown code block outputs if the model still does it
                match = re.search(r"```(?:json)?(.*?)```", content, re.DOTALL | re.IGNORECASE)
                if match:
                    content = match.group(1).strip()
                    
                parsed = json.loads(content)
                
                # Merge fallback keys to ensure all required fields are present
                final_result = fallback.copy()
                for k, v in parsed.items():
                    if v:  # Only override if the value is truthy (not empty)
                        final_result[k] = v
                        
                AIResponseCache.objects.update_or_create(
                    cache_key=cache_key,
                    defaults={
                        "task_type": task_type,
                        "model_name": settings.LMSTUDIO_CHAT_MODEL,
                        "response_json": final_result,
                        "response_text": content,
                    },
                )
                return final_result
            except Exception:
                pass

        return fallback

    def generate_insights(self, book) -> Dict:
        context = "\n".join(
            [
                f"Title: {book.title}",
                f"Author: {book.author}",
                f"Description: {book.description}",
                f"Reviews: {book.reviews_text}",
                f"Metadata: {json.dumps(book.metadata or {})}",
            ]
        )
        fallback = {
            "summary": _first_sentences(book.description or book.reviews_text, count=2)
            or f"{book.title} is a book by {book.author}.",
            "genre": _guess_genre(f"{book.description} {book.reviews_text}"),
            "recommendation_blurb": f"If you enjoy {_guess_genre(book.description)} stories with clear thematic hooks, {book.title} should feel familiar.",
            "sentiment": _guess_sentiment(f"{book.description} {book.reviews_text}"),
        }
        return self._chat_json(
            task_type="book-insights",
            system_prompt=(
                "You are a book intelligence assistant. Return compact JSON with keys "
                "summary, genre, recommendation_blurb, sentiment."
            ),
            user_prompt=(
                "Analyze the following book data and produce short, recruiter-friendly insights.\n"
                f"{context}"
            ),
            fallback=fallback,
        )

    def answer_question(self, question: str, context_blocks: List[str], sources: List[Dict]) -> str:
        if not sources:
            return (
                "I could not find relevant book chunks for that question yet. "
                "Try ingesting more detailed descriptions or asking a narrower question."
            )

        serialized_sources = json.dumps(sources, ensure_ascii=True)
        fallback_lines = [
            "I answered this from the top retrieved passages because the LM Studio model was unavailable.",
            "",
        ]
        for index, source in enumerate(sources[:2], start=1):
            fallback_lines.append(
                f"[{index}] {source['title']} (chunk {source['chunk_index']}): {source['excerpt']}"
            )
        fallback = {"answer": "\n".join(fallback_lines).strip()}
        result = self._chat_json(
            task_type="rag-answer",
            system_prompt=(
                "You answer questions about books using only the supplied context. "
                "Return JSON with a single key 'answer'. Include inline source markers like [1] and [2]. "
                "If context is insufficient, say so briefly."
            ),
            user_prompt=(
                f"Question: {question}\n\n"
                f"Context blocks:\n{chr(10).join(context_blocks)}\n\n"
                f"Source catalog:\n{serialized_sources}"
            ),
            fallback=fallback,
        )
        return result.get("answer", fallback["answer"])
