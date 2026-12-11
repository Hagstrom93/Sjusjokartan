/* Sjusjoen by Hagström – keeps the map working without coverage.
   The app and its data files: network first, the saved copy when there is no coverage.
   Kartverket's base map: saved squares first (downloaded or already seen), else the network. */
const V="60292d21b7",APP="app-"+V,DATA="data",AUTO="kart-auto",DL="kart-nedladdad",AUTO_MAX=3000;
const CORE=["./","manifest.webmanifest","icon-192.png","icon-512.png"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(APP).then(c=>c.addAll(CORE)).catch(()=>{}).then(()=>self.skipWaiting()));});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith("app-")&&k!==APP).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
const late=ms=>new Promise((_,no)=>setTimeout(()=>no(new Error("timeout")),ms));
async function page(req){
  const c=await caches.open(APP);
  try{const r=await Promise.race([fetch(req),late(6000)]);if(r&&r.ok&&!r.headers.get("x-sj-login")){c.put("./",r.clone());}return r;}
  catch(e){return (await c.match("./"))||(await c.match(req,{ignoreSearch:true}))||Response.error();}
}
async function data(req){
  const c=await caches.open(DATA),key=req.url.split("?")[0];
  try{const r=await Promise.race([fetch(req),late(8000)]);if(r&&r.ok)c.put(key,r.clone());return r;}
  catch(e){return (await c.match(key))||Response.error();}
}
let added=0;
async function tile(req){
  const url=req.url;
  const hit=(await (await caches.open(DL)).match(url))||(await (await caches.open(AUTO)).match(url));if(hit)return hit;
  try{const r=await fetch(url,{mode:"cors"});
    if(r&&r.ok){const c=await caches.open(AUTO);c.put(url,r.clone()).catch(()=>{});if(++added%100===0)trim(c,AUTO_MAX);}return r;}
  catch(e){
    /* the map server didn't allow a readable copy: keep an opaque one, but fewer of them (they count heavily against storage) */
    const r=await fetch(req);try{if(r&&(r.ok||r.type==="opaque")){const c=await caches.open(AUTO);await c.put(url,r.clone());if(++added%50===0)trim(c,600);}}catch(e2){}return r;}
}
async function trim(c,max){try{const ks=await c.keys();if(ks.length>max)for(const k of ks.slice(0,ks.length-max))await c.delete(k);}catch(e){}}
self.addEventListener("fetch",e=>{
  const req=e.request;if(req.method!=="GET")return;
  const u=new URL(req.url);
  if(u.hostname==="cache.kartverket.no"||(u.hostname==="wms.geonorge.no"&&/wms\.hoyde-dtm-nhm/.test(u.pathname))){e.respondWith(tile(req));return;}
  if(u.origin!==self.location.origin)return;
  if(req.mode==="navigate"){e.respondWith(page(req));return;}
  if(/\.json$/i.test(u.pathname)){e.respondWith(data(req));return;}
  if(/\.(png|webmanifest)$/i.test(u.pathname)){e.respondWith(caches.match(req).then(r=>r||fetch(req)));}
});
