import fs from 'node:fs';
import assert from 'node:assert/strict';
import vm from 'node:vm';
const src=fs.readFileSync(new URL('./assets/store.js',import.meta.url),'utf8');
const own=src.match(/function ownLink\(a\)\{[^\n]+/)[0];
const stateURL=src.match(/function stateURL\(u\)\{[^\n]+/)[0];
const rows=[];
const check=(test,fn)=>{try{fn();rows.push({test,status:'PASS'})}catch(e){rows.push({test,status:'FAIL',detail:e.message})}};
for(const base of ['file:///C:/Users/Test/SonyBoy/index.html','file:///C:/Users/Test/SonyBoy/catalog.html?product=1','https://shop.example/index.html']){
 const location=new URL(base),fileMode=location.protocol==='file:',state={cart:{1:2},fav:[5],t:123};
 const env={URL,URLSearchParams,JSON,location,fileMode,state};vm.createContext(env);vm.runInContext(own+'\n'+stateURL+'\nthis.own=ownLink;this.target=stateURL;',env);
 for(const href of ['index.html','catalog.html','about.html','about.html#delivery','about.html#contacts','cart.html','checkout.html','favorites.html']){
  check(`${base} → ${href}: допустимая ссылка`,()=>assert.ok(env.own({getAttribute:()=>href,target:''})));
  check(`${base} → ${href}: правильный адрес`,()=>{const result=new URL(env.target(env.own({getAttribute:()=>href,target:''})));assert.equal(result.pathname,new URL(href,base).pathname);if(fileMode){assert.deepEqual(JSON.parse(new URLSearchParams(result.hash.slice(1)).get('sb')),state);if(href.includes('#'))assert.equal(result.searchParams.get('section'),href.split('#')[1]);}else assert.equal(result.hash,new URL(href,base).hash);});
 }
 for(const href of ['https://t.me/SmirnovRnD','javascript:alert(1)','mailto:test@example.com'])check(`${base}: внешняя ссылка ${href}`,()=>assert.equal(env.own({getAttribute:()=>href,target:''}),null));
}
fs.writeFileSync(new URL('./link-tests.json',import.meta.url),JSON.stringify(rows,null,2));console.log('URL tests',rows.length,'passed',rows.filter(r=>r.status==='PASS').length);
