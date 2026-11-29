from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json,base64
from PIL import Image
p=Path(__file__).resolve().parent;out=p.parent
css='\n'.join((p/'assets'/f).read_text() for f in ['fonts.css','style.css']); js='\n'.join((p/'assets'/f).read_text() for f in ['products.js','icons.js','pickup-times.js','store.js']); products=json.loads((p/'assets/products.js').read_text().split('const PRODUCTS = ',1)[1].split('];',1)[0]+']');photo_data={f:'data:image/webp;base64,'+base64.b64encode((p/f).read_bytes()).decode() for product in products for f in product['images']};js=js.replace('src="${esc(src)}" alt=', 'src="${esc(src)}" srcset="${window.__photoData[src]||String()}" alt=')
html={}
for f in ['index.html','catalog.html','about.html']:
 s=BeautifulSoup((p/f).read_text(),'html.parser');[x.decompose() for x in s.select('script,link[rel=stylesheet],meta[http-equiv=Content-Security-Policy]')];
 for img in s.select('img[src]'):
  if img['src'] in photo_data:img['src']=photo_data[img['src']]
 html[f]=str(s)
R=[];errs=[]
def check(n,c,d=''):R.append({'test':n,'status':'PASS' if c else 'FAIL','detail':str(d)})
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);ctx=b.new_context(reduced_motion='reduce');ctx.route('https://**/*',lambda r:r.abort())
 for w in [320,360,390,430,768,1024,1440,1920]:
  print('width',w,flush=True)
  for f in html:
   page=ctx.new_page();page.set_viewport_size({'width':w,'height':900 if w>=768 else 844});page.on('pageerror',lambda e:errs.append(str(e)));page.set_content(html[f]);page.add_style_tag(content=css);page.evaluate('d=>{window.__photoData=d;window.__sbStore={};Object.defineProperty(window,"localStorage",{configurable:true,value:{getItem:k=>window.__sbStore[k]??null,setItem:(k,v)=>window.__sbStore[k]=v}})}',photo_data);page.add_script_tag(content=js)
   page.evaluate('''()=>{window.__clicked=[];document.addEventListener('click',e=>{let a=e.target.closest('.nav a,.service-item');if(a){window.__clicked.push({href:a.getAttribute('href'),prevented:e.defaultPrevented});e.preventDefault()}},false)}''')
   if w<=720: page.locator('.mobile-menu').click()
   for target in ['index.html','catalog.html','about.html']:
    loc=page.locator(f'.nav a[href="{target}"]'); box=loc.bounding_box(); hit=loc.evaluate('e=>{const r=e.getBoundingClientRect();return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}');check(f'{w} / {f} / hit {target}',hit,box)
    try:
     loc.click(timeout=2000);last=page.evaluate('window.__clicked.at(-1)');check(f'{w} / {f} / click {target}',last and last['href']==target and not last['prevented'],last)
    except Exception as e:check(f'{w} / {f} / click {target}',False,str(e))
   if f=='index.html':
    if w<=720: page.locator('.mobile-menu').click()
    colors=[];hover=[]
    for i in range(3):
     a=page.locator('.service-item').nth(i);page.mouse.move(0,0); colors.append(a.evaluate('e=>[getComputedStyle(e).backgroundColor,getComputedStyle(e.querySelector("strong")).color,getComputedStyle(e.querySelector(".service-symbol")).color]'));a.hover();hover.append(a.evaluate('e=>getComputedStyle(e).backgroundColor'))
    check(f'{w} / service default',colors[0]==colors[1]==colors[2],colors);check(f'{w} / service hover',hover[0]==hover[1]==hover[2],hover)
    for i in range(2):
     img=page.locator('.portable-art img').nth(i);check(f'{w} / portable {i} bounds',img.evaluate('e=>{let a=e.getBoundingClientRect(),b=e.closest(".portable-feature").getBoundingClientRect();return a.left>=b.left-1&&a.right<=b.right+1&&a.top>=b.top-1&&a.bottom<=b.bottom+1}'))
    page.mouse.move(0,0)
   page.close()
 check('Ошибки JS',not errs,errs);b.close()
(p/'navigation-tests.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print('RESULT',len(R),sum(x['status']=='FAIL' for x in R),flush=True);print([x for x in R if x['status']=='FAIL'],flush=True)
