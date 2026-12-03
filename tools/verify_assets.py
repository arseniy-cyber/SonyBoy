from pathlib import Path
from PIL import Image
import json,hashlib,re,sys
r=Path(__file__).resolve().parents[1]; data=json.loads((r/'backend/catalog-import.json').read_text()); manifest=json.loads((r/'docs/image-checksums.json').read_text()); results=[]
def check(name,passed,detail=''):results.append({'name':name,'status':'PASS' if passed else 'FAIL','detail':detail})
check('110 products',len(data)==110);check('unique product ids',len({p['id'] for p in data})==110);check('unique SKU',len({p['sku'] for p in data})==110);check('one image per product',all(len(p['images'])==1 for p in data));check('all source drafts',all(not p['published'] and not p['priceConfirmed'] and not p['rightsConfirmed'] for p in data));check('110 local files',len(list((r/'assets/images/products').rglob('*.webp')))==110)
seen=[]
for p in data:
 for rel in p['images']:
  path=r/rel;check('path '+rel,path.is_file());
  if path.is_file():
   digest=hashlib.sha256(path.read_bytes()).hexdigest();seen.append(digest);check('final image checksum '+rel,digest==manifest.get(rel));
   with Image.open(path) as im:
    im.load();alpha=im.getchannel('A');box=alpha.getbbox();check('format alpha margin '+rel,im.format=='WEBP' and im.size==(1000,1000) and alpha.getextrema()[0]==0 and alpha.getextrema()[1]==255 and box[0]>0 and box[1]>0 and box[2]<1000 and box[3]<1000,str(box))
check('unique image bytes',len(set(seen))==110)
source=json.loads((r/'docs/source-catalog.json').read_text());m={p['id']:p for p in source};check('source IDs unchanged',set(m)=={p['id'] for p in data});check('price and actual condition preserved',all(p['price']==m[p['id']]['price'] and p['condition']==m[p['id']]['condition'] and p['availability']==m[p['id']]['availability'] for p in data))
for f in ['lockup.webp','lockup-light.webp','sonyboy.webp']:
 with Image.open(r/'assets/images/brand'/f) as im:check('logo transparency '+f,im.mode=='RGBA' and im.getchannel('A').getextrema()[0]==0)
for p in r.glob('*.html'):
 for link in re.findall(r'(?:src|href|action)="([^"]+)"',p.read_text()):
  if link.startswith(('#','https:','http:','mailto:','tel:')):continue
  check(p.name+' -> '+link,(r/link.split('?')[0].split('#')[0]).is_file())
check('no FAQ',all(not re.search(r'частые вопросы|faq',p.read_text(),re.I) for p in [*r.glob('*.html'),r/'assets/js/store.js']))
check('same catalogue JS and JSON',json.loads((r/'assets/js/catalog-data.js').read_text().removeprefix('window.SB_CATALOG=').removesuffix(';'))==data)
(r/'docs/asset-tests.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('assets',len(results),'pass',sum(x['status']=='PASS' for x in results),'fail',sum(x['status']=='FAIL' for x in results));print([x for x in results if x['status']=='FAIL'][:12]);sys.exit(any(x['status']=='FAIL' for x in results))
