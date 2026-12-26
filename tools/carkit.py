# Small modelling kit for the traffic: sheet-metal shells cut by real openings, sweeps, lathes, rounded blocks.
# Metres; x left, y up, z forward. Everything on +x with sym=True is mirrored when the page loads.
import bpy,numpy as np,math
from mathutils import Vector as V2
from mathutils.geometry import delaunay_2d_cdt
from shapely.geometry import Polygon,Point,LineString,box as sbox
from shapely.prepared import prep
from scipy.spatial import cKDTree
PAINT,PLAST,FABRIC,TYRE,TRIM,CHROME,RIM,BOWL,PLATE,RED,AMBER,WHITE,GRILLE,SIGN,UNDER,SKIN,CLOTH,CANVAS,CARGO,FGLASS,CARD,LED,BOARD=range(23)
G_WIND,G_SIDE,G_LENS=0,1,2
A=lambda*a:np.array(a,float)
def nrm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
class Bag:
    def __init__(s):s.p=[]
    def add(s,v,f,part,uv=None,crease=38,opt=0,whl=0,sym=True,out=None,nv=None):
        v=np.asarray(v,float);f=np.asarray(f,int).reshape(-1,3)
        if not len(f):return
        fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ok=np.linalg.norm(fn,axis=1)>1e-10;part=np.broadcast_to(part,len(f))[ok];f=f[ok];fn=fn[ok]
        if out is None:
            c=v-v.mean(0)
            if np.einsum('ij,ij->i',c[f[:,0]],np.cross(c[f[:,1]],c[f[:,2]])).sum()<0:f=f[:,::-1]
        elif not isinstance(out,str):
            o=np.broadcast_to(np.asarray(out(v[f].mean(1)) if callable(out) else out,float),fn.shape);bad=np.einsum('ij,ij->i',fn,o)<0;f=np.where(bad[:,None],f[:,::-1],f)
        s.p.append(dict(v=v,f=f,part=part.copy(),uv=np.zeros((len(v),2)) if uv is None else np.asarray(uv,float),cr=crease,opt=opt,whl=whl,sym=sym,nv=nv))
    def tris(s):return sum(len(p['f'])*(2 if p['sym'] else 1) for p in s.p)
def bake(p):
    """corner normals with a crease angle, vertices shared where they can be"""
    v,f,uv=p['v'],p['f'],p['uv']
    if p['nv'] is not None:
        key={};K=[];F=np.zeros_like(f)
        for i,t3 in enumerate(f):
            for k,c in enumerate(t3):
                q=(int(c),int(p['part'][i]))
                if q not in key:key[q]=len(K);K.append(q)
                F[i,k]=key[q]
        K=np.array(K);n=p['nv'][K[:,0]].copy();n[(np.abs(v[K[:,0],0])<1e-4),0]=0;return v[K[:,0]],nrm(n),uv[K[:,0]],K[:,1],F
    t=cKDTree(v);w=np.arange(len(v));
    for a,b in sorted(map(tuple,t.query_pairs(2e-4,output_type='ndarray'))):w[b]=min(w[b],w[a])
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);un=nrm(fn);inc={}
    for i,t3 in enumerate(f):
        for c in t3:inc.setdefault(w[c],[]).append(i)
    cc=math.cos(math.radians(p['cr']));key={};V=[];N=[];U=[];P=[];F=np.zeros_like(f)
    for i,t3 in enumerate(f):
        for k,c in enumerate(t3):
            l=np.array(inc[w[c]]);l=l[un[l]@un[i]>cc];n=fn[l].sum(0)
            if p['sym'] and abs(v[c,0])<1e-4 and abs(n[0])<.5*np.linalg.norm(n):n[0]=0
            n=n/max(np.linalg.norm(n),1e-12);q=(int(w[c]),tuple(np.round(n*60).astype(int)),tuple(np.round(uv[c]*40000).astype(int)),int(p['part'][i]))
            if q not in key:key[q]=len(V);V.append(v[c]);N.append(n);U.append(uv[c]);P.append(p['part'][i])
            F[i,k]=key[q]
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    return np.array(V),np.array(N),np.array(U),np.array(P),F
def fillet(P,R,n):
    o=[]
    for i,p in enumerate(P):
        p=A(*p)
        if i in(0,len(P)-1) or R[i]<=0:o.append((p,i));continue
        a,b=nrm(A(*P[i-1])-p),nrm(A(*P[i+1])-p);c=np.clip(a@b,-1,1);h=math.acos(c)/2
        if h>1.53:o.append((p,i));continue
        t=min(R[i]/math.tan(h),.48*min(np.linalg.norm(A(*P[i-1])-p),np.linalg.norm(A(*P[i+1])-p)));r=t*math.tan(h);ce=p+nrm(a+b)*r/math.sin(h);u,w=p+a*t-ce,p+b*t-ce;ang=math.pi-2*h;m=max(1,min(n,round(ang/math.radians(14 if n>3 else 40))))
        for k in range(m+1):
            q=k/m;o.append((ce+(math.sin((1-q)*ang)*u+math.sin(q*ang)*w)/math.sin(ang),i))
    return o
def ring(P,r=.03,n=4,d=.16):
    """closed loop with rounded corners, counter-clockwise"""
    P=[tuple(p) for p in P]
    if Polygon(P).area*(1 if Polygon(P).exterior.is_ccw else -1)<0:P=P[::-1]
    R=r if hasattr(r,'__len__') else [r]*len(P);o=[]
    k=len(P)
    for i in range(k):
        q=fillet([P[i-1],P[i],P[(i+1)%k]],[0,R[i],0],n)[1:-1];o+=[x[0] for x in q]
    z=[]
    for i in range(len(o)):
        a,b=o[i],o[(i+1)%len(o)];l=np.linalg.norm(b-a);m=max(1,math.ceil(l/d));z+=[a+(b-a)*j/m for j in range(m)] if l>1e-5 else []
    return np.array(z)
def circ(c,r,n=20,ry=None):a=np.arange(n)*2*math.pi/n;return np.c_[c[0]+r*np.cos(a),c[1]+(ry or r)*np.sin(a)]
def tri(outer,holes=(),pts=None,regions=False):
    """triangles of a flat region; with regions=True the holes are kept as numbered regions"""
    vs=[];ed=[]
    for l in [outer,*holes]:
        l=np.asarray(l);b=len(vs);vs+=list(map(tuple,l));ed+=[(b+i,b+(i+1)%len(l)) for i in range(len(l))]
    if pts is not None:vs+=list(map(tuple,pts))
    r=delaunay_2d_cdt([V2(p) for p in vs],ed,[],0,1e-7);v=np.array([tuple(p) for p in r[0]]);f=np.array(r[2]);c=v[f].mean(1);po=prep(Polygon(outer).buffer(1e-6));ph=[prep(Polygon(h)) for h in holes];keep=[];rg=[]
    for i,q in enumerate(c):
        P=Point(q)
        if not po.contains(P):continue
        k=next((j+1 for j,h in enumerate(ph) if h.contains(P)),0)
        if k and not regions:continue
        keep.append(i);rg.append(k)
    return(v,f[keep],np.array(rg)) if regions else (v,f[keep])
class Shell:
    """a skin that runs from the front valance over the roof to the rear valance, and rolls over into the sides"""
    def __init__(s,keys,W,hw,near=True,dmax=.2):
        P=[(k[0],k[1]) for k in keys];R=[k[2] for k in keys];q=fillet(P,R if near else [r if r>=.09 else 0 for r in R],8 if near else 1);S=[];
        for i,(p,k) in enumerate(q):
            if i:
                a,ka=q[i-1];l=np.linalg.norm(p-a);m=max(1,math.ceil(l/dmax))
                for j in range(1,m):t=j/m;S.append((a+(p-a)*t,ka+(k-ka)*t))
            S.append((p,k))
        s.P=np.array([x[0] for x in S]);kk=np.array([x[1] for x in S],float);ix=np.arange(len(keys));s.c=np.interp(kk,ix,[k[3] for k in keys]);s.r=np.interp(kk,ix,[min(k[4],k[2]*.92) if k[2]>0 else k[4] for k in keys])
        d=np.diff(s.P,axis=0);l=np.linalg.norm(d,axis=1);s.s=np.r_[0,np.cumsum(l)];s.S=s.s[-1];t=d/l[:,None];n=np.c_[t[:,1],-t[:,0]];a=np.vstack([n[:1],n]);b=np.vstack([n,n[-1:]]);m=nrm(a+b);s.N=m/np.maximum(np.einsum('ij,ij->i',m,b),.6)[:,None]
        s.W=W;s.hw=hw;s.near=near
    def at(s,S,f,off=0.):
        S=np.asarray(S,float);f=np.asarray(f,float);p=np.c_[np.interp(S,s.s,s.P[:,0]),np.interp(S,s.s,s.P[:,1])];N=np.c_[np.interp(S,s.s,s.N[:,0]),np.interp(S,s.s,s.N[:,1])];c=np.interp(S,s.s,s.c);r=np.interp(S,s.s,s.r);g=np.clip(f,0,1);th=np.clip(f-1,0,1)*math.pi/2
        o=np.where(f<=1,c*(1-g*g),-r*(1-np.cos(th)));q=p+N*o[:,None];w=s.W(q[:,0],q[:,1]);x=np.where(f<=1,g*(w-r),w-r+r*np.sin(th));n3=np.c_[np.where(f>1,np.sin(th),2*c*g/np.maximum(w,.2)),N[:,1]*np.cos(th),N[:,0]*np.cos(th)];n3=nrm(n3)
        return np.c_[x,q[:,1],q[:,0]]+n3*np.broadcast_to(off,len(S))[:,None],n3
    def sat(s,v,axis='y',end='f'):
        """arc length where the skin passes height y (front or rear end) or station z (top)"""
        q=s.P[:,1] if axis=='y' else s.P[:,0];n=len(q);rg=range(n-1) if end=='f' else range(n-2,-1,-1)
        for i in rg:
            a,b=q[i],q[i+1]
            if min(a,b)-1e-9<=v<=max(a,b)+1e-9 and a!=b:return s.s[i]+(v-a)/(b-a)*(s.s[i+1]-s.s[i])
        raise ValueError((v,axis,end))
    def dn(s,S,f):
        """true surface normal, by small steps along and across the skin"""
        S=np.asarray(S,float);f=np.asarray(f,float);e=.012;h=.03;a=s.at(np.clip(S+e,0,s.S),f)[0]-s.at(np.clip(S-e,0,s.S),f)[0];lo=np.where(f>1,np.maximum(f-h,1),np.maximum(f-h,0));hi=np.where(f<1,np.minimum(f+h,1),np.minimum(f+h,2));b=s.at(S,hi)[0]-s.at(S,lo)[0];n=nrm(np.cross(a,b));r=s.at(S,f)[1];return n*np.sign(np.einsum('ij,ij->i',n,r))[:,None]
    def fx(s,S,x):
        p=np.c_[np.interp(S,s.s,s.P[:,0]),np.interp(S,s.s,s.P[:,1])];w=s.W(p[:,0],p[:,1])-np.interp(S,s.s,s.r);x=np.asarray(x,float);return np.where(x<=w,x/w,1+np.clip((x-w)/np.interp(S,s.s,s.r),0,.999))
    def chart(s,S,f):return np.c_[S,np.where(np.asarray(f)<=1,np.asarray(f)*s.hw,s.hw+(np.asarray(f)-1)*.08)]
    def unch(s,q):v=q[:,1];return q[:,0],np.where(v<=s.hw+1e-9,v/s.hw,1+(v-s.hw)/.08)
    def xy(s,loop,end='f',axis='y'):
        """loop given as (x, y) on an end face, or (x, z) on top -> chart"""
        loop=np.asarray(loop);S=np.array([s.sat(b,axis,end) for b in loop[:,1]]);return s.chart(S,s.fx(S,np.maximum(loop[:,0],0)))
    def ribbon(s,bag,part=PAINT,holes=(),uv=None,cols=(0,.34,.67,.9,1,1.33,1.67,2),opt=0,rg=None,clip=None,off=0.):
        """holes in chart coordinates. rg = part numbers: holes stay as filled regions of that material"""
        g=np.array([(a,b) for a in s.s for b in s.chart(np.zeros(1)+a,np.zeros(1))[:,1]*0+0 for b in s.chart(np.full(len(cols),a),np.array(cols))[:,1]]);v1=s.hw+.08
        if holes:
            hp=[Polygon(h) for h in holes];keep=[not any(h.distance(Point(q))<.022 for h in hp) or q[1]>v1-1e-6 or q[0] in(0,s.S) and not any(h.contains(Point(q)) for h in hp) for q in g];g=g[keep]
            if s.near: # a ring of points round every opening keeps the reflections smooth there
                hb=[h.buffer(.034,quad_segs=3) for h in hp];big=__import__('shapely').box(.01,.0,s.S-.01,s.hw);ex=[]
                for h in hb:
                    e=h.exterior;ex+=[(p.x,p.y) for p in (e.interpolate(t) for t in np.arange(0,e.length,.075)) if big.contains(p) and p.y>.01 and not any(o.distance(p)<.02 for o in hp)]
                if ex:g=np.vstack([[q for q in g if min(math.hypot(q[0]-a,q[1]-b) for a,b in ex)>.022 or q[1]>s.hw],ex])
        outer=[(0,0),(s.S,0),(s.S,v1),(0,v1)];hs=[]
        for h in holes:
            q=Polygon(h).intersection(sbox(0,0,s.S,v1));hs.append(np.array(q.exterior.coords)[:-1])
        v,f,r=tri(outer,hs,g,True);S,F=s.unch(v)
        if rg is None:f=f[r==0];pp=part
        else:pp=np.array([part,*rg])[r]
        if clip:
            m=np.array([clip(a) for a in S[f].mean(1)]);f=f[m];pp=pp if np.isscalar(pp) else pp[m]
        x,n=s.at(S,F,off);bag.add(x,f,pp,uv(S,v[:,1]) if uv else None,out=lambda c,x=x,n=n:n[cKDTree(x).query(c)[1]],opt=opt,nv=s.dn(S,F) if s.near else None);return v,f
    def bound(s):p,_=s.at(s.s,np.full(len(s.s),2.));return p[:,[2,1]]
    def side(s,bag,cut=None,win=(),part=PAINT,uv=None,d=.17,rows=(),flange=.05,opt=0,rg=None,mask=None,fpart=None):
        b=s.bound();P=Polygon(b)
        if not P.is_valid:print('side polygon folds',__import__('shapely').validation.explain_validity(P));P=P.buffer(0)
        if mask is not None:P=P.intersection(mask)
        if cut is not None:P=P.difference(cut)
        P=max(P.geoms,key=lambda g:g.area) if hasattr(P,'geoms') else P
        o=np.array(P.exterior.coords)[:-1];z0,y0,z1,y1=P.bounds;ys=np.unique(np.r_[np.arange(y0,y1,d),rows]);g=[(z,y) for y in ys for z in np.arange(z0+d/2,z1,d)];wp=[Polygon(w) for w in win];e=P.exterior;g=[q for q in g if P.contains(Point(q)) and e.distance(Point(q))>.03 and not any(w.distance(Point(q))<.03 for w in wp)]
        v,f,r=tri(o,win,np.array(g) if g else None,True);pp=part
        if rg is None:f=f[r==0]
        else:pp=np.array([part,*rg])[r]
        x=s.W(v[:,0],v[:,1]);bag.add(np.c_[x,v[:,1],v[:,0]],f,pp,uv(v[:,0],v[:,1]) if uv else None,out=(1,0,0),opt=opt,nv=s.sn(v) if s.near else None)
        if flange:
            bl=LineString(b);n=len(o);on=[bl.distance(Point((o[i]+o[(i+1)%n])/2))<1e-4 for i in range(n)];X=s.W(o[:,0],o[:,1]);vv=[];ff=[]
            for i in range(n):
                if on[i]:continue
                j=(i+1)%n;k=len(vv);vv+=[(X[i],o[i,1],o[i,0]),(X[j],o[j,1],o[j,0]),(X[j]-flange,o[j,1],o[j,0]),(X[i]-flange,o[i,1],o[i,0])];ff+=[(k,k+1,k+2),(k,k+2,k+3)]
            if vv:
                cz,cy=P.centroid.x,P.centroid.y;w=np.array(vv);bag.add(w,ff,part if fpart is None else fpart,uv(w[:,2],w[:,1]) if uv else None,out=lambda c:np.array([(0,-1,0) if not P.contains(Point(q[2],q[1]-.01)) else (0,1,0) if not P.contains(Point(q[2],q[1]+.01)) else (0,0,1 if not P.contains(Point(q[2]+.01,q[1])) else -1) for q in c]),opt=opt)
        return P
    def sn(s,p):
        z,y=p[:,0],p[:,1];h=.01;dz=(s.W(z+h,y)-s.W(z-h,y))/(2*h);dy=(s.W(z,y+h)-s.W(z,y-h))/(2*h);return nrm(np.c_[np.ones(len(z)),-dy,-dz])
    def sp(s,p):return np.c_[s.W(p[:,0],p[:,1]),p[:,1],p[:,0]]
def trim(bag,p,n,sec,part,closed=True,crease=38,opt=0,sym=True,flip=False,ends=False):
    """sweep a section (outward along the surface, height above it) round a loop that lies on a surface"""
    p=np.asarray(p,float);n=np.asarray(n,float);t=nrm(np.roll(p,-1,0)-np.roll(p,1,0))
    if not closed:t[0]=nrm(p[1]-p[0]);t[-1]=nrm(p[-1]-p[-2])
    b=nrm(np.cross(t,n))*(-1 if flip else 1);k=len(sec);v=np.vstack([p+b*a+n*h for a,h in sec]);N=len(p);f=[]
    for i in range(k-1):
        for j in range(N if closed else N-1):a,c=i*N+j,i*N+(j+1)%N;f+=[(a,c,c+N),(a,c+N,a+N)]
    mid=np.vstack([p]*(k));bag.add(v,f,part,crease=crease,opt=opt,sym=sym,out=lambda c:n[cKDTree(p).query(c)[1]]*.35+(c-p[cKDTree(p).query(c)[1]])*30)
def sweep(bag,path,sec,part,up=(0,1,0),crease=38,opt=0,sym=False,cap=True):
    """closed section (side, up) along an open path"""
    p=np.asarray(path,float);t=np.gradient(p,axis=0) if len(p)>2 else np.repeat([p[1]-p[0]],2,0);t=nrm(t);a=nrm(np.cross(t,np.broadcast_to(np.asarray(up,float),t.shape)));u=np.cross(a,t);k=len(sec);v=np.vstack([p[i]+np.outer(np.asarray(sec)[:,0],a[i])+np.outer(np.asarray(sec)[:,1],u[i]) for i in range(len(p))]);f=[]
    for i in range(len(p)-1):
        for j in range(k):q,w=i*k+j,i*k+(j+1)%k;f+=[(q,w,w+k),(q,w+k,q+k)]
    if cap:
        tv,tf=tri(sec);m={tuple(np.round(x,6)):i for i,x in enumerate(np.asarray(sec,float))}
        for x in tf:
            q=[min(range(k),key=lambda i:abs(sec[i][0]-tv[y][0])+abs(sec[i][1]-tv[y][1])) for y in x];f+=[tuple(q),tuple((len(p)-1)*k+y for y in q[::-1])]
    bag.add(v,f,part,crease=crease,opt=opt,sym=sym)
def tube(bag,p,r,part,k=6,opt=0,sym=False,cap=False):
    a=np.arange(k)*2*math.pi/k;p=np.asarray(p,float);d=p[-1]-p[0];sweep(bag,p,[(r*math.cos(x),r*math.sin(x)) for x in a],part,up=(0,1,0) if abs(d[1])<.8*np.linalg.norm(d) else (0,0,1),crease=80,opt=opt,sym=sym,cap=cap)
def lathe(bag,pr,part,c=(0,0,0),ax='x',k=20,crease=38,opt=0,sym=False,uv=None,close=False,arc=None):
    a=np.linspace(0,2*math.pi,k+1) if arc is None else np.linspace(*arc,k+1);v=[];U=[]
    for h,r in pr:
        q=np.c_[np.full(k+1,h),r*np.sin(a),r*np.cos(a)];q={'x':q,'y':q[:,[1,0,2]],'z':q[:,[1,2,0]]}[ax];v.append(q+A(*c));U.append(np.c_[np.full(k+1,r),np.linspace(0,1,k+1)])
    f=[];n=len(pr)
    for i in range(n if close else n-1):
        for j in range(k):b=i*(k+1)+j;d=((i+1)%n)*(k+1)+j;f+=[(b,d,d+1),(b,d+1,b+1)]
    bag.add(np.vstack(v),f,part,uv=np.vstack(U) if uv else None,crease=crease,opt=opt,sym=sym)
def block(bag,c,h,part,r=.015,rot=None,taper=(1,1),opt=0,sym=False,seg=1,crease=75,tag=None):
    """rounded box: c centre, h half sizes; taper shrinks the top in x and z"""
    h=np.array(h,float);r=min(r,h.min()*.95);g=[];
    ang=[0] if r<=.0005 else np.linspace(0,math.pi/2,seg+1)
    import itertools
    pts=[]
    for sx,sy,sz in itertools.product((-1,1),repeat=3):
        for q in ([(1,0,0),(0,1,0),(0,0,1)] if seg==1 else [(1,0,0),(0,1,0),(0,0,1),(.707,.707,0),(.707,0,.707),(0,.707,.707),(.577,.577,.577)]):pts.append([(h[i]-r+r*q[i])*(sx,sy,sz)[i] for i in range(3)])
    from scipy.spatial import ConvexHull
    v=np.unique(np.round(np.array(pts),6),axis=0);H=ConvexHull(v,qhull_options='QJ' if seg>1 else 'Qt');f=H.simplices;fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=np.einsum('ij,ij->i',fn,v[f].mean(1))<0;f=np.where(bad[:,None],f[:,::-1],f)
    t=(v[:,1]+h[1])/(2*h[1]);v=v.copy();v[:,0]*=1+(taper[0]-1)*t;v[:,2]*=1+(taper[1]-1)*t
    if rot is not None:v=v@np.asarray(rot).T
    bag.add(v+A(*c),f,part,crease=crease,opt=opt,sym=sym,out='keep',uv=None if tag is None else np.tile([tag,.5],(len(v),1)))
def RX(a):c,s=math.cos(a),math.sin(a);return A([1,0,0],[0,c,-s],[0,s,c])
def RY(a):c,s=math.cos(a),math.sin(a);return A([c,0,s],[0,1,0],[-s,0,c])
def RZ(a):c,s=math.cos(a),math.sin(a);return A([c,-s,0],[s,c,0],[0,0,1])
def ball(bag,c,r,part,k=8,m=6,opt=0,sym=False,rot=None):
    a=np.linspace(0,2*math.pi,k,endpoint=False);v=[(0,1,0)];
    for i in range(1,m):t=math.pi*i/m;v+=[(math.sin(t)*math.sin(x),math.cos(t),math.sin(t)*math.cos(x)) for x in a]
    v.append((0,-1,0));f=[(0,1+j,1+(j+1)%k) for j in range(k)];L=len(v)-1
    for i in range(m-2):
        for j in range(k):b=1+i*k+j;d=1+i*k+(j+1)%k;f+=[(b,b+k,d+k),(b,d+k,d)]
    f+=[(L,1+(m-2)*k+(j+1)%k,1+(m-2)*k+j) for j in range(k)];v=np.array(v)*np.broadcast_to(r,3)
    if rot is not None:v=v@np.asarray(rot).T
    bag.add(v+A(*c),f,part,crease=100,opt=opt,sym=sym)
def quad(bag,p,part,uv=((0,0),(1,0),(1,1),(0,1)),opt=0,sym=False,out='keep'):bag.add(p,[(0,1,2),(0,2,3)],part,uv=uv,opt=opt,sym=sym,out=out)
