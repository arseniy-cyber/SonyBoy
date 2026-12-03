import json,re,base64,io,sys
from pathlib import Path
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]; checks=[]; widths=[320,360,390,430,768,1024,1440,1920]; pages=['index.html','catalog.html','product.html?id=playstation-5-pro','about.html','cart.html','checkout.html','admin.html','privacy.html']; css=(root/'assets/css/style.css').read_text(); config=(root/'assets/js/config.js').read_text(); catalog=(root/'assets/js/catalog-data.js').read_text(); js=(root/'assets/js/store.js').read_text(); cache={}; states={}; session={}; err=[]
def check(name,condition,detail=''):
 checks.append({'name':name,'status':'PASS' if condition else 'FAIL','detail':detail});
 if not condition: print('FAIL',name,detail,flush=True)
def data_uri(path):
 if path not in cache:
  raw=(root/path).read_bytes();mime='image/png' if path.endswith('.png') else 'image/webp';cache[path]='data:'+mime+';base64,'+base64.b64encode(raw).decode()
 return cache[path]
# In-memory stand uses actual app scripts except URL query and image delivery substitutions.
# Navigation is checked as link destinations, not claimed as actual browser navigation.
placeholder='data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']); context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce'); page=None
 def show(route,w=None,seed=None):
  global page,states,session
  if page is not None:
   states=page.evaluate('window.__storage||{}');session=page.evaluate('window.__session||{}');page.close()
  if seed is not None:states=seed
  page=context.new_page();page.set_default_timeout(5000);page.on('pageerror',lambda e:err.append(str(e)));page.set_viewport_size({'width':w or 1440,'height':900});name,_,query=route.partition('?');html=(root/name).read_text();html=re.sub(r'<script[^>]+src="[^"]+"[^>]*></script>','',html);html=re.sub(r'<link[^>]+href="assets/[^>]+>','',html);html=html.replace('</head>','<style>'+css+'</style></head>');html=re.sub(r'src="(assets/images/[^\"]+)"',lambda m:'src="'+placeholder+'" data-original="'+m.group(1)+'"',html)
  page.set_content(html,wait_until='domcontentloaded');page.evaluate('''([s,t])=>{window.__storage=s;window.__session=t;const make=x=>({getItem:k=>x[k]??null,setItem:(k,v)=>x[k]=String(v),removeItem:k=>delete x[k],clear:()=>Object.keys(x).forEach(k=>delete x[k])});Object.defineProperty(window,'localStorage',{value:make(s)});Object.defineProperty(window,'sessionStorage',{value:make(t)})}''',[states,session]);page.add_script_tag(content=config);page.add_script_tag(content=catalog);testjs=js.replace('location.search',json.dumps('?'+query)).replace('src="${esc(path)}"','src="'+placeholder+'" data-original="${esc(path)}"');page.add_script_tag(content=testjs);page.wait_for_timeout(10);return page
 def screenshot(name):
  # Render actual image bytes from local files through data URIs on the isolated stand.
  paths=page.locator('img[data-original]').evaluate_all("imgs=>[...new Set(imgs.map(i=>i.dataset.original))]")
  mapping={p:data_uri(p) for p in paths if (root/p).is_file()}
  result=page.evaluate("""async mapping=>{let imgs=[...document.querySelectorAll('img[data-original]')];for(let im of imgs){if(mapping[im.dataset.original]){im.loading='eager';im.src=mapping[im.dataset.original]}}await Promise.all(imgs.map(im=>im.decode().catch(()=>{})));return imgs.filter(i=>i.naturalWidth===0).length}""",mapping)
  check('preview decoded '+Path(name).name,result==0,str(result))
  page.screenshot(path=name,type='jpeg',quality=88,full_page=False)
  if 'index-1440' in name:page.screenshot(path=name.replace('.jpg','-full.jpg'),type='jpeg',quality=85,full_page=True)


 def hydrate(main_only=False):
  selector='.detail-image img[data-original]' if main_only else 'img[data-original]'
  paths=page.locator(selector).evaluate_all("imgs=>[...new Set(imgs.map(i=>i.dataset.original))]")
  mapping={p:data_uri(p) for p in paths if (root/p).is_file()}
  return page.evaluate("""async ([mapping,selector])=>{let imgs=[...document.querySelectorAll(selector)];for(let im of imgs){if(mapping[im.dataset.original]){im.loading='eager';im.src=mapping[im.dataset.original]}}await Promise.all(imgs.map(im=>im.decode().catch(()=>{})));return imgs.map(im=>({path:im.dataset.original,ok:im.naturalWidth>0&&im.src.startsWith('data:image/'),width:im.naturalWidth,height:im.naturalHeight}))}""",[mapping,selector])
 products=json.loads((root/'backend/catalog-import.json').read_text());
 try:
  for w in [390]:
   for i,p in enumerate(products):
    show('product.html?id='+p['id'],w); tag=f'{w} {p["id"]}'
    images=hydrate(True)
    result=page.evaluate("""()=>{const q=s=>document.querySelector(s),h=q('.detail-copy h1'),a=q('.detail-copy [data-add]'),m=q('.detail-image img');return {title:h?.textContent,price:q('.detail-copy .price')?.textContent,status:q('.detail-copy .status')?.textContent,condition:q('.detail-copy .condition')?.textContent,id:a?.dataset.add,disabled:a?.disabled,sku:q('.detail-copy dl')?.textContent,alt:m?.alt,overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1,visible:h&&h.getBoundingClientRect().width>0&&h.getBoundingClientRect().height>0,buttonVisible:a&&a.getBoundingClientRect().width>=44&&a.getBoundingClientRect().height>=40,fit:h&&h.scrollWidth<=h.clientWidth+1,related:[...document.querySelectorAll('#related .product-card')].map(e=>e.dataset.id),thumbs:q('.thumbs')?.hidden}}""")
    check(tag+' new description',page.locator('.detail-copy').inner_text().find(p['description'])>=0);check(tag+' no old description', 'уточняйте у магазина' not in page.locator('.detail-copy').inner_text().lower());check(tag+' title',result['title']==p['name']);check(tag+' price',result['price'] is not None and (str(p['price'])==re.sub(r'[^0-9]','',result['price']) if p['price'] is not None else result['price']=='Цена уточняется'));check(tag+' status',result['status']=={'in-stock':'В наличии','out-of-stock':'Нет в наличии'}.get(p['availability'],'Наличие уточняется'));check(tag+' condition',result['condition']=={'new':'Новый','used':'Б/у · фото нового экземпляра'}.get(p['condition'],'Состояние уточняется'));check(tag+' correct image decoded',len(images)==1 and images[0]['path']==p['images'][0] and images[0]['ok'] and images[0]['width']==1000 and images[0]['height']==1000);check(tag+' accessible photo',result['alt']==p['name'] and result['thumbs']);check(tag+' cart action',result['id']==p['id'] and result['disabled']==(p['price'] is None or p['availability']=='out-of-stock') and result['buttonVisible']);check(tag+' layout and heading',not result['overflow'] and result['visible'] and result['fit']);check(tag+' article',p['sku'] in (result['sku'] or ''));check(tag+' related',len(result['related'])<=4 and p['id'] not in result['related'] and all(next(x for x in products if x['id']==v)['category']==p['category'] for v in result['related']))
    if i%20==0:print('products',w,i+1,'checks',len(checks),flush=True)
  for w in [390,1440]:
   for route in pages:
    # populated cart, checkout and favorites, to test actual layouts
    show(route,w,seed={'sb:110:cart':json.dumps({products[1]['id']:2,products[2]['id']:1})});tag=f'{w} {route}'
    actual=page.evaluate("""()=>{let q=s=>document.querySelector(s),v=e=>!!e&&e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0;let head=q('.header'),nav=q('#nav');let controls=[...document.querySelectorAll('button,input,select,textarea')].filter(e=>v(e)&&e.getBoundingClientRect().right>0);return {viewport:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,main:v(q('main')),heading:!!q('main h1')&&v(q('main h1')),nav:v(nav)&&[...nav.querySelectorAll('a')].every(e=>v(e)&&getComputedStyle(e).borderRadius!=='0px'),footer:v(q('footer'))&&v(q('.footer-bottom')),search:v(q('#global-search'))&&v(q('.header-search button[type=submit]')),controls:controls.every(e=>e.getBoundingClientRect().left>=-1&&e.getBoundingClientRect().right<=innerWidth+1),errors:!![...document.querySelectorAll('main h1')].find(e=>e.textContent.includes('Не удалось загрузить'))}}""")
    check(tag+' no overflow',actual['scroll']<=actual['viewport']+1);check(tag+' main',actual['main'] and not actual['errors']);check(tag+' heading',actual['heading']);check(tag+' rounded nav',actual['nav']);check(tag+' footer',actual['footer']);check(tag+' search',actual['search']);check(tag+' control bounds',actual['controls']);check(tag+' no duplicate IDs',page.evaluate("""()=>{let ids=[...document.querySelectorAll('[id]')].map(x=>x.id);return new Set(ids).size===ids.length}"""))
   print('responsive',w,'checks',len(checks),flush=True)
  check('matrix no JS page errors',not err,str(err))
 except Exception as e:check('test runtime',False,str(e))
 finally:browser.close()
(root/'docs/v17-matrix-tests.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print('checks',len(checks),'pass',sum(x['status']=='PASS' for x in checks),'fail',sum(x['status']=='FAIL' for x in checks),flush=True)
