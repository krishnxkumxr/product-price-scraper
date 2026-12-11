# E-commerce Product Scraper

A beginner-friendly Python project that collects product information from [Books to Scrape](https://books.toscrape.com/), a website created for practicing web scraping. It follows the catalog's pagination and saves the results as CSV, JSON, and SQLite records.

> Use this project only with the public practice website named above. The scraper uses ordinary requests, a descriptive User-Agent, a timeout, and a configurable delay. It does not use proxies or attempt to bypass access controls.

## Features

- Extracts product names, prices in GBP, availability text, star ratings, product URLs, and image URLs.
- Follows each page's `next` link until the catalog ends; supports a page limit for short runs.
- Cleans whitespace and parses prices into numeric values. Ratings are stored as integers from 1 to 5.
- Skips cards without enough information to identify a product and represents other missing fields as null/blank values.
- Handles request and HTTP errors, missing product cards, invalid pagination URLs, and repeated pages.
- Writes `products.csv`, `products.json`, and `products.db`; SQLite enforces unique product URLs so reruns do not add duplicates.
- Uses pandas for CSV output, BeautifulSoup for HTML parsing, and Python's built-in `sqlite3` for the database.

## Technologies

Python 3.10+, Requests, BeautifulSoup 4, pandas, regular expressions, CSV, JSON, SQLite, Git.

## Installation

1. Install Python 3.10 or newer.
2. Clone the repository and open its folder in a terminal:

   ```bash
   git clone https://github.com/YOUR-USERNAME/product-price-scraper.git
   cd product-price-scraper
   ```

3. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   ```

4. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

## Run the scraper

Run the full catalog scrape from the project root:

```bash
python main.py --verbose
```

For a quick run against the first two pages:

```bash
python main.py --max-pages 2 --verbose
```

The default delay is 0.5 seconds between pages. Set it explicitly with `--delay`, and optionally choose a different output folder with `--output-dir`:

```bash
python main.py --delay 1 --output-dir output
```

The generated files are placed in `output/`. This repository includes a real sample run in all three formats. CSV and JSON are refreshed on each run. The SQLite database accumulates new product URLs and ignores already stored URLs. Database fields are `name`, `price`, `availability`, `rating`, `product_url`, `image_url`, and `scraped_at`.

## Example output

The terminal reports the actual scrape count and file paths, for example:

```text
Scraped 1000 unique products.
CSV:     .../output/products.csv
JSON:    .../output/products.json
SQLite:  .../output/products.db (1000 new records)
```

Counts and prices can change when the site changes; the lines above illustrate the format, not fixed scraped data. Each CSV row/JSON object has this shape:

```json
{
  "name": "A Light in the Attic",
  "price": 51.77,
  "availability": "In stock",
  "rating": 3,
  "product_url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
  "image_url": "https://books.toscrape.com/media/cache/.../a-light-in-the-attic.jpg"
}
```

## Project structure

```text
product-price-scraper/
├── scraper/
│   ├── __init__.py
│   ├── database.py       # SQLite schema and duplicate-safe inserts
│   ├── parser.py         # HTML parsing and data cleaning
│   └── scraper.py        # Requests, pagination, and error handling
├── output/
│   ├── .gitkeep
│   ├── products.csv      # Generated locally
│   ├── products.json     # Generated locally
│   └── products.db       # Generated locally
├── config.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

The checked-in output files are a snapshot from an actual scrape and are refreshed by a new run. Screenshots can be added below after capturing the program running in a terminal and opening the exported CSV:

## Screenshots

_Add screenshots here, for example `![Scraper terminal output](docs/images/terminal-output.png)`._

## How it works

1. `main.py` reads command-line options and calls the scraper.
2. `scraper/scraper.py` requests a page with a timeout and User-Agent, parses it, waits briefly, and follows the site's next-page link. It stops safely when a page fails or pagination ends.
3. `scraper/parser.py` uses CSS selectors and regular expressions to extract and normalize each product card.
4. pandas writes the CSV; Python's JSON module writes JSON; `scraper/database.py` inserts records into SQLite with a unique product URL constraint.

## Future improvements

- Add automated unit tests using saved HTML fixtures and mocked requests.
- Add structured retry/backoff for temporary server errors.
- Add data-quality summaries and command-line filters.
- Add a GitHub Actions workflow for linting and tests.

## VS Code quick start

Open the cloned `product-price-scraper` folder in VS Code. Open **Terminal → New Terminal**, create/activate the virtual environment, install requirements, then run `python main.py --verbose`. Select the `.venv` interpreter with **Python: Select Interpreter** if VS Code does not select it automatically.

## GitHub upload

Create an empty GitHub repository named `product-price-scraper`, then run these commands from this folder (replace the URL with your own repository URL):

```bash
git init
git add .
git commit -m "Build Books to Scrape product scraper"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/product-price-scraper.git
git push -u origin main
```

The generated CSV, JSON, and database are included as requested sample outputs. If you rerun the scraper, review the refreshed files before committing the changes.

## Internship interview talking points

- Explain the pipeline from HTTP request to parsing, cleaning, and three storage formats.
- Show how relative pagination and product links are converted to absolute URLs with `urljoin`.
- Describe failure handling: request timeouts, HTTP errors, malformed cards, missing values, and pagination safety checks.
- Point out the SQLite unique constraint and `INSERT OR IGNORE` as protection against duplicate records.
- Discuss next steps such as fixture-based parser tests, retries with backoff, and monitoring data quality.

