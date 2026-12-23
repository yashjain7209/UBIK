"""Build tools/products.json from UBIK's product sheets.

usage: python3 tools/import_sheets.py <repo> <concern-wise.xlsx> <division-wise.xlsx>

The concern-wise sheet is the master list: every row is a pack, with its type and concern.
Rows of the same product (same site page) merge into one product with all its packs.
SITE maps each row (1-based, after the two header rows) to the product's slug on the old site,
which gives the photo, the product page and the Buy link; rows with no slug are new products.
The division-wise sheet gives each product's company. Prices in it are not used."""
import sys, os, re, json, difflib, openpyxl
repo, concern_x, div_x = sys.argv[1:4]

SITE = {1:'acmed-face-wash-70gm',2:'acmed-face-wash-70gm',3:'acmed-plus-face-wash',4:'actreat-gel',5:'av-next-500mg',6:'benzonext-2-5-gel',
7:'benzonext-5-gel',8:'benzonext-c-gel',9:'benzonext-facewash',10:'ethidox-lb-capsules',11:'ethitret-10-capsules',12:'ethitret-10-capsules',
13:'o-wash-face-wash',14:'saligly-body-back-acne-spray',15:'saligly-pads',16:'sebogel-skin-gel',17:'sebollic-salicylic-acid-serum',18:'sebonia-serum',
19:'sefpil-cream',20:'aczee-serum',21:'akmasq',22:'cutishine-face-wash',23:'saligly-peeling-solution',24:'instafil-gel',25:'liftage-serum',
26:'liftage-daily-collagen-beauty-shot',27:'reti-k-cream',28:'billacare-m-tablets',29:'billacare-20-tablets',30:'billacare-20-tablets',
31:'ethizine-10-tablets',32:'ethizine-2-5-tablets',33:'ethizine-5-tablets',34:'m-zine-tablets',35:'amonext-cream',36:'amonext-cream',
37:'f-next-powder-75g',38:'itranext-100mg-capsules',39:'itranext-sb-130-capsule',40:'itraplus-200mg-capsules',41:'itrard-100mg-capsules',
42:'itrard-200mg-capsules',43:'ketonext-af-lotion',44:'ketonext-cream-100gm',45:'ketonext-cream-30gm',46:'ketonext-ct-shampoo',47:'ketonext-shampoo',
48:'ketonext-soap',49:'ketonext-s-shampoo',50:'lulinext-cream-30gm',51:'lulinext-cream-30gm',52:'lulinext-lotion-spray',54:'lulinext-sl-cream',
55:'selenext-wash',56:'terbinext-cream',57:'terbinext-tablets-250mg',58:'terbinext-tablets-500mg',60:'desonext-lotion',61:'bintreat-cream',
62:'mupinext-cream',63:'sweatnil-max',64:'sweatnil-gel',65:'iv-scab-12-tablets',66:'noscab-lotion',67:'noscab-soap',68:'epiclin-lotion',
69:'epiplus-lotion-100ml',70:'nutraclin-cleanser',71:'ospis-soap',72:'vizigly-pluse-soap',73:'vizigly-soap',74:'chocolite-scrub',75:'halixir-hair-oil',
76:'seren-conditioner',77:'seren-shampoo-100ml',78:'seren-shampoo-100ml',80:'trichoexito-hair-mask',81:'trichoexito-nourishing-conditioner',
82:'trichoexito-nourishing-shampoo',83:'trichoexito-repair-keratin-serum',84:'tricholys-intensive-grey-hair-serum',85:'tricholys-tablets',
86:'trichospire-shampoo',87:'trichospire-shampoo',88:'trichospire-hair-mask',89:'trichoz-serum-100ml',90:'trichoz-serum-50ml',92:'d-ride-tablets',
93:'foligain-hair-lotion',94:'h-wash-shampoo-100ml',95:'h-wash-shampoo-100ml',97:'minosilk-2-5-tablet',98:'minosilk-5',99:'minosilk-cafy',
100:'minosilk-f-solution',101:'minosilk-f-solution',102:'trichoexito-minoxidil-topical-solution',103:'trichoexito-minoxidil-topical-solution',
104:'trichospire-serum',105:'trichospire-serum',106:'tricho-5-capsules',107:'trichoexito-hair-kit',108:'trichospire-f-hair-kit',109:'trichospire-hair-kit',
110:'trichospire-m-hair-kit',111:'trichoz-plus-tablets',112:'yorgain-protein-powder-400g',113:'yorgain-protein-powder-400g',114:'hairvita-plus-tablets',
115:'hairvita-tablets',116:'lipz-lip-moisturiser',117:'lipzlite-lightening-cream',118:'nappicalm-diaper-rash-cream',119:'olebest-baby-massage-oil',
120:'olebest-baby-shampoo',121:'olebest-baby-body-wash',122:'olebest-bubble-bath-wash',123:'olebest-soap',124:'olebest-syrup',125:'olebest-h-cream',
126:'acitinext-25mg',127:'ethinib-tablets',129:'ethitar-soap',130:'psoranext-50mg-capsules',131:'psoranext-tac-ointment',132:'psoranext-c-ointment',
133:'a2lite-cream-20-grams',134:'bb-lite-cream',135:'cuticans-cream',136:'epishine-face-wash-200ml',137:'epishine-face-wash-70ml',138:'epishine-plus-serum',
139:'ethiglo-body-wash',140:'ethiglo-et-effervescent-tablets',141:'ethiglo-face-wash-70gm',142:'ethiglo-face-wash-70gm',143:'ethiglo-injection',
144:'ethiglo-plus-face-wash',145:'ethiglo-sheet-mask',146:'ethiglo-body-lotion',147:'ethiglo-serum',148:'ethiglo-soap',149:'facemed-gel',
150:'glomed-c-face-wash',151:'glutafine-face-wash-70g',152:'glutafine-face-wash-70g',153:'glutafine-soap',154:'kozilite-h-cream',155:'kozilite-h-serum',
156:'kozilite-lotion-100gm',157:'kozilite-lotion-100gm',158:'kozimax-cream-15gm',159:'kozimax-cream-15gm',160:'triolite-cream',161:'triolite-forte',
162:'triolite-tablets',163:'triolite-500-tablets',164:'triolite-tx-serum',165:'ethiglo-moisturizer',166:'cuticans-capsules',167:'cutishine-tablets',
168:'ethiglo-plus-tablets',169:'ethiglo-spray',170:'ethiglo-tablets',171:'epi-1000-tablets',172:'epieff-effervescent-tablets',
173:'epieff-z-effervescent-tablets',174:'resi-v-d3-chewable-tab',175:'vitabiz-m-tab',176:'buttermax-cream',177:'cetylex-cream',178:'d-wash-face-wash',
179:'fytocera-cream',180:'gnext-cream',181:'hyalu-serum',182:'hyalugel',183:'hyalugel-plus-gel',184:'hydrofil-cream-100gm',185:'hydrofil-cream-100gm',
186:'hydrofil-cream-100gm',187:'hydrofil-lotion-100ml',188:'hydrofil-lotion-100ml',189:'hydromax-cream-100gm',190:'hydromax-cream-100gm',
191:'hydromax-ct-cream',192:'hydromax-lotion',193:'lipidz-moisturizing-baby-cream',194:'lipidz-baby-moisturizing-lotion',195:'lipidz-cream',196:'lipidz-cream',
197:'caladew-lotion',198:'ethifex-180-tablets',199:'ethitrex-7-5mg-tablets',200:'prilido-cream-5g',201:'roxinext-150-tablets',202:'salipaint-lotion',
203:'clonext-cream',204:'clonext-s-lotion-30ml',205:'clonext-s-ointment',206:'clonext-s-ointment',207:'ethimom-cream-30g',208:'ethimom-lotion-30ml',
209:'360-block-sunscreen-gel',210:'ac-screen-sunscreen',211:'coming-soon',213:'ethisun-sunscreen-cream',214:'ethisun-sunscreen-cream',
215:'hydrasun-moisturising-sunscreen-cream-50gm',216:'hydrasun-moisturising-sunscreen-cream-50gm',217:'hydrasun-moisturising-sunscreen-cream-50gm',
218:'o-screen-gold-tablets',219:'o-screen-tablets',220:'uvmed-tinted-sunscreen-gel',221:'z-block-kids-sunscreen',222:'z-block-sunscreen-gel',
223:'z-stick',224:'vitinext-cream',225:'vitinext-lotion',226:'vitinext-plus-tablets',227:'vitinext-tablets'}

# concerns as the sheet names them -> the concerns shown on the site (a row with "&" gets each part)
CONCERN = {'Anti-Acne':'anti-acne','Skin Brightening':'skin-brightening','Skin Brightening Supplements':'skin-brightening','Anti-Aging':'anti-ageing',
'Anti-Allergic':'anti-allergic','Anti-Fungal':'anti-fungal','Psoriasis Treatment':'psoriasis','Anti-Microbial':'anti-microbial',
'Anti-Perspirant':'anti-perspirant','Anti-Scabies':'anti-scabies','Body Cleanser':'body-cleansers','Exfoliator':'body-cleansers',
'Hair Care':'hair-care','Hair Growth':'hair-growth','Hair Growth Supplements':'hair-supplements','Hair Supplements':'hair-supplements',
'Lip Moisturization':'lip-care','Lip Moisturization & Brightening':'lip-care','Pediatric Dermatology':'baby-care','Skin Care Supplements':'skin-supplements',
'Skin Moisturization':'moisturisers','Special Range':'special-range','Steroids':'steroids','Sun Protection':'sun-protection','Vitiligo Treatment':'vitiligo'}
CONCERNS = [('anti-acne','Anti-Acne','skin'),('skin-brightening','Skin Brightening','skin'),('anti-ageing','Anti-Ageing','skin'),
('moisturisers','Moisturisers','skin'),('sun-protection','Sun Protection','skin'),('anti-fungal','Anti-Fungal','skin'),('anti-allergic','Anti-Allergic','skin'),
('psoriasis','Psoriasis','skin'),('vitiligo','Vitiligo','skin'),('anti-microbial','Anti-Microbial','skin'),('anti-scabies','Anti-Scabies','skin'),
('anti-perspirant','Anti-Perspirant','skin'),('body-cleansers','Body Cleansers','skin'),('lip-care','Lip Care','skin'),('skin-supplements','Skin Supplements','skin'),
('hair-care','Hair Care','hair'),('hair-growth','Hair Growth','hair'),('hair-supplements','Hair Supplements','hair'),('baby-care','Baby Care','skin'),
('special-range','Special Range','skin'),('steroids','Steroids','skin')]
# product type as the sheet names it -> the type filter
TYPE = [('cream','Creams',['Cream','Moisturizer']),('gel','Gels',['Gel']),('lotion','Lotions',['Lotion']),('serum','Serums',['Serum','Hair Serum','Hair Growth Serum','Anti Grey Hair Serum']),
('face-wash','Face washes',['Facewash']),('cleanser','Cleansers & body washes',['Cleanser','Body Wash']),('soap','Soaps',['Soap','Baby Soap']),
('sunscreen','Sunscreens',['Sunscreen']),('shampoo','Shampoos & conditioners',['Shampoo','Conditioner','Baby Shampoo']),
('hair-solution','Solutions & oils',['Hair Growth Solution','Hair Growth Lotion','Hair Oil','Solution','Baby Oil']),
('mask','Masks, scrubs & pads',['Mask','Hair Mask','Scrub','Pads']),('ointment','Ointments',['Ointment','ointment']),
('tablet','Tablets',['Tablets','Efferverscent Tablets','Anti Grey Hair Tablets']),('capsule','Capsules',['Capsule']),
('kit','Kits & powders',['Hair Nutraceutical Kit','Protein Powder','Powder']),('other','Sprays, roll-ons & more',['Spray','Roll on','Lip Moisturizer','Injection','Liquid Shots','Syrup'])]
TYPE_OF = {s: t for t, _, ss in TYPE for s in ss}
DIVS = [('ethicare','Ethicare Remedies'),('ethinext','Ethinext Pharma'),('ethiall','Ethiall Remedies'),('pediethix','PediEthix'),('ubiexito','UBIexito')]

cats = json.load(open(os.path.join(repo, 'tools', 'catalogue.json')))
site = {}
for c in cats:
    for p in c['products']:
        s = p['url'].rstrip('/').rsplit('/', 1)[-1]
        site.setdefault(s, p)

UNIT = r'\b\d+(\.\d+)?\s*(gm|g|ml|mg|kg|caps?|tabs?|tablets?|capsules?|pcs|pads|n)\b'
def norm(s):
    s = s.lower().replace('&', ' ')
    s = re.sub(r'\(.*?\)', ' ', s); s = re.sub(UNIT, ' ', s)
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', s).split())

# division rows: product name -> company
wb = openpyxl.load_workbook(div_x, data_only=True)
drows = []
for ws in wb.worksheets:
    key = next(k for k, n in DIVS if n.lower().replace(' ', '') == ws.title.lower().replace(' ', ''))
    for r in ws.iter_rows(min_row=1, values_only=True):
        n = str(r[0] or '').strip()
        if not n or n.lower().startswith('product'): continue
        drows.append((norm(n), key))
def division(name):
    a = norm(name); best = (0, None)
    for b, k in drows:
        if a.split()[0] != b.split()[0]: continue
        r = difflib.SequenceMatcher(None, a, b).ratio()
        if r > best[0]: best = (r, k)
    return best[1]

rows = list(openpyxl.load_workbook(concern_x, data_only=True).active.iter_rows(values_only=True))[3:]
rows = [r for r in rows if r[0]]
assert len(rows) == 227, len(rows)
prods, by = [], {}
for i, r in enumerate(rows, 1):
    name, typ, pack, conc = (str(v or '').strip() for v in r[:4])
    cs = [CONCERN[conc]] if conc in CONCERN else [CONCERN[p.strip()] for p in re.split(r'\s*&\s*', conc)]
    t = TYPE_OF[typ]
    slug = SITE.get(i)
    key = slug or 'new-%d' % i
    if key not in by:
        p = by[key] = {'id': key, 'name': name, 'type': t, 'concerns': [], 'packs': [], 'div': None, 'site': slug}
        if slug:
            sp = site[slug]
            p.update(img=sp['imgLocal'], buy=sp.get('buy', ''), site_name=sp['name'])
        prods.append(p)
    p = by[key]
    for c in cs:
        if c not in p['concerns']: p['concerns'].append(c)
    if pack and pack not in p['packs']: p['packs'].append(pack)
    p['div'] = p['div'] or division(name)
    if not p['div'] and p.get('site_name'): p['div'] = division(p['site_name'])

# on the site but not in the concern sheet: kept, with the concern and type they plainly have
EXTRA = {'benzonext-10-gel':('gel','anti-acne'),'ethiglo-sunscreen':('sunscreen','sun-protection'),'hydrasun-spf-50':('sunscreen','sun-protection'),
         'finasilk-scalp-solution':('hair-solution','hair-growth'),'trichospire-plus-hair-kit':('kit','hair-supplements')}
for slug, (t, c) in EXTRA.items():
    sp = site[slug]
    prods.append({'id': slug, 'name': sp['name'], 'type': t, 'concerns': [c], 'packs': [], 'div': division(sp['name']), 'site': slug,
                  'img': sp['imgLocal'], 'buy': sp.get('buy', ''), 'site_name': sp['name'], 'not_in_sheet': True})
out = {'concerns': [{'id': a, 'n': b, 'g': g} for a, b, g in CONCERNS], 'types': [{'id': a, 'n': b} for a, b, _ in TYPE],
       'divisions': [{'id': a, 'n': b} for a, b in DIVS], 'products': prods}
json.dump(out, open(os.path.join(repo, 'tools', 'products.json'), 'w'), indent=1, ensure_ascii=False)
unused = sorted(set(site) - {p['site'] for p in prods if p['site']})
print(len(prods), 'products;', sum(1 for p in prods if not p['site']), 'without a site photo;', sum(1 for p in prods if not p['div']), 'without a company')
print('site products not in the sheet:', ', '.join(unused))
