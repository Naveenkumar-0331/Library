from rest_framework import serializers

from .models import Book, BookChunk, QAHistory


class BookListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "author",
            "rating",
            "review_count",
            "price",
            "description",
            "book_url",
            "summary",
            "genre",
            "sentiment",
            "source_site",
            "processed_at",
        ]


class BookChunkSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookChunk
        fields = ["id", "chunk_index", "content", "metadata"]


class BookDetailSerializer(serializers.ModelSerializer):
    chunks = BookChunkSerializer(many=True, read_only=True)

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "author",
            "rating",
            "review_count",
            "price",
            "description",
            "reviews_text",
            "book_url",
            "source_site",
            "summary",
            "genre",
            "recommendation_blurb",
            "sentiment",
            "metadata",
            "processed_at",
            "created_at",
            "updated_at",
            "chunks",
        ]


class RelatedBookSerializer(serializers.ModelSerializer):
    similarity = serializers.FloatField()

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "author",
            "rating",
            "review_count",
            "summary",
            "genre",
            "book_url",
            "similarity",
        ]


class BookUploadItemSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    author = serializers.CharField(max_length=255, required=False, allow_blank=True)
    rating = serializers.FloatField(required=False)
    review_count = serializers.IntegerField(required=False)
    price = serializers.CharField(max_length=64, required=False, allow_blank=True)
    description = serializers.CharField(required=False, allow_blank=True)
    reviews_text = serializers.CharField(required=False, allow_blank=True)
    book_url = serializers.URLField()
    source_site = serializers.CharField(max_length=128, required=False, allow_blank=True)
    metadata = serializers.JSONField(required=False)


class BookUploadSerializer(serializers.Serializer):
    books = BookUploadItemSerializer(many=True, required=False)
    title = serializers.CharField(max_length=255, required=False)
    author = serializers.CharField(max_length=255, required=False, allow_blank=True)
    rating = serializers.FloatField(required=False)
    review_count = serializers.IntegerField(required=False)
    price = serializers.CharField(max_length=64, required=False, allow_blank=True)
    description = serializers.CharField(required=False, allow_blank=True)
    reviews_text = serializers.CharField(required=False, allow_blank=True)
    book_url = serializers.URLField(required=False)
    source_site = serializers.CharField(max_length=128, required=False, allow_blank=True)
    metadata = serializers.JSONField(required=False)
    reprocess = serializers.BooleanField(required=False, default=False)

    def validate(self, attrs):
        if not attrs.get("books") and not attrs.get("title"):
            raise serializers.ValidationError("Send either a books array or a single book payload.")
        return attrs


class ScrapeBooksSerializer(serializers.Serializer):
    start_url = serializers.URLField(required=False, default="https://books.toscrape.com/catalogue/page-1.html")
    pages = serializers.IntegerField(required=False, min_value=1, max_value=20, default=2)
    limit = serializers.IntegerField(required=False, min_value=1, max_value=100, default=10)
    headless = serializers.BooleanField(required=False, default=True)


class AskQuestionSerializer(serializers.Serializer):
    question = serializers.CharField()
    book_id = serializers.IntegerField(required=False)
    top_k = serializers.IntegerField(required=False, min_value=1, max_value=8, default=4)


class QAHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = QAHistory
        fields = ["id", "book", "question", "answer", "sources", "created_at"]
