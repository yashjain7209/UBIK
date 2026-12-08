import re, html, json, subprocess, sys, os
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
src = open(os.path.join(out, '..', 'cat.html'), encoding='utf-8', errors='ignore').read()
cats = []
for m in re.finditer(r'href="(https://ubiksolution.com/product-category/([^"/]+)/)"', src):
    if m.group(2) not in [c['slug'] for c in cats]:
        cats.append({'slug': m.group(2), 'url': m.group(1)})
imgs = dict((html.unescape(a), u) for u, a in re.findall(r'<img class="img-fluid" src="([^"]+)" alt="([^"]*)"', src))
def get(u):
    return subprocess.run(['curl', '-sL', '-A', 'Mozilla/5.0', u], capture_output=True).stdout.decode('utf-8', 'ignore')
for c in cats:
    prods, page, seen = [], 1, set()
    while page < 6:
        u = c['url'] + ('' if page == 1 else 'page/%d/' % page)
        s = get(u)
        if page == 1:
            t = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
            c['title'] = html.unescape(re.sub('<[^>]+>', '', t.group(1)).strip()) if t else c['slug']
            d = re.search(r'class="term-description"[^>]*>(.*?)</div>', s, re.S)
            c['desc'] = html.unescape(re.sub('<[^>]+>', ' ', d.group(1))).strip() if d else ''
        found = 0
        for blk in s.split('<!--featured-imagebox-->')[1:]:
            a = re.search(r'<h3><a href="(https://ubiksolution.com/product/[^"]+)">(.*?)</a></h3>', blk, re.S)
            im = re.search(r'<img class="img-fluid" src="([^"]+)"', blk)
            ct = re.search(r'class="ser_cate">(.*?)<', blk)
            buy = re.search(r'href="(https?://(?:www\.)?mydermastore\.in/[^"]+)"', blk)
            if not a or a.group(1) in seen: continue
            seen.add(a.group(1)); found += 1
            prods.append({'url': a.group(1), 'name': html.unescape(a.group(2)).strip(), 'img': im.group(1) if im else '', 'cat': html.unescape(ct.group(1)) if ct else '', 'buy': buy.group(1) if buy else ''})
        if not found or ('/page/%d/' % (page + 1)) not in s: break
        page += 1
    c['products'] = prods
    print(c['slug'], len(prods), file=sys.stderr)
for c in cats:
    for k, v in imgs.items():
        if v and c['slug'].replace('-', '') in v.lower().replace('-', '').replace('_', ''): c.setdefault('cover', v)
json.dump({'cats': cats, 'covers': imgs}, open(os.path.join(out, 'data.json'), 'w'), indent=1)
