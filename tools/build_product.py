"""Build one page per product, product-<slug>.html, from tools/products/<slug>.json and the homepage's shell.

    python3 -I tools/build_product.py <repo> <cats.json>

cats.json is the catalogue that products.html is built from: it gives each product's category, card image and
the other products shown under "More in ...". tools/scrape_product.py makes the JSON from an old product page.
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_shell import load, NAMES, tcase, esc, PP_CSS, js_open, JS_CLOSE, assemble

repo, cats_json = sys.argv[1], sys.argv[2]
cats = json.load(open(cats_json))
sh = load(repo)
DATA = os.path.join(repo, 'tools', 'products')
SLUGS = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(DATA, '*.json'))}
slug_of = lambda url: url.rstrip('/').rsplit('/', 1)[-1]
page_of = lambda slug: 'product-' + slug + '.html'

ARW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3h8v8M13 3L3 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
TICK = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 8.5l3 3 6-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
COMPASS = '<svg viewBox="94.25 558.167 184.583 185.833" aria-hidden="true"><use href="#compass"/></svg>'
CH_L = '<svg class="l" viewBox="94 612 53 78" aria-hidden="true"><use href="#ch-l"/></svg>'
CH_R = '<svg class="r" viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg>'

page_css = r'''<style>
/* ---------- Product page ---------- */
.pd-hero{padding:calc(66px + clamp(24px,3vw,44px)) 0 clamp(40px,5vw,72px)}
.pd-crumbs ol{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:0;padding:0;list-style:none;font-size:14px;color:#8a8a8a}
.pd-crumbs li{display:inline-flex;align-items:center;gap:10px}
.pd-crumbs li+li::before{content:"";width:5px;height:5px;border-top:1.5px solid #c4c4c4;border-right:1.5px solid #c4c4c4;transform:rotate(45deg)}
.pd-crumbs a{color:#5f5f5f;text-decoration:none;transition:color .25s}
.pd-crumbs a:hover{color:var(--red)}
.pd-crumbs [aria-current]{color:var(--ink);font-weight:600}
.pd-top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(32px,5vw,88px);align-items:start;margin-top:clamp(20px,2.4vw,32px)}
/* the pack on a soft stage; multiply drops the photo's white backdrop into the stage colour */
.pd-stage{position:sticky;top:calc(var(--pp-hdr) + 24px);margin:0;aspect-ratio:4/5;max-height:calc(100vh - var(--pp-hdr) - 48px);border-radius:28px;overflow:hidden;
  background:radial-gradient(60% 50% at 50% 46%,#fff 0%,rgba(255,255,255,0) 70%),linear-gradient(160deg,#f7f4ef 0%,#efe9f3 100%)}
.pd-stage img{position:absolute;inset:6% 10% 8%;width:80%;height:86%;object-fit:contain;mix-blend-mode:multiply;transition:transform 1.2s cubic-bezier(.2,.7,.2,1)}
.pd-stage:hover img{transform:scale(1.03)}
.pd-badge{position:absolute;left:18px;top:18px;display:inline-flex;align-items:center;gap:8px;padding:9px 14px;border-radius:999px;background:rgba(255,255,255,.92);font-size:13px;font-weight:600;color:var(--ink);box-shadow:0 6px 18px rgba(29,29,29,.06)}
.pd-badge svg{width:15px;height:15px;color:var(--red)}
.pd-info{padding-top:clamp(0px,2vw,24px)}
.pd-info .pp-eyebrow{text-decoration:none}
.pd-info a.pp-eyebrow:hover{opacity:.8}
.pd-h1{margin:18px 0 0;font-size:clamp(38px,4.2vw,68px);line-height:1.02;letter-spacing:-.04em;font-weight:700;color:var(--ink);text-wrap:balance}
.pd-h1 em{font-style:normal;color:var(--red)}
.pd-lead{margin:22px 0 0;font-size:var(--fs-body,17px);line-height:1.65;color:#5f5f5f;max-width:54ch}
.pd-sizes{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:26px}
.pd-sizes span{font-size:13px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#8a8a8a;margin-right:4px}
.pd-sizes b{display:inline-flex;align-items:center;height:38px;padding:0 16px;border-radius:999px;border:1px solid #e2e2e2;font-size:15px;font-weight:600;color:var(--ink)}
.pd-k{margin:34px 0 0;font-size:13px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#8a8a8a}
.pd-hl{display:grid;gap:12px;margin:14px 0 0;padding:0;list-style:none}
.pd-hl li{display:flex;align-items:flex-start;gap:12px;font-size:16px;line-height:1.5;color:#2f2f2f}
.pd-hl i{flex:none;display:grid;place-items:center;width:24px;height:24px;border-radius:50%;background:rgba(237,22,81,.1);color:var(--red);margin-top:-1px}
.pd-hl i svg{width:14px;height:14px}
.pd-acts{display:flex;flex-wrap:wrap;gap:14px;margin-top:36px}
.pd-fine{margin:14px 0 0;font-size:13px;color:#8a8a8a}
.pd-rx{margin-top:36px;padding:16px 20px;border-radius:14px;background:#f6f6f6;font-size:15px;color:#4a4a4a}
/* sticky in-page nav */
.pd-nav{position:sticky;top:var(--pp-hdr);z-index:20;background:rgba(255,255,255,.9);-webkit-backdrop-filter:saturate(1.4) blur(14px);backdrop-filter:saturate(1.4) blur(14px);border-top:1px solid #ececec;border-bottom:1px solid #ececec}
.pd-nav .wrap{display:flex;align-items:center;justify-content:space-between;gap:20px;height:64px}
.pd-tabs{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;min-width:0}
.pd-tabs::-webkit-scrollbar{display:none}
.pd-tabs a{flex:none;display:inline-flex;align-items:center;height:40px;padding:0 16px;border-radius:999px;font-size:15px;font-weight:500;color:#5f5f5f;text-decoration:none;white-space:nowrap;transition:background-color .25s,color .25s}
.pd-tabs a:hover{color:var(--ink);background:#f3f3f3}
.pd-tabs a.on{color:#fff;background:var(--ink)}
.pd-tabs a:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.pd-mini{flex:none;display:flex;align-items:center;gap:12px;opacity:0;visibility:hidden;transform:translateY(6px);transition:opacity .3s,transform .3s,visibility 0s .3s}
.pd-nav.stuck .pd-mini{opacity:1;visibility:visible;transform:none;transition:opacity .3s,transform .3s}
.pd-mini img{width:40px;height:40px;border-radius:10px;object-fit:contain;background:#f6f6f6;mix-blend-mode:multiply}
.pd-mini > span{font-size:15px;font-weight:600;color:var(--ink);white-space:nowrap}
.pd-mini .btn-arrow{--h:44px;padding:0 22px;font-size:14px}
/* sections */
.pd-sec{padding:clamp(56px,7vw,112px) 0 0;scroll-margin-top:calc(var(--pp-hdr) + 64px)}
.pd-head{display:flex;align-items:flex-end;justify-content:space-between;gap:24px;margin-bottom:clamp(28px,3vw,44px)}
.pd-ben{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(12px,1.4vw,20px);margin:0;padding:0;list-style:none}
.pd-ben li{display:flex;flex-direction:column;background:#f6f6f6;border-radius:20px;padding:clamp(22px,2vw,30px);transition:background-color .4s,box-shadow .4s}
.pd-ben li:hover{background:#fff;box-shadow:0 0 0 1px #ececec,0 18px 40px rgba(29,29,29,.06)}
.pd-ben .n{font-size:13px;font-weight:700;letter-spacing:.14em;color:var(--red)}
.pd-ben h3{margin:0;padding-top:clamp(28px,3vw,44px);font-size:clamp(20px,1.6vw,24px);line-height:1.2;letter-spacing:-.02em;font-weight:600;color:var(--ink)}
.pd-ben p{margin:12px 0 0;font-size:15px;line-height:1.6;color:#6d6d6d}
.pd-ing{position:relative;overflow:hidden;display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:clamp(28px,5vw,88px);border-radius:28px;background:var(--ink);color:#fff;padding:clamp(32px,5vw,80px)}
.pd-ing .mk{position:absolute;left:-70px;bottom:-90px;width:360px;height:360px;opacity:.06;fill:#fff;pointer-events:none}
.pd-ing h2{margin:16px 0 0;font-size:clamp(32px,3.6vw,56px);line-height:1.04;letter-spacing:-.035em;font-weight:700}
.pd-ing h2 em{font-style:normal;color:var(--red)}
.pd-ing .hd p{margin:16px 0 0;font-size:16px;line-height:1.6;color:#bdbdbd;max-width:36ch}
.pd-ing ol{margin:0;padding:0;list-style:none;counter-reset:ing}
.pd-ing li{display:grid;grid-template-columns:44px minmax(0,1fr);gap:4px 16px;padding:22px 0;border-top:1px solid rgba(255,255,255,.14);counter-increment:ing}
.pd-ing li:last-child{border-bottom:1px solid rgba(255,255,255,.14)}
.pd-ing li::before{content:counter(ing,decimal-leading-zero);grid-row:1/3;font-size:13px;font-weight:700;letter-spacing:.14em;color:var(--red);padding-top:8px}
.pd-ing b{font-size:clamp(20px,1.8vw,26px);font-weight:600;letter-spacing:-.02em;line-height:1.25}
.pd-ing li span{font-size:15px;line-height:1.6;color:#bdbdbd}
.pd-how{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(28px,4vw,72px);align-items:start}
.pd-how.solo{grid-template-columns:minmax(0,1fr)}
.pd-video{position:relative;display:block;aspect-ratio:4/3;border-radius:24px;overflow:hidden;text-decoration:none;color:var(--ink);
  background:radial-gradient(55% 60% at 70% 45%,#fff 0%,rgba(255,255,255,0) 70%),linear-gradient(150deg,#f7f4ef 0%,#efe9f3 100%)}
.pd-video img{position:absolute;right:6%;top:8%;height:84%;width:auto;mix-blend-mode:multiply;transition:transform 1s cubic-bezier(.2,.7,.2,1)}
.pd-video .play{position:absolute;left:clamp(24px,3vw,40px);top:clamp(24px,3vw,40px);display:grid;place-items:center;width:clamp(64px,6vw,84px);height:clamp(64px,6vw,84px);border-radius:50%;background:var(--red);color:#fff;box-shadow:0 0 0 0 rgba(237,22,81,.35);transition:transform .4s cubic-bezier(.2,.7,.2,1),box-shadow .4s}
.pd-video .play svg{width:30%;height:30%;margin-left:8%;fill:currentColor}
.pd-video .cap{position:absolute;left:clamp(24px,3vw,40px);bottom:clamp(24px,3vw,40px);display:flex;flex-direction:column;gap:6px;max-width:50%}
.pd-video .cap b{font-size:clamp(20px,1.8vw,26px);font-weight:600;letter-spacing:-.02em;line-height:1.2}
.pd-video .cap i{font-style:normal;font-size:14px;color:#6d6d6d}
.pd-video:hover img{transform:scale(1.04)}
.pd-video:hover .play{transform:scale(1.06);box-shadow:0 0 0 12px rgba(237,22,81,.12)}
.pd-video:focus-visible{outline:3px solid var(--red);outline-offset:3px}
.pd-steps{margin:0;padding:0;list-style:none;counter-reset:st}
.pd-steps li{position:relative;display:grid;grid-template-columns:48px minmax(0,1fr);gap:20px;padding-bottom:28px;counter-increment:st}
.pd-steps li::before{content:counter(st);display:grid;place-items:center;width:48px;height:48px;border-radius:50%;border:1.5px solid var(--red);font-size:17px;font-weight:700;color:var(--red);background:#fff;position:relative;z-index:1}
.pd-steps li:not(:last-child)::after{content:"";position:absolute;left:23.5px;top:48px;bottom:0;width:1px;background:#e4e4e4}
.pd-steps p{margin:0;padding-top:11px;font-size:17px;line-height:1.6;color:#2f2f2f}
.pd-steps li:last-child{padding-bottom:0}
.pd-rail{display:flex;gap:clamp(12px,1.4vw,20px);overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding-bottom:4px;margin-right:calc(50% - 50vw);padding-right:max(32px,var(--gut-r))}
.pd-rail::-webkit-scrollbar{display:none}
.pd-rail .pp-card{flex:0 0 clamp(220px,21vw,280px);scroll-snap-align:start;animation:none}
.pd-all{display:flex;justify-content:center;margin-top:clamp(28px,3vw,44px)}
.pd .pp-note{margin-top:clamp(48px,6vw,80px)}
/* phone: a buy bar along the bottom once the hero's button has scrolled away */
.pd-bb{display:none}
@media (max-width:1100px){.pd-ben{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:900px){
  .pd-top{grid-template-columns:minmax(0,1fr)}
  .pd-stage{position:relative;top:0;max-height:none;aspect-ratio:1/1}
  .pd-stage img{inset:8% 18%;width:64%;height:84%}
  .pd-ing{grid-template-columns:minmax(0,1fr)}
  .pd-how{grid-template-columns:minmax(0,1fr)}
  .pd-mini > span{display:none}
}
@media (max-width:700px){
  .pd-hero{padding-top:calc(84px + 16px)}
  .pd-crumbs ol{font-size:13px}
  .pd-stage{border-radius:22px}
  .pd-h1{font-size:clamp(34px,9.6vw,44px)}
  .pd-acts .btn-arrow,.pd-acts .btn-brk{flex:1 1 100%}
  .pd-nav .wrap{height:56px}
  .pd-mini{display:none}
  .pd-tabs a{height:36px;padding:0 14px;font-size:14px}
  .pd-ben{grid-template-columns:minmax(0,1fr)}
  .pd-ben h3{padding-top:20px}
  .pd-video{aspect-ratio:1/1}
  .pd-video .cap{max-width:56%}
  .pd-rail .pp-card{flex-basis:62vw}
  .pd-bb{display:flex;align-items:center;gap:12px;position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));z-index:60;padding:10px 10px 10px 12px;border-radius:18px;background:rgba(255,255,255,.94);-webkit-backdrop-filter:saturate(1.4) blur(14px);backdrop-filter:saturate(1.4) blur(14px);box-shadow:0 0 0 1px #ececec,0 16px 40px rgba(29,29,29,.14);transform:translateY(calc(100% + 24px));visibility:hidden;transition:transform .45s cubic-bezier(.2,.7,.2,1),visibility 0s .45s}
  .pd-bb.on{transform:none;visibility:visible;transition:transform .45s cubic-bezier(.2,.7,.2,1)}
  .pd-bb img{width:44px;height:44px;border-radius:10px;object-fit:contain;background:#f6f6f6;flex:none;mix-blend-mode:multiply}
  .pd-bb > div{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}
  .pd-bb > div b{font-size:15px;font-weight:600;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .pd-bb > div span{font-size:13px;color:#7a7a7a}
  .pd-bb .btn-arrow{--h:46px;padding:0 20px;font-size:14px}
}
/* reveal on scroll: a short rise, once */
/* hidden only once the script is running, so the content never depends on it */
.pd-js .rv{opacity:0;transform:translateY(18px);transition:opacity .7s cubic-bezier(.2,.7,.2,1),transform .7s cubic-bezier(.2,.7,.2,1)}
.pd-js .rv.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.pd-js .rv{opacity:1;transform:none;transition:none}.pd-stage img,.pd-video img,.pd-video .play{transition:none}}
</style>'''


def catalogue():
    """every product once, keyed by its old URL, with its categories in catalogue order"""
    by = {}
    for c in cats:
        for p in c['products']:
            q = by.setdefault(p['url'], {'n': tcase(p['name']), 'img': p['imgLocal'], 'buy': p.get('buy', ''), 'c': [], 'slug': slug_of(p['url'])})
            if c['slug'] not in q['c']: q['c'].append(c['slug'])
    return by
BY = catalogue()
CATNAME = {c['slug']: NAMES.get(c['slug'], c['name']) for c in cats}


def card(p, cat):
    img = '<span class="ph"><img src="' + esc(p['img']) + '" alt="' + esc(p['n']) + '" loading="lazy" decoding="async"></span>'
    head = img + '<span class="ct">' + esc(CATNAME[cat]) + '</span><h3>' + esc(p['n']) + '</h3>'
    if p['slug'] in SLUGS:
        return '<a class="pp-card" href="' + page_of(p['slug']) + '">' + head + '<span class="go">View product' + ARW + '</span></a>'
    if p['buy']:
        return ('<a class="pp-card" href="' + esc(p['buy']) + '" target="_blank" rel="noopener">' + head
                + '<span class="go"><span class="gl">Buy on My Derma Store</span><span class="gs">Buy online</span>' + ARW + '</span></a>')
    return '<div class="pp-card">' + head + '<span class="go rx">Available on prescription</span></div>'


def hd_image(card_img):
    """the large pack shot if one was made (assets/products/hd/), else the card image"""
    hd = os.path.join('assets', 'products', 'hd', os.path.basename(card_img))
    return hd if os.path.exists(os.path.join(repo, hd)) else card_img


def build(d):
    p = BY.get(d['source'])
    assert p, 'not in the catalogue: ' + d['source']
    cat = p['c'][0]
    catn = CATNAME[cat]
    big = hd_image(p['img'])
    name, short = d['name'], d.get('short') or d['name']
    first, _, rest = name.partition(' ')
    h1 = '<em>' + esc(first) + '</em> ' + esc(rest) if rest else esc(name)
    buy = d.get('buy') or p['buy']
    has = lambda k: bool(d.get(k))

    tabs = [(k, t) for k, t in (('benefits', 'Benefits'), ('ingredients', 'Ingredients'), ('how', 'How to use')) if has(k)]
    others = [BY[u] for c in cats if c['slug'] == cat for u in (x['url'] for x in c['products']) if u != d['source']]
    if others: tabs.append(('more', 'More in ' + catn))

    sizes = ''.join('<b>' + esc(s) + '</b>' for s in d.get('sizes', []))
    hl = ''.join('<li><i>' + TICK + '</i><span>' + esc(t) + '</span></li>' for t in d.get('highlights', []))
    acts = ''
    if buy:
        acts = ('<div class="pd-acts" id="pdActs"><a class="btn-arrow" href="' + esc(buy) + '" target="_blank" rel="noopener"><span class="b">Buy on My Derma Store</span>'
                '<svg viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg></a>'
                + ('<a class="btn-brk" href="#how">' + CH_L + 'How to use' + CH_R + '</a>' if has('how') else '') + '</div>'
                '<p class="pd-fine">Opens My Derma Store, a UBIK group company, in a new tab.</p>')
    else:
        acts = '<p class="pd-rx" id="pdActs">Available on prescription. Ask your dermatologist about ' + esc(short) + '.</p>'

    hero = f'''<section class="pd-hero" aria-labelledby="pdTitle">
  <div class="wrap">
    <nav class="pd-crumbs" aria-label="Breadcrumb"><ol><li><a href="index.html">Home</a></li><li><a href="products.html">Products</a></li><li><a href="products.html#{cat}">{esc(catn)}</a></li><li><span aria-current="page">{esc(short)}</span></li></ol></nav>
    <div class="pd-top">
      <figure class="pd-stage"><img src="{esc(big)}" alt="{esc(name)} pack" width="800" height="1000" fetchpriority="high" decoding="async">{'<figcaption class="pd-badge">' + TICK + esc(d['badge']) + '</figcaption>' if has('badge') else ''}</figure>
      <div class="pd-info">
        <a class="pp-eyebrow" href="products.html#{cat}">{COMPASS}{esc(catn)}</a>
        <h1 class="pd-h1" id="pdTitle">{h1}</h1>
        {'<p class="pd-lead">' + esc(d['overview']) + '</p>' if has('overview') else ''}
        {'<div class="pd-sizes"><span>Pack sizes</span>' + sizes + '</div>' if sizes else ''}
        {'<h2 class="pd-k">Product highlights</h2><ul class="pd-hl">' + hl + '</ul>' if hl else ''}
        {acts}
      </div>
    </div>
  </div>
</section>
'''
    nav = ('<div class="pd-nav" id="pdNav"><div class="wrap"><nav class="pd-tabs" id="pdTabs" aria-label="On this page">'
           + ''.join('<a href="#' + k + '">' + esc(t) + '</a>' for k, t in tabs) + '</nav>'
           + ('<div class="pd-mini"><img src="' + esc(p['img']) + '" alt="" width="40" height="40"><span>' + esc(short) + '</span>'
              '<a class="btn-arrow" href="' + esc(buy) + '" target="_blank" rel="noopener" tabindex="-1"><span class="b">Buy</span><svg viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg></a></div>' if buy else '')
           + '</div></div>\n') if tabs else ''

    secs = ''
    if has('benefits'):
        items = ''.join('<li class="rv"><span class="n">' + f'{i + 1:02d}' + '</span>' + ('<h3>' + esc(b['t']) + '</h3>' if b['t'] else '')
                        + '<p>' + esc(b['d']) + '</p></li>' for i, b in enumerate(d['benefits']))
        secs += f'''<section class="pd-sec" id="benefits" aria-labelledby="pdBen">
  <div class="wrap">
    <div class="pd-head"><h2 class="pp-h2" id="pdBen">What it does for <em>your skin.</em></h2></div>
    <ol class="pd-ben">{items}</ol>
  </div>
</section>
'''
    if has('ingredients'):
        items = ''.join('<li class="rv"><b>' + esc(x['t'] or x['d']) + '</b>' + ('<span>' + esc(x['d'].rstrip('.') + '.') + '</span>' if x['t'] else '') + '</li>' for x in d['ingredients'])
        secs += f'''<section class="pd-sec" id="ingredients" aria-labelledby="pdIng">
  <div class="wrap"><div class="pd-ing">
    <svg class="mk" viewBox="94.25 558.167 184.583 185.833" aria-hidden="true"><use href="#compass"/></svg>
    <div class="hd"><span class="pp-eyebrow">{COMPASS}Formulation</span><h2 id="pdIng">Key <em>ingredients.</em></h2><p>What goes into {esc(short)}, and what each ingredient does for your skin.</p></div>
    <ol>{items}</ol>
  </div></div>
</section>
'''
    if has('how'):
        steps = ''.join('<li class="rv"><p>' + esc(t) + '</p></li>' for t in d['how'])
        video = ''
        if has('video'):
            video = (f'<a class="pd-video" href="{esc(d["video"])}" target="_blank" rel="noopener" aria-label="Watch how to use {esc(short)} on YouTube (opens in a new tab)">'
                     f'<img src="{esc(big)}" alt="" loading="lazy" decoding="async">'
                     '<span class="play"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L7.5 3.64A1 1 0 0 0 6 4.5z"/></svg></span>'
                     '<span class="cap"><b>Watch how to use it</b><i>Video on YouTube</i></span></a>')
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
      <div class="pp-arrows"><button type="button" id="pdPrev" aria-label="Previous products"><svg viewBox="94 612 53 78" aria-hidden="true"><use href="#ch-l"/></svg>Prev</button><button type="button" id="pdNext" aria-label="Next products">Next<svg viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg></button></div>
    </div>
    <div class="pd-rail pp-rail" id="pdRail">{''.join(card(o, cat) for o in others)}</div>
    <div class="pd-all"><a class="btn-brk" href="products.html#{cat}">{CH_L}All {esc(catn)} products{CH_R}</a></div>
  </div>
</section>
'''
    note = '''<div class="wrap"><p class="pp-note"><b>For healthcare professionals.</b> Product information on this page is intended for registered medical practitioners. Use prescription products only on the advice of a dermatologist.</p></div>
'''
    cta = f'''<section class="pp-cta" aria-labelledby="ppDoc">
  <div class="wrap"><div class="box">
    <svg class="mk" viewBox="94.25 558.167 184.583 185.833" aria-hidden="true"><use href="#compass"/></svg>
    <div><h2 id="ppDoc">Prescribing UBIK? <em>We're beside you.</em></h2><p>Samples, product monographs, clinical updates and new launches for dermatologists, all in the Doctor Portal.</p></div>
    <div class="acts"><a class="btn-arrow" href="index.html#derm"><span class="b">Join the Doctor Portal</span><svg viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg></a><a class="btn-brk" href="products.html">{CH_L}All products{CH_R}</a></div>
  </div></div>
</section>
'''
    bb = ('<div class="pd-bb" id="pdBB"><img src="' + esc(p['img']) + '" alt="" width="44" height="44"><div><b>' + esc(short) + '</b>'
          + ('<span>' + ' · '.join(esc(s) for s in d.get('sizes', [])) + '</span>' if d.get('sizes') else '') + '</div>'
          '<a class="btn-arrow" href="' + esc(buy) + '" target="_blank" rel="noopener"><span class="b">Buy</span><svg viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg></a></div>\n') if buy else ''

    # the section nav sticks only while these sections scroll by, not over the doctor band and footer
    main = '<main id="top" class="pd">\n' + hero + '<div class="pd-body">\n' + nav + secs + '</div>\n' + note + cta + '</main>\n' + bb

    ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': name, 'image': big, 'category': catn,
          'description': d.get('overview', ''), 'brand': {'@type': 'Brand', 'name': first}}
    extra_head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'

    js = js_open(sh['expand']) + r'''  /* product page */
  const root = document.documentElement;
  const hdrH = () => parseFloat(getComputedStyle(root).getPropertyValue('--pp-hdr')) || 66;
  const nav = $('#pdNav'), tabs = nav ? $$('#pdTabs a') : [];
  const navH = () => nav ? nav.offsetHeight : 0;
  const syncH = () => { const h = hdr.querySelector('.main').getBoundingClientRect().bottom; root.style.setProperty('--pp-hdr', Math.max(0, Math.round(h)) + 'px'); };

  /* in-page links glide to their section, below the header and the section nav */
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]'); if (!a) return;
    const t = document.getElementById(a.getAttribute('href').slice(1)); if (!t) return;
    e.preventDefault(); go(t, -(hdrH() + navH()) + 1);
    try { history.replaceState(null, '', '#' + t.id); } catch (err) {}
  });

  /* section nav: hairline and Buy once it sticks; the tab for the section in view is marked */
  const secs = tabs.map(a => document.getElementById(a.getAttribute('href').slice(1)));
  const mini = nav && nav.querySelector('.pd-mini a');
  const bb = $('#pdBB'), acts = $('#pdActs'), foot = $('#footer');
  const onScroll = () => {
    syncH();
    if (nav) {
      const stuck = nav.getBoundingClientRect().top <= hdrH() + 1;
      nav.classList.toggle('stuck', stuck); if (mini) mini.tabIndex = stuck ? 0 : -1;
      const line = hdrH() + navH() + 80; let cur = -1;
      secs.forEach((s, i) => { if (s && s.getBoundingClientRect().top <= line) cur = i; });
      tabs.forEach((a, i) => { const on = i === cur; a.classList.toggle('on', on); if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
      const on = tabs[cur], box = $('#pdTabs');
      if (on && box.scrollWidth > box.clientWidth) { const want = on.offsetLeft - 16; if (Math.abs(box.scrollLeft - want) > 40 && (on.offsetLeft < box.scrollLeft || on.offsetLeft + on.offsetWidth > box.scrollLeft + box.clientWidth)) box.scrollTo({left: want, behavior: reduce ? 'auto' : 'smooth'}); }
    }
    if (bb && acts) { const past = acts.getBoundingClientRect().bottom < hdrH(); const atFoot = foot && foot.getBoundingClientRect().top < innerHeight; bb.classList.toggle('on', past && !atFoot); }
  };
  addEventListener('scroll', onScroll, {passive: true}); addEventListener('resize', onScroll); setTimeout(onScroll, 60); onScroll();

  /* "More in ..." rail: Prev / Next */
  const rail = $('#pdRail'), prev = $('#pdPrev'), next = $('#pdNext');
  if (rail && prev && next) {
    const upd = () => { prev.disabled = rail.scrollLeft < 4; next.disabled = rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 4; };
    const step = d => { const c = rail.querySelector('.pp-card'); rail.scrollBy({left: d * (c.offsetWidth + 20) * 2, behavior: reduce ? 'auto' : 'smooth'}); };
    prev.addEventListener('click', () => step(-1)); next.addEventListener('click', () => step(1));
    rail.addEventListener('scroll', upd, {passive: true}); addEventListener('resize', upd); upd();
  }

  /* reveal: cards and steps rise in once as they enter */
  const rv = $$('.rv');
  root.classList.add('pd-js');
  if (reduce || !('IntersectionObserver' in window)) rv.forEach(el => el.classList.add('in'));
  else { const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { const el = e.target, i = [...el.parentElement.children].indexOf(el);
      el.style.transitionDelay = Math.min(i, 5) * 70 + 'ms'; el.classList.add('in'); io.unobserve(el); } }), {rootMargin: '0px 0px -8% 0px'});
    rv.forEach(el => io.observe(el)); }

''' + JS_CLOSE

    title = short + ' | ' + catn + ' | UBIK Solutions'
    desc = d.get('overview') or name
    out = assemble(sh, PP_CSS + page_css, esc(title), esc(desc), main, '', js, extra_head)
    path = os.path.join(repo, page_of(d['slug']))
    open(path, 'w', encoding='utf-8').write(out)
    print(page_of(d['slug']), len(out), 'bytes;', len(others), 'related')


for f in sorted(glob.glob(os.path.join(DATA, '*.json'))):
    build(json.load(open(f, encoding='utf-8')))
