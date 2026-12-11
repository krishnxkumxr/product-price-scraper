"""Project settings for the Books to Scrape example scraper."""

from pathlib import Path


BASE_URL = "https://books.toscrape.com/"
USER_AGENT = (
    "Mozilla/5.0 (compatible; BooksToScrapeLearningProject/1.0; "
    "+https://books.toscrape.com/)"
)
REQUEST_TIMEOUT = 15
REQUEST_DELAY = 0.5
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
CSV_PATH = OUTPUT_DIR / "products.csv"
JSON_PATH = OUTPUT_DIR / "products.json"
DATABASE_PATH = OUTPUT_DIR / "products.db"

