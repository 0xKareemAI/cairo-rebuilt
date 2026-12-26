# the second film's sound: no music. The call to prayer, the city, the engine and the horns. python3 sound2.py times.json out.wav
import sys
src=open('score.py').read();exec(src.split('# ---- tuned things')[0].replace("if len(sys.argv)>2","if False"))
Tm=json.load(open(sys.argv[1]));AT={k:(a,b) for k,a,b in Tm};END=Tm[-1][2];N=int(END*SR);bus={k:np.zeros((N+SR*6,2)) for k in('bed','eng','fx','voc','horn')}
raw=open('site/sounds.json','rb').read();n=struct.unpack('<I',raw[:4])[0];hd=json.loads(raw[4:4+n]);pcm=np.frombuffer(raw[4+n:4+n+(len(raw)-4-n)//2*2],'<i2')/32768.
exec('\n'.join(l for l in src.split('\n') if l.startswith('def horn') or (l.startswith((' ','\t')) and 0)) or '0') if 0 else None
i0=src.index('def horn');j0=src.index('\n',src.index('return',i0));exec(src[src.rfind('\n',0,src.index('raw=open'))+1:src.index('raw=open')]);
seg=src[src.index('raw=open'):j0+1];exec(seg)
def load(f,ss,d):return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-ss',str(ss),'-t',str(d),'-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
def env(x,a,b):
    e=np.ones(len(x));k=int(a*SR);e[:k]=np.sin(np.linspace(0,np.pi/2,k));k=int(b*SR);e[-k:]*=np.cos(np.linspace(0,np.pi/2,k));return x*e[:,None]
R_='refs/sound/'
def shelf(x,pts):   # level by frequency, no phase smear
    X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(len(x),1/SR);g_=10**(np.interp(np.log2(np.maximum(f,20)),[np.log2(p) for p,_ in pts],[d for _,d in pts])/20);return np.fft.irfft(X*g_[:,None],len(x),axis=0)
def bed(id,f,ss,g,pre=.3,post=.3,cut=None):
    a,b=AT[id];a=max(0,a-pre+.15);d=b-a+post
    x=load(R_+f,ss,d);x=shelf(x,[(900,0),(1500,-8),(2200,-12),(6000,-14),(16000,-16)]);x=flt(x,None,cut) if cut else x;put('bed',env(x,min(.6,pre+.2),min(.6,post+.2)),a,g)
g=lambda db:10**(db/20)
bed('01a_fly','09_pyramids_10am.mp3',2,g(7));bed('01b_mount','01_downtown_5pm.mp3',3,g(1),1.4)
bed('02_alley','07_west_bank_side_streets_11am.mp3',4,g(5));bed('03_azhar','10_flying_170m_up_4pm.mp3',3,g(9));bed('04_khan','03_khan_el_khalili_7pm.mp3',5,g(2))
bed('05_corn','06_nile_quay_530pm.mp3',6,g(5));bed('06_tower','10_flying_170m_up_4pm.mp3',10,g(9));bed('07_oct','02_downtown_riding_630pm_no_engine.mp3',4,g(1));bed('08_ramses','01_downtown_5pm.mp3',16,g(3))
bed('09_citadel','10_flying_170m_up_4pm.mp3',16,g(9));bed('10_night','08_west_bank_night_9pm.mp3',5,g(4));bed('11_giza','09_pyramids_10am.mp3',12,g(6));bed('12_sphinx','09_pyramids_10am.mp3',18,g(7))
bed('13a_out','02_downtown_riding_630pm_no_engine.mp3',15,g(2),.3,1.);bed('13b_map','10_flying_170m_up_4pm.mp3',18,g(8),.8,.0)
# ---- the call: over the pyramids, low under the ride, back for the monuments and the end
def call(t,ss,d,G,a,b,eq=1):
    x=load('site/adhan.json',ss,d);x=flt(x,120);x=shelf(x,[(1000,0),(1500,-5),(4000,-7),(9000,-9)]);x=env(x,a,b);r=np.zeros((int(2.6*SR),2));k=t_(2.6);r[:,0]=nz(2.6)*np.exp(-k*2.4);r[:,1]=nz(2.6)*np.exp(-k*2.4);r=flt(r,300,3800);w=np.stack([fftconvolve(x[:,c],r[:,c]) for c in(0,1)],1);w*=.5*np.sqrt((x**2).mean()/(w**2).mean());y=np.zeros_like(w);y[:len(x)]=x;put('voc',y+w,t,G)
x=flt(load('site/adhan.json',0,150).mean(1),300,3000);q=int(.1*SR);e_=np.sqrt(np.convolve(x*x,np.ones(q)/q,'same')[::q]+1e-9);e_=np.convolve(e_,np.ones(4)/4,'same')
def phrase(near):   # the start of a phrase: the loudest rise after a pause, near a time
    i=int(near*10);w=[(e_[k+8:k+18].mean()/e_[k-6:k+2].mean(),k) for k in range(max(7,i-60),i+60)];return max(w)[1]/10
call(.3,float(sys.argv[3]) if len(sys.argv)>3 else 0,AT['01b_mount'][0]+3.,g(3),.8,4.)
for id,ss in(('03_azhar',34),('09_citadel',66)):a,b=AT[id];call(a-.5,phrase(ss)-.1,b-a+1.2,g(2),.5,.8)
a,b=AT['13a_out'];print('phrases',phrase(34),phrase(66),phrase(96));call(a+2.6,phrase(96)-.2,END-a-2.6-.2,g(3),1.6,1.8)
# ---- the engine: one cylinder, five gears, following the filmed speed
RID=json.load(open('/tmp/film2/speed.json')) if __import__('os').path.exists('/tmp/film2/speed.json') else {}
GE=[0,5.5,11,17,23.5,29.5]
def engine(t0,d,v,G,a=.12,b=.12,idle0=None):
    m=int(d*SR);tt=np.arange(m)/SR;vv=np.interp(tt,np.linspace(0,d,len(v)),v);gear=np.ones(m,int);cg=1;last=-9;gg=np.zeros(m);cut=np.ones(m)
    for i in range(0,m,240):
        if vv[i]>GE[min(cg,5)]*.93 and cg<5 and tt[i]-last>.55:cg+=1;last=tt[i]
        gg[i:i+240]=cg;cut[i:i+240]=.35 if tt[i]-last<.10 and last>0 else 1
    top=np.array(GE)[gg.astype(int)];rpm=np.clip(1250+4300*vv/np.maximum(top,1),1250,5400)*(1+.012*np.sin(tt*9.1)+.02*np.sin(tt*2.3));k=int(.05*SR);rpm=np.convolve(np.pad(rpm,(k,k),'edge'),np.ones(k)/k,'same')[k:-k]
    ph=np.cumsum(rpm/120/SR);fr=ph%1;cy=ph.astype(int);jit=(.86+.28*rng.random(cy.max()+3))[cy];load_=np.clip(.45+.55*vv/12,0,1)*cut
    x=np.exp(-fr*7.5)*np.sin(2*np.pi*(fr*3.1+.12*np.sin(2*np.pi*fr)))*jit+.5*np.exp(-fr*16)*rng.standard_normal(m)*jit+.25*np.sin(2*np.pi*ph*2)+.16*np.sin(2*np.pi*ph*4+1)
    y=flt(x,60,650)*1.25+flt(x,650,1700)*.38*load_;y=np.tanh(y*2.2)*(.45+.55*load_)
    e=np.ones(m);k=int(a*SR);e[:k]=np.linspace(0,1,k)**.7;k=int(b*SR);e[-k:]*=np.linspace(1,0,k);put('eng',y*e,t0,G,0)
    w=flt(nz(d),250,2600)[:m]*np.clip(vv/22,0,1)**1.6*e;put('eng',np.stack([w,np.roll(w,700)],1),t0,.16)
rides=[k for k,_,_ in Tm if k[:3] in('02_','04_','05_','07_','08_','10_','11_','13a')]
V0={'02_alley':11,'04_khan':9,'05_corn':19,'07_oct':24,'08_ramses':15,'10_night':16,'11_giza':19,'13a_out':15}
for k in rides:
    a,b=AT[k];d=b-a+.25;v=V0[k];prof=v*(.80+.25*np.linspace(0,1,40)+.05*np.sin(np.linspace(0,9,40)))
    engine(a-.12,d,prof,.20 if k!='13a_out' else .20,b=.25 if k!='13a_out' else 4.2)
# getting on: steps, a hand on the bar, the stand, the kick-start
a,b=AT['01b_mount']
def thud(f,dd,q,G,t,p=0):u=t_(dd);put('fx',(np.sin(2*np.pi*f*u*(1-.3*u/dd))*np.exp(-u*30)+.7*flt(nz(dd),200,q)*np.exp(-u*55)),t,G,p)
for k in range(5):thud(95,.18,2600,.16+.03*k,a+1.15+k*.6*.98,.5-.12*k)
thud(420,.2,5200,.10,a+t0m if (t0m:=3.75) else 0);thud(160,.3,1800,.22,a+5.5);thud(700,.12,7000,.10,a+5.75);thud(120,.22,2400,.12,a+6.2)
for k,dt in enumerate((6.55,)):u=t_(.42);put('fx',flt(nz(.42),180,2400)*np.minimum(1,u*20)*np.exp(-u*7)*.8+.4*np.sin(2*np.pi*np.cumsum(40+90*u/.42)/SR)*np.exp(-u*5),a+dt,.45)
idle=np.concatenate([np.array([5,2,.5]),np.zeros(8),np.array([4,7,3,1]),np.array([0,1,3,6,9,11,13,14.4,15,15])]);engine(a+6.85,b-a-6.85+.2,idle,.22,.02,.3)
# ---- horns everywhere, passing left and right
HN={'h_car1':(392,494),'h_car2':(349,440),'h_car3':(415,523),'h_van':(311,392),'h_bus':(233,294,349),'h_tuk':(523,)}
def honk(k,d):   # a real car horn is two mellow notes about a third apart, not a buzz
    t=t_(d+.12);x=0
    for q,f in enumerate(HN[k]):
        f=f*rng.uniform(.985,1.015);w=1-.012*np.exp(-t*30);ph=2*np.pi*np.cumsum(f*w)/SR+q
        x=x+sum(np.sin(h*ph)*a for h,a in((1,1.),(2,.62),(3,.42),(4,.20),(5,.10)))
    x=np.tanh(x*.42);x=flt(x,180,1900);e=np.minimum(1,t*70)*np.clip((d+.06-t)*18,0,1);return x*e
def hp(t,k,d,G,p0,p1,rate=1.):
    x=honk(k,d);m=len(x);far=np.clip(1-G/.26,0,1);x=flt(x,None,2000-1000*far);u=np.linspace(0,1,m);p=(p0+(p1-p0)*u+1)*np.pi/4;y=np.stack([x*np.cos(p),x*np.sin(p)],1)
    kk=t_(.7);rv=np.stack([nz(.7),nz(.7)],1)*np.exp(-kk*8)[:,None];rv=flt(rv,250,1800);w=np.stack([fftconvolve(y[:,c],rv[:,c]) for c in(0,1)],1);w*=(.22+.35*far)*np.sqrt((y**2).mean()/((w**2).mean()+1e-12));z=np.zeros_like(w);z[:m]=y;put('horn',z+w,t,G*1.5)
ks=[k for k in(hd if isinstance(hd,dict) else {}) if 'horn' in k] 
KEYS=[k for k in hd if k.startswith('h_')]
den={'01b_mount':1.0,'02_alley':1.2,'04_khan':.5,'05_corn':1.5,'07_oct':1.8,'08_ramses':3.0,'10_night':2.6,'13a_out':1.4}
for id,r in den.items():
    a,b=AT[id];t=a+.3+rng.random()*.5
    while t<b-.4:
        far=rng.random()<.35 or id=='01b_mount' and t<a+8;G=(.10 if far else .24)*(.8+.5*rng.random());s=rng.choice([-1,1])
        for d in([.13,.18] if rng.random()<.5 else [.28+.25*rng.random()] if rng.random()<.7 else [.12,.30]):hp(t,KEYS[rng.integers(len(KEYS))],d,G,s*.3,s*.95,rng.uniform(.93,1.06));t+=d+.07
        t+=rng.exponential(1/r)
    if id not in('01b_mount','04_khan','02_alley'):
        t=a+.4
        while t<b-.5:s=rng.choice([-1,1]);w=whoosh(.55);u=np.linspace(-1,1,len(w));p=(s*(.2+.8*(u>0)*u)+1)*np.pi/4;put('fx',np.stack([w*np.cos(p),w*np.sin(p)],1),t,.20);t+=.45+rng.exponential(.5)
# ---- the air of the flights and the rush through every change of place
def rush(a,d,G,pk=.6,lo=120,hi=2400):
    G=G*.5
    u=t_(d)/d;e=np.exp(-((u-pk)/.20)**2);put('fx',np.stack([flt(nz(d),lo,hi)*e,flt(nz(d),lo,hi)*e],1),a,G)
a,b=AT['01a_fly'];rush(a+4.6,3.6,.42,.5,60,1100);rush(b-3.0,3.4,.8,.72,90,2600);put('fx',boom(2.4),b-.45,.30)
for i,(k,a,b) in enumerate(Tm):
    if i>1 and k!='13b_map':rush(a-.45,1.1,.55,.55);put('fx',boom(1.1),a+.05,.16)
a,b=AT['13a_out'];rush(a+2.1,1.6,.5,.45);rush(a+3.6,7.5,.42,.42,60,900)
duck=np.ones(N+SR*6)
for k in rides+['01b_mount']:
    a,b=AT[k];i,j=int(a*SR),int(min(b,END)*SR);
    if k=='13a_out':j=int((a+3)*SR)
    if k=='01b_mount':i=int((a+3)*SR)
    duck[i:j]=.42
k=int(.5*SR);duck=np.convolve(duck,np.ones(k)/k,'same');bus['voc']*=duck[:,None]
mixd=bus['bed']+bus['eng']+bus['fx']+bus['voc']*1.15+bus['horn'];mixd=mixd[:N];e=np.ones(N);k=int(1.6*SR);e[-k:]=np.linspace(1,0,k)**1.5;k=int(.25*SR);e[:k]=np.linspace(0,1,k);mixd*=e[:,None];mixd=flt(mixd,32)
def lvl(v):return 20*np.log10(np.sqrt((v**2).mean())+1e-9)
for q in bus:print(q,round(lvl(bus[q][:N]),1))
import wave
pk=np.abs(mixd).max();x=np.tanh(mixd/pk*2.4)/np.tanh(2.4)*.89;w=wave.open('/tmp/s2raw.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/s2raw.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=11:linear=false,aresample=48000',sys.argv[2]],check=True)
