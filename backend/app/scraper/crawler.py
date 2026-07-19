"""Crawls the NSCET public website and saves raw pages to data/raw/.

Scope is intentionally narrow: starting from the homepage, we only follow
links that look like one of the priority sections (see priority_pages.py),
up to CRAWL_MAX_PAGES. PDFs linked from those pages (accreditation
certificates, fee circulars, etc.) are downloaded too, since they hold
content that isn't on the HTML pages.
"""

import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from app.core.utils import slugify
from app.scraper.priority_pages import is_priority_url

USER_AGENT = "NSCET-Chatbot-Crawler/1.0 (student final-year project)"
REQUEST_TIMEOUT = 15


@dataclass
class CrawledPage:
    url: str
    slug: str
    content_type: str  # "html" or "pdf"
    file_path: str
    title: str = ""
    link_text: str = ""


@dataclass
class SiteCrawler:
    base_url: str
    raw_dir: Path
    max_pages: int = 60
    delay_seconds: float = 0.5
    _visited: set = field(default_factory=set)

    def crawl(self) -> list[CrawledPage]:
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        domain = urlparse(self.base_url).netloc

        queue = [(self.base_url, "")]
        pages: list[CrawledPage] = []

        while queue and len(self._visited) < self.max_pages:
            url, link_text = queue.pop(0)
            url = self._normalize(url)
            if url in self._visited:
                continue
            self._visited.add(url)

            try:
                response = self._fetch(url)
            except requests.RequestException as exc:
                print(f"  [skip] {url} -> {exc}")
                continue

            content_type = response.headers.get("Content-Type", "")

            if "application/pdf" in content_type or url.lower().endswith(".pdf"):
                page = self._save_pdf(url, response.content, link_text)
                pages.append(page)
            elif "text/html" in content_type:
                page, links = self._save_html(url, response.text, link_text)
                pages.append(page)
                for link_url, text in links:
                    if urlparse(link_url).netloc != domain:
                        continue
                    if link_url in self._visited:
                        continue
                    if link_url == self.base_url or is_priority_url(link_url, text):
                        queue.append((link_url, text))
            else:
                print(f"  [skip] {url} -> unsupported content-type {content_type}")

            time.sleep(self.delay_seconds)

        self._write_manifest(pages)
        return pages

    def _fetch(self, url: str) -> requests.Response:
        response = requests.get(
            url, headers={"User-Agent": USER_AGENT}, timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        return response

    def _save_html(
        self, url: str, html: str, link_text: str
    ) -> tuple[CrawledPage, list[tuple[str, str]]]:
        soup = BeautifulSoup(html, "html.parser")
        title = soup.title.get_text(strip=True) if soup.title else url

        slug = self._slugify(url)
        file_path = self.raw_dir / f"{slug}.html"
        file_path.write_text(html, encoding="utf-8")

        links = []
        for a_tag in soup.find_all("a", href=True):
            absolute = urljoin(url, a_tag["href"])
            absolute = self._normalize(absolute)
            links.append((absolute, a_tag.get_text(strip=True)))

        page = CrawledPage(
            url=url,
            slug=slug,
            content_type="html",
            file_path=str(file_path),
            title=title,
            link_text=link_text,
        )
        return page, links

    def _save_pdf(self, url: str, content: bytes, link_text: str) -> CrawledPage:
        slug = self._slugify(url)
        file_path = self.raw_dir / f"{slug}.pdf"
        file_path.write_bytes(content)
        return CrawledPage(
            url=url,
            slug=slug,
            content_type="pdf",
            file_path=str(file_path),
            title=link_text or slug,
            link_text=link_text,
        )

    def _write_manifest(self, pages: list[CrawledPage]) -> None:
        manifest_path = self.raw_dir / "manifest.json"
        manifest = [page.__dict__ for page in pages]
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    @staticmethod
    def _normalize(url: str) -> str:
        url, _ = urldefrag(url)
        return url.rstrip("/")

    @staticmethod
    def _slugify(url: str) -> str:
        return slugify(url)
