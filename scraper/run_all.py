import sys
import os
import json

# This line makes sure Python can find our scraper modules
# no matter where you run the script from
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import all 3 bank scrapers
from scraper.ameria_scraper import AmeriaScraper
from scraper.ararat_scraper import AraratScraper
from scraper.converse_scraper import ConverseScraper


def run_all_scrapers():
    print("=" * 60)
    print("  Armenian Bank Data Scraper")
    print("  Scraping: Credits, Deposits, Branch Locations")
    print("=" * 60)

    # Create one instance of each scraper
    scrapers = [
        AmeriaScraper(),
        AraratScraper(),
        ConverseScraper(),
    ]

    # This list will hold all results from all banks
    all_results = []

    # Loop through each scraper and run it
    for scraper in scrapers:
        print(f"\n{'=' * 60}")
        print(f"  Bank: {scraper.bank_name}")
        print(f"{'=' * 60}")

        try:
            results = scraper.scrape_all()
            all_results.extend(results)  # Add results to our main list
            print(f"\n  ✓ {scraper.bank_name} done: {len(results)}/3 pages scraped")

        except Exception as e:
            print(f"\n  ✗ {scraper.bank_name} failed: {e}")

    # Make sure the data folder exists
    os.makedirs("data", exist_ok=True)

    # Save everything to a JSON file
    output_path = "data/scraped_data.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    # Final summary
    print(f"\n{'=' * 60}")
    print(f"  SCRAPING COMPLETE")
    print(f"  Total pages scraped: {len(all_results)} / 9")
    print(f"  Saved to: {output_path}")
    print(f"{'=' * 60}")

    return all_results


# This means: only run if we execute THIS file directly
if __name__ == "__main__":
    run_all_scrapers()