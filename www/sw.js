// Site web seulement : garde sur l'appareil ce qui a déjà été ouvert, et le rejoue sans réseau.
// Chaque fichier est rangé avec son empreinte (version.json) : une nouvelle version remplace toujours l'ancienne.
const C='atlas';let M=null,tM=0;
const attends=(p,ms)=>Promise.race([p,new Promise((_,n)=>setTimeout(()=>n(Error('lent')),ms))]);
async function liste(){if(M&&Date.now()-tM<6e4)return M;const c=await caches.open(C);try{const r=await attends(fetch('version.json',{cache:'no-store'}),4000);if(!r.ok)throw 0;await c.put('version.json',r.clone());M=await r.json()}catch(e){const r=await c.match('version.json');if(r)M=await r.json();else if(!M)M={files:{}}}tM=Date.now();return M}
const emp=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
async function sers(n,req){const c=await caches.open(C),m=await liste(),f=m.files&&m.files[n];if(!f)return fetch(req);const k=n+'?h='+f.h,ok=await c.match(k);if(ok)return ok;
 try{const r=await fetch(n,{cache:'no-cache'});if(!r.ok)return r;const b=await r.clone().arrayBuffer();if(await emp(b)===f.h){for(const q of await c.keys())if(new URL(q.url).pathname===new URL(n,self.registration.scope).pathname)await c.delete(q);await c.put(k,r.clone())}return r}
 catch(e){const v=await c.match(n,{ignoreSearch:true});if(v)return v;throw e}}
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url),s=self.registration.scope;if(e.request.method!=='GET'||!u.href.startsWith(s))return;let n=decodeURIComponent(u.href.slice(s.length).split(/[?#]/)[0]);if(n==='version.json'||n==='Atlas.apk'||n==='sw.js')return;e.respondWith(sers(n||'index.html',e.request))});
