from scraper.base_scraper import BaseScraper


class ConverseScraper(BaseScraper):

    def __init__(self):
        super().__init__(bank_name="Converse Bank")

        self.urls = {
            "credits": [
                    "https://www.conversebank.am/en/loans/",
                    "https://www.conversebank.am/en/loans1/",
                ],
            "deposits": [
                    "https://conversebank.am/en/ddeposits",
                    "https://conversebank.am/en/ddeposits1/"
                ],
            "branches": [
                    "https://conversebank.am/en/branches/",
                    "https://conversebank.am/en/contactus/",
                ],
        }

    def scrape_all(self) -> list:
        results = []

        for topic, url in self.urls.items():
            data = self.scrape_url(url, topic)

            if data["content"]:
                results.append(data)
            else:
                print(f"  ⚠ Warning: No content found for {topic}")

        return results