# the trailer's soundtrack, made from scratch plus the game's own sounds. python3 score.py out.wav
import numpy as np,json,struct,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;BPM=120;B=60/BPM;rng=np.random.default_rng(7)
T1,T2,T3,T4,END=10.,28.,33.5,41.,46.5
CUTS=json.load(open('/tmp/cuts.json')) if len(sys.argv)>2 else [0,3,6,8.5,10,12,14,15.5,17,18.5,20,22,23.5,24.5,26,28,31.5,33.5,35.5,37.5,39,41]
N=int(END*SR);t_=lambda d:np.arange(int(d*SR))/SR
bus={k:np.zeros((N+SR*4,2)) for k in('dr','bs','mel','pad','fx','voc')}
def put(k,x,t,g=1.,pan=0.):
    i=int(round(t*SR))
    if x.ndim==1:a=(pan+1)*np.pi/4;x=np.stack([x*np.cos(a),x*np.sin(a)],1)*1.2
    if i<0:x=x[-i:];i=0
    n=min(len(x),len(bus[k])-i)
    if n>0:bus[k][i:i+n]+=x[:n]*g
def flt(x,lo=None,hi=None,o=2):
    if lo and hi:s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo:s=butter(o,lo,'high',fs=SR,output='sos')
    else:s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
nz=lambda d:rng.standard_normal(int(d*SR))
# ---- drums: darbuka (doum, tek, ka), frame drum, riq, kick, big hits
def doum(p=1.):
    t=t_(.5);f=92*p+70*np.exp(-t*55);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)+.35*np.sin(2*np.pi*np.cumsum(f*2.3)/SR)*np.exp(-t*24);return np.tanh(1.6*(x+.25*flt(nz(.5),300,1800)*np.exp(-t*90)))*.8
def tek(p=1.,s=1.):
    t=t_(.22);x=flt(nz(.22),1800*p,7800)*np.exp(-t*60)+.55*np.sin(2*np.pi*860*p*t)*np.exp(-t*42)+.3*np.sin(2*np.pi*1430*p*t)*np.exp(-t*55);return np.tanh(x*1.5)*.6*s
def frame():
    t=t_(1.1);f=58+38*np.exp(-t*22);return np.tanh(1.5*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.6)+.22*flt(nz(1.1),120,700)*np.exp(-t*30))
def riq(o=0):
    d=.32 if o else .09;t=t_(d);x=sum(np.sin(2*np.pi*f*t+i) for i,f in enumerate([5230,6170,7410,8890,10350]))*.12;return (flt(nz(d),5500,15000)*.5+x*.8)*np.exp(-t*(11 if o else 55))
def kick():
    t=t_(.35);f=48+120*np.exp(-t*38);return np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*8.5))
def boom(d=3.2):
    t=t_(d);f=34+46*np.exp(-t*6);return np.tanh(2.1*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.5))+.5*flt(nz(d),60,420)*np.exp(-t*7)+.25*flt(nz(d),1500,9000)*np.exp(-t*16)
def rev(x):return x[::-1]*np.linspace(0,1,len(x))**2
def riser(d):
    t=t_(d);u=t/d;x=nz(d);y=np.zeros_like(x);n=24
    for i in range(n):
        a,b=int(i*len(x)/n),int((i+1)*len(x)/n);y[a:b]=flt(x[max(0,a-2000):b],300+4200*(i/n)**2,900+11000*(i/n)**1.6)[-(b-a):]
    return y*u**2.2*.5+np.sin(2*np.pi*np.cumsum(110*2**(u*2.))/SR)*u**3*.10
def whoosh(d=.7):
    t=t_(d);u=t/d;return flt(nz(d),350,6500)*np.exp(-((u-.62)/.2)**2)*.5
# ---- tuned things, Hijaz on D
NOTE=dict(D=0,Eb=1,Fs=4,G=5,A=7,Bb=8,C=10,Cs=11);hz=lambda n,o=4:293.66*2**((NOTE[n]+12*(o-4))/12)
def pluck(f,d=1.6,br=.5,g=1.):   # oud: doubled gut strings, short bright pick
    out=0
    for det in(1.,1.0035):
        L=SR/(f*det);n=int(L);x=flt(nz(.05),None,5200*br+1500)[:n+2];buf=np.zeros(int(d*SR));buf[:len(x)]=x/np.abs(x).max();a=.4985*.996;fr=L-n
        from scipy.signal import lfilter
        den=np.zeros(n+3);den[0]=1;den[n]=-(1-fr)*a;den[n+1]=-a;den[n+2]=-fr*a;y=lfilter([1.],den,buf);out=out+y
    t=t_(d);y=out*np.exp(-t*2.4);y=flt(y,95,4300);y=y+.5*flt(y,170,260)+.35*flt(y,480,700);return y/np.abs(y).max()*g*.8
def reed(notes,air=.05,br=1.):   # mizmar / arghul like lead with slides and shakes: [(freq,dur,shake)]
    d=sum(n[1] for n in notes);t=t_(d);f=np.zeros(len(t));i=0;amp=np.zeros(len(t));pf=notes[0][0]*.94
    for fr,du,sh in notes:
        k=int(du*SR);u=np.arange(k)/SR;g=np.exp(-u*30);v=1+.0075*np.sin(2*np.pi*5.6*u)*np.clip((u-.16)*5,0,1)+(sh*.03*(np.sin(2*np.pi*13*u)>0) if sh else 0);f[i:i+k]=(fr+(pf-fr)*g)*v;amp[i:i+k]=np.minimum(1,u*45)*np.minimum(1,(du-u)*30)*(.82+.18*np.exp(-u*7));pf=fr;i+=k
    ph=2*np.pi*np.cumsum(f)/SR;x=sum(np.sin(h*ph)*(1/h**.75)*(1.4 if h in(3,4,5) else 1) for h in range(1,17));x=np.tanh(x*.7)+air*flt(nz(d),2000,9000)[:len(t)];x=flt(x,380,5200*br);x=x+.9*flt(x,1000,1500)+.6*flt(x,2500,3300);x*=amp;return x/np.abs(x).max()*.6
def ney(notes):
    d=sum(n[1] for n in notes);t=t_(d);f=np.zeros(len(t));amp=np.zeros(len(t));i=0;pf=notes[0][0]
    for fr,du in notes:
        k=min(int(du*SR),len(t)-i);u=np.arange(k)/SR;f[i:i+k]=(fr+(pf-fr)*np.exp(-u*9))*(1+.009*np.sin(2*np.pi*4.8*u)*np.clip((u-.3)*2,0,1));amp[i:i+k]=np.minimum(1,u*7)*np.minimum(1,(du-u)*7+.12);pf=fr;i+=k
    ph=2*np.pi*np.cumsum(f)/SR;x=np.sin(ph)+.32*np.sin(2*ph)+.12*np.sin(3*ph);return (x*.6+.28*flt(nz(d)[:len(t)],500,4200)*(.6+.4*np.sin(ph)))*amp*.42
def pad(fs,d,br=900):
    t=t_(d);o=np.zeros((len(t),2))
    for f in fs:
        for c in range(6):
            q=f*(1+(c-2.5)*.0024);ph=rng.random()*6.28;s=sum(np.sin(2*np.pi*q*h*t+ph*h)/h for h in range(1,8));a=c/5;o[:,0]+=s*(1-a);o[:,1]+=s*a
    o=flt(o,None,br);return o/np.abs(o).max()*np.minimum(1,np.minimum(t/1.4,(d-t)/.9))[:,None]*.5
# ==== intro: drone, ney, oud, slow frame drum
put('pad',pad([73.42,110,146.83],T1+.4),0,.62);put('pad',pad([146.83,155.56,220],4.5,1500),6,.35)
put('mel',ney([(hz('A',4),1.1),(hz('Bb',4),.45),(hz('A',4),.45),(hz('G',4),.5),(hz('Fs',4),1.3),(hz('G',4),.3),(hz('Fs',4),.3),(hz('Eb',4),.5),(hz('D',4),1.9)]),.35,.55,-.15)
for i,(n,o,b) in enumerate([('D',3,0),('A',3,1),('D',4,2),('Eb',4,3),('Fs',4,3.5),('Eb',4,4),('D',4,5),('C',4,6),('Bb',3,6.5),('A',3,7),('A',3,8),('Bb',3,8.5),('C',4,9),('D',4,9.5),('Eb',4,10),('Fs',4,10.5),('G',4,11),('A',4,11.5),('Fs',4,12),('G',4,12.5),('A',4,13),('Bb',4,13.5)]):put('mel',pluck(hz(n,o)),3+b*B,.34+.012*i,.25)
for k in range(5):put('dr',frame(),k*2.,.42+.05*k);put('dr',tek(.8,.5),k*2+1.5,.18,.3)
for k in range(6):put('dr',frame(),8.5+k*.25,.25+.07*k)
put('fx',riser(3.2),T1-3.2,.55);put('dr',boom(),0,.35)
# ==== the groove: maqsum  D T . T D . T .  with fills, over a four-on-the-floor kick and a two-note bass
def groove(a,b,full=True):
    n=int(round((b-a)/(B/2)))
    for i in range(n):
        t=a+i*B/2;s=i%8;bar=i//8;sw=rng.normal(0,.003);fill=(bar%4==3 and s>=4)
        if fill:
            for q in(0,.5):put('dr',tek(1+.08*q,.9),t+q*B/2+sw,.55+.08*(s-4),.15)
        elif s in(0,4):put('dr',doum(),t+sw,.80,-.1)
        elif s in(1,3,6):put('dr',tek(),t+sw,.62,.15)
        if s in(2,5,7) and not fill:
            put('dr',tek(1.12,.5),t+sw,.30,.35);put('dr',tek(1.2,.4),t+B/4+sw,.22,-.35)
        for q in range(2):put('dr',riq(0),t+q*B/4,.20 if q else .30,-.45)
        if s in(2,6):put('dr',riq(1),t,.26,.45)
        if i%2==0:put('dr',kick(),t,.78)
        if i%8==0:put('dr',frame(),t,.5)
        if full:
            f=73.42 if bar%4<2 else (77.78 if bar%4==2 else 65.41);u=t_(B/2*.92);ph=2*np.pi*f*u;x=np.tanh(1.8*(np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph)))*np.minimum(1,u*90)*np.exp(-u*3.2);put('bs',x,t,.40 if i%2 else .20)
R1=[('D',4,1,0),('Eb',4,.5,0),('Fs',4,.5,0),('G',4,.5,0),('Fs',4,.5,0),('Eb',4,.5,0),('D',4,.5,1)]
R2=[('A',4,1,1),('G',4,.5,0),('Fs',4,.5,0),('G',4,.5,0),('A',4,.5,0),('Bb',4,.5,0),('A',4,.5,1)]
R3=[('D',5,.75,0),('C',5,.25,0),('Bb',4,.5,0),('A',4,.5,0),('G',4,.5,0),('Fs',4,.5,0),('Eb',4,.5,0),('Fs',4,.5,1)]
R4=[('G',4,.5,0),('Fs',4,.5,0),('Eb',4,.5,0),('Fs',4,.5,0),('D',4,2,1)]
def riff(a,seq,g=.42,o=0):
    t=a
    for r in seq:
        put('mel',reed([(hz(n,k+o),d*B,s) for n,k,d,s in r]),t,g,.05);put('mel',reed([(hz(n,k+o)*1.004,d*B,s) for n,k,d,s in r],br=.8),t+.013,g*.5,-.5);t+=sum(x[2] for x in r)*B
def ouds(a,b,g=.3):
    P=['D','D','A','D','Eb','D','A','D'];O=[3,4,3,4,4,4,3,4]
    for i in range(int(round((b-a)/(B/4)))):
        if i%16 in(3,11,15):continue
        put('mel',pluck(hz(P[i%8],O[i%8]),.5,.8),a+i*B/4,g*(1 if i%4==0 else .62),.4)
groove(T1,T2);put('dr',boom(),T1,.95);ouds(T1,T2,.24);riff(T1+2,[R1,R2,R3,R4]);riff(T1+10,[R2,R3,R1,R4],.44)
put('pad',pad([146.83,220,293.66],T2-T1,1300),T1,.20);put('fx',riser(2),T2-2,.3)
# ==== the breath: drums stop, dusk, the call to prayer
put('dr',boom(4.5),T2,.8);put('pad',pad([73.42,110,146.83],T3-T2+.6,700),T2,.42);put('fx',riser(1.8),T3-1.8,.5)
pc=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-ss','0','-t','14','-i','site/adhan.json','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float)
e=np.convolve(np.abs(pc),np.ones(2400)/2400,'same');s0=int(np.argmax(e>.18*e.max()));s0=max(0,s0-2400);v=pc[s0:s0+int((T3-T2+1.2)*SR)];v=flt(v,170,7000);v=v/np.abs(v).max();v*=np.minimum(1,np.arange(len(v))/2400)*np.clip((len(v)-np.arange(len(v)))/(SR*1.3),0,1)
put('voc',v,T2+.35,.62);put('voc',v,T2+.35+.31,.17,-.7);put('voc',v,T2+.35+.52,.12,.7)
# ==== night: the same groove, higher and denser, then the last hit
groove(T3,T4);put('dr',boom(),T3,1.);ouds(T3,T4,.26);riff(T3,[R3,R2,R3],.44);riff(T3+6,[R4[:4]+[('D',4,1,1)]],.46);put('pad',pad([146.83,220,293.66,440],T4-T3,1700),T3,.24);put('fx',riser(1.5),T4-1.5,.4)
put('dr',boom(5.5),T4,1.1);put('dr',boom(4),T4+2.,.55);put('pad',pad([73.42,110,146.83,220],END-T4+.4,1000),T4,.55);put('mel',ney([(hz('A',4),.9),(hz('G',4),.35),(hz('Fs',4),.75),(hz('Eb',4),.5),(hz('D',4),2.2)]),T4+.3,.5,-.1)
for i,(n,o) in enumerate([('D',3),('A',3),('D',4),('Fs',4),('A',4),('D',5)]):put('mel',pluck(hz(n,o),3.),T4+2+i*.09,.32,.2)
# ==== the city: horns, bike, whooshes on the cuts
raw=open('site/sounds.json','rb').read();n=struct.unpack('<I',raw[:4])[0];hd=json.loads(raw[4:4+n]);pcm=np.frombuffer(raw[4+n:4+n+(len(raw)-4-n)//2*2],'<i2')/32768.
def smp(k,rate=1.,sr=24000):
    o,l,_=hd[k];x=pcm[o:o+l];m=int(l*SR/sr/rate);return np.interp(np.arange(m)*sr*rate/SR,np.arange(l),x)
def horn(k,d,rate=1.):
    x=smp(k,rate);r=int(np.ceil(d*SR/len(x)));y=np.tile(x,r)[:int(d*SR)];u=np.arange(len(y))/SR;return y*np.minimum(1,u*120)*np.minimum(1,(d-u)*60)
for t,k,ds,g,p in[(10.7,'h_car1',(.12,.2),.30,-.6),(11.6,'h_tuk',(.1,.1,.1),.26,.7),(15.1,'h_van',(.5,),.22,.5),(17.1,'h_car2',(.15,.15),.34,-.5),(17.7,'h_car3',(.4,),.32,.6),(18.6,'h_bus',(.6,),.24,-.3),(19.2,'h_car1',(.1,.1,.3),.32,.4),(23.8,'h_tuk',(.12,.2),.24,-.7),(26.3,'h_car3',(.2,.2),.2,.5),(34.2,'h_car2',(.14,.3),.28,.6),(35.0,'h_tuk',(.1,.1),.24,-.6),(38.0,'h_car1',(.25,),.26,.2)]:
    for d in ds:put('fx',horn(k,d,rng.uniform(.95,1.05)),t,g*.8,p);t+=d+.09
def engine(d,f0,f1):   # single cylinder: a train of thumps through a pipe
    t=t_(d);u=t/d;f=f0+(f1-f0)*u**.7;ph=np.cumsum(f)/SR;q=ph%1;x=np.exp(-q*9)*np.sin(2*np.pi*q*3.)+.35*flt(nz(d),200,2600)*np.exp(-q*7);return np.tanh(flt(x,55,3200)*1.6)*.6
put('fx',engine(1.5,14,20)*np.minimum(1,t_(1.5)*6),8.5,.55);put('fx',engine(.55,22,95),9.45,.75);put('fx',engine(2.2,55,88)*np.linspace(1,.3,int(2.2*SR)),10,.32);put('fx',engine(1.5,60,96),14,.30);put('fx',engine(1.5,70,105)*np.linspace(.4,1,int(1.5*SR)),18.5,.3);put('fx',engine(2.,58,92),33.5,.28)
for c in CUTS[1:]:put('fx',whoosh(.55),c-.34,.20 if c<T1 or T2<=c<T3 else .13,rng.uniform(-.5,.5))
w=flt(nz(T1+1),60,500)*(.5+.5*np.sin(2*np.pi*.17*t_(T1+1)));put('fx',w*np.minimum(1,(T1+1-t_(T1+1))*1.),0,.05)
# ---- room, glue, master
def ir(d,br,seed):
    r=np.random.default_rng(seed);t=t_(d);x=r.standard_normal((len(t),2))*np.exp(-t*6.9/d)[:,None];x=flt(x,180,br);return x/np.sqrt((x**2).sum(0))
def wet(x,d,br,g,seed=1):h=ir(d,br,seed);return np.stack([fftconvolve(x[:,c],h[:,c])[:len(x)] for c in(0,1)],1)*g
mel=bus['mel']+wet(bus['mel'],2.6,5200,.42);voc=bus['voc']*.8+wet(bus['voc'],3.8,4200,.7,2);dr=bus['dr']+wet(bus['dr'],1.1,6000,.16,3);fx=bus['fx']+wet(bus['fx'],1.6,5200,.22,4);pd=bus['pad']+wet(bus['pad'],3,3000,.3,5)
duck=np.ones(len(mel))
for a,b in((T1,T2),(T3,T4)):
    for i in range(int(round((b-a)/B))):k=int((a+i*B)*SR);u=np.arange(int(.3*SR))/SR;duck[k:k+len(u)]=np.minimum(duck[k:k+len(u)],1-.45*np.exp(-u*11))
mix=dr*.80+bus['bs']*duck[:,None]*.95+mel*(.55+.45*duck[:,None])*.62+pd*duck[:,None]*.55+voc*.85+fx*.7
mix=mix[:N];mix=flt(mix,28);mix=mix/np.percentile(np.abs(mix),99.9)*.9;mix=np.tanh(mix*1.15)*.92
f=np.ones(N);k=int(.8*SR);f[-k:]=np.linspace(1,0,k);mix*=f[:,None]
from scipy.io import wavfile
wavfile.write(sys.argv[1],SR,(np.clip(mix,-1,1)*32767).astype(np.int16));print('ok',len(mix)/SR)
