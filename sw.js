// B52 static GitHub Pages / PWA cache. Generated revision must agree with data.json and index.html.
const CACHE='b52-mountain-v193yt2search-91514778ded55151-r1';
const EXPECTED_REVISION='91514778ded55151';
const ASSETS=['./index.html','./data.json','./manifest.webmanifest','./icon-192.png','./icon-512.png','./map-context-190c873c.jpg','./map-detail-c48597c0.webp'];
const assetURL=p=>new URL(p,self.location.href).href;
const INDEX_URL=assetURL('./index.html');

self.addEventListener('install',e=>e.waitUntil((async()=>{
  const cache=await caches.open(CACHE);
  try{
    // A partial or stale GitHub Pages deployment must not replace the old
    // working offline cache. Fetch everything and verify both data revisions.
    const responses=await Promise.all(ASSETS.map(async p=>{
      const response=await fetch(new Request(assetURL(p),{cache:'reload'}));
      if(!response.ok)throw Error('Missing PWA asset: '+p);
      return response;
    }));
    const html=await responses[0].clone().text();
    const json=await responses[1].clone().json();
    const block=html.match(/<script id="initial-data" type="application\/json">([\s\S]*?)<\/script>/);
    if(!block||!html.includes('v1.9.3-YT2-Search')||JSON.parse(block[1]).revision!==EXPECTED_REVISION||json.revision!==EXPECTED_REVISION){
      throw Error('Incomplete deployment or mismatched data revision');
    }
    await Promise.all(ASSETS.map((p,i)=>cache.put(assetURL(p),responses[i])));
    await self.skipWaiting();
  }catch(err){
    // Keep the already activated previous version; discard only this failed cache.
    await caches.delete(CACHE);
    throw err;
  }
})()));

self.addEventListener('activate',e=>e.waitUntil((async()=>{
  for(const key of await caches.keys()){
    if(!key.startsWith('b52-mountain-')||key===CACHE)continue;
    // Only remove the previous B52 cache for this Pages subdirectory.
    const old=await caches.open(key);
    if(await old.match(INDEX_URL))await caches.delete(key);
  }
  await self.clients.claim();
})()));

self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||new URL(e.request.url).origin!==self.location.origin)return;
  if(e.request.mode==='navigate'){
    e.respondWith(fetch(e.request,{cache:'no-store'}).then(r=>{
      if(!r.ok)throw Error('Navigation unavailable');
      return r;
    }).catch(()=>caches.open(CACHE).then(c=>c.match(INDEX_URL))));
    return;
  }
  e.respondWith(caches.open(CACHE).then(c=>c.match(e.request)).then(r=>r||fetch(e.request)));
});

self.addEventListener('message',e=>{
  if(e.data?.type==='B52_CACHE_VERSION'&&e.ports[0])e.ports[0].postMessage({cache:CACHE});
});
