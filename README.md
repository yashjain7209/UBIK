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

## Agentation (local feedback toolbar)
`index.html` loads the [Agentation](https://www.npmjs.com/package/agentation) toolbar only when the page is opened locally (`localhost`, `127.0.0.1` or a `file://` path), or when the URL has `?agentation` in it. Visitors to the published site never get it.

The toolbar is prebuilt into `assets/vendor/agentation.js` (React is bundled in, so no CDN is needed). To rebuild it after updating the package:

```bash
npm install
npm run build:agentation
```
