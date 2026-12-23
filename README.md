# UBIK Solutions Homepage

A single-page homepage for UBIK Solutions.

## Files
- `index.html`: the homepage (the immersive design). CSS and JavaScript are inline.
- `index-immersive.html`: redirects to `index.html`, so old links keep working.
- `index-classic.html`: the previous homepage, with the hero text left-aligned, kept for reference.
- `index-center.html`: the previous homepage with the hero text centered, kept for comparison.
- `products.html`: the product catalogue, with search and a filter for each concern.
- `careers.html`, `partners.html`, `global-presence.html`, `investors.html`, `news.html`: the company pages. Their text comes from the old website; photos and PDFs are in `assets/careers`, `assets/partners`, `assets/investors` and `assets/news`. Each news story has its own address, such as `news.html#diwali`.
- `product-<name>.html`: a page for each product (197 pages).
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
- `products.html` is the product catalogue. Its product list is the JSON in its `ppData` script, made from `tools/products.json` (UBIK's product sheets: concerns, types, companies, pack sizes) with photos and Buy links from the old site.
- `product-<name>.html` is one product's page. All of them are built by one script:

```bash
python3 -I tools/build_product.py .
```

- `tools/product_shell.html` is the shell every product page shares: the approved Acmed Face Wash page (head, styles, header, footer, scripts). To change the look of all product pages, change this file and rebuild.
- Before rebuilding: the client's corrections were made by hand in `products.html` and in 7 product pages (360 Block, Acitinext 25mg, Epishine Face Wash 70ml and 200ml, Ethinib, Ethitar Soap, Psoranext 50mg). Put them in `tools/products.json` and `tools/products/` first, or the rebuild undoes them.
- `tools/products/<name>.json` holds one product's page content: name, pack sizes, highlights, lead, benefits, key ingredients, how to use and video. The wording comes from the product's page on ubiksolution.com. Each file becomes `product-<name>.html`, and that product's card on the Products page then links to it. A file with no content (the old page was empty) gets no page.
- `tools/scrape_product.py` drafts such a file from a saved copy of the product's page on the old site; the draft needs a review (it has no `lead` and misses ingredients):

```bash
python3 -I tools/scrape_product.py saved-page.html https://ubiksolution.com/product/<name>/ > tools/products/<name>.json
```

- A larger pack shot for a product page goes in `assets/products/hd/`, with the same file name as its card image.
- `tools/build_products.py` and `tools/site_shell.py` are the original generator of `products.html`. The page has been refined by hand since, so do not run it over the current file.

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
