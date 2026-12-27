"""Check that every local link and image in a built Hugo site points at a real file.

Usage: python3 scripts/check_links.py public

Scans every HTML file under the given folder for href and src attributes. External
links (http, https, mailto, protocol-relative) and in-page anchors are skipped. Each
local target is resolved against the site root (for /paths) or the page's folder (for
relative paths). A link must exist as a file, or as a folder containing index.html; an
image source must be a file that isn't a page.
Prints each missing target and exits 1 if there are any.
"""

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SKIPPED_SCHEMES = ("http", "https", "mailto", "tel", "data", "javascript")


class LinkCollector(HTMLParser):
    """Collects href and src attribute values from one HTML document."""

    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value:
                is_image = tag == "img" and name == "src"
                self.links.append((value, is_image))


def is_local(link):
    """Return True if the link points at a file on this site."""
    if link.startswith(("#", "//")):
        return False
    parts = urlsplit(link)
    return parts.scheme not in SKIPPED_SCHEMES and not parts.netloc


def target_exists(site_root, page, link, is_image=False):
    """Return True if a local link resolves to a file in the built site.

    An image source must name a file directly, and that file can't be a page.
    """
    path = unquote(urlsplit(link).path)
    if not path:
        return not is_image
    if path.startswith("/"):
        target = site_root / path.lstrip("/")
    else:
        target = page.parent / path
    if is_image:
        return target.is_file() and target.suffix != ".html"
    if target.is_dir():
        return (target / "index.html").is_file()
    return target.is_file()


def find_missing(site_root):
    """Return a list of (page, link) pairs whose local target doesn't exist."""
    missing = []
    for page in sorted(site_root.rglob("*.html")):
        collector = LinkCollector()
        collector.feed(page.read_text(encoding="utf-8"))
        for link, is_image in collector.links:
            if is_local(link) and not target_exists(site_root, page, link, is_image):
                missing.append((page.relative_to(site_root), link))
    return missing


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    site_root = Path(sys.argv[1]).resolve()
    missing = find_missing(site_root)
    for page, link in missing:
        print(f"{page}: missing {link}")
    if missing:
        print(f"{len(missing)} broken local link(s)")
        return 1
    print("all local links resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
