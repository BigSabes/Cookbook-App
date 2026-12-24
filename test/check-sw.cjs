const vm=require('node:vm'),assert=require('node:assert/strict'),fs=require('node:fs');
const handlers={},calls=[],cached=new Map();
const scope='https://staging.example.test/';
const cache={addAll:async reqs=>{calls.push(...reqs.map(r=>r.url));},match:async req=>cached.get(req.url||String(req)),put:async (req,res)=>cached.set(req.url||String(req),res)};
let network=true;
const context={URL,Request,Response,caches:{open:async()=>cache},fetch:async()=>{if(!network)throw Error('offline');return new Response('fresh');},self:{registration:{scope},location:{origin:'https://staging.example.test'},addEventListener:(name,fn)=>handlers[name]=fn,skipWaiting:()=>{},clients:{claim:()=>{}}}};
vm.runInNewContext(fs.readFileSync(require('node:path').resolve(__dirname,'../upload/sw.js'),'utf8'),context);
(async()=>{
let pending;handlers.install({waitUntil:p=>pending=p});await pending;
for(const p of ['index.html','tuscan.css','brand-emblem.webp','manifest.webmanifest','icon-192.png','icon-512.png'])assert(calls.includes(scope+p),p);
function nav(url){let out;handlers.fetch({request:{method:'GET',url,mode:'navigate'},respondWith:p=>out=p});return out;}
assert.equal(await (await nav(scope)).text(),'fresh');
network=false;
assert.equal(await (await nav(scope)).text(),'fresh');
assert.equal((await nav(scope+'?auth=recovery')).status,503);
assert.equal(nav('https://outside.example.test/'),undefined);
console.log('PASS service-worker precache, fresh navigation, offline shell, offline authentication guard, external request bypass');
})().catch(e=>{console.error(e);process.exit(1)});
