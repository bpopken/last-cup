/* Last Cup service worker: lets the app open offline. Free, no server.
   Pages: network first, so updates arrive as soon as you're online; the cached copy is the fallback.
   Fonts and icons: cache first. Bump VERSION to drop old caches. */
const VERSION="lastcup-v1";
const CORE=["./","./index.html","./manifest.webmanifest","./icon-192.png","./icon-512.png","./apple-touch-icon.png"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  const r=e.request;if(r.method!=="GET")return;
  const u=new URL(r.url);
  if(r.mode==="navigate"){
    e.respondWith(fetch(r).then(res=>{const cp=res.clone();caches.open(VERSION).then(c=>c.put("./index.html",cp));return res}).catch(()=>caches.match("./index.html").then(m=>m||caches.match("./"))));
    return}
  const font=/fonts\.(googleapis|gstatic)\.com$/.test(u.hostname),same=u.origin===self.location.origin;
  if(!font&&!same)return;
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res&&(res.ok||res.type==="opaque")){const cp=res.clone();caches.open(VERSION).then(c=>c.put(r,cp))}return res})));
});
