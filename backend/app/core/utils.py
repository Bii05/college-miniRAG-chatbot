"""Small helpers shared across the scraper and ingestion pipeline."""

import re
from urllib.parse import urlparse


def slugify(url: str) -> str:
    """Turn a URL into a filesystem-safe slug, including query string so that
    pages like /department/?dept=cse and /department/?dept=mech get distinct slugs."""
    parsed = urlparse(url)
    path = parsed.path or "home"
    query = parsed.query or ""
    combined = f"{path}-{query}" if query else path
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", combined).strip("-").lower()
    return slug or "home"
