import {readFileSync,writeFileSync} from 'node:fs';import {runInNewContext} from 'node:vm';
// Only execute the trusted, local, developer-maintained data file; no user input.
const raw=readFileSync(new URL('./assets/products.js',import.meta.url),'utf8');const list=runInNewContext(raw+'\nPRODUCTS',{}, {timeout:1000});writeFileSync(new URL('./order-products.json',import.meta.url),JSON.stringify(list.map(({id,name,price})=>({id,name,price})),null,2));
