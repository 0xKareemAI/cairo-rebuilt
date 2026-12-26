# Builds every sound the site plays (except the call to prayer) and packs them into site/sounds.json.
# Everything is computed here from scratch, apart from: the crowd murmur (layers of openly licensed Arabic speech clips)
# and the dogs and rooster (openly licensed field clips). Credits: refs/sound.md.
import numpy as np,subprocess,json,struct,sys,os,glob,wave
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
R=np.random.default_rng(7);SR=32000;TAU=2*np.pi
SRC=os.environ.get('SND_SRC','/tmp/snd_src')
def band(x,lo,hi,o=2,sr=SR):
    if lo and hi:s=butter(o,[lo,hi],'band',fs=sr,output='sos')
    elif lo:s=butter(o,lo,'high',fs=sr,output='sos')
    else:s=butter(o,hi,'low',fs=sr,output='sos')
    return sosfilt(s,x,axis=-1)
def cband(x,lo,hi,o=2):  # filter a loop so that its end still meets its start
    n=x.shape[-1];return band(np.concatenate([x,x,],-1),lo,hi,o)[...,n:]
def T(s):return np.arange(int(s*SR))/SR
def rms(x):return float(np.sqrt(np.mean(x**2)))
def modes(f,a,d,s,bend=0):  # struck metal, glass or wood: a sum of dying partials
    t=T(s);y=np.zeros_like(t)
    for F,A,D in zip(f,a,d):
        if F<SR*.47:y+=A*np.sin(TAU*F*t*(1+bend*np.exp(-t*60))+R.uniform(0,6))*np.exp(-t/D)
    y[:16]*=np.linspace(0,1,16);return y
def add(y,x,at,g=1,wrap=False):
    i=int(at*SR);n=len(y)
    if wrap:np.add.at(y,(i+np.arange(len(x)))%n,x*g)
    else:
        m=min(len(x),n-i)
        if m>0:y[i:i+m]+=x[:m]*g
def click(s,lo,hi):x=band(R.standard_normal(int(s*SR)),lo,hi);return x*np.exp(-T(s)/(s*.22))
OUT={}
def one(name,y,peak=.7):
    y=np.asarray(y,float);y=y-y.mean(-1,keepdims=True);n=int(.004*SR);y[...,:n]*=np.linspace(0,1,n);m=int(.03*SR);y[...,-m:]*=np.linspace(1,0,m);OUT[name]=dict(y=y/np.abs(y).max()*peak,loop=0)
def loop(name,y,level=.1):
    y=np.asarray(y,float);y=y-y.mean(-1,keepdims=True);y=y/rms(y)*level;y=np.tanh(y*1.1)/1.1 if np.abs(y).max()>.9 else y;OUT[name]=dict(y=y,loop=y.shape[-1]/SR)
# ---- engines: one loop of cylinder beats each; the site plays it slower or faster with the car's speed
def engine(beats,fire,res,clat,buzz=0,even=.12):
    cy=int(SR/fire);n=beats*cy;y=np.zeros(n);L=int(.10*SR);t=np.arange(L)/SR
    for k in range(beats):
        am=1+R.uniform(-even,even)+(.18 if k%4==0 else 0);p=np.zeros(L)
        for F,A,D in res:p+=A*np.sin(TAU*F*t+R.uniform(-.15,.15))*np.exp(-t*D)
        p+=clat*band(R.standard_normal(L),900,3800)*np.exp(-t*170)+.10*band(R.standard_normal(L),120,900)*np.exp(-t*60)
        if buzz:p+=buzz*np.sign(np.sin(TAU*fire*3*t))*np.exp(-t*90)
        i=(k*cy+int(R.uniform(-.03,.03)*cy))%n;np.add.at(y,(i+np.arange(L))%n,p*am)
    return y
E_CAR=engine(72,60,[(62,.30,34),(124,.62,44),(215,.80,55),(390,.70,75),(640,.50,95),(1080,.30,120),(1900,.14,160)],.34)
E_VAN=engine(56,46,[(48,.35,28),(92,.70,36),(165,.80,48),(330,.70,70),(560,.55,90),(1250,.35,130),(2300,.22,170)],.80)
E_TUK=engine(60,50,[(105,.45,42),(240,.7,60),(520,.75,85),(1150,.55,130),(2100,.3,170)],.65,.12,.2)
loop('e_car',E_CAR);loop('e_van',E_VAN);loop('e_tuk',E_TUK)
def pink(n):
    f=np.fft.rfft(R.standard_normal(n));k=np.arange(len(f));k[0]=1;return np.fft.irfft(f/np.sqrt(k),n)
def tyre(n):return cband(pink(n),250,2600)*1.
ty=tyre(int(3*SR));loop('tyre',ty*(1+.12*np.sin(TAU*np.arange(len(ty))/len(ty)*7)))
# ---- horns: steady tones, all partials on a 1.25 Hz grid so the loop closes exactly
def horn(fs,peaks,tilt=.55,rough=.0,s=.8):
    t=T(s);y=np.zeros_like(t);q=1/s
    for f,g in fs:
        f=round(f/q)*q
        for k in range(1,int(11000/f)+1):
            F=f*k;e=sum(A*np.exp(-(np.log2(F/P)/W)**2) for P,A,W in peaks)+.10*k**-tilt;y+=g*e*np.sin(TAU*F*t+R.uniform(0,6))
    if rough:y*=1+rough*np.sin(TAU*round(37/q)*q*t)
    return y
H=dict(h_car1=horn([(420,1),(500,.95)],[(520,.45,.5),(2100,1,.55),(3300,.7,.4)],rough=.06),   # everyday two-tone pair
 h_car2=horn([(345,1),(430,.9)],[(440,.6,.5),(1700,1,.6),(2900,.5,.4)],rough=.05),               # lower, newer car
 h_car3=horn([(478,1)],[(520,.5,.5),(2500,1,.5),(3700,.65,.35)],rough=.12),                      # one thin disc horn, old saloon
 h_van=horn([(392,1),(494,.9),(587,.8)],[(700,.5,.6),(2300,1,.6),(3900,.7,.4)],rough=.05),       # fitted chrome trumpets
 h_bus=horn([(185,1),(233,.95),(277,.7)],[(260,.8,.7),(800,1,.7),(1700,.7,.6)],rough=.10),       # air horn
 h_tuk=horn([(545,1)],[(560,.4,.4),(2700,.9,.4),(4300,.8,.4)],rough=.22))                        # small buzzer
for k,v in H.items():loop(k,v,.16)
# ---- bells, metal, glass, wood
def bell(f0,s=.9,d=.5):return modes(f0*np.array([1,1.52,2.31,2.98,3.71,4.6]),[1,.45,.6,.3,.25,.15],d*np.array([1,.8,.6,.45,.3,.2]),s)
y=np.zeros(int(1.9*SR))
for g in(0,.78):  # the bread boy's bicycle: two turns of a thumb bell
    for k in range(9):add(y,bell(2140*R.uniform(.998,1.002),.7,.28)+.25*click(.7,3000,9000),g+k*.052+R.uniform(0,.006),.5+.5*np.exp(-k*.12))
one('bell',y)
def cyl(b):return modes(np.array([418,452,937,1510,1580,2240,3120,4180,5330])*b,[.8,.6,1,.8,.6,.55,.4,.3,.2],[.55,.5,.42,.30,.28,.2,.13,.09,.06],1.1)+np.pad(click(.02,1500,9000)*1.6,(0,int(1.1*SR)-int(.02*SR)))
def gas(pat,b):
    y=np.zeros(int(3.2*SR))
    for at,g in pat:add(y,cyl(b*R.uniform(.997,1.003))*g,at+R.uniform(0,.012))
    return y
one('gas1',gas([(0,1),(.17,.7),(.42,1),(.86,1),(1.03,.7),(1.28,1),(1.72,1),(1.89,.7),(2.14,.9)],1));one('gas2',gas([(0,1),(.25,.8),(.5,1),(.62,.6),(1.1,1),(1.35,.8),(1.6,1),(1.72,.6)],1.13))
def saj():return modes(np.array([2870,2910,4260,5730,5790,7620,9850,11900]),[1,.9,.8,.7,.6,.5,.35,.25],[.34,.32,.26,.2,.2,.14,.09,.06],.8)+np.pad(click(.012,4000,14000),(0,int(.8*SR)-int(.012*SR)))
y=np.zeros(int(3.3*SR))  # the liquorice-juice seller's brass saucers: a skipping rhythm in one hand
for b in range(4):
    for at,g in((0,1),(.19,.55),(.29,.8),(.48,.6)):add(y,saj()*g*R.uniform(.85,1),b*.66+at+R.uniform(0,.008))
one('cym',y,.6)
def pan(f):return modes(f*np.array([1,1.41,1.93,2.7,3.6,4.9,6.3]),[1,.8,.8,.6,.5,.4,.3],[.09,.08,.07,.05,.04,.03,.02],.3)+np.pad(click(.01,2000,12000),(0,int(.3*SR)-int(.01*SR)))
y=np.zeros(int(2.7*SR))  # koshary: ladle against the bowls and pots
for b in range(5):
    for at,g,f in((0,1,1180),(.09,.5,1690),(.18,.7,1180),(.27,.45,2050),(.345,.6,1690)):add(y,pan(f*R.uniform(.985,1.015))*g*R.uniform(.7,1),b*.47+at+R.uniform(0,.012))
one('kosh',y,.6)
y=np.zeros(int(3.6*SR))  # hammering a copper tray in the metalworkers' street
for k in range(13):add(y,modes(np.array([610,1130,1790,2560,3480,4700,6100])*R.uniform(.985,1.015),[.7,1,.9,.7,.5,.4,.2],[.16,.14,.12,.08,.06,.04,.03],.5)+np.pad(click(.008,1500,12000)*1.2,(0,int(.5*SR)-int(.008*SR))),k*.265+R.uniform(0,.03),R.uniform(.55,1))
one('hammer',y,.6)
for i,f in enumerate((2480,3120,2790)):  # tea glasses and saucers
    y=np.zeros(int(.6*SR));add(y,modes(f*np.array([1,1.87,2.71,3.42]),[1,.6,.45,.2],[.14,.09,.06,.03],.5),0)
    add(y,modes(f*np.array([1.004,1.883,2.73]),[.7,.4,.3],[.12,.08,.05],.45)+np.pad(click(.004,3000,14000)*.8,(0,int(.45*SR)-int(.004*SR))),0)
    if i:add(y,modes(f*np.array([.63,1.31,2.2]),[.8,.6,.3],[.05,.04,.03],.3),.07+.05*i,.6)
    one('clink%d'%(i+1),y,.5)
def wood(f,s=.2):return modes(f*np.array([1,1.67,2.4,3.3]),[1,.6,.4,.25],[.022,.016,.010,.007],s)+np.pad(click(.006,1500,9000)*.7,(0,int(s*SR)-int(.006*SR)))
def dice():
    y=np.zeros(int(1.5*SR))
    for d in(0,.02):
        t,g,v=d,.9,.13
        while v>.016:add(y,wood(R.uniform(1500,2300)),t,g*R.uniform(.6,1));t+=v*R.uniform(.7,1.1);v*=.76;g*=.84
    for at in(.92,1.02):add(y,wood(640),at+R.uniform(0,.05),1.3)
    return y
one('dice1',dice(),.55);one('dice2',dice(),.55)
y=np.zeros(int(2.2*SR));t=.0  # water pipe: a run of bubbles
while t<1.8:
    s=R.uniform(.03,.07);n=T(s);f=R.uniform(130,300);add(y,np.sin(TAU*(f*n+f*3.0*n*n))*np.exp(-n/(s*.35))*np.minimum(1,n*400),t,R.uniform(.4,1)*np.sin(np.pi*min(1,t/1.9+.08)));t+=R.uniform(.022,.055)
one('shisha',band(y,90,1400)+.08*band(R.standard_normal(len(y)),900,3000)*np.sin(np.pi*np.linspace(0,1,len(y)))*rms(y),.5)
y=np.zeros(int(4*SR))  # scrap cart: iron-shod wheels over patches, loose load
y+=band(pink(len(y)),90,900)*(.5+.5*np.sin(TAU*1.1*T(4))**2)*.9/2
for k in range(34):add(y,wood(R.uniform(260,520),.25)*R.uniform(.2,1),R.uniform(0,3.7))
for k in range(20):add(y,pan(R.uniform(900,2400))*R.uniform(.05,.35),R.uniform(0,3.6))
one('cart',y*np.minimum(1,np.minimum(T(4)*2,(4-T(4))*2)),.5)
def hoof(f):return modes(f*np.array([1,1.58,2.3]),[1,.7,.4],[.03,.02,.012],.2)+np.pad(click(.012,700,4500)*.9,(0,int(.2*SR)-int(.012*SR)))
def jing(f):return modes(f*np.array([1,1.5,2.2,2.9]),[1,.6,.4,.2],[.12,.09,.06,.04],.35)
y=np.zeros(int(3.4*SR))  # carriage horse at a walk, small harness bells
for k in range(13):add(y,hoof(R.choice([720,790,860])),k*.25+R.uniform(0,.02),R.uniform(.6,1)*(1 if k%2 else .75));add(y,jing(R.uniform(3300,4700)),k*.25+.05+R.uniform(0,.05),.16)
one('hoof',y,.55)
def cow(f):return modes(f*np.array([1,1.50,2.6,3.9,5.2]),[1,.9,.5,.3,.15],[.22,.18,.1,.06,.04],.6)
y=np.zeros(int(4*SR))  # camel: soft pads on sand and a dull iron neck bell
for k in range(7):add(y,band(R.standard_normal(int(.18*SR)),60,420)*np.hanning(int(.18*SR)),k*.55,.9);add(y,cow(560*R.uniform(.99,1.01)),k*.55+.16+R.uniform(0,.05),R.uniform(.12,.4))
one('camel',y,.5)
t=T(.95);y=(np.sin(TAU*2850*t+9*np.sin(TAU*38*t))+.35*np.sin(TAU*5700*t+15*np.sin(TAU*38*t))+.25*band(R.standard_normal(len(t)),2000,6000))*np.minimum(1,np.minimum(t*60,(.95-t)*25));y[int(.22*SR):int(.30*SR)]*=.03;one('whistle',y,.45)  # traffic policeman
y=np.zeros(int(2.4*SR));t=0;k=0  # steel shop shutter
while t<2.05:add(y,pan(R.uniform(420,700))+.5*np.pad(click(.03,300,5000),(0,int(.3*SR)-int(.03*SR))),t,R.uniform(.5,1)*(.5+.5*t/2));t+=.055-.018*np.sin(np.pi*t/2.1)
add(y,modes([140,310,520,900],[1,.8,.6,.4],[.09,.07,.05,.04],.3),2.08,2.5);one('shutter',y,.5)
# ---- birds, insects, water
def chirp(pts,s,h2=.25):
    n=T(s);f=np.interp(n/s,[p[0] for p in pts],[p[1] for p in pts]);a=np.interp(n/s,[p[0] for p in pts],[p[2] for p in pts]);ph=TAU*np.cumsum(f)/SR;return a*(np.sin(ph)+h2*np.sin(2*ph)+.08*np.sin(3*ph))
for i in range(3):  # house sparrows
    y=np.zeros(int(1.5*SR));t=.02
    while t<1.25:
        f=R.uniform(3300,4300);s=R.uniform(.06,.12);add(y,chirp([(0,f*.8,0),(.15,f*1.25,1),(.45,f*.92,.8),(.7,f*1.12,.7),(1,f*.8,0)],s),t,R.uniform(.4,1));t+=s+R.uniform(.09,.32)
    one('spar%d'%(i+1),y,.45)
y=np.zeros(int(2.3*SR))  # laughing dove: five or six soft notes, the middle ones higher
for at,f,s,g in((0,560,.16,.6),(.26,600,.15,.7),(.48,690,.17,1),(.72,680,.17,1),(.98,600,.2,.8),(1.28,560,.26,.6)):add(y,chirp([(0,f*.94,0),(.25,f*1.04,1),(.7,f,.8),(1,f*.95,0)],s,.06),at,g)
one('dove',y+.02*band(R.standard_normal(len(y)),300,900)*np.abs(y),.45)
y=np.zeros(int(1.5*SR))  # common bulbul: a short rounded whistle phrase
for at,f0,f1,f2,s in((0,1700,2300,1900,.13),(.18,2300,2650,1750,.16),(.40,1650,2150,2500,.15),(.60,2500,2100,1600,.22)):add(y,chirp([(0,f0,0),(.2,f1*.98,1),(.6,f1,1),(1,f2,0)],s,.1),at,R.uniform(.7,1))
one('bulbul',y,.4)
y=np.zeros(int(2.0*SR))  # hooded crow
for c in range(3):
    n=T(.34);f=np.interp(n,[0,.06,.2,.34],[470,560,540,430])*(1+.03*np.sin(TAU*67*n));p=np.cumsum(f)/SR;s=sum(np.sin(TAU*k*p+k*k)*np.exp(-((k*540-1500)/900)**2) for k in range(1,9));s=s*(1+.55*np.sin(TAU*67*n))+.35*band(R.standard_normal(len(n)),900,3200);add(y,s*np.interp(n,[0,.03,.22,.34],[0,1,.8,0]),c*.56,1-.12*c)
one('crow',band(y,500,5200),.4)
P=2.;y=np.zeros(int(P*SR))  # crickets
for c,(f,rt,g) in enumerate(((4300,2.5,1),(4680,2,.7),(3950,3,.5))):
    for k in range(int(P*rt)):
        for j in range(3):
            n=T(.014);add(y,np.sin(TAU*f*n)*np.hanning(len(n)),(k/rt+c*.13+j*.022)%P,g,True)
loop('cricket',y,.07)
n=int(9*SR);y=np.zeros(n)  # river edge: slow slap and gurgle against stone
env=.35+.65*np.clip(np.sin(TAU*np.arange(n)/n*5)+.5*np.sin(TAU*np.arange(n)/n*7+1),0,2)**2/2;y+=cband(pink(n),180,1300)*env*.8
for k in range(120):
    s=R.uniform(.03,.08);m=T(s);f=R.uniform(300,900);at=R.uniform(0,9);add(y,np.sin(TAU*(f*m+f*2*m*m))*np.exp(-m/(s*.3))*np.minimum(1,m*500),at,.04*env[int(at*SR)%n]*R.uniform(.3,1.2),True)
loop('water',y,.08)
# ---- recorded: dogs, rooster (field clips), voices for the crowd
def clip(p,sr=SR):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def trim(x,db=-34):
    e=np.sqrt(np.convolve(x**2,np.ones(400)/400,'same'));i=np.where(e>e.max()*10**(db/20))[0];return x[max(0,i[0]-300):i[-1]+900]
for k,f in json.load(open(os.path.dirname(os.path.abspath(__file__))+'/sound_clips.json')).items():
    x=clip(f'{SRC}/{f[0]}')[int(f[1]*SR):int(f[2]*SR)];one(k,band(trim(x),120,None),.6)
sp={}
for f in sorted(glob.glob(SRC+'/sp/*.wav')):
    x=trim(clip(f),-26);sp.setdefault(os.path.basename(f).split('__')[2][:8],[]).append(x/ (rms(x)+1e-6)*.1)
def ir(s,t60,lo=300,hi=4500):return band(R.standard_normal(int(s*SR)),lo,hi)*10**(-3*T(s)/t60)
# many people at once: each voice strings short words into phrases, with pauses. Words overlap thirty deep, so nothing can be made out
def crowd(P,nv,near):
    n=int(P*SR);y=np.zeros((2,n));wet=np.zeros((2,n));ks=list(sp)
    for v in range(nv):
        w=sp[ks[v%len(ks)]];pitch=R.uniform(.90,1.10);th=R.uniform(-1,1);d=R.uniform(near,1);t=R.uniform(0,P);end=t+P*.93
        while t<end:
            for _ in range(R.integers(3,9)):
                x=w[R.integers(len(w))];x=np.interp(np.arange(0,len(x)-1,pitch),np.arange(len(x)),x)*R.uniform(.5,1.1)
                m=int(.02*SR);x=x.copy();x[:m]*=np.linspace(0,1,m);x[-m:]*=np.linspace(1,0,m)
                for c,g in((0,np.sqrt((1-th)/2)),(1,np.sqrt((1+th)/2))):add(y[c],x,t,g*(1-d)**1.3,True);add(wet[c],x,t+.013*c,g*.6,True)
                t+=len(x)/SR*R.uniform(.72,1.02)
            t+=R.uniform(.3,1.8)
    z=np.stack([fftconvolve(np.tile(wet[c],2),ir(.9,.8))[n:2*n] for c in(0,1)]);z=z/rms(z)*rms(y)*1.5;return cband(y+z,140,4800)
loop('talk',crowd(21.,46,.35),.10)
# ---- two traffic beds, made by driving dozens of the engines above past a listener on a closed loop of time
def bed(P,nv,lat,spd,hf,horns,idle):
    n=int(P*SR);y=np.zeros((2,n));tt=np.arange(n)/SR;loops=[E_CAR/rms(E_CAR),E_VAN/rms(E_VAN),E_TUK/rms(E_TUK)];tn=ty/rms(ty)
    for v in range(nv):
        k=R.choice(3,p=[.68,.22,.10]);L=loops[k];d=R.uniform(*lat);u=R.uniform(*spd)*R.choice([-1,1]);t0=R.uniform(0,P);x=((tt-t0+P/2)%P-P/2)*u
        if v<idle:x=np.full(n,R.uniform(-30,30));rate=np.full(n,R.uniform(.38,.5));u=0
        else:rate=(.55+abs(u)*.055)*(1+.10*np.sin(TAU*tt/P*R.integers(2,7)+R.uniform(0,6)))*(1-np.sign(x*u)*abs(u)/343*.8)
        r=np.hypot(x,d);ph=np.cumsum(rate)
        ph*=round(ph[-1]/len(L)) *len(L)/ph[-1] if ph[-1]>len(L)*.5 else 1
        e=np.interp(ph%len(L),np.arange(len(L)),L)
        w=np.hanning(n)[(np.arange(n)-int(t0*SR)+n//2)%n]**.25 if u else 1  # each car fades in and out out of earshot, so the loop closes
        s=(e*(1.0 if k!=1 else 1.25)+tn[np.arange(n)%len(tn)]*min(1.4,abs(u)*.14))*w*lat[0]/r;p=x/r*.9
        s=cband(s,45,hf*R.uniform(.7,1.2));y[0]+=s*np.sqrt((1-p)/2);y[1]+=s*np.sqrt((1+p)/2)
    if horns:
        hs=[H[k]/rms(H[k]) for k in('h_car1','h_car1','h_car2','h_car3','h_van','h_bus')];w=np.zeros((2,n))
        for _ in range(horns):
            h=np.tile(hs[R.integers(len(hs))],2);t=R.uniform(0,P);g=R.uniform(.15,1)**1.6;p=R.uniform(-.9,.9)
            for a,b in([(0,.09)],[(0,.08),(.15,.11)],[(0,.08),(.15,.11)],[(0,.07),(.13,.07),(.26,.12)],[(0,.45)])[R.integers(5)]:
                x=h[:int(b*SR)].copy();m=int(.008*SR);x[:m]*=np.linspace(0,1,m);x[-m:]*=np.linspace(1,0,m)
                for c in(0,1):add(w[c],x,t+a,g*np.sqrt((1+(2*c-1)*p)/2),True)
        z=np.stack([fftconvolve(np.tile(w[c],2),ir(1.6,1.5,250,2600))[n:2*n] for c in(0,1)]);z=cband(z,300,2100)+0*z;y+=z/rms(z)*rms(y)*.42
    return y
loop('near',bed(19.,15,(5,20),(4,12),7500,0,3),.10)
f=bed(23.,30,(60,420),(7,17),1500,46,0);n=f.shape[1];rm=cband(np.stack([pink(n),pink(n)]),40,420);f=f/rms(f)+.38*rm/rms(rm);loop('far',f,.10)
# ---- pack: every sound its own small mp3 behind one header, so the site can unpack only what it needs
import tempfile
def mp3(y,sr,kb):
    y=np.atleast_2d(y);pcm=(np.clip(y.T,-1,1)*32767).astype('<i2').tobytes();return subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar',str(SR),'-ac',str(y.shape[0]),'-i','-','-ar',str(sr),'-c:a','libmp3lame','-b:a',f'{kb}k','-f','mp3','-map_metadata','-1','-write_xing','0','-id3v2_version','0','-'],input=pcm,capture_output=True,check=True).stdout
if __name__=='__main__':
    os.makedirs('/tmp/snd_out',exist_ok=True);head={};blob=b''
    for k,o in OUT.items():
        y=np.atleast_2d(o['y']);st=y.shape[0]==2
        # loops carry .15 s of overlap at both ends and one-shots .08 s of silence: an mp3 decoder's start delay can then never cut or click
        y2=np.concatenate([y[:,-int(.15*SR):],y,y[:,:int(.15*SR)]],1) if o['loop'] else np.pad(y,((0,0),(int(.02*SR),int(.08*SR))))
        sr,kb=(24000,64) if st else (32000,56) if k in('bell','cym','clink1','clink2','clink3','cricket','spar1','spar2','spar3','kosh') else (24000,40)
        b=mp3(y2,sr,kb);head[k]=[len(blob),len(b),round(o['loop'],5)];blob+=b
        w=wave.open(f'/tmp/snd_out/{k}.wav','wb');w.setnchannels(y.shape[0]);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y.T,-1,1)*32767).astype('<i2').tobytes());w.close()
    h=json.dumps(head,separators=(',',':')).encode();h+=b' '*(-(len(h)+4)%4);open(os.path.dirname(os.path.abspath(__file__))+'/site/sounds.json','wb').write(struct.pack('<I',len(h))+h+blob)
    print(len(head),'sounds',round((len(blob)+len(h))/1e3),'KB');print({k:(round(v[1]/1e3),v[2]) for k,v in head.items()})
