# The Qasr el-Nil lion (Jacquemart, 1870s), carved in a voxel field: anatomy, face, then a few hundred mane locks one by one.
# metres; x = the lion's right, y = forward, z = up from the bronze plinth. python3 lion_sculpt.py [voxel size] -> lion_hi.npz
import numpy as np,math,sys
from numba import njit,prange
from skimage import measure
ST=float(sys.argv[1]) if len(sys.argv)>1 else .018
LO=np.array([-.98,-2.45,-.34]);HI=np.array([.98,1.95,4.08])
N=np.ceil((HI-LO)/ST).astype(int);D=np.full(tuple(N),9.,np.float32)
@njit(cache=True)
def _smin(a,b,k):
    if k<=0:return min(a,b)
    h=k-abs(a-b)
    return min(a,b) if h<=0 else min(a,b)-h*h/(4*k)
@njit(cache=True,parallel=True)
def _ell(D,lo,st,c,r,R,k,mode,i0,i1):
    for i in prange(i0[0],i1[0]):
        for j in range(i0[1],i1[1]):
            for l in range(i0[2],i1[2]):
                x=lo[0]+i*st-c[0];y=lo[1]+j*st-c[1];z=lo[2]+l*st-c[2]
                u=(R[0,0]*x+R[0,1]*y+R[0,2]*z)/r[0];v=(R[1,0]*x+R[1,1]*y+R[1,2]*z)/r[1];w=(R[2,0]*x+R[2,1]*y+R[2,2]*z)/r[2]
                a=math.sqrt(u*u+v*v+w*w);b=math.sqrt((u/r[0])**2+(v/r[1])**2+(w/r[2])**2)+1e-9;d=a*(a-1)/b
                if a<.25:d=-.8*min(r[0],min(r[1],r[2]))
                D[i,j,l]=_smin(D[i,j,l],d,k) if mode==0 else -_smin(-D[i,j,l],d,k)
@njit(cache=True,parallel=True)
def _lock(D,lo,st,P,Nn,W,T,ng,gd,k,mode,i0,i1):
    n=len(P)
    for i in prange(i0[0],i1[0]):
        for j in range(i0[1],i1[1]):
            for l in range(i0[2],i1[2]):
                x=lo[0]+i*st;y=lo[1]+j*st;z=lo[2]+l*st;best=1e9;bs=0;bt=0.
                for s in range(n-1):
                    ax,ay,az=P[s,0],P[s,1],P[s,2];dx,dy,dz=P[s+1,0]-ax,P[s+1,1]-ay,P[s+1,2]-az
                    t=((x-ax)*dx+(y-ay)*dy+(z-az)*dz)/(dx*dx+dy*dy+dz*dz+1e-12);t=min(1.,max(0.,t))
                    q=(x-ax-dx*t)**2+(y-ay-dy*t)**2+(z-az-dz*t)**2
                    if q<best:best=q;bs=s;bt=t
                s=bs;t=bt;w=W[s]+(W[s+1]-W[s])*t;h=T[s]+(T[s+1]-T[s])*t
                if best>(max(w,h)+k+2*st)**2:continue
                dx,dy,dz=P[s+1,0]-P[s,0],P[s+1,1]-P[s,1],P[s+1,2]-P[s,2];m=1/math.sqrt(dx*dx+dy*dy+dz*dz+1e-12);dx*=m;dy*=m;dz*=m
                nx=Nn[s,0]+(Nn[s+1,0]-Nn[s,0])*t;ny=Nn[s,1]+(Nn[s+1,1]-Nn[s,1])*t;nz=Nn[s,2]+(Nn[s+1,2]-Nn[s,2])*t
                sx=dy*nz-dz*ny;sy=dz*nx-dx*nz;sz=dx*ny-dy*nx
                rx=x-P[s,0]-(P[s+1,0]-P[s,0])*t;ry=y-P[s,1]-(P[s+1,1]-P[s,1])*t;rz=z-P[s,2]-(P[s+1,2]-P[s,2])*t
                u=(rx*sx+ry*sy+rz*sz)/w;v=rx*nx+ry*ny+rz*nz;e=(rx*dx+ry*dy+rz*dz)/w
                h2=h*(1-gd*(.5-.5*math.cos(6.28318*ng*(u*.5+.5))));v/=h2
                a=math.sqrt(u*u+v*v+e*e);b=math.sqrt((u/w)**2+(v/h2)**2+(e/w)**2)+1e-9;d=a*(a-1)/b
                if a<.25:d=-.8*min(w,h2)
                D[i,j,l]=_smin(D[i,j,l],d,k) if mode==0 else -_smin(-D[i,j,l],d,k)
@njit(cache=True,parallel=True)
def _rbx(D,lo,st,c,h,q,R,k,i0,i1):
    for i in prange(i0[0],i1[0]):
        for j in range(i0[1],i1[1]):
            for l in range(i0[2],i1[2]):
                x=lo[0]+i*st-c[0];y=lo[1]+j*st-c[1];z=lo[2]+l*st-c[2]
                a=abs(R[0,0]*x+R[0,1]*y+R[0,2]*z)-h[0]+q;b=abs(R[1,0]*x+R[1,1]*y+R[1,2]*z)-h[1]+q;e=abs(R[2,0]*x+R[2,1]*y+R[2,2]*z)-h[2]+q
                d=math.sqrt(max(a,0)**2+max(b,0)**2+max(e,0)**2)+min(max(a,max(b,e)),0)-q;D[i,j,l]=_smin(D[i,j,l],d,k)
def rbx(c,h,q,d=(0,1,0),up=(0,0,1),k=.05):c=np.array(c,float);_rbx(D,LO,ST,c,np.array(h,float),q,frame(d,up),k,*box(c,c,float(np.linalg.norm(h))+k+2*ST))
def box(a,b,m):
    i0=np.maximum(0,np.floor((np.minimum(a,b)-m-LO)/ST).astype(np.int64));i1=np.minimum(N,np.ceil((np.maximum(a,b)+m-LO)/ST).astype(np.int64)+1);return i0,np.maximum(i0,i1)
def nz(v):v=np.asarray(v,float);return v/np.linalg.norm(v)
def frame(d,up=(0,0,1)):
    d=nz(d);x=np.cross(d,up);x=nz(x) if np.linalg.norm(x)>1e-6 else np.array([1.,0,0]);return np.stack([x,d,np.cross(x,d)])
def ell(c,r,d=(0,1,0),up=(0,0,1),k=.05,mode=0):
    c=np.array(c,float);r=np.array(r,float);m=max(r)+k+2*ST;_ell(D,LO,ST,c,r,frame(d,up),k,mode,*box(c,c,m))
def rope(P,W,T=None,nrm=None,ng=0,gd=0.,k=.03,mode=0,n=0):
    P=np.array(P,float);W=np.array(W,float)*np.ones(len(P));T=W if T is None else np.array(T,float)*np.ones(len(P))
    if n:
        s=np.linspace(0,len(P)-1,n);P0=P;P=spl(P,s);W=np.interp(s,range(len(P0)),W);T=np.interp(s,range(len(P0)),T)
    if nrm is None:nrm=np.tile([1.,0,0],(len(P),1))
    else:
        nrm=np.array(nrm,float)
        if nrm.ndim==1:nrm=np.tile(nrm,(len(P),1))
        elif len(nrm)!=len(P):s=np.linspace(0,len(nrm)-1,len(P));nrm=np.stack([np.interp(s,range(len(nrm)),nrm[:,i]) for i in range(3)],1)
    t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9;nrm=nrm-(nrm*t).sum(1,keepdims=True)*t;nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-9
    m=max(W.max(),T.max())+k+2*ST;_lock(D,LO,ST,P,nrm,np.maximum(W,.004),np.maximum(T,.004),ng,gd,k,mode,*box(P.min(0),P.max(0),m))
def spl(p,s):
    q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);i=np.minimum(s.astype(int),len(p)-2);t=(s-i)[:,None];a,b,c,d=q[i],q[i+1],q[i+2],q[i+3];return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
def smp(F,p):
    q=np.clip((np.asarray(p,float)-LO)/ST,0,N-2.001);i=q.astype(int);f=q-i;o=0.
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o=o+F[i[...,0]+a,i[...,1]+b,i[...,2]+c]*np.where(a,f[...,0],1-f[...,0])*np.where(b,f[...,1],1-f[...,1])*np.where(c,f[...,2],1-f[...,2])
    return o
def grad(F,p,h=.03):
    p=np.asarray(p,float);g=np.array([smp(F,p+np.eye(3)[i]*h)-smp(F,p-np.eye(3)[i]*h) for i in range(3)]).T;return g/(np.linalg.norm(g,axis=-1,keepdims=True)+1e-9)
SD=(1,-1)
def onto(P,n=6):
    P=np.array(P,float)
    for _ in range(n):P=P-grad(D,P,.02)*np.clip(smp(D,P),-.05,.05)[:,None]
    return P
def carve(P,w,dep,k=.012,n=14):
    '''a groove of half-width w and depth dep that follows the surface'''
    P=np.array(P,float);P=spl(P,np.linspace(0,len(P)-1,n));w=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(w)),w);dep=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(dep)),dep);P=onto(P);G=grad(D,P,.02);rope(P+G*(w-dep)[:,None],w,k=k,mode=1)
def body():
    # chest, ribs, loin, rump
    ell((0,.40,1.78),(.47,.56,.72),(0,.35,1),k=.1)
    ell((0,-.22,1.52),(.415,.86,.50),(0,.60,.80),(0,-1,.6),k=.18)
    ell((0,-.62,.95),(.38,.62,.46),(0,.5,.8),(0,-1,.6),k=.18)
    ell((0,-.90,.50),(.43,.46,.50),k=.15)
    rope([(0,.05,2.22),(0,-.45,1.92),(0,-.86,1.42),(0,-1.17,.92)],[.13,.12,.11,.10],k=.16,n=9)          # spine
    ell((0,.60,2.35),(.42,.44,.62),(0,.35,1),k=.15);ell((0,.80,3.02),(.36,.36,.52),(0,.3,1),k=.15)       # neck
    for s in SD:
        ell((s*.33,.44,1.72),(.20,.33,.56),(0,.25,1),k=.10)                                             # shoulder blade
        ell((s*.33,.60,1.38),(.185,.27,.36),(0,.1,1),k=.08)                                            # upper arm
        ell((s*.35,.38,1.25),(.13,.15,.20),(0,.4,1),k=.07)                                             # elbow
        rope([(s*.305,.66,1.30),(s*.285,.71,.92),(s*.262,.80,.52),(s*.255,.845,.34)],[.19,.165,.122,.118],[.235,.225,.140,.132],nrm=(0,1,0),k=.05,n=12)
        ell((s*.33,.66,.98),(.095,.12,.30),(0,.12,1),k=.05);ell((s*.24,.80,.92),(.085,.09,.32),(0,-.1,1),k=.05)  # forearm muscles
        rope([(s*.27,.60,1.0),(s*.262,.72,.55),(s*.258,.735,.38)],[.05,.03,.045],k=.05,n=8)            # tendon and pisiform
        ell((s*.255,.85,.37),(.119,.134,.12),k=.06)                                                   # wrist
        paw(s*.258,.90,s*.05,.215,.60,.265)
        # thigh, knee, shank, long hind foot
        ell((s*.46,-.66,.56),(.255,.50,.43),(0,1,.18),k=.10);ell((s*.50,-.93,.46),(.215,.40,.45),k=.08)
        ell((s*.515,-.27,.72),(.165,.24,.27),(0,1,-.4),k=.08);rope([(s*.53,-.20,.70),(s*.55,-.36,.42),(s*.55,-.62,.20)],[.13,.12,.10],k=.07,n=8)
        ell((s*.40,-.62,.92),(.16,.40,.16),(0,1,.25),k=.16)
        rope([(s*.52,-1.10,.17),(s*.54,-.72,.13),(s*.555,-.42,.12)],[.11,.11,.13],[.14,.12,.12],nrm=(0,0,1),k=.06,n=8)
        paw(s*.565,-.52,s*.12,.20,.50,.215)
        ell((s*.27,-.44,1.14),(.155,.46,.32),(0,.6,.8),(0,-1,.6),k=.16)
        # ribs under the skin, flank fold
        for i in range(4):
            a=-.06-i*.13;rope([(s*.34,a-.22,1.90-i*.17),(s*.415,a-.02,1.58-i*.16),(s*.37,a+.14,1.30-i*.15)],[.008,.017,.006],k=.15,n=9)
        carve([(s*.40,-.62,1.20),(s*.44,-.36,1.04),(s*.40,-.12,.90)],[.03,.05,.03],[.002,.016,.004],.06)
    for s in SD:
        carve([(s*.60,-.42,1.02),(s*.72,-.60,.70),(s*.74,-.66,.40),(s*.70,-.60,.20)],[.05,.085,.075,.04],[.004,.030,.026,.004],.06)
        carve([(s*.70,-.98,.80),(s*.74,-.95,.55),(s*.72,-.98,.30)],[.05,.07,.04],[.002,.014,.002],.06)
        carve([(s*.62,-.30,.40),(s*.66,-.55,.28),(s*.66,-.85,.24)],[.03,.045,.03],[.004,.022,.006],.04)
    rope([(0,.20,1.10),(0,-.10,.86),(0,-.38,.60)],[.20,.17,.15],k=.10,n=6)                              # belly
    # tail, lying back along the plinth, with its tuft
    rope([(0,-1.22,.26),(.02,-1.42,.12),(.08,-1.66,.03),(.17,-1.88,-.01),(.24,-2.02,.0)],[.12,.085,.07,.066,.075],k=.05,n=14)
def paw(x,y,tw,w,l,h):
    c,s=math.cos(tw),math.sin(tw);P=lambda a,b,z:(x+a*c+b*s,y-a*s+b*c,z);dr=(s,c,0)
    ell(P(0,.10,h*.46),(w*.92,l*.43,h*.50),dr,k=.05);ell(P(0,-.06,h*.40),(w*.72,.19,h*.44),dr,k=.05);ell(P(0,-.01,h*.92),(w*.60,.17,.12),dr,k=.09)
    for i,(o,f) in enumerate(((-.70,.80),(-.245,1.),(.245,1.),(.70,.82))):
        yy=l*.40*f+.02;ell(P(o*w,yy,h*.44),(w*.30,.112,h*.47),dr,k=.022);ell(P(o*w,yy-.05,h*.66),(w*.25,.13,h*.32),dr,k=.03)
        rope([P(o*w*.75,yy-.24,h*.86),P(o*w*.98,yy-.06,h*.97)],[.02,.03],k=.04,n=4)
        rope([P(o*w,yy+.066,h*.34),P(o*w,yy+.094,h*.20),P(o*w,yy+.094,h*.08)],[.015,.012,.006],k=.030,n=6)
        if i<3:g=(o+(-.245,.245,.70)[i])/2*w;rope([P(g*.9,yy-.16,h*.99),P(g,yy+.05,h*.80),P(g,yy+.12,h*.36),P(g,yy+.12,.0)],[.006,.013,.016,.016],k=.022,mode=1,n=8)
def face():
    # skull, forehead, cheeks
    ell((0,1.02,3.36),(.31,.40,.32),(0,1,-.10),k=.10);ell((0,1.17,3.40),(.245,.24,.165),(0,1,-.5),k=.08)
    ell((0,1.28,3.13),(.225,.27,.235),(0,1,-.15),k=.10)
    rope([(0,1.20,3.475),(0,1.38,3.352),(0,1.54,3.232),(0,1.660,3.140)],[.120,.106,.098,.090],[.075,.070,.068,.056],nrm=(0,.62,1),k=.05,n=9)   # bridge of the nose, broad and flat
    rbx((0,1.545,3.010),(.152,.190,.115),.080,(0,1,-.04),k=.06)                                            # muzzle: deep and square
    for s in SD:
        ell((s*.088,1.612,2.996),(.092,.138,.104),(s*.10,1,-.05),k=.022)      # whisker pad
        ell((s*.132,1.45,2.985),(.075,.170,.105),(s*.26,1,.02),k=.06)
        ell((s*.200,1.235,3.215),(.085,.19,.065),(s*.42,-1,.30),k=.07)        # cheekbone
        ell((s*.195,1.16,3.03),(.13,.23,.21),k=.10)                           # masseter
        rope([(s*.055,1.405,3.372),(s*.105,1.400,3.402),(s*.165,1.352,3.420),(s*.232,1.262,3.400),(s*.275,1.17,3.36)],[.024,.036,.038,.032,.016],k=.045,n=11)   # brow
        ell((s*.066,1.668,3.126),(.036,.066,.034),(s*.25,1,-.1),k=.025)       # wing of the nose
    ell((0,1.706,3.122),(.096,.052,.040),(0,1,-.4),k=.016);ell((0,1.726,3.078),(.056,.044,.048),k=.022)       # nose leather
    rbx((0,1.480,2.822),(.120,.200,.080),.060,(0,1,.03),k=.020);ell((0,1.580,2.808),(.112,.105,.086),(0,1,.1),k=.05);ell((0,1.36,2.86),(.195,.17,.13),k=.07)   # lower jaw, chin
    ell((0,1.32,2.80),(.15,.24,.12),k=.06)
    for i in range(9):x=(i-4)*.026;rope([(x,1.684-abs(x)*.75,2.80),(x*1.05,1.652-abs(x)*.7,2.745),(x*.9,1.60-abs(x)*.6,2.695)],[.008,.012,.005],k=.016,n=5)   # tuft of the chin
    for s in SD:
        # the eye: hollow, ball, two lids that follow the ball
        ell((s*.152,1.425,3.334),(.078,.056,.044),(s*.45,1,-.1),k=.030,mode=1)
        C=np.array((s*.146,1.336,3.334));E=frame((s*.50,1,-.06));R=.066;ell(C,(R,R,R),k=.004)
        def on(az,el,r):return C+r*(E[1]*math.cos(az)*math.cos(el)+E[0]*math.sin(az)*math.cos(el)+E[2]*math.sin(el))
        az=np.linspace(-1.05,1.05,13);tilt=-.13*s
        rope([on(t,.98*math.cos(t*1.2)+tilt*t+.05,R*1.0) for t in az],[.014]+[.027]*11+[.014],k=.024)
        rope([on(t,.60*math.cos(t*1.42)+tilt*t+.02,R*1.11) for t in az],[.010]+[.0150]*11+[.010],k=.006)
        rope([on(t,-.90*math.cos(t*1.2)+tilt*t,R*.95) for t in az],[.012]+[.021]*11+[.012],k=.028)
        rope([on(t,-.52*math.cos(t*1.42)+tilt*t,R*1.07) for t in az],[.008]+[.0110]*11+[.008],k=.006)
        ell(on(.0,.16,R*1.03),(.012,.007,.012),k=.004,mode=1)   # drilled pupil
        carve([(s*.078,1.420,3.305),(s*.100,1.475,3.235),(s*.128,1.530,3.165)],[.012,.018,.012],[.004,.010,.003],.02)    # tear line
        carve([(s*.185,1.375,3.250),(s*.225,1.315,3.200),(s*.245,1.24,3.165)],[.014,.022,.014],[.002,.009,.002],.03)
        # nostril, mouth line from the split under the nose, down round the pad and back
        carve([(s*.020,1.76,3.070),(s*.044,1.76,3.092),(s*.076,1.74,3.104),(s*.104,1.700,3.090)],[.012,.021,.020,.010],[.008,.034,.028,.008],.008)
        carve([(0,1.77,3.050),(s*.004,1.766,2.985),(s*.034,1.764,2.930),(s*.095,1.728,2.896),(s*.150,1.62,2.880),(s*.182,1.48,2.890),(s*.200,1.38,2.862)],[.012,.013,.016,.017,.016,.015,.008],[.016,.020,.030,.030,.026,.020,.004],.010,26)
        carve([(s*.17,1.62,3.080),(s*.19,1.52,3.065),(s*.20,1.42,3.085)],[.016,.024,.014],[.002,.007,.001],.03);carve([(s*.17,1.60,2.985),(s*.20,1.50,2.960),(s*.21,1.41,2.965)],[.014,.020,.012],[.002,.007,.001],.03)   # folds of the lip
        q=onto([(s*(.108+.012*c_),1.735-.046*c_-.006*r_,3.035-.036*r_) for r_ in range(3) for c_ in range(4)])
        for p in q:ell(p,(.009,.009,.009),k=.004,mode=1)   # whisker holes
    carve([(0,1.75,3.15),(0,1.77,3.05)],[.008,.010],[.006,.014],.008,6)
    carve([(0,1.20,3.56),(0,1.34,3.44),(0,1.44,3.36)],[.030,.030,.02],[.002,.012,.001],.04,8)
def ears():
    for s in SD:
        c=np.array((s*.375,.860,3.545));f=nz((s*.62,.75,.10));up=nz((s*.35,-.10,1.));R=frame(f,up)
        ell(c-f*.02,(.145,.075,.155),f,up,k=.03);ell(c+f*.050,(.100,.078,.112),f,up,k=.02,mode=1)
        a=np.linspace(-.75,math.pi+.75,17);rope([c+R[0]*math.cos(t)*.128+R[2]*math.sin(t)*.135+f*.015 for t in a],[.016]+[.027]*15+[.014],k=.012)
        for i in range(4):
            o=(i-1.5)*.044;rope([c+R[0]*o-R[2]*.13+f*.055,c+R[0]*(o*.9)-R[2]*.05+f*.030,c+R[0]*o*.6+R[2]*.035+f*-.005],[.026,.024,.005],k=.022,n=6)
rg=np.random.default_rng(7)
def lock(B,p,flow,L,w,t,lift=.05,wave=0.,ng=3,gd=.35,root=-.02,k=.010,n=11,ph=0.,curl=0.,tip=0.):
    """one lock: starts at p on the surface of B, follows flow(p), rises off the body and ends in a point"""
    p=np.array(p,float);S=L/(n-1);P=[];Q=[]
    for i in range(n):
        g=grad(B,p);p=p-g*smp(B,p);u=i/(n-1);h=root+(lift-root)*min(1,u/.55)**.8+tip*max(0,u-.7)/.3;P.append(p+g*h);Q.append(g)
        f=np.array(flow(p),float);sd=np.cross(g,f/ (np.linalg.norm(f)+1e-9));f=f/(np.linalg.norm(f)+1e-9)+sd*(wave*math.sin(ph+u*6.0)+curl*u*u);f=f-g*(f@g);p=p+f/(np.linalg.norm(f)+1e-9)*S
    u=np.linspace(0,1,n);W=w*np.interp(u,[0,.12,.45,.75,.92,1],[.45,.80,1,.78,.36,.04]);T=t*np.interp(u,[0,.15,.5,.85,1],[.6,.85,1,.7,.15]);rope(P,W,T,nrm=Q,ng=ng,gd=gd,k=k,n=0);return P[-1]
def mane():
    # under-volume of the mane, then its locks in overlapping tiers
    ell((0,.79,1.62),(.475,.41,.66),(0,.12,1),k=.08);ell((0,.66,2.28),(.545,.60,.56),(0,.25,1),k=.12);ell((0,.62,2.86),(.475,.50,.62),(0,.10,1),k=.12)
    ell((0,.70,3.40),(.40,.44,.44),(0,.2,1),k=.10);ell((0,.98,1.22),(.30,.24,.28),(0,.05,1),k=.08)
    ell((0,.98,2.10),(.40,.29,.52),k=.12);ell((0,.50,3.22),(.40,.36,.44),(0,.4,1),k=.12);ell((0,.32,2.62),(.44,.42,.50),(0,.4,1),k=.12)
    B=D.copy();ax=lambda z:np.array([0,.30+.13*(z-1.),z])
    def cast(phi,z,pitch=0.):
        o=ax(z);d=np.array([math.sin(phi),math.cos(phi),pitch]);d/=np.linalg.norm(d);r=np.arange(1.35,.1,-.012);q=o+d*r[:,None];v=smp(B,q);i=np.argmax(v<0);return q[i] if v[i]<0 else None
    def flow(p):
        x,y,z=p;c=math.exp(-((z-1.25)/.45)**2);b=max(0.,min(1.,(z-3.25)/.4))
        return(-x*(1.1*c)+.0,-.9*b*(1 if y<1.05 else .5)-.10*max(0,z-2.2)*(y<.6),-1.)
    # chest and neck: bottom tier first
    Z=[1.24,1.37,1.52,1.69,1.87,2.06,2.26,2.47,2.69,2.91,3.12,3.32,3.50]
    for a,z in enumerate(Z):
        lim=1.18 if z<1.45 else 1.42 if z<1.9 else 1.75 if z<2.3 else 2.6 if z<2.7 else math.pi
        r=.52 if z<2 else .56;sp=.158 if z<2.2 else .185;m=int(2*lim*r/sp);off=.5*(a%2)
        for i in range(m+1):
            phi=(i+off+rg.uniform(-.16,.16))/m*2*lim-lim
            if abs(phi)>lim+.05:continue
            if z>2.62 and abs(phi)<.92+.36*(z-2.40):continue
            q=cast(phi,z+rg.uniform(-.045,.045))
            if q is None:continue
            s=np.sign(phi) if abs(phi)>.12 else rg.choice(SD);big=rg.uniform(.85,1.2)
            L=(.40 if z<1.5 else .46 if z<2.2 else .54)*big;hi=rg.uniform(0,1)
            lock(B,q,flow,L,(.086 if z<2.2 else .094)*big,.058*big,lift=.035+.055*hi,wave=s*rg.uniform(.35,.75),ng=3,gd=.36,ph=rg.uniform(-.4,.6),curl=-s*rg.uniform(.0,.7),tip=.035)
    # long strands down the middle of the chest, over the tiers
    for z,L,h,m in((1.50,.46,.030,7),(1.88,.56,.045,8),(2.30,.66,.055,8)):
        for i in range(m):
            x=(i-(m-1)/2)*.088+rg.uniform(-.015,.015);q=cast(x*1.25,z+rg.uniform(-.07,.07)-.5*abs(x))
            if q is not None:lock(B,q,lambda p:(-p[0]*.35,-.12,-1),L*rg.uniform(.85,1.1),.070,.056,lift=h+rg.uniform(0,.025),wave=rg.choice(SD)*rg.uniform(.10,.35),ng=3,gd=.36,ph=rg.uniform(-.5,.5),tip=.03)
    # bottom fringe between the forelegs
    for i in range(13):
        x=(i-6)*.066;q=cast(x*1.9,1.17+.35*abs(x)**1.5);
        if q is not None:lock(B,q,lambda p:(-p[0]*1.3,-.25,-1),.36-.24*abs(x),.060,.042,lift=.035,wave=rg.uniform(-.3,.3),ng=3,gd=.4,tip=.0)
    # crown and nape: swept back from the forehead
    for r_,(y0,z0) in enumerate(((.55,3.62),(.72,3.68),(.88,3.72),(1.02,3.73),(1.14,3.69))):
        for i in range(9):
            t=(i-4+.5*(r_%2))/4.6;q=np.array([.40*t,y0-.10*abs(t),z0+.12-.20*t*t]);q=q-grad(B,q)*smp(B,q);s=np.sign(t+.001)
            lock(B,q,lambda p,s=s,t=t:(s*(.35+.5*abs(t)),-1.,.25 if p[1]>.9 else -.5-.4*abs(t)),rg.uniform(.40,.54),.074,.056,lift=.045+.012*r_+rg.uniform(0,.045),wave=s*rg.uniform(.25,.6),ng=3,gd=.34,tip=.03)
    # the upright tuft over the forehead, parted in the middle
    for s in SD:
        for i,(x,y,z,dx,dz,L) in enumerate(((.022,1.225,3.555,.10,1.,.30),(.075,1.215,3.555,.40,.95,.30),(.130,1.195,3.535,.75,.8,.29),(.185,1.165,3.500,1.05,.55,.28),(.235,1.130,3.455,1.2,.30,.27),(.272,1.09,3.400,1.2,.05,.26))):
            p=np.array((s*x,y,z));P=[p];v=np.array((s*dx,-.30,dz))
            for u in range(6):v=nz(v)+np.array((s*.05,-.32,-.13));P.append(P[-1]+nz(v)*L/6)
            rope(P,np.array([.030,.050,.056,.052,.042,.026,.006]),np.array([.03,.042,.046,.042,.034,.022,.006]),nrm=(s*.5,.7,.5),ng=3,gd=.42,k=.012)
    # ruff: heavy bundles from the temple round the cheek, meeting in the hanging beard
    Pr=np.array([(.262,1.200,3.440),(.315,1.180,3.200),(.318,1.215,2.950),(.255,1.325,2.700),(.150,1.430,2.520),(.050,1.490,2.395)]);Po=np.array([(.395,.960,3.330),(.470,.930,3.080),(.480,.985,2.820),(.415,1.115,2.590),(.290,1.280,2.455),(.165,1.400,2.390)]);Nu=np.array([(.8,.5,.2),(.95,.35,0),(.95,.35,-.1),(.8,.6,-.15),(.55,.85,-.1),(.3,1.,0)])
    for s in SD:
        for i in range(7):
            u=i/6;up=(i%2)*.030;j=rg.uniform(-.014,.014,(6,3));j[0]*=.3;P=Pr*(1-u)+Po*u+j+Nu/np.linalg.norm(Nu,axis=1,keepdims=True)*(up-.012);P[-1]+=(0,.02*(1-u),rg.uniform(-.02,.05));P*=(s,1,1)
            rope(P,np.array([.034,.056,.062,.058,.044,.008])*rg.uniform(.9,1.15),[.034,.056,.062,.058,.044,.010],nrm=Nu*(s,1,1),ng=3,gd=.30,k=.010,n=20)
        for i in range(6):   # thinner strands lying over them, with loose ends
            u=(i+.5)/6;a=rg.uniform(.0,.25);P=Pr*(1-u)+Po*u+Nu/np.linalg.norm(Nu,axis=1,keepdims=True)*.050;P+=rg.uniform(-.016,.016,(6,3));e=rg.uniform(.72,1.);P=spl(P,np.linspace(a*5,e*5,6));P[-1]+=(-.02,.03,-.015);P*=(s,1,1)
            rope(P,[.012,.026,.030,.028,.020,.005],[.012,.026,.030,.028,.020,.006],nrm=Nu*(s,1,1),ng=2,gd=.25,k=.010,n=16)
    rope([(0,1.24,2.80),(0,1.33,2.62),(0,1.385,2.47)],[.20,.17,.09],[.13,.10,.055],nrm=(0,1,.2),k=.03,n=8)
    for i in range(9):x=(i-4)*.040;rope([(x*1.1,1.43-abs(x)*.3,2.72),(x,1.47-abs(x)*.3,2.56),(x*.8+rg.uniform(-.012,.012),1.468-abs(x)*.5,2.40+.10*abs(x)+.03*(i%2))],[.026,.034,.007],[.022,.030,.007],nrm=(0,1,0),ng=2,gd=.35,k=.012,n=9)
def tufts():
    B=D.copy()
    # small curls down behind the shoulder from the withers to the elbow, along the backbone, and under the belly
    for s in SD:
        for lay in range(4):
            for i in range(14):
                u=(i+.5*(lay%2))/13;p=np.array([s*(.10+.62*u-.30*u*u),-.14-lay*.070+.52*u*u+.02*math.sin(i*2.1),2.34-1.10*u]);p=p+np.array([s*.35,-.12,.05]);
                for _ in range(8):p=p-grad(B,p)*smp(B,p)*.9
                lock(B,p,lambda q:(s*.15,-.62,-1.),rg.uniform(.20,.28),.060,.046,lift=.030+.03*rg.uniform(0,1),wave=s*rg.uniform(.2,.7),ng=2,gd=.4,n=8,curl=rg.uniform(-.8,.3),tip=.012,k=.012)
        for i in range(9):  # elbow
            u=i/8;p=np.array([s*(.47-.05*u),.36-.05*u,1.52-.36*u]);
            for _ in range(6):p=p-grad(B,p)*smp(B,p)*.9
            lock(B,p,lambda q:(0,-.75,-1.),.26,.045,.036,lift=.045,wave=s*.3,ng=2,gd=.4,n=8,tip=.02,k=.012)
        for i in range(10): # flank and belly
            u=i/9;p=np.array([s*(.40-.02*u),.20-.42*u,1.16-.22*u])
            for _ in range(6):p=p-grad(B,p)*smp(B,p)*.9
            lock(B,p,lambda q:(-s*.25,-.35,-1.),.27-.05*u,.046,.034,lift=.030,wave=s*rg.uniform(.2,.6),ng=2,gd=.4,n=8,tip=.015,k=.014)
    for i in range(10):
        for x in(-.09,.09):lock(B,(x+rg.uniform(-.02,.02),.30-.075*i,1.02-.062*i),lambda q:(0,-.35,-1.),.20,.05,.04,lift=.05,wave=rg.uniform(-.5,.5),ng=2,gd=.4,n=7,tip=.03,k=.014)
    for i in range(10): # tail tuft
        a=i/10*6.283;c=np.array((.20,-1.98,.03));o=np.array((math.cos(a),.0,math.sin(a)));rope([c+o*.055,c+np.array((.09,-.12,.04))+o*.095,c+np.array((.16,-.25,.07))+o*.075,c+np.array((.21,-.36,.07))+o*.01],[.03,.045,.038,.006],nrm=o,ng=2,gd=.4,k=.012,n=9)
if __name__=='__main__':
    import time;t0=time.time();parts=sys.argv[2] if len(sys.argv)>2 else 'all'
    body()
    if parts!='body':mane();face();ears();tufts()
    from scipy.ndimage import gaussian_filter;D[:]=gaussian_filter(D,.6)
    # flat underside: everything stands on the plinth (the tail lies a little lower, on its slope)
    zz=LO[2]+np.arange(N[2])*ST;yy=LO[1]+np.arange(N[1])*ST;fl=np.where(yy<-1.35,-.16*np.clip((-1.35-yy)/.5,0,1),0.);np.maximum(D,(fl[:,None]-zz[None])[None].astype(np.float32),out=D)
    v,f,_,_=measure.marching_cubes(np.pad(D,1,constant_values=9),0);v=(v-1)*ST+LO
    # the head turns a little towards the road
    TURN=math.radians(9);h=np.clip((v[:,2]-2.05)/.95,0,1);h=h*h*(3-2*h)*TURN;c,s=np.cos(h),np.sin(h);x,y=v[:,0].copy(),v[:,1]-.70;v[:,0]=x*c+y*s;v[:,1]=-x*s+y*c+.70
    np.savez('/tmp/lion_hi.npz',v=v.astype(np.float32),f=f.astype(np.int32),D=D.astype(np.float16),LO=LO,ST=ST,TURN=TURN);print('voxels',N,'tris',len(f),'%.1fs'%(time.time()-t0),v.min(0),v.max(0))
