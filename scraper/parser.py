"""Parse and normalize product cards from Books to Scrape pages."""

import re
from decimal import Decimal, InvalidOperation
from typing import Any
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag


RATING_VALUES = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
PRICE_PATTERN = re.compile(r"\d+(?:\.\d{1,2})?")
WHITESPACE_PATTERN = re.compile(r"\s+")


def clean_text(value: str | None) -> str | None:
    """Collapse repeated whitespace and return None for an empty value."""
    if value is None:
        return None
    cleaned = WHITESPACE_PATTERN.sub(" ", value).strip()
    return cleaned or None


def parse_price(value: str | None) -> float | None:
    """Extract a numeric price from text such as '£51.77'."""
    if not value:
        return None
    match = PRICE_PATTERN.search(value.replace(",", ""))
    if not match:
        return None
    try:
        return float(Decimal(match.group()))
    except InvalidOperation:
        return None


def parse_product(card: Tag, page_url: str) -> dict[str, Any] | None:
    """Convert one product article into a clean record; skip malformed cards."""
    name_link = card.select_one("h3 a")
    price_node = card.select_one(".price_color")
    availability_node = card.select_one(".availability")
    image_node = card.select_one(".image_container img")
    rating_node = card.select_one(".star-rating")

    name = clean_text(name_link.get("title") or name_link.get_text(" ", strip=True)) if name_link else None
    product_href = name_link.get("href") if name_link else None
    product_url = urljoin(page_url, product_href) if product_href else None
    image_src = image_node.get("src") if image_node else None
    image_url = urljoin(page_url, image_src) if image_src else None
    rating_class = next(
        (item for item in (rating_node.get("class", []) if rating_node else []) if item in RATING_VALUES),
        None,
    )

    # A missing title or link makes a record impossible to identify reliably.
    if not name or not product_url:
        return None

    return {
        "name": name,
        "price": parse_price(price_node.get_text(" ", strip=True) if price_node else None),
        "availability": clean_text(availability_node.get_text(" ", strip=True) if availability_node else None),
        "rating": RATING_VALUES.get(rating_class),
        "product_url": product_url,
        "image_url": image_url,
    }


def parse_products(html: str, page_url: str) -> tuple[list[dict[str, Any]], str | None]:
    """Parse all product cards and return the next-page URL, if present."""
    soup = BeautifulSoup(html, "html.parser")
    products = [
        product
        for card in soup.select("article.product_pod")
        if (product := parse_product(card, page_url)) is not None
    ]
    next_link = soup.select_one("li.next a")
    next_url = urljoin(page_url, next_link.get("href")) if next_link and next_link.get("href") else None
    return products, next_url

