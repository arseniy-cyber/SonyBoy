"""Real browser subresource delivery/failure with intercepted responses.
Top-level navigation is blocked in this environment; set_content supplies HTML.
Only the test fixture injects a base URL, substitutes the product query and mocks
storage (opaque about:blank origin) and the live API. Production files are untouched.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
from collections import Counter
import json, mimetypes, sys, re
root=Path(__file__).resolve().parents[1]
checks=[]; data=json.loads((root/'backend/catalog-import.json').read_text()); product=data[0]; base='http://127.0.0.1:9888/'
bootstrap=(root/'assets/js/bootstrap.js').read_text(); store=(root/'assets/js/store.js').read_text()
css=(root/'assets/css/style.css').read_text()
def check(name,ok,detail=''):
    checks.append(dict(name=name,status='PASS' if ok else 'FAIL',detail=str(detail)))
    if not ok: print('FAIL',name,detail,flush=True)
setup='''<script>window.__query=QUERY;const makeStore=()=>{const m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k],clear:()=>Object.keys(m).forEach(k=>delete m[k])}};Object.defineProperty(window,'localStorage',{value:makeStore()});Object.defineProperty(window,'sessionStorage',{value:makeStore()});</script>'''
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    def run(name='product',faults=None,live=False,lag_ms=0,lag_retry=False,wrong_css=0):
        page=browser.new_page(viewport={'width':1440,'height':900}); seen=Counter(); fails=Counter(); errors=[]
        page.on('pageerror',lambda e:errors.append(str(e))); faults=faults or {}
        def serve(route):
            url=route.request.url
            if not url.startswith(base):return route.abort()
            path=urlsplit(url).path.lstrip('/');seen[path]+=1
            if seen[path]<=faults.get(path,0):fails[path]+=1;return route.abort('failed')
            f=root/path
            if path=='assets/css/style.css' and seen[path]<=wrong_css:return route.fulfill(status=200,content_type='text/css',body='body{margin:0}')
            if not f.is_file():return route.fulfill(status=404,body='Not found')
            if path=='assets/js/store.js':return route.fulfill(status=200,content_type='application/javascript',body=store.replace('location.search','window.__query'))
            if live and path=='assets/js/config.js':return route.fulfill(status=200,content_type='application/javascript',body="window.SB_CONFIG={api:'/api',preview:false,turnstileSiteKey:''};")
            mime='application/javascript' if f.suffix=='.js' else mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
            return route.fulfill(status=200,content_type=mime,body=f.read_bytes())
        page.route('**/*',serve)
        query='?id='+product['id'] if name=='product' else ''
        setup_code=setup.replace('QUERY',json.dumps(query))
        if lag_ms:
            # Only the marker observation is delayed; real stylesheet and layout remain intact.
            inject="""<script>(()=>{const read=window.getComputedStyle.bind(window);let until=0;window.getComputedStyle=(...args)=>{const actual=read(...args);return new Proxy(actual,{get(t,k){const v=Reflect.get(t,k,t);if(k==='getPropertyValue')return name=>{const value=actual.getPropertyValue(name);if(name==='--sb-css-version'&&value.trim()==='21'&&(!RETRY||document.querySelector('link[href*="sb_retry="]'))){if(!until)until=performance.now()+LAG;if(performance.now()<until)return ''}return value};return typeof v==='function'?v.bind(t):v}})}})()</script>""".replace('RETRY','true' if lag_retry else 'false').replace('LAG',str(lag_ms))
            setup_code+=inject
        if live:
            # Mock only the live API for the startup test; no credentials or real requests.
            payload=json.dumps([{**product,'published':True}],ensure_ascii=False).replace('</','<\\/')
            setup_code+='<script>window.fetch=async p=>({ok:true,json:async()=>p.endsWith("/products")?{products:'+payload+'}:{settings:{}}});</script>'
        html=(root/(name+'.html')).read_text().replace('<head>','<head><base href="'+base+'">'+setup_code,1)
        page.set_content(html,wait_until='domcontentloaded',timeout=12000)
        page.wait_for_function("['ready','error'].includes(document.documentElement.dataset.sbReady)",timeout=12000)
        return page,seen,fails,errors
    try:
        for name,selector in [('index','#hero-product'),('catalog','#catalog-grid .product-card'),('product','.detail-copy h1'),('cart','#main'),('checkout','#main'),('about','#main'),('privacy','#main'),('admin','.admin-tabs')]:
            page,seen,fails,errors=run(name)
            check(name+' healthy startup',page.locator('html').get_attribute('data-sb-ready')=='ready' and page.locator(selector).count()>0 and page.locator('#sb-startup').count()==0)
            check(name+' CSS is loaded',page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--sb-css-version').trim()==='21'"))
            check(name+' each critical script loaded once',all(seen['assets/js/'+f+'.js']==1 for f in ('bootstrap','config','catalog-data','store')),seen)
            check(name+' no script runtime exceptions',not errors,errors);page.close()
        targets=['assets/css/style.css','assets/js/config.js','assets/js/catalog-data.js','assets/js/store.js','assets/images/brand/lockup-light.webp']
        page,seen,fails,errors=run(faults=dict.fromkeys(targets,1))
        check('all five transient faults actually injected',all(fails[x]==1 for x in targets),fails)
        check('page ready after failures',page.locator('html').get_attribute('data-sb-ready')=='ready');check('correct product after recovery',page.locator('.detail-copy h1').inner_text()==product['name'])
        check('CSS recovered',page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--sb-css-version').trim()==='21'"));page.wait_for_function("document.querySelector('.head-inner .brand-lockup').naturalWidth>0",timeout=5000)
        check('brand logo recovered',page.locator('.head-inner .brand-lockup').evaluate('x=>x.naturalWidth>0'));events=page.evaluate('window.SB_BOOT_EVENTS')
        for name in targets[:-1]:check('recovery recorded: '+name,any(x['resource']==name and x['stage']=='recovered' for x in events),events)
        check('image recovery recorded',any(x['resource']==targets[-1] and x['stage']=='image-recovered' for x in events),events)
        check('no exceptions during recovery',not errors,errors);check('recovery removes status',page.locator('#sb-startup').count()==0)
        page.add_script_tag(content=bootstrap);page.add_script_tag(content=store.replace('location.search','window.__query'));check('duplicate execution prevented',page.locator('.preview-banner').count()==1);page.close()
        for f in targets[:4]:
            page,seen,fails,errors=run(faults={f:99})
            check('permanent failure shown: '+f,page.locator('html').get_attribute('data-sb-ready')=='error' and 'Не удалось' in page.locator('#sb-startup').inner_text() and page.locator('#sb-startup a').count()==1)
            check('retry count bounded: '+f,seen[f]==(4 if f.endswith('.css') else 3),seen)
            check('no misleading ready state: '+f,page.evaluate("window.SB_APP_STATE!=='ready'"))
            if f.endswith('config.js'):check('configuration failure never starts preview',not seen['assets/js/catalog-data.js'] and not seen['assets/js/store.js'])
            page.close()
        page,seen,fails,errors=run(live=True)
        check('live startup uses configured API',page.locator('html').get_attribute('data-sb-ready')=='ready' and page.locator('.detail-copy h1').inner_text()==product['name']);check('live never requests local preview catalogue',seen['assets/js/catalog-data.js']==0 and page.evaluate('window.SB_CATALOG===undefined'));check('live has no preview notice',page.locator('.preview-banner').count()==0);page.close()
        page,seen,fails,errors=run(faults={'assets/js/catalog-data.js':2});check('third attempt recovers',seen['assets/js/catalog-data.js']==3 and page.locator('html').get_attribute('data-sb-ready')=='ready');page.close()
        csspath='assets/css/style.css'
        for lag in (100,650,1800):
            page,seen,fails,errors=run(lag_ms=lag)
            events=page.evaluate('window.SB_BOOT_EVENTS'); css_events=[x for x in events if x['resource']==csspath]
            check(f'{lag}ms delay keeps original request',seen[csspath]==1,seen)
            check(f'{lag}ms delay classified as successful first load',css_events==[{'resource':csspath,'stage':'initial-applied-late','attempt':0}],css_events)
            check(f'{lag}ms delay keeps single applied stylesheet',page.locator('link[rel=stylesheet]').count()==1 and page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--sb-css-version').trim()==='21'"))
            check(f'{lag}ms delay correct product and no JS error',page.locator('html').get_attribute('data-sb-ready')=='ready' and page.locator('.detail-copy h1').inner_text()==product['name'] and not errors,errors);page.close()
        page,seen,fails,errors=run(faults={csspath:1},lag_ms=650,lag_retry=True)
        events=page.evaluate('window.SB_BOOT_EVENTS'); css_events=[x for x in events if x['resource']==csspath]
        check('retry waits for CSS marker too',seen[csspath]==2 and css_events==[{'resource':csspath,'stage':'initial-missing','attempt':0},{'resource':csspath,'stage':'recovered','attempt':1}],css_events)
        check('recovery removes original failed stylesheet',page.locator('link[rel=stylesheet]').count()==1 and page.locator('link[rel=stylesheet]').get_attribute('href').endswith('?sb_retry=1'))
        check('retry with late application renders product',page.locator('html').get_attribute('data-sb-ready')=='ready' and page.locator('.detail-copy h1').inner_text()==product['name'] and not errors,errors);page.close()
        page,seen,fails,errors=run(wrong_css=1)
        css_events=[x for x in page.evaluate('window.SB_BOOT_EVENTS') if x['resource']==csspath]
        check('HTTP 200 without marker is still a failure',seen[csspath]==2 and css_events==[{'resource':csspath,'stage':'initial-missing','attempt':0},{'resource':csspath,'stage':'recovered','attempt':1}],css_events)
        check('bad CSS removed and correct stylesheet applied',page.locator('link[rel=stylesheet]').count()==1 and page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--sb-css-version').trim()==='21'"))
        page.close()
    except Exception as e:check('test runtime',False,repr(e))
    finally:browser.close()
(root/'docs/v21-startup-tests.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print('checks',len(checks),'pass',sum(x['status']=='PASS' for x in checks),'fail',sum(x['status']=='FAIL' for x in checks),flush=True);sys.exit(any(x['status']=='FAIL' for x in checks))
