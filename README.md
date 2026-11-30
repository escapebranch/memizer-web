# memizer-web

The landing page for Memizer. Plain HTML and CSS, no build step.

```
index.html          the page
styles.css          the theme (same tokens as the app's app_theme.dart)
assets/logo.svg     the mark, for use elsewhere (README, social cards)
assets/favicon.svg  browser tab icon
downloads/          put the released APK here
```

## Preview

```sh
python3 -m http.server 8000
# then open http://localhost:8000
```

## Before publishing

Search `index.html` for `EDIT:`. There are three places:

1. **Download facts**: version for the current release.
2. **Download button**: it points at `downloads/memizer.apk`. Copy the
   release build there under that name, or change the link.
3. **Developer block**: name, role and links are placeholders.

When the source opens up, replace the two "Soon" spots (hero button and the
box in the Developer section) with links to the repository.

## Notes

- Light and dark follow the visitor's system; the button in the top bar
  overrides it and the choice is remembered.
- The phone in the hero is drawn in CSS, not a screenshot. To use real
  screenshots, replace the `.phone` block.
- Fonts (Space Grotesk, Geist, Space Mono) load from Google Fonts.
