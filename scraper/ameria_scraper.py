from scraper.base_scraper import BaseScraper


class AmeriaScraper(BaseScraper):

    def __init__(self):
        super().__init__(bank_name="Ameriabank")

        # Each topic has exactly ONE url — a string, not a list
        self.urls = {
            "credits": [ "https://ameriabank.am/personal/loans",
                        "https://ameriabank.am/business/loans",
            ],
            "deposits": ["https://ameriabank.am/personal/deposits"],
            "branches": [ "https://ameriabank.am/service-network",
                        "https://ameriabank.am/contact-us"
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