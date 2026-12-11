/* Offline-Betrieb. Bei jeder neuen Version der App die Nummer erhöhen. */
const CACHE="ruder-trainer-5.9";
const FILES=["./","index.html","manifest.webmanifest","icon-180.png","icon-192.png","icon-512.png"];
const XLSX="https://cdn.sheetjs.com/xlsx-0.20.3/package/dist/xlsx.full.min.js";
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(async c=>{
  await c.addAll(FILES);
  try{await c.put(XLSX,await fetch(XLSX,{mode:"no-cors"}))}catch(err){}
  await self.skipWaiting()}))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys()
  .then(k=>Promise.all(k.filter(n=>n.startsWith("ruder-trainer-")&&n!==CACHE).map(n=>caches.delete(n))))
  .then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  const r=e.request;if(r.method!=="GET")return;
  if(r.url===XLSX){e.respondWith(caches.match(XLSX).then(h=>h||fetch(r).then(res=>{const k=res.clone();caches.open(CACHE).then(c=>c.put(XLSX,k));return res})));return}
  if(new URL(r.url).origin!==location.origin)return;
  /* Erst das Netz (damit Updates ankommen), ohne Netz der Zwischenspeicher */
  e.respondWith(fetch(r).then(res=>{if(res.ok){const k=res.clone();caches.open(CACHE).then(c=>c.put(r,k))}return res})
    .catch(()=>caches.match(r,{ignoreSearch:true}).then(h=>h||(r.mode==="navigate"?caches.match("index.html"):Response.error()))))});
