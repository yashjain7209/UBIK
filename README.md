# UBIK Solutions Homepage

A single-page homepage for UBIK Solutions.

## Files
- `index.html`: the homepage (the immersive design). CSS and JavaScript are inline.
- `index-immersive.html`: redirects to `index.html`, so old links keep working.
- `index-classic.html`: the previous homepage, with the hero text left-aligned, kept for reference.
- `index-center.html`: the previous homepage with the hero text centered, kept for comparison.
- `products.html`: the product catalogue, with search and a filter for each concern.
- `product-<name>.html`: a page for one product (for now, Acmed Face Wash as the template).
- `assets/`: images, logos and videos the pages load.
- `tools/`: the scripts that build the product pages and the feedback toolbar (see below).

## Running it
Open `index.html` in a browser, or serve the folder with any static server, for example:

```bash
python3 -m http.server 8000
```

The page loads the Manrope font from Google Fonts and GSAP, ScrollTrigger and Lenis from public CDNs, so it needs an internet connection for fonts and scroll animations.

## Publishing on GitHub Pages
In the repository, open Settings, then Pages, choose "Deploy from a branch", select `main` and `/ (root)`, and save. The site is then served at `https://<user>.github.io/<repo>/`.

## Products page and product pages
Both are built from the homepage, so they share its header, footer, fonts and styles. After changing `index.html`, rebuild them:

```bash
python3 -I tools/build_products.py . tools/catalogue.json
python3 -I tools/build_product.py . tools/catalogue.json
```

- `tools/catalogue.json` lists every product by category (name, image, My Derma Store link), taken from ubiksolution.com.
- `tools/products/<name>.json` holds one product's page content: highlights, overview, benefits, key ingredients, how to use, video and buy link. Each file becomes `product-<name>.html`. On the Products page, that product's card then links to its page.
- `tools/scrape_product.py` makes such a file from a saved copy of the product's page on the old site:

```bash
python3 -I tools/scrape_product.py saved-page.html https://ubiksolution.com/product/<name>/ > tools/products/<name>.json
```

- `tools/site_shell.py` holds the pieces both builders share.
- A larger pack shot for a product page goes in `assets/products/hd/`, with the same file name as its card image.

## Agentation (feedback toolbar)
`index.html`, `products.html` and the product pages load the [Agentation](https://www.npmjs.com/package/agentation) toolbar on computers with a mouse or trackpad, in three cases:

- in the Claude artifact preview of the site (the page can tell, because the viewer gives it `window.claude`);
- when the page is opened locally (`localhost`, `127.0.0.1` or a `file://` path);
- when the URL has `?agentation` in it.

Visitors to a published site (GitHub Pages, for example) never get it.

How to use it: click the round button at the bottom right, click anything on the page and type a note, then:

- **Copy** puts the notes on the clipboard to paste into a chat with Claude. If the browser blocks copying, a panel shows the notes to copy by hand.
- **Send** (only in the Claude artifact preview) posts the notes as a comment on the artifact and sends it to Claude, who replies in that comment thread. Notes longer than one comment allows are split into replies in the same thread. The first Send asks the viewer to let the page comment as them. If Claude cannot take the notes at that moment, the panel explains why and shows the notes to copy instead. If only the first parts get through, the panel shows the missing parts to paste into the chat.

The toolbar and this wiring are prebuilt from `tools/agentation-entry.js` into `assets/vendor/agentation.js` (React is bundled in, so no CDN is needed). To rebuild it after changing the entry or updating the package:

```bash
npm install
npm run build:agentation
```
