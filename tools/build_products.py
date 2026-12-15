"""Build products.html from the homepage's shell (styles, icon sprite, header, footer) plus the catalogue scraped from ubiksolution.com."""
import json, re, sys, html, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_shell import load, NAMES, tcase, esc, PP_CSS, js_open, JS_CLOSE, assemble
repo, cats_json = sys.argv[1], sys.argv[2]
cats = json.load(open(cats_json))

sh = load(repo)

# ---------- catalogue ----------
# products, concerns, types and companies come from UBIK's product sheets (tools/import_sheets.py -> tools/products.json);
# photos and Buy links from the old site's catalogue
D0 = json.load(open(os.path.join(repo, 'tools', 'products.json')))
UNIT_END = re.compile(r'\s*\d+(\.\d+)?\s*(gm|g|ml)$', re.I)
def pname(p):
    n = p['name'] if not p.get('not_in_sheet') else re.sub(r'\s*\(.*?\)', '', tcase(p['site_name']))
    if len(p['packs']) > 1: n = UNIT_END.sub('', n)
    return ' '.join(w[0].upper() + w[1:] if w[:1].islower() else w for w in n.split())
P = []
for p in D0['products']:
    q = {'n': pname(p), 'img': p.get('img') or 'assets/products/coming-soon-7-scaled.webp', 'c': p['concerns'], 't': p['type'],
         'd': p['div'] or '', 'pk': ' · '.join(p['packs']), 'buy': p.get('buy', '')}
    if p['site'] and os.path.exists(os.path.join(repo, 'tools', 'products', p['site'] + '.json')): q['u'] = 'product-' + p['site'] + '.html'
    P.append(q)
P.sort(key=lambda p: p['n'].lower())
def counted(items, key):
    for it in items: it['k'] = sum(1 for p in P if (it['id'] in p[key] if key == 'c' else p[key] == it['id']))
    return [it for it in items if it['k']]
C = counted(D0['concerns'], 'c'); T = counted(D0['types'], 't'); V = counted(D0['divisions'], 'd')
data = json.dumps({'cats': C, 'types': T, 'divs': V, 'prods': P}, ensure_ascii=False, separators=(',', ':'))
nP, nC = len(P), len(C)

GO = '<svg viewBox="0 0 8 12" aria-hidden="true"><path d="M1.5 1.5 6 6l-4.5 4.5"/></svg>'
BACK = '<svg viewBox="0 0 8 12" aria-hidden="true"><path d="M6.5 1.5 2 6l4.5 4.5"/></svg>'
BYID = {c['id']: c for c in C}
TOP = max(C, key=lambda c: c['k'])['id']
def concern(cid, img):
    c = BYID[cid]; g = c['g']
    badge = '<span class="bd">Most products</span>' if cid == TOP else ''
    return (f'<button type="button" class="pp-cat" data-cat="{cid}" data-g="{g}">{badge}'
            f'<span class="ph"><img src="assets/concerns/{img}.webp" alt="" loading="lazy" decoding="async" style="object-position:{POS.get(img, "50% 50%")}"></span>'
            f'<span class="tx"><span class="g">{"Hair" if g == "hair" else "Skin"}</span><span class="n">{esc(c["n"])}</span>'
            f'<span class="k">{c["k"]} {"product" if c["k"] == 1 else "products"}</span></span><span class="go">{GO}</span></button>')
# the cards show the concerns that have a photo (concern id -> photo in assets/concerns), in this order; every concern is in the chips below
SHOW = [('anti-acne', 'anti-acne'), ('skin-brightening', 'skin-brightening-lightening'), ('anti-ageing', 'anti-ageing'), ('moisturisers', 'dry-skin'),
        ('sun-protection', 'sun-protection'), ('vitiligo', 'vitiligo'), ('lip-care', 'lip-care'), ('hair-care', 'hair-care'), ('hair-growth', 'trichoexito'),
        ('baby-care', 'baby-care'), ('special-range', 'special-range')]
POS = {'lip-care': '62% 50%', 'sun-protection': '55% 40%', 'baby-care': '45% 50%', 'hair-care': '45% 50%'}
cat_btns = ''.join(concern(i, img) for i, img in SHOW)
chips = f'<button type="button" class="pp-chip" data-cat="all" aria-pressed="true">All <i>{nP}</i></button>' + ''.join(f'<button type="button" class="pp-chip" data-cat="{c["id"]}" aria-pressed="false">{esc(c["n"])} <i>{c["k"]}</i></button>' for c in C)
def sel(id_, label, allname, items):
    return (f'<label class="pp-sort pp-filt"><span style="position:absolute;left:-9999px">{label}</span><select id="{id_}"><option value="all">{allname}</option>'
            + ''.join(f'<option value="{it["id"]}">{esc(it["n"])} ({it["k"]})</option>' for it in items) + '</select></label>')
filters = sel('ppType', 'Filter by product type', 'All types', T) + sel('ppDiv', 'Filter by company', 'All companies', V)
arrow = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3h8v8M13 3L3 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

main = f'''<main id="top">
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

<section class="pp-cat-sec" id="catalogue" aria-labelledby="ppListTitle">
  <div class="pp-bar" id="ppBar"><div class="wrap">
    <div class="pp-chips" id="ppChips" role="group" aria-label="Filter by concern">{chips}</div>
    <div class="pp-sels">{filters}<label class="pp-sort"><span style="position:absolute;left:-9999px">Sort products</span><select id="ppSort"><option value="az">Name A–Z</option><option value="za">Name Z–A</option></select></label></div>
  </div></div>
  <div class="wrap">
    <div class="pp-meta"><h2 id="ppListTitle">All products</h2><p id="ppCount" role="status"></p></div>
    <div class="pp-grid" id="ppGrid"></div>
    <div class="pp-empty" id="ppEmpty" hidden><b>No products match these filters.</b>Try another product type or company, or clear the filters.<br><br><button type="button" class="btn-brk" id="ppReset"><svg class="l" viewBox="94 612 53 78" aria-hidden="true"><use href="#ch-l"/></svg>Show all products<svg class="r" viewBox="226 612 53 78" aria-hidden="true"><use href="#ch-r"/></svg></button></div>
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
/* ---------- Products page: concern cards ---------- */
.pp-cat .go svg,.pp-arrows svg{width:8px;height:12px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
/* concern cards */
.pp-sec{position:relative;background:#fff;padding-top:calc(66px + clamp(40px,5vw,80px))}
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
.pp-sels{display:flex;gap:8px;flex:none}
.pp-filt select{width:158px;text-overflow:ellipsis}
.pp-card .pk{display:block;margin-top:6px;font-size:13px;color:#8a8a8a}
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
  .pp-head{flex-direction:column;align-items:flex-start}
  .pp-cat{flex-basis:72vw;min-height:350px}
  .pp-rfoot .pp-arrows{display:flex}
  .pp-tabs button{padding:10px 16px}
  .pp-bar .wrap{flex-wrap:wrap}
  .pp-chips{flex-basis:100%}
  .pp-sels{width:100%}
  .pp-filt{flex:1;min-width:0}
  .pp-filt select{width:100%;max-width:none;color:var(--ink);padding:0 30px 0 14px;font-size:13px;text-overflow:ellipsis}
  .pp-filt::after{right:14px}
  .pp-card .pk{font-size:12px}
}
</style>
'''

page_js = js_open(sh['expand']) + r'''  /* catalogue */
  const D = JSON.parse(document.getElementById('ppData').textContent);
  const CAT = Object.fromEntries(D.cats.map(c => [c.id, c])), TYP = Object.fromEntries(D.types.map(t => [t.id, t])), DIV = Object.fromEntries(D.divs.map(v => [v.id, v]));
  const grid = $('#ppGrid'), count = $('#ppCount'), title = $('#ppListTitle'), empty = $('#ppEmpty'), moreWrap = $('#ppMoreWrap'), moreT = $('#ppMoreT');
  const q = $('#ppQ') || {value: '', addEventListener() {}}, sortSel = $('#ppSort'), typSel = $('#ppType'), divSel = $('#ppDiv');
  const STEP = 24; let cat = 'all', shown = STEP, list = [];
  const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  D.prods.forEach(p => { p.s = norm(p.n + ' ' + p.c.map(c => CAT[c].n).join(' ') + ' ' + TYP[p.t].n + ' ' + (p.d ? DIV[p.d].n : '')); });
  const esc = s => s.replace(/[&<>"]/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[ch]));
  const ARW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3h8v8M13 3L3 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const card = (p, i) => {
    const ct = CAT[cat !== 'all' && p.c.includes(cat) ? cat : p.c[0]].n, d = 'style="animation-delay:' + Math.min(i % STEP, 12) * 35 + 'ms"';
    const inner = '<span class="ph"><img src="' + p.img + '" alt="' + esc(p.n) + '" loading="lazy" decoding="async"></span><span class="ct">' + esc(ct) + '</span><h3>' + esc(p.n) + '</h3>' + (p.pk ? '<span class="pk">' + esc(p.pk) + '</span>' : '');
    if (p.u) return '<a class="pp-card" href="' + p.u + '" ' + d + '>' + inner + '<span class="go">View product' + ARW + '</span></a>';
    return p.buy ? '<a class="pp-card" href="' + p.buy + '" target="_blank" rel="noopener" ' + d + '>' + inner + '<span class="go"><span class="gl">Buy on My Derma Store</span><span class="gs">Buy online</span>' + ARW + '</span></a>'
                 : '<div class="pp-card" ' + d + '>' + inner + '<span class="go rx">Available on prescription</span></div>';
  };
  const render = (keep) => {
    const t = norm(q.value.trim()), words = t.split(/\s+/).filter(Boolean);
    list = D.prods.filter(p => (cat === 'all' || p.c.includes(cat)) && (typSel.value === 'all' || p.t === typSel.value) && (divSel.value === 'all' || p.d === divSel.value) && words.every(w => p.s.includes(w)));
    if (sortSel.value === 'za') list = list.slice().reverse();
    if (!keep) shown = STEP;
    const from = keep ? grid.children.length : 0;
    if (!keep) grid.innerHTML = '';
    grid.insertAdjacentHTML('beforeend', list.slice(from, shown).map((p, i) => card(p, from + i)).join(''));
    const parts = [cat === 'all' ? '' : CAT[cat].n, typSel.value === 'all' ? '' : TYP[typSel.value].n, divSel.value === 'all' ? '' : DIV[divSel.value].n].filter(Boolean);
    const name = parts.length ? parts.join(' · ') : 'All products';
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
  $('#ppReset').addEventListener('click', () => { q.value = ''; typSel.value = 'all'; divSel.value = 'all'; setCat('all', false); });
  [sortSel, typSel, divSel].forEach(el => el.addEventListener('change', () => render()));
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

  /* sticky filter bar: hairline once it sticks; keep its offset in step with the header height */
  const bar = $('#ppBar');
  const syncH = () => { const h = hdr.querySelector('.main').getBoundingClientRect().bottom; document.documentElement.style.setProperty('--pp-hdr', Math.max(0, Math.round(h)) + 'px'); };
  const onScroll = () => { syncH(); bar.classList.toggle('stuck', bar.getBoundingClientRect().top <= parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--pp-hdr')) + 1); };
  addEventListener('scroll', onScroll, {passive: true}); addEventListener('resize', onScroll); setTimeout(onScroll, 60); onScroll();

''' + JS_CLOSE

out = assemble(sh, PP_CSS + HERO_CSS, 'Products | UBIK Solutions', 'Browse UBIK Solutions dermatology and cosmetology products by concern.', main,
               '<script type="application/json" id="ppData">' + data.replace('</', '<\\/') + '</script>\n', page_js)
# products.html has since been refined by hand (company section, search, logos, spacing, mobile pass), so this
# build no longer reproduces it. Write to a side file unless --overwrite is passed, so a rebuild can't wipe that work.
dest = 'products.html' if '--overwrite' in sys.argv else 'products.generated.html'
open(os.path.join(repo, dest), 'w', encoding='utf-8').write(out)
print('wrote', dest)
print('products.html', len(out), 'bytes;', nP, 'products,', nC, 'categories')
