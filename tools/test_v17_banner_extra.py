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
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']); context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='no-preference'); page=None
 def show(route,w=None,seed=None):
  global page,states,session
  if page is not None:
   states=page.evaluate('window.__storage||{}');session=page.evaluate('window.__session||{}');page.close()
  if seed is not None:states=seed
  page=context.new_page();page.set_default_timeout(5000);page.on('pageerror',lambda e:err.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_viewport_size({'width':w or 1440,'height':900});name,_,query=route.partition('?');html=(root/name).read_text();html=re.sub(r'<script[^>]+src="[^"]+"[^>]*></script>','',html);html=re.sub(r'<link[^>]+href="assets/[^>]+>','',html);html=html.replace('</head>','<style>'+css+'</style></head>');html=re.sub(r'src="(assets/images/[^\"]+)"',lambda m:'src="'+placeholder+'" data-original="'+m.group(1)+'"',html)
  page.set_content(html,wait_until='domcontentloaded');page.evaluate('''([s,t])=>{window.__storage=s;window.__session=t;const make=x=>({getItem:k=>x[k]??null,setItem:(k,v)=>x[k]=String(v),removeItem:k=>delete x[k],clear:()=>Object.keys(x).forEach(k=>delete x[k])});Object.defineProperty(window,'localStorage',{value:make(s)});Object.defineProperty(window,'sessionStorage',{value:make(t)})}''',[states,session]);page.evaluate("q=>{window.__query=q;history.replaceState=(s,t,url)=>{window.__url=url;window.__query=url.includes('?')?'?'+url.split('?')[1]:''}}",'?'+query);page.add_script_tag(content=config);page.add_script_tag(content=catalog);testjs=js.replace('location.search','window.__query').replace('src="${esc(path)}"','src="'+placeholder+'" data-original="${esc(path)}"');page.add_script_tag(content=testjs);page.wait_for_timeout(10);return page
 try:
  show('admin.html',390);page.locator('[data-tab=banners]').click();page.locator('#new-banner').click();row=page.locator('[data-banner-row="1"]');row.locator('[data-field=title]').fill('Новый баннер');raw=(root/'assets/images/banners/gta-vi.png').read_bytes();page.evaluate("""bytes=>{const f=new File([new Uint8Array(bytes)],'banner.png',{type:'image/png'}),dt=new DataTransfer();dt.items.add(f);document.querySelector('[data-drop="1"]').dispatchEvent(new DragEvent('drop',{dataTransfer:dt,bubbles:true,cancelable:true}))}""",list(raw));page.wait_for_function("document.querySelectorAll('.banner-edit-preview img').length===2");check('drop accepted',row.locator('img').get_attribute('src').startswith('data:image/webp;base64,'));row.locator('[data-field=title]').fill('Изменённый заголовок');page.locator('#save-banners').click();check('title saved', 'сохранены' in page.locator('#banner-status').inner_text());page.screenshot(path='/mnt/data/v17-banner-admin-mobile.jpg',full_page=True,type='jpeg',quality=86);show('index.html',390);check('initial banner',page.locator('#banner-position').inner_text()=='1 / 2');page.evaluate("""()=>{const r=document.querySelector('#banner-carousel'),t=(x)=>new Touch({identifier:1,target:r,clientX:x,clientY:100});r.dispatchEvent(new TouchEvent('touchstart',{touches:[t(260)],bubbles:true}));r.dispatchEvent(new TouchEvent('touchend',{changedTouches:[t(80)],bubbles:true}))}""");check('swipe switches',page.locator('#banner-position').inner_text()=='2 / 2');check('title used as alt',page.locator('#banner-image').get_attribute('alt')=='Изменённый заголовок');show('admin.html');page.locator('[data-tab=banners]').click();page.locator('[data-delete="1"]').click();page.locator('#save-banners').click();show('index.html');check('original retained',page.locator('#banner-image').get_attribute('src')=='assets/images/banners/gta-vi.png');check('single controls hidden',not page.locator('#banner-controls').is_visible());check('no JS errors',not err,str(err))
 except Exception as e:check('test runtime',False,str(e))
 finally:browser.close()
(root/'docs/v17-banner-extra-tests.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print('checks',len(checks),'pass',sum(x['status']=='PASS' for x in checks),'fail',sum(x['status']=='FAIL' for x in checks));sys.exit(any(x['status']=='FAIL' for x in checks))
