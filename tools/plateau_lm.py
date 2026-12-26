# everything built on the plateau except the pyramids' own courses: temples, tombs, quarry walls, causeways, shelters, fences
import sys,pickle,os
exec(open('./kit.py').read());exec(open('./export.py').read())
from plateau_geo import *
from shapely.geometry.polygon import orient
P_=np.load('./work/work_pyr/plat.npz');PH,PX,PY,PR=P_['H'],float(P_['x0']),float(P_['y0']),float(P_['R'])
_t=json.load(open(S+'giza_terrain.json'));_T=np.array(_t[1],float).reshape(_t[0][4],_t[0][3])/10
def gz(x,y):
    a=(x-PX)/PR;b=(y-PY)/PR;G=PH
    if not(0<=a<G.shape[1]-1 and 0<=b<G.shape[0]-1):a=(x-_t[0][0])/_t[0][2];b=(y-_t[0][1])/_t[0][2];G=_T
    i,j=int(a),int(b);u,v=a-i,b-j;return float((G[j,i]*(1-u)+G[j,i+1]*u)*(1-v)+(G[j+1,i]*(1-u)+G[j+1,i+1]*u)*v)
BLK=20;SAND=(1.02,.96,.84);LIME=(1.10,1.03,.90);PALE=(1.22,1.14,1.0);DARK=(.05,.045,.04)
rg=np.random.default_rng(3);R=lambda a,b:float(rg.uniform(a,b))
orp=lambda p:orient(p,1)
def rock(m,x,y,z,s,a=0.,mat=ROCK,cl=(1.,.95,.84),wob=.10,seg=False):
    "a worn block, l w h, turned by a, standing on z"
    l,w,h=s;c,t=math.cos(a),math.sin(a);v=np.array([(sx*l/2*(1-R(0,wob)-(.05 if sz else 0)),sy*w/2*(1-R(0,wob)-(.05 if sz else 0)),sz*h*(1-R(0,wob*.8))) for sz in(0,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))])
    b=R(.02,.085)*min(l,w,h)+.015;v=v@np.array([[c,-t,0],[t,c,0],[0,0,1]]).T+np.array([x,y,z]);k=R(.86,1.10);cl=tuple(q*k for q in cl)
    top=v[4:];mid=top.mean(0);t2=mid+(top-mid)*(1-b/ max(.3,min(l,w)/2));t2[:,2]=top[:,2];lowr=top.copy();lowr[:,2]-=b
    def q4(p,o):
        n=np.cross(p[1]-p[0],p[2]-p[0])+np.cross(p[2]-p[0],p[3]-p[0]);n/=max(np.linalg.norm(n),1e-9);m.add(p,n,[[0,1,2],[0,2,3]],mat,cl)
    for i in range(4):
        j=(i+1)%4;q4(np.array([v[i],v[j],lowr[j],lowr[i]]),0);q4(np.array([lowr[i],lowr[j],t2[j],t2[i]]),0)
    q4(t2,0)
LEDGE=[]
def cliff(m,line,z0,z1,mat=ROCK,col=(1.,.96,.86),step=1.5,rough=.32,beds=.62,flip=False,ledge=0.,seed=1,slots=()):
    "a rock face cut by hand along a line: uneven beds standing in and out. z0, z1 are functions of a point. The face looks to the right of the line"
    r=np.random.default_rng(seed);p=dens(line,step);d=np.gradient(p,axis=0);d/=np.maximum(np.hypot(*d.T),1e-9)[:,None];n=np.c_[d[:,1],-d[:,0]]*(-1 if flip else 1);N=len(p);K=max(3,int(math.ceil(max(z1(*q)-z0(*q) for q in p)/beds)));from scipy.ndimage import gaussian_filter as gf
    O=gf(r.normal(size=(K+1,N)),(.0,2.2));O=O/max(O.std(),1e-6)*rough*.55+r.normal(size=(K+1,1))*rough*.55+gf(r.normal(size=(K+1,N)),(.4,.6))*rough*.5;V=np.zeros((K+1,N,3))
    for i,q in enumerate(p):
        a,b=z0(*q)-.4,z1(*q)
        for k in range(K+1):o=O[k,i]+(K-k)/K*.35;V[k,i]=[q[0]+n[i,0]*o,q[1]+n[i,1]*o,a+(b-a)*k/K]
    for k in range(K):
        A,B=V[k],V[k+1];a,b,c,e=A[:-1],A[1:],B[1:],B[:-1];nn=np.cross(b-a,e-a);l=np.linalg.norm(nn,axis=1,keepdims=True);nn=nn/np.maximum(l,1e-9);sg=np.sign((nn[:,:2]*n[:-1]).sum(1))[:,None];nn=nn*sg
        # beds alternate: a proud face, then a shaded undercut
        v=np.stack([a,b,c,e],1).reshape(-1,3);i=np.arange(N-1)[:,None]*4;f=np.concatenate([i+[0,1,2],i+[0,2,3]]);F2=f if sg[0,0]>0 else f[:,::-1];t=1.+.10*((k%2)*2-1);m.add(v,np.repeat(nn,4,0),F2,mat,tuple(q*t for q in col))
    if ledge>0:
        A=V[-1];B=A.copy();B[:,:2]-=n*ledge;B[:,2]=[gz(*q[:2])+.03 for q in B]
        q=np.stack([A[:-1],A[1:],B[1:],B[:-1]],1);nn=np.cross(q[0][1]-q[0][0],q[0][2]-q[0][0]);LEDGE.extend(q if nn[2]>0 else q[:,::-1])
def ragged(m,p,z,h,mat,col,th,jag=.5,step=3.,batter=.10,fill=None,fcol=SAND,blocks=0.):
    "walls round a footprint: leaning faces, a broken top, and sand lying inside"
    p=orp(p);c=np.array(p.exterior.coords)[:-1,:2];pts=[]
    for a,b in zip(c,np.roll(c,-1,0)):
        n=max(1,int(np.hypot(*(b-a))/step));pts+=[a+(b-a)*i/n for i in range(n)]
    pts=np.array(pts);N=len(pts);t=np.roll(pts,-1,0)-np.roll(pts,1,0);t/=np.maximum(np.hypot(*t.T),1e-9)[:,None];n=np.c_[t[:,1],-t[:,0]];top=z+h-np.abs(rg.normal(size=N))*jag*(rg.random(N)<.7);top=np.maximum(top,z+min(h,.35));gb=np.array([min(z,gz(*q))-.6 for q in pts]);tp=pts-n*(batter*(top-z))[:,None];inn=pts-n*(batter*h+th);fi=z+h-jag*1.25 if fill is None else fill
    ts=z+h-rg.choice([0,0,0,1,1,2,3],size=N)*min(.62,h*.24)*(1 if jag>.2 else 0)-rg.random(N)*.12;ts=np.maximum(ts,z+min(h,.4))
    for i in range(N):
        j=(i+1)%N;t=ts[i];oi=pts[i]-n[i]*(batter*(t-z));oj=pts[j]-n[j]*(batter*(t-z));A=np.array([[*pts[i],gb[i]],[*pts[j],gb[j]],[*oj,t],[*oi,t]]);nn=np.cross(A[1]-A[0],A[3]-A[0]);nn/=max(np.linalg.norm(nn),1e-9);k=R(.90,1.06);cc=tuple(q*k for q in col);m.add(A,nn,[[0,1,2],[0,2,3]],mat,cc)
        m.add(np.array([[*oi,t],[*oj,t],[*inn[j],t],[*inn[i],t]]),[0,0,1.],[[0,1,2],[0,2,3]],mat,tuple(q*1.10 for q in cc))
        m.add(np.array([[*inn[j],fi-.2],[*inn[i],fi-.2],[*inn[i],t],[*inn[j],t]]),[-n[i,0],-n[i,1],0],[[0,1,2],[0,2,3]],mat,cc)
        u=ts[j]
        if abs(u-t)>.04:   # the end of a course where the next stretch is lower or higher
            a0,b0=min(t,u),max(t,u);oa=pts[j]-n[j]*(batter*(a0-z));V=np.array([[*oa,a0],[*inn[j],a0],[*inn[j],b0],[*oa,b0]]);e=np.array([*(pts[j]-pts[i]),0.]);e/=max(np.linalg.norm(e),1e-9);sg=1 if t>u else -1;nn=np.cross(V[1]-V[0],V[2]-V[0]);m.add(V,e*sg,[[0,1,2],[0,2,3]] if nn@(e*sg)>0 else [[0,2,1],[0,3,2]],mat,cc)
    q=Polygon(inn).buffer(0)
    if q.area>.5:m.flat(q.buffer(.06),UP,fi,PLAS,fcol)
    return q,fi
B4=[(Polygon(np.array(r[4][0]).reshape(-1,2)/10).buffer(0),r[0]/10,r[2]) for r in json.load(open(S+'giza_buildings.json')) if r[5]==4 and -11830<r[4][0][0]/10<-9640 and -9150<r[4][0][1]/10<-7170]
B4=[(max(polys(p),key=lambda q:q.area),h,n) for p,h,n in B4 if p.area>2]
def solid_ring(p,h):return (p,h)
def tombs(m,so,L,lo,big=1.):
    for p,h,nm in L:
        a=p.area;s=orp(p.simplify(.4));c=s.representative_point();zs=[gz(*q) for q in s.exterior.coords];z=float(np.median(zs));H=(1.4 if a<40 else 2.1 if a<110 else 3.0 if a<330 else 3.9)*R(.75,1.2)*big;H=max(H,1.)
        tone=rg.choice(3);col=[(1.0,.94,.82),(1.10,1.02,.88),(.90,.82,.69)][tone]
        if lo:m.prism(s,z-1,z+H*.85,BLK,col,tmat=PLAS);so.append((s,H));continue
        hollow=a>45 and rg.random()<.62;q,f=ragged(m,s,z,H,BLK,col,R(.7,1.3),jag=.38+.1*H,step=4.2 if a>60 else 2.4,fill=z+(R(.2,.55)*H if hollow else H-.5),batter=.12)
        if q.area>14:
            for k in range(1 if a<200 else 2):   # burial shafts: square black mouths
                x,y=q.representative_point().coords[0];x+=R(-1.5,1.5);y+=R(-2.5,2.5)*k;w=R(1.3,2.1);b=Bx(x-w/2,y-w/2,x+w/2,y+w/2)
                if q.buffer(-.5).contains(b):m.flat(b,UP,f+.03,CLOTH,DARK);m.extr(b.buffer(.28,join_style='mitre').difference(b),UP,f-.1,f+.18,STONE,col)
        for k in range(int(a/90)+1):   # stones fallen from the walls
            e=s.exterior;t=R(0,e.length);x,y=e.interpolate(t).coords[0];o=np.array([x,y])-np.array(s.centroid.coords[0]);o/=max(np.hypot(*o),1e-6);x+=o[0]*R(.5,1.6);y+=o[1]*R(.5,1.6);g=R(.45,1.1);rock(m,x,y,gz(x,y)-.15,(g*1.4,g,g*.75),R(0,6.28))
        so.append((s,H))
INB=lambda x0,y0,x1,y1:[b for b in B4 if x0<b[0].centroid.x<x1 and y0<b[0].centroid.y<y1 and not re_skip(b[2]) and b[0].centroid.distance(Point(-10432,-7935))>27 and not any(LineString(RD[r]).distance(b[0])<6.5 for r in RD)]
import re
RD={r[0]:smooth(r[4]) for r in ROADS}
re_skip=lambda n:bool(re.search('Temple|Boat|Lounge|Maquette',n or ''))
WCH=[(-11100,-7900,-10735,-7300),(-10735,-7900,-10590,-7660),(-10735,-7660,-10590,-7300),(-10590,-7900,-10425,-7690),(-10590,-7690,-10425,-7300)]
def west(k):
    def f(lo=False):
        m=M();so=[];x0,y0,x1,y1=WCH[k];tombs(m,so,INB(x0,y0,x1,y1),lo);return m,so,((x0+x1)/2,(y0+y1)/2),30.,[]
    return f
def east(lo=False):
    m=M();so=[];L=INB(-10420,-8010,-9850,-7600);tombs(m,so,L,lo,1.25);return m,so,(-10090.,-7840.),25.,[]
def centre(lo=False):
    m=M();so=[];L=INB(-10450,-8500,-9960,-8105);tombs(m,so,L,lo);
    # tomb of Khentkawes: a cube of living rock with a second storey of masonry
    x,y,s=-10177.6,-8382.,44.5;z=float(np.median([gz(x+a,y+b) for a in(-24,24) for b in(-24,24)]));lowr=box(x-s/2,y-s/2,x+s/2,y+s/2);up=box(x-14.5,y-9,x+14,y+12)
    if lo:m.prism(lowr,z-2,z+9.5,ROCK);m.prism(up,z+9,z+16.5,STONE,SAND)
    else:
        for a,b in edges(lowr):cliff(m,[a,b],lambda X,Y:z-1.5,lambda X,Y:z+9.6+.8*math.sin(X*.4+Y*.3),rough=.5,seed=int(a[0])&7,col=(.95,.86,.72))
        m.flat(lowr,UP,z+9.3,PLAS,SAND);ragged(m,up,z+9.2,7.4,BLK,(.98,.9,.77),1.4,jag=1.1,fill=z+15.4,batter=.2)
        for k in range(46):a=R(0,6.28);r=R(24,31);X,Y=x+r*math.cos(a),y+r*math.sin(a);g=R(.5,1.5);rock(m,X,Y,gz(X,Y)-.2,(g*1.5,g,g*.8),R(0,6.3))
    so.append((lowr,14));return m,so,(-10200.,-8300.),2.,[]
def fence_iron(m,line,h=2.6,bar=.32):
    p=dens(line,3.)
    for i,q in enumerate(p):m.box(q[0],q[1],gz(*q)-.2,.09,.09,h+.35,0,BRNZ,(1.6,.9,.5))
    for a,b in zip(p[:-1],p[1:]):
        za,zb=gz(*a),gz(*b);fr,L=fr_edge(a,b,0);u=fr[1].copy();k=(zb-za)/L
        for y in(.25,h-.15):
            v=np.array([[0,za+y,0],[L,zb+y,0],[L,zb+y+.05,0],[0,za+y+.05,0]]);P=np.array([fr[0]+u*q[0]+np.array([0,0,q[1]]) for q in v]);m.add(P,fr[3],[[0,1,2],[0,2,3]],BRNZ,(1.5,.85,.48));m.add(P,-fr[3],[[0,2,1],[0,3,2]],BRNZ,(1.5,.85,.48))
        for i in range(int(L/bar)):
            x=(i+.5)*bar;z=za+k*x;P=np.array([fr[0]+u*q[0]+np.array([0,0,q[1]]) for q in((x-.013,z+.05),(x+.013,z+.05),(x+.013,z+h+.12),(x-.013,z+h+.12))]);m.add(P,fr[3],[[0,1,2],[0,2,3]],BRNZ,(1.4,.8,.46));m.add(P,-fr[3],[[0,2,1],[0,3,2]],BRNZ,(1.4,.8,.46))
def ropes(m,line,step=2.7,h=.88,so=None,chain=True):
    "squat limestone posts with a sagging rope, the barrier used all over the site"
    p=dens(line,step);col=(1.18,1.08,.92)
    for q in p:m.box(q[0],q[1],gz(*q)-.25,.20,.20,h+.25,0.,STONE,col);m.box(q[0],q[1],gz(*q)+h,.13,.13,.05,0.,STONE,col)
    if so is not None:so.extend([(LineString([a,b]).buffer(.17,cap_style='flat'),1) for a,b in zip(p[:-1],p[1:])] if chain else [(Point(*q).buffer(.16,1),1) for q in p])
    if not chain:return
    for a,b in zip(p[:-1],p[1:]):
        fr,L=fr_edge(a,b,0);za,zb=gz(*a)+h-.13,gz(*b)+h-.13
        for y0 in(0.,):
            t=np.linspace(0,1,6);z=za+(zb-za)*t-.17*(1-(2*t-1)**2)-y0;w=.022
            for i in range(5):
                q=[(t[i]*L,z[i]-w),(t[i+1]*L,z[i+1]-w),(t[i+1]*L,z[i+1]+w),(t[i]*L,z[i]+w)];P=np.array([fr[0]+fr[1]*u+np.array([0,0,v]) for u,v in q]);m.add(P,fr[3],[[0,1,2],[0,2,3]],CLOTH,(.42,.33,.22));m.add(P,-fr[3],[[0,2,1],[0,3,2]],CLOTH,(.42,.33,.22))
def lowwall(m,so,line,h=.75,th=.45,col=(1.02,.95,.82),top=(1.15,1.07,.94)):
    p=dens(line,4.)
    for a,b in zip(p[:-1],p[1:]):
        za,zb=gz(*a),gz(*b);fr,L=fr_edge(a,b,0);n=fr[3]*th/2;u=fr[1]
        A=[np.array([*q[:2],0.])+n*s+np.array([0,0,z]) for q,z in((a,za-.5),(b,zb-.5),(b,zb+h),(a,za+h)) for s in(1,)];B=[v-2*n for v in A];m.add(A,fr[3],[[0,1,2],[0,2,3]],STONE,col);m.add(B,-fr[3],[[0,2,1],[0,3,2]],STONE,col);m.add([A[3],A[2],B[2],B[3]],[0,0,1.],[[0,1,2],[0,2,3]],STONE,top)
        so.append((LineString([a,b]).buffer(th/2,cap_style='flat'),h))
def sphinx_court(lo=False):
    m=M();so=[];P=PIT;W=lambda l,z0,z1,**k:(so.append((LineString(l).buffer(.45,cap_style='flat'),2.5)),None if lo else cliff(m,l,z0,z1,**k))
    F0=lambda x,y:.15
    # quarry faces round the Sphinx: west, north (a low shelf), south under the causeway
    W([(-10019,-8192.5),P[0]],F0,lambda x,y:gz(-10024.5,y)+.05,ledge=4.6,seed=3,col=(1.08,1.02,.92),rough=.45);W([P[0],P[1]],F0,lambda x,y:gz(x,-8147)+.05,ledge=5.,seed=4,col=(1.10,1.04,.93),rough=.5)
    caz=lambda x:float(np.interp(x,[c[0] for c in CAUSE],CAUSZ))
    W([P[2],P[3]],F0,lambda x,y:caz(x)-.05,ledge=1.9,seed=5,col=(1.05,.99,.88),rough=.35)
    # modern retaining wall on the north
    nw=[(-10019.5,-8138.8),(-9917,-8138.8)]
    p=dens(nw,6)
    for a,b in zip(p[:-1],p[1:]):
        s=LineString([a,b]).buffer(.45,cap_style='flat');zt=gz(a[0],-8133)+.55;m.prism(s,1.,zt,STONE,(.72,.62,.50));so.append((s,4))
    lowwall(m,so,[(-10020,-8184),(-10020,-8096)],1.5,.6)
    # causeway: two raised pavements and the way between them
    l=LineString([(-10016,-8195.3),(-9926,-8216.2)]);d=np.array([90,-20.9])/np.hypot(90,20.9);nn=np.array([-d[1],d[0]])
    for s,w0,w1 in((1,1.5,5.2),(-1,1.5,5.4)):
        A0,A1=np.array(l.coords[0]),np.array(l.coords[1]);za,zb=caz(A0[0]),caz(A1[0])
        def slope(w0,w1,h,t0,t1,kd,cl):
            q=[A0+d*l.length*t+nn*s*w for t,w in((t0,w0),(t1,w0),(t1,w1),(t0,w1))];Z=[za+(zb-za)*t+h for t in(t0,t1,t1,t0)];ar=Polygon(q).exterior.is_ccw;ix=[0,1,2,3] if ar else [3,2,1,0];V=np.array([[*q[i],Z[i]] for i in ix]);m.add(V,[0,0,1.],[[0,1,2],[0,2,3]],PAVE,(1.16,1.08,.94))
            for i in range(4):a_,b_=V[i],V[(i+1)%4];W=np.array([a_-[0,0,h+1.6],b_-[0,0,h+1.6],b_,a_]);n_=np.cross(W[1]-W[0],W[3]-W[0]);m.add(W,n_/np.linalg.norm(n_),[[0,1,2],[0,2,3]],kd,cl)
        slope(w0,w1,.92,0,1,BLK,(1.12,1.05,.92))
        if not lo:
            for t0,t1 in((.03,.40),(.42,.70),(.72,.97)):slope(w0+.45,w1-.45,1.08,t0,t1,BLK,(1.18,1.10,.96))
        so.append((Polygon([A0+nn*s*w0,A1+nn*s*w0,A1+nn*s*w1,A0+nn*s*w1]).buffer(0),1))
    if not lo:
        fence_iron(m,[np.array(l.coords[0])+nn*-6.2,np.array(l.coords[1])+nn*-6.2]);ropes(m,[np.array(l.coords[0])+nn*5.05,np.array(l.coords[1])+nn*5.05],so=so);ropes(m,[(-10021,-8143),(-9930,-8143)],so=so)
    # Sphinx temple: huge weathered core blocks
    x0,y0,x1,y1=-9924,-8203,-9880,-8152;z=.2
    if lo:
        for q in(box(x0,y0,x0+4,y1),box(x1-4,y0,x1,y1),box(x0,y0,x1,y0+4),box(x0,y1-4,x1,y1)):m.prism(q,z-1,z+4.2,ROCK,(.96,.88,.76))
    else:
        def run(a,b,th,h0,h1,ln=3.6):
            a,b=np.array(a,float),np.array(b,float);L=np.hypot(*(b-a));u=(b-a)/L;x=0
            Hs=[h0+(h1-h0)*(.5+.5*math.sin(i*1.7+a[0]+a[1]*.3+math.sin(i*.6)*2)) for i in range(40)];hc=1.55;k=0
            while k*hc<h1:   # course by course, each split differently, the upper ones only where the wall still stands
                x=R(-1.2,0) if k else 0.
                while x<L-.5:
                    w=min(R(ln*.55,ln*1.3),L-x);xa=max(0.,x);w2=x+w-xa;hh=Hs[int((xa+w2/2)/3.2)%40];x+=w
                    if w2<.7 or hh<k*hc+.5:continue
                    c=a+u*(xa+w2/2);rock(m,c[0]+R(-.18,.18),c[1]+R(-.18,.18),z+k*hc-.12,(w2*R(.95,1.),th*R(.84,1.03),min(hc,hh-k*hc)+.12+R(-.1,.1)),math.atan2(u[1],u[0])+R(-.02,.02),cl=(1.02,.95,.83),wob=.05)
                k+=1
            so.append((LineString([a,b]).buffer(th/2,cap_style='flat'),(h0+h1)/2))
        run((x0+1.8,y0),(x0+1.8,y1),3.6,3.2,5.6);run((x1-2.2,y0),(x1-2.2,y0+20),4.2,1.6,4.8);run((x1-2.2,y0+26),(x1-2.2,y1),4.2,1.6,4.4);run((x0+4,y0+1.9),(x1-4,y0+1.9),3.6,3.5,6.);run((x0+4,y1-1.9),(x1-4,y1-1.9),3.6,1.4,3.6)
        for i in range(6):
            for s in(-1,1):
                for k,off in enumerate((9.,14.5)):
                    if rg.random()<.86:X,Y=x0+9+i*5.1,(y0+y1)/2+s*off;h=R(1.2,3.6);rock(m,X,Y,z,(2.6,2.1,h),R(-.05,.05),cl=(.98,.90,.77));so.append((Bx(X-1.3,Y-1.05,X+1.3,Y+1.05),h))
        m.flat(box(x0+3.6,y0+3.6,x1-4,y1-3.6),UP,z+.06,PAVE,(1.0,.95,.86))
    # Valley temple of Khafre: a block of masonry with a T-shaped hall of granite pillars, open to the sky
    x0,y0,x1,y1=-9924,-8257.5,-9879.5,-8212.5;z=.2;O=box(x0,y0,x1,y1);cy=(y0+y1)/2
    ante=box(x1-10.6,cy-13,x1-7.4,cy+13);tr=box(x1-20.5,cy-12.6,x1-13.4,cy+12.6);st=box(x0+7.2,cy-5.2,x1-20.4,cy+5.2);ps=shapely.union_all([box(x1-14,cy-1,x1-10,cy+1),box(x1-8,cy-9.6,x1+1,cy-7.6),box(x1-8,cy+7.6,x1+1,cy+9.6)]);I=shapely.union_all([ante,tr,st,ps]);wall=O.difference(I)
    if lo:m.prism(wall,z-1,z+8.4,ROCK,(.98,.9,.78))
    else:
        zt=z+7.4;m.rim(O,UP,z-1,zt,BLK,(.98,.90,.77));m.rim(I,UP,z,zt-1.4,GRAN,(1.05,1.16,1.14),inward=True);m.rim(I,UP,zt-1.4,zt,ROCK,(1.0,.92,.8),inward=True);m.flat(wall,UP,zt,ROCK,(1.05,.98,.86));m.flat(I,UP,z+.08,ALAB,(1.05,1.0,.92))
        for q in polys(wall.buffer(-1.3)):   # the great core blocks still lying on the walls
            for k in range(int(q.area/7)):
                X,Y=R(x0,x1),R(y0,y1)
                if q.contains(Point(X,Y)):rock(m,X,Y,zt-.1,(R(2.2,4.2),R(1.5,2.4),R(.7,2.6)),rg.choice([0,math.pi/2]),cl=(1.0,.92,.79),wob=.09)
        for X in(x1-17.,):
            for i in range(6):m.box(X,cy-10.4+i*4.16,z,1.05,1.05,4.3,0,GRAN,(1.10,1.22,1.20))
            m.prism(box(X-.55,cy-11,X+.55,cy+11),z+4.3,z+5.45,GRAN,(1.06,1.18,1.16))
        for s in(-1,1):
            for i in range(5):m.box(x1-22.6-i*3.7,cy+s*1.9,z,1.05,1.05,4.3,0,GRAN,(1.10,1.22,1.20))
            m.prism(box(x0+7.4,cy+s*1.9-.55,x1-20.6,cy+s*1.9+.55),z+4.3,z+5.45,GRAN,(1.06,1.18,1.16))
        for s in(-1,1):X=x1+6.;[rock(m,X,cy+s*8.6+d*3,z-.05,(2.6,1.3,.9),0) for d in(-1,1)]
    so.append((O,9))
    # New Kingdom temple of Amenhotep II: mud-brick stumps
    c=(-9918.5,-8134.5)
    for a,b,w,h in((0,0,24,0),):
        for t in(box(-12,-12,12,-10.6),box(-12,10.6,12,12),box(-12,-12,-10.6,12),box(10.6,-12,12,12),box(-4,-10,-3,10),box(3,-10,4,3),box(-10,2,3,3)):
            q=af.translate(af.rotate(t,40,origin=(0,0)),*c);zz=min(gz(*k) for k in q.exterior.coords);m.prism(orp(q),zz-1.,zz+(1.6 if lo else R(.9,2.)),PLAS,(.86,.68,.50));so.append((q,1.5))
    # terrace in front with the rows of seats for the sound and light show
    T=box(-9812,-8284,-9774,-8207);z=.35;m.prism(T,-.5,z+.28,CONC,(1.2,1.14,1.02),tmat=PAVE);so.append((box(-9812.3,-8284,-9811.7,-8207),.6))
    if not lo:
        for i in range(9):
            for j in range(4):
                X=-9808+i*3.5;Y=-8274+j*17.5
                for k in range(7):m.box(X,Y+k*1.7,z+.28,.42,1.5,.44,0,PLAS,(1.4,1.36,1.3))
        lowwall(m,so,[(-9866,-8290),(-9864,-8206)],.6);ropes(m,[(-9870,-8205),(-9870,-8150),(-9902,-8143)],so=so)
    for q,h in((box(-9767,-8252,-9746,-8222),4.4),(box(-9767,-8282,-9746,-8255),4.4)):pav(m,so,q,h,lo)
    return m,so,(-9930.,-8190.),-6.,[]
def pav(m,so,q,h,lo,col=(1.18,1.10,.96),canopy=True):
    "a low modern service building: pale stone, deep openings, flat timber canopy"
    q=orp(q);z=min(gz(*c) for c in q.exterior.coords)
    for a,b in edges(q):
        fr,L=fr_edge(a,b,z);n=max(1,int(L/4.2));m.face(rect(0,-.8,L,h),fr,PLAS,col,[] if lo else [(rect((i+.5)*L/n-1.35,.05,(i+.5)*L/n+1.35,2.7),.35,GLASS) for i in range(n)])
    m.flat(q,UP,z+h-.35,PLAS,col);m.extr(q.difference(q.buffer(-.25,join_style='mitre')),UP,z+h-.4,z+h,PLAS,col);so.append((q,h))
    if canopy and not lo:c=q.buffer(1.8,join_style='mitre');m.extr(c.difference(q),UP,z+3.0,z+3.16,CLOTH,(0.400,0.284,0.179),bottom_ok) if False else m.extr(c.difference(q),UP,z+3.0,z+3.16,CLOTH,(0.400,0.284,0.179))
def shelter(m,so,x,y,a,n=3,lo=False):
    "bus stop: slim steel posts, a flat timber lattice roof, benches and a map board"
    z=gz(x,y);F=lambda u,v:(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a));W=4.*n;pl=lambda b:orp(Polygon([F(*c) for c in b.exterior.coords[:-1]]))
    m.prism(pl(box(-W/2,-2,W/2,2)),z-.5,z+.16,PAVE,(1.15,1.08,.96));roof=box(-W/2-.4,-2.3,W/2+.4,2.3)
    if lo:m.prism(pl(roof),z+3.0,z+3.25,CLOTH,(0.375,0.263,0.162),bottom=True);return
    sl=shapely.union_all([box(-W/2-.4,-2.3+i*.42,W/2+.4,-2.3+i*.42+.12) for i in range(11)]+[box(-W/2-.4+i*(W+.8)/(n*3),-2.3,-W/2-.4+i*(W+.8)/(n*3)+.14,2.3) for i in range(n*3)]+[roof.difference(roof.buffer(-.16,join_style='mitre'))]);m.extr(pl(roof).intersection(shapely.union_all([Polygon([F(*c) for c in g.exterior.coords[:-1]],[[F(*c) for c in i.coords[:-1]] for i in g.interiors]) for g in polys(sl)])),UP,z+3.0,z+3.2,CLOTH,(0.400,0.273,0.170))
    for i in range(n+1):
        for v in(-1.7,1.7):c=F(-W/2+.2+i*(W-.4)/n,v);m.box(*c,z,.12,.12,3.0,a,LEAD,(.55,.55,.55));so.append((Point(c).buffer(.12,2),3))
    for i in range(n):c=F(-W/2+(i+.5)*W/n,1.2);m.box(*c,z+.55,2.2,.45,.07,a,CLOTH,(0.425,0.294,0.179));m.box(*F(-W/2+(i+.5)*W/n-.8,1.2),z+.16,.08,.4,.4,a,LEAD);m.box(*F(-W/2+(i+.5)*W/n+.8,1.2),z+.16,.08,.4,.4,a,LEAD);so.append((pl(box(-W/2+(i+.5)*W/n-1.1,.95,-W/2+(i+.5)*W/n+1.1,1.45)),1))
    sign(m,so,*F(W/2+1.1,-1.),a,1.2,2.)
def sign(m,so,x,y,a,w=1.1,h=1.9):
    "an information board: rusty steel upright, cream panel with lines of text and a plan"
    z=gz(x,y);m.box(x,y,z-.2,w+.12,.10,h+.26,a,BRNZ,(1.5,.95,.6));u=np.array([math.cos(a),math.sin(a),0.]);n=np.array([-u[1],u[0],0.])
    for s in(1,-1):
        fr=(np.array([x,y,z])+n*s*.052-u*s*w/2,u*s,np.array([0,0,1.]),n*s);fr=(fr[0],fr[1],fr[2],fr[3]) if np.dot(np.cross(fr[1],fr[2]),fr[3])>0 else (np.array([x,y,z])+n*s*.052+u*s*w/2,-u*s,np.array([0,0,1.]),n*s);m.flat(rect(.05,.5,w-.05,h-.05),fr,.004,PLAS,(1.55,1.5,1.4));m.flat(rect(.14,h*.62,w-.14,h-.2),fr,.008,PLAS,(.9,.72,.45))
        for i in range(6):m.flat(rect(.14,.62+i*.085,w-.14-R(0,.35),.645+i*.085),fr,.008,CLOTH,(.2,.18,.16))
    so.append((af.rotate(Bx(x-w/2,y-.1,x+w/2,y+.1),a,origin=(x,y),use_radians=True),2))
def stall(m,so,x,y,a,k,lo=False):
    "souvenir table under a parasol or a cloth awning: little pyramids, scarves, papyrus"
    z=gz(x,y);F=lambda u,v:(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a));HU=[(.23,.045,.04),(.05,.075,.16),(.34,.235,.095),(.05,.12,.09),(.17,.09,.05),(.50,.46,.38)];HC=[(.52,.47,.38),(.15,.23,.32),(.46,.42,.34),(.27,.09,.06)]
    m.box(x,y,z,2.4,.9,.74,a,CLOTH,HU[k%5]);so.append((af.rotate(Bx(x-1.2,y-.45,x+1.2,y+.45),a,origin=(x,y),use_radians=True),1))
    for s in(-1.15,1.15):
        for v in(-.6,.75):m.box(*F(s,v),z,.05,.05,2.25,a,CLOTH,(0.300,0.199,0.119))
    c=HC[(k*3+1)%4];p=[(*F(-1.4,-.95),z+2.2),(*F(1.4,-.95),z+2.2),(*F(1.4,1.05),z+2.5),(*F(-1.4,1.05),z+2.5)];v=np.array(p);n=np.cross(v[1]-v[0],v[2]-v[0]);n/=np.linalg.norm(n);m.add(v,n,[[0,1,2],[0,2,3]],CLOTH,c);m.add(v,-n,[[0,2,1],[0,3,2]],CLOTH,c)
    if lo:return
    for i in range(13):
        u,v_=R(-1.05,1.05),R(-.32,.32);r=R(.05,.13);q=F(u,v_);t=rg.integers(3)
        if t<2:m.lathe(*q,z+.74,[(r,0),(.004,r*1.25)],4,[STONE,GRAN,GILT][rg.integers(3)],(1.1,1.,.85),smooth=False,cap=False)
        else:m.box(*q,z+.74,.09,.09,R(.12,.26),a,[ALAB,GRAN,GILT][rg.integers(3)],(1.,.95,.85))
    for i in range(8):q=F(-1.1+i*.3,.98);c=HU[rg.integers(6)];l=R(.7,1.3);fr=(np.array([*q,z]),np.array([math.cos(a),math.sin(a),0.]),np.array([0,0,1.]),np.array([math.sin(a),-math.cos(a),0.]));m.extr(rect(-.12,2.3-l,.12,2.36),fr,-.01,.01,CLOTH,c)
def khafre_e(lo=False):
    m=M();so=[];b=KHAFRE[3]
    # rock-cut north and west walls of the terrace
    so+=[(LineString(l).buffer(.5,cap_style='flat'),3) for l in([(-10774.6,-7944.2),(-10600,-7944.2)],[(-10774.2,-8225),(-10774.2,-7944)])]
    if not lo:
        up=lambda x,y:max(b+.2,gz(x,-7936.5)+.1);cliff(m,[(-10774.6,-7944.2),(-10552,-7944.2)],lambda x,y:b-.3,up,ledge=6.,seed=9,rough=.22,beds=1.1,col=(1.02,.95,.82))
        upw=lambda x,y:max(b+.2,gz(-10783,y)+.1);cliff(m,[(-10774.2,-8236),(-10774.2,-7944)],lambda x,y:b-.3,upw,ledge=6.,seed=10,rough=.22,beds=1.1,col=(1.0,.93,.80))
        # stumps of the bed rock where the builders lifted out their blocks, in a grid
        for i in range(24):
            for j in range(7):
                X,Y=-10771+i*5.6,-7948.5-j*3.6
                if X>-10742-0 and Y<-7976 or rg.random()<.10+.02*i:continue
                w,l=4.7*R(.9,1.),2.9*R(.9,1.);m.prism(Bx(X,Y-l,X+w,Y),b-.3,b+R(.10,.34),ROCK,(1.08,1.0,.88),tmat=PAVE)
        for j in range(30):
            for i in range(5):
                X,Y=-10772+i*5.6,-7978-j*7.4
                if rg.random()<.30+.01*j:continue
                m.prism(Bx(X,Y-6.6,X+4.8,Y),b-.3,b+R(.08,.3),ROCK,(1.08,1.0,.88),tmat=PAVE)
    # mortuary temple
    z=b-.6;x0,y0,x1,y1=-10510,-8113,-10400,-8066
    def wl(p,h,c=(.96,.88,.75)):
        p=orp(p);zz=z if p.centroid.x<-10440 else z-.6
        if lo:m.prism(p,zz-1,zz+h,ROCK,c)
        else:
            bx0,by0,bx1,by1=p.bounds;ln=bx1-bx0>by1-by0;L=max(bx1-bx0,by1-by0);th=min(bx1-bx0,by1-by0);x=0
            while x<L-.5:
                w=min(R(2.6,5.4),L-x);X,Y=((bx0+x+w/2,(by0+by1)/2) if ln else ((bx0+bx1)/2,by0+x+w/2));H=h*R(.55,1.1);n=max(1,round(H/1.5))
                for k in range(n):rock(m,X+R(-.1,.1),Y+R(-.1,.1),zz-.3+k*H/n,(w*.99,th*R(.9,1.02),H/n+.32),0 if ln else math.pi/2,cl=c,wob=.07)
                x+=w
        so.append((p,h))
    for q,h in((box(-10462,-8111,-10404,-8106.5),4.8),(box(-10462,-8072.5,-10404,-8068),4.2),(box(-10407,-8108,-10402,-8070),5.6),(box(-10462,-8108,-10457,-8094),5.2),(box(-10462,-8086,-10457,-8070),4.4),(box(-10445,-8100,-10441,-8079),3.2),(box(-10432,-8102,-10419,-8098),3.0),(box(-10432,-8081,-10419,-8077),3.4),(box(-10508,-8110,-10462,-8107.5),2.0),(box(-10508,-8071,-10462,-8068.5),1.8),(box(-10486,-8106,-10483.5,-8072),2.2),(box(-10508,-8106,-10505.5,-8072),1.6)):wl(q,h)
    if not lo:
        for i in range(9):
            for s in(-1,1):X=-10481+i*2.6;m.box(X,-8089.5+s*8.5,z-.1,1.1,1.1,R(.4,1.2),0,GRAN,(1.06,1.18,1.16))
        for k in range(150):   # fallen core blocks round the temple and along the pyramid
            X,Y=R(-10520,-10392),R(-8126,-8054);g=R(.5,1.7)
            if min(abs(Y+8113),abs(Y+8066))<9:rock(m,X,Y,gz(X,Y)-.2,(g*1.5,g,g*.8),R(0,6.3))
        for k in range(190):
            e=rg.integers(4);t=R(-107,107);o=107.6+abs(rg.normal())*6+.5;X,Y=[(t,o),(t,-o),(o,t),(-o,t)][e];X+=KHAFRE[0];Y+=KHAFRE[1];g=R(.35,1.35);rock(m,X,Y,gz(X,Y)-.18,(g*1.4,g,g*.8),R(0,6.3),mat=GRAN if rg.random()<.12 else ROCK)
    # small satellite pyramid on the south, almost gone
    q=box(-10643,-8245,-10621,-8223);zz=gz(-10632,-8234);(m.prism(q,zz-1,zz+2.2,ROCK) if lo else ragged(m,q,zz,2.8,BLK,(1.,.92,.8),2.5,jag=1.2,fill=zz+1.6));so.append((q,2))
    if not lo:ropes(m,[(-10518,-7976),(-10640,-7976)],so=so);sign(m,so,-10512,-7970,.3);sign(m,so,-10515,-8052,1.2)
    return m,so,(-10590.,-8090.),30.,[]
def menk_e(lo=False):
    m=M();so=[];b=MENK[3];z=b-.1;x0,y0,x1,y1=-10803,-8499,-10751,-8449
    def wl(q,h,mat=ROCK,c=(1.0,.92,.79)):
        bx0,by0,bx1,by1=q.bounds;ln=bx1-bx0>by1-by0;L=max(bx1-bx0,by1-by0);th=min(bx1-bx0,by1-by0)
        if lo:m.prism(q,z-1,z+h,mat,c);so.append((q,h));return
        x=0
        while x<L-.5:
            w=min(R(2.4,5.),L-x);X,Y=((bx0+x+w/2,(by0+by1)/2) if ln else ((bx0+bx1)/2,by0+x+w/2));H=h*R(.6,1.1);n=max(1,round(H/1.4))
            for k in range(n):rock(m,X,Y,z-.3+k*H/n,(w*.99,th*R(.92,1.02),H/n+.32),0 if ln else math.pi/2,mat=mat,cl=c,wob=.06)
            x+=w
        so.append((q,h))
    for q,h in((box(x0,y1-3.6,x1,y1),4.4),(box(x0,y0,x1,y0+3.6),4.8),(box(x1-3.6,y0+3,x1,y0+21),4.),(box(x1-3.6,y1-21,x1,y1-3),3.8),(box(x0,y0+3,x0+3.6,y0+19),4.6),(box(x0,y1-19,x0+3.6,y1-3),4.4),(box(x0-13,-8480,x0,-8477),2.4),(box(x0-13,-8471,x0,-8468),2.2)):wl(q,h)
    if not lo:
        for s in(-1,1):
            for i in range(6):m.box(x0+13+i*5,-8474+s*14,z,1.1,1.1,R(.5,1.8),0,GRAN,(1.1,1.2,1.2))
        # causeway walls running east
        for s in(-1,1):lowwall(m,so,[(x1+1,-8480+s*3.4),(-10560,-8480+s*3.4)],1.1,1.6)
        # granite casing blocks tumbled round the foot, thickest on the north and west
        for k in range(330):
            e=rg.choice(4,p=[.38,.24,.10,.28]);t=R(-54,54);o=52.6+abs(rg.normal())*6.5;X,Y=[(t,o),(t,-o),(o,t),(-o,t)][e];X+=MENK[0];Y+=MENK[1]
            if e==0 and abs(X-MENK[0]-2)<6:continue
            g=R(.5,1.45);gr=rg.random()<.45;rock(m,X,Y,gz(X,Y)-.2+(.5 if o<56 and rg.random()<.4 else 0),(g*1.55,g*1.05,g*.85),R(0,6.3),mat=GRAN if gr else ROCK,cl=(1.12,1.30,1.30) if gr else (1.05,.98,.86))
            if g>.8:so.append((Point(X,Y).buffer(g*.62,2),1))
        # wooden stair and landing to the entrance
        X=MENK[0]+2;Y=MENK[1]+51.7
        for i in range(12):m.box(X-7+i*.55,Y+3.2,b+.15+i*.28,.5,1.7,.07,0,CLOTH,(0.375,0.252,0.153))
        m.box(X+1.6,Y+2.2,b+3.45,4.6,3.8,.1,0,CLOTH,(0.375,0.252,0.153))
        for a_ in(-.6,3.8):
            for v in(.5,3.9):m.box(X+a_,Y+v,b-.2,.12,.12,4.7,0,CLOTH,(0.325,0.221,0.128))
        ropes(m,[(-10926,-8412),(-10890,-8412)],so=so);ropes(m,[(-10850,-8412),(-10815,-8412)],so=so);sign(m,so,-10886,-8410,.1)
        # debris round the queens' pyramids
        for (cx,cy,s) in((-10868.4,-8577.6,34.7),(-10916,-8576.7,31.2),(-10961.3,-8578.2,28.4)):
            for k in range(70):
                a=R(0,6.28);r=s/2/max(abs(math.cos(a)),abs(math.sin(a)))+abs(rg.normal())*3.4+.3;X,Y=cx+r*math.cos(a),cy+r*math.sin(a);g=R(.4,1.3);rock(m,X,Y,gz(X,Y)-.2,(g*1.4,g,g*.8),R(0,6.3))
    tombs(m,so,INB(-10960,-8740,-10480,-8400),lo);return m,so,(-10840.,-8500.),30.,[]
def khufu_n(lo=False):
    "north side of the Great Pyramid: entrances, casing stones, pavement; boat pits and the mast on top"
    m=M();so=[];x,y,s,b=KHUFU;H0=146.6;fy=lambda h:y+(s/2)*(1-h/H0)-2.1
    ex=x+7.3;hz=16.2;Y=fy(hz+2)-2.7;fr=(np.array([ex,Y,b+hz]),np.array([-1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]));T1=(1.18,1.08,.93)
    # two pairs of great gable stones leaning together
    for q,d,t in((0.,0.,1.),(3.35,-.55,1.05)):
        for sg in(-1,1):m.extr(Polygon([(0,4.6+q),(0,8.0+q),(sg*5.0,4.1+q),(sg*5.0,.7+q)] if q else [(0,4.6),(0,8.0),(sg*4.3,4.75),(sg*4.3,1.3)]).buffer(-.03,join_style='mitre'),fr,-5.,d,ROCK,(T1[0]*t,T1[1]*t,T1[2]*t))
    m.extr(Polygon([(-3.2,0),(3.2,0),(3.2,2.2),(0,4.55),(-3.2,2.2)]),fr,-5.,-1.6,CLOTH,DARK);m.extr(rect(-3.2,0,3.2,1.7),fr,-1.7,-1.1,ROCK,(1.08,1.,.88))
    for q in((-6.2,0,-3.3,3.),(3.3,0,6.4,2.6),(-6.4,3.1,-4.6,6.2),(4.7,2.7,6.5,6.)):m.extr(rect(*q),fr,-4.,-.5+R(-.3,.4),ROCK,(T1[0]*.95,T1[1]*.93,T1[2]*.9))
    # al-Ma'mun's forced tunnel, where visitors go in
    f2=(np.array([x-.2,fy(8)-.55,b+6.35]),fr[1],fr[2],fr[3]);m.extr(arch(0,1.7,0,2.7,'round',7),f2,-2.,-.75,CLOTH,DARK)
    if not lo:
        # the climb: modern steps set into the courses, from the east side up to the tunnel
        for i in range(20):t=i/19;m.box(x+13-t*11.5,fy(6.2*t)+1.35+.6*(1-t),b-.2,.75,1.5,6.2*t+.35,0,STONE,(1.15,1.07,.93))
        m.box(x+.2,fy(6.4)+1.1,b+4.6,3.8,2.2,1.72,0,STONE,(1.12,1.04,.9))
        # last casing stones on their pavement, middle of the north side
        g=y+s/2;k=0;X=x-16.
        while X<x+13:
            w=R(1.2,2.1);hh=1.49;fr3=(np.array([X,g-2.,b+.45]),np.array([0,1.,0]),np.array([0,0,1.]),np.array([1.,0,0]));m.extr(Polygon([(-1.,0),(2.,0),(2.-hh/1.273,hh),(-1.,hh)]),fr3,.012,w-.012,PLAS,(1.52,1.40,1.18));X+=w
        # limestone pavement, broken and uneven, round all four sides
        for e in range(4):
            t=-s/2-6
            while t<s/2+6:
                w=R(1.6,3.4)
                for r in range(3):
                    if rg.random()<(.10+.24*r if e==0 else .35+.2*r):continue
                    d=R(1.3,2.3);o=s/2-1.2+r*2.35;q=[Bx(t,o,t+w-.04,o+d),Bx(t,-o-d,t+w-.04,-o),Bx(o,t,o+d,t+w-.04),Bx(-o-d,t,-o,t+w-.04)][e];m.prism(af.translate(q,x,y),b-.4,b+(.42 if r==0 and e==0 else R(.06,.30)),ROCK,(1.18,1.10,.97),tmat=PAVE)
                t+=w
        for k in range(110):
            e=rg.integers(4);t=R(-118,118);o=117.5+abs(rg.normal())*5;X,Y=[(t,o),(t,-o),(o,t),(-o,t)][e]
            if e==0 and abs(t)<34 :continue
            g=R(.35,1.2);rock(m,x+X,y+Y,b-.15,(g*1.4,g,g*.8),R(0,6.3))
        ropes(m,[(-10424,-7606),(-10312,-7606)],so=so);ropes(m,[(-10286,-7606),(-10180,-7606)],so=so);ropes(m,[(-10422,-7612),(-10422,-7866)],so=so);ropes(m,[(-10417,-7871),(-10190,-7871)],so=so);sign(m,so,-10308,-7602.5,0.);sign(m,so,-10190,-7608,.6)
        for (a,c,w) in BOATS[:3]:
            l=LineString([a,c]);q=l.buffer(w/2+2.2);ropes(m,list(q.exterior.coords)[::2],2.7,.95,so=so)
        # basalt floor of the mortuary temple on the east side
        for i in range(17):
            for j in range(26):
                if rg.random()<.42+.4*(abs(j-13)>9):continue
                X_,Y_=-10176+i*1.7,-7763+j*1.75;m.prism(Bx(X_,Y_,X_+1.6,Y_+1.65),b-.5,b+R(.02,.12),PAVE,(.16,.165,.18))
    # basket over the summit: survey mast on three legs
    zt=b+138.5
    for i in range(3):
        a=i*2.094+.4;A=np.array([x+2.6*math.cos(a),y+2.6*math.sin(a),zt-.3]);B=np.array([x,y,zt+6.4]);d=B-A;u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(d,u);v/=np.linalg.norm(v)
        for k in range(4):
            p,q=[(u,v),(v,-u),(-u,-v),(-v,u)][k];m.add([A+p*.07,A+q*.07,B+q*.05,B+p*.05],(p+q)/1.414,[[0,1,2],[0,2,3]],BRNZ,(1.2,.9,.7));m.add([A+p*.07,A+q*.07,B+q*.05,B+p*.05],-(p+q)/1.414,[[0,2,1],[0,3,2]],BRNZ,(1.2,.9,.7))
    m.lathe(x,y,zt+5.8,[(.06,0),(.05,2.8)],6,BRNZ,(1.2,.9,.7))
    for a,c,w in BOATS:so.append((LineString([a,c]).buffer(w/2+1.9),1))
    return m,so,(x,-7700.),30.,[]
def visitor(lo=False):
    "the new gate on the Fayoum road: stone halls under timber canopies, coach and car park"
    m=M();so=[]
    for q,h in((box(-12334,-9262,-12292,-9218),6.4),(box(-12286,-9276,-12222,-9222),7.6),(box(-12262,-9218,-12222,-9196),5.),(box(-12395,-9266,-12342,-9240),5.4)):pav(m,so,af.rotate(q,-8),h,lo,(1.12,1.03,.88))
    z=gz(-12370,-9225);r=af.rotate(box(-12420,-9240,-12336,-9206),-8);m.extr(r.difference(shapely.union_all([af.rotate(box(-12420+i*6+1,-9239+j*6,-12420+i*6+5.4,-9234.6+j*6),-8,origin=r.centroid) for i in range(14) for j in range(6)])) if not lo else r,UP,z+7.2,z+7.7,CLOTH,(.24,.165,.10))
    for i in range(8):
        for j in range(3):c=af.rotate(Point(-12416+i*11,-9237+j*14),-8,origin=r.centroid);m.box(c.x,c.y,z-1,.35,.35,8.2,0,LEAD,(.7,.68,.65));so.append((c.buffer(.3,2),7))
    return m,so,(-12310.,-9240.),40.,[]
SVX=[(-1e9,-11300),(-11300,-10560),(-10560,-10200),(-10200,1e9)]
def services(sk):
  "stops, stalls, boards, low walls and rope lines along the visitors' way, in four parts from west to east"
  def f(lo=False):
    m=M();so=[];IN=lambda x:SVX[sk][0]<=x<SVX[sk][1]
    for x,y,a,n in((-10276,-7560,.12,4),(-10388,-7992,-.95,3),(-11134,-8236,1.57,3),(-11667,-8428,.62,4),(-9874,-8127,-.08,3),(-10948,-8318,0.05,2)):(shelter(m,so,x,y,a,n,lo) if IN(x) else None)
    px,py,pr=PANO;z=gz(px,py)
    if IN(px):
     ringp=Point(px,py).buffer(pr,12);m.extr(ringp.difference(ringp.buffer(-.55)).difference(box(px-30,py-3,px-pr+4,py+3)),UP,z-.4,z+.62,STONE,(1.1,1.02,.88));m.flat(ringp.buffer(-.5),UP,z+.05,PAVE,(1.12,1.05,.92));so+=[(q,1) for q in polys(ringp.difference(ringp.buffer(-.55)).difference(box(px-30,py-3,px-pr+4,py+3)))]
    def RL_(m,c,st,ch,so):
        q=c.intersection(box(max(SVX[sk][0],-2e4),-2e4,min(SVX[sk][1],0),0))
        for g in shapely.get_parts(q):
            if g.length>4:ropes(m,list(g.coords),st,.8,chain=ch,so=so)
    k=0
    for i in range(9):(stall if IN(-11640+i*5.2) else lambda *a:None)(m,so,-11640+i*5.2,-8461-i*1.2+.3*(i%2),math.pi-.2,k,lo);k+=1
    for i in range(5):(stall if IN(-10238+i*4.6) else lambda *a:None)(m,so,-10238+i*4.6,-7566-i*1.1,-.2,k,lo);k+=1
    for i in range(8):(stall if IN(-9912+i*6.4) else lambda *a:None)(m,so,-9912+i*6.4,-8291.5-i*.8,-.12,k,lo);k+=1
    for i in range(4):(stall if IN(-10965+i*5.) else lambda *a:None)(m,so,-10965+i*5.,-8330,.1,k,lo);k+=1
    for q,h in((box(-11232,-8074,-11222,-8050),3.4),(box(-11222,-8104,-11212,-8080),3.4),(box(-10452,-7604,-10441,-7586),3.2),(box(-10181,-7600,-10176,-7566),3.),(box(-10440,-7990,-10434,-7980),2.8)):(pav(m,so,q,h,lo) if IN(q.centroid.x) else None)
    for q in((-10405,-7990,-1.),(-11660,-8440,.7),(-10230,-7600,.1),(-9900,-8128,0.),(-10360,-8120,-.25),(-10150,-7965,-.4),(-10970,-8345,.2)):(sign(m,so,*q) if IN(q[0]) else None)
    if not lo:
        E=np.array(smooth(ROADS[2][4]));q=LineString(E)
        for off,a,b in((8.2,40,430),(-7.6,60,420)):
            l=q.parallel_offset(abs(off),'left' if off>0 else 'right');c=shapely.ops.substring(l,a,b) if hasattr(shapely,'ops') else l;RL_(m,c,3.2,off>0,so)
        w=LineString(smooth(ROADS[1][4]))
        for off,a,b in((7.8,40,560),(-7.8,60,520)):
            l=w.parallel_offset(abs(off),'left' if off>0 else 'right');c=shapely.ops.substring(l,a,b);RL_(m,c,3.4,False,so)
    return m,so,([-11640,-10950,-10380,-9950][sk],[-8480,-8200,-7900,-8100][sk]),0.,[]
  return f
import shapely.ops
def village(lo=False):
    "the wall that keeps the houses of Nazlet el-Samman apart from the antiquities"
    m=M();so=[];p=dens(VWALL,5. if not lo else 14.);H=3.4;C=(1.02,.94,.80)
    for a,b in zip(p[:-1],p[1:]):
        za,zb=gz(*a),gz(*b);z0=min(za,zb)-1.;zt=max(za,zb)+H;s=LineString([a,b]).buffer(.16,cap_style='flat');m.prism(s,z0,zt,PLAS,tuple(q*R(.95,1.04) for q in C));so.append((s,H))
        if not lo:m.box(*a,z0,.5,.5,zt-z0+.25,math.atan2(b[1]-a[1],b[0]-a[0]),PLAS,(1.08,1.,.86));s2=LineString([a,b]).buffer(.24,cap_style='flat');m.prism(s2,zt,zt+.12,PLAS,(1.12,1.04,.9),bottom=True)
    # the cemetery's own wall, then the car park side
    q=[(-10040,-8520),(-10032,-8478),(-9990,-8412),(-9955,-8391),(-9870,-8386),(-9800,-8392),(-9778,-8420)]
    pp=dens(q,5.)
    for a,b in zip(pp[:-1],pp[1:]):
        za,zb=gz(*a),gz(*b);s=LineString([a,b]).buffer(.16,cap_style='flat');m.prism(s,min(za,zb)-1,max(za,zb)+2.3,PLAS,C);so.append((s,2.3))
    return m,so,(-9900.,-8000.),-6.,[]
def sphinx2(lo=False):
    exec(open('plateau_sphinx.py').read(),globals());cx,cy=SPH;z=.2;m=M();m.join(SPHINX2(lo),None,(cx,cy,z))
    so=[(orp(Polygon([(cx+a,cy+b) for a,b in((-35.6,5.2),(-31,7.7),(-24.6,9.4),(-6.8,9.3),(-5.4,7.4),(36.4,7.0),(36.4,-7.0),(-5.4,-7.4),(-6.8,-9.3),(-24,-9.4),(-32,-8.2),(-37,-2))])),20)]
    # the dream stela between the paws, round-topped granite, in its little chapel of low walls
    E=lambda x:(np.array([x,cy,z]),np.array([0,1.,0]),np.array([0,0,1.]),np.array([1.,0,0]));p=Polygon([(-1.09,0),(1.09,0),(1.09,3.2)]+[(1.09*math.cos(t),3.2+.4*math.sin(t)) for t in np.linspace(.35,math.pi-.35,3 if lo else 11)]+[(-1.09,3.2)]);m.extr(p,E(cx+20.4),-.35,.35,GRAN,(.92,.84,.80));m.prism(Bx(cx+17,cy-2.5,cx+31,cy+2.5),z-.2,z+.3,PAVE,(1.05,.98,.88))
    for y in(-1,1):m.prism(Bx(cx+18.6,cy+y*1.95-.45,cx+20.6,cy+y*1.95+.45),z,z+2.3,28 if not lo else 28,(.95,.82,.62));m.prism(Bx(cx+20.6,cy+y*2.2-.25,cx+25,cy+y*2.2+.25),z,z+1.1,28,(1.0,.88,.68))
    m.box(cx+27.2,cy,z,1.5,1.5,.5,0,GRAN,(1.1,1.,.98));m.box(cx+27.2,cy,z+.5,.95,.95,.75,0,GRAN,(1.1,1.,.98));return m,so,(cx,cy),z,[]
REG=dict(pl_sphinx=('The Great Sphinx',sphinx2,dict(mx=0,R=6.)),**{f'pl_west{i}':('Western cemetery',west(i),dict(mx=0,R=3.)) for i in range(5)},pl_east=('Eastern cemetery',east,dict(mx=0,R=3.)),pl_centre=('Central field',centre,dict(mx=0,R=3.)),pl_court=('Sphinx and valley temples',sphinx_court,dict(mx=0,R=5.)),pl_khafre=('Temple of Khafre',khafre_e,dict(mx=0,R=4.)),pl_menk=('Temple of Menkaure',menk_e,dict(mx=0,R=4.)),pl_khufu=('Entrance of the Great Pyramid',khufu_n,dict(mx=0,R=4.)),pl_visit=('Giza visitor centre',visitor,dict(mx=0,R=5.)),**{f'pl_serv{i}':('Visitor stops',services(i),dict(mx=0,R=3.)) for i in range(4)},pl_wall=('Village wall',village,dict(mx=0,R=3.)))
if __name__=='__main__':
    os.makedirs('./work/work_pyr/lm',exist_ok=True)
    for k in sys.argv[1:] or REG:
        rg=np.random.default_rng(sum(map(ord,k)));nm,fn,op=REG[k];t=time.time();LEDGE.clear();hi=fn(False);led=[c.copy() for c in LEDGE];rg=np.random.default_rng(sum(map(ord,k)));lo=fn(True);m,so,c,z,clr=hi;r=dict(id=k,name=nm,near=pack(m,c,z,mx=op['mx'],R=op['R']),far=pack(lo[0],c,z,ao=False))
        pickle.dump((r,[(q,h) for q,h in so],led),open(f'./work/work_pyr/lm/{k}.pkl','wb'));print(k,'near',r['near']['nt'],len(r['near']['d'])//1000,'kB far',r['far']['nt'],len(r['far']['d'])//1000,'kB solids',len(so),f'{time.time()-t:.0f}s',flush=True)
    far=[];sol=[];led=[]
    for k in REG:
        f=f'./work/work_pyr/lm/{k}.pkl'
        if not os.path.exists(f):continue
        r,so,l_=pickle.load(open(f,'rb'));led+=l_;far.append(dict(id=r['id'],name=r['name'],r=r['near']['r'],far=r['far']));json.dump(r['near'],open(f'{S}lm_{k}.json','w'),separators=(',',':'))
        for p,h in so:
            for q in polys(p):
                q=orient(q.simplify(.06),1)
                if q.area>.02:sol.append([round(h*10),[int(v) for c in list(q.exterior.coords)[:-1] for v in(round(c[0]*10),round(c[1]*10))]])
    json.dump(dict(far=far,solid=sol,ledge=[int(round(v*100)) for q in led for c in q for v in(c[0],c[2],-c[1])]),open(S+'plateau_lm.json','w'),separators=(',',':'));print('solids',len(sol),{f:os.path.getsize(S+f)//1000 for f in sorted(os.listdir(S)) if 'pl_' in f or 'plateau' in f})
