# Bakes site/wear.webp (and the half-size phone copy): four tiling masks for worn ground, stacked top to bottom as grey pictures.
# 1 crazed "alligator" cracks  2 long wandering cracks  3 cloudy noise, evened out so that a threshold t covers exactly 1-t  4 drips, gum and grit
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
N=1024;R=np.random.default_rng(11);yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
def noise(f):  # tiling value noise with f cells across
    g=R.random((f,f));k=N/f;return map_coordinates(g,[yy/k,xx/k],order=3,mode='grid-wrap')
def fbm(a,b,p=.55):
    o=np.zeros((N,N));w=1;f=a
    while f<=b:o+=(noise(f)-.5)*w;w*=p;f*=2
    return o
def even(a):r=np.empty(a.size);r[np.argsort(a,axis=None)]=np.linspace(0,1,a.size);return r.reshape(a.shape)
def worley(n,wx,wy):  # distance to the border between the two nearest stones
    c=(np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1).reshape(-1,2)+.5+(R.random((n*n,2))-.5)*.92)*N/n
    P=np.concatenate([c+[i*N,j*N] for i in(-1,0,1) for j in(-1,0,1)]);q=np.stack([xx+wx,yy+wy],-1).reshape(-1,2)
    d,i=cKDTree(P).query(q,k=2);a,b=P[i[:,0]],P[i[:,1]];m=(a+b)/2;t=(b-a)/np.linalg.norm(b-a,axis=1,keepdims=True);return np.abs(((q-m)*t).sum(1)).reshape(N,N)
w1,w2=fbm(8,128)*26,fbm(8,128)*26
fine=worley(34,w1,w2);big=worley(9,w1*1.7,w2*1.7);th=.25+1.15*even(fbm(4,16))
al=np.maximum(np.clip(th+.9-fine,0,1)*even(fbm(5,20))**.6,np.clip(1.7-big,0,1))
# long cracks: random walks that wrap round, drawn at double size
S=2;im=Image.new('L',(N*S,N*S));d=ImageDraw.Draw(im)
def walk(x,y,a,n,w,dep=0):
    a0=a;v=0
    for k in range(n):
        v=v*.8+R.normal()*.16;a=a0+(a-a0)*.90+v*.42;X,Y=x+np.cos(a)*7,y+np.sin(a)*7;ww=max(1.5,w*(.65+.7*R.random()))
        for i in(-1,0,1):
            for j in(-1,0,1):
                if -20<x+i*N<N+20 and -20<y+j*N<N+20:d.line([((x+i*N)*S,(y+j*N)*S),((X+i*N)*S,(Y+j*N)*S)],fill=255,width=int(ww*S))
        x,y=X%N,Y%N
        if dep<2 and R.random()<.016:walk(x,y,a+R.choice([-1,1])*R.uniform(.5,1.3),int(R.integers(12,50)),w*.75,dep+1)
for k in range(11):walk(*(R.random(2)*N),R.choice([0,np.pi/2])+R.normal()*.25,int(R.integers(70,190)),R.uniform(2.2,3.6))
lo=gaussian_filter(np.asarray(im.resize((N,N),Image.BOX),dtype=float)/255,.5,mode='wrap')
cl=even(fbm(4,256,.62))
sp=np.zeros((N,N))
def blob(x,y,r,v,rag=.35):
    m=int(r*2)+3;gy,gx=np.mgrid[-m:m+1,-m:m+1];a=np.arctan2(gy,gx);p=R.random(4)*6.28;e=r*(1+rag*(.5*np.sin(2*a+p[0])+.3*np.sin(3*a+p[1])+.25*np.sin(5*a+p[2])+.2*np.sin(9*a+p[3])))
    k=np.clip(e-np.hypot(gx,gy)+.5,0,1)*v;I=(np.arange(-m,m+1)+int(y))%N;J=(np.arange(-m,m+1)+int(x))%N;sp[np.ix_(I,J)]=np.maximum(sp[np.ix_(I,J)],k)
for _ in range(430):blob(*(R.random(2)*N),R.uniform(1.6,4.2),R.uniform(.35,1),.2)
for _ in range(46):
    x,y=R.random(2)*N;r=R.uniform(6,17);blob(x,y,r,R.uniform(.5,.85));
    for _ in range(int(R.integers(3,12))):blob(x+R.normal()*r*1.8,y+R.normal()*r*1.8,R.uniform(1.2,r*.33),R.uniform(.5,.9))
for _ in range(1500):blob(*(R.random(2)*N),R.uniform(.7,1.3),R.uniform(.15,.5),.1)
A=[(np.clip(v,0,1)*255+.5).astype(np.uint8) for v in(al,lo,cl,sp)]
for n,f,q in((N,'site/wear.webp',72),(512,'site/wear_s.webp',74)):
    o=np.concatenate([np.asarray(Image.fromarray(a).resize((n,n),Image.BOX)) for a in A]);Image.fromarray(o).convert('RGB').save(f,quality=q,method=6)
pv=Image.new('L',(2048,2048));[pv.paste(Image.fromarray(a),((i%2)*N,i//2*N)) for i,a in enumerate(A)];pv.resize((1400,1400)).save('/tmp/wear_pv.png')
