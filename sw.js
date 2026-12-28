const CACHE='b52-mountain-v193yt-44d72006bfc0c9aa-1798442599404364000';
const ASSETS=['./index.html','./data.json','./manifest.webmanifest','./icon-192.png','./icon-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('b52-mountain-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||new URL(e.request.url).origin!==self.location.origin)return;
  if(e.request.mode==='navigate'){
    e.respondWith(fetch(e.request,{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('Navigation unavailable');return r}).catch(()=>caches.open(CACHE).then(c=>c.match('./index.html'))));return;
  }
  e.respondWith(caches.open(CACHE).then(c=>c.match(e.request)).then(r=>r||fetch(e.request)));
});

self.addEventListener('message',e=>{if(e.data?.type==='B52_CACHE_VERSION'&&e.ports[0])e.ports[0].postMessage({cache:CACHE})});
