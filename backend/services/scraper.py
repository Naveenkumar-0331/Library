import time
from typing import List
from urllib.parse import urljoin

from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By


class SeleniumBookScraper:
    rating_map = {
        "One": 1.0,
        "Two": 2.0,
        "Three": 3.0,
        "Four": 4.0,
        "Five": 5.0,
    }

    def _build_driver(self, headless: bool = True):
        def apply_common_options(options):
            if headless:
                options.add_argument("--headless=new")
            options.add_argument("--disable-gpu")
            options.add_argument("--no-sandbox")
            options.add_argument("--window-size=1440,1080")
            options.add_argument("--disable-dev-shm-usage")
            return options

        try:
            chrome_options = apply_common_options(Options())
            return webdriver.Chrome(options=chrome_options)
        except Exception:
            edge_options = apply_common_options(webdriver.EdgeOptions())
            return webdriver.Edge(options=edge_options)

    def _extract_text(self, root, selector: str) -> str:
        try:
            return root.find_element(By.CSS_SELECTOR, selector).text.strip()
        except NoSuchElementException:
            return ""

    def scrape_books(self, start_url: str, pages: int = 2, limit: int = 10, headless: bool = True) -> List[dict]:
        driver = self._build_driver(headless=headless)
        collected: List[dict] = []
        current_url = start_url

        try:
            for _ in range(pages):
                if not current_url or len(collected) >= limit:
                    break

                driver.get(current_url)
                time.sleep(1)

                cards = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")
                detail_entries = []
                for card in cards:
                    if len(collected) + len(detail_entries) >= limit:
                        break
                    anchor = card.find_element(By.CSS_SELECTOR, "h3 a")
                    detail_entries.append(
                        {
                            "title": anchor.get_attribute("title") or anchor.text.strip(),
                            "detail_url": anchor.get_attribute("href"),
                            "price": self._extract_text(card, ".price_color"),
                        }
                    )

                try:
                    next_href = driver.find_element(By.CSS_SELECTOR, "li.next a").get_attribute("href")
                    next_url = urljoin(driver.current_url, next_href)
                except NoSuchElementException:
                    next_url = ""

                for entry in detail_entries:
                    driver.get(entry["detail_url"])
                    time.sleep(0.4)
                    description = ""
                    try:
                        description = driver.find_element(By.CSS_SELECTOR, "#product_description + p").text.strip()
                    except NoSuchElementException:
                        description = ""

                    category = ""
                    availability = ""
                    try:
                        crumbs = driver.find_elements(By.CSS_SELECTOR, ".breadcrumb li a")
                        if len(crumbs) >= 3:
                            category = crumbs[2].text.strip()
                    except NoSuchElementException:
                        category = ""

                    availability = self._extract_text(driver, ".instock.availability")
                    rating_class = driver.find_element(By.CSS_SELECTOR, "p.star-rating").get_attribute("class")
                    rating_label = next(
                        (token for token in rating_class.split() if token in self.rating_map),
                        "Three",
                    )

                    collected.append(
                        {
                            "title": entry["title"],
                            "author": "Unknown Author",
                            "rating": self.rating_map.get(rating_label, 3.0),
                            "review_count": None,
                            "price": entry["price"],
                            "description": description,
                            "reviews_text": "",
                            "book_url": driver.current_url,
                            "source_site": "books.toscrape.com",
                            "metadata": {
                                "category": category,
                                "availability": availability,
                            },
                        }
                    )

                current_url = next_url
        finally:
            driver.quit()

        return collected
