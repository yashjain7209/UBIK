"""Build products.html from the homepage's shell (styles, icon sprite, header, footer) plus the catalogue scraped from ubiksolution.com."""
import json, re, sys, html, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_shell import load, NAMES, tcase, esc, PP_CSS, js_open, JS_CLOSE, assemble
repo, cats_json = sys.argv[1], sys.argv[2]
cats = json.load(open(cats_json))

sh = load(repo)

# ---------- catalogue ----------
C, P, byurl = [], [], {}
for i, c in enumerate(cats):
    name = NAMES.get(c['slug'], c['name'])
    C.append({'id': c['slug'], 'n': name, 'img': c['coverLocal']})
    for p in c['products']:
        if p['url'] in byurl:
            if c['slug'] not in byurl[p['url']]['c']: byurl[p['url']]['c'].append(c['slug'])
            continue
        q = {'n': tcase(p['name']), 'img': p['imgLocal'], 'c': [c['slug']], 'buy': p.get('buy', '')}
        slug = p['url'].rstrip('/').rsplit('/', 1)[-1]
        if os.path.exists(os.path.join(repo, 'tools', 'products', slug + '.json')): q['u'] = 'product-' + slug + '.html'
        byurl[p['url']] = q; P.append(q)
for c in C: c['k'] = sum(1 for p in P if c['id'] in p['c'])
P.sort(key=lambda p: p['n'].lower())
data = json.dumps({'cats': C, 'prods': P}, ensure_ascii=False, separators=(',', ':'))
nP, nC = len(P), len(C)

CAT_IMG = {c['id']: c['img'] for c in C}
# hero: three slides, each two category photos side by side
SLIDES = [('sun-protection', 'Sun protection', '#f1dccb'), ('anti-acne', 'Acne care', '#f5dbe0'), ('hair-care', 'Hair care', '#d9e1cf')]
# concern cards: a packshot and a group (the tabs filter by group)
PACK = {'anti-acne': 'acmed-facewash-tube', 'anti-ageing': 'liftage-serum', 'anti-allergic': 'billacare', 'anti-fungal': 'amonext-cream-ethinext-pharma',
        'anti-perspirant': 'sweatnil-max', 'cleansers': 'epiclin-2', 'concealer': 'bb-lite-cream-ethiall-remedies', 'dry-skin': 'buttermax-cream',
        'face-body-scrub': 'chocolite', 'facial-mask': 'akmasq', 'hair-care': 'h-wash-shampoo-100ml-ethiall-remedies', 'hair-nutraceuticals': 'hairvita',
        'lip-care': 'lipz-1', 'baby-care': 'lipidz-baby-cream', 'skin-brightening-lightening': 'a2-lite', 'skin-nutraceuticals': 'cuticans-capsules-ethicare-remedies',
        'special-range': 'acitinext-25mg-ethinext-pharma', 'steroids': 'clonext-cream', 'sun-protection': '360-block', 'trichoexito': 'trichoexito-hair-kit',
        'vitiligo': 'vitinext-cream-ethinext-pharma'}
HAIR = {'hair-care', 'hair-nutraceuticals', 'trichoexito'}
TOP = max(C, key=lambda c: c['k'])['id']

GO = '<svg viewBox="0 0 8 12" aria-hidden="true"><path d="M1.5 1.5 6 6l-4.5 4.5"/></svg>'
BACK = '<svg viewBox="0 0 8 12" aria-hidden="true"><path d="M6.5 1.5 2 6l4.5 4.5"/></svg>'
def concern(c):
    g = 'hair' if c['id'] in HAIR else 'skin'
    badge = '<span class="bd">Most products</span>' if c['id'] == TOP else ''
    return (f'<button type="button" class="pp-cat" data-cat="{c["id"]}" data-g="{g}">{badge}'
            f'<span class="ph"><img src="assets/concerns/{c["id"]}.webp" alt="" loading="lazy" decoding="async" style="object-position:{POS.get(c["id"], "50% 50%")}"></span>'
            f'<span class="tx"><span class="g">{"Hair" if g == "hair" else "Skin"}</span><span class="n">{esc(c["n"])}</span>'
            f'<span class="k">{c["k"]} {"product" if c["k"] == 1 else "products"}</span></span><span class="go">{GO}</span></button>')
# the cards show the concerns that have a photo in assets/concerns, in this order; every category stays in the filter chips below
SHOW = ['anti-acne', 'skin-brightening-lightening', 'anti-ageing', 'dry-skin', 'sun-protection', 'vitiligo', 'lip-care', 'hair-care', 'trichoexito', 'baby-care', 'special-range']
POS = {'lip-care': '62% 50%', 'sun-protection': '55% 40%', 'baby-care': '45% 50%', 'hair-care': '45% 50%'}
BYID = {c['id']: c for c in C}
cat_btns = ''.join(concern(BYID[i]) for i in SHOW)
CK = {c['id']: c['k'] for c in C}
photos = ''.join(f'<img class="pp-ph{" on" if i == 0 else ""}" src="{CAT_IMG[cid]}" alt="" {"fetchpriority=\"high\" " if i == 0 else "loading=\"lazy\" "}decoding="async">' for i, (cid, _, _) in enumerate(SLIDES))
slide_data = json.dumps([{'id': cid, 'n': n, 'bg': bg, 'k': CK[cid]} for cid, n, bg in SLIDES])
dots = ''.join(f'<button type="button" class="pp-dot" aria-label="Show {n}"{" aria-current=\"true\"" if i == 0 else ""}></button>' for i, (_, n, _) in enumerate(SLIDES))
c0 = SLIDES[0]
chips = f'<button type="button" class="pp-chip" data-cat="all" aria-pressed="true">All <i>{nP}</i></button>' + ''.join(f'<button type="button" class="pp-chip" data-cat="{c["id"]}" aria-pressed="false">{esc(c["n"])} <i>{c["k"]}</i></button>' for c in C)
arrow = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3h8v8M13 3L3 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

main = f'''<main id="top">
<div class="pp-stack">
<section class="pp-hero" aria-labelledby="ppTitle" data-slides='{slide_data}'>
  <div class="wrap pp-hwrap">
    <div class="pp-txt" id="ppTxt">
      <span class="pp-eyebrow">Our Products</span>
      <h1 class="pp-h1" id="ppTitle">Care for every skin. <em>Every concern.</em></h1>
      <p class="pp-lead">{nP} dermatologist-trusted products across {nC} categories.</p>
      <form class="pp-search" role="search" onsubmit="return false"><label><span style="position:absolute;left:-9999px">Search products</span><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg><input id="ppQ" type="search" placeholder="Search products, e.g. sunscreen" autocomplete="off"></label><button type="submit" class="pp-sgo" id="ppGo" aria-label="Show results">{GO}</button></form>
      <a class="pp-shop" id="ppShop" href="#catalogue">Browse all products</a>
      <div class="pp-dots" role="group" aria-label="Slides">{dots}</div>
    </div>
    <div class="pp-pic" aria-hidden="true">{photos}</div>
  </div>
</section>

<section class="pp-sec" aria-labelledby="ppConcern">
  <div class="wrap">
    <div class="pp-head">
      <div><h2 class="pp-h2" id="ppConcern">Shop by <em>concern.</em></h2><p class="pp-sub">Pick a concern to see every product made for it.</p></div>
      <div class="pp-tabs" role="group" aria-label="Show concerns for"><button type="button" data-g="all" aria-pressed="true">All</button><button type="button" data-g="skin" aria-pressed="false">Skin</button><button type="button" data-g="hair" aria-pressed="false">Hair</button></div>
    </div>
    <div class="pp-rail" id="ppRail">{cat_btns}</div>
    <div class="pp-rfoot"><span class="pp-track" aria-hidden="true"><i id="ppTrack"></i></span><div class="pp-arrows"><button type="button" id="ppPrev" aria-label="Previous concerns">{BACK}</button><button type="button" id="ppNext" aria-label="Next concerns">{GO}</button></div></div>
  </div>
</section>

</div>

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

HERO_CSS = r'''<style>
/* ---------- Products page: hero (text panel left, photo right) and concern cards ---------- */
.pp-hero{padding:66px 0 0}
.pp-hero .pp-hwrap{display:grid;align-items:stretch;grid-template-columns:1fr 1fr;gap:0;width:100%;max-width:none;margin:0;padding:0;height:calc(100vh - 66px);height:calc(100svh - 66px);min-height:560px;max-height:860px}
.pp-txt{position:relative;border-radius:0;background:#f1dccb;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:clamp(28px,4vw,64px) clamp(24px,4vw,64px) clamp(64px,7vw,96px);transition:background-color .9s ease}
.pp-hero .pp-eyebrow{color:var(--ink);letter-spacing:.14em;font-size:13px;transition:opacity .4s ease}
.pp-hero .pp-h1{margin:18px 0 0;font-size:clamp(40px,4.4vw,80px);line-height:1.02}
.pp-hero .pp-h1 em{display:block;color:var(--red)}
.pp-hero .pp-lead{margin:20px 0 0;color:#4a4a4a;max-width:40ch}
.pp-hero .pp-search{position:relative;display:flex;align-items:center;width:min(100%,460px);margin-top:clamp(24px,3.4vh,36px);height:58px;border-radius:999px;background:#fff;padding:0 6px 0 0;box-sizing:border-box;max-width:none}
.pp-hero .pp-search label{flex:1;position:relative;height:100%}
.pp-hero .pp-search input{height:100%;border:0;background:transparent;box-shadow:none!important;padding-left:50px}
.pp-hero .pp-search label svg{position:absolute;left:20px;top:50%;transform:translateY(-50%);margin:0;width:19px;height:19px;fill:none;stroke:#8a8a8a;stroke-width:2}
.pp-hero .pp-search:focus-within{box-shadow:0 0 0 3px var(--ink)}
.pp-sgo{flex:0 0 46px;height:46px;border:0;border-radius:50%;background:var(--red);color:#fff;display:grid;place-items:center;cursor:pointer;transition:transform .3s ease,background-color .25s}
.pp-sgo:hover{transform:translateX(2px);background:#c9103f}
.pp-hero .pp-sgo svg{position:static;transform:none;margin:0}
.pp-sgo svg,.pp-cat .go svg,.pp-arrows svg{width:8px;height:12px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.pp-shop{margin-top:14px;display:inline-flex;align-items:center;height:54px;padding:0 34px;border-radius:999px;background:var(--ink);color:#fff;font-size:16px;font-weight:600;text-decoration:none;transition:background-color .25s}
.pp-shop:hover{background:var(--red)}
.pp-dots{position:absolute;left:50%;bottom:calc(clamp(24px,3vw,44px) + clamp(16px,2vw,24px));translate:-50% 0;display:flex;align-items:center;gap:6px}
.pp-dot{width:28px;height:28px;border:0;border-radius:50%;background:none;cursor:pointer;display:grid;place-items:center;position:relative}
.pp-dot::before{content:"";width:6px;height:6px;border-radius:50%;background:rgba(29,29,29,.4);transition:background-color .3s}
.pp-dot::after{content:"";position:absolute;inset:3px;border-radius:50%;border:1.5px solid var(--ink);opacity:0;transform:scale(.6);transition:opacity .3s,transform .3s}
.pp-dot[aria-current="true"]::before{background:var(--ink)}
.pp-dot[aria-current="true"]::after{opacity:1;transform:none}
.pp-dot:focus-visible{outline:2px solid var(--red);outline-offset:2px}
.pp-pic{position:relative;border-radius:0;overflow:hidden;background:#eee}
.pp-ph{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transform:scale(1.05);transition:opacity 1s ease,transform 6s ease-out}
.pp-ph.on{opacity:1;transform:none}
/* parallax: the hero stays pinned while the Shop by concern panel slides up over it */
.pp-stack{position:relative}
.pp-hero{position:sticky;top:var(--pp-stick,0px);z-index:0}
.pp-stack .pp-sec{z-index:3}
/* concern cards */
.pp-sec{position:relative;z-index:3;margin-top:calc(-1 * clamp(24px,3vw,44px));background:#fff;border-radius:clamp(24px,3vw,44px) clamp(24px,3vw,44px) 0 0;padding-top:clamp(48px,5vw,80px)}
.pp-tabs{display:flex;gap:6px}
.pp-tabs button{font:600 14px/1 var(--font,Manrope),sans-serif;color:var(--ink);background:none;border:0;padding:12px 20px;border-radius:999px;cursor:pointer;transition:background-color .25s}
.pp-tabs button:hover{background:#f4f2ef}
.pp-tabs button[aria-pressed="true"]{background:#ece7e0}
.pp-rail{gap:16px;margin-right:0;padding-right:0}
.pp-cat{position:relative;flex:0 0 calc((100% - 48px) / 4.2);min-height:clamp(400px,32vw,470px);background:#f4f2ef;border-radius:22px;padding:8px 8px 22px;transition:background-color .3s}
.pp-cat[hidden]{display:none}
.pp-cat:hover{background:#ede8e1}
.pp-cat .bd{position:absolute;left:20px;top:20px;z-index:1;padding:7px 12px;border-radius:999px;background:var(--red);color:#fff;font-size:12px;font-weight:700;line-height:1}
.pp-cat .ph{flex:1;aspect-ratio:auto;background:#e9e4dc;border-radius:16px;overflow:hidden;padding:0;margin-bottom:18px;display:block;position:relative}
.pp-cat img{position:absolute;inset:0;width:100%;height:100%;max-width:none;object-fit:cover;mix-blend-mode:normal;transition:transform .9s cubic-bezier(.2,.7,.2,1)}
.pp-cat:hover img{transform:scale(1.05)}
.pp-cat .ph::after{display:none}
.pp-cat.on{box-shadow:inset 0 0 0 2px var(--red)}
.pp-cat .tx{display:flex;flex-direction:column;gap:4px;padding:0 64px 0 12px}
.pp-cat .g{font-size:13px;color:#8a8a8a}
.pp-cat .n{margin:0;font-size:19px;font-weight:700;line-height:1.2;color:var(--ink)}
.pp-cat .k{position:static;min-width:0;height:auto;padding:0;background:none;display:block;font-size:15px;font-weight:500;color:#6d6d6d}
.pp-cat .go{position:absolute;right:20px;bottom:22px;width:42px;height:42px;border-radius:50%;background:var(--ink);color:#fff;display:grid;place-items:center;transition:background-color .25s,transform .3s}
.pp-cat:hover .go,.pp-cat.on .go{background:var(--red);transform:translateX(3px)}
.pp-cat:hover .n,.pp-cat.on .n{color:var(--ink)}
.pp-cat:focus-visible{outline:3px solid var(--red);outline-offset:3px}
.pp-rfoot{margin-top:clamp(22px,2.6vw,34px);display:flex;align-items:center;justify-content:space-between;gap:24px}
.pp-track{position:relative;width:min(240px,40%);height:2px;background:#e4ded5;overflow:hidden}
.pp-track i{position:absolute;left:0;top:0;bottom:0;background:var(--ink);transition:transform .3s ease,width .3s ease}
.pp-rfoot .pp-arrows{display:flex;gap:10px}
.pp-rfoot .pp-arrows button{all:unset;box-sizing:border-box;width:46px;height:46px;border-radius:50%;border:1px solid #d9d3ca;background:#fff;color:var(--ink);display:grid;place-items:center;cursor:pointer;transition:background-color .25s,border-color .25s,color .25s,opacity .25s}
.pp-rfoot .pp-arrows button:hover:not([disabled]){background:var(--ink);border-color:var(--ink);color:#fff}
.pp-rfoot .pp-arrows button[disabled]{opacity:.35;cursor:default}
.pp-rfoot .pp-arrows button:focus-visible{outline:3px solid var(--red);outline-offset:3px}
@media (max-width:1100px){.pp-cat{flex-basis:calc((100% - 32px) / 2.6)}}
@media (max-width:760px){
  .pp-hero .pp-hwrap{grid-template-columns:1fr;grid-template-rows:40vh auto;height:auto;max-height:none;min-height:0}
  .pp-txt{padding:40px 22px 72px}
  .pp-pic{order:-1}
  .pp-head{flex-direction:column;align-items:flex-start}
  .pp-cat{flex-basis:72vw;min-height:350px}
  .pp-rfoot .pp-arrows{display:flex}
  .pp-tabs button{padding:10px 16px}
}
@media (prefers-reduced-motion:reduce){.pp-ph,.pp-txt{transition:none}.pp-hero{position:relative;top:auto}}
</style>
'''

page_js = js_open(sh['expand']) + r'''  /* catalogue */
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
    if (p.u) return '<a class="pp-card" href="' + p.u + '" ' + d + '>' + inner + '<span class="go">View product' + ARW + '</span></a>';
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

  /* concern rail: tabs show skin or hair concerns; arrows step by two cards; the line shows how far along you are */
  const rail = $('#ppRail'), prev = $('#ppPrev'), next = $('#ppNext'), track = $('#ppTrack');
  const upd = () => { const max = rail.scrollWidth - rail.clientWidth, f = Math.min(1, rail.clientWidth / rail.scrollWidth);
    track.style.width = f * 100 + '%'; track.style.transform = 'translateX(' + (max > 0 ? rail.scrollLeft / max * (1 / f - 1) * 100 : 0) + '%)';
    prev.disabled = rail.scrollLeft < 4; next.disabled = rail.scrollLeft >= max - 4; };
  const step = d => { const c = rail.querySelector('.pp-cat:not([hidden])'); rail.scrollBy({left: d * (c.offsetWidth + 16) * 2, behavior: reduce ? 'auto' : 'smooth'}); };
  prev.addEventListener('click', () => step(-1)); next.addEventListener('click', () => step(1));
  rail.addEventListener('scroll', upd, {passive: true}); addEventListener('resize', upd); upd();
  $$('.pp-tabs button').forEach(b => b.addEventListener('click', () => {
    $$('.pp-tabs button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    $$('.pp-cat').forEach(c => { c.hidden = b.dataset.g !== 'all' && c.dataset.g !== b.dataset.g; });
    rail.scrollLeft = 0; upd(); }));

  /* search: the round button (or Enter) jumps to the results */
  $('#ppGo').addEventListener('click', () => go($('#catalogue'), -parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--pp-hdr')) + 1));

  /* parallax: a hero taller than the screen pins once its foot is in view, so all of it is seen */
  const stick = () => { const h = $('.pp-hero').offsetHeight; document.documentElement.style.setProperty('--pp-stick', Math.min(0, innerHeight - h) + 'px'); };
  stick(); addEventListener('resize', stick);

  /* hero: the text stays; every 6 seconds the photo changes; dots jump; pauses off screen */
  (() => {
    const hero = $('.pp-hero'), S = JSON.parse(hero.dataset.slides), ph = $$('.pp-ph'), dots = $$('.pp-dot'), shop = $('#ppShop');
    let i = 0, t = 0, vis = true;
    const show = k => { i = (k + S.length) % S.length; const d = S[i];
      ph.forEach((p, j) => p.classList.toggle('on', j === i)); dots.forEach((b, j) => b.setAttribute('aria-current', String(j === i))); run(); };
    const run = () => { clearTimeout(t); if (!reduce && vis && !document.hidden) t = setTimeout(() => show(i + 1), 6000); };
    dots.forEach((b, j) => b.addEventListener('click', () => show(j)));
    shop.addEventListener('click', e => { e.preventDefault(); setCat('all', true); });
    new IntersectionObserver(e => { vis = e[0].isIntersecting; run(); }).observe(hero);
    document.addEventListener('visibilitychange', run); run();
  })();

  /* sticky filter bar: hairline once it sticks; keep its offset in step with the header height */
  const bar = $('#ppBar');
  const syncH = () => { const h = hdr.querySelector('.main').getBoundingClientRect().bottom; document.documentElement.style.setProperty('--pp-hdr', Math.max(0, Math.round(h)) + 'px'); };
  const onScroll = () => { syncH(); bar.classList.toggle('stuck', bar.getBoundingClientRect().top <= parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--pp-hdr')) + 1); };
  addEventListener('scroll', onScroll, {passive: true}); addEventListener('resize', onScroll); setTimeout(onScroll, 60); onScroll();

''' + JS_CLOSE

out = assemble(sh, PP_CSS + HERO_CSS, 'Products | UBIK Solutions', 'Browse UBIK Solutions dermatology and cosmetology products by concern.', main,
               '<script type="application/json" id="ppData">' + data.replace('</', '<\\/') + '</script>\n', page_js)
open(os.path.join(repo, 'products.html'), 'w', encoding='utf-8').write(out)
print('products.html', len(out), 'bytes;', nP, 'products,', nC, 'categories')
