from django.contrib import admin

from .models import AIResponseCache, Book, BookChunk, QAHistory


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "genre", "rating", "review_count", "updated_at")
    search_fields = ("title", "author", "description", "genre")
    list_filter = ("genre", "source_site")


@admin.register(BookChunk)
class BookChunkAdmin(admin.ModelAdmin):
    list_display = ("book", "chunk_index", "created_at")
    search_fields = ("book__title", "content")


@admin.register(QAHistory)
class QAHistoryAdmin(admin.ModelAdmin):
    list_display = ("book", "question", "created_at")
    search_fields = ("question", "answer")


@admin.register(AIResponseCache)
class AIResponseCacheAdmin(admin.ModelAdmin):
    list_display = ("task_type", "cache_key", "model_name", "updated_at")
    search_fields = ("cache_key", "task_type", "model_name")
