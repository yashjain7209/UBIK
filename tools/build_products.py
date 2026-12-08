"""Build products.html from the homepage's shell (styles, icon sprite, header, footer) plus the catalogue scraped from ubiksolution.com."""
import json, re, sys, html, os
repo, cats_json = sys.argv[1], sys.argv[2]
src = open(os.path.join(repo, 'index.html'), encoding='utf-8').read()
cats = json.load(open(cats_json))

# ---------- shell pieces from the homepage ----------
head_base = src[:src.index('</style></head><body>') + len('</style></head><body>')]
styles = ''.join(re.findall(r'<style[^>]*>.*?</style>', src[len(head_base):], re.S))
sprite = re.search(r'<svg width="0" height="0" style="position:absolute" aria-hidden="true">.*?</svg>\n', src, re.S).group(0)
header = re.search(r'<header class="hdr" id="hdr">.*?</header>', src, re.S).group(0)
footer = re.search(r'<footer class="ftr" id="footer">.*?</footer>', src, re.S).group(0)
expand = re.search(r'  /\* Expand icon references.*?u\.remove\(\);\n  \}\);\n', src, re.S).group(0)
glass = re.search(r'<script>\s*/\* glass header.*?</script>', src, re.S).group(0)
agentation = re.search(r'<script>\s*/\* Agentation feedback toolbar.*?</script>', src, re.S).group(0)

def relink(h):
    # in-page anchors of the homepage now point back to it; footer anchors stay on this page
    return re.sub(r'(<a\b[^>]*?\bhref=)"#(?!footer")([\w-]+)"', r'\1"index.html#\2"', h)
header = relink(header)
header = header.replace('<a class="logo" href="index.html#top"', '<a class="logo" href="index.html"')
# add Products to the main and mobile nav, marked as the current page
if 'products.html' in header:
    header = header.replace('<a href="products.html">Products</a>', '<a href="products.html" aria-current="page">Products</a>')
else:
    header = header.replace('<a href="index.html#brands">Our Brands</a>\n    </nav>',
                            '<a href="index.html#brands">Our Brands</a><a href="products.html" aria-current="page">Products</a>\n    </nav>', 1)
    header = header.replace('<a href="index.html#brands">Our Brands</a><a href="index.html#derm">Doctor Portal</a>',
                            '<a href="index.html#brands">Our Brands</a><a href="products.html" aria-current="page">Products</a><a href="index.html#derm">Doctor Portal</a>', 1)
assert header.count('products.html" aria-current') == 2, 'nav insert failed'
footer = relink(footer).replace('<a class="ftr-logo ftr-logo-top" href="index.html#top"', '<a class="ftr-logo ftr-logo-top" href="index.html"')
if 'products.html' not in footer:
    footer = footer.replace('<li><a href="index.html#brands">Our Brands</a></li>', '<li><a href="index.html#brands">Our Brands</a></li><li><a href="products.html">Products</a></li>', 1)

# ---------- catalogue ----------
NAMES = {'baby-care': 'PediEthix Baby Care', 'trichoexito': 'TrichoExito', 'skin-brightening-lightening': 'Skin Brightening'}
UP = {'SPF', 'IP', 'PA', 'UV', 'UVA', 'UVB', 'AHA', 'BHA', 'HCL', 'DM', 'XL', 'AC', 'BB', 'CC', 'Q10', 'AM', 'PM', 'KT', 'MD', 'SR', 'OD', 'II', 'III', 'TX', 'AZ', 'NF', 'HA', 'C', 'E', 'B12', 'D3', 'K2', 'LS', 'EX', 'IT', 'XR', 'FC', 'SP', 'HC', 'SA', 'LA', 'GA', 'KA', 'MR', 'DS', 'A2'}
def tcase(n):
    n = html.unescape(n).replace('’', "'").strip()
    out = []
    for w in re.split(r'(\s+|[(),/&+-])', n):
        if not w or w.isspace() or re.fullmatch(r'[(),/&+-]', w): out.append(w); continue
        u = w.upper()
        if u in UP or re.fullmatch(r'PA\++', u): out.append(u)
        elif re.fullmatch(r'\d+(\.\d+)?(G|GM|ML|MG|MCG|KG|L|IU|%)', u): out.append(re.sub(r'(GM|G)$', 'g', re.sub(r'ML$', 'ml', re.sub(r'MG$', 'mg', re.sub(r'MCG$', 'mcg', re.sub(r'IU$', ' IU', u))))))
        elif u in ('G', 'GM'): out.append('g')
        elif u == 'ML': out.append('ml')
        elif u == 'MG': out.append('mg')
        elif re.match(r'\d', w): out.append(w.lower())
        else: out.append(w[:1].upper() + w[1:].lower())
    s = ''.join(out)
    return re.sub(r'\s+', ' ', s)

C, P, byurl = [], [], {}
for i, c in enumerate(cats):
    name = NAMES.get(c['slug'], c['name'])
    C.append({'id': c['slug'], 'n': name, 'img': c['coverLocal']})
    for p in c['products']:
        if p['url'] in byurl:
            if c['slug'] not in byurl[p['url']]['c']: byurl[p['url']]['c'].append(c['slug'])
            continue
        q = {'n': tcase(p['name']), 'img': p['imgLocal'], 'c': [c['slug']], 'buy': p.get('buy', '')}
        byurl[p['url']] = q; P.append(q)
for c in C: c['k'] = sum(1 for p in P if c['id'] in p['c'])
P.sort(key=lambda p: p['n'].lower())
data = json.dumps({'cats': C, 'prods': P}, ensure_ascii=False, separators=(',', ':'))
nP, nC = len(P), len(C)

hero_imgs = [c['img'] for c in C if c['id'] in ('anti-acne', 'hair-care', 'sun-protection')]

page_css = r'''<style>
/* ---------- Products page ---------- */
:root{--pp-hdr:66px}
body.pp{background:#fff}
.hdr .main nav a[aria-current="page"]{color:var(--red)!important;background:rgba(237,22,81,.09)}
.hdr.solid.on-dark:not(.open) .main nav a[aria-current="page"]{color:#fff!important;background:rgba(255,255,255,.14)}
.pp main{display:block}
@media (min-width:1081px) and (max-width:1240px){.hdr .main nav{gap:20px}.hdr .main .wrap{gap:24px}}
.pp-eyebrow{display:inline-flex;align-items:center;gap:10px;font-size:13px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--red)}
.pp-eyebrow svg{width:12px;height:12px;fill:currentColor}
/* hero */
.pp-hero{padding:calc(66px + clamp(36px,5vw,72px)) 0 clamp(32px,4vw,56px)}
.pp-hero .wrap{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:clamp(32px,5vw,80px);align-items:center}
.pp-h1{margin:18px 0 0;font-size:clamp(44px,5.4vw,88px);line-height:.98;letter-spacing:-.04em;font-weight:700;color:var(--ink)}
.pp-h1 em{font-style:normal;color:var(--red)}
.pp-lead{margin:22px 0 0;font-size:var(--fs-body,17px);line-height:1.6;color:#5f5f5f;max-width:50ch}
.pp-search{display:block;position:relative;margin-top:32px;max-width:520px}
.pp-search input{width:100%;box-sizing:border-box;height:58px;border-radius:999px;border:1px solid #e2e2e2;background:#f6f6f6;padding:0 22px 0 54px;font:500 16px/1 var(--font,Manrope),sans-serif;color:var(--ink);outline:0;transition:border-color .25s,background-color .25s,box-shadow .25s}
.pp-search input::placeholder{color:#9a9a9a}
.pp-search input:focus{background:#fff;border-color:var(--red);box-shadow:0 0 0 4px rgba(237,22,81,.12)}
.pp-search svg{position:absolute;left:22px;top:50%;width:18px;height:18px;transform:translateY(-50%);fill:none;stroke:#8a8a8a;stroke-width:2;stroke-linecap:round}
.pp-facts{display:flex;flex-wrap:wrap;gap:clamp(20px,3vw,44px);margin:30px 0 0;padding:0;list-style:none}
.pp-facts li{display:flex;flex-direction:column;gap:4px}
.pp-facts b{font-size:clamp(26px,2.4vw,36px);font-weight:600;letter-spacing:-.03em;line-height:1;color:var(--ink)}
.pp-facts b i{font-style:normal;color:var(--red)}
.pp-facts span{font-size:14px;color:#7a7a7a}
.pp-mosaic{display:grid;grid-template-columns:1.1fr 1fr;grid-template-rows:1fr 1fr;gap:clamp(10px,1.2vw,16px);aspect-ratio:1/1;max-height:620px}
.pp-mosaic figure{margin:0;border-radius:20px;overflow:hidden;background:#f2f2f2;position:relative}
.pp-mosaic figure:first-child{grid-row:1/3}
.pp-mosaic img{width:100%;height:100%;object-fit:cover;display:block;transform:scale(1.04);transition:transform 1.4s cubic-bezier(.2,.7,.2,1)}
.pp-mosaic figure:hover img{transform:scale(1.08)}
.pp-mosaic figcaption{position:absolute;left:12px;bottom:12px;padding:7px 12px;border-radius:999px;background:rgba(255,255,255,.92);font-size:13px;font-weight:600;color:var(--ink)}
/* concern rail */
.pp-sec{padding:clamp(32px,4vw,56px) 0 clamp(16px,2vw,24px)}
.pp-head{display:flex;align-items:flex-end;justify-content:space-between;gap:24px}
.pp-h2{margin:0;font-size:var(--fs-h2,clamp(30px,3.4vw,52px));line-height:1.06;letter-spacing:-.03em;font-weight:700;color:var(--ink)}
.pp-h2 em{font-style:normal;color:var(--red)}
.pp-sub{margin:12px 0 0;font-size:16px;line-height:1.55;color:#6d6d6d;max-width:56ch}
.pp-arrows{display:flex;gap:22px}
.pp-arrows button{all:unset;cursor:pointer;display:inline-flex;align-items:center;gap:8px;font-size:13px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--red);transition:opacity .25s}
.pp-arrows button[disabled]{opacity:.3;cursor:default}
.pp-arrows svg{width:9px;height:13px;fill:currentColor}
.pp-arrows button:focus-visible{outline:3px solid var(--red);outline-offset:4px;border-radius:4px}
.pp-rail{display:flex;gap:clamp(12px,1.4vw,20px);margin-top:clamp(24px,3vw,40px);overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding-bottom:4px;margin-right:calc(50% - 50vw);padding-right:max(32px,var(--gut-r));scroll-padding-left:0}
.pp-rail::-webkit-scrollbar{display:none}
.pp-cat{all:unset;box-sizing:border-box;cursor:pointer;flex:0 0 clamp(200px,19vw,256px);scroll-snap-align:start;display:flex;flex-direction:column}
.pp-cat .ph{position:relative;aspect-ratio:4/5;border-radius:20px;overflow:hidden;background:#f2f2f2}
.pp-cat img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .9s cubic-bezier(.2,.7,.2,1)}
.pp-cat .ph::after{content:"";position:absolute;inset:0;border-radius:inherit;box-shadow:inset 0 0 0 0 var(--red);transition:box-shadow .35s ease}
.pp-cat:hover img{transform:scale(1.05)}
.pp-cat.on .ph::after{box-shadow:inset 0 0 0 3px var(--red)}
.pp-cat .k{position:absolute;right:12px;top:12px;min-width:30px;height:30px;padding:0 9px;box-sizing:border-box;border-radius:999px;background:rgba(255,255,255,.94);display:grid;place-items:center;font-size:13px;font-weight:700;color:var(--ink)}
.pp-cat .n{margin-top:14px;font-size:17px;font-weight:600;letter-spacing:-.01em;color:var(--ink);transition:color .25s}
.pp-cat:hover .n,.pp-cat.on .n{color:var(--red)}
.pp-cat:focus-visible .ph{outline:3px solid var(--red);outline-offset:3px}
/* catalogue */
.pp-cat-sec{padding-top:0;margin-top:clamp(24px,3vw,40px)}
.pp-bar{position:sticky;top:var(--pp-hdr);z-index:20;background:rgba(255,255,255,.9);-webkit-backdrop-filter:saturate(1.4) blur(14px);backdrop-filter:saturate(1.4) blur(14px);border-bottom:1px solid transparent;transition:border-color .3s}
.pp-bar.stuck{border-bottom-color:#ececec}
.pp-bar .wrap{display:flex;align-items:center;gap:16px;padding-top:14px;padding-bottom:14px}
.pp-chips{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;flex:1;min-width:0;-webkit-mask-image:linear-gradient(90deg,#000 92%,transparent);mask-image:linear-gradient(90deg,#000 92%,transparent);padding-right:40px}
.pp-chips::-webkit-scrollbar{display:none}
.pp-chip{all:unset;cursor:pointer;flex:none;display:inline-flex;align-items:center;gap:8px;padding:9px 15px;border-radius:999px;border:1px solid #e4e4e4;font-size:14px;font-weight:500;color:#3a3a3a;white-space:nowrap;transition:background-color .25s,border-color .25s,color .25s}
.pp-chip i{font-style:normal;font-size:12px;color:#9a9a9a;transition:color .25s}
.pp-chip:hover{border-color:var(--ink);color:var(--ink)}
.pp-chip[aria-pressed="true"]{background:var(--ink);border-color:var(--ink);color:#fff}
.pp-chip[aria-pressed="true"] i{color:rgba(255,255,255,.6)}
.pp-chip:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.pp-sort{flex:none;position:relative}
.pp-sort select{appearance:none;-webkit-appearance:none;height:40px;border-radius:999px;border:1px solid #e4e4e4;background:#fff;padding:0 36px 0 16px;font:500 14px var(--font,Manrope),sans-serif;color:var(--ink);cursor:pointer}
.pp-sort::after{content:"";position:absolute;right:16px;top:50%;width:6px;height:6px;border-right:1.6px solid var(--ink);border-bottom:1.6px solid var(--ink);transform:translateY(-70%) rotate(45deg);pointer-events:none}
.pp-meta{display:flex;align-items:baseline;justify-content:space-between;gap:16px;margin-top:clamp(24px,3vw,36px)}
.pp-meta h2{margin:0;font-size:clamp(24px,2.2vw,32px);font-weight:700;letter-spacing:-.025em;color:var(--ink)}
.pp-meta p{margin:0;font-size:14px;color:#7a7a7a}
.pp-meta button{all:unset;cursor:pointer;font-size:14px;font-weight:600;color:var(--red)}
.pp-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(12px,1.4vw,20px);margin-top:20px}
.pp-card{display:flex;flex-direction:column;background:#f6f6f6;border-radius:20px;padding:clamp(14px,1.2vw,18px);color:var(--ink);text-decoration:none;transition:background-color .45s cubic-bezier(.4,0,.2,1);animation:ppIn .6s cubic-bezier(.2,.7,.2,1) both}
@keyframes ppIn{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.pp-card .ph{position:relative;aspect-ratio:1/1;border-radius:14px;background:#fff;overflow:hidden}
.pp-card .ph img{position:absolute;left:10%;top:10%;width:80%;height:80%;object-fit:contain;transition:transform .7s cubic-bezier(.2,.7,.2,1)}
.pp-card .ct{display:inline-flex;align-items:center;gap:7px;margin-top:14px;font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#8a8a8a}
.pp-card .ct::before{content:"";width:6px;height:6px;border-radius:50%;background:var(--red)}
.pp-card h3{margin:8px 0 0;font-size:clamp(15px,1.1vw,17px);font-weight:600;line-height:1.3;letter-spacing:-.01em;flex:1}
.pp-card .go{display:inline-flex;align-items:center;gap:6px;margin-top:14px;font-size:14px;font-weight:600;color:var(--ink);transition:color .3s}
.pp-card .go svg{width:12px;height:12px;transition:transform .35s cubic-bezier(.2,.7,.2,1)}
.pp-card .go.rx{color:#8a8a8a;font-weight:500}
.pp-card .gs{display:none}
a.pp-card:hover{background:#fff;box-shadow:0 0 0 1px #ececec}
a.pp-card:hover .ph img{transform:scale(1.05)}
a.pp-card:hover .go{color:var(--red)}
a.pp-card:hover .go svg{transform:translate(2px,-2px)}
a.pp-card:focus-visible{outline:3px solid var(--red);outline-offset:3px}
html.lenis-scrolling .pp-card,html.lenis-scrolling .pp-cat{pointer-events:none}
.pp-more{display:flex;justify-content:center;margin-top:clamp(28px,3vw,44px)}
.pp-empty{padding:56px 0;text-align:center;color:#6d6d6d}
.pp-empty b{display:block;font-size:20px;color:var(--ink);margin-bottom:8px}
.pp-note{margin:clamp(40px,5vw,64px) 0 0;padding:18px 22px;border-radius:14px;background:#f6f6f6;font-size:14px;line-height:1.55;color:#6d6d6d}
.pp-note b{color:var(--ink)}
/* doctor band */
.pp-cta{margin:clamp(56px,7vw,104px) 0 calc(clamp(32px,4vw,64px) + clamp(40px,5vw,72px))}
.pp-cta .box{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);align-items:center;gap:clamp(24px,4vw,64px);border-radius:28px;background:var(--ink);color:#fff;padding:clamp(32px,5vw,72px);overflow:hidden;position:relative}
.pp-cta h2{margin:0;font-size:clamp(32px,3.6vw,56px);line-height:1.04;letter-spacing:-.035em;font-weight:700}
.pp-cta h2 em{font-style:normal;color:var(--red)}
.pp-cta p{margin:16px 0 0;font-size:16px;line-height:1.6;color:#bdbdbd;max-width:46ch}
.pp-cta .acts{display:flex;flex-wrap:wrap;gap:14px;justify-content:flex-end}
.pp-cta .mk{position:absolute;right:-60px;bottom:-80px;width:340px;height:340px;opacity:.07;fill:#fff;pointer-events:none}
@media (max-width:1100px){.pp-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:900px){
  .pp-hero .wrap{grid-template-columns:minmax(0,1fr)}
  .pp-mosaic{aspect-ratio:16/11;max-height:none}
  .pp-cta .box{grid-template-columns:minmax(0,1fr)}
  .pp-cta .acts{justify-content:flex-start}
}
@media (max-width:700px){
  .pp-hero{padding-top:calc(84px + clamp(28px,8vw,48px))}
  .pp-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
  .pp-card{border-radius:16px;padding:10px}
  .pp-card .ph{border-radius:12px}
  .pp-card .ct{font-size:10.5px;margin-top:10px}
  .pp-card h3{font-size:14px}
  .pp-card .go{font-size:13px;margin-top:10px}
  .pp-card .gl{display:none}.pp-card .gs{display:inline}
  .pp-rail{padding-right:var(--gut-r)}
  .pp-cat{flex-basis:46vw}
  .pp-cat .n{font-size:15px;margin-top:10px}
  .pp-arrows{display:none}
  .pp-sort select{width:44px;padding:0;color:transparent}
  .pp-sort::after{right:17px}
  .pp-bar .wrap{gap:10px}
}
@media (prefers-reduced-motion:reduce){.pp-card{animation:none}.pp-mosaic img,.pp-cat img{transition:none}}
</style>'''

def esc(s): return html.escape(s, quote=True)
cat_btns = ''.join(f'<button type="button" class="pp-cat" data-cat="{c["id"]}"><span class="ph"><img src="{c["img"]}" alt="" loading="lazy" decoding="async"><span class="k">{c["k"]}</span></span><span class="n">{esc(c["n"])}</span></button>' for c in C)
chips = f'<button type="button" class="pp-chip" data-cat="all" aria-pressed="true">All <i>{nP}</i></button>' + ''.join(f'<button type="button" class="pp-chip" data-cat="{c["id"]}" aria-pressed="false">{esc(c["n"])} <i>{c["k"]}</i></button>' for c in C)
mosaic = ''.join(f'<figure><img src="{u}" alt="" loading="eager" decoding="async"><figcaption>{esc(n)}</figcaption></figure>' for u, n in zip(hero_imgs, ['Anti Acne', 'Hair Care', 'Sun Protection']))
arrow = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3h8v8M13 3L3 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

main = f'''<main id="top">
<section class="pp-hero" aria-labelledby="ppTitle">
  <div class="wrap">
    <div>
      <span class="pp-eyebrow"><svg viewBox="94.25 558.167 184.583 185.833" aria-hidden="true"><use href="#compass"/></svg>Our Products</span>
      <h1 class="pp-h1" id="ppTitle">Care for every skin. <em>Every concern.</em></h1>
      <p class="pp-lead">Dermatologist-trusted formulations for acne, pigmentation, hair, sun protection, baby care and more. Developed in India by UBIK and its group companies, and prescribed by skin specialists in 20+ countries.</p>
      <label class="pp-search"><span style="position:absolute;left:-9999px">Search products</span><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg><input id="ppQ" type="search" placeholder="Search {nP} products, e.g. sunscreen, Benzonext" autocomplete="off"></label>
      <ul class="pp-facts"><li><b>{nP}<i>+</i></b><span>Products</span></li><li><b>{nC}</b><span>Categories</span></li><li><b>5</b><span>Group companies</span></li></ul>
    </div>
    <div class="pp-mosaic" aria-hidden="true">{mosaic}</div>
  </div>
</section>

<section class="pp-sec" aria-labelledby="ppConcern">
  <div class="wrap">
    <div class="pp-head">
      <div><h2 class="pp-h2" id="ppConcern">Shop by <em>concern.</em></h2><p class="pp-sub">Pick a concern to see every product made for it.</p></div>
      <div class="pp-arrows"><button type="button" id="ppPrev" aria-label="Previous categories"><svg viewBox="94 612 53 78" aria-hidden="true"><use href="#ch-l"/></svg>Prev</button><button type="button" id="ppNext" aria-label="Next categories">Next<svg viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg></button></div>
    </div>
    <div class="pp-rail" id="ppRail">{cat_btns}</div>
  </div>
</section>

<section class="pp-cat-sec" id="catalogue" aria-labelledby="ppListTitle">
  <div class="pp-bar" id="ppBar"><div class="wrap">
    <div class="pp-chips" id="ppChips" role="group" aria-label="Filter by category">{chips}</div>
    <label class="pp-sort"><span style="position:absolute;left:-9999px">Sort products</span><select id="ppSort"><option value="az">Name A–Z</option><option value="za">Name Z–A</option></select></label>
  </div></div>
  <div class="wrap">
    <div class="pp-meta"><h2 id="ppListTitle">All products</h2><p id="ppCount" role="status"></p></div>
    <div class="pp-grid" id="ppGrid"></div>
    <div class="pp-empty" id="ppEmpty" hidden><b>No products match that search.</b>Try a product name, an ingredient or a concern like "acne".<br><br><button type="button" class="btn-brk" id="ppReset"><svg class="l" viewBox="94 612 53 78" aria-hidden="true"><use href="#ch-l"/></svg>Show all products<svg class="r" viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg></button></div>
    <div class="pp-more" id="ppMoreWrap"><button type="button" class="btn-brk" id="ppMore"><svg class="l" viewBox="94 612 53 78" aria-hidden="true"><use href="#ch-l"/></svg><span id="ppMoreT">Show more</span><svg class="r" viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg></button></div>
    <p class="pp-note"><b>For healthcare professionals.</b> Product information on this page is intended for registered medical practitioners. Prescription products should be used only on the advice of a dermatologist. Where a product is available online, "Buy" takes you to My Derma Store.</p>
  </div>
</section>

<section class="pp-cta" aria-labelledby="ppDoc">
  <div class="wrap"><div class="box">
    <svg class="mk" viewBox="94.25 558.167 184.583 185.833" aria-hidden="true"><use href="#compass"/></svg>
    <div><h2 id="ppDoc">Prescribing UBIK? <em>We're beside you.</em></h2><p>Samples, product monographs, clinical updates and new launches for dermatologists, all in the Doctor Portal.</p></div>
    <div class="acts"><a class="btn-arrow" href="index.html#derm"><span class="b">Join the Doctor Portal</span><svg viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg></a><a class="btn-brk" href="https://mydermastore.in/" target="_blank" rel="noopener"><svg class="l" viewBox="94 612 53 78" aria-hidden="true"><use href="#ch-l"/></svg>My Derma Store<svg class="r" viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg></a></div>
  </div></div>
</section>
</main>
'''

page_js = r'''<script>
(function(){
''' + expand + r'''
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* header: always the solid glass band on this page, plus the mobile menu */
  const hdr = $('#hdr'); hdr.classList.add('solid');
  const menuBtn = $('#menuBtn'), mob = $('#mob');
  menuBtn.addEventListener('click', () => { const open = mob.hidden; mob.hidden = !open; hdr.classList.toggle('open', open);
    menuBtn.setAttribute('aria-expanded', String(open)); menuBtn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu'); });
  /* smooth scrolling, as on the homepage */
  let lenis = null;
  if (!reduce && window.Lenis) { lenis = new Lenis({lerp: .075, smoothWheel: true, wheelMultiplier: .95}); window.__lenis = lenis;
    const raf = t => { lenis.raf(t); requestAnimationFrame(raf); }; requestAnimationFrame(raf); }
  const go = (el, off) => { const y = el.getBoundingClientRect().top + scrollY + (off || 0); lenis ? lenis.scrollTo(y, {duration: 1.1}) : scrollTo({top: y, behavior: reduce ? 'auto' : 'smooth'}); };

  /* catalogue */
  const D = JSON.parse(document.getElementById('ppData').textContent);
  const CAT = Object.fromEntries(D.cats.map(c => [c.id, c]));
  const grid = $('#ppGrid'), count = $('#ppCount'), title = $('#ppListTitle'), empty = $('#ppEmpty'), moreWrap = $('#ppMoreWrap'), moreT = $('#ppMoreT');
  const q = $('#ppQ'), sortSel = $('#ppSort');
  const STEP = 24; let cat = 'all', shown = STEP, list = [];
  const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  D.prods.forEach(p => { p.s = norm(p.n + ' ' + p.c.map(c => CAT[c].n).join(' ')); });
  const esc = s => s.replace(/[&<>"]/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[ch]));
  const ARW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3h8v8M13 3L3 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const card = (p, i) => {
    const ct = CAT[cat !== 'all' && p.c.includes(cat) ? cat : p.c[0]].n, d = 'style="animation-delay:' + Math.min(i % STEP, 12) * 35 + 'ms"';
    const inner = '<span class="ph"><img src="' + p.img + '" alt="' + esc(p.n) + '" loading="lazy" decoding="async"></span><span class="ct">' + esc(ct) + '</span><h3>' + esc(p.n) + '</h3>';
    return p.buy ? '<a class="pp-card" href="' + p.buy + '" target="_blank" rel="noopener" ' + d + '>' + inner + '<span class="go"><span class="gl">Buy on My Derma Store</span><span class="gs">Buy online</span>' + ARW + '</span></a>'
                 : '<div class="pp-card" ' + d + '>' + inner + '<span class="go rx">Available on prescription</span></div>';
  };
  const render = (keep) => {
    const t = norm(q.value.trim()), words = t.split(/\s+/).filter(Boolean);
    list = D.prods.filter(p => (cat === 'all' || p.c.includes(cat)) && words.every(w => p.s.includes(w)));
    if (sortSel.value === 'za') list = list.slice().reverse();
    if (!keep) shown = STEP;
    const from = keep ? grid.children.length : 0;
    if (!keep) grid.innerHTML = '';
    grid.insertAdjacentHTML('beforeend', list.slice(from, shown).map((p, i) => card(p, from + i)).join(''));
    const name = cat === 'all' ? 'All products' : CAT[cat].n;
    title.textContent = t ? 'Results for "' + q.value.trim() + '"' + (cat === 'all' ? '' : ' in ' + name) : name;
    count.textContent = list.length ? 'Showing ' + Math.min(shown, list.length) + ' of ' + list.length + (list.length === 1 ? ' product' : ' products') : '';
    empty.hidden = list.length > 0;
    moreWrap.hidden = shown >= list.length;
    moreT.textContent = 'Show ' + Math.min(STEP, list.length - shown) + ' more';
  };
  const setCat = (id, scroll) => {
    cat = id;
    $$('.pp-chip').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.cat === id)));
    $$('.pp-cat').forEach(b => b.classList.toggle('on', b.dataset.cat === id));
    const chip = $('.pp-chip[data-cat="' + id + '"]'), box = $('#ppChips');
    if (chip) box.scrollTo({left: chip.offsetLeft - box.clientWidth / 2 + chip.clientWidth / 2, behavior: reduce ? 'auto' : 'smooth'});
    render();
    if (scroll) go($('#catalogue'), -parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--pp-hdr')) + 1);
    try { history.replaceState(null, '', id === 'all' ? location.pathname : '#' + id); } catch (e) {}
  };
  $('#ppChips').addEventListener('click', e => { const b = e.target.closest('.pp-chip'); if (b) setCat(b.dataset.cat, true); });
  $('#ppRail').addEventListener('click', e => { const b = e.target.closest('.pp-cat'); if (b) setCat(b.dataset.cat === cat ? 'all' : b.dataset.cat, true); });
  $('#ppMore').addEventListener('click', () => { shown += STEP; render(true); });
  $('#ppReset').addEventListener('click', () => { q.value = ''; setCat('all', false); });
  sortSel.addEventListener('change', () => render());
  let tq = 0; q.addEventListener('input', () => { clearTimeout(tq); tq = setTimeout(() => render(), 120); });
  q.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); go($('#catalogue'), -parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--pp-hdr')) + 1); } });
  const start = decodeURIComponent(location.hash.slice(1));
  if (CAT[start]) setCat(start, false); else render();
  addEventListener('hashchange', () => { const h = decodeURIComponent(location.hash.slice(1)); if (CAT[h] && h !== cat) setCat(h, true); });

  /* concern rail: Prev / Next step by a card */
  const rail = $('#ppRail'), prev = $('#ppPrev'), next = $('#ppNext');
  const upd = () => { prev.disabled = rail.scrollLeft < 4; next.disabled = rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 4; };
  const step = d => { const c = rail.querySelector('.pp-cat'); rail.scrollBy({left: d * (c.offsetWidth + 20) * 2, behavior: reduce ? 'auto' : 'smooth'}); };
  prev.addEventListener('click', () => step(-1)); next.addEventListener('click', () => step(1));
  rail.addEventListener('scroll', upd, {passive: true}); addEventListener('resize', upd); upd();

  /* sticky filter bar: hairline once it sticks; keep its offset in step with the header height */
  const bar = $('#ppBar');
  const syncH = () => { const h = hdr.querySelector('.main').getBoundingClientRect().bottom; document.documentElement.style.setProperty('--pp-hdr', Math.max(0, Math.round(h)) + 'px'); };
  const onScroll = () => { syncH(); bar.classList.toggle('stuck', bar.getBoundingClientRect().top <= parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--pp-hdr')) + 1); };
  addEventListener('scroll', onScroll, {passive: true}); addEventListener('resize', onScroll); setTimeout(onScroll, 60); onScroll();

  /* footer: the compass needle turns towards the pointer */
  const box = $('#ftrMark'), needle = $('#ftrNeedle');
  if (box && needle && !reduce) { let last = 0, cur = 0, tgt = 0, raf = 0;
    const tick = () => { cur += (tgt - cur) * .04; needle.style.transform = 'rotate(' + cur.toFixed(2) + 'deg)'; raf = Math.abs(tgt - cur) > .05 ? requestAnimationFrame(tick) : 0; };
    needle.style.transformOrigin = '50% 50%'; needle.style.transformBox = 'fill-box';
    const ftr = $('#footer');
    ftr.addEventListener('pointermove', e => { const r = box.querySelector('svg.bo').getBoundingClientRect();
      let a = Math.atan2(e.clientY - (r.top + r.height / 2), e.clientX - (r.left + r.width / 2)) * 180 / Math.PI;
      while (a - last > 180) a -= 360; while (a - last < -180) a += 360; last = tgt = a; if (!raf) raf = requestAnimationFrame(tick); });
    ftr.addEventListener('pointerleave', () => { tgt = last = Math.round(last / 360) * 360; if (!raf) raf = requestAnimationFrame(tick); }); }

  /* footer newsletter: confirm without leaving the page */
  const nf = $('#newsForm'), nm = $('#newsMsg');
  if (nf) nf.addEventListener('submit', e => { e.preventDefault(); const em = $('#email');
    nm.textContent = em.value && em.checkValidity() ? 'Thanks, you are subscribed.' : 'Please enter a valid email address.'; });
})();
</script>'''

out = (head_base.replace('</style></head><body>', '</style>' + styles + page_css + '</head><body class="pp">', 1)
       + '\n<title>Products | UBIK Solutions</title>\n<meta name="description" content="Browse UBIK Solutions dermatology and cosmetology products by concern.">\n'
       + '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
       + '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@200;300;400;500;600;700;800&display=swap">\n'
       + sprite + header + '\n' + main + footer + '\n'
       + '<script type="application/json" id="ppData">' + data.replace('</', '<\\/') + '</script>\n'
       + '<script src="https://cdn.jsdelivr.net/npm/lenis@1.1.13/dist/lenis.min.js"></script>\n'
       + page_js + '\n' + glass + '\n' + agentation + '\n</body></html>\n')
open(os.path.join(repo, 'products.html'), 'w', encoding='utf-8').write(out)
print('products.html', len(out), 'bytes;', nP, 'products,', nC, 'categories')
