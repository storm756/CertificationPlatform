"""A Library document as a PDF: WeasyPrint, reading nothing but our own fonts."""

import logging
from pathlib import Path

from django.conf import settings
from django.template.loader import render_to_string
from weasyprint import HTML
from weasyprint.urls import URLFetcher, URLFetcherResponse

logger = logging.getLogger(__name__)

SCHEME = "ccfr-asset:"
TEMPLATE = "library/pdf.html"
FONT_DIR = Path(settings.BASE_DIR) / "static" / "fonts"
FONTS = [
    "hind-latin-400.woff2",
    "hind-latin-600.woff2",
    "hind-devanagari-400.woff2",
    "hind-devanagari-600.woff2",
    "hindvadodara-gujarati-400.woff2",
    "hindvadodara-gujarati-600.woff2",
]


class FontsOnly(URLFetcher):
    """Answers the fonts above and refuses every other URL."""

    def __init__(self):
        super().__init__(allowed_protocols=(), allow_redirects=False, fail_on_errors=False)
        self.refused: list[str] = []

    def fetch(self, url, headers=None):
        name = url.removeprefix(SCHEME + "font/")
        if not url.startswith(SCHEME + "font/") or name not in FONTS:
            self.refused.append(url)
            logger.warning("library PDF: refused a resource that is not on the allowlist")
            raise ValueError("Resource not on the library allowlist")
        body = (FONT_DIR / name).read_bytes()
        return URLFetcherResponse(url, body, {"Content-Type": "font/woff2"})


def render(context: dict) -> tuple[bytes, FontsOnly]:
    fetcher = FontsOnly()
    html = render_to_string(TEMPLATE, {**context, "asset": SCHEME})
    return HTML(string=html, base_url=None, url_fetcher=fetcher).write_pdf(), fetcher
