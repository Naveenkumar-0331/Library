from rest_framework.routers import DefaultRouter
from django.urls import path

from .views import AskQuestionAPIView, BookViewSet, ScrapeBooksAPIView, UploadBooksAPIView

router = DefaultRouter()
router.register("", BookViewSet, basename="books")

urlpatterns = [
    path("upload/", UploadBooksAPIView.as_view(), name="book-upload"),
    path("scrape/", ScrapeBooksAPIView.as_view(), name="book-scrape"),
    path("ask/", AskQuestionAPIView.as_view(), name="book-ask"),
] + router.urls
