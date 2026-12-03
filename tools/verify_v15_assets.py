from pathlib import Path
from PIL import Image
from lxml import etree,html
import json,hashlib,re,sys,tinycss2
r=Path(__file__).resolve().parents[1]; checks=[]; data=json.loads((r/'backend/catalog-import.json').read_text()); manifest=json.loads((r/'docs/image-checksums.json').read_text()); original=json.loads((r/'docs/source-image-checksums.json').read_text()); source={p['id']:p for p in json.loads((r/'docs/source-catalog.json').read_text())};
def check(n,ok,detail=''): checks.append({'name':n,'status':'PASS' if ok else 'FAIL','detail':detail})
for p in data:
 id=p['id']; rel=p['images'][0];path=r/rel;check(id+' one bound local image',len(p['images'])==1 and path.parent.name==id and path.is_file());check(id+' source commercial fields',all(p.get(k)==source[id].get(k) for k in ('price','condition','availability','telegramPost')));check(id+' id and SKU valid',bool(re.fullmatch(r'[a-z0-9-]+',id)) and bool(p['sku']));
 try:
  with Image.open(path) as im:im.verify()
  check(id+' image verified',True)
  with Image.open(path) as im:
   im.load();check(id+' webp resolution',im.format=='WEBP' and im.size==(1000,1000));check(id+' alpha channel',im.mode=='RGBA' and im.getchannel('A').getextrema()==(0,255));b=im.getchannel('A').getbbox();check(id+' complete inside canvas',b and b[0]>0 and b[1]>0 and b[2]<im.width and b[3]<im.height,str(b))
 except Exception as e:check(id+' decode error',False,str(e))
 check(id+' final SHA256',hashlib.sha256(path.read_bytes()).hexdigest()==manifest[rel])
check('same 110 source IDs',set(source)=={p['id'] for p in data} and len(data)==110);check('SKU unique',len({p['sku'] for p in data})==110);check('unique image data',len(set(manifest.values()))==110);check('only intended images edited',{k for k in manifest if manifest[k]!=original[k]}=={'assets/images/products/playstation-5-pro/retail-box.webp','assets/images/products/dualsense-30th-anniversary/controller-angle.webp'});check('catalog data identical',json.loads((r/'assets/js/catalog-data.js').read_text().removeprefix('window.SB_CATALOG=').removesuffix(';'))==data)
for path in r.glob('*.html'):
 parser=html.HTMLParser();dom=html.fromstring(path.read_bytes(),parser=parser);check(path.name+' HTML parser no errors',not [e for e in parser.error_log if e.level_name in ('ERROR','FATAL')],str(parser.error_log));check(path.name+' single main and header/footer',all(len(dom.xpath('//'+tag))==1 for tag in ('main','header','footer')));check(path.name+' search has accessible label',len(dom.xpath('//label[@for="global-search"]'))==1);check(path.name+' explicit Russian language',dom.get('lang')=='ru');ids=set(dom.xpath('//*[@id]/@id'))
 for name in dom.xpath('//*[@aria-controls]/@aria-controls'):check(path.name+' aria-controls '+name,name in ids)
css=(r/'assets/css/style.css').read_text();rules=tinycss2.parse_stylesheet(css,skip_comments=True,skip_whitespace=True)
def validate(rules):
 for n in rules:
  if n.type=='error':yield n.message
  elif n.type=='qualified-rule':
   for d in tinycss2.parse_declaration_list(n.content,skip_comments=True,skip_whitespace=True):
    if d.type=='error':yield d.message
  elif n.type=='at-rule' and n.content and n.lower_at_keyword in ('media','supports','layer'):
   yield from validate(tinycss2.parse_rule_list(n.content,skip_comments=True,skip_whitespace=True))
errors=list(validate(rules));check('CSS syntax via tinycss2',not errors,str(errors))
check('approved banner bytes unchanged',hashlib.sha256((r/'assets/images/banners/gta-vi.png').read_bytes()).hexdigest()=='bddfd377b11d8fe68026fedad7907b5b2ad689abaf88a002ec5a68279c0a5ba6')
(r/'docs/v15-asset-tests.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print('checks',len(checks),'pass',sum(c['status']=='PASS' for c in checks),'fail',sum(c['status']=='FAIL' for c in checks));print([c for c in checks if c['status']=='FAIL'][:12]);sys.exit(any(c['status']=='FAIL' for c in checks))
