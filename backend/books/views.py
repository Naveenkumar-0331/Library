from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from services.rag import BookProcessingService
from services.scraper import SeleniumBookScraper

from .models import Book
from .serializers import (
    AskQuestionSerializer,
    BookDetailSerializer,
    BookListSerializer,
    BookUploadSerializer,
    ScrapeBooksSerializer,
)


class BookViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Book.objects.all()

    def get_serializer_class(self):
        if self.action == "retrieve":
            return BookDetailSerializer
        return BookListSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("q")
        genre = self.request.query_params.get("genre")
        if search:
            queryset = queryset.filter(Q(title__icontains=search) | Q(author__icontains=search))
        if genre:
            queryset = queryset.filter(genre__iexact=genre)
        return queryset

    @action(detail=True, methods=["get"])
    def related(self, request, pk=None):
        book = self.get_object()
        service = BookProcessingService()
        related = service.recommend_related(book, limit=4)
        payload = []
        for item in related:
            serialized = BookListSerializer(item["book"]).data
            serialized["similarity"] = item["similarity"]
            payload.append(serialized)
        return Response(payload)


class UploadBooksAPIView(APIView):
    def post(self, request):
        payload = {"books": request.data} if isinstance(request.data, list) else request.data
        serializer = BookUploadSerializer(data=payload)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data
        if validated.get("books"):
            payloads = validated["books"]
        else:
            payloads = [
                {
                    key: value
                    for key, value in validated.items()
                    if key not in {"books", "reprocess"}
                }
            ]
        service = BookProcessingService()
        books = service.ingest_books(payloads, reprocess=validated.get("reprocess", False))
        return Response(
            {
                "count": len(books),
                "books": BookDetailSerializer(books, many=True).data,
            },
            status=status.HTTP_201_CREATED,
        )


class ScrapeBooksAPIView(APIView):
    def post(self, request):
        serializer = ScrapeBooksSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        scraper = SeleniumBookScraper()
        scraped = scraper.scrape_books(**serializer.validated_data)
        service = BookProcessingService()
        books = service.ingest_books(scraped, reprocess=True)
        return Response(
            {
                "scraped_count": len(scraped),
                "stored_count": len(books),
                "books": BookListSerializer(books, many=True).data,
            },
            status=status.HTTP_201_CREATED,
        )


class AskQuestionAPIView(APIView):
    def post(self, request):
        serializer = AskQuestionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = BookProcessingService().answer_question(**serializer.validated_data)
        return Response(result, status=status.HTTP_200_OK)
