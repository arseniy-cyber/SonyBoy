"use strict";
(() => {
const zone='Europe/Moscow';
function day(now=new Date()){const parts=new Intl.DateTimeFormat('en-CA',{timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now);const v=Object.fromEntries(parts.map(p=>[p.type,p.value]));return `${v.year}-${v.month}-${v.day}`;}
function plus(date,n){const d=new Date(date+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+n);return d.toISOString().slice(0,10)}
function range(now=new Date()){return {min:day(now),max:plus(day(now),30)}}
function slots(date,now=new Date()){const r=range(now);if(typeof date!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(date)||date<r.min||date>r.max)return [];const dt=new Date(date+'T12:00:00+03:00');if(!Number.isFinite(+dt)||day(dt)!==date)return [];const a=[];for(let m=600;m<1200;m+=30){const time=String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0');if(+new Date(date+'T'+time+':00+03:00')>+now)a.push(time)}return a}
function valid(date,time,now=new Date()){return typeof time==='string'&&slots(date,now).includes(time)}
globalThis.SBPickup=Object.freeze({range,plus,slots,valid});
})();
