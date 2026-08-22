"""Reduce a fetched page to comparable text.

Change detection on raw HTML is useless: analytics tokens, session ids, and rotating
build stamps change on every request and would flag every page every day. The point is
to notice when the *stated rules* change.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from html.parser import HTMLParser

IGNORED_TAGS = {"script", "style", "noscript", "svg", "head"}

# Volatile boilerplate that changes without the content changing.
NOISE_PATTERNS = [
    re.compile(r"\b[0-9a-f]{32,}\b"),                       # build and cache hashes
    re.compile(r"\bnonce-[A-Za-z0-9+/=]+"),                 # CSP nonces
    re.compile(r"\?v=\d+"),                                 # asset cache-busters
    re.compile(r"\b\d{4}-\d{2}-\d{2}T[\d:.+Z-]+"),          # request timestamps
]


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.chunks: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in IGNORED_TAGS:
            self._skip_depth += 1

    def handle_endtag(self, tag):
        if tag in IGNORED_TAGS and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data):
        if self._skip_depth:
            return
        text = data.strip()
        if text:
            self.chunks.append(text)


def to_text(html: str) -> str:
    parser = _TextExtractor()
    parser.feed(html)
    text = "\n".join(parser.chunks)
    for pattern in NOISE_PATTERNS:
        text = pattern.sub("<volatile>", text)
    text = re.sub(r"[ \t]+", " ", text)
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())


MONEY = re.compile(r"\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?|\$\s?\d+(?:\.\d{2})?")
PERCENT = re.compile(r"\b\d{1,3}(?:\.\d+)?\s?%")


def figures(text: str) -> set[str]:
    """Dollar amounts and percentages on a page.

    A change here is categorically more urgent than a change in prose: build-doc.md s9
    treats a stale figure as worse than no figure.
    """
    return {m.group(0).replace(" ", "") for m in MONEY.finditer(text)} | {
        m.group(0).replace(" ", "") for m in PERCENT.finditer(text)
    }


class PdfExtractionUnavailable(RuntimeError):
    """No PDF text extractor on this machine. Fatal for tier-2 sources rather than
    silently skipped: build-doc.md s9 names the TDP guide and the ISAC health benefits
    guide as PDF-only, and a source that cannot be read cannot be watched."""


PDFTOTEXT = "pdftotext"


def pdf_available() -> bool:
    return shutil.which(PDFTOTEXT) is not None


def pdf_to_text(data: bytes) -> str:
    """Reduce a PDF to comparable text.

    Uses poppler's pdftotext rather than a Python PDF library: it is better at layout,
    and it keeps the dependency list at three packages. The pipeline degrades loudly
    when it is absent instead of pretending a PDF source is unchanged.
    """
    if not pdf_available():
        raise PdfExtractionUnavailable(
            "pdftotext not found. Install poppler-utils to watch PDF sources."
        )
    result = subprocess.run(
        [PDFTOTEXT, "-layout", "-nopgbrk", "-", "-"],
        input=data, capture_output=True, timeout=120,
    )
    if result.returncode != 0:
        raise PdfExtractionUnavailable(result.stderr.decode("utf-8", errors="replace")[:400])
    text = result.stdout.decode("utf-8", errors="replace")
    # Rate tables are the reason these sources matter, and pdftotext pads them with
    # runs of spaces that shift whenever a column widens. Collapse before hashing.
    text = re.sub(r"[ \t]{2,}", " ", text)
    for pattern in NOISE_PATTERNS:
        text = pattern.sub("<volatile>", text)
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())
