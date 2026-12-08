"""Turn a saved product page from the old ubiksolution.com into the data a product page is built from.

    python3 -I tools/scrape_product.py saved-page.html https://ubiksolution.com/product/<slug>/ > tools/products/<slug>.json

The JSON holds: slug, source, name, short (name without pack size), sizes, highlights, overview, benefits
({t, d}), ingredients ({t, d}), how (steps), video, buy and the source image. Review it, then add anything the
old page lacks by hand (for example "badge"). tools/build_product.py turns every file in tools/products/ into a page.
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_shell import tcase

page, source = sys.argv[1], sys.argv[2]
s = open(page, encoding='utf-8', errors='replace').read()
s = re.sub(r'<(script|style)\b[^>]*>.*?</\1>', '', s, flags=re.S)

def text(h):
    h = re.sub(r'<br\s*/?>', ' ', h)
    h = re.sub(r'<[^>]+>', '', h)
    return re.sub(r'\s+', ' ', html.unescape(h).replace('\xa0', ' ')).strip()

def pair(li):
    """'<strong>Title</strong> – description' -> {t, d}; a plain item -> {t: '', d}"""
    m = re.match(r'\s*<strong[^>]*>(.*?)</strong>(.*)$', li, re.S)
    if not m: return {'t': '', 'd': text(li)}
    return {'t': text(m.group(1)).rstrip(':').strip(), 'd': re.sub(r'^[\s–—:-]+', '', text(m.group(2)))}

def sentence(t):
    t = t.strip()
    return t if not t or t[-1] in '.!?' else t + '.'

# the product block: from the title to the end of the section title
blk = re.search(r'<h2 class="title">(.*?)</h2>(.*?)<!-- section title end -->', s, re.S)
raw_title, body = text(blk.group(1)), blk.group(2)

# sizes, e.g. "70G & 200G", "(20G)", "150 ML"
up = raw_title.upper()
sizes = []
for n, u in re.findall(r'(\d+(?:\.\d+)?)\s*(GM|G|ML|MG|KG)\b', up):
    unit = {'GM': 'g', 'G': 'g', 'ML': 'ml', 'MG': 'mg', 'KG': 'kg'}[u]
    sizes.append(n + ' ' + unit)
name = re.sub(r'\(?\s*\d+(?:\.\d+)?\s*(?:GM|G|ML|MG|KG)\b\s*\)?', '', up, flags=re.I)
name = re.sub(r'(\s*[&/,]\s*)+$', '', re.sub(r'\(\s*\)', '', name)).strip()
name = tcase(name).replace('Facewash', 'Face Wash')

slug = source.rstrip('/').rsplit('/', 1)[-1]
short = tcase(re.sub(r'-?\d+(?:-\d+)?(?:gm|g|ml|mg)\b', '', slug).replace('-', ' ')).replace('Facewash', 'Face Wash').strip()

# split the block at its headings
parts = re.split(r'<h[34][^>]*>(.*?)</h[34]>', body, flags=re.S)
sec = {}
for i in range(1, len(parts), 2):
    sec[text(parts[i]).lower()] = parts[i + 1]
def items(h): return re.findall(r'<li\b[^>]*>(.*?)</li>', h, re.S)
def paras(h): return [t for t in (text(p) for p in re.findall(r'<p\b[^>]*>(.*?)</p>', h, re.S)) if t]
def find(*keys):
    for k, v in sec.items():
        if any(x in k for x in keys): return v
    return ''

hl = find('highlight')
ov = find('overview', 'description', 'about')
ing = find('ingredient')
data = {
    'slug': slug,
    'source': source,
    'name': name,
    'short': short,
    'sizes': sizes,
    'highlights': [text(li) for li in items(hl)],
    'overview': ' '.join(paras(ov)),
    'benefits': [pair(li) for li in items(ov)],
    'ingredients': [pair(li) for li in items(ing)],
}

# how to use: the list after the HOW TO USE heading, and its video
how = re.search(r'<h2[^>]*>\s*HOW TO USE\s*</h2>(.*?)</section>', s, re.S | re.I)
data['how'] = [sentence(text(li)) for li in items(how.group(1))] if how else []
vid = re.search(r'href="(https://(?:www\.)?youtube\.com/watch\?v=[\w-]+|https://youtu\.be/[\w-]+)"', how.group(1) if how else '')
data['video'] = vid.group(1) if vid else ''

buy = re.search(r'href="(https://(?:www\.)?mydermastore\.in/[^"]+)"', s)
data['buy'] = html.unescape(buy.group(1)) if buy else ''
img = re.search(r'data-large_image="([^"]+)"', s)
data['image_source'] = html.unescape(img.group(1)) if img else ''

json.dump(data, sys.stdout, ensure_ascii=False, indent=2)
print()
