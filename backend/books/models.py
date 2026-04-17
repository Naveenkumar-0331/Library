from django.db import models


class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255, blank=True, default="Unknown Author")
    rating = models.FloatField(blank=True, null=True)
    review_count = models.PositiveIntegerField(blank=True, null=True)
    price = models.CharField(max_length=64, blank=True)
    description = models.TextField(blank=True)
    reviews_text = models.TextField(blank=True)
    book_url = models.URLField(unique=True)
    source_site = models.CharField(max_length=128, blank=True, default="manual")
    summary = models.TextField(blank=True)
    genre = models.CharField(max_length=128, blank=True)
    recommendation_blurb = models.TextField(blank=True)
    sentiment = models.CharField(max_length=128, blank=True)
    content_hash = models.CharField(max_length=64, blank=True)
    search_embedding = models.JSONField(default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    processed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-updated_at", "-created_at")

    def __str__(self) -> str:
        return f"{self.title} by {self.author}"


class BookChunk(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="chunks")
    chunk_index = models.PositiveIntegerField()
    content = models.TextField()
    content_hash = models.CharField(max_length=64)
    embedding = models.JSONField(default=list, blank=True)
    vector_id = models.CharField(max_length=128, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("book_id", "chunk_index")
        unique_together = ("book", "chunk_index")

    def __str__(self) -> str:
        return f"{self.book.title} #{self.chunk_index}"


class QAHistory(models.Model):
    book = models.ForeignKey(Book, on_delete=models.SET_NULL, related_name="qa_history", blank=True, null=True)
    question = models.TextField()
    answer = models.TextField()
    sources = models.JSONField(default=list, blank=True)
    answer_hash = models.CharField(max_length=64, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)


class AIResponseCache(models.Model):
    task_type = models.CharField(max_length=64)
    cache_key = models.CharField(max_length=128, unique=True)
    model_name = models.CharField(max_length=255, blank=True)
    response_text = models.TextField(blank=True)
    response_json = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-updated_at",)
