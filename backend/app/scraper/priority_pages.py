"""Keywords used to decide which pages on the NSCET site are worth crawling.

We don't crawl the whole site (it has 15+ sections and dozens of pages).
Instead we only follow links whose URL or link text matches one of these
keywords, keeping the dataset focused on what students actually ask about.
"""

PRIORITY_KEYWORDS = [
    "about",
    "vision",
    "mission",
    "admission",
    "fee",
    "placement",
    "training",
    "contact",
    "accredit",
    "affiliat",
    "naac",
    "nba",
    "aicte",
    "club",
    "chapter",
    "department",
    "course",
    "academic",
    "faculty",
    "hostel",
    "scholarship",
]


def is_priority_url(url: str, link_text: str = "") -> bool:
    """Return True if a URL/link looks like one of our priority pages."""
    haystack = f"{url} {link_text}".lower()
    return any(keyword in haystack for keyword in PRIORITY_KEYWORDS)
