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

hero_imgs = [c['img'] for c in C if c['id'] in ('anti-acne', 'hair-care', 'sun-protection')]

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

''' + JS_CLOSE

out = assemble(sh, PP_CSS, 'Products | UBIK Solutions', 'Browse UBIK Solutions dermatology and cosmetology products by concern.', main,
               '<script type="application/json" id="ppData">' + data.replace('</', '<\\/') + '</script>\n', page_js)
open(os.path.join(repo, 'products.html'), 'w', encoding='utf-8').write(out)
print('products.html', len(out), 'bytes;', nP, 'products,', nC, 'categories')
