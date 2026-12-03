"""Isolated iframe regression: actual templates, CSS, JS and data; image paths asserted,
image bytes verified separately by verify_v15_assets.py. No external services or navigation."""
from pathlib import Path
import json,re,sys
from playwright.sync_api import sync_playwright
r=Path(__file__).resolve().parents[1]; checks=[]
placeholder='data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'
html=(r/'product.html').read_text();html=re.sub(r'<script[^>]+src="[^"]+"[^>]*></script>','',html);html=re.sub(r'<link[^>]+href="assets/[^>]+>','',html);html=re.sub(r'src="(assets/images/[^"]+)"',lambda m:'src="'+placeholder+'" data-original="'+m.group(1)+'"',html)
css=(r/'assets/css/style.css').read_text();config=(r/'assets/js/config.js').read_text();catalog=(r/'assets/js/catalog-data.js').read_text();js=(r/'assets/js/store.js').read_text().replace('location.search','window.__query').replace('src="${esc(path)}"','src="'+placeholder+'" data-original="${esc(path)}"');products=json.loads((r/'backend/catalog-import.json').read_text());
def check(n,v,detail=''):checks.append({'name':n,'status':'PASS' if v else 'FAIL','detail':detail})
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1500,'height':1000});page.set_content('<html><body></body></html>');
 # Each product gets an independent document and storage; no accumulating listeners.
 try:
  for w in [390,1440]:
   for offset in range(0,len(products),10):
    batch=products[offset:offset+10]; results=page.evaluate('''async ({html,css,config,catalog,js,ids,w})=>{let out=[];for(const id of ids){const f=document.createElement('iframe');f.style.cssText=`width:${w}px;height:900px;border:0;display:block`;let setup=`window.__query=${JSON.stringify('?id='+encodeURIComponent(id))};const store=()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k]}};Object.defineProperty(window,'localStorage',{value:store()});Object.defineProperty(window,'sessionStorage',{value:store()});window.__errors=[];window.addEventListener('error',e=>{if(e.message)window.__errors.push(e.message)})`;let script=x=>'<script>'+x.replace(/<\\/script/gi,'<\\\\/script')+'</'+'script>';f.srcdoc=html.replace('</head>','<style>'+css+'</style></head>').replace('</body>',()=>script(setup)+script(config)+script(catalog)+script(js)+'</body>');document.body.append(f);await new Promise(resolve=>{f.onload=resolve;setTimeout(resolve,1000)});let d=f.contentDocument,q=s=>d.querySelector(s),t=s=>q(s)?.textContent||'',img=q('.detail-image img'),btn=q('.detail-copy [data-add]');out.push({title:t('.detail-copy h1'),detail:t('.detail-copy'),price:t('.detail-copy .price'),status:t('.detail-copy .status'),src:img?.dataset.original,button:!!btn,disabled:btn?.disabled,overflow:d.documentElement.scrollWidth>d.documentElement.clientWidth+1,errors:f.contentWindow.__errors||[],related:d.querySelectorAll('#related .product-card').length});f.remove()}return out}''',{'html':html,'css':css,'config':config,'catalog':catalog,'js':js,'ids':[p['id'] for p in batch],'w':w})
    for p,x in zip(batch,results):
     tag=f'{w} {p["id"]}';check(tag+' title',x['title']==p['name']);check(tag+' description exact',p['description'] in x['detail']);check(tag+' no old wording',not any(t in x['detail'].lower() for t in ('уточняйте у магазина','наличие уточняется','состояние уточняется','цена из объявления, не подтверждена')));check(tag+' price matches',str(p['price'])==re.sub(r'[^0-9]','',x['price']) if p['price'] is not None else x['price']=='Цена уточняется');check(tag+' status matches',x['status']=={'in-stock':'В наличии','out-of-stock':'Нет в наличии'}.get(p['availability'],''));check(tag+' image path matches',x['src']==p['images'][0]);check(tag+' button enabled as expected',x['button'] and x['disabled']==(p['price'] is None or p['availability']=='out-of-stock'));check(tag+' no horizontal overflow',not x['overflow']);check(tag+' no JS errors',not x['errors'],str(x['errors']));
    if offset%50==0:print(w,offset+len(batch),flush=True)
 except Exception as e:check('runtime',False,str(e))
 finally:browser.close()
(r/'docs/v19-product-render-tests.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print('checks',len(checks),'pass',sum(c['status']=='PASS' for c in checks),'fail',sum(c['status']=='FAIL' for c in checks),flush=True);print([x for x in checks if x['status']=='FAIL'][:4]);sys.exit(any(c['status']=='FAIL' for c in checks))
