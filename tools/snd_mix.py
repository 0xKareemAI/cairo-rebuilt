# Mixes the recorded traces through the site's own mixer (site/sound.js) in an offline audio context, saves WAV, prints levels, draws spectrograms.
# python3 snd_mix.py id[,id] [seconds] [call]    call: also start the call to prayer 2 s in (or "tone": a plain tone instead)
import threading,http.server,sys,json,time,os,base64,wave,numpy as np
from playwright.sync_api import sync_playwright as P
PORT=int(os.environ.get("MPORT","8236"));TR='/tmp/snd_out/tr/';OUT='/tmp/snd_out/mix/';os.makedirs(OUT,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory="site",**k)
    def do_GET(s):
        if s.path.startswith('/tr/') or s.path=='/m.html':
            d=open(TR+s.path[4:],'rb').read() if s.path!='/m.html' else b'<!doctype html><meta charset=utf-8><title>m</title>';s.send_response(200);s.send_header('content-type','text/html' if s.path=='/m.html' else 'application/json');s.end_headers();s.wfile.write(d)
        else:super().do_GET()
    def log_message(s,*a):pass
h=http.server.ThreadingHTTPServer(("127.0.0.1",PORT),Q);threading.Thread(target=h.serve_forever,daemon=True).start()
JS='''async([id,sec,call,phone,solo])=>{const M=await import('./sound.js'),tr=await(await fetch('tr/'+id+'.json')).json(),mp=await(await fetch('soundmap.json')).json(),raw=await(await fetch('sounds.json')).arrayBuffer();
 const loop=tr.k.length,sr=44100,N=Math.round(sec/.05),X=new OfflineAudioContext(2,Math.ceil(sec*sr),sr);let n=0;const K=new Map(),[bx,by,W,H,b]=tr.b;let list=[],ppl=[],cam=[];
 const w={inside:(x,y)=>{const i=Math.floor(x-bx),j=Math.floor(y-by);return i>=0&&j>=0&&i<W&&j<H&&b.charCodeAt(j*W+i)===49},land:()=>true,ground:()=>tr.ear[0][2]-tr.ear[0][3],cars:()=>list,people:()=>ppl,camels:()=>cam,rider:()=>{const m=tr.me[n];return m?{x:m[0],y:m[1],z:m[2],a:m[3],v:m[4]}:null},share:()=>.7,hour:()=>tr.s.h,mosques:mp.mosques,cafes:mp.cafes,map:M.readMap(mp),ear:()=>{const e=tr.ear[n];return{x:e[0],y:e[1],z:e[2],h:e[3],fx:e[4],fy:e[5]}}};
 const load=()=>{for(const o of K.values())o.e=-1;list=tr.k[n].map(q=>{let o=K.get(q[0]);if(!o)K.set(q[0],o={i:q[0]});[,o.px,o.py,o.pz,o.a,o.v,o.st,o.f]=q;o.e=1;return o});if(tr.p[n])ppl=tr.p[n].map(p=>({px:p[0],py:p[1],e:1}));if(tr.c[n])cam=tr.c[n].map((p,i)=>Object.assign(cam[i]||{},{x:p[0],y:p[1],mode:p[2]}))};
 load();const mx=M.mixer(X,X.destination,w,phone);if(solo){const D=X.createGain();D.gain.value=0;for(const k in mx.bus)if(k!==solo){mx.bus[k].disconnect();mx.bus[k].connect(D)}}await M.unpack(X,raw,mx.has,()=>0);let cb=null;if(call==='tone'){cb=X.createBuffer(1,20*24000,24000);const d=cb.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=(i%48000<24000?.25:0)*Math.sin(2*Math.PI*440*i/24000)*Math.min(1,(i%48000)/600)}else if(call){const c=await(await fetch('adhan.json')).arrayBuffer();cb=await new OfflineAudioContext(1,1,24000).decodeAudioData(c)}
 let cost=0,maxV=0,zone='',log=[];for(let q=1;q<N;q++)X.suspend(q*.05).then(()=>{n=q%loop;load();if(cb&&q===40)mx.callOn(cb,'test');const a=performance.now();mx.tick(.05);cost+=performance.now()-a;maxV=Math.max(maxV,mx.voices);zone=mx.E.name;for(const s of mx.spots)if(!log.includes(s.k))log.push(s.k);X.resume()});
 mx.tick(.05);const t0=performance.now(),r=await X.startRendering(),ms=performance.now()-t0,o=new Int16Array(r.length*2),L=r.getChannelData(0),R=r.getChannelData(1);let pk=0;for(let i=0;i<r.length;i++){pk=Math.max(pk,Math.abs(L[i]),Math.abs(R[i]));o[i*2]=Math.max(-1,Math.min(1,L[i]))*32767;o[i*2+1]=Math.max(-1,Math.min(1,R[i]))*32767}
 const u=new Uint8Array(o.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return{wav:btoa(s),pk,ms,cost:cost/N,maxV,zone,spots:log,E:{c:mx.E.c.map(v=>Math.round(v*100)/100),enc:mx.E.enc.toFixed(2),crowd:mx.E.crowd.toFixed(1),z:tr.s.id==='giza'?mx.E.z1:0},mos:mx.mos.filter(v=>v.m).map(v=>[Math.round(Math.hypot(v.m[0]-mx.E.x,v.m[1]-mx.E.y)),v.lag.toFixed(2),v.g.gain.value.toFixed(3)])}}'''
ids=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else sorted(f[:-5] for f in os.listdir(TR));sec=float(sys.argv[2]) if len(sys.argv)>2 else 28;call=sys.argv[3] if len(sys.argv)>3 else '';phone=bool(os.environ.get('PHONE'))
with P() as p:
    b=p.chromium.launch();g=b.new_page();g.on("console",lambda m:print("LOG",m.text[:500]) if m.type in("error","warning") else 0);g.on("pageerror",lambda e:print("ERR",str(e)[:500]));g.goto(f"http://127.0.0.1:{PORT}/m.html")
    for i in ids:
        r=g.evaluate(JS,[i,sec,call,phone,os.environ.get('SOLO','')]);n=OUT+i+('_call' if call else '')+os.environ.get('SOLO','')+'.wav';d=base64.b64decode(r.pop('wav'));w=wave.open(n,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(44100);w.writeframes(d);w.close()
        x=np.frombuffer(d,'<i2').reshape(-1,2)/32768;e=np.sqrt(np.mean(x[:len(x)//4410*4410].reshape(-1,4410,2)**2,(1,2)));db=lambda v:round(float(20*np.log10(v+1e-7)),1);jump=np.abs(np.diff(x,axis=0)).max()
        print(i,'| rms',db(np.sqrt(np.mean(x**2))),'p10',db(np.percentile(e,10)),'p95',db(np.percentile(e,95)),'peak',db(r['pk']),'maxstep',round(float(jump),2),'| render x realtime',round(r['ms']/1000/sec,3),'tick ms',round(r['cost'],3),'voices',r['maxV'],'|',r['zone'],r['spots'],r['E'],r['mos'],flush=True)
    b.close()
