"""Entry point: crawl the NSCET website and save raw pages to data/raw/.

Usage:
    python scripts/crawl_site.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.core import config  # noqa: E402
from app.scraper.crawler import SiteCrawler  # noqa: E402


def main() -> None:
    print(f"Crawling {config.SITE_BASE_URL} (max {config.CRAWL_MAX_PAGES} pages)...")
    crawler = SiteCrawler(
        base_url=config.SITE_BASE_URL,
        raw_dir=config.RAW_DIR,
        max_pages=config.CRAWL_MAX_PAGES,
        delay_seconds=config.CRAWL_DELAY_SECONDS,
    )
    pages = crawler.crawl()
    html_count = sum(1 for p in pages if p.content_type == "html")
    pdf_count = sum(1 for p in pages if p.content_type == "pdf")
    print(f"Done. Saved {html_count} HTML pages and {pdf_count} PDFs to {config.RAW_DIR}")


if __name__ == "__main__":
    main()
