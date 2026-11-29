// Optional minimal backend; NOT needed to open index.html. No network calls in demo mode.
import './assets/pickup-times.js';
import { createHash, randomUUID } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const products=JSON.parse(readFileSync(new URL('./order-products.json',import.meta.url),'utf8'));
const catalog=new Map(products.map(p=>[p.id,p]));
const text=(v,max,required=false)=>typeof v==='string' && v===v.trim() && v.length<=max && (!required||v.length>0) && !/[\x00-\x1f\x7f]/.test(v);
export function validateOrder(body,now=new Date()){
 if(!body||typeof body!=='object'||Array.isArray(body)||body.consent!==true)return null;
 if(!text(body.name,80,true)||!text(body.city,80,true)||!text(body.phone,24,true)||!/^\+?[0-9 ()-]{7,24}$/.test(body.phone)||body.phone.replace(/\D/g,'').length<7||body.phone.replace(/\D/g,'').length>15)return null;
 if(!['phone','telegram'].includes(body.contact)||!['pickup','delivery'].includes(body.delivery)||!text(body.handle,33,body.contact==='telegram')||!text(body.address,240,body.delivery==='delivery')||!text(body.comment,300))return null;
 if(body.contact==='telegram'&&!/^@?[A-Za-z0-9_]{5,32}$/.test(body.handle))return null;
 if(body.delivery==='pickup'&&!globalThis.SBPickup.valid(body.pickupDate,body.pickupTime,now))return null;
 if(!Array.isArray(body.items)||body.items.length<1||body.items.length>100)return null;
 const items=[];const ids=new Set();let total=0;
 for(const row of body.items){if(!row||!Number.isInteger(row.id)||!catalog.has(row.id)||ids.has(row.id)||!Number.isInteger(row.qty)||row.qty<1||row.qty>99)return null;const p=catalog.get(row.id);ids.add(row.id);total+=p.price*row.qty;items.push({id:p.id,name:p.name,price:p.price,qty:row.qty,subtotal:p.price*row.qty})}
 return {name:body.name,phone:body.phone,contact:body.contact,handle:body.contact==='telegram'?body.handle:'',city:body.city,delivery:body.delivery,address:body.delivery==='delivery'?body.address:'',pickupDate:body.delivery==='pickup'?body.pickupDate:'',pickupTime:body.delivery==='pickup'?body.pickupTime:'',comment:body.comment,items,total};
}
const sha=s=>createHash('sha256').update(s).digest('hex');
export const makeOrderText=(o,id,now=new Date())=>['SonyBoy · заказ '+id,now.toLocaleString('ru-RU',{timeZone:'Europe/Moscow'})+' МСК',...o.items.map(x=>`${x.name} × ${x.qty} — ${x.subtotal} ₽`),'Итого (стоимость товаров): '+o.total+' ₽','Имя: '+o.name,'Телефон: '+o.phone,'Связь: '+(o.contact==='telegram'?'Telegram '+o.handle:'Телефон'),'Город: '+o.city,'Получение: '+(o.delivery==='pickup'?'Самовывоз':'Доставка'),o.address?'Адрес: '+o.address:'',o.delivery==='pickup'?'Желаемый самовывоз: '+o.pickupDate+' в '+o.pickupTime+' МСК':'',o.comment?'Комментарий: '+o.comment:'','Цена и наличие требуют подтверждения.'].filter(Boolean).join('\n');
// Idempotency state contains no plaintext personal data. Memory only, one instance; production must use durable shared storage.
export function createOrderHandler({enabled=false,origin='',send=async()=>{throw Error('disabled')},now=()=>Date.now(),limit=5}={}){
 const attempts=new Map(),receipts=new Map();const reply=(status,data)=>({status,data});
 return async function handle({method,requestOrigin,key,ip='unknown',body,contentType}){
  if(method!=='POST')return reply(405,{ok:false,message:'Требуется POST.'});
  if(!enabled)return reply(503,{ok:false,message:'Отправка заказов не подключена.'});
  if(!origin||requestOrigin!==origin)return reply(403,{ok:false,message:'Недопустимый источник запроса.'});
  if(!/^application\/json(?:;|$)/i.test(contentType||''))return reply(415,{ok:false,message:'Неверный формат.'});
  if(typeof key!=='string'||!/^[A-Za-z0-9-]{16,80}$/.test(key))return reply(400,{ok:false,message:'Неверный идентификатор запроса.'});
  const o=validateOrder(body,new Date(now()));if(!o)return reply(400,{ok:false,message:'Проверьте данные заказа.'});
  const t=now();for(const [k,v] of receipts)if(t-v.at>86400000&&v.state!=='pending')receipts.delete(k);for(const [k,v] of attempts)if(t-v.at>60000)attempts.delete(k);
  const digest=sha(JSON.stringify(o));const existing=receipts.get(key);if(existing){if(existing.digest!==digest)return reply(409,{ok:false,message:'Заказ изменился. Обновите заявку.'});if(existing.state==='done')return reply(200,{ok:true,id:existing.id});if(existing.state==='pending')return reply(409,{ok:false,message:'Заказ уже обрабатывается.'});return reply(409,{ok:false,message:'Статус передачи неизвестен. Свяжитесь с магазином, чтобы избежать дубля.'})}
  const r=attempts.get(ip)||{at:t,count:0};if(r.count>=limit||receipts.size>=10000||attempts.size>=10000)return reply(429,{ok:false,message:'Слишком много запросов. Повторите позже.'});r.count++;attempts.set(ip,r);
  const id='SB-'+randomUUID().replace(/-/g,'').slice(0,12).toUpperCase(),entry={id,digest,at:t,state:'pending'};receipts.set(key,entry);
  try{const sent=await send(makeOrderText(o,id,new Date(t)));if(sent!==true)throw Error('not confirmed');entry.state='done';return reply(200,{ok:true,id})}catch{entry.state='uncertain';return reply(502,{ok:false,message:'Подтверждение от сервиса не получено. Не повторяйте заказ с новым номером; уточните статус у магазина.'})}
 }
}
