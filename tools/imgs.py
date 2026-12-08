import json, re, os, sys, subprocess, html, io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
base = sys.argv[1]; repo = sys.argv[2]
d = json.load(open(os.path.join(base, 'out', 'data.json')))
src = open(os.path.join(base, 'cat.html'), encoding='utf-8', errors='ignore').read()
# category names in page order, paired with their links (same block order)
order = re.findall(r'<a href="https://ubiksolution.com/product-category/([^"/]+)/"[^>]*>\s*<img class="img-fluid" src="([^"]+)" alt="([^"]*)"', src)
if not order:
    links = re.findall(r'href="https://ubiksolution.com/product-category/([^"/]+)/"', src)
    seen = []; [seen.append(l) for l in links if l not in seen]
    alts = re.findall(r'<img class="img-fluid" src="([^"]+)" alt="([^"]*)"', src)
    order = [(seen[i], alts[i][0], alts[i][1]) for i in range(min(len(seen), len(alts)))]
names = {s: (html.unescape(a), u) for s, u, a in order}
os.makedirs(os.path.join(repo, 'assets/products'), exist_ok=True)
os.makedirs(os.path.join(repo, 'assets/pcat'), exist_ok=True)
def fetch(u):
    return subprocess.run(['curl', '-sL', '-A', 'Mozilla/5.0', u], capture_output=True).stdout
def conv(u, out, mx, q=80):
    if os.path.exists(out): return out
    b = fetch(u)
    try:
        im = Image.open(io.BytesIO(b)); im.load()
    except Exception as e:
        print('FAIL', u, e, file=sys.stderr); return ''
    im = im.convert('RGBA') if im.mode in ('P', 'LA', 'RGBA') else im.convert('RGB')
    # trim fully transparent / near-white borders on product shots so they sit evenly on the card
    if im.mode == 'RGBA':
        bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
        if bb: im = im.crop(bb)
    im.thumbnail((mx, mx), Image.LANCZOS)
    im.save(out, 'WEBP', quality=q, method=6)
    return out
def slug(u):
    return re.sub(r'[^a-z0-9]+', '-', os.path.splitext(os.path.basename(u))[0].lower()).strip('-')
cats = []
jobs = []
for c in d['cats']:
    nm, cov = names.get(c['slug'], (c['slug'].replace('-', ' ').title(), c.get('cover')))
    cats.append({'slug': c['slug'], 'name': nm, 'cover': cov, 'products': c['products']})
with ThreadPoolExecutor(8) as ex:
    futs = {}
    for c in cats:
        if c['cover']:
            futs[('c', c['slug'])] = ex.submit(conv, c['cover'], os.path.join(repo, 'assets/pcat', c['slug'] + '.webp'), 900, 78)
        for p in c['products']:
            if p['img'] and ('p', p['img']) not in futs:
                futs[('p', p['img'])] = ex.submit(conv, p['img'], os.path.join(repo, 'assets/products', slug(p['img']) + '.webp'), 560, 82)
    res = {k: f.result() for k, f in futs.items()}
outp = {}
for c in cats:
    c['coverLocal'] = 'assets/pcat/' + c['slug'] + '.webp' if res.get(('c', c['slug'])) else ''
    for p in c['products']:
        p['imgLocal'] = 'assets/products/' + slug(p['img']) + '.webp' if res.get(('p', p['img'])) else ''
json.dump(cats, open(os.path.join(base, 'out', 'cats.json'), 'w'), indent=1)
print(len(cats), sum(len(c['products']) for c in cats), sum(1 for v in res.values() if v), 'images ok')
