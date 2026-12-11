"""SQLite persistence for scraped products."""

import sqlite3
from pathlib import Path
from typing import Any, Iterable


CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL,
    availability TEXT,
    rating INTEGER CHECK (rating BETWEEN 1 AND 5 OR rating IS NULL),
    product_url TEXT NOT NULL UNIQUE,
    image_url TEXT,
    scraped_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)
"""


def save_products(products: Iterable[dict[str, Any]], database_path: str | Path) -> int:
    """Insert new products, ignoring existing product URLs; return insert count."""
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        (
            item.get("name"), item.get("price"), item.get("availability"),
            item.get("rating"), item.get("product_url"), item.get("image_url"),
        )
        for item in products
    ]
    with sqlite3.connect(path) as connection:
        connection.execute(CREATE_TABLE_SQL)
        before = connection.total_changes
        connection.executemany(
            """INSERT OR IGNORE INTO products
               (name, price, availability, rating, product_url, image_url)
               VALUES (?, ?, ?, ?, ?, ?)""",
            rows,
        )
        return connection.total_changes - before

