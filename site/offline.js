// "Play offline": saves every file of the game on the device, checks each against its fingerprint, and offers to install it as an app.
(()=>{if(!('serviceWorker'in navigator)||!window.caches||!window.isSecureContext||!crypto.subtle||top!==self)return;
const C='cairo-offline',at=k=>new URL(k,document.baseURI.replace(/[?#].*/,'')).href,app=matchMedia('(display-mode:standalone)').matches||navigator.standalone===true,ios=/iPhone|iPad|iPod/.test(navigator.userAgent)||/Macintosh/.test(navigator.userAgent)&&navigator.maxTouchPoints>1;
let bip=null,state='idle',pc=0,mb=0,saved=false,ui=[];
addEventListener('beforeinstallprompt',e=>{e.preventDefault();bip=e;draw()});addEventListener('appinstalled',()=>{bip=null;draw()});
const hex=b=>[...new Uint8Array(b)].map(v=>v.toString(16).padStart(2,'0')).join('').slice(0,20);
const words=()=>{const done=state==='done'||saved&&state==='idle';
 if(state==='busy')return[`Saving the game… ${pc}%`,'Keep this page open. You can play while it saves.'];
 if(state==='stop')return['Carry on saving','The download stopped. What you have so far is kept.'];
 if(state==='no')return['Can’t save here','This browser doesn’t allow it. Open the page in Chrome, Edge or Safari.'];
 if(state==='full')return['Try again','There isn’t enough free space on this device.'];
 if(state==='next')return['Saved for offline','An update is ready. It starts the next time you open the game.'];
 if(done)return bip?['Install as an app','Saved. It works with no internet.']:['Saved for offline',ios&&!app?'To get an icon, tap Share, then Add to Home Screen.':'It works with no internet.'];
 return[bip?'Install and play offline':'Save to play offline',`Keeps the whole game on this device${mb?`, about ${mb} MB`:''}.`]};
const draw=()=>{const[a,b]=words(),idle=state==='busy'||state==='no'||(state==='done'||state==='next'||saved&&state==='idle')&&!bip;for(const o of ui){o.a.textContent=a;o.b.textContent=b;o.btn.disabled=idle;o.btn.style.setProperty('--p',state==='busy'?pc+'%':'0%');if(o.del)o.del.hidden=!saved||state==='busy'}};
const get=async(p,h)=>{for(let i=0;;i++){const u=p==='index.html'?'./':p,r=await fetch(u+(navigator.serviceWorker.controller||i?'?fresh='+h[0]:''),{cache:'no-cache'});if(!r.ok)throw Error(p+' '+r.status);const b=await r.arrayBuffer();if(hex(await crypto.subtle.digest('SHA-256',b))===h[0])return new Response(b,{headers:{'content-type':r.headers.get('content-type')||'application/octet-stream'}});if(i)throw Error('changed '+p)}};
const news=async()=>{const r=await fetch('pack.json',{cache:'no-store'});if(!r.ok)throw Error('pack');return r.json()};
let run=null;const save=(quiet)=>run||(run=(async()=>{if(!await navigator.serviceWorker.getRegistration())try{await navigator.serviceWorker.register('sw.js')}catch(e){if(!quiet&&navigator.onLine){state='no';draw();return}throw e}
 const c=await caches.open(C),had=await c.match(at('_pack')),l=await news();if(had&&(await had.json()).v===l.v)return;
 if(!quiet){state='busy';draw()}const all=Object.entries(l.files),sum=all.reduce((s,[,h])=>s+h[1],0);let got=0,i=0;navigator.storage?.persist?.().catch(()=>{});
 const work=async()=>{while(i<all.length){const[p,h]=all[i++],k=at('_f/'+h[0]);if(!await c.match(k))await c.put(k,await get(p,h));got+=h[1];if(!quiet){pc=Math.min(99,Math.floor(got/sum*100));draw()}}};
 const q=await Promise.allSettled([1,2,3,4,5].map(work)),bad=q.find(r=>r.status==='rejected');if(bad)throw bad.reason;
 await c.put(at(had?'_next':'_pack'),new Response(JSON.stringify(l),{headers:{'content-type':'application/json'}}));await navigator.serviceWorker.register('sw.js');saved=true;state=had?'next':'done';draw();
 const t=document.getElementById('tip');if(!quiet&&document.getElementById('start')?.hidden&&t)t.textContent='Cairo is saved. You can play it with no internet.'})().catch(e=>{console.warn(e);if(!quiet){state=e.name==='QuotaExceededError'?'full':'stop';draw()}}).finally(()=>{run=null}));
// files no list mentions any more
const tidy=async()=>{const c=await caches.open(C);if(await c.match(at('_next')))return;const r=await c.match(at('_pack'));if(!r)return;const l=await r.json(),keep=new Set(Object.values(l.files).map(h=>at('_f/'+h[0])));for(const k of await c.keys())if(k.url.includes('/_f/')&&!keep.has(k.url))await c.delete(k)};
const press=async()=>{if(bip){const e=bip;bip=null;e.prompt();const r=await e.userChoice;if(r.outcome!=='accepted'){draw();if(saved)return;return}}if(!saved||state==='stop'||state==='full')save();else draw()};
const drop=async()=>{await caches.delete(C);for(const r of await navigator.serviceWorker.getRegistrations())await r.unregister();saved=false;state='idle';pc=0;draw()};
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x)e.textContent=x;return e};
const build=()=>{const s=el('style');s.textContent=`.keep{pointer-events:auto;display:flex;align-items:center;gap:10px;min-height:44px;font-size:15px;font-weight:500;text-align:left;text-shadow:0 1px 10px #071127}.keep svg{width:20px;height:20px;flex:none}.keep small{display:block;font-size:13px;font-weight:400;opacity:.85}.keep:disabled{cursor:default}.keep:not(:disabled):hover b{text-decoration:underline;text-underline-offset:4px}.keep b{font-weight:500}.save{display:grid;gap:9px}.save p{margin:0;font-size:13.5px;opacity:.85}.save .b2{display:flex;gap:10px}.save button{height:44px;border-radius:13px;padding:0 18px;font-weight:500;background:linear-gradient(90deg,#ffffff3d var(--p,0%),#ffffff1a var(--p,0%))}.save .do{flex:1}@media (max-height:480px){.keep{min-height:34px;font-size:14px}.keep small{display:none}}`;document.head.append(s);
 const start=document.querySelector('#start .intro'),ic='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.500v11.500M7 10.500l5 5 5-5M4.500 20h15"/></svg>';
 if(start&&!app){const btn=el('button','keep');btn.innerHTML=ic;const x=el('span'),a=el('b'),b=el('small');x.append(a,b);btn.append(x);btn.onclick=press;start.append(btn);ui.push({btn,a,b})}
 const fine=document.querySelector('#more .fine');if(fine){const w=el('div','save'),h=el('span','lab','Play offline'),b=el('p'),r=el('div','b2'),btn=el('button','do'),del=el('button','','Remove');btn.onclick=press;del.onclick=drop;r.append(btn,del);w.append(h,b,r);fine.before(w);ui.push({btn,a:btn,b,del})}
 draw()};
const later=f=>{const go=()=>setTimeout(f,4000),s=document.getElementById('start');if(!s||!s.classList.contains('off'))return go();new MutationObserver((_,o)=>{if(!s.classList.contains('off')){o.disconnect();go()}}).observe(s,{attributes:true})};
addEventListener('DOMContentLoaded',async()=>{build();const r=await(await caches.open(C)).match(at('_pack')).catch(()=>null);saved=!!r;draw();
 if(saved){navigator.serviceWorker.register('sw.js').catch(()=>{});later(()=>{tidy().catch(()=>{});if(navigator.onLine)save(true)})}else{news().then(l=>{mb=Math.round(l.mb);draw()}).catch(()=>{});if(app)later(()=>save())}});
window.__off={get state(){return state},get saved(){return saved},save,tidy,drop}})();
