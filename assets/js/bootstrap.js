/* SonyBoy V21 — bounded resource recovery; wait for CSS application before retrying. */
(()=>{'use strict';
if(window.SB_BOOT_STARTED)return;window.SB_BOOT_STARTED=true;
const root=document.documentElement,events=window.SB_BOOT_EVENTS=[];
const log=(resource,stage,attempt)=>{const entry={resource,stage,attempt};if(events.length<100)events.push(entry);window.dispatchEvent(new CustomEvent('sonyboy:resource',{detail:entry}))};
const pause=ms=>new Promise(r=>setTimeout(r,ms));
function fail(){root.dataset.sbReady='error';const status=document.getElementById('sb-startup');if(status){status.firstChild.textContent='Не удалось загрузить сайт. Проверьте подключение и повторите загрузку. '}}
function load(path,kind,attempt){return new Promise((resolve,reject)=>{const el=document.createElement(kind==='script'?'script':'link');const url=path+(attempt?'?sb_retry='+attempt:'');let done=false;const finish=ok=>{if(done)return;done=true;clearTimeout(timer);el.onload=el.onerror=null;if(ok)resolve(el);else{el.remove();reject(Error(path))}};el.onload=()=>finish(true);el.onerror=()=>finish(false);if(kind==='script'){el.src=url;el.async=false}else{el.rel='stylesheet';el.href=url}const timer=setTimeout(()=>finish(false),12000);document.head.appendChild(el)})}
async function required(path,kind,valid){for(let attempt=0;attempt<3;attempt++){if(valid())return;if(attempt)await pause(attempt*200);try{await load(path,kind,attempt);if(valid()){if(attempt)log(path,'recovered',attempt);return}}catch{}log(path,'failed',attempt)}throw Error(path)}
const CSS_PATH='assets/css/style.css';
const stylesheet=()=>getComputedStyle(root).getPropertyValue('--sb-css-version').trim()==='21';
// A deferred script can run before WebKit exposes newly applied CSS to getComputedStyle.
// Listen for explicit failure, and poll actual application (load alone is not proof).
// After the link settles, allow 3 seconds for style application; otherwise 12 seconds.
function waitApplied(link,loaded=false){return new Promise(resolve=>{
  const start=performance.now();let settledAt=loaded?start:null,timer,done=false;
  const finish=ok=>{if(done)return;done=true;clearTimeout(timer);link.removeEventListener('load',onLoad);link.removeEventListener('error',onError);resolve(ok)};
  const onLoad=()=>{if(settledAt===null)settledAt=performance.now()};
  const onError=()=>finish(false);
  function poll(){if(done)return;if(stylesheet())return finish(true);const now=performance.now();
    if(settledAt===null&&(document.readyState==='complete'||link.sheet))settledAt=now;
    if(now-start>=12000||(settledAt!==null&&now-settledAt>=3000))return finish(false);
    timer=setTimeout(poll,50);
  }
  link.addEventListener('load',onLoad);link.addEventListener('error',onError);poll();
})}
async function requiredCSS(){
  if(stylesheet())return;
  const original=[...document.querySelectorAll('link[rel="stylesheet"]')].find(x=>x.getAttribute('href')===CSS_PATH);
  if(original&&await waitApplied(original)){log(CSS_PATH,'initial-applied-late',0);return;}
  log(CSS_PATH,'initial-missing',0);if(original)original.remove();
  for(let attempt=1;attempt<=3;attempt++){
    await pause(attempt*200);let link;
    try{link=await load(CSS_PATH,'style',attempt);if(await waitApplied(link,true)){log(CSS_PATH,'recovered',attempt);return}}catch{}
    if(link)link.remove();log(CSS_PATH,'failed',attempt);
  }
  throw Error(CSS_PATH);
}
const config=()=>{const c=window.SB_CONFIG;return !!(c&&(c.preview===true||(c.preview===false&&typeof c.api==='string'&&c.api)))};
const catalog=()=>Array.isArray(window.SB_CATALOG);
const retries=new WeakMap();
function imageFailure(img){if(!(img instanceof HTMLImageElement))return;const src=img.getAttribute('src')||'';if(!/^assets\/images\/[a-zA-Z0-9._/-]+(?:\?sb_retry=\d+)?$/.test(src)||src.includes('..'))return;const path=src.split('?')[0];const old=retries.get(img);const attempt=old?.path===path?old.attempt+1:1;if(old?.path===path&&old.pending)return;if(attempt>2){if(!old.exhausted){old.exhausted=true;log(path,'image-unavailable',2)}return;}const state={path,attempt,pending:true};retries.set(img,state);log(path,'image-failed',attempt);setTimeout(()=>{if(!img.isConnected||img.getAttribute('src')!==src){state.pending=false;return}state.pending=false;img.src=path+'?sb_retry='+attempt},attempt*200)}
document.addEventListener('error',e=>imageFailure(e.target),true);
document.addEventListener('load',e=>{const state=retries.get(e.target);if(state&&e.target instanceof HTMLImageElement&&e.target.getAttribute('src')===state.path+'?sb_retry='+state.attempt)log(state.path,'image-recovered',state.attempt)},true);
async function boot(){try{await requiredCSS();await required('assets/js/config.js','script',config);if(window.SB_CONFIG.preview===true)await required('assets/js/catalog-data.js','script',catalog);await required('assets/js/store.js','script',()=>['starting','ready','error'].includes(window.SB_APP_STATE));for(const img of document.images){if(img.complete&&!img.naturalWidth&&img.getAttribute('src'))imageFailure(img)}if(window.SB_APP_STATE==='error')fail();else if(window.SB_APP_STATE!=='ready'){setTimeout(()=>{if(window.SB_APP_STATE==='starting')fail()},45000)}}catch(e){log('startup','unavailable',0);fail()}}
boot();
})();
