from scraper.base_scraper import BaseScraper


class AraratScraper(BaseScraper):

    def __init__(self):
        super().__init__(bank_name="Araratbank")

        self.urls = {
            "credits": [
                    "https://www.araratbank.am/hy/varker_anhatnerin/",
                    "https://www.araratbank.am/hy/business-varker/",
                    "https://www.araratbank.am/hy/gyuxatntesakan-varker/"

                ],
            "deposits": [
                    "https://www.araratbank.am/hy/avandner/",
                    "https://www.araratbank.am/hy/avandner-nerdrumner-biznes/"
                ],
            "branches": [
                    "https://www.araratbank.am/hy/branches?drop-down-country=armenia&drop-down-city=yerevan&drop-down-community=&bank-branches=bank-branches&bank-atms=bank-atms&bank-terminals=bank-terminals&bank-exchanges=bank-exchanges&vtm=vtm",
                    "https://www.araratbank.am/hy/hetadardz-kap/"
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