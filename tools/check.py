#!/usr/bin/env python3
"""Checks the site before it is published. Run from the repository root:

    python3 tools/check.py

It fails if a page links to a local file or anchor that does not exist, if
the structured data or a JSON file does not parse, if the FAQ on the page
and the FAQ told to search engines have drifted apart, or if the version
shown on the page differs from the one in version.json. It also holds every
page to what search engines need: a title and description of its own that
fit, one main heading, a canonical address, alternative text on pictures,
and a place in the sitemap.
"""

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index.html", "privacy.html", "404.html"] + sorted(
    str(page.relative_to(ROOT).as_posix()) for page in (ROOT / "guides").glob("*.html")
)
errors = []


class Page(HTMLParser):
    """Collects what the checks need from one HTML file."""

    def __init__(self):
        super().__init__()
        self.links = []  # every href and src
        self.ids = set()
        self.json_ld = []  # contents of <script type="application/ld+json">
        self.summaries = []  # the visible FAQ questions
        self.title = ""
        self.meta = {}  # description, robots and so on, by name
        self.canonical = None
        self.headings = 0  # how many <h1>
        self.unlabelled = []  # pictures with no alt attribute
        self._capture = None
        self._text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for name in ("href", "src"):
            if attrs.get(name):
                self.links.append(attrs[name])
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "meta" and attrs.get("name"):
            self.meta[attrs["name"]] = attrs.get("content", "")
        elif tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs["href"]
        elif tag == "h1":
            self.headings += 1
        elif tag == "img" and "alt" not in attrs:
            self.unlabelled.append(attrs.get("src"))
        if tag == "title":
            self._capture = "title"
        elif tag == "script" and attrs.get("type") == "application/ld+json":
            self._capture = "json_ld"
        elif tag == "summary":
            self._capture = "summaries"

    def handle_data(self, data):
        if self._capture:
            self._text.append(data)

    def handle_endtag(self, tag):
        if self._capture and tag in ("title", "script", "summary"):
            text = "".join(self._text).strip()
            if tag == "title":
                self.title = text
            else:
                getattr(self, self._capture).append(text)
            self._capture, self._text = None, []


def parse(name):
    page = Page()
    page.feed((ROOT / name).read_text(encoding="utf-8"))
    return page


pages = {name: parse(name) for name in PAGES}

# 1. Every local link leads to a file, and every anchor to an id.
for name, page in pages.items():
    for link in page.links:
        if re.match(r"^(https?:|mailto:|data:)", link):
            continue
        path, _, anchor = link.partition("#")
        target = name if path in ("", "/") and not link.startswith("/") else path
        target = target.lstrip("/")
        if target == "" or target.endswith("/"):
            target += "index.html"
        if not (ROOT / target).is_file():
            errors.append(f"{name}: link to missing file {link!r}")
        elif anchor and target in pages and anchor not in pages[target].ids:
            errors.append(f"{name}: link to missing anchor {link!r}")

# 2. JSON files parse.
for name in ("version.json", "site.webmanifest"):
    try:
        json.loads((ROOT / name).read_text(encoding="utf-8"))
    except ValueError as error:
        errors.append(f"{name}: {error}")

# 3. The structured data parses, and its FAQ matches the page's.
index = pages["index.html"]
told = []
app_version = None
for block in index.json_ld:
    try:
        data = json.loads(block)
    except ValueError as error:
        errors.append(f"index.html: structured data does not parse: {error}")
        continue
    for node in data.get("@graph", [data]):
        if node.get("@type") == "FAQPage":
            told = [question["name"] for question in node["mainEntity"]]
        if node.get("@type") == "MobileApplication":
            app_version = node.get("softwareVersion")
if told != index.summaries:
    errors.append(
        "index.html: the FAQ on the page and in the structured data differ:\n"
        f"  page: {index.summaries}\n  data: {told}"
    )

# 4. One version everywhere. version.json may carry a build suffix (+1).
feed = json.loads((ROOT / "version.json").read_text(encoding="utf-8"))
feed_version = str(feed.get("version", "")).split("+")[0]
html = (ROOT / "index.html").read_text(encoding="utf-8")
shown = re.search(r"<dt>Version</dt><dd>([^<]+)</dd>", html)
shown_version = shown.group(1) if shown else None
if not (feed_version == shown_version == app_version):
    errors.append(
        f"versions differ: version.json {feed_version!r}, "
        f"download section {shown_version!r}, structured data {app_version!r}"
    )
if not str(feed.get("url", "")).startswith("https://"):
    errors.append("version.json: url must be https, or the app ignores it")

# 5. What search engines need of each page they may show.
sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
listed = {name: p for name, p in pages.items() if "noindex" not in p.meta.get("robots", "")}
for name, page in listed.items():
    description = page.meta.get("description", "")
    if not 20 <= len(page.title) <= 60:
        errors.append(f"{name}: title is {len(page.title)} characters, not 20 to 60")
    if not 70 <= len(description) <= 160:
        errors.append(f"{name}: description is {len(description)} characters, not 70 to 160")
    if page.headings != 1:
        errors.append(f"{name}: {page.headings} main headings, not one")
    for picture in page.unlabelled:
        errors.append(f"{name}: no alternative text for {picture}")
    address = f"https://memizer.alien501.in/{name}".removesuffix("index.html")
    if page.canonical != address:
        errors.append(f"{name}: canonical is {page.canonical}, not {address}")
    if f"<loc>{address}</loc>" not in sitemap:
        errors.append(f"{name}: not in sitemap.xml; run tools/build_guides.py")
for what in ("title", "description"):
    seen = {}
    for name, page in listed.items():
        text = page.title if what == "title" else page.meta.get("description")
        if text in seen:
            errors.append(f"{name}: same {what} as {seen[text]}")
        seen[text] = name
for name, page in pages.items():
    for block in page.json_ld:
        try:
            json.loads(block)
        except ValueError as error:
            errors.append(f"{name}: structured data does not parse: {error}")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {len(PAGES)} pages, {sum(len(p.links) for p in pages.values())} links")
