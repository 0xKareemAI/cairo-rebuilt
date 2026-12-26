# Cairo traffic, modelled from scratch: generic bodies in the style of each period, no brand and no copied design.
#   python3 cars.py            -> site/cars.json (geometry) + cars_atlas.json (seam drawings for cars_atlas.py)
# kinds: 0 boxy 1970s-80s sedan, 1 rounded 1990s-2000s sedan, 2 small hatchback, 3 microbus, 4 tuk-tuk, 5 pickup, 6 city minibus
import json,base64,sys,struct
from carkit import *
AH=2368;SR,RR=256,128
def ell(z,a,b,k):return k*np.clip((z-a)/(b-a),0,None)**2
class Car:
    def __init__(s,name,row,L,W,H,sh=1.5):
        s.name,s.row,s.L,s.Wd,s.H,s.sh=name,row,L,W,H,sh;s.n,s.g,s.f=Bag(),Bag(),Bag();s.wn,s.wf=Bag(),Bag();s.wheels=[];s.lf,s.lr=[],[];s.seams=[];s.ids=[];s.rse=[];s.rid=[];s.Lz=L/2+.05
    def suv(s,z,y):return np.c_[np.clip((np.asarray(z)+s.Lz)/(2*s.Lz),0,1),(SR*s.row+2+np.clip(np.asarray(y)/s.sh,0,1)*(SR-4))/AH]
    def ruv(s,S,v,sh):return np.c_[np.asarray(S)/sh.S,(1536+RR*s.row+1+np.asarray(v)/(sh.hw+.08)*(RR-2))/AH]
    def two(s):return((s.n,True),(s.f,False))
BL=lambda S,v:np.tile([.5,(2304+32)/AH],(len(v),1))
# ---- pieces shared by several vehicles
def wheel(c,rt,rr,tw,zf,zr,x,style=0,dual=False):
    h=tw/2;d=rt-rr
    pr=[(-h,rr),(-h-.003,rr+.4*d),(-h+.012,rt-.010),(-h+.032,rt),(h-.032,rt),(h-.012,rt-.010),(h+.003,rr+.4*d),(h,rr)]
    lathe(c.wn,pr,TYRE,k=22,uv=True,crease=50)
    if style==0:rp=[(h,rr),(h-.002,rr-.008),(h-.020,rr-.016),(h-.050,rr-.035),(h-.046,rr*.62),(h-.026,rr*.48),(h-.020,rr*.30),(h+.004,rr*.26),(h+.008,rr*.20),(h+.009,0)]
    elif style==1:rp=[(h,rr),(h+.002,rr-.010),(h-.004,rr-.020),(h+.004,rr*.72),(h+.008,rr*.40),(h+.002,rr*.28),(h+.003,0)]
    else:rp=[(h,rr),(h-.004,rr-.008),(h-.030,rr-.018),(h-.075,rr*.72),(h-.070,rr*.50),(h-.010,rr*.42),(h-.004,rr*.26),(h+.02,rr*.22),(h+.022,0)]
    lathe(c.wn,rp,RIM,k=22,uv=True);c.wn.p[-1]['uv'][:,0]/=rr;c.ws=style;lathe(c.wn,[(-h,rr),(-h+.03,rr-.02),(-h+.03,0)],UNDER,k=11,uv=True)
    lathe(c.wf,[(-h,rt),(h-.01,rt),(h,rr)],TYRE,k=8,uv=True,crease=60);lathe(c.wf,[(h,rr),(h-.03 if style!=1 else h,0)],RIM,k=8,uv=True,crease=80);c.wf.p[-1]['uv'][:,0]/=rr
    c.wheels=[[x,rt-.004,zf,1],[x,rt-.004,zr,0]];c.rt=rt
def arch(zc,yc,R,sill,n=14):
    a=np.linspace(0,math.pi,n);return Polygon([(zc+R*math.cos(t),yc+R*math.sin(t)) for t in a]+[(zc-R,sill-1),(zc+R,sill-1)])
def liners(c,W,rs,sill,n=9):
    for zc,yc,R in rs:
        a=np.linspace(-.15,math.pi+.15,n);x1=float(W(np.array([zc]),np.array([yc+R*.6]))[0])-.045;x0=x1-.27;v=[];f=[]
        for t in a:v+=[(x1,yc+(R+.004)*math.sin(t),zc+(R+.004)*math.cos(t)),(x0,yc+(R+.004)*math.sin(t),zc+(R+.004)*math.cos(t))]
        for i in range(n-1):f+=[(2*i,2*i+1,2*i+3),(2*i,2*i+3,2*i+2)]
        c.n.add(v,f,UNDER,out=lambda q,zc=zc,yc=yc:A(0,yc,zc)*1+q*A(0,-1,-1)+A(0,0,0),crease=60)
        k=len(v);pl=[(x0,yc+(R+.004)*math.sin(t),zc+(R+.004)*math.cos(t)) for t in a]+[(x0,sill,zc-R),(x0,sill,zc+R)];tv,tf=tri([(p[2],p[1]) for p in pl]);c.n.add(np.c_[np.full(len(tv),x0),tv[:,1],tv[:,0]],tf,UNDER,out=(1,0,0))
def under(c,hw,z0,z1,y):
    for b,_ in c.two():b.add([(0,y,z0),(hw,y,z0),(hw,y,z1),(0,y,z1)],[(0,1,2),(0,2,3)],UNDER,out=(0,-1,0))
def sidewin(c,sh,loops,gask=TRIM,w=.013,opt=0,reveal=True):
    for l in loops:
        l=np.asarray(l);p,n=sh.sp(l),sh.sn(l);trim(c.n,p,n,[(w,-.001),(w-.003,.005),(-.004,.006),(-.008,-.014)],gask,flip=False if Polygon(l).exterior.is_ccw else True,opt=opt)
        v,f=tri(l);q=sh.sp(v)-sh.sn(v)*.010;c.g.add(q,f,G_SIDE,uv=np.c_[v[:,0]/8+.5,v[:,1]/4],out=(1,0,0),opt=opt)
def ribwin(c,sh,loop,end,part,gask=TRIM,w=.018,opt=0):
    """windscreen or rear window: half loop (x>=0) given as x, y; closed across the middle"""
    q=sh.xy(loop,end);S,F=sh.unch(q);p,n=sh.at(S,F);m=np.asarray(loop)[:,0]>1e-6;i=np.where(~m)[0]
    k=(i.max()+1)%len(loop) if (i.max()+1)%len(loop) not in i else next(j for j in range(len(loop)) if j not in i and (j-1)%len(loop) in i);o=[(k+j)%len(loop) for j in range(m.sum())];o=[(o[0]-1)%len(loop)]+o+[(o[-1]+1)%len(loop)]
    pp,nn=p[o],n[o];cen=p.mean(0);b=np.cross(nrm(np.gradient(pp,axis=0)),nn);fl=np.einsum('ij,ij->i',b,pp-cen).sum()<0
    trim(c.n,pp,nn,[(w,-.001),(w-.004,.006),(-.006,.007),(-.010,-.014)],gask,closed=False,flip=fl,opt=opt)
    g=np.array([(a,b) for a in np.linspace(q[:,0].min(),q[:,0].max(),6)[1:-1] for b in np.linspace(0,q[:,1].max(),5)[1:-1] if Polygon(q).contains(Point(a,b)) and Polygon(q).exterior.distance(Point(a,b))>.03])
    v,f=tri(q,(),g);S,F=sh.unch(v);x,n=sh.at(S,F,-.008);y0=np.abs(S-(q[:,0].max() if end=='f' else q[:,0].min()));yy=np.asarray(loop)[:,1];base=sh.sat(yy.min(),'y',end)
    c.g.add(x,f,part,uv=np.c_[x[:,0]/4+.5,np.abs(S-base)/4],out=(0,0,1 if end=='f' else -1),opt=opt)
    return q
def patch(bag,sh,loop,end,off,part,opt=0,axis='y',uv=None):
    q=sh.xy(loop,end,axis);v,f=tri(q);S,F=sh.unch(v);x,n=sh.at(S,F,off);bag.add(x,f,part,out=lambda c:n[cKDTree(x).query(c)[1]],opt=opt,uv=uv(S,v[:,1]) if uv else None)
def onface(sh,loop,end,off=0.):q=sh.xy(loop,end);return sh.at(*sh.unch(q),off)
def rims(bag,p,n,sec,part,crease=38,opt=0):
    cen=p.mean(0);b=np.cross(nrm(np.roll(p,-1,0)-np.roll(p,1,0)),n);trim(bag,p,n,sec,part,flip=np.einsum('ij,ij->i',b,p-cen).sum()<0,crease=crease,opt=opt)
def headlamp(c,sh,loop,bez=TRIM,bulb=True,depth=.07,w=.012):
    loop=np.asarray(loop);p,n=onface(sh,loop,'f');cen=p.mean(0);nm=nrm(n.mean(0));R=np.abs(p-cen).max();L=[p,cen+(p-cen)*.93-nm*depth*.35,cen+(p-cen)*.68-nm*depth*.8,cen+(p-cen)*.25-nm*depth];k=len(p);f=[]
    for i in range(3):
        for j in range(k):a,b=i*k+j,i*k+(j+1)%k;f+=[(a,b,b+k),(a,b+k,a+k)]
    f+=[(3*k+j,3*k+(j+1)%k,4*k) for j in range(k)];v=np.vstack([*L,[cen-nm*depth]]);c.n.add(v,f,BOWL,out=lambda q:cen+nm*.1-q,crease=60)
    if bulb:ball(c.n,cen-nm*depth*.55,.016,WHITE,k=5,m=4,sym=True)
    rims(c.n,p,n,[(w,-.001),(w-.003,.007),(-.002,.007),(-.004,-.004)],bez)
    lv=np.vstack([p+n*.001,cen+(p-cen)*.55+nm*.012,[cen+nm*.015]]);f=[]
    for j in range(k):a,b=j,(j+1)%k;f+=[(a,b,b+k),(a,b+k,a+k),(a+k,b+k,2*k)]
    c.g.add(lv,f,G_LENS,uv=np.c_[lv[:,0]/4+.5,lv[:,1]/4],out=nm,crease=80);c.lf.append([round(float(x),3) for x in cen])
def cap(c,sh,loop,end,part,h=.014,opt=0):
    """a raised lens that follows the curve of the bodywork"""
    l=[];q=np.asarray(loop)
    for i in range(len(q)):a,b=q[i],q[(i+1)%len(q)];m=max(1,math.ceil(np.linalg.norm(b-a)/.045));l+=[a+(b-a)*j/m for j in range(m)]
    ch=sh.xy(l,end);cc=ch.mean(0);p,n=sh.at(*sh.unch(ch));cen=p.mean(0);k=len(p);iq=cc+(ch-cc)*np.maximum(.6,1-.006/np.maximum(np.linalg.norm(ch-cc,axis=1),.01))[:,None];x0,y0=iq.min(0);x1,y1=iq.max(0);PI=Polygon(iq);g=[(a,b) for a in np.arange(x0+.02,x1,.045) for b in np.arange(y0+.02,y1,.045) if PI.contains(Point(a,b)) and PI.exterior.distance(Point(a,b))>.015]
    tv,tf=tri(iq,(),np.array(g) if g else None);top,nt=sh.at(*sh.unch(tv),h);m=[int(np.argmin(((tv-x)**2).sum(1))) for x in iq];f=[]
    for j in range(k):a,b=j,(j+1)%k;f+=[(a,b,k+m[b]),(a,k+m[b],k+m[a])]
    f+=[tuple(k+y for y in t) for t in tf];v=np.vstack([p-n*.004,top]);c.n.add(v,f,part,uv=np.c_[v[:,0]+.5,v[:,1]/4],out=lambda x:n.mean(0)*.35+(x-cen)*1.2,crease=30,opt=opt);return cen
def rect(x0,x1,y0,y1,r=.012,n=3,d=.3):return ring([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],r,n,d)
def half(P,r=.03,n=4,d=.2):
    """half opening: straight on x=0, rounded elsewhere"""
    R=[0 if p[0]<=1e-9 else r for p in P];return ring(P,R,n,d)
def bumper(c,sh,y,h,d,end,zs,part,gap=.02,r=.02,f_=True,lip=None):
    S=sh.sat(y,'y',end)
    for bag,near in c.two():
        F=np.array([0,.35,.65,.85,1,1.3,1.65,2]) if near else np.array([0,1,2]);p,n=sh.at(np.full(len(F),S),F,gap);x1=p[-1,0];sg=1 if end=='f' else -1;zz=np.linspace(p[-1,2],zs,3 if near else 2)[1:];q=np.c_[np.asarray(sh.W(zz,np.full(len(zz),y)))+gap,np.full(len(zz),y),zz];P=np.vstack([p,q]);P[:,1]=y
        N=np.vstack([n*A(1,0,1),np.tile([1,0,0],(len(zz),1))]);N=nrm(N);k=min(r,h*.4)
        sec=[(-h/2,0),(-h/2,d-k),(-h/2+k,d),(h/2-k,d),(h/2,d-k),(h/2,0)] if near else [(-h/2,d),(h/2,d),(h/2,0)]
        v=np.vstack([P+N*b+A(0,1,0)*a for a,b in sec]);m=len(P);f=[]
        for i in range(len(sec)-1):
            for j in range(m-1):a,b=i*m+j,i*m+j+1;f+=[(a,b,b+m),(a,b+m,a+m)]
        e=[i*m+m-1 for i in range(len(sec))];f+=[(e[0],e[i],e[i+1]) for i in range(1,len(e)-1)]
        cc=P.copy();bag.add(v,f,part,out=lambda q,P=P,N=N:q-(P-N*.02)[cKDTree(P).query(q)[1]],crease=40)
        if near and lip:
            v=np.vstack([P[:-1]+N[:-1]*(d+b)+A(0,1,0)*a for a,b in[(-lip/2,-.002),(-lip/2+.003,.006),(lip/2-.003,.006),(lip/2,-.002)]]);m=len(P)-1;f=[]
            for i in range(3):
                for j in range(m-1):a,b=i*m+j,i*m+j+1;f+=[(a,b,b+m),(a,b+m,a+m)]
            bag.add(v,f,TRIM,out=lambda q,P=P,N=N:N[cKDTree(P).query(q)[1]])
def plate(c,z,y,end,tilt=0,big=1,x=0):
    s=1 if end=='f' else -1;w,h=.175*big,.085*big;t=math.sin(tilt)*h
    for bag,near in c.two():
        P=[(x+w*s,y-h,z+t*s*-1),(x-w*s,y-h,z-t*s),(x-w*s,y+h,z+t*s),(x+w*s,y+h,z+t*s)];quad(bag,P,PLATE,uv=((1,1),(0,1),(0,0),(1,0)),out=(0,0,s))
        if near:block(bag,(x,y,z-.007*s),(w+.008,h+.008,.004),TRIM,r=.003)
def handle(c,sh,z,y,part=CHROME,w=.075):
    x,n=sh.sp(A([z,y])),sh.sn(A([z,y]));p=x[0]+n[0]*.016;block(c.n,p,(.008,.011,w),part,r=.006,sym=True);v=sh.sp(circ((z,y),w*.62,10,.022))+n*.0015;c.n.add(np.vstack([v,v.mean(0)[None]-n*.0]),[(i,(i+1)%10,10) for i in range(10)],TRIM,out=n[0])
def mirror(c,p,part=TRIM,w=.075,h=.05):
    x,y,z=p;block(c.n,(x+.03+w,y+.05,z),(w,h,.028),part,r=.018,taper=(.9,.9),sym=True,rot=RY(.18));block(c.n,(x+.015,y+.0,z),(.03,.025,.02),part,r=.008,sym=True);q=RY(.18)
    v=(A((-w*.86,-h*.8,-.0290),(w*.86,-h*.8,-.0290),(w*.80,h*.8,-.0272),(-w*.80,h*.8,-.0272))@q.T)+A(x+.03+w,y+.05,z);c.n.add(v,[(0,1,2),(0,2,3)],CHROME,out=(0,0,-1))
    block(c.f,(x+.03+w,y+.05,z),(w,h,.028),part,r=0,sym=True)
def wiper(c,sh,x0,x1,y0,part=TRIM,ln=.40):
    """parked arm lying along the foot of the windscreen"""
    a=onface(sh,[(abs(x0),y0)],'f',.02)[0][0];b=onface(sh,[(abs(x1),y0+.045)],'f',.012)[0][0];a[0]=x0;b[0]=x1;tube(c.n,[a,(a+b)/2+A(0,.004,.004),b],.0045,part,k=4);d=nrm(b-a);sweep(c.n,[b-d*ln*.62,b+d*ln*.38],[(-.003,-.011),(.003,-.011),(.002,.008),(-.002,.008)],TRIM)
def seat(c,x,y,z,w=.23,hh=.60,rake=.24,part=FABRIC,head=True,sym=False,opt=0,d=.23):
    b=c.n;block(b,(x,y,z),(w,.07,d+.03),part,r=.045,sym=sym,opt=opt,seg=1);R=RX(-rake);h=hh/2;block(b,(x,y+.03+h*math.cos(rake),z-d-.02-h*math.sin(rake)),(w*.97,h,.055),part,r=.045,rot=R,taper=(.86,.8),sym=sym,opt=opt)
    if head:block(b,(x,y+.09+hh*math.cos(rake)+.06,z-d-.03-(hh+.1)*math.sin(rake)),(w*.52,.075,.04),part,r=.035,rot=R,sym=sym,opt=opt)
def steering(c,p,r=.19,tilt=1.05,part=PLAST):
    p=A(*p);n=A(0,math.cos(tilt),-math.sin(tilt));u=A(1,0,0);w=np.cross(n,u);a=np.linspace(0,2*math.pi,17);t=[p+r*(math.cos(q)*u+math.sin(q)*w) for q in a];k=5;q=np.arange(k)*2*math.pi/k;v=[];f=[]
    for i in range(16):
        o=nrm(t[i]-p);v+=[t[i]+.013*(math.cos(x)*o+math.sin(x)*n) for x in q]
    for i in range(16):
        for j in range(k):a0,b0=i*k+j,i*k+(j+1)%k;a1,b1=((i+1)%16)*k+j,((i+1)%16)*k+(j+1)%k;f+=[(a0,a1,b1),(a0,b1,b0)]
    c.n.add(v,f,part,crease=90,sym=False);ball(c.n,p-n*.02,(.055,.03,.055),part,k=8,m=4)
    for a in(.25,math.pi-.25,-math.pi/2):e=p+r*(math.cos(a)*u+math.sin(a)*w);tube(c.n,[p-n*.012,e],.009,part,k=4)
    tube(c.n,[p,p-n*.30],.022,part,k=6)
def tagged(fn):
    def g(c,*a,**k):
        n=len(c.n.p);fn(c,*a,**k)
        for p in c.n.p[n:]:p['uv'][:]=(n*.6180339%1,.5)
    return g
@tagged
def driver(c,x,y,z,wheel,s=1.,opt=3,arms=True,cap=False):
    """simple seated figure: hips at (x, y, z)"""
    b=c.n;v=[];k=8;R=[(0,.155,.11,.0),(.18,.150,.105,-.03),(.36,.185,.110,-.075),(.47,.195,.085,-.09),(.53,.10,.065,-.085)];a=np.arange(k)*2*math.pi/k
    for h,w,d,o in R:v+=[(x+w*s*math.cos(q),y+h*s,z+o*s+d*s*math.sin(q)) for q in a]
    f=[]
    for i in range(len(R)-1):
        for j in range(k):q,w=i*k+j,i*k+(j+1)%k;f+=[(q,w,w+k),(q,w+k,q+k)]
    f+=[((len(R)-1)*k+j,(len(R)-1)*k+(j+1)%k,(len(R)-1)*k) for j in range(1,k-1)];b.add(v,f,CLOTH,crease=80,opt=opt,sym=False)
    hd=A(x,y+.68*s,z-.055*s);tube(b,[(x,y+.50*s,z-.085*s),hd-A(0,.06,.01)],.05*s,SKIN,k=6,opt=opt);ball(b,hd,(.078*s,.112*s,.098*s),SKIN,k=9,m=7,opt=opt);ball(b,hd+A(0,.026,-.014)*s,(.084*s,.10*s,.098*s),CLOTH if cap else TYRE,k=9,m=6,opt=opt,rot=RX(-.35));ball(b,hd+A(0,-.005,.10)*s,(.014,.022,.016),SKIN,k=5,m=4,opt=opt)
    if arms:
        for k_ in(1,-1):
            S=A(x+.19*s*k_,y+.44*s,z-.08*s);H=A(wheel[0]+.16*k_,wheel[1]+.03,wheel[2]-.03);E=(S+H)/2+A(.07*k_,-.11,-.02);tube(b,[S,E],.045*s,CLOTH,k=6,opt=opt);tube(b,[E,H],.034*s,SKIN,k=6,opt=opt);ball(b,H,.036*s,SKIN,k=5,m=4,opt=opt)
def tagged(fn):
    def g(c,*a,**k):
        n=len(c.n.p);fn(c,*a,**k)
        for p in c.n.p[n:]:p['uv'][:]=(n*.6180339%1,.5)
    return g
@tagged
def fig(c,x,y,z,opt=4,s=1.):
    b=c.n;k=6;R=[(0,.17,.12,.0),(.36,.19,.11,-.06),(.49,.17,.08,-.08),(.53,.07,.05,-.08)];a=np.arange(k)*2*math.pi/k;v=[];f=[]
    for h,w,d,o in R:v+=[(x+w*s*math.cos(q),y+h*s,z+o*s+d*s*math.sin(q)) for q in a]
    for i in range(len(R)-1):
        for j in range(k):q,w=i*k+j,i*k+(j+1)%k;f+=[(q,w,w+k),(q,w+k,q+k)]
    b.add(v,f,CLOTH,crease=80,opt=opt,sym=False);ball(b,(x,y+.665*s,z-.05*s),(.082*s,.115*s,.10*s),SKIN,k=7,m=5,opt=opt);ball(b,(x,y+.69*s,z-.066*s),(.088*s,.10*s,.10*s),TYRE,k=7,m=4,opt=opt)
def tub(c,W,z0,z1,fl,belt,inset=.075,shelf=None,yb=None):
    """floor, door cards and the ledge under the side windows"""
    zz=np.linspace(z0,z1,5);x=np.asarray(W(zz,np.full(5,belt-.02)))-inset;b=c.n;v=[];f=[]
    for a,q in zip(zz,x):v+=[(q+inset-.03,belt,a),(q,belt-.015,a),(q-.004,belt-.20,a),(q-.03,fl+.02,a),(q-.05,fl,a),(0,fl,a)]
    P=[CARD,CARD,CARD,PLAST,PLAST];
    for j in range(5):
        for i in range(4):q,w=i*6+j,(i+1)*6+j;b.add([v[q],v[w],v[w+1],v[q+1]],[(0,1,2),(0,2,3)],P[j],out=(-1,.6,0),crease=60)
def dash(c,z,y,hw,fl,drv,depth=.30,part=PLAST):
    b=c.n;pr=[(z+.14,y+.015),(z-.02,y+.03),(z-.10,y+.012),(z-.135,y-.05),(z-.10,y-.17),(z-.02,y-.26),(z+.10,fl+.12)];v=[];f=[]
    for zz,yy in pr:v+=[(hw,yy,zz),(-hw,yy,zz)]
    for i in range(len(pr)-1):f+=[(2*i,2*i+1,2*i+3),(2*i,2*i+3,2*i+2)]
    b.add(v,f,part,out=lambda q:q-A(0,y-.12,z+.12),crease=50,sym=False);block(b,(drv,y+.045,z-.055),(.17,.04,.06),part,r=.02);
    quad(b,[(drv+.14,y+.015,z-.1165),(drv-.14,y+.015,z-.1165),(drv-.14,y+.075,z-.1165),(drv+.14,y+.075,z-.1165)],LED,uv=((0,0),(1,0),(1,1),(0,1)),out=(0,0,-1))
    block(b,(0,y-.08,z-.135),(.10,.055,.012),TRIM,r=.004);block(b,(0,fl+.13,z-.20),(.09,.09,.14),part,r=.02);tube(b,[(0,fl+.2,z-.34),(.0,fl+.36,z-.38)],.009,TRIM,k=4);ball(b,(0,fl+.37,z-.38),.022,TRIM,k=5,m=4)
    block(b,(-.28,y+.035,z+.02),(.11,.028,.055),CARD,r=.008) # the box of tissues every Cairo dashboard carries
def beads(c,z,y,d=.13):
    tube(c.n,[(0,y,z),(0,y-d,z)],.0025,TRIM,k=3);ball(c.n,(0,y-d-.02,z),(.012,.024,.012),AMBER,k=5,m=4);block(c.n,(0,y+.02,z-.01),(.11,.028,.012),PLAST,r=.01)
def rack(c,x,z0,z1,y,opt=2,n=5,load=True):
    b=c.n
    for q in(1,-1):
        tube(b,[(x*q,y,z0),(x*q,y,z1)],.012,CHROME,k=5,opt=opt);tube(b,[(x*q,y+.09,z0),(x*q,y+.09,z1)],.010,CHROME,k=5,opt=opt)
        for z in np.linspace(z0,z1,4):tube(b,[(x*q,y-.05,z),(x*q,y+.09,z)],.010,CHROME,k=4,opt=opt)
    for z in np.linspace(z0,z1,n):tube(b,[(-x,y,z),(x,y,z)],.010,CHROME,k=4,opt=opt)
    for z in(z0,z1):tube(b,[(-x,y+.09,z),(x,y+.09,z)],.010,CHROME,k=4,opt=opt)
    bf=c.f;tube(bf,[(x,y+.07,z0),(x,y+.07,z1)],.018,CHROME,k=3,opt=opt,sym=True);tube(bf,[(-x,y+.07,z0),(x,y+.07,z0)],.018,CHROME,k=3,opt=opt);tube(bf,[(-x,y+.07,z1),(x,y+.07,z1)],.018,CHROME,k=3,opt=opt)
    if load:
        rg=np.random.default_rng(5)
        for i in range(5):h=rg.uniform(.10,.17);block(b,(rg.uniform(-.5,.5)*x,y+.02+h,z0+.2+(z1-z0-.4)*(i+.5)/5),(rg.uniform(.2,.34),h,rg.uniform(.13,.20)),CARGO,r=.04,rot=RY(rg.uniform(-.3,.3)),opt=opt,tag=(i*.37+.1)%1)
        block(bf,(0,y+.15,(z0+z1)/2),(x*.7,.12,(z1-z0)*.4),CARGO,r=0,opt=opt)
def roofsign(c,y,z):
    for b,near in c.two():
        block(b,(0,y+.075,z),(.19,.07,.055),SIGN,r=.012 if near else 0,taper=(.94,.7),opt=1)
        for s in(1,-1):quad(b,[(.165*s,y+.022,z+s*.0545),(-.165*s,y+.022,z+s*.0545),(-.158*s,y+.128,z+s*.0425),(.158*s,y+.128,z+s*.0425)],SIGN,uv=((2/3,1),(1/3,1),(1/3,.5),(2/3,.5)),opt=1,out=(0,.2,s))
        if near:block(b,(0,y+.004,z),(.21,.008,.07),TRIM,r=.003,opt=1)
def pipe(c,x,z,y=.24):tube(c.n,[(x,y,z+.30),(x,y,z-.02)],.022,UNDER,k=7);
# ---- ordinary cars: one recipe, four sets of dimensions
def car(c,o):
    lo,gh,Wl,Wg,hw=o['lower'],o['gh'],o['W'],o['Wg'],c.Wd/2;zf,zr=o['zf'],o['zr'];ar=o['ar'];ya=o['rt']+.015;sill=o['sill'];lip=lambda z,y,W=Wl:W(z,y)+o.get('lip',.008)*sum(np.exp(-((np.hypot(z-a,y-ya)-ar)/.028)**2)*(y>ya-.05) for a in(zf,zr))
    for bag,near in c.two():
        L=Shell(lo,lip if near else Wl,hw,near,.2 if near else 9);G=Shell(gh,Wg,o['hg'],near,.2 if near else 9)
        if near:c.shell,c.gshell=L,G
        ho=[];rg=[]
        for lp,pt in o['front']:ho.append(L.xy(lp,'f'));rg.append(pt)
        zc0,zc1=o['cabin'];op=L.xy([(0,zc1),(o['hg']-.02 if near else .3,zc1),(o['hg']-.02 if near else .3,zc0),(0,zc0)],'r' if False else 'f','z') if near else None
        extra=[L.xy(q,'f','z') for q in o.get('open',[])] if near else []
        if near:L.ribbon(bag,holes=ho+[op]+extra,uv=lambda S,v:c.ruv(S,v,L))
        else:L.ribbon(bag,holes=[h for h,q in zip(ho,rg)],rg=rg,uv=lambda S,v:c.ruv(S,v,L),cols=(0,1,2))
        cut=arch(zf,ya,ar,sill,15 if near else 5).union(arch(zr,ya,ar,sill,15 if near else 5)).union(sbox(-9,-1,9,sill));L.side(bag,cut,uv=c.suv,rows=o['rows'] if near else (),d=.17 if near else 9,flange=.05 if near else 0)
        fw=half(o['wind'],.045 if near else 0,4,.25 if near else 9);rw=half(o['back'],.06 if near else 0,4,.25 if near else 9);rh=[G.xy(fw,'f'),G.xy(rw,'r')]
        G.ribbon(bag,holes=rh,rg=None if near else [FGLASS,FGLASS],uv=BL,cols=(0,.34,.67,.9,1,1.5,2) if near else (0,1,2))
        win=[ring(w,o.get('wr',.03) if near else 0,3,.25 if near else 9) for w in o['win']];G.side(bag,sbox(-9,-1,9,o['belt']-.03),win,uv=c.suv,d=.17 if near else 9,flange=.03 if near else 0,rg=None if near else [FGLASS]*len(win))
        if near:
            sidewin(c,G,win,o.get('gask',TRIM));ribwin(c,G,fw,'f',G_WIND,o.get('gask',TRIM));ribwin(c,G,rw,'r',G_SIDE,o.get('gask',TRIM))
    liners(c,Wl,[(zf,ya,ar),(zr,ya,ar)],sill);under(c,hw-.10,o['uz'][0],o['uz'][1],sill+.03);wheel(c,o['rt'],o['rr'],o['tw'],zf,zr,o['track'],o['style'])
    return c.shell,c.gshell
def lampfar(c,sh,loop,end,part):
    L=Shell.__new__(Shell);patch(c.f,sh,loop,end,.006,part)
def cabin(c,o,drv=.36,rear=True):
    fl,b=o['floor'],o['belt'];z=o['dash'];hw=o['hg']-.05;tub(c,o['W'],o['cabin'][1]+.0,o['cabin'][0],fl,b);dash(c,z,b-.01,hw-.05,fl,drv);sw=(drv,b+.00,z-.30);steering(c,sw);zs=o['fs'];sy=o['sy'];seat(c,.36,sy,zs,sym=True);driver(c,drv,sy+.06,zs-.13,sw)
    fig(c,-.36,sy+.06,zs-.14,opt=4)
    if rear:zb=o['rs'];block(c.n,(0,sy,zb),(hw-.04,.07,.24),FABRIC,r=.045);block(c.n,(0,sy+.30,zb-.32),(hw-.05,.27,.06),FABRIC,r=.05,rot=RX(-.28),taper=(.96,.8));fig(c,.33,sy+.06,zb-.14,opt=5)
    quad(c.n,[(hw,b-.0,o['cabin'][1]+.42 if rear else o['cabin'][1]),(-hw,b-.0,o['cabin'][1]+.42 if rear else o['cabin'][1]),(-hw,b,o['cabin'][1]),(hw,b,o['cabin'][1])],PLAST,out=(0,1,0)) if rear else 0
    c.n.add([(hw,fl,z+.12),(-hw,fl,z+.12),(-hw,b,z+.13),(hw,b,z+.13)],[(0,1,2),(0,2,3)],PLAST,out=(0,0,-1),sym=False)
    beads(c,z-.05-.0 if 'mz' not in o else o['mz'],o['my'])
def finish_seams(c,o,L):
    """shut lines and panel numbers drawn into the atlas"""
    for i,(P,r) in o['doors'].items():
        q=ring(P,r,4,.05);c.seams.append(np.vstack([q,q[:1]]).tolist());c.ids.append([i,q.tolist()])
    c.seams+=o.get('lines',[]);c.sseg=o.get('fz',0)
    for i,z0,z1,x in o['lids']: # lids: panel id, front z, rear z, half width at both ends
        s0,s1=L.sat(z0,'z','f'),L.sat(z1,'z','f') if not isinstance(z1,str) else L.sat(float(z1),'y','r');xs=x if hasattr(x,'__len__') else (x,x);g=[(s0,0),(s0,xs[0]),(s1,xs[1]),(s1,0)];q=[(a,b) for a,b in g];c.rse.append(q);c.rid.append([i,q])
    c.rmeta=[L.S,L.hw+.08]
def sed80():
    c=Car('sed80',0,4.15,1.62,1.44);o=dict(sill=.235,rt=.292,rr=.178,tw=.165,track=.70,style=0,zf=1.27,zr=-1.15,ar=.345,floor=.30,belt=.93,cabin=(.80,-1.16),dash=.62,fs=.0,rs=-.72,sy=.47,my=1.30,mz=.36,hg=.735,uz=(-1.9,1.9),rows=(.70,.735,.77))
    o['lower']=[(1.90,.265,0,.02,.03),(1.965,.32,.03,.03,.035),(1.985,.52,0,.035,.035),(1.975,.80,.022,.035,.03),(1.93,.832,.03,.02,.03),(1.30,.885,.0,.018,.035),(.80,.925,0,.010,.03),(-1.10,.940,0,.010,.03),(-1.22,.935,0,.012,.03),(-1.915,.885,.03,.018,.032),(-1.975,.845,.03,.03,.03),(-1.985,.48,.0,.035,.035),(-1.965,.33,.03,.03,.035),(-1.90,.27,0,.02,.03)]
    o['W']=lambda z,y:.810-ell(z,1.0,2.0,.040)-ell(-z,1.0,2.0,.035)-.050*np.clip((y-.735)/.20,0,1)**1.6-.040*np.clip((.60-y)/.36,0,1)**2+.007*np.clip(1-np.abs(y-.735)/.03,0,1)
    o['gh']=[(.86,.905,0,.02,.03),(.335,1.375,.07,.03,.035),(.10,1.420,.3,.028,.045),(-.35,1.437,0,.028,.045),(-.72,1.412,.10,.025,.04),(-1.24,.915,0,.03,.03)];o['Wg']=lambda z,y:.742-.250*np.clip(y-.93,0,None)-.02*np.clip((y-1.25)/.2,0,None)**2-ell(z,.0,.9,.02)
    o['wind']=[(0,.965),(.655,.965),(.560,1.352),(0,1.352)];o['back']=[(0,.985),(.60,.985),(.525,1.362),(0,1.362)]
    o['win']=[[(.44,.968),(.30,.968),(.30,1.215)],[(.265,.968),(-.215,.968),(-.215,1.352),(.10,1.340),(.265,1.250)],[(-.295,.968),(-.70,.968),(-.70,1.335),(-.295,1.352)],[(-.735,.968),(-.965,.968),(-.765,1.200),(-.735,1.200)]];o['wr']=[.02]*9;o['wr']=.018;o['gask']=CHROME
    gl=ring([(0,.560),(.715,.560),(.715,.775),(0,.775)],[0,.02,.02,0],3,.3);o['front']=[(gl,GRILLE)]
    L,G=car(c,o)
    patch(c.n,L,gl,'f',-.030,GRILLE);p,n=onface(L,[q for q in gl if 1],'f');rims(c.n,p,n,[(.010,-.001),(.008,.010),(-.002,.010),(-.004,-.030)],CHROME)
    for y in np.linspace(.590,.745,7):p,n=onface(L,[(x,y) for x in(0,.14,.255)],'f',-.012);sweep(c.n,p,[(-.004,-.008),(-.004,.006),(.004,.006),(.004,-.008)],CHROME if y in() else TRIM,sym=True)
    p,n=onface(L,[(.012,y) for y in(.565,.67,.77)],'f',-.004)
    # twin round lamps, each in its own dish
    for x,r in((.375,.070),(.580,.082)):
        lp=circ((x,.668),r,18);p,n=onface(L,lp,'f',-.012);cen=p.mean(0);nm=nrm(n.mean(0));k=len(p);v=np.vstack([p,cen+(p-cen)*.86-nm*.030,cen+(p-cen)*.45-nm*.052,[cen-nm*.055]]);f=[]
        for i in range(2):
            for j in range(k):a,b=i*k+j,i*k+(j+1)%k;f+=[(a,b,b+k),(a,b+k,a+k)]
        f+=[(2*k+j,2*k+(j+1)%k,3*k) for j in range(k)];c.n.add(v,f,BOWL,out=lambda q:cen+nm*.1-q,crease=60);ball(c.n,cen-nm*.03,.014,WHITE,k=5,m=4,sym=True);rims(c.n,p,n,[(.012,-.012),(.010,.012),(.002,.014),(-.003,0)],CHROME)
        v=np.vstack([p+n*.004,cen+(p-cen)*.55+nm*.016,[cen+nm*.02]]);f=[]
        for j in range(k):a,b=j,(j+1)%k;f+=[(a,b,b+k),(a,b+k,a+k),(a+k,b+k,2*k)]
        c.g.add(v,f,G_LENS,uv=np.c_[v[:,0]/4+.5,v[:,1]/4],out=nm,crease=80)
        patch(c.f,L,circ((x,.668),r*1.1,4)[[0,1,2,3]],'f',.004,BOWL)
    c.lf=[[.48,.668,2.0]]
    cap(c,L,rect(.60,.72,.475,.525),'f',AMBER,.012)
    for x0,x1,pt in((.50,.60,RED),(.605,.665,AMBER)):cap(c,L,rect(x0,x1,.615,.775,.008,2),'r',pt)
    cap(c,L,rect(.425,.495,.615,.775,.008,2),'r',WHITE);patch(c.f,L,rect(.50,.60,.615,.775,0),'r',.012,RED);patch(c.f,L,rect(.605,.665,.615,.775,0),'r',.012,AMBER);c.lr=[[.54,.695,-2.0]]
    bumper(c,L,.430,.105,.050,'f',.0+1.66,CHROME,gap=.028,lip=.04);bumper(c,L,.430,.105,.050,'r',-1.62,CHROME,gap=.028,lip=.04)
    plate(c,2.118,.43,'f');plate(c,-2.034,.70,'r')
    for z,y in((-.05,.845),(-.72,.85)):handle(c,L,z,y)
    mirror(c,(.725,.955,.40),CHROME);wiper(c,G,.50,.06,.955);wiper(c,G,-.02,-.50,.955)
    p=L.sp(A(*[[z,.655] for z in np.linspace(-1.90,1.88,12) if abs(z-1.27)>.36 and abs(z+1.15)>.36]));q=[a for a in p if -.75<a[2]<.86];trim(c.n,q,L.sn(A(*[[a[2],a[1]] for a in q])),[(-.012,0),(-.010,.007),(.010,.007),(.012,0)],CHROME,closed=False)
    tube(c.n,[(.70,.93,.86),(.70,1.55,.62)],.003,CHROME,k=3);pipe(c,.42,-1.98)
    g=[q for q in [(z,1.387) for z in(-.70,-.35,.0,.22)]];p=G.sp(A(*g));trim(c.n,p,G.sn(A(*g)),[(-.008,0),(-.006,.014),(.006,.014),(.008,0)],CHROME,closed=False)
    cabin(c,o);rack(c,.52,-.62,.12,1.50);roofsign(c,1.435,-.12)
    ra=[(-1.15+.375*math.cos(t),.307+.375*math.sin(t)) for t in np.linspace(.10,1.15,6)];o['doors']={2:([(.80,.30),(.80,.90),(.62,.95),(.285,1.362),(-.255,1.385),(-.255,.30)],.03),3:([(-.262,.30),(-.262,1.385),(-.70,1.362),(-.99,.96),(-1.0,.72)]+ra[::-1]+[(-.76,.30)],.015),1:([(.808,.24),(.808,.93),(2.05,.93),(2.05,.24)],0),4:([(-1.0,.24),(-1.0,.93),(-2.05,.93),(-2.05,.24)],0)}
    o['lines']=[[(-1.52,.70),(-1.66,.70),(-1.66,.82),(-1.52,.82),(-1.52,.70)]];o['lids']=[(5,1.90,.83,(.66,.70)),(6,-1.25,'.60',(.60,.62))];finish_seams(c,o,L);c.band=(.775,.875,-1.9,1.86);return c
def sed90():
    c=Car('sed90',1,4.30,1.68,1.43);o=dict(sill=.215,rt=.300,rr=.190,tw=.180,track=.725,style=1,zf=1.33,zr=-1.17,ar=.352,floor=.29,belt=.945,cabin=(1.0,-1.45),dash=.80,fs=.10,rs=-.66,sy=.46,my=1.30,mz=.46,hg=.755,uz=(-1.95,1.95),rows=(.60,.645,.69),lip=.006)
    o['lower']=[(1.98,.215,0,.05,.05),(2.075,.27,.05,.07,.07),(2.105,.46,.05,.075,.08),(2.060,.640,.08,.07,.08),(1.96,.720,.10,.055,.07),(1.55,.815,.3,.03,.06),(.98,.915,0,.016,.045),(-1.30,.962,0,.012,.04),(-1.50,.985,0,.014,.045),(-1.985,.965,.045,.03,.05),(-2.06,.80,.10,.055,.06),(-2.095,.50,.06,.06,.08),(-2.075,.27,.05,.06,.07),(-1.98,.215,0,.05,.05)]
    o['W']=lambda z,y:.838-ell(z,.8,2.1,.070)-ell(-z,.9,2.1,.060)-.068*np.clip((y-.62)/.34,0,1)**1.8-.045*np.clip((.52-y)/.32,0,1)**2
    o['gh']=[(1.08,.895,0,.035,.04),(.36,1.330,.22,.045,.06),(.05,1.405,.5,.035,.07),(-.35,1.420,0,.032,.07),(-.86,1.375,.35,.032,.065),(-1.62,.955,0,.035,.04)];o['Wg']=lambda z,y:.768-.33*np.clip(y-.93,0,None)-.03*np.clip((y-1.2)/.2,0,None)**2-ell(z,.1,1.0,.035)-ell(-z,.7,1.6,.025)
    o['wind']=[(0,.960),(.690,.960),(.560,1.330),(0,1.330)];o['back']=[(0,1.010),(.610,1.010),(.520,1.340),(0,1.340)]
    o['win']=[[(.72,.985),(-.18,.990),(-.18,1.335),(.10,1.325),(.36,1.245)],[(-.255,.992),(-.93,.998),(-.86,1.250),(-.72,1.310),(-.255,1.335)],[(-.975,1.0),(-1.24,1.005),(-.955,1.195),(-.905,1.215)]];o['wr']=.028
    hl=ring([(.36,.585),(.70,.600),(.745,.700),(.60,.708),(.345,.690)],.022,3,.2);gr=half([(0,.600),(.31,.600),(.31,.680),(0,.690)],.02,3,.3);ai=half([(0,.290),(.52,.290),(.56,.375),(0,.375)],.02,3,.3);o['front']=[(hl,BOWL),(gr,GRILLE),(ai,GRILLE)]
    L,G=car(c,o);headlamp(c,L,hl,TRIM,depth=.06,w=.006);c.lf=[[.54,.65,2.02]]
    for lp,d,ys in((gr,-.03,(.625,.655)),(ai,-.05,(.318,.345))):
        patch(c.n,L,lp,'f',d,GRILLE);p,n=onface(L,lp,'f');rims(c.n,p,n,[(.006,-.001),(.004,.005),(-.004,.004),(-.005,d)],CHROME if lp is gr else TRIM)
        for y in ys:p,n=onface(L,[(x,y) for x in(0,.15,.30 if lp is gr else .53)],'f',-.010);sweep(c.n,p,[(-.005,-.01),(-.005,.006),(.005,.006),(.005,-.01)],TRIM,sym=True)
    tl=ring([(.44,.70),(.735,.70),(.745,.89),(.52,.90),(.44,.87)],.02,3,.2)
    for x0,x1,pt in((.60,.74,RED),(.52,.595,AMBER),(.44,.515,WHITE)):cap(c,L,rect(x0,x1,.70,.885,.01,2),'r',pt,.012)
    patch(c.f,L,rect(.60,.715,.70,.885,0),'r',.010,RED);patch(c.f,L,rect(.44,.595,.70,.885,0),'r',.010,AMBER);c.lr=[[.66,.79,-2.05]]
    for e,z in(('f',1.75),('r',-1.62)):bumper(c,L,.475,.045,.012,e,z,TRIM,gap=.001,r=.006)
    plate(c,2.200,.475,'f');plate(c,-2.150,.655,'r',.1)
    for z,y in((.0,.865),(-.80,.880)):handle(c,L,z,y,PAINT if 0 else TRIM)
    mirror(c,(.755,.965,.56),TRIM,w=.085,h=.055);wiper(c,G,.55,.08,.962,ln=.5);wiper(c,G,-.02,-.50,.962,ln=.45)
    z=np.linspace(-.72,.90,8);g=np.c_[z,np.full(8,.600)];trim(c.n,L.sp(g),L.sn(g),[(-.022,0),(-.018,.010),(.018,.010),(.022,0)],TRIM,closed=False);pipe(c,.45,-2.05,.22)
    cabin(c,o);roofsign(c,1.42,-.15);rack(c,.50,-.66,.10,1.475,load=False)
    ra=[(-1.17+.385*math.cos(t),.315+.385*math.sin(t)) for t in np.linspace(.10,1.12,6)];o['doors']={2:([(.99,.27),(.99,.80),(.93,.94),(.40,1.262),(.10,1.352),(-.215,1.362),(-.215,.27)],.04),3:([(-.222,.27),(-.222,1.362),(-.74,1.335),(-.90,1.262),(-1.0,.98),(-1.0,.72)]+ra[::-1]+[(-.79,.27)],.015),1:([(1.0,.22),(1.0,.96),(2.2,.96),(2.2,.22)],0),4:([(-1.04,.22),(-1.04,.99),(-2.2,.99),(-2.2,.22)],0)}
    o['lines']=[circ((-1.62,.84),.075,24).tolist()+[(-1.545,.84)],[(1.74,.24),(1.74,.52),(2.15,.56)],[(-1.60,.24),(-1.60,.55),(-2.15,.58)]];o['lids']=[(5,1.985,1.03,(.60,.72)),(6,-1.56,'.60',(.62,.62))];finish_seams(c,o,L);c.band=(.70,.80,-1.95,1.8);return c
def hatch():
    c=Car('hatch',2,3.65,1.58,1.43);o=dict(sill=.215,rt=.280,rr=.170,tw=.165,track=.685,style=1,zf=1.13,zr=-1.16,ar=.330,floor=.29,belt=.930,cabin=(.98,-1.56),dash=.78,fs=.10,rs=-.62,sy=.47,my=1.31,mz=.46,hg=.715,uz=(-1.66,1.66),rows=(.62,.66,.70),lip=.007)
    o['lower']=[(1.675,.215,0,.04,.045),(1.765,.27,.045,.06,.06),(1.790,.47,.04,.065,.07),(1.755,.655,.06,.06,.065),(1.66,.735,.08,.05,.06),(1.35,.810,.25,.03,.05),(.96,.900,0,.016,.04),(-1.35,.945,0,.012,.04),(-1.60,.945,.03,.02,.04),(-1.735,.85,.06,.045,.05),(-1.785,.50,.05,.05,.07),(-1.765,.27,.045,.05,.06),(-1.675,.215,0,.04,.045)]
    o['W']=lambda z,y:.788-ell(z,.7,1.8,.060)-ell(-z,.8,1.8,.040)-.055*np.clip((y-.64)/.30,0,1)**1.8-.040*np.clip((.52-y)/.32,0,1)**2
    o['gh']=[(1.05,.880,0,.035,.04),(.42,1.315,.18,.042,.05),(.10,1.405,.5,.032,.06),(-.40,1.425,0,.030,.06),(-1.20,1.385,.14,.030,.055),(-1.66,.925,0,.035,.04)];o['Wg']=lambda z,y:.730-.27*np.clip(y-.93,0,None)-.03*np.clip((y-1.2)/.2,0,None)**2-ell(z,.1,1.0,.03)-ell(-z,.9,1.6,.015)
    o['wind']=[(0,.950),(.650,.950),(.555,1.322),(0,1.322)];o['back']=[(0,1.000),(.595,1.000),(.530,1.335),(0,1.335)]
    o['win']=[[(.72,.968),(-.14,.972),(-.14,1.340),(.12,1.330),(.36,1.255)],[(-.215,.974),(-.80,.978),(-.80,1.330),(-.215,1.345)],[(-.850,.980),(-1.34,.985),(-1.17,1.250),(-1.08,1.310),(-.850,1.328)]];o['wr']=.028
    hl=ring([(.36,.560),(.665,.565),(.690,.690),(.60,.712),(.36,.700)],.03,4,.2);gr=half([(0,.625),(.32,.625),(.32,.685),(0,.69)],.012,3,.3);ai=half([(0,.280),(.45,.280),(.48,.355),(0,.355)],.02,3,.3);o['front']=[(hl,BOWL),(gr,GRILLE),(ai,GRILLE)]
    L,G=car(c,o);headlamp(c,L,hl,TRIM,depth=.06,w=.006);c.lf=[[.52,.63,1.70]]
    for lp,d,ys in((gr,-.03,(.655,)),(ai,-.05,(.318,))):
        patch(c.n,L,lp,'f',d,GRILLE);p,n=onface(L,lp,'f');rims(c.n,p,n,[(.006,-.001),(.004,.005),(-.004,.004),(-.005,d)],TRIM)
        for y in ys:p,n=onface(L,[(x,y) for x in(0,.15,.31 if lp is gr else .46)],'f',-.010);sweep(c.n,p,[(-.005,-.01),(-.005,.006),(.005,.006),(.005,-.01)],TRIM,sym=True)
    for y0,y1,pt in((.60,.72,RED),(.725,.785,AMBER),(.79,.85,RED)):cap(c,L,rect(.545,.690,y0,y1,.01,2),'r',pt,.012)
    patch(c.f,L,rect(.545,.690,.60,.72,0),'r',.010,RED);patch(c.f,L,rect(.545,.690,.725,.785,0),'r',.010,AMBER);patch(c.f,L,rect(.545,.690,.79,.85,0),'r',.010,RED);c.lr=[[.62,.70,-1.76]]
    for e,z in(('f',1.52),('r',-1.55)):bumper(c,L,.455,.12,.030,e,z,TRIM,gap=.001,r=.014)
    plate(c,1.900,.455,'f');plate(c,-1.815,.745,'r',.15)
    for z,y in((.06,.850),(-.66,.860)):handle(c,L,z,y,TRIM)
    mirror(c,(.715,.955,.56),TRIM);wiper(c,G,.50,.06,.952,ln=.46);wiper(c,G,-.04,-.48,.952,ln=.4)
    z=np.linspace(-.70,.74,7);g=np.c_[z,np.full(7,.560)];trim(c.n,L.sp(g),L.sn(g),[(-.026,0),(-.022,.010),(.022,.010),(.026,0)],TRIM,closed=False);pipe(c,.40,-1.75,.22)
    cabin(c,o);roofsign(c,1.425,-.2);rack(c,.48,-.70,.05,1.48,load=False)
    ra=[(-1.16+.362*math.cos(t),.295+.362*math.sin(t)) for t in np.linspace(.10,.58,5)];o['doors']={2:([(.93,.27),(.93,.80),(.88,.92),(.42,1.265),(.12,1.355),(-.175,1.370),(-.175,.27)],.04),3:([(-.182,.27),(-.182,1.370),(-.825,1.352),(-.825,.95),(-.850,.60)]+ra[::-1]+[(-.80,.27)],.015),1:([(.94,.22),(.94,.95),(1.9,.95),(1.9,.22)],0),4:([(-.87,.22),(-.87,.98),(-1.9,.98),(-1.9,.22)],0)}
    o['lines']=[circ((-1.44,.80),.07,24).tolist()+[(-1.37,.80)]];o['lids']=[(5,1.70,1.0,(.60,.68)),(6,-1.60,'.52',(.60,.52))];finish_seams(c,o,L);c.band=(.70,.80,-1.6,1.5);return c
def pickup():
    c=Car('pickup',5,4.70,1.70,1.66,1.7);o=dict(sill=.36,rt=.335,rr=.200,tw=.190,track=.725,style=0,zf=1.52,zr=-1.25,ar=.395,floor=.46,belt=1.055,cabin=(1.16,.06),dash=1.02,fs=.44,sy=.66,my=1.49,mz=.78,hg=.745,uz=(-2.2,2.2),rows=(.80,.84,.88))
    o['lower']=[(2.17,.40,0,.02,.03),(2.235,.46,.03,.03,.04),(2.250,.70,0,.035,.04),(2.235,.945,.04,.035,.035),(2.18,.985,.05,.02,.035),(1.70,1.025,0,.02,.04),(1.22,1.050,0,.010,.03),(-2.20,1.050,.02,.0,.018),(-2.255,1.035,.012,.0,.014),(-2.260,.52,.0,.0,.02),(-2.24,.45,0,.0,.02)]
    o['W']=lambda z,y:.835-ell(z,1.1,2.25,.045)-.035*np.clip((y-.84)/.21,0,1)**1.5-.035*np.clip((.70-y)/.34,0,1)**2+.006*np.clip(1-np.abs(y-.84)/.035,0,1)
    o['gh']=[(1.24,1.030,0,.03,.03),(.76,1.545,.07,.03,.04),(.55,1.590,.3,.025,.05),(.20,1.598,0,.025,.05),(.03,1.575,.06,.02,.045),(-.05,1.03,0,.02,.035)];o['Wg']=lambda z,y:.755-.235*np.clip(y-1.05,0,None)-ell(z,.5,1.3,.015)
    o['wind']=[(0,1.095),(.665,1.095),(.580,1.520),(0,1.520)];o['back']=[(0,1.13),(.52,1.13),(.50,1.47),(0,1.47)]
    o['win']=[[(.875,1.095),(.755,1.095),(.755,1.310)],[(.715,1.095),(.095,1.095),(.115,1.505),(.595,1.500),(.715,1.390)]];o['wr']=.02
    gr=half([(0,.690),(.70,.690),(.70,.900),(0,.900)],.02,3,.3);o['front']=[(gr,GRILLE)];o['open']=[[(0,-2.215),(.775,-2.215),(.775,-.10),(0,-.10)]]
    L,G=car(c,o);patch(c.n,L,gr,'f',-.035,GRILLE);p,n=onface(L,gr,'f');rims(c.n,p,n,[(.008,-.001),(.006,.008),(-.004,.008),(-.006,-.035)],TRIM)
    for y in np.linspace(.725,.865,5):p,n=onface(L,[(x,y) for x in(0,.18,.37)],'f',-.012);sweep(c.n,p,[(-.006,-.01),(-.006,.008),(.006,.008),(.006,-.01)],TRIM,sym=True)
    hl=rect(.42,.67,.715,.875,.012,3);p,n=onface(L,hl,'f',-.008);cen=p.mean(0);k=len(p);v=np.vstack([p,cen+(p-cen)*.82-A(0,0,.03),[cen-A(0,0,.05)]]);f=[]
    for j in range(k):a,b=j,(j+1)%k;f+=[(a,b,b+k),(a,b+k,a+k),(a+k,b+k,2*k)]
    c.n.add(v,f,BOWL,out=(0,0,1),crease=60);rims(c.n,p,n,[(.010,-.02),(.008,.010),(.0,.010),(-.003,0)],CHROME);v=np.vstack([p+n*.004,[cen+A(0,0,.014)]]);c.g.add(v,[(j,(j+1)%k,k) for j in range(k)],G_LENS,uv=np.c_[v[:,0]/4+.5,v[:,1]/4],out=(0,0,1),crease=80);patch(c.f,L,rect(.42,.67,.715,.875,0),'f',.004,BOWL);c.lf=[[.545,.795,2.26]]
    cap(c,L,rect(.50,.72,.600,.655,.008,2),'f',AMBER,.012)
    for y0,y1,pt in((.70,.82,RED),(.825,.89,AMBER),(.895,.95,WHITE)):cap(c,L,rect(.690,.805,y0,y1,.008,2),'r',pt,.012)
    patch(c.f,L,rect(.690,.805,.70,.82,0),'r',.010,RED);patch(c.f,L,rect(.690,.805,.825,.95,0),'r',.010,AMBER);c.lr=[[.75,.76,-2.27]]
    bumper(c,L,.545,.13,.050,'f',1.98,CHROME,gap=.022);
    for b,near in c.two():block(b,(0,.50,-2.315),(.72,.05,.03),TRIM,r=.012 if near else 0)
    plate(c,2.345,.545,'f');plate(c,-2.275,.70,'r')
    handle(c,L,.18,.945,CHROME);mirror(c,(.750,1.10,.86),TRIM,w=.075,h=.075);wiper(c,G,.52,.08,1.085);wiper(c,G,-.02,-.46,1.085)
    # load bed: ribbed floor, inner walls, posts
    fl=.62;n=c.n
    for a,b,z0,z1 in((.775,.775,-2.215,-.10),):
        n.add([(a,1.048,z0),(a,1.048,z1),(a-.01,fl,z1),(a-.01,fl,z0)],[(0,1,2),(0,2,3)],PAINT,uv=np.tile([.5,(2304+32)/AH],(4,1)),out=(-1,0,0));n.add([(0,1.048,z1),(a,1.048,z1),(a-.01,fl,z1),(0,fl,z1)],[(0,1,2),(0,2,3)],PAINT,uv=np.tile([.5,(2304+32)/AH],(4,1)),out=(0,0,-1));n.add([(0,1.048,z0),(a,1.048,z0),(a-.01,fl,z0),(0,fl,z0)],[(0,1,2),(0,2,3)],PAINT,uv=np.tile([.5,(2304+32)/AH],(4,1)),out=(0,0,1))
    xs=np.linspace(0,.765,14);v=[];f=[]
    for i,x in enumerate(xs):h=fl+(.012 if i%2 else 0);v+=[(x,h,-2.215),(x,h,-.10)]
    for i in range(13):f+=[(2*i,2*i+1,2*i+3),(2*i,2*i+3,2*i+2)]
    n.add(v,f,TRIM,out=(0,1,0),crease=20)
    for b,near in c.two():
        for q in(1,):
            for z in(-.13,-1.15,-2.19):(tube(b,[(.80,1.05,z),(.80,1.62,z)],.018,TRIM,k=5,sym=True) if near else 0)
            tube(b,[(.80,1.62,-.13),(.80,1.62,-2.19)],.018,TRIM,k=5 if near else 3,sym=True)
        if near:
            for z in(-.13,-2.19):tube(b,[(-.80,1.62,z),(.80,1.62,z)],.018,TRIM,k=5)
        if near:tube(b,[(.80,1.34,-.13),(.80,1.34,-2.19)],.014,TRIM,k=5,sym=True)
    rg=np.random.default_rng(3)
    for i in range(3):
        for j in range(4):
            for k in range(2 if (i+j)%3 else 1):block(n,(-.50+i*.50+rg.uniform(-.02,.02),fl+.17+k*.31,-.40-j*.48+rg.uniform(-.02,.02)),(.235,.145,.225),CARGO,r=.012,opt=2,tag=((i*5+j*3+k)*.217)%1)
    block(c.f,(0,fl+.35,-1.14),(.74,.30,.98),CARGO,r=0,opt=2)
    cabin(c,o,rear=False);roofsign(c,1.6,.3);c.f.add([(0,.98,-2.215),(.775,.98,-2.215),(.775,.98,-.1),(0,.98,-.1)],[(0,1,2),(0,2,3)],TRIM,out=(0,1,0)) if 0 else None
    o['doors']={2:([(1.13,.42),(1.13,1.0),(1.02,1.07),(.60,1.535),(.055,1.545),(.035,.42)],.03),1:([(1.14,.36),(1.14,1.05),(2.3,1.05),(2.3,.36)],0),4:([(-.085,.36),(-.085,1.06),(-2.3,1.06),(-2.3,.36)],0)}
    o['lines']=[[(-.085,.36),(-.085,1.06)],[(-.55,.62),(-.70,.62),(-.70,.76),(-.55,.76),(-.55,.62)]];o['lids']=[(5,2.10,1.26,(.70,.72)),(6,-2.257,'.56',(.68,.68))];finish_seams(c,o,L);c.band=None;return c
# ---- one-box vehicles: the skin carries the windows
def box1(c,keys,W,hw,arches,sill,win,wind,back,front,rows,uz,wst,wtrack,wr=.05,lf=(),doors=None,cutx=None):
    for bag,near in c.two():
        L=Shell(keys,W,hw,near,.21 if near else 9)
        if near:c.shell=L
        fw=half(wind,.07 if near else 0,5,.3 if near else 9);rw=half(back,.07 if near else 0,5,.3 if near else 9);ho=[L.xy(q,'f') for q,_ in front]
        if near:L.ribbon(bag,holes=[L.xy(fw,'f'),L.xy(rw,'r'),*ho],uv=lambda S,v:c.ruv(S,v,L))
        else:L.ribbon(bag,holes=[L.xy(fw,'f'),L.xy(rw,'r'),*ho],rg=[FGLASS,FGLASS,*[p for _,p in front]],uv=lambda S,v:c.ruv(S,v,L),cols=(0,1,2))
        cut=sbox(-9,-1,9,sill)
        for z,y,R in arches:cut=cut.union(arch(z,y,R,sill,15 if near else 5))
        w=[ring(q,wr if near else 0,4,.4 if near else 9) for q in win];L.side(bag,cut,w,uv=c.suv,rows=rows if near else (),d=.24 if near else 9,flange=.05 if near else 0,rg=None if near else [FGLASS]*len(w))
        if near:sidewin(c,L,w,TRIM,w=.02);ribwin(c,L,fw,'f',G_WIND,w=.025);ribwin(c,L,rw,'r',G_SIDE,w=.025)
    liners(c,W,arches,sill);under(c,hw-.1,uz[0],uz[1],sill+.03);return c.shell
def micro():
    c=Car('micro',3,4.72,1.69,2.0,2.05);sill=.27;rt=.325;W=lambda z,y:.842-ell(z,1.5,2.35,.060)-ell(-z,1.8,2.35,.025)-.115*np.clip((y-1.05)/.90,0,1)**1.5-.030*np.clip((.60-y)/.35,0,1)**2+.006*np.clip(1-np.abs(y-.92)/.035,0,1)
    K=[(2.20,.30,0,.03,.04),(2.285,.36,.04,.05,.06),(2.315,.62,.0,.06,.07),(2.290,.90,.06,.06,.07),(2.215,1.04,.10,.05,.07),(1.70,1.80,.12,.05,.075),(1.45,1.925,.25,.04,.09),(.6,1.965,.0,.035,.09),(-2.0,1.965,.0,.035,.09),(-2.245,1.90,.10,.035,.08),(-2.310,1.05,.0,.035,.05),(-2.325,.62,.0,.035,.05),(-2.300,.36,.04,.035,.05),(-2.22,.30,0,.03,.04)]
    hl=ring([(.44,.655),(.715,.655),(.725,.80),(.44,.80)],.02,3,.2);gr=half([(0,.690),(.41,.690),(.41,.770),(0,.770)],.012,3,.3)
    win=[[(1.86,1.10),(1.05,1.10),(1.05,1.70),(1.50,1.70)],[(.93,1.12),(-.02,1.12),(-.02,1.70),(.93,1.70)],[(-.12,1.12),(-1.02,1.12),(-1.02,1.70),(-.12,1.70)],[(-1.12,1.12),(-2.06,1.12),(-2.02,1.70),(-1.12,1.70)]]
    L=box1(c,K,W,.845,[(1.42,rt+.02,.395),(-1.20,rt+.02,.395)],sill,win,[(0,1.13),(.735,1.13),(.665,1.735),(0,1.735)],[(0,1.13),(.66,1.13),(.62,1.72),(0,1.72)],[(hl,BOWL),(gr,GRILLE)],(.885,.92,.955),(-2.2,2.15),0,0)
    wheel(c,rt,.195,.185,1.42,-1.20,.725,0);headlamp(c,L,hl,TRIM,depth=.06,w=.012);c.lf=[[.58,.73,2.27]]
    for lp,d,ys in((gr,-.03,(.715,.745)),):
        patch(c.n,L,lp,'f',d,GRILLE);p,n=onface(L,lp,'f');rims(c.n,p,n,[(.008,-.001),(.006,.007),(-.004,.006),(-.005,d)],TRIM)
        for y in ys:p,n=onface(L,[(x,y) for x in(0,.2,.41 if lp is gr else .5)],'f',-.010);sweep(c.n,p,[(-.005,-.01),(-.005,.006),(.005,.006),(.005,-.01)],TRIM,sym=True)
    cap(c,L,rect(.58,.735,.590,.640,.01,2),'f',AMBER,.012)
    for y0,y1,pt in((.70,.84,RED),(.845,.92,AMBER),(.925,.985,WHITE)):cap(c,L,rect(.690,.795,y0,y1,.01,2),'r',pt,.012)
    patch(c.f,L,rect(.690,.795,.70,.84,0),'r',.010,RED);patch(c.f,L,rect(.690,.795,.845,.985,0),'r',.010,AMBER);c.lr=[[.74,.77,-2.33]]
    bumper(c,L,.500,.19,.035,'f',1.86,TRIM,gap=.004,r=.03);bumper(c,L,.470,.15,.035,'r',-1.66,TRIM,gap=.004,r=.03);plate(c,2.422,.515,'f');plate(c,-2.368,.80,'r')
    for z in(1.10,-.02):handle(c,L,z,1.0,TRIM)
    mirror(c,(.800,1.16,1.78),TRIM,w=.075,h=.105);wiper(c,L,.60,.08,1.12,ln=.5);wiper(c,L,-.04,-.56,1.12,ln=.5)
    g=np.array([(z,1.005) for z in np.linspace(-2.05,-.05,6)]);trim(c.n,L.sp(g),L.sn(g),[(-.012,0),(-.010,.010),(.010,.010),(.012,0)],TRIM,closed=False)
    fl=.52;b=c.n;zz=[-2.2,-1,.3,1.0,1.9]
    for i in range(4):
        z0,z1=zz[i],zz[i+1];x0,x1=[float(W(np.array([z]),np.array([1.05]))[0])-.06 for z in(z0,z1)];b.add([(x0,1.09,z0),(x1,1.09,z1),(x1-.01,fl,z1),(x0-.01,fl,z0),(0,fl,z0),(0,fl,z1)],[(0,1,2),(0,2,3),(3,2,5),(3,5,4)],[CARD,CARD,PLAST,PLAST],out=(-1,1,0),crease=30)
    dash(c,1.86,1.075,.70,fl,.40);sw=(.40,1.13,1.52);steering(c,sw,.20,.72);seat(c,.42,.80,1.10,.24,.56,.18);driver(c,.42,.86,.97,sw);seat(c,-.38,.80,1.10,.36,.56,.18,head=False);fig(c,-.45,.86,.98,4)
    for i,z in enumerate((.34,-.42,-1.16,-1.80)):
        block(b,(.0 if i==3 else .13,.80,z),(.74 if i==3 else .60,.06,.20),FABRIC,r=.04);block(b,(.0 if i==3 else .13,1.10,z-.25),(.73 if i==3 else .59,.27,.05),FABRIC,r=.04,rot=RX(-.18))
    for x,z,op in((.45,.34,4),(-.10,.34,5),(.50,-.42,5),(.0,-.42,4),(.48,-1.16,4),(-.2,-1.16,5)):fig(c,x,.86,z-.10,op)
    beads(c,1.62,1.66,.16);rack(c,.60,-1.85,.75,2.02,n=7);b.add([(0,1.93,-2.1),(.66,1.90,-2.1),(.66,1.90,1.4),(0,1.93,1.4)],[(0,1,2),(0,2,3)],CARD,out=(0,-1,0));pipe(c,-.45,-2.25,.28)
    dr={2:([(2.02,.60),(1.93,1.04),(1.55,1.775),(1.00,1.80),(1.00,.62)]+[(1.42+.425*math.cos(t),.345+.425*math.sin(t)) for t in np.linspace(2.45,.75,6)],.02),3:([(.985,.33),(.985,1.80),(-.065,1.80),(-.065,.33)],.05),4:([(-.08,.28),(-.08,1.9),(-2.4,1.9),(-2.4,.28)],0),1:([(2.03,.28),(2.03,1.05),(2.5,1.05),(2.5,.28)],0)}
    finish_seams(c,dict(doors=dr,lines=[[(-1.62,.72),(-1.78,.72),(-1.78,.86),(-1.62,.86),(-1.62,.72)]],lids=[(6,-2.20,'.56',(.70,.74))]),L);c.band=None;return c
def bus():
    c=Car('bus',4,7.40,2.20,2.86,2.95);sill=.36;rt=.44;W=lambda z,y:1.10-ell(z,2.7,3.7,.075)-ell(-z,3.0,3.7,.05)-.075*np.clip((y-1.30)/1.45,0,1)**1.6-.02*np.clip((.70-y)/.35,0,1)**2
    K=[(3.50,.40,0,.04,.06),(3.600,.48,.05,.07,.10),(3.640,.95,.0,.08,.12),(3.610,1.22,.08,.08,.12),(3.395,2.42,.10,.07,.12),(3.24,2.72,.16,.06,.13),(2.9,2.82,.3,.05,.14),(1.5,2.845,0,.05,.14),(-3.1,2.835,.0,.05,.14),(-3.52,2.72,.18,.05,.13),(-3.62,1.40,.0,.05,.10),(-3.645,.85,.0,.05,.10),(-3.60,.48,.05,.05,.09),(-3.50,.40,0,.04,.06)]
    hl=ring([(.60,.74),(.93,.74),(.95,.92),(.60,.92)],.04,4,.2);gr=half([(0,.72),(.50,.72),(.50,.94),(0,.94)],.02,3,.3);bd=half([(0,2.46),(.72,2.46),(.70,2.655),(0,2.655)],.02,3,.3)
    ed=[2.92,2.02,1.06,.10,-.86,-1.82,-2.60];win=[[(3.33,1.22),(2.94,1.22),(2.94,2.28),(3.20,2.28)]]+[[(a-.05,1.28),(b_+.05,1.28),(b_+.05,2.28),(a-.05,2.28)] for a,b_ in zip(ed[:-1],ed[1:])]+[[(-2.65,1.28),(-3.34,1.28),(-3.30,2.28),(-2.65,2.28)]]
    L=box1(c,K,W,1.10,[(2.42,rt+.02,.52),(-1.95,rt+.02,.52)],sill,win,[(0,1.30),(1.0,1.30),(.93,2.38),(0,2.38)],[(0,1.45),(.88,1.45),(.84,2.38),(0,2.38)],[(hl,BOWL),(gr,GRILLE),(bd,BOARD)],(.98,1.02,1.06),(-3.4,3.4),0,0,wr=.05)
    wheel(c,rt,.25,.24,2.42,-1.95,.945,2);headlamp(c,L,hl,TRIM,depth=.08,w=.014);c.lf=[[.78,.83,3.60]];patch(c.n,L,gr,'f',-.04,GRILLE);p,n=onface(L,gr,'f');rims(c.n,p,n,[(.010,-.001),(.008,.008),(-.004,.008),(-.006,-.04)],TRIM)
    for y in(.765,.81,.855,.90):p,n=onface(L,[(x,y) for x in(0,.25,.5)],'f',-.012);sweep(c.n,p,[(-.007,-.01),(-.007,.008),(.007,.008),(.007,-.01)],TRIM,sym=True)
    P=[onface(L,[(x,y)],'f',-.012)[0][0] for x,y in((.70,2.475),(.69,2.64))];
    for b,near in c.two():z=P[0][2]+.02;quad(b,[(.70,2.475,P[0][2]+(0 if near else .03)),(-.70,2.475,P[0][2]+(0 if near else .03)),(-.69,2.64,P[1][2]+(0 if near else .03)),(.69,2.64,P[1][2]+(0 if near else .03))],BOARD,uv=((1,1),(0,1),(0,0),(1,0)),out=(0,0,1))
    k=len(bd);m=[i for i in range(k) if bd[i][0]>1e-6];i0=next(i for i in m if (i-1)%k not in m);o=[(i0-1+j)%k for j in range(len(m)+2)];p,n=onface(L,np.asarray(bd)[o],'f');cen=np.array([.35,2.56,p[:,2].mean()]);b=np.cross(nrm(np.gradient(p,axis=0)),n);trim(c.n,p,n,closed=False,part=TRIM,flip=np.einsum('ij,ij->i',b,p-cen).sum()<0,sec=[(.010,-.001),(.008,.008),(-.004,.006),(-.005,-.03)])
    for y0,y1,pt in((.86,1.02,RED),(1.03,1.12,AMBER),(1.13,1.21,WHITE)):cap(c,L,rect(.84,.98,y0,y1,.015,2),'r',pt,.014)
    patch(c.f,L,rect(.84,.98,.86,1.02,0),'r',.012,RED);patch(c.f,L,rect(.84,.98,1.03,1.21,0),'r',.012,AMBER);c.lr=[[.91,.94,-3.65]]
    bumper(c,L,.565,.22,.045,'f',3.05,TRIM,gap=.004,r=.03);bumper(c,L,.55,.20,.045,'r',-3.05,TRIM,gap=.004,r=.03);plate(c,3.775,.60,'f');plate(c,-3.755,.60,'r');mirror(c,(1.04,1.90,3.36),TRIM,w=.09,h=.16);wiper(c,L,.80,.10,1.29,ln=.7);wiper(c,L,-.06,-.76,1.29,ln=.7)
    fl=.86;b=c.n;zz=[-3.5,-1.5,.5,2.4,3.3]
    for i in range(4):
        z0,z1=zz[i],zz[i+1];x0,x1=[float(W(np.array([z]),np.array([1.2]))[0])-.06 for z in(z0,z1)];b.add([(x0,1.26,z0),(x1,1.26,z1),(x1-.01,fl,z1),(x0-.01,fl,z0),(0,fl,z0),(0,fl,z1)],[(0,1,2),(0,2,3),(3,2,5),(3,5,4)],[CARD,CARD,PLAST,PLAST],out=(-1,1,0),crease=30)
    b.add([(0,2.77,-3.3),(.92,2.72,-3.3),(.92,2.72,3.0),(0,2.77,3.0)],[(0,1,2),(0,2,3)],CARD,out=(0,-1,0));dash(c,3.22,1.27,.95,fl,.52);sw=(.52,1.40,2.80);steering(c,sw,.24,.5);seat(c,.52,1.22,2.36,.24,.6,.12);driver(c,.52,1.28,2.24,sw)
    for i,z in enumerate((1.35,.62,-.11,-.84,-1.57,-2.30,-3.02)):
        for x in(.62,-.62):seat(c,x,1.24,z,.40,.60,.12,head=False,d=.20)
        if i%2==0:fig(c,.80,1.30,z-.08,4)
        else:fig(c,-.80,1.30,z-.08,4)
    for x in(.42,-.42):tube(b,[(x,2.45,2.2),(x,2.45,-3.2)],.014,CHROME,k=5)
    for z in(1.9,.3,-1.5):tube(b,[(-.42,.86,z),(-.42,2.45,z)],.014,CHROME,k=5)
    dr={2:([(3.30,.42),(3.12,1.2),(2.98,2.36),(2.96,.42)],.02) if 0 else ([(1.98,.42),(1.98,2.36),(1.10,2.36),(1.10,.42)],.03),3:([(1.54,.42),(1.54,2.36),(1.10,2.36),(1.10,.42)],.0),4:([(-.88,.42),(-.88,1.22),(-1.36,1.22),(-1.36,.42)],.03),1:([(3.32,.38),(3.32,1.2),(3.8,1.2),(3.8,.38)],0)}
    finish_seams(c,dict(doors=dr,lines=[[(-3.2,.60),(-2.6,.60),(-2.6,1.05),(-3.2,1.05),(-3.2,.60)],[(-3.7,1.16),(3.3,1.16)],[(.95,.50),(.95,1.05),(-.75,1.05),(-.75,.50),(.95,.50)]],lids=[(6,-3.585,'.75',(.70,.74))]),L);c.band=None;return c
exec(open('riders_build.py').read()) # tuk-tuk, motorcycle, scooter, cargo tricycle and their riders
KINDS=[sed80,sed90,hatch,micro,tuk,pickup,bus,moto,scoot,trike]
def ao(parts,extra=()):
    """how much open sky and street each corner sees, from rays against the whole mirrored vehicle standing on the ground"""
    import trimesh;V=[];F=[];b=0
    def put(v,f):
        nonlocal b;V.append(v);F.append(f+b);b+=len(v)
    for m in parts+list(extra):
        if m['part'] is not None and m.get('opt') is not None:ok=~np.isin(m['opt'],(1,2,4,5,6,7,8));f=m['F'][ok[m['F'][:,0]]]
        else:f=m['F']
        if not len(f):continue
        put(m['V'],f)
        if m['sym']:put(m['V']*A(-1,1,1),f[:,::-1])
    put(A((-9,0,-9),(9,0,-9),(9,0,9),(-9,0,9)),np.array([(0,2,1),(0,3,2)]));T=trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False);k=72;i=np.arange(k)+.5;ph=np.arccos(1-2*i/k);th=math.pi*(1+5**.5)*i;D=np.c_[np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)]
    for m in parts:
        n=len(m['V'])
        if not n:continue
        o=np.repeat(m['V']+m['N']*.006,k,0);d=np.tile(D,(n,1));c=np.einsum('ij,ij->i',d,np.repeat(m['N'],k,0));use=c>.05;loc=np.full(n*k,1e9);h,ri,_=T.ray.intersects_location(o[use],d[use],multiple_hits=False);ix=np.where(use)[0][ri];loc[ix]=np.linalg.norm(h-o[ix],axis=1);g=(d[:,1]<-.001);vis=np.clip(loc/1.6,0,1)**.8;vis=np.where(use,vis,0);w=np.where(use,c,0);m['ao']=np.clip((vis*w).reshape(n,k).sum(1)/w.reshape(n,k).sum(1),0,1)
def pack(bag):
    o=[]
    for sym in(True,False):
        V,N,U,P,O,F=[],[],[],[],[],[];C_,D_=[],[];b=0
        for p in bag.p:
            if p['sym']!=sym:continue
            v,n,u,pt,f=bake(p);cd=p.get('code');dm=p.get('dm');ix=cKDTree(p['v']).query(v)[1] if cd is not None else 0;C_.append(np.zeros(len(v)) if cd is None else np.broadcast_to(cd,len(p['v']))[ix]);D_.append(np.zeros((len(v),3)) if dm is None else dm[ix]);V.append(v);N.append(n);U.append(u);P.append(pt);O.append(np.full(len(v),p['opt']));F.append(f+b);b+=len(v)
        o.append(dict(V=np.vstack(V),N=np.vstack(N),U=np.vstack(U),part=np.concatenate(P),opt=np.concatenate(O),F=np.vstack(F),sym=sym,code=np.concatenate(C_),dm=np.vstack(D_)) if V else dict(V=np.zeros((0,3)),N=np.zeros((0,3)),U=np.zeros((0,2)),part=np.zeros(0,int),opt=np.zeros(0,int),F=np.zeros((0,3),int),sym=sym))
    return o
if __name__=='__main__':
    only=sys.argv[1].split(',') if len(sys.argv)>1 else None;blob=b'';H=[];AT=[]
    def put(m):
        global blob
        o=len(blob);nv,ni=len(m['V']),len(m['F'])*3;q=lambda a,t:np.asarray(a).astype(t).tobytes();a=m.get('ao',np.ones(nv))
        assert nv<65536 and abs(m['V']).max(initial=0)<6.5
        blob+=q(np.round(m['V']*5000),'<i2')+q(np.round(np.clip(m['U'],0,1)*65535),'<u2')+q(m['F'].reshape(-1),'<u2')+q(np.round(m['N']*127),'i1')+q(m['part'],'u1')+q(np.round(a*255),'u1')+q(m['opt'],'u1');blob+=b'\0'*(-len(blob)%4);cd=m.get('code')
        if cd is None or not cd.any():return[o,nv,ni]
        e=len(blob);blob+=q(np.round(m['dm']*5000),'<i2')+q(cd,'u1');blob+=b'\0'*(-len(blob)%4);return[o,nv,ni,e]
    for fn in KINDS:
        if only and fn.__name__ not in only:continue
        c=fn();n,g,f,wn,wf=pack(c.n),pack(c.g),pack(c.f),pack(c.wn),pack(c.wf)
        def placed(w):
            o=[]
            for x,y,z,s in c.wheels:
                for q in w:
                    if len(q['V']):o.append(dict(q,V=q['V']+A(x,y,z),sym=s<2,opt=np.zeros(len(q['V']))))
            return o
        ao(n+[],placed(wn));ao(f,placed(wf));pw=placed(wn);ao(pw,n);aw=[a for a in pw];
        for q,k in((wn[1],0),(wf[1],0)):q['ao']=np.clip(.35+.65*np.clip((q['V'][:,0]+.10)/.16,0,1),0,1)
        t=lambda m:sum(len(q['F'])*(2 if q['sym'] else 1) for q in m);nw=sum(1 if w[3]>=2 else 2 for w in c.wheels);near=t(n)+t(wn)*nw;far=t(f)+t(wf)*nw;opt=sum(int((q['opt'][q['F'][:,0]]>0).sum())*(2 if q['sym'] else 1) for q in n)
        bb=np.vstack([q['V'] for q in n if len(q['V'])]+[q['V']+A(x,y,z) for q in wn for x,y,z,s in c.wheels if len(q['V'])]);print(f"{c.name:7s} near {near} (optional {opt}) glass {t(g)} far {far}  z {bb[:,2].min():.2f}..{bb[:,2].max():.2f} x {abs(bb[:,0]).max():.2f} y {bb[:,1].min():.3f}..{bb[:,1].max():.2f}",flush=True)
        H.append(dict(name=c.name,L=c.L,W=c.Wd,H=c.H,r=c.rt,ws=c.ws,wheels=[[round(float(v),3) for v in w] for w in c.wheels],lf=c.lf,lr=c.lr,n=[put(q) for q in n],g=[put(q) for q in g],f=[put(q) for q in f],wn=put(wn[1]),wf=put(wf[1])))
        if c.row>=0:AT.append(dict(name=c.name,row=c.row,Lz=c.Lz,sh=c.sh,seams=c.seams,ids=c.ids,rse=c.rse,rid=c.rid,rmeta=c.rmeta,band=c.band))
    h=json.dumps(H,separators=(',',':')).encode();h+=b' '*(-(len(h)+4)%4);raw=__import__('gzip').compress(struct.pack('<I',len(h))+h+blob,9);out='site/cars.json' if not only else 'cars_part.json';json.dump({'b64':base64.b64encode(raw).decode()},open(out,'w'),separators=(',',':'));print(out,len(raw)//1024,'KB raw')
    if not only:json.dump(AT,open('cars_atlas.json','w'),default=lambda o:o.tolist())
