from abc import ABC, abstractmethod
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time


class BaseScraper(ABC):
    """
    Blueprint for all bank scrapers.
    Supports both single URL (string) and multiple URLs (list) per topic.
    """

    def __init__(self, bank_name: str):
        self.bank_name = bank_name

    def fetch_page(self, url: str) -> str:
        """
        Opens a single URL in an invisible browser.
        Returns the full HTML as a string.
        """
        print(f"    → Opening: {url}")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            try:
                page.goto(url, timeout=30000)
                time.sleep(3)  # Wait for JavaScript to load
                html = page.content()
                print(f"    ✓ Loaded successfully")

            except Exception as e:
                print(f"    ✗ Failed to load: {e}")
                html = ""

            finally:
                browser.close()

        return html

    def parse_text(self, html: str) -> str:
        """
        Cleans HTML and returns only readable text.
        """
        if not html:
            return ""

        soup = BeautifulSoup(html, "html.parser")

        # Remove noise tags
        for tag in soup(["script", "style", "nav", "footer", "header", "meta", "link"]):
            tag.decompose()

        text = soup.get_text(separator="\n")

        # Clean up empty lines
        lines = [line.strip() for line in text.splitlines()]
        clean_lines = [line for line in lines if line]

        result = "\n".join(clean_lines)
        print(f"    ✓ Extracted {len(result)} characters")
        return result

    def scrape_url(self, urls, topic: str) -> dict:
        """
        Accepts either a single URL (string) or multiple URLs (list).
        If a list is given, scrapes all of them and combines the text.
        Returns one dictionary with all combined content for that topic.
        """
        print(f"\n  Scraping topic '{topic}'...")

        # If urls is a plain string, convert it to a list
        # This way the code below always works the same way
        if isinstance(urls, str):
            urls = [urls]

        # Scrape each URL and collect the text
        all_text_parts = []

        for url in urls:
            html = self.fetch_page(url)
            text = self.parse_text(html)

            if text:
                # Add a separator so we know where one page ends and another begins
                all_text_parts.append(f"--- Source: {url} ---\n{text}")

        # Combine all text from all URLs into one big string
        combined_text = "\n\n".join(all_text_parts)

        result = {
            "bank": self.bank_name,
            "topic": topic,
            "urls": urls,           # Save the full list of URLs
            "content": combined_text
        }

        if combined_text:
            print(f"  ✓ Topic '{topic}' done — {len(combined_text)} total characters")
        else:
            print(f"  ✗ Topic '{topic}' — no content found")

        return result

    @abstractmethod
    def scrape_all(self) -> list:
        """
        Must be implemented by each bank scraper.
        """
        pass