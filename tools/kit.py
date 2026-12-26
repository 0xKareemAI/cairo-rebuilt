# modelling kit: x east, y north, z up, metres. Every triangle carries a material number and a tint.
import numpy as np,math,shapely,mapbox_earcut as ec
from shapely import Polygon,box as Bx,affinity as af,get_parts
STONE,PLAS,MARB,LEAD,GLASS,GILT,WOOD,BRNZ,CONC,PINK,ABLQ,FAI,PAVE,GRAN,GLOW,BRICK,CLOTH,ROCK,ALAB,GRASS=range(20)
polys=lambda g:[p for p in get_parts(g) if p.geom_type=='Polygon' and p.area>1e-4]
W3=(1.,1.,1.)
def tri2(p):
    rs=[np.array(r.coords)[:-1,:2] for r in [p.exterior,*p.interiors]];v=np.concatenate(rs);t=ec.triangulate_float64(v,np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1,3);a=v[t[:,1]]-v[t[:,0]];b=v[t[:,2]]-v[t[:,0]];f=a[:,0]*b[:,1]-a[:,1]*b[:,0]<0;t[f]=t[f][:,[0,2,1]];return v,t
class M:
    def __init__(s):s.V=[];s.N=[];s.F=[];s.A=[];s.n=0;s.T=np.eye(4)
    def add(s,v,n,f,mat,col=W3):
        v=np.asarray(v,float).reshape(-1,3);n=np.broadcast_to(np.asarray(n,float),v.shape)
        s.V.append(v);s.N.append(n);s.F.append(np.asarray(f,int).reshape(-1,3)+s.n);s.A.append(np.broadcast_to(np.array([mat,*col],float),(len(v),4)));s.n+=len(v)
    def get(s):return np.concatenate(s.V),np.concatenate(s.N),np.concatenate(s.F),np.concatenate(s.A)
    def tris(s):return sum(len(f) for f in s.F)
    def join(s,o,R=None,t=(0,0,0),k=1.):
        if not o.V:return
        v,n,f,a=o.get()
        if R is not None:v=v@R.T;n=n@R.T
        s.V.append(v*k+np.array(t));s.N.append(n);s.F.append(f+s.n);s.A.append(a);s.n+=len(v)
    # flat polygon p (2-D) placed on a frame: origin o, axes u,v, normal n, pushed out by d
    def flat(s,p,fr,d,mat,col=W3,flip=False):
        o,u,v,n=fr
        for q in polys(p):
            a,t=tri2(q);s.add(o+a[:,:1]*u+a[:,1:]*v+n*d,-n if flip else n,t[:,::-1] if flip else t,mat,col)
    def rim(s,p,fr,d0,d1,mat,col=W3,inward=False):
        o,u,v,n=fr
        for q in polys(p):
            q=shapely.geometry.polygon.orient(q,1)
            for r in [q.exterior,*q.interiors]:
                c=np.array(r.coords)[:,:2];a,b=c[:-1],c[1:];e=b-a;l=np.hypot(*e.T);k=l>1e-6;a,b,e,l=a[k],b[k],e[k],l[k];m=(e[:,1:]*u-e[:,:1]*v)/l[:,None]
                if inward:m=-m
                P=lambda c,d:o+c[:,:1]*u+c[:,1:]*v+n*d
                q4=np.stack([P(a,d0),P(b,d0),P(b,d1),P(a,d1)],1).reshape(-1,3);i=np.arange(len(a))[:,None]*4;f=np.concatenate([i+[0,1,2],i+[0,2,3]])
                s.add(q4,np.repeat(m,4,0),f[:,::-1] if inward else f,mat,col)
    def extr(s,p,fr,d0,d1,mat,col=W3,front=True,back=True,smat=None):
        if front:s.flat(p,fr,d1,mat,col)
        if back:s.flat(p,fr,d0,mat,col,True)
        s.rim(p,fr,d0,d1,mat if smat is None else smat,col)
    def prism(s,p,z0,z1,mat,col=W3,top=True,tmat=None,bottom=False):
        s.extr(p,UP,z0,z1,mat,col,front=False,back=bottom)
        if top:s.flat(p,UP,z1,mat if tmat is None else tmat,col)
    def box(s,cx,cy,z0,lx,ly,h,a=0.,mat=STONE,col=W3,bottom=False,tmat=None):s.prism(af.rotate(Bx(cx-lx/2,cy-ly/2,cx+lx/2,cy+ly/2),a,origin=(cx,cy),use_radians=True),z0,z0+h,mat,col,bottom=bottom,tmat=tmat)
    # wall face with recesses. kids: (shape, depth, mat, col, kids)
    def face(s,p,fr,mat,col=W3,kids=(),d=0.):
        r=p
        if kids:
            U=shapely.union_all([k[0] for k in kids]);r=p.difference(U)
        s.flat(r,fr,d,mat,col)
        for k in kids:
            sh=k[0].intersection(p)
            if sh.is_empty:continue
            dd=k[1];m2,c2=k[2],k[3] if len(k)>3 else W3;kk=k[4] if len(k)>4 else ();rm=k[5] if len(k)>5 else mat
            if dd>0:s.rim(sh,fr,d-dd,d,rm,col,inward=True)
            else:s.rim(sh,fr,d,d-dd,m2,c2)
            s.face(sh,fr,m2,c2,kk,d-dd)
    # curved surface from a function of (theta 0..1, t 0..1)
    def surf(s,fn,nu,nv,mat,col=W3,closed=True):
        u=np.linspace(0,1,nu+1);t=np.linspace(0,1,nv+1) if np.isscalar(nv) else np.asarray(nv,float);nv=len(t)-1;U,Tt=np.meshgrid(u,t);P=fn(U,Tt);e=1e-3
        du=fn(U+e,Tt)-fn(U-e,Tt);dv=fn(U,np.clip(Tt+e,0,1))-fn(U,np.clip(Tt-e,0,1));n=np.cross(du,dv);l=np.linalg.norm(n,axis=2,keepdims=True);n=np.where(l>1e-12,n/np.maximum(l,1e-12),[0,0,1.])
        i=(np.arange(nv)[:,None]*(nu+1)+np.arange(nu)).ravel();f=np.concatenate([np.c_[i,i+1,i+nu+2],np.c_[i,i+nu+2,i+nu+1]]);s.add(P.reshape(-1,3),n.reshape(-1,3),f,mat,col)
    # turned profile [(r,z)...]; n sides; smooth or faceted
    def lathe(s,cx,cy,z,prof,n,mat,col=W3,smooth=True,rot=0.,cap=True):
        pr=np.array(prof,float);a=np.arange(n+1)/n*2*math.pi+rot;c,q=np.cos(a),np.sin(a)
        for (r0,z0),(r1,z1) in zip(pr[:-1],pr[1:]):
            if abs(r0-r1)<1e-6 and abs(z0-z1)<1e-6:continue
            nz=(r0-r1);nr=(z1-z0);l=math.hypot(nz,nr)
            if smooth:
                v=np.concatenate([np.c_[cx+r0*c,cy+r0*q,np.full(n+1,z+z0)],np.c_[cx+r1*c,cy+r1*q,np.full(n+1,z+z1)]]);nn=np.c_[c*nr/l,q*nr/l,np.full(n+1,nz/l)];i=np.arange(n);s.add(v,np.concatenate([nn,nn]),np.concatenate([np.c_[i,i+1,i+n+2],np.c_[i,i+n+2,i+n+1]]),mat,col)
            else:
                am=(a[:-1]+a[1:])/2;k=math.cos(math.pi/n);nr2=nr;nz2=nz*k;l=math.hypot(nr2,nz2);nn=np.c_[np.cos(am)*nr2/l,np.sin(am)*nr2/l,np.full(n,nz2/l)]
                v=np.stack([np.c_[cx+r0*c[:-1],cy+r0*q[:-1],np.full(n,z+z0)],np.c_[cx+r0*c[1:],cy+r0*q[1:],np.full(n,z+z0)],np.c_[cx+r1*c[1:],cy+r1*q[1:],np.full(n,z+z1)],np.c_[cx+r1*c[:-1],cy+r1*q[:-1],np.full(n,z+z1)]],1).reshape(-1,3);i=np.arange(n)[:,None]*4;s.add(v,np.repeat(nn,4,0),np.concatenate([i+[0,1,2],i+[0,2,3]]),mat,col)
        if cap and pr[-1][0]>.02:s.prism(Polygon(np.c_[cx+pr[-1][0]*c[:-1],cy+pr[-1][0]*q[:-1]]),z+pr[-1][1]-.001,z+pr[-1][1],mat,col)
UP=(np.zeros(3),np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,1.]))
def fr_edge(a,b,z=0.):
    """frame on a wall from a to b (outside on the right of a->b), u along the wall, v up"""
    a=np.array(a[:2],float);b=np.array(b[:2],float);d=b-a;L=float(np.hypot(*d));u=np.array([*(d/L),0.]);n=np.array([u[1],-u[0],0.]);return (np.array([*a,z]),u,np.array([0,0,1.]),n),L
def edges(p,ext=True):
    p=shapely.geometry.polygon.orient(p,1);c=np.array(p.exterior.coords)[:,:2];return list(zip(c[:-1],c[1:]))
rect=lambda x0,y0,x1,y1:Bx(x0,y0,x1,y1)
def arch(xc,w,y0,h,kind='pointed',n=7):
    """opening of width w and total height h"""
    R=w/2;k={'round':.5,'pointed':.68,'keel':.72,'seg':.2,'flat':0,'horse':.62,'tudor':.4}[kind]*w;ys=y0+h-k;pts=[(xc-R,y0),(xc+R,y0)]
    if kind=='flat':return Bx(xc-R,y0,xc+R,y0+h)
    t=np.linspace(0,1,n+1)
    if kind=='round':a=t*math.pi;pts+=[(xc+R*math.cos(x),ys+R*math.sin(x)) for x in a]
    elif kind=='seg':pts+=[(xc+R*(1-2*x),ys+k*math.sin(math.pi*x)) for x in t]
    elif kind=='keel':
        f=lambda x:(1-x)**.55*(1-.18*math.sin(math.pi*(1-x)**1.)) if x<1 else 0
        pts+=[(xc+R*x,ys+k*(1-x**2.3)**.72) for x in np.linspace(1,0,n+1)]+[(xc-R*x,ys+k*(1-x**2.3)**.72) for x in np.linspace(0,1,n+1)[1:]]
    else:
        c=(k*k-R*R)/(2*R) if k>R else 0;rr=R+c;pts+=[(xc-c+rr*math.cos(x),ys+rr*math.sin(x)) for x in np.linspace(0,math.acos(c/rr),n+1)]+[(xc+c-rr*math.cos(x),ys+rr*math.sin(x)) for x in np.linspace(math.acos(c/rr),0,n+1)[1:]]
    return Polygon(pts).buffer(0)
def stal(xc,w,y0,h,st=3):
    """rectangle whose top steps inward like a stalactite hood"""
    s=w*.10;t=w*.13;p=[(xc-w/2,y0),(xc+w/2,y0)];y=y0+h-t*st;R=[]
    for i in range(st):R+=[(xc+w/2-s*i,y+t*i),(xc+w/2-s*i,y+t*(i+1))]
    p+=R+[(2*xc-a,b) for a,b in R[::-1]];return Polygon(p)
circ=lambda x,y,r,n=14:Polygon([(x+r*math.cos(a),y+r*math.sin(a)) for a in np.arange(n)/n*2*math.pi])
MER={'step':lambda w,h:Polygon([(-.5*w,0),(.5*w,0),(.5*w,.3*h),(.33*w,.3*h),(.33*w,.55*h),(.18*w,.55*h),(.18*w,.8*h),(.07*w,h),(-.07*w,h),(-.18*w,.8*h),(-.18*w,.55*h),(-.33*w,.55*h),(-.33*w,.3*h),(-.5*w,.3*h)]),
 'fleur':lambda w,h:Polygon([(-.34*w,0),(.34*w,0),(.30*w,.16*h),(.46*w,.34*h),(.44*w,.52*h),(.24*w,.60*h),(.20*w,.78*h),(0,h),(-.20*w,.78*h),(-.24*w,.60*h),(-.44*w,.52*h),(-.46*w,.34*h),(-.30*w,.16*h)]),
 'round':lambda w,h:Polygon([(-.4*w,0),(.4*w,0),(.4*w,.6*h),(.30*w,.86*h),(.14*w,.98*h),(-.14*w,.98*h),(-.30*w,.86*h),(-.4*w,.6*h)]),
 'tulun':lambda w,h:Polygon([(-.49*w,0),(.49*w,0),(.49*w,.10*h),(.16*w,.16*h),(.14*w,.36*h),(.49*w,.44*h),(.49*w,.56*h),(.22*w,.62*h),(.24*w,.84*h),(.10*w,h),(-.10*w,h),(-.24*w,.84*h),(-.22*w,.62*h),(-.49*w,.56*h),(-.49*w,.44*h),(-.14*w,.36*h),(-.16*w,.16*h),(-.49*w,.10*h)])}
def merlons(m,p,z,kind='step',w=1.,h=1.2,th=.34,mat=STONE,col=W3,inset=.05,gap=1.12):
    for a,b in (edges(p) if hasattr(p,'exterior') else p):
        fr,L=fr_edge(a,b,z);n=int((L-.1)/(w*gap))
        if n<1:continue
        sh=MER[kind](w,h);s=L/n
        for i in range(n):m.extr(af.translate(sh,(i+.5)*s,0),fr,-inset-th,-inset,mat,col)
def cornice(m,p,z,prof=((.0,0),(.22,.18),(.22,.42),(.40,.52),(.40,.78),(0,.80)),mat=STONE,col=W3):
    """moulding running round polygon p; prof = (out, up)"""
    for a,b in (edges(p) if hasattr(p,'exterior') else p):
        fr,L=fr_edge(a,b,z);o,u,v,n=fr
        for (d0,y0),(d1,y1) in zip(prof[:-1],prof[1:]):
            e=np.array([y1-y0,-(d1-d0)]);l=np.hypot(*e)
            if l<1e-6:continue
            nn=(n*e[0]+v*e[1])/l;P=lambda x,d,y:o+u*x+n*d+v*y
            m.add([P(-d0,d0,y0),P(L+d0,d0,y0),P(L+d1,d1,y1),P(-d1,d1,y1)],nn,[[0,1,2],[0,2,3]],mat,col)
def win(kind='rect',x=0,y=0,w=1.2,h=2.,d=.32,grid=False,mat=GLASS,frame=None):
    """window as a recess with bars"""
    sh=rect(x-w/2,y,x+w/2,y+h) if kind=='rect' else circ(x,y+h/2,h/2) if kind=='oc' else arch(x,w,y,h,kind)
    kids=[]
    if grid:
        nx=max(2,round(w/.32));ny=max(2,round(h/.36));bw=.045;bars=shapely.union_all([rect(x-w/2+i*w/nx-bw,y,x-w/2+i*w/nx+bw,y+h) for i in range(1,nx)]+[rect(x-w/2,y+i*h/ny-bw,x+w/2,y+i*h/ny+bw) for i in range(1,ny)]).intersection(sh);kids=[(q,-.07,BRNZ,W3) for q in polys(bars)]
    return (sh,d,mat,W3,kids)
def finial(m,x,y,z,s=1.,mat=GILT):
    m.lathe(x,y,z,[(.10*s,0),(.07*s,.25*s),(.26*s,.45*s),(.26*s,.62*s),(.07*s,.82*s),(.05*s,1.*s),(.17*s,1.15*s),(.05*s,1.32*s),(.04*s,1.55*s)],8,mat,cap=False)
    ang=np.linspace(-1.05,math.pi+1.05,13);R=.42*s;o=[(R*math.cos(a),R*math.sin(a)+2.0*s) for a in ang];i=[(.80*R*math.cos(a),.80*R*math.sin(a)*.96+2.0*s+.10*s) for a in ang[::-1]];m.extr(Polygon(o+i).buffer(0),(np.array([x,y,z]),np.array([.7071,.7071,0]),np.array([0,0,1.]),np.array([.7071,-.7071,0])),-.05*s,.05*s,mat)
def dome(m,x,y,z,r,kind='mamluk',mat=STONE,col=W3,drum=.45,nw=12,ribs=0,chev=0,dmat=None,fin=True,seg=None,hk=1.18,lo=False):
    """drum with arched windows, then the shell"""
    n=seg or (max(ribs*4,48) if ribs else 48);dm=mat if dmat is None else dmat;hd=drum*r
    if lo:n=20;ribs=chev=0
    if hd>0:
        m.lathe(x,y,z,[(r*1.0,0),(r*1.0,hd*.82),(r*1.05,hd*.88),(r*1.05,hd)],24 if lo else 36,dm,col,cap=False)
        if nw and not lo:
            for i in range(nw):
                a=i/nw*2*math.pi+.13;c,s=math.cos(a),math.sin(a);w=min(.62*2*math.pi*r/nw,hd*.55);h=hd*.62;fr=(np.array([x+(r*math.cos(w/2/r)-.02)*c,y+(r*math.cos(w/2/r)-.02)*s,z+hd*.12]),np.array([-s,c,0]),np.array([0,0,1.]),np.array([c,s,0]))
                a1=arch(0,w,0,h,'pointed',5);a2=arch(0,w*.66,.06*h,h*.80,'pointed',5);m.extr(a1.difference(a2),fr,0,.16+.03*r*.2,dm,col,back=False);m.flat(a2,fr,.06,GLASS)
    p={'mamluk':(.10,.95,hk),'ottoman':(0,1.,.98),'flat':(0,1.,.62),'bulb':(.0,1.,1.25)}[kind];H=r*p[2];z1=z+hd
    def fn(U,T):
        a=U*2*math.pi;b=T*math.pi/2;st=p[0]
        rr=np.cos(b)**(p[1]) if kind!='bulb' else np.cos(b)**.8*(1+.16*np.sin(np.clip(T*3.2,0,math.pi)))
        zz=np.where(T<st,T/max(st,1e-6)*st*.9,0)+np.where(T>=st,np.sin(b),np.sin(b)) if False else np.sin(b)
        if kind=='mamluk':rr=np.clip(1-T**2.25,0,1)**.62;zz=T
        k=r*rr
        if ribs:k=k+r*.035*(np.abs(np.sin(U*math.pi*ribs))*1.6-.8)*np.minimum(1,rr*1.5)*np.minimum(1,(T+.02)*12)
        if chev:k=k+r*.022*np.sign(np.sin(U*2*math.pi*chev+0*T))*0+r*.02*(np.abs(((T*9+np.abs((U*chev)%1-.5)*2.)%1)-.5)*4-1)*np.minimum(1,rr*1.6)
        return np.stack([x+k*np.cos(a),y+k*np.sin(a),z1+H*zz],2)
    m.surf(fn,n,(8 if lo else 40 if chev else 18),mat,col)
    if fin and not lo:finial(m,x,y,z1+H-.1,max(.5,r*.16))
def ring_pts(k,n,r,rot=0.):
    a=np.arange(n)/n*2*math.pi+rot
    if k==4:      # square with n points round it
        c,s=np.cos(a),np.sin(a);q=r/np.maximum(abs(c),abs(s));return np.c_[c*q,s*q]
    return np.c_[np.cos(a)*r,np.sin(a)*r]
def loft(m,x,y,A,z0,B,z1,mat,col=W3):
    n=len(A)
    for i in range(n):
        j=(i+1)%n;v=np.array([[*A[i],z0],[*A[j],z0],[*B[j],z1],[*B[i],z1]]);v[:,0]+=x;v[:,1]+=y;nn=np.cross(v[1]-v[0],v[2]-v[0]);nn2=np.cross(v[2]-v[0],v[3]-v[0]);nn=nn+nn2;l=np.linalg.norm(nn)
        if l>1e-9:m.add(v,nn/l,[[0,1,2],[0,2,3]],mat,col)
def balcony(m,x,y,z,r,n=8,k=1.5,mat=STONE,col=W3,rail=True,lo=False,h=None):
    """stalactite corbels, slab and pierced parapet. returns floor height"""
    H=h or r*.62;tiers=2 if lo else 4
    for t in range(tiers):
        r0=r*(1+(k-1)*(t)/tiers);r1=r*(1+(k-1)*(t+1)/tiers);z0=z+H*t/tiers;z1=z+H*(t+1)/tiers;q=n*(2 if lo else 4)
        a=np.arange(q)/q*2*math.pi;off=(np.arange(q)%2)*(r1-r0)*.9*(0 if lo else 1);A=np.c_[np.cos(a)*(r0+0*off),np.sin(a)*r0];B=np.c_[np.cos(a)*(r1-off),np.sin(a)*(r1-off)];loft(m,x,y,A,z0,B,z1,mat,col)
    R=r*k;m.lathe(x,y,z+H,[(R*.9,0),(R*1.04,0),(R*1.04,.22),(0.01,.22)],24 if n>8 else n*2,mat,col,smooth=False,cap=False)
    zf=z+H+.22
    if rail:
        for i in range(n if n<=8 else 12):
            nn=n if n<=8 else 12;a0=(i)/nn*2*math.pi;a1=(i+1)/nn*2*math.pi;p0=(x+R*math.cos(a0),y+R*math.sin(a0));p1=(x+R*math.cos(a1),y+R*math.sin(a1));fr,L=fr_edge(p0,p1,zf);ph=min(1.1,r*.45);sh=rect(0,0,L,ph)
            if not lo:
                c=max(2,int(L/.42));hs=[circ((j+.5)*L/c,ph*.5,min(.15,L/c*.36),6) for j in range(c)];sh=sh.difference(shapely.union_all(hs))
            m.extr(sh,fr,-.12,0,mat,col)
            if not lo:m.box(*p0,zf,.22,.22,ph+.25,a0,mat,col);m.lathe(*p0,zf+ph+.25,[(.12,0),(.15,.12),(.02,.3)],6,mat,col)
    return zf
def niche8(m,x,y,z,r,h,n,mat,col=W3,kind='keel',lo=False,ab=False,wfrac=.55):
    """n-sided shaft with a niche on every side"""
    a=np.arange(n)/n*2*math.pi+math.pi/n;P=[(x+r*math.cos(q),y+r*math.sin(q)) for q in a]
    for i in range(n):
        fr,L=fr_edge(P[i],P[(i+1)%n],z);R=rect(0,0,L,h)
        if lo or L<.5:m.flat(R,fr,0,mat,col);continue
        kids=[(arch(L/2,L*wfrac,h*.12,h*.70,kind,5),.18+.05*L,mat,(col[0]*.9,col[1]*.9,col[2]*.9),[] if i%2 else [(arch(L/2,L*.24,h*.22,h*.42,'pointed',4),.25,GLASS)])];m.face(R,fr,mat,col,kids)
        m.lathe(*P[i],z,[(.10*L+.03,0),(.07*L+.02,.25),(.07*L+.02,h-.3),(.11*L+.03,h)],6,mat,col,cap=False)
def minaret(m,x,y,z,H,w,style='mamluk',ang=0.,mat=STONE,col=W3,col2=(.93,.80,.70),top='bulb',lo=False,tmat=None,faience=False):
    """square, then eight-sided, then round, with balconies between"""
    z0=z;r=w/2
    if style=='mamluk':
        h1=.36*H;c,s=math.cos(ang),math.sin(ang);Q=[(x+(a*c-b*s)*r,y+(a*s+b*c)*r) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
        for i in range(4):
            fr,L=fr_edge(Q[i],Q[(i+1)%4],z);kids=[] if lo else [(stal(L/2,L*.62,h1*.30,h1*.58),.28,mat,(.94,.92,.9),[(arch(L/2,L*.26,h1*.42,h1*.2,'pointed'),.35,GLASS)]),(rect(L*.2,h1*.12,L*.8,h1*.22),.12,ABLQ)];m.face(rect(0,0,L,h1),fr,mat,col,kids)
        r8=r/math.cos(math.pi/8)*.98;A=ring_pts(4,16,r,0);R_=np.array([[c,-s],[s,c]]);B=ring_pts(8,16,r*1.0,0);loft(m,x,y,A@R_.T,z+h1,B@R_.T*.98,z+h1+.05*H,mat,col);z+=h1+.05*H
        h2=.20*H;niche8(m,x,y,z,r*.97,h2,8,mat,col,lo=lo);z+=h2;z=balcony(m,x,y,z,r*.95,8,1.42,mat,col,lo=lo);h3=.13*H
        if not lo:
            for i in range(int(h3/.55)):m.lathe(x,y,z+i*.55,[(r*.66,0),(r*.66,.55)],16,mat,col2 if i%2 else col,cap=False)
            h3=int(h3/.55)*.55
        else:m.lathe(x,y,z,[(r*.66,0),(r*.66,h3)],8,mat,col,cap=False)
        z+=h3;z=balcony(m,x,y,z,r*.66,8,1.45,mat,col,lo=lo);h4=.075*H;rc=r*.46
        if top=='double':
            hs=[(-r*.55,0),(r*.55,0)]
        else:hs=[(0,0)]
        for dx,dy in hs:
            X,Y=x+dx*c-dy*s,y+dx*s+dy*c;rc2=rc*(.62 if top=='double' else 1)
            for i in range(8):
                a=i/8*2*math.pi+.39;m.lathe(X+rc2*math.cos(a),Y+rc2*math.sin(a),z,[(.13,0),(.09,.2),(.09,h4-.25),(.14,h4)],5 if lo else 7,mat,col,cap=False)
            zt=z+h4;m.lathe(X,Y,zt,[(rc2*.9,0),(rc2*1.25,.12*rc2+.1),(rc2*1.45,.5*rc2),(rc2*1.45,.5*rc2+.18),(rc2*.62,.5*rc2+.2)],8 if lo else 16,mat,col,smooth=False,cap=False);zt+=.5*rc2+.2;hb=max(.6,z0+H-zt-(.9 if top!='double' else .9));q=rc2;tm=FAI if faience else mat
            m.lathe(X,Y,zt,[(q*.50,0),(q*.46,hb*.10),(q*.78,hb*.30),(q*.88,hb*.46),(q*.74,hb*.62),(q*.38,hb*.78),(q*.16,hb*.90),(.03,hb)],8 if lo else 18,tm,col)
            if not lo:finial(m,X,Y,zt+hb-.1,.55)
    elif style=='ottoman':
        h1=.22*H;m.box(x,y,z,w,w,h1,ang,mat,col);A=ring_pts(4,16,r,0);c,s=math.cos(ang),math.sin(ang);R_=np.array([[c,-s],[s,c]]);rs=r*.78;loft(m,x,y,A@R_.T,z+h1,ring_pts(8,16,rs)@R_.T,z+h1+.06*H,mat,col);z+=h1+.06*H;n=16
        def shaft(z,h,rr):
            if lo:m.lathe(x,y,z,[(rr,0),(rr*.97,h)],10,mat,col,cap=False)
            else:m.surf(lambda U,T:np.stack([x+rr*(1-.03*T)*(1+.045*np.cos(U*2*math.pi*16))*np.cos(U*2*math.pi),y+rr*(1-.03*T)*(1+.045*np.cos(U*2*math.pi*16))*np.sin(U*2*math.pi),z+h*T],2),96,2,mat,col);m.lathe(x,y,z,[(rr*1.08,0),(rr*1.12,.2),(rr*1.05,.45)],24,mat,col,cap=False);m.lathe(x,y,z+h-.5,[(rr*1.0,0),(rr*1.08,.25),(rr*1.02,.5)],24,mat,col,cap=False)
        shaft(z,.23*H,rs);z+=.23*H;z=balcony(m,x,y,z,rs*.97,12,1.45,mat,col,lo=lo,h=rs*.7);shaft(z,.155*H,rs*.84);z+=.155*H;z=balcony(m,x,y,z,rs*.82,12,1.45,mat,col,lo=lo,h=rs*.6);shaft(z,.085*H,rs*.68);z+=.085*H;hb=z0+H-z-1.2
        m.lathe(x,y,z,[(rs*.86,0),(rs*.90,.15),(rs*.80,hb*.10),(rs*.30,hb*.62),(.06,hb)],10 if lo else 24,tmat or LEAD);(None if lo else finial(m,x,y,z+hb-.1,.7))
def arcade(m,a,b,z,H,bay,pier=.9,rise=.72,kind='pointed',th=.9,mat=STONE,col=W3,both=True,colm=None,lo=False,frieze=True,bz=None):
    """wall of arches from a to b; colm: draws round columns instead of square piers"""
    fr,L=fr_edge(a,b,z);n=max(1,round(L/bay));s=L/n;w=s-pier;hs=H*rise
    ops=[arch((i+.5)*s,w,0 if colm is None else 0,hs,kind,5 if lo else 8) for i in range(n)];sh=rect(0,0,L,H).difference(shapely.union_all(ops))
    if colm is not None:
        zc=hs-{'round':.5,'pointed':.68,'keel':.72,'seg':.2,'horse':.62}[kind]*w;sh=sh.intersection(rect(0,max(.3,zc-.1),L,H))
        for i in range(n+1):
            x=min(max(i*s,pier*.4),L-pier*.4);o=fr[0]+fr[1]*x-fr[3]*th/2;r=colm;hh=max(.3,zc-.1);m.lathe(o[0],o[1],z,[(r*1.5,0),(r*1.5,.16),(r*1.1,.3),(r,.42),(r*.92,hh-.5),(r*1.12,hh-.42),(r*1.55,hh-.12),(r*1.55,hh)],6 if lo else 12,MARB,(.95,.93,.9),cap=False)
    if lo:m.extr(sh,fr,-th,0,mat,col)
    else:
        m.flat(sh,fr,0,mat,col);m.rim(sh,fr,-th,0,mat,col);(m.flat(sh,fr,-th,mat,col,True) if both else None)
        if frieze:
            for i in range(n):
                q=(i+.5)*s;o=arch(q,w+.42,0,hs+.22,kind,8).difference(arch(q,w+.02,-1,hs+1.01,kind,8)).intersection(rect(0,.3,L,H))
                m.extr(o,fr,0,.07,mat,col,back=False)
    return n,s
def steps(m,fr,L,n,rise=.17,run=.32,mat=STONE,col=W3):
    o,u,v,nn=fr
    for i in range(n):h=rise*(n-i);d=run*(i+1);m.extr(rect(-run*i*.0,0,L,h),(o,u,v,nn),d-run,d,mat,col)
