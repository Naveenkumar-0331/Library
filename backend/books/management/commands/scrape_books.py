from django.core.management.base import BaseCommand

from services.rag import BookProcessingService
from services.scraper import SeleniumBookScraper


class Command(BaseCommand):
    help = "Scrape books with Selenium and process them into the RAG pipeline."

    def add_arguments(self, parser):
        parser.add_argument("--start-url", default="https://books.toscrape.com/catalogue/page-1.html")
        parser.add_argument("--pages", type=int, default=2)
        parser.add_argument("--limit", type=int, default=10)
        parser.add_argument("--show-browser", action="store_true")

    def handle(self, *args, **options):
        scraper = SeleniumBookScraper()
        books = scraper.scrape_books(
            start_url=options["start_url"],
            pages=options["pages"],
            limit=options["limit"],
            headless=not options["show_browser"],
        )
        stored = BookProcessingService().ingest_books(books, reprocess=True)
        self.stdout.write(
            self.style.SUCCESS(f"Scraped {len(books)} books and stored {len(stored)} processed records.")
        )
