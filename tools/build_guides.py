#!/usr/bin/env python3
"""Builds the guides and sitemap.xml. Run from the repository root:

    python3 tools/build_guides.py

Each file in content/guides/ becomes a page in guides/. It starts with
`name: value` lines, then a blank line, then text in a small part of
Markdown: ## headings, paragraphs, - and 1. lists, **bold**, *italic*,
`code` and [links](/address). The header and footer are taken from
privacy.html, so there is one copy of them to edit.

Write a guide only to answer something people really ask, and check it
against the app: a page made just to catch a search helps nobody, and
search engines push such sites down.
"""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://memizer.alien501.in"
PAGES = {"": "2026-12-23", "privacy.html": "2026-12-23"}
# The order on the guides page, most useful first.
ORDER = [
    "whatsapp-stickers-from-photos",
    "gif-to-whatsapp-sticker",
    "whatsapp-stickers-with-sound",
    "organize-memes-on-android",
    "keep-memes-out-of-gallery",
    "save-memes-automatically",
    "meme-soundboard-android",
]


def read(slug):
    source = (ROOT / f"content/guides/{slug}.md").read_text(encoding="utf-8")
    head, body = source.split("\n\n", 1)
    guide = dict(line.split(": ", 1) for line in head.splitlines())
    return guide | {"slug": slug, "body": body, "path": f"guides/{slug}.html"}


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)


def markdown(text):
    blocks = []
    for block in text.strip().split("\n\n"):
        lines = block.splitlines()
        if block.startswith("## "):
            blocks.append(f"    <h2>{inline(block[3:])}</h2>")
        elif all(re.match(r"- |\d+\. ", line) for line in lines):
            tag = "ul" if block.startswith("- ") else "ol"
            items = "\n".join(
                f"      <li>{inline(re.sub(r'^(- |[0-9]+[.] )', '', line))}</li>"
                for line in lines
            )
            blocks.append(f"    <{tag}>\n{items}\n    </{tag}>")
        else:
            blocks.append(f"    <p>{inline(' '.join(lines))}</p>")
    return "\n".join(blocks)


def shell():
    """The parts of privacy.html around its own content."""
    page = (ROOT / "privacy.html").read_text(encoding="utf-8")
    icons = page[page.index('  <meta name="theme-color"') : page.index("</head>")]
    header = page[page.index("<body>") : page.index("<!-- The privacy policy.")]
    footer = page[page.index('<footer class="footer">') :]
    return icons, header, footer


def write(path, title, description, data, main, image="assets/og.png"):
    icons, header, footer = shell()
    title, description = html.escape(title), html.escape(description)
    address = f"{SITE}/{path}"
    (ROOT / path).write_text(
        f"""<!doctype html>
<!-- Made by tools/build_guides.py from content/guides/. Edit that instead. -->
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{address}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Memizer">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{address}">
  <meta property="og:image" content="{SITE}/{image}">
  <meta name="twitter:card" content="summary_large_image">
{icons}  <script type="application/ld+json">
{json.dumps(data, ensure_ascii=False, indent=2)}
  </script>
</head>
{header}{main}
{footer}""",
        encoding="utf-8",
    )


def crumbs(*steps):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": at, "name": name, "item": f"{SITE}/{path}"}
            for at, (name, path) in enumerate(steps, 1)
        ],
    }


def card(guide):
    return f"""      <a class="card guide" href="/{guide['path']}">
        <h3>{html.escape(guide['title'])}</h3>
        <p>{html.escape(guide['card'])}</p>
      </a>"""


def build(guide, guides):
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": guide["heading"],
                "description": guide["description"],
                "image": f"{SITE}/assets/screens/{guide['screen']}.webp",
                "dateModified": guide["updated"],
                "datePublished": guide.get("published", guide["updated"]),
                "inLanguage": "en",
                "mainEntityOfPage": f"{SITE}/{guide['path']}",
                "author": {
                    "@type": "Person",
                    "name": "Alien501",
                    "url": "https://github.com/Alien501",
                },
                "publisher": {
                    "@type": "Organization",
                    "name": "EscapeBranch",
                    "url": "https://github.com/escapebranch",
                },
                "about": {"@id": f"{SITE}/#app"},
            },
            crumbs(
                ("Memizer", ""), ("Guides", "guides/"), (guide["title"], guide["path"])
            ),
        ],
    }
    # The three that follow this one, going round.
    at = guides.index(guide)
    others = "\n".join(card(guides[(at + n) % len(guides)]) for n in (1, 2, 3))
    write(
        guide["path"],
        guide["title"],
        guide["description"],
        data,
        f"""<main class="page wrap" id="main">
  <p class="label"><a href="/guides/">Guides</a></p>
  <h1 class="guide-title">{html.escape(guide['heading'])}</h1>

  <div class="guide-layout">
    <article class="prose">
{markdown(guide['body'])}
      <div class="actions">
        <a class="button button-solid" href="/#download">Get Memizer, free</a>
      </div>
    </article>
    <div class="phone"><img src="/assets/screens/{guide['screen']}.webp" alt="{html.escape(guide['alt'])}" width="600" height="1300" loading="lazy" decoding="async"></div>
  </div>

  <section class="more">
    <h2>More guides</h2>
    <div class="grid">
{others}
    </div>
  </section>
</main>
""",
    )


def build_list(guides):
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": "Guides",
                "url": f"{SITE}/guides/",
                "hasPart": [
                    {"@type": "Article", "headline": g["heading"], "url": f"{SITE}/{g['path']}"}
                    for g in guides
                ],
            },
            crumbs(("Memizer", ""), ("Guides", "guides/")),
        ],
    }
    cards = "\n".join(card(guide) for guide in guides)
    write(
        "guides/index.html",
        "Guides: memes and WhatsApp stickers on Android",
        "Short, practical guides to making WhatsApp stickers, animated and with "
        "sound, and to organizing the memes on your Android phone.",
        data,
        f"""<main class="page wrap" id="main">
  <p class="label eyebrow">Guides</p>
  <h1 class="guide-title">Get more out of your memes.</h1>
  <p class="intro">Making WhatsApp stickers, and keeping a collection you can find things in.</p>
  <div class="grid">
{cards}
  </div>
</main>
""",
    )
    # The address people see has no index.html in it.
    page = ROOT / "guides/index.html"
    page.write_text(
        page.read_text(encoding="utf-8").replace("/guides/index.html", "/guides/"),
        encoding="utf-8",
    )


def build_sitemap(guides):
    pages = PAGES | {"guides/": max(g["updated"] for g in guides)}
    pages |= {guide["path"]: guide["updated"] for guide in guides}
    urls = "\n".join(
        f"  <url>\n    <loc>{SITE}/{path}</loc>\n    <lastmod>{date}</lastmod>\n  </url>"
        for path, date in pages.items()
    )
    (ROOT / "sitemap.xml").write_text(
        f"""<?xml version="1.0" encoding="UTF-8"?>
<!-- Made by tools/build_guides.py. -->
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    (ROOT / "guides").mkdir(exist_ok=True)
    guides = [read(slug) for slug in ORDER]
    for guide in guides:
        build(guide, guides)
    build_list(guides)
    build_sitemap(guides)
    print(f"Built {len(guides)} guides and sitemap.xml")
