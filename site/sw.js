// Serves the saved copy of the game. It never decides what to save: offline.js does that, and leaves a list of files by content.
const C='cairo-offline',at=k=>new URL(k,self.registration.scope).href;let P=null;
const list=()=>P||(P=caches.open(C).then(c=>c.match(at('_pack'))).then(r=>r?r.json():null).catch(()=>null));
// a finished update takes over when the game is next opened, never half way through a ride
const turn=async()=>{const c=await caches.open(C),n=await c.match(at('_next'));if(n){await c.put(at('_pack'),n);await c.delete(at('_next'))}P=null};
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url),s=new URL(self.registration.scope);if(q.method!=='GET'||u.origin!==s.origin||!u.pathname.startsWith(s.pathname)||u.searchParams.has('fresh'))return;
 const p=decodeURIComponent(u.pathname.slice(s.pathname.length))||'index.html';
 e.respondWith((async()=>{if(q.destination==='document'||q.mode==='navigate'&&q.destination!=='iframe')await turn();const l=await list(),h=l&&l.files[p];if(h){const r=await(await caches.open(C)).match(at('_f/'+h[0]));if(r)return r}return fetch(q)})())});
