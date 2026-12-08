# UBIK Solutions Homepage

A single-page homepage for UBIK Solutions.

## Files
- `index.html`: the homepage (the immersive design). CSS and JavaScript are inline.
- `index-immersive.html`: redirects to `index.html`, so old links keep working.
- `index-classic.html`: the previous homepage, with the hero text left-aligned, kept for reference.
- `index-center.html`: the previous homepage with the hero text centered, kept for comparison.
- `assets/`: images, logos and videos the pages load.

## Running it
Open `index.html` in a browser, or serve the folder with any static server, for example:

```bash
python3 -m http.server 8000
```

The page loads the Manrope font from Google Fonts and GSAP, ScrollTrigger and Lenis from public CDNs, so it needs an internet connection for fonts and scroll animations.

## Publishing on GitHub Pages
In the repository, open Settings, then Pages, choose "Deploy from a branch", select `main` and `/ (root)`, and save. The site is then served at `https://<user>.github.io/<repo>/`.

## Agentation (feedback toolbar)
`index.html` and `products.html` load the [Agentation](https://www.npmjs.com/package/agentation) toolbar on computers with a mouse or trackpad, in three cases:

- in the Claude artifact preview of the site (the page can tell, because the viewer gives it `window.claude`);
- when the page is opened locally (`localhost`, `127.0.0.1` or a `file://` path);
- when the URL has `?agentation` in it.

Visitors to a published site (GitHub Pages, for example) never get it.

How to use it: click the round button at the bottom right, click anything on the page and type a note, then:

- **Copy** puts the notes on the clipboard to paste into a chat with Claude. If the browser blocks copying, a panel shows the notes to copy by hand.
- **Send** (only in the Claude artifact preview) posts the notes as a comment on the artifact and sends it to Claude, who replies in that comment thread. Notes longer than one comment allows are split into replies in the same thread. The first Send asks the viewer to let the page comment as them. If Claude cannot take the notes at that moment, the panel explains why and shows the notes to copy instead.

The toolbar and this wiring are prebuilt from `tools/agentation-entry.js` into `assets/vendor/agentation.js` (React is bundled in, so no CDN is needed). To rebuild it after changing the entry or updating the package:

```bash
npm install
npm run build:agentation
```
