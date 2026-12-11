"""Fetch product pages politely and follow the site's pagination links."""

import logging
import time
from typing import Any
from urllib.parse import urlparse

import requests

from config import BASE_URL, REQUEST_DELAY, REQUEST_TIMEOUT, USER_AGENT
from .parser import parse_products

LOGGER = logging.getLogger(__name__)
ALLOWED_HOST = urlparse(BASE_URL).netloc


def scrape_all_products(
    start_url: str = BASE_URL,
    delay: float = REQUEST_DELAY,
    timeout: int = REQUEST_TIMEOUT,
    max_pages: int | None = None,
) -> list[dict[str, Any]]:
    """Scrape products from each reachable catalog page.

    Stops safely on request failures, invalid/foreign URLs, repeated pages,
    or pages without product cards. ``max_pages`` is useful for small runs.
    """
    if delay < 0:
        raise ValueError("delay must be zero or greater")
    if max_pages is not None and max_pages < 1:
        raise ValueError("max_pages must be at least 1")

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    products: list[dict[str, Any]] = []
    visited: set[str] = set()
    current_url: str | None = start_url

    try:
        while current_url and (max_pages is None or len(visited) < max_pages):
            parsed = urlparse(current_url)
            if parsed.scheme not in {"http", "https"} or parsed.netloc != ALLOWED_HOST:
                LOGGER.warning("Stopping because pagination led to an invalid URL: %s", current_url)
                break
            if current_url in visited:
                LOGGER.warning("Stopping because a page URL repeated: %s", current_url)
                break
            visited.add(current_url)

            if len(visited) > 1 and delay:
                time.sleep(delay)
            LOGGER.info("Fetching page %d: %s", len(visited), current_url)
            try:
                response = session.get(current_url, timeout=timeout)
                response.raise_for_status()
            except requests.RequestException as exc:
                LOGGER.error("Could not fetch %s: %s", current_url, exc)
                break

            page_products, next_url = parse_products(response.text, response.url)
            if not page_products:
                LOGGER.warning("No product cards found on %s; stopping pagination", current_url)
                break
            products.extend(page_products)
            LOGGER.info("Collected %d products so far", len(products))
            current_url = next_url
    finally:
        session.close()

    # Preserve page order while ensuring a URL only appears once.
    unique_products: dict[str, dict[str, Any]] = {}
    for product in products:
        unique_products.setdefault(product["product_url"], product)
    return list(unique_products.values())

