# memizer-web

The website for [Memizer](https://github.com/escapebranch/memizer), a
private meme vault for Android and an
[EscapeBranch](https://github.com/escapebranch) project. Live at
[memizer.alien501.in](https://memizer.alien501.in). Plain HTML, CSS and a few lines of JavaScript: no framework. What
is in this folder is what gets served; only the guides are generated.

```
index.html          the landing page
privacy.html        the privacy policy
404.html            shown for any address that does not exist
styles.css          the theme: EscapeBranch's house style
script.js           light/dark button, footer year, scroll reveal
version.json        what the app's "Check for updates" reads
robots.txt          tells crawlers what to index
sitemap.xml         the pages to index (made by build_guides.py)
guides/             how-to pages (made by build_guides.py; do not edit)
content/guides/     the text of those pages: edit this
site.webmanifest    name and icons for "Add to home screen"
assets/
  favicon.svg       browser tab icon
  icon-*.png        PNG icons, from the app's launcher icon
  logo.svg          the mark, for use elsewhere
  og.png            the card shown when a link to the site is shared
  fonts/            Uncut Sans (SIL Open Font License), served from here
  screens/          screenshots of the app
tools/
  build_guides.py   turns content/guides/ into guides/ and sitemap.xml
  check.py          checks links, structured data, versions and search basics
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
`docs/screenshots/*.png` as 600 px wide WebP
(`cwebp -q 82 -resize 600 1300 in.png -o out.webp`), and `docs/banner.png` as
`assets/og.png`.

## Guides

Each file in `content/guides/` is one page: a few `name: value` lines, then
text in simple Markdown. After changing one, or adding one to `ORDER` in the
script:

```sh
python3 tools/build_guides.py
python3 tools/check.py
```

Write a guide to answer something people really search for ("gif to whatsapp
sticker"), answer it fully even for someone who never installs the app, and
make sure every step matches the app. Thin pages made only to catch a search
do harm: search engines rank the whole site lower for them.

## Search and sharing

- `tools/check.py` holds every page to the basics: its own title (up to 60
  characters) and description (up to 160), one main heading, a canonical
  address, alternative text, and a place in the sitemap.
- The home page carries structured data for the app and the FAQ; each guide
  for an article and its breadcrumbs. The visible FAQ and the FAQ in the
  structured data must match word for word.
- The site's address, `https://memizer.alien501.in`, is written out in the
  pages, `robots.txt` and `tools/build_guides.py`. If the site moves, change
  them all.

Things only the site's owner can do, in order of effect:

1. Add the site to [Google Search Console](https://search.google.com/search-console)
   and [Bing Webmaster Tools](https://www.bing.com/webmasters), and submit
   `sitemap.xml` in both. Search Console then shows which searches bring
   people; write the next guide from that list.
2. Get links from places people already are: the GitHub repository's
   website field, AlternativeTo, Android app communities, a Play Store or
   F-Droid listing. New sites rank mostly on these.
3. Update guides when WhatsApp or the app changes, and their `updated` line.

## Notes

- Dark is the default, as on the other EscapeBranch sites; the button in
  the top bar switches to light and the choice is remembered in the
  browser.
- The font is served from this site and there are no cookies or analytics;
  `privacy.html` says so, so keep it true. The only requests to other
  hosts are the developer's picture (GitHub) and the downloads (GitHub).
- `downloads/` holds APKs from before the move to GitHub releases. Nothing
  links to them any more.
