# ground of the plateau: a 3.1 m height map made from the 25 m one, with the ancient terraces, cuts and pits put in, and a map of what the surface is
from plateau_geo import *
from scipy import ndimage as nd
import cv2,gzip,base64
g=json.load(open(S+'giza_terrain.json'));tx,ty,TR,TW,TH=g[0];H0=np.array(g[1],float).reshape(TH,TW)/10
K0,L0,NX,NY,R=73,50,768,512,3.125;X0=tx+K0*25;Y0=ty+L0*25
xs=X0+np.arange(NX+1)*R;ys=Y0+np.arange(NY+1)*R;X,Y=np.meshgrid(xs,ys)
u=(X-tx)/TR;v=(Y-ty)/TR;H=nd.map_coordinates(H0,[v,u],order=3,mode='nearest');Hl=nd.map_coordinates(H0,[v,u],order=1,mode='nearest');H[Hl<.05]=0
P2=shapely.points(X,Y)
def dist(gm):return shapely.distance(P2,gm)
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def flat(gm,z,bl,H,mode=None):
    w=1-ss(dist(gm)/bl) if bl>0 else (dist(gm)<=0)*1.;t=np.broadcast_to(z,H.shape)
    if mode=='max':t=np.maximum(t,H)
    if mode=='min':t=np.minimum(t,H)
    return H*(1-w)+t*w
rng=np.random.default_rng(4)
def noise(wl,seed):
    r=np.random.default_rng(seed);n=nd.gaussian_filter(r.normal(size=H.shape),wl/R/2.6);return n/n.std()
# ---- open desert: low heaps of old digging, wind-scoured hollows. Kept out of everything built
quiet=np.ones_like(H)
def keep(gm,a,b):
    global quiet;quiet=np.minimum(quiet,ss((dist(gm)-a)/b))
for q in(KHUFU,KHAFRE,MENK):keep(box(q[0]-q[2]/2,q[1]-q[2]/2,q[0]+q[2]/2,q[1]+q[2]/2),30,40)
bl=[r for r in json.load(open(S+'giza_buildings.json')) if X0<r[4][0][0]/10<X0+NX*R and Y0<r[4][0][1]/10<Y0+NY*R]
BP=[Polygon(np.array(r[4][0]).reshape(-1,2)/10).buffer(0) for r in bl];BU=shapely.union_all(BP);BT=shapely.STRtree(BP)
db=np.full(H.size,99.);ij=BT.query_nearest(P2.ravel(),max_distance=60,return_distance=True,all_matches=False);db[ij[0][0]]=ij[1];db=db.reshape(H.shape)
quiet=np.minimum(quiet,ss((db-4)/14))
RL={r[0]:smooth(r[4]) for r in ROADS}
for r in ROADS:keep(LineString(RL[r[0]]),8,22)
keep(LineString(CAUSE),8,15);keep(Polygon(PIT),6,14);keep(Point(PANO[0],PANO[1]),20,20)
hp=np.clip(noise(26,1)-.55,0,9)*1.15+np.clip(noise(12,2)-1.0,0,9)*.45+noise(48,3)*.45
quiet*=ss((Hl-2)/6)
H=H+hp*quiet
# ---- courts and terraces
x,y,s,b=KHUFU
esc=np.interp(X,[-10172,-10060,-9960,-9890],[39.0,38.0,36.6,34.6])
H=flat(Polygon(ESC),esc,34,H,'max')
H=flat(box(x-138,y-140,x+128,y+146),b,26,H)
x,y,s,b=KHAFRE
H=flat(box(-10760,-8262,-10478,-7950),b,34,H)
up=b+8.2*np.clip((-10555-X)/190,0,1)**.8
H=flat(box(-10800,-7925,-10560,-7905),up,45,H);H=flat(box(-10850,-8190,-10790,-7905),b+8.2*np.clip((Y+8290)/150,0,1),55,H)
H=flat(Polygon([(-10774,-7944.5),(-10500,-7944.5),(-10500,-8240),(-10774,-8240)]),b,1.6,H)
H=flat(box(-10520,-8118,-10398,-8060),b-.6,14,H)
H=flat(box(-10700,-8300,-10490,-8240),b-.4,40,H)
x,y,s,b=MENK
H=flat(box(x-66,y-66,x+122,y+72),b,34,H)
for n,q in(("a",(-10868.4,-8577.6,34.7,45.5)),("b",(-10916,-8576.7,31.2,46.2)),("c",(-10961.3,-8578.2,28.4,47.3))):H=flat(box(q[0]-q[2]/2-6,q[1]-q[2]/2-6,q[0]+q[2]/2+6,q[1]+q[2]/2+6),q[3],14,H)
# G I-a..c stand on the eastern terrace
H=flat(box(-10134,-7912,-10078,-7746),np.interp(Y,[-7910,-7750],[37.6,38.6]),12,H)
# causeways: Khafre's is a ridge of rock left standing between two quarries
def line(pts,zs,w,bl,H,mode=None):
    l=LineString(pts);t=shapely.line_locate_point(l,P2);k=[l.project(Point(p)) for p in pts];return flat(l.buffer(w,cap_style='flat'),np.interp(t,k,zs),bl,H,mode)
H=line(CAUSE[:4],CAUSZ[:4],8.,11,H);H=line(CAUSE[3:],CAUSZ[3:],5.6,8,H)
zm=[48.3,float(H[int((-8480-Y0)/R),int((-10480-X0)/R)]),float(H[int((-8480-Y0)/R),int((-10360-X0)/R)])]
H=line(MCAUSE,[48.3,zm[1]+.9,zm[2]+.2],3.5,6,H)
# the Sphinx sits in a pit cut down from the surrounding rock; the ground west of it is some 5 m higher, north about 4 m
H=flat(box(-10060,-8182,-10021,-8118),np.interp(X,[-10060,-10021],[8.5,5.6]),16,H,'max')
H=flat(box(-10021,-8137.5,-9915,-8126),np.interp(X,[-10020,-9915],[7.4,5.2]),16,H)
H=flat(box(-10021,-8152,-9927,-8140.5),np.interp(X,[-10020,-9927],[2.9,2.0]),1.2,H)
H=flat(Polygon(PIT),.25,.4,H)
H=flat(box(-9927,-8262,-9868,-8146),.25,8,H)
H=flat(box(-9870,-8290,-9740,-8130),.35,10,H)
# valley temple side: rock rises behind it
# roads: even across, gentle along
lift=np.zeros_like(H)
for r in ROADS:
    q=RL[r[0]];l=LineString(q);z=nd.map_coordinates(nd.gaussian_filter(H,3.),[(q[:,1]-Y0)/R,(q[:,0]-X0)/R],order=1,mode='nearest');z=nd.gaussian_filter1d(z,4.5,mode='nearest')
    if r[0]=='north':z=np.where(q[:,1]<-7600,np.minimum(z,39.35),z);z=nd.gaussian_filter1d(z,2.5,mode='nearest')
    t=shapely.line_locate_point(l,P2);k=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];w=r[1]/2+max(r[2],r[3])
    H=flat(l.buffer(w+1.2),np.interp(t,k,z),9,H);lift=np.maximum(lift,(dist(l.buffer(w-.2))<=0)*1.)
for q in(PARK,NPARK):
    p=Polygon(q);z=float(np.median(H[dist(p)<=0]));H=flat(p.buffer(2.5),z,13,H);lift=np.maximum(lift,(dist(p.buffer(-.5))<=0)*1.)
c=Point(PANO[0],PANO[1]).buffer(PANO[2]);z=float(H[int((PANO[1]-Y0)/R),int((PANO[0]-X0)/R)]);H=flat(c.buffer(2),z,10,H);lift=np.maximum(lift,(dist(c.buffer(-.5))<=0)*1.)
c=Point(RB).buffer(17);z=float(H[int((RB[1]-Y0)/R),int((RB[0]-X0)/R)]);H=flat(c,z,10,H)
# boat pits
for a,c,w in BOATS:
    l=LineString([a,c]);t=shapely.line_locate_point(l,P2)/l.length;d=dist(l);hw=w/2*np.sqrt(np.clip(1-(2*t-1)**2,0,1))+.35;ins=(d<hw)&(t>0)&(t<1);H=np.where(ins,H-6.4*np.clip(1-(2*t-1)**4,0,1),H)
# never dig below the houses' street level, keep the outer rim exactly on the old surface
rim=np.minimum(np.minimum(np.arange(NX+1)[None,:],NX-np.arange(NX+1)[None,:]),np.minimum(np.arange(NY+1)[:,None],NY-np.arange(NY+1)[:,None]))
Hl2=H0[np.clip(((ys-ty)/TR).astype(int),0,TH-2)][:,np.clip(((xs-tx)/TR).astype(int),0,TW-2)]
def old(x,y):
    a=(x-tx)/TR;b=(y-ty)/TR;i=np.clip(np.floor(a+1e-9).astype(int),0,TW-2);j=np.clip(np.floor(b+1e-9).astype(int),0,TH-2);u=a-i;v=b-j;A=H0[j,i];B=H0[j,i+1];C=H0[j+1,i];D=H0[j+1,i+1]
    return np.where(u>v,A+(B-A)*u+(D-B)*v,A+(C-A)*v+(D-C)*u)
O=old(X,Y);w=ss(rim/8.);H=O*(1-w)+H*w;H=np.where((O<.05)&(H<.6),0,np.maximum(H,0));H[(O<.05)&(dist(box(-9945,-8480,-9640,-7100))<=0)&(H<1.2)]=0
am=dist(Polygon(AREA));H=np.where((am<=0)&(H<.14),.14,H);H=np.where((am>0)&(am<=9)&(H<.14)&(X>-10060),.08,H)
# ---- what the surface is. R pale trodden limestone, G rusty sand, B broken stone, A 255 = under asphalt or paving
n1=noise(20,11);n2=noise(55,12);n3=noise(9,13)
Rr=np.zeros_like(H);ad=lambda gm,a,bl:np.maximum(Rr,a*(1-ss(dist(gm)/bl)))
for q,o in((KHUFU,16),(KHAFRE,18),(MENK,9)):Rr=ad(box(q[0]-q[2]/2-o,q[1]-q[2]/2-o,q[0]+q[2]/2+o,q[1]+q[2]/2+o),1.,20)
Rr=ad(LineString(CAUSE).buffer(7),1.,12);Rr=ad(box(-10700,-8300,-10480,-8210),.8,50);Rr=ad(box(-10180,-7690,-10060,-7630),.75,30);Rr=ad(Polygon(PIT),.55,6)
Rr=ad(LineString([(-10960,-8430),(-10985,-8620),(-10975,-8760)]).buffer(6),.75,22);Rr=ad(LineString([(-9893,-7700),(-9870,-7790),(-9905,-7900),(-9945,-7985),(-10050,-8010)]).buffer(5),.8,14)
st=[r for r in json.load(open(S+'giza_streets.json')) if r[0]<1 and not r[3]];TRK=[]
for r in st:
    p=np.array(r[4],float).reshape(-1,2)/10
    if p[:,0].max()>X0 and p[:,0].min()<X0+NX*R and p[:,1].max()>Y0 and p[:,1].min()<Y0+NY*R:TRK.append(LineString(p))
TU=shapely.union_all(TRK);dt=dist(TU);Rr=np.maximum(Rr,.62*(1-ss((dt-1.)/5.)))
Rr=np.clip(Rr,0,1)
G=np.clip(.10+.16*n2,0,1);gd=lambda gm,a,bl:np.maximum(G,a*(1-ss(dist(gm)/bl)))
W=LineString(RL['west']);G=gd(W.buffer(9),.72,30);G=gd(box(-10350,-8010,-10190,-7965),.85,60);G=gd(box(-10465,-8000,-10360,-7925),.5,30);G=gd(box(-11230,-8230,-11150,-8080),.7,45);G=np.clip(G*(1-Rr*.8),0,1)
B=np.clip(.16+.12*n2,0,1);bd=lambda gm,a,bl:np.maximum(B,a*(1-ss(dist(gm)/bl)))
for q,o in((KHUFU,3),(KHAFRE,7),(MENK,12)):B=bd(box(q[0]-q[2]/2-o,q[1]-q[2]/2-o,q[0]+q[2]/2+o,q[1]+q[2]/2+o),.55 if o<9 else .95,10 if o<9 else 16)
B=np.maximum(B,.5*(1-ss((db-1)/9)));gz,gx=np.gradient(nd.gaussian_filter(H,1.),R);sl=np.hypot(gx,gz);B=np.maximum(B,np.clip((sl-.16)*3,0,1));B=np.clip(B,0,1)
A=lift
img=np.stack([Rr,G,B,A],-1);img=(np.clip(img,0,1)*255+.5).astype(np.uint8)
img=(img//8)*8;img[...,3]=(A>0)*255
q=np.round(H*25).astype(np.int32);d=np.diff(np.diff(q,axis=1,prepend=0),axis=0,prepend=0) if 0 else None
p=q.copy();p[1:,1:]=q[1:,1:]-(q[1:,:-1]+q[:-1,1:]-q[:-1,:-1]);p[0,1:]=q[0,1:]-q[0,:-1];p[1:,0]=q[1:,0]-q[:-1,0];print('delta',abs(p).max())
raw=p.astype('<i2');lo=(raw.view(np.uint8).reshape(NY+1,NX+1,2)[...,0]).tobytes();hi=(raw.view(np.uint8).reshape(NY+1,NX+1,2)[...,1]).tobytes()
half=np.stack([nd.uniform_filter(img[...,k].astype(float),2)[:NY,:NX][1::2,1::2] for k in range(3)],-1).round().astype(np.uint8)//8*8
di=b''.join((np.diff(half[...,k].astype(np.int16),axis=1,prepend=0)&255).astype(np.uint8).tobytes() for k in range(3))+np.packbits(img[...,3]>0,axis=1).tobytes()
blob=base64.b64encode(gzip.compress(lo+hi+di,9)).decode();print('height+surface kB',len(blob)//1000)
np.savez('./work/work_pyr/plat.npz',H=H,img=img,x0=X0,y0=Y0,R=R)
out=dict(g=[X0,Y0,R,NX,NY,25],d=blob,roads=[[r[0],r[1],r[2],r[3],[round(float(c),1) for q in np.vstack([RL[r[0]][::2],RL[r[0]][-1:]]) for c in q]] for r in ROADS],lots=[[round(float(c),1) for q in p for c in q] for p in(PARK,NPARK)],pano=PANO,rb=RB,yards=[[k,[round(float(c),1) for q in p for c in q]] for k,p in YARDS])
json.dump(out,open(S+'plateau.json','w'),separators=(',',':'))
hs=np.clip(.5+(np.gradient(H,R)[1]*.7-np.gradient(H,R)[0]*.7)*1.2,0,1);v=np.dstack([hs*255]*3)*.6+img[...,:3][...,::-1]*.4;v=v[::-1].astype(np.uint8).copy();cv2.imwrite('./work/work_pyr/hill.png',cv2.resize(v,None,fx=2,fy=2))
