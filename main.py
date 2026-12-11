"""Command-line entry point for the Books to Scrape project."""

import argparse
import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd

from config import CSV_PATH, DATABASE_PATH, JSON_PATH, OUTPUT_DIR, REQUEST_DELAY
from scraper import scrape_all_products
from scraper.database import save_products

LOGGER = logging.getLogger("product_scraper")
FIELDS = ["name", "price", "availability", "rating", "product_url", "image_url"]


def write_outputs(products: list[dict[str, Any]], output_dir: Path = OUTPUT_DIR) -> tuple[Path, Path]:
    """Write normalized product records as CSV and JSON."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = pd.DataFrame(products, columns=FIELDS)
    csv_path = output_dir / CSV_PATH.name
    json_path = output_dir / JSON_PATH.name
    data.to_csv(csv_path, index=False, encoding="utf-8")
    with json_path.open("w", encoding="utf-8") as json_file:
        json.dump(products, json_file, ensure_ascii=False, indent=2)
        json_file.write("\n")
    return csv_path, json_path


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Scrape the public Books to Scrape practice catalog.")
    parser.add_argument("--max-pages", type=int, help="Limit the number of pages (default: all pages).")
    parser.add_argument("--delay", type=float, default=REQUEST_DELAY, help="Seconds between page requests (default: 0.5).")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR, help="Directory for CSV, JSON, and SQLite output.")
    parser.add_argument("--database", type=Path, help="Optional SQLite path (defaults to OUTPUT_DIR/products.db).")
    parser.add_argument("--verbose", action="store_true", help="Show page-level progress logs.")
    return parser


def main() -> int:
    args = build_argument_parser().parse_args()
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s: %(message)s",
    )
    try:
        products = scrape_all_products(delay=args.delay, max_pages=args.max_pages)
        csv_path, json_path = write_outputs(products, args.output_dir)
        database_path = args.database or args.output_dir / DATABASE_PATH.name
        inserted = save_products(products, database_path)
    except (OSError, ValueError, pd.errors.PandasError) as exc:
        LOGGER.error("The scraper could not finish: %s", exc)
        return 1

    print(f"Scraped {len(products)} unique products.")
    print(f"CSV:     {csv_path}")
    print(f"JSON:    {json_path}")
    print(f"SQLite:  {database_path} ({inserted} new records)")
    return 0 if products else 1


if __name__ == "__main__":
    raise SystemExit(main())

