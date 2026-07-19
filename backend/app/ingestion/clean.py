"""Turns raw HTML/PDF into clean, heading-structured text.

For HTML we walk the page in document order and group text under the
nearest heading (h1-h6), producing a list of sections that each carry a
"heading path" (e.g. ["Admissions", "Eligibility"]). This is what makes
heading-based chunking possible later. For PDFs there's no heading
structure to exploit, so we just extract the raw text as one section.
"""

from dataclasses import dataclass, field

from bs4 import BeautifulSoup
from pypdf import PdfReader

NOISE_TAGS = ["script", "style", "nav", "footer", "header", "form", "noscript", "svg", "iframe"]
HEADING_TAGS = {"h1": 1, "h2": 2, "h3": 3, "h4": 4, "h5": 5, "h6": 6}
TEXT_TAGS = {"p", "li", "td", "span", "blockquote"}


@dataclass
class Section:
    heading_path: list[str] = field(default_factory=list)
    text: str = ""


@dataclass
class CleanedDocument:
    url: str
    title: str
    source_type: str  # "html" or "pdf"
    sections: list[Section] = field(default_factory=list)


def clean_html(html: str, url: str) -> CleanedDocument:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.find_all(NOISE_TAGS):
        tag.decompose()

    title = soup.title.get_text(strip=True) if soup.title else url
    body = soup.body or soup

    sections: list[Section] = []
    heading_stack: list[tuple[int, str]] = []  # (level, text)
    current_text_parts: list[str] = []

    def flush_section() -> None:
        text = _normalize_whitespace(" ".join(current_text_parts))
        if text:
            sections.append(
                Section(heading_path=[h for _, h in heading_stack], text=text)
            )
        current_text_parts.clear()

    for element in body.find_all(list(HEADING_TAGS) + list(TEXT_TAGS)):
        tag_name = element.name
        text = element.get_text(" ", strip=True)
        if not text:
            continue

        if tag_name in HEADING_TAGS:
            flush_section()
            level = HEADING_TAGS[tag_name]
            heading_stack = [h for h in heading_stack if h[0] < level]
            heading_stack.append((level, text))
        else:
            current_text_parts.append(text)

    flush_section()

    # Pages with no real heading structure (rare) still get one section.
    if not sections:
        full_text = _normalize_whitespace(body.get_text(" ", strip=True))
        sections.append(Section(heading_path=[title], text=full_text))

    return CleanedDocument(url=url, title=title, source_type="html", sections=sections)


def clean_pdf(file_path: str, url: str, title: str) -> CleanedDocument:
    reader = PdfReader(file_path)
    pages_text = []
    for page in reader.pages:
        extracted = page.extract_text() or ""
        if extracted.strip():
            pages_text.append(extracted)

    full_text = _normalize_whitespace(" ".join(pages_text))
    sections = [Section(heading_path=[title], text=full_text)] if full_text else []
    return CleanedDocument(url=url, title=title, source_type="pdf", sections=sections)


def _normalize_whitespace(text: str) -> str:
    return " ".join(text.split())
