"""Build one page per product, product-<slug>.html, from tools/products/<slug>.json.

    python3 -I tools/build_product.py <repo>

Every page shares one shell, tools/product_shell.html: the approved Acmed Face Wash page (head, styles, header,
footer and scripts). Only the part between <main> and the footer is written here, in the same markup as that page.

- tools/products/<slug>.json holds what is specific to a product page: name, highlights, lead, benefits,
  ingredients, how to use and video (tools/scrape_product.py drafts it from the old site's page).
- tools/products.json (from UBIK's product sheets) gives each product's concern, pack sizes, photo and Buy link,
  the same data the Products page is built from. (Pack sizes come from the page's own file only where the sheet has none.)
- A larger pack shot for a product page goes in assets/products/hd/, with the same file name as its card image.

The script also sets, in products.html, which cards link to a product page.
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_shell import tcase, esc

repo = sys.argv[1]
T = os.path.join(repo, 'tools')
shell = open(os.path.join(T, 'product_shell.html'), encoding='utf-8').read()
MAIN_OPEN, FOOT_OPEN = '<main id="top" class="pd">', '<footer class="ftr" id="footer">'
pre, post = shell[:shell.index(MAIN_OPEN)], shell[shell.index(FOOT_OPEN):]
# the two small scripts that live inside the page body, taken from the shell so they stay identical
TAB_JS = re.search(r'(<script>\(function\(\)\{var t=document\.getElementById\(\'pdTabs\'\).*?</script>)', shell, re.S).group(1)
VID_JS = re.search(r'(<script>\(function\(\)\{var a=document\.getElementById\(\'pdVidBtn\'\).*?</script>)', shell, re.S).group(1)
VID_ID = re.search(r'youtube-nocookie\.com/embed/([\w-]+)\?', VID_JS).group(1)

D0 = json.load(open(os.path.join(T, 'products.json'), encoding='utf-8'))
DATA = os.path.join(T, 'products')
PAGES = {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(os.path.join(DATA, '*.json')))}
# a product whose old page had no content gets no page of its own (its card keeps its Buy link)
CONTENT = ('highlights', 'lead', 'benefits', 'ingredients', 'how')
EMPTY = sorted(s for s, d in PAGES.items() if not any(d.get(k) for k in CONTENT))
PAGES = {s: d for s, d in PAGES.items() if s not in EMPTY}
# a page is named after its data file unless the file sets "page" (used where the old site's URL name was misleading)
page_of = lambda slug: 'product-' + (PAGES[slug].get('page') or slug) + '.html'

# ---------- the catalogue, exactly as the Products page shows it (same rule as tools/build_products.py) ----------
UNIT_END = re.compile(r'\s*\d+(\.\d+)?\s*(gm|g|ml)$', re.I)
def pname(p):
    n = p['name'] if not p.get('not_in_sheet') else re.sub(r'\s*\(.*?\)', '', tcase(p['site_name']))
    if len(p['packs']) > 1: n = UNIT_END.sub('', n)
    return ' '.join(w[0].upper() + w[1:] if w[:1].islower() else w for w in n.split())
CONCERN = {c['id']: c for c in D0['concerns']}
PRODS = []
for p in D0['products']:
    PRODS.append({'n': pname(p), 'img': p.get('img') or 'assets/products/coming-soon-7-scaled.webp', 'c': p['concerns'], 't': p['type'],
                  'buy': p.get('buy', ''), 'site': p.get('site') or '', 'packs': p['packs']})
PRODS.sort(key=lambda p: p['n'].lower())
BY_SITE = {p['site']: p for p in PRODS if p['site']}

ARW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3h8v8M13 3L3 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
TICK = '<svg viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg>'   # the UBIK arrow
CHECK = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 8.5l3 3 6-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
DOTS = '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.6" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="5.6" cy="6.4" r="1.1" fill="currentColor"/><circle cx="10.4" cy="7" r="1.1" fill="currentColor"/><circle cx="7.4" cy="10.6" r="1.1" fill="currentColor"/></svg>'
LEAF = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M13 3c-6 0-9.5 3-9.5 7.5 0 1.2.3 2.1.8 2.8.7.5 1.6.7 2.7.7C11.5 14 13 9 13 3z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M3 13.5L9.5 7" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'
MARK = '<svg class="mk" viewBox="94.25 558.167 184.583 185.833" aria-hidden="true"><use href="#compass"/></svg>'
CH_L = '<svg class="l" viewBox="94 612 53 78" aria-hidden="true"><use href="#ch-l"/></svg>'
CH_R = '<svg class="r" viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg>'
GO_R = '<svg viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg>'
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L7.5 3.64A1 1 0 0 0 6 4.5z"/></svg>'


def card(p, cat):
    img = '<span class="ph"><img src="' + esc(p['img']) + '" alt="' + esc(p['n']) + '" loading="lazy" decoding="async"></span>'
    head = img + '<span class="ct">' + esc(CONCERN[cat]['n']) + '</span><h3>' + esc(p['n']) + '</h3>'
    if p['site'] in PAGES:
        return '<a class="pp-card" href="' + page_of(p['site']) + '">' + head + '<span class="go">View product' + ARW + '</span></a>'
    if p['buy']:
        return ('<a class="pp-card" href="' + esc(p['buy']) + '" target="_blank" rel="noopener">' + head
                + '<span class="go"><span class="gl">Buy on My Derma Store</span><span class="gs">Buy online</span>' + ARW + '</span></a>')
    return '<div class="pp-card">' + head + '<span class="go rx">Available on prescription</span></div>'


def hd_image(card_img):
    """the large pack shot if one was made (assets/products/hd/), else the card image"""
    hd = os.path.join('assets', 'products', 'hd', os.path.basename(card_img))
    return hd if os.path.exists(os.path.join(repo, hd)) else card_img


def video_id(url):
    m = re.search(r'(?:v=|youtu\.be/|/embed/|/shorts/)([\w-]{6,})', url or '')
    return m.group(1) if m else ''


def pack(s):
    """a pack size from the product sheet as a label: '70g' -> '70 g', '10 Tablets' -> '10 tablets'; '' if it is not a plain size"""
    s = s.strip().lower()
    m = re.fullmatch(r'(\d+(?:\.\d+)?)\s*(gm|g|ml|mg|kg|l)', s)
    if m: return m.group(1) + ' ' + {'gm': 'g'}.get(m.group(2), m.group(2))
    m = re.fullmatch(r'(\d+(?:\s*\+\s*\d+)?)\s*(tablet|capsule|kit|unit|pc|pad)s?', s)
    if m: return m.group(1).replace(' ', '') + ' ' + m.group(2) + ('' if m.group(1) == '1' else 's')
    return ''


def pack_sizes(p, d):
    """the sheet's pack sizes, smallest first (the same ones the Products page shows); the old page's where the sheet has none"""
    sheet = [pack(s) for s in p['packs']]
    if sheet and all(sheet):
        num = lambda s: float(re.match(r'[\d.]+', s).group(0))
        return sorted(sheet, key=num)
    return d.get('sizes') or []


def build(slug, d):
    p = BY_SITE.get(slug)
    assert p, 'not in tools/products.json: ' + slug
    cat = p['c'][0]
    catn, group = CONCERN[cat]['n'], CONCERN[cat]['g']
    big = hd_image(p['img'])
    name = d['name']
    short = d.get('short') or name   # one name across the page; "short" only where the full name is long
    first, _, rest = name.partition(' ')
    h1 = '<em>' + esc(first) + '</em> ' + esc(rest) if rest else '<em>' + esc(name) + '</em>'
    buy = p['buy'] or d.get('buy', '')
    has = lambda k: bool(d.get(k))
    sizes_list = pack_sizes(p, d)
    # the benefits heading: "for your skin / hair / lips", or plain "What it does." for anything taken by mouth;
    # a data file can set "whom" itself ("skin", "hair", "lips" or "" for the plain heading)
    if 'whom' in d: about = d['whom']
    elif p['t'] in ('tablet', 'capsule'): about = ''
    elif group == 'hair' or p['t'] == 'shampoo': about = 'hair'
    elif cat == 'lip-care': about = 'lips'
    else: about = 'skin'
    whom = 'your ' + about + '.' if about else ''

    tabs = [(k, t) for k, t in (('benefits', 'Benefits'), ('ingredients', 'Ingredients'), ('how', 'How to use')) if has(k)]
    others = [q for q in PRODS if cat in q['c'] and q['site'] != slug]
    if others: tabs.append(('more', 'More in ' + catn))

    sizes = ''.join('<b>' + esc(s) + '</b>' for s in sizes_list)
    hls = d.get('highlights', [])
    if any(t.endswith('.') for t in hls) and not all(t.endswith('.') for t in hls): hls = [t[:-1] if t.endswith('.') and '. ' not in t else t for t in hls]   # some with a full stop, some without: none
    hl = ''.join('<li><i>' + TICK + '</i><span>' + esc(t) + '</span></li>' for t in hls)
    if buy:
        acts = ('<div class="pd-acts" id="pdActs"><a class="btn-arrow" href="' + esc(buy) + '" target="_blank" rel="noopener"><span class="b">Buy on My Derma Store</span>'
                + GO_R + '</a>' + ('<a class="btn-brk" href="#how">' + CH_L + 'How to use' + CH_R + '</a>' if has('how') else '') + '</div>')
    else:
        acts = ('<div class="pd-acts" id="pdActs"><a class="btn-brk" href="#how">' + CH_L + 'How to use' + CH_R + '</a></div>' if has('how') else '<span id="pdActs"></span>')
    badge = '<figcaption class="pd-badge">' + CHECK + esc(d['badge']) + '</figcaption>' if has('badge') else ''

    hero = f'''<section class="pd-hero" aria-labelledby="pdTitle">
  <div class="wrap">
    <nav class="pd-crumbs" aria-label="Breadcrumb"><ol><li><a href="index.html">Home</a></li><li><a href="products.html">Products</a></li><li><a href="products.html#{cat}">{esc(catn)}</a></li><li><span aria-current="page">{esc(short)}</span></li></ol></nav>
    <div class="pd-top">
      <figure class="pd-stage"><img src="{esc(big)}" alt="{esc(name)} pack" width="800" height="1000" fetchpriority="high" decoding="async">{badge}</figure>
      <div class="pd-info">
        <a class="pp-eyebrow" href="products.html#{cat}">{DOTS}{esc(catn)}</a>
        <h1 class="pd-h1" id="pdTitle">{h1}</h1>
        {'<p class="pd-lead">' + esc(d['lead']) + '</p>' if has('lead') else ''}
        {'<div class="pd-sizes"><span>' + ('Pack sizes' if len(sizes_list) > 1 else 'Pack size') + '</span>' + sizes + '</div>' if sizes else ''}
        {'<h2 class="pd-k">Product highlights</h2><ul class="pd-hl">' + hl + '</ul>' if hl else ''}
        {acts}
      </div>
    </div>
  </div>
</section>
'''
    nav = ''
    if tabs:
        mini = ('<div class="pd-mini"><img src="' + esc(p['img']) + '" alt="" width="40" height="40"><span>' + esc(short) + '</span>'
                '<a class="btn-arrow" href="' + esc(buy) + '" target="_blank" rel="noopener" tabindex="-1"><span class="b">Buy</span>' + GO_R + '</a></div>') if buy else ''
        nav = ('<div class="pd-nav" id="pdNav"><div class="wrap"><div class="pd-tabwrap"><button type="button" class="pd-tarr" id="pdTL" aria-label="Scroll sections left" hidden>'
               '<svg viewBox="94 612 53 78" aria-hidden="true"><use href="#ch-l"/></svg></button><nav class="pd-tabs" id="pdTabs" aria-label="On this page">'
               + ''.join('<a href="#' + k + '">' + esc(t) + '</a>' for k, t in tabs)
               + '</nav><button type="button" class="pd-tarr" id="pdTR" aria-label="Scroll sections right" hidden>' + GO_R + '</button></div>' + TAB_JS + mini + '</div></div>\n')

    secs = ''
    if has('benefits'):
        items = ''.join('<li class="rv"><span class="n">' + f'{i + 1:02d}' + '</span>' + ('<h3>' + esc(b['t']) + '</h3>' if b.get('t') else '')
                        + '<p>' + esc(b['d']) + '</p></li>' for i, b in enumerate(d['benefits']))
        head = 'What it does for <em>' + whom + '</em>' if whom else 'What it <em>does.</em>'
        secs += f'''<section class="pd-sec" id="benefits" aria-labelledby="pdBen">
  <div class="wrap">
    <div class="pd-head"><h2 class="pp-h2" id="pdBen">{head}</h2></div>
    <ol class="pd-ben">{items}</ol>
  </div>
</section>
'''
    if has('ingredients'):
        described = any(x.get('d') for x in d['ingredients'])
        items = ''.join('<li class="rv"><b>' + esc(x['t']) + '</b>' + ('<span>' + esc(x['d'].rstrip('.') + '.') + '</span>' if x.get('d') else '') + '</li>' for x in d['ingredients'])
        intro = ('What goes into ' + esc(short) + ', and what each ingredient does' + (' for ' + whom if whom else '.')) if described else 'What goes into ' + esc(short) + '.'
        secs += f'''<section class="pd-sec" id="ingredients" aria-labelledby="pdIng">
  <div class="wrap"><div class="pd-ing{'' if described or len(d['ingredients']) < 9 else ' names'}">
    {MARK}
    <div class="hd"><span class="ic">{LEAF}</span><h2 id="pdIng">Key <em>ingredients.</em></h2><p>{intro}</p></div>
    <ol>{items}</ol>
  </div></div>
</section>
'''
    if has('how'):
        steps = ''.join('<li class="rv"><p>' + esc(t) + '</p></li>' for t in d['how'])
        video, vid = '', video_id(d.get('video'))
        if vid:
            video = (f'<button type="button" class="pd-video" aria-label="Play the how to use {esc(short)} video" aria-haspopup="dialog" id="pdVidBtn">'
                     f'<img src="{esc(big)}" alt="" loading="lazy" decoding="async"><span class="play">{PLAY}</span>'
                     '<span class="cap"><b>Watch how to use it</b><i>Tap to play the video</i></span></button>'
                     f'<dialog class="vid" id="pdVid" aria-label="How to use {esc(short)} video"><button type="button" class="x" id="pdVidX" aria-label="Close video">×</button>'
                     f'<div style="position:relative;aspect-ratio:16/9;width:100%"><iframe id="pdVidF" title="How to use {esc(short)}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen style="position:absolute;inset:0;width:100%;height:100%;border:0"></iframe></div></dialog>'
                     + VID_JS.replace('/embed/' + VID_ID + '?', '/embed/' + vid + '?'))
        secs += f'''<section class="pd-sec" id="how" aria-labelledby="pdHow">
  <div class="wrap">
    <div class="pd-head"><h2 class="pp-h2" id="pdHow">How to <em>use.</em></h2></div>
    <div class="pd-how{'' if video else ' solo'}">{video}<ol class="pd-steps">{steps}</ol></div>
  </div>
</section>
'''
    if others:
        n = len(others)
        secs += f'''<section class="pd-sec" id="more" aria-labelledby="pdMore">
  <div class="wrap">
    <div class="pp-head">
      <div><h2 class="pp-h2" id="pdMore">More in <em>{esc(catn)}.</em></h2><p class="pp-sub">{n} more {'product' if n == 1 else 'products'} for the same concern.</p></div>
      <div class="pp-arrows"><button type="button" id="pdPrev" aria-label="Previous products"><svg viewBox="94 612 53 78" aria-hidden="true"><use href="#ch-l"/></svg>Prev</button><button type="button" id="pdNext" aria-label="Next products">Next{GO_R}</button></div>
    </div>
    <div class="pd-rail pp-rail" id="pdRail">{''.join(card(o, cat) for o in others)}</div>
    <div class="pd-all"><a class="btn-brk" href="products.html#{cat}">{CH_L}All {esc(catn)} products{CH_R}</a></div>
  </div>
</section>
'''
    cta = f'''<section class="pp-cta" aria-labelledby="ppDoc">
  <div class="wrap"><div class="box">
    {MARK}
    <div><h2 id="ppDoc">Looking for more? <em>Explore the full range.</em></h2><p>Browse every UBIK product by therapy area, from acne and pigmentation to hair, psoriasis and anti-ageing.</p></div>
    <div class="acts"><a class="btn-brk" href="products.html">{CH_L}All products{CH_R}</a></div>
  </div></div>
</section>
'''
    bb = ('<div class="pd-bb" id="pdBB"><img src="' + esc(p['img']) + '" alt="" width="44" height="44"><div><b>' + esc(short) + '</b>'
          + ('<span>' + ' · '.join(esc(s) for s in sizes_list) + '</span>' if sizes_list else '') + '</div>'
          '<a class="btn-arrow" href="' + esc(buy) + '" target="_blank" rel="noopener"><span class="b">Buy</span>' + GO_R + '</a></div>\n') if buy else ''

    # the section nav sticks only while these sections scroll by, not over the closing band and footer
    main = MAIN_OPEN + '\n' + hero + '<div class="pd-body">\n' + nav + secs + '</div>\n' + cta + '</main>\n' + bb

    desc = d.get('lead') or (d['highlights'][0] if has('highlights') else name)
    ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': name, 'image': big, 'category': catn, 'description': desc}
    head = pre
    head = re.sub(r'<title>.*?</title>', lambda m: '<title>' + esc(short + ' | ' + catn + ' | UBIK Solutions') + '</title>', head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', lambda m: '<meta name="description" content="' + esc(desc) + '">', head, count=1)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>', head, count=1, flags=re.S)
    out = head + main + post
    open(os.path.join(repo, page_of(slug)), 'w', encoding='utf-8').write(out)
    return len(out), len(others)


total = 0
for slug, d in PAGES.items():
    size, rel = build(slug, d); total += size
print(len(PAGES), 'product pages,', total // 1024, 'KB in all')
for s_ in EMPTY:
    f = os.path.join(repo, 'product-' + s_ + '.html')
    if os.path.exists(f): os.remove(f)
if EMPTY: print('no page (the old page had no content):', ', '.join(EMPTY))

# ---------- Products page: cards of products that have a page link to it ----------
pp = os.path.join(repo, 'products.html')
s = open(pp, encoding='utf-8').read()
m = re.search(r'(<script type="application/json" id="ppData">)(.*?)(</script>)', s, re.S)
D = json.loads(m.group(2).replace('<\\/', '</'))
assert len(D['prods']) == len(PRODS) and all(a['n'] == b['n'] and a['img'] == b['img'] for a, b in zip(D['prods'], PRODS)), 'products.html and tools/products.json differ'
n = 0
for a, b in zip(D['prods'], PRODS):
    a.pop('u', None)
    if b['site'] in PAGES: a['u'] = page_of(b['site']); n += 1
s = s[:m.start(2)] + json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + s[m.end(2):]
open(pp, 'w', encoding='utf-8').write(s)
print('products.html:', n, 'of', len(PRODS), 'cards link to a product page')
