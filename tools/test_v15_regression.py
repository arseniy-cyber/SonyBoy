import json,re,base64,io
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
 def show(route,w=None):
  global page,states,session
  if page is not None:
   states=page.evaluate('window.__storage||{}');session=page.evaluate('window.__session||{}');page.close()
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



 data=json.loads((root/'backend/catalog-import.json').read_text()); byid={p['id']:p for p in data}
 def ids():return page.locator('#catalog-grid .product-card').evaluate_all('(cs)=>cs.map(c=>c.dataset.id)')
 def count():return int(re.search(r'Найдено: (\d+)',page.locator('#count').inner_text()).group(1))
 def reset():page.locator('#reset').click()
 try:
  show('catalog.html');
  for field,key in [('category','category'),('platform','platform'),('brand-filter','brand'),('condition-filter','condition'),('availability','availability')]:
   for option in page.locator('#'+field+' option').evaluate_all('(o)=>o.map(x=>x.value).filter(Boolean)'):
    reset();page.locator('#'+field).select_option(option);want=[p['id'] for p in data if (p.get(key) or 'unknown')==option];check(field+' '+option+' count',count()==len(want));check(field+' '+option+' exact ids',ids()==want[:24]);
  reset();page.locator('#category').select_option('controller');page.locator('#condition-filter').select_option('new');want=[p['id'] for p in data if p['category']=='controller' and p['condition']=='new'];check('combined filter exact',count()==len(want) and ids()==want[:24]);page.locator('#search').fill('dualsense');want=[i for i in want if 'dualsense' in byid[i]['name'].lower()];check('combined search exact',count()==len(want) and ids()==want[:24]);
  for q,id in [('GTA 6','grand-theft-auto-vi-ps5-code-in-box'),('GTA VI','grand-theft-auto-vi-ps5-code-in-box'),('гта 6','grand-theft-auto-vi-ps5-code-in-box'),('PS 5 Pro','playstation-5-pro'),('ПС5 Pro','playstation-5-pro'),('PlayStation 5 Pro','playstation-5-pro'),('плейстейшен 5 Pro','playstation-5-pro')]:
   reset();page.locator('#search').fill(q);check('alias '+q,id in ids());
  reset();page.locator('#min-price').fill('5000');page.locator('#max-price').fill('10000');want=[p['id'] for p in data if p['price'] is not None and 5000<=p['price']<=10000];check('price range',count()==len(want) and ids()==want[:24]);
  for order in ['asc','desc','new','popular']:
   reset();page.locator('#sort').select_option(order);expected=sorted(data,key=(lambda p:(p['price'] is None,(p['price'] or 0)*(1 if order=='asc' else -1))) if order in ['asc','desc'] else (lambda p:p.get('publicationDate') or '') if order=='new' else (lambda p:bool(p.get('popular'))),reverse=order in ['new','popular']);check('sort '+order,ids()==[p['id'] for p in expected[:24]])
  reset();page.locator('#next').click();check('next exact',ids()==[p['id'] for p in data[24:48]]);page.locator('#prev').click();check('previous exact',ids()==[p['id'] for p in data[:24]]);
  # The real user scenario: native select change event only, without an input event or reload.
  page.locator('#category').evaluate("el=>{el.value='controller';el.dispatchEvent(new Event('change',{bubbles:true}))}");check('change-only native filter',count()==sum(p['category']=='controller' for p in data));reset();
  page.locator('#global-search').fill('ГТА 6');check('live suggestions',page.locator('#search-suggestions').is_visible() and page.locator('.search-hit').first.get_attribute('href').endswith('grand-theft-auto-vi-ps5-code-in-box'));page.locator('#global-search').press('ArrowDown');check('suggestions keyboard focus',page.locator('.search-hit').first.evaluate('el=>el===document.activeElement'));page.keyboard.press('Escape');check('escape closes',not page.locator('#search-suggestions').is_visible());page.locator('#clear-search').click();check('clear search',page.locator('#global-search').input_value()=='' and not page.locator('#search-suggestions').is_visible());
  page.locator('#search').fill('PlayStation 5 Pro');b=page.locator('.product-card[data-id="playstation-5-pro"] [data-add]');b.click();check('badge 1',b.locator('.btn-badge').inner_text()=='1');b.click();check('badge 2',b.locator('.btn-badge').inner_text()=='2' and page.locator('#cart-count').inner_text()=='2');show('product.html?id=playstation-5-pro');b=page.locator('.detail-copy [data-add]');check('badge across page',b.locator('.btn-badge').inner_text()=='2');b.click();check('badge 3',b.locator('.btn-badge').inner_text()=='3');show('cart.html');check('three same item no duplicate',page.locator('.cart-item').count()==1 and page.locator('.qty span').inner_text()=='3');page.locator('[data-qty="-1"]').click();check('quantity decreased',page.locator('.qty span').inner_text()=='2');show('product.html?id=playstation-5-pro');check('updated detail badge',page.locator('.detail-copy .btn-badge').inner_text()=='2');
  # Test actual cart DOM with 1/2/5/10/20 different products, exact totals and compact row bounds.
  priced=[p for p in data if p['price'] is not None and p['availability']!='out-of-stock'];
  for n in [1,2,5,10,20]:
   page.evaluate("v=>localStorage.setItem('sb:110:cart',JSON.stringify(v))",{p['id']:2 for p in priced[:n]});show('cart.html',390 if n%2 else 1440);check(f'cart {n} distinct rows',page.locator('.cart-item').count()==n);check(f'cart {n} summary total',int(re.sub(r'[^0-9]','',page.locator('.summary .total').inner_text()))==sum(p['price']*2 for p in priced[:n]));check(f'cart {n} compact rows',page.locator('.cart-item').evaluate_all('xs=>xs.every(x=>x.getBoundingClientRect().height<260)'));check(f'cart {n} header count',page.locator('#cart-count').inner_text()==str(n*2));
  page.evaluate("v=>localStorage.setItem('sb:110:cart',JSON.stringify(v))",{priced[0]['id']:1});show('checkout.html');page.locator('[name=name]').fill('Тест');page.locator('[name=phone]').fill('-------');page.locator('[name=time]').fill('15:00');page.locator('[name=consent]').check();page.locator('#order-submit').click();check('invalid phone rejected','корректный номер' in page.locator('#order-status').inner_text());page.locator('[name=phone]').fill('+70000000000');page.locator('#order-submit').click();check('valid preview not sent','не отправлена' in page.locator('#order-status').inner_text());page.locator('#delivery-method').select_option('city');page.locator('[name=address]').fill('   ');page.locator('#order-submit').click();check('spaces-only delivery address rejected','Укажите адрес' in page.locator('#order-status').inner_text());page.locator('[name=address]').fill('Тестовый адрес');page.locator('#order-submit').click();check('valid city delivery preview','не отправлена' in page.locator('#order-status').inner_text());
  show('admin.html');check('admin blank editor',page.locator('#product-edit').count()==0 and page.locator('.admin-empty').count()==1);page.locator('#new-product').click();check('new admin form blank',page.locator('[name=name]').input_value()=='' and page.locator('[name=price]').input_value()=='');page.locator('[data-tab=settings]').click();page.locator('[name=gtaBanner]').select_option('off');page.locator('#settings-form button[type=submit],#settings-form button.btn').click();show('index.html');check('banner disabled by admin',not page.locator('.gta-banner').is_visible());show('admin.html');page.locator('[data-tab=settings]').click();page.locator('[name=gtaBanner]').select_option('on');page.locator('#settings-form button.btn').click();show('index.html');check('banner enabled by admin',page.locator('.gta-banner').is_visible());check('banner link correct',page.locator('.gta-banner').get_attribute('href')=='product.html?id=grand-theft-auto-vi-ps5-code-in-box');check('approved banner path',page.locator('.gta-banner img').get_attribute('data-original')=='assets/images/banners/gta-vi.png');check('two hero slides',page.locator('#hero-position').inner_text()=='1 / 2');page.locator('[data-hero="-1"]').click();check('hero previous wrap',page.locator('#hero-position').inner_text()=='2 / 2');page.locator('[data-hero="1"]').click();check('hero next wrap',page.locator('#hero-position').inner_text()=='1 / 2');check('no runtime errors',not err,str(err))
 except Exception as e:check('test runtime',False,str(e))
 finally:browser.close()
(root/'docs/v15-regression-tests.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print('checks',len(checks),'pass',sum(x['status']=='PASS' for x in checks),'fail',sum(x['status']=='FAIL' for x in checks),flush=True)
