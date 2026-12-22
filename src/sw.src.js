/* 작업장부(job-ledger) 전용 */
const APP='job-ledger',CACHE=APP+'-v__V__',FILES=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./icon-maskable-512.png','./apple-touch-icon.png'];
const ok=t=>t.slice(0,600).includes('<meta name="app-id" content="'+APP+'">');
self.addEventListener('install',e=>e.waitUntil((async()=>{
  if(!new URL(self.registration.scope).pathname.endsWith('/'+APP+'/'))throw Error('다른 앱의 주소');
  const got=await Promise.all(FILES.map(async f=>{const r=await fetch(new Request(f,{cache:'reload'}));if(!r.ok)throw Error(f);return[f,r]}));
  for(const[f,r]of got)if(/^\.\/(index\.html)?$/.test(f)&&!ok(await r.clone().text()))throw Error('다른 앱의 화면');
  const c=await caches.open(CACHE);for(const[f,r]of got)await c.put(f,r);await self.skipWaiting()})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith(APP+'-v')&&k!==CACHE)await caches.delete(k);await self.clients.claim()})()));
self.addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET')return;const u=new URL(q.url);if(u.origin!==location.origin||u.pathname.endsWith('/version.json')||q.cache==='no-store'||q.cache==='reload')return;
  e.respondWith((async()=>{const c=await caches.open(CACHE);
    if(q.mode==='navigate'){const s=await c.match('./index.html');if(s)return s;return fetch(q)}
    return await c.match(q,{ignoreSearch:true})||fetch(q)})())});
