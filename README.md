# memizer-web

The website for [Memizer](https://github.com/escapebranch/memizer), a
private meme vault for Android and an
[EscapeBranch](https://github.com/escapebranch) project. Live at
[memizer.alien501.in](https://memizer.alien501.in). Plain HTML, CSS and a few lines of JavaScript: no framework, no
build step. What is in this folder is what gets served.

```
index.html          the landing page
privacy.html        the privacy policy
404.html            shown for any address that does not exist
styles.css          the theme: EscapeBranch's house style
script.js           light/dark button, footer year, scroll reveal
version.json        what the app's "Check for updates" reads
robots.txt          tells crawlers what to index
sitemap.xml         the pages to index
site.webmanifest    name and icons for "Add to home screen"
assets/
  favicon.svg       browser tab icon
  icon-*.png        PNG icons, from the app's launcher icon
  logo.svg          the mark, for use elsewhere
  og.png            the card shown when a link to the site is shared
  fonts/            Uncut Sans (SIL Open Font License), served from here
  screens/          screenshots of the app
tools/
  check.py          checks links, structured data and version numbers
```

## Preview

```sh
python3 -m http.server 8000
# then open http://localhost:8000
```

Open it through a server, not as a file: `privacy.html` and `404.html` use
addresses that start at the site's root (`/styles.css`).

## Check

```sh
python3 tools/check.py
```

Runs on every push as well
([.github/workflows/check.yml](.github/workflows/check.yml)). It catches
links to files or anchors that do not exist, structured data that does not
parse, a FAQ that differs between the page and its structured data, and a
version number that differs between the page and `version.json`.

## Publishing a release of the app

The download buttons point at
`github.com/escapebranch/memizer/releases/latest/download/Memizer_*.apk`,
so they follow each release on their own and never need editing. They work
only once a release with those file names exists, so **publish the app's
release before publishing this site.**

For each new version, search `index.html` for `RELEASE:` and change:

1. **Version number**: in the Download section and in the structured data
   in `<head>` (`softwareVersion`).
2. **`version.json`**: the new version. Installed apps read this file when
   someone taps *Check for updates*, so change it last, once the release is
   up.
3. **`privacy.html`**: the policy and its date, if the app's permissions or
   network use changed.
4. **`sitemap.xml`**: `lastmod` for any page that changed.

Then run `python3 tools/check.py`.

## Pictures

`assets/screens/` and `assets/og.png` come from the app's repository, where
they are generated from the app itself (`tool/screenshots` and
`tool/make_banner.swift` there; its CONTRIBUTING.md explains). After the
app's look changes, regenerate them there and copy them here:
`docs/screenshots/*.png` scaled to 600 px wide, and `docs/banner.png` as
`assets/og.png`.

## Search and sharing

- Each page has a title, description and canonical address; `index.html`
  also has Open Graph and X tags for link previews, and structured data
  (`MobileApplication`, `FAQPage`) for search results.
- The questions in the visible FAQ and in the structured data must match
  word for word. `tools/check.py` enforces it.
- The site's address, `https://memizer.alien501.in`, is written out in the
  three pages, `robots.txt` and `sitemap.xml`. If the site moves, change
  them all.
- After the first publish, submit `sitemap.xml` in
  [Google Search Console](https://search.google.com/search-console) to be
  indexed sooner.

## Notes

- Dark is the default, as on the other EscapeBranch sites; the button in
  the top bar switches to light and the choice is remembered in the
  browser.
- The font is served from this site and there are no cookies or analytics;
  `privacy.html` says so, so keep it true. The only requests to other
  hosts are the developer's picture (GitHub) and the downloads (GitHub).
- `downloads/` holds APKs from before the move to GitHub releases. Nothing
  links to them any more.
