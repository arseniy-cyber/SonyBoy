// Build a publishable static tree, never expose backend, docs or draft catalog.
import {readFileSync,writeFileSync,mkdirSync,cpSync,existsSync} from 'node:fs';
import {resolve,dirname,join} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url));
const [store,api,key,manifest,dest='dist']=process.argv.slice(2);
function httpsOrigin(value){const u=new URL(value);if(u.protocol!=='https:'||u.username||u.password||u.pathname!=='/'||u.search||u.hash||u.origin==='null')throw Error('Use an exact HTTPS origin without path');return u.origin}
if(!store||!api||!key||!manifest)throw Error('Usage: node tools/build_secure.mjs https://STORE https://API-or-/api SITE_KEY approved-images.json [new-output-directory]');
const origin=httpsOrigin(store);let apiOrigin,apiBase;if(api==='/api'){apiOrigin=origin;apiBase=api}else{const u=new URL(api);if(u.protocol!=='https:'||u.username||u.password||u.search||u.hash||!['/','/api','/api/'].includes(u.pathname))throw Error('API must be HTTPS origin or /api');apiOrigin=httpsOrigin(u.origin);apiBase=u.origin+(u.pathname.startsWith('/api')?'/api':'')}
if(!/^[A-Za-z0-9_-]{10,150}$/.test(key))throw Error('Set the public Turnstile site key');
const approved=JSON.parse(readFileSync(manifest,'utf8'));if(!Array.isArray(approved)||approved.some(p=>typeof p!=='string'||!/^assets\/images\/(?:products|banners)\/[a-zA-Z0-9_./-]+\.(?:png|webp|jpe?g)$/.test(p)||p.includes('..')||!existsSync(join(root,p))))throw Error('approved-images.json must contain existing approved image paths');
const out=resolve(dest);if(existsSync(out))throw Error('Use a new empty output directory');
const directives=["default-src 'none'","script-src 'self' https://challenges.cloudflare.com","script-src-attr 'none'","style-src 'self'","style-src-attr 'none'","img-src 'self' data: https://res.cloudinary.com","font-src 'self'","connect-src 'self'"+(apiOrigin!==origin?' '+apiOrigin:'')+' https://challenges.cloudflare.com',"frame-src https://challenges.cloudflare.com https://yandex.ru","object-src 'none'","base-uri 'none'","form-action 'self'","worker-src 'none'","manifest-src 'self'","upgrade-insecure-requests"];
const meta=directives.join('; '),policy=meta+"; frame-ancestors 'none'";
const headers={'Content-Security-Policy':policy,'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'strict-origin-when-cross-origin','Permissions-Policy':'camera=(), microphone=(), geolocation=(), payment=(), usb=()'};
mkdirSync(out,{recursive:true});
for(const name of ['index','catalog','product','cart','checkout','about','privacy','admin']){let html=readFileSync(join(root,name+'.html'),'utf8').replace(/<script\b[^>]*\bsrc="assets\/js\/catalog-data\.js"[^>]*><\/script>/g,'');html=html.replace(/(<meta charset="utf-8">)/i,'$1<meta http-equiv="Content-Security-Policy" content="'+meta+'">');if(name==='index'&&!approved.includes('assets/images/banners/gta-vi.png'))html=html.replace('src="assets/images/banners/gta-vi.png"','');if(!html.includes('http-equiv="Content-Security-Policy"')||html.includes('catalog-data.js'))throw Error('Invalid production page');writeFileSync(join(out,name+'.html'),html)}
for(const file of ['assets/css/style.css','assets/js/bootstrap.js','assets/js/store.js','robots.txt',...new Set(approved)]){const to=join(out,file);mkdirSync(dirname(to),{recursive:true});cpSync(join(root,file),to)}
cpSync(join(root,'assets/images/brand'),join(out,'assets/images/brand'),{recursive:true});
writeFileSync(join(out,'assets/js/config.js'),'window.SB_CONFIG='+JSON.stringify({api:apiBase,turnstileSiteKey:key,preview:false})+';\n');
writeFileSync(join(out,'_headers'),'/*\n'+Object.entries(headers).map(([k,v])=>'  '+k+': '+v).join('\n')+'\n/admin.html\n  Cache-Control: no-store\n');
// Keep rule instructions out of public tree; print to console for Cloudflare/GitHub Pages setup.
console.log(JSON.stringify({output:out,origin,api:apiBase,headers,adminHeaders:{'Cache-Control':'no-store'}},null,2));
