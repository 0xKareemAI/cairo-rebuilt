# the Great Sphinx, third carving. Measured off photographs (refs/plateau.md): head 6 m from crown to chin, 9.9 m from lips to the back
# of the headcloth, 10.2 m across it, face 4.5 m wide. x east (the way it looks), y north, z up, metres, ground at 0.
# Big forms are distance fields; the features of the face are drawn as a relief map and pushed out along the surface.
import os,math
from scipy.ndimage import gaussian_filter as _gf,map_coordinates as _mc
from scipy.interpolate import PchipInterpolator as _pc
from skimage import measure as _ms
import fast_simplification as _fs
import numpy as np
SROCK,SCLOTH,SBED,SREP=25,26,27,28      # face stone, pleated headcloth, bedded body rock, repair masonry (see landmarks.js)
def _cv(p):p=sorted(p);a,b=np.array(p,float).T;f=_pc(a,b);return lambda t:f(np.clip(t,a[0],a[-1])).astype(np.float32)
def _nz(sh,seed,sg):
    sg=np.broadcast_to(np.array(sg,float),(len(sh),));k=max(1,int(sg.min()/1.6));s2=[n//k+3 for n in sh];n=_gf(np.random.default_rng(seed).normal(size=s2).astype(np.float32),sg/k)
    if k>1:
        for ax in range(len(sh)):
            t=np.arange(sh[ax])/k;i=t.astype(int);f=(t-i).astype(np.float32).reshape([-1 if q==ax else 1 for q in range(len(sh))]);n=np.take(n,i,ax)*(1-f)+np.take(n,i+1,ax)*f
    else:n=n[tuple(slice(0,q) for q in sh)]
    return n/n.std()
_mn=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1))
_mx=lambda a,b,k:-_mn(-a,-b,k)
_ss=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
class Gr:
    def __init__(s,lo,hi,h):
        s.lo=np.array(lo,float);s.h=h;s.ax=[np.arange(a,b+h,h,dtype=np.float32) for a,b in zip(lo,hi)];s.X=s.ax[0][:,None,None];s.Y=s.ax[1][None,:,None];s.Z=s.ax[2][None,None,:];s.sh=tuple(len(a) for a in s.ax)
    def mesh(s,d,n):
        v,f,_,_=_ms.marching_cubes(np.pad(d,1,constant_values=5),0);v=(v-1)*s.h+s.lo;f=f[:,::-1]
        # rubbish that hangs loose is thrown away
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
        _,l=cc(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(len(v),)*2),directed=False);b=np.bincount(l).argmax();k=l==b;f=f[k[f[:,0]]];r=np.cumsum(k)-1;v=v[k];f=r[f]
        full=(v,f)
        for ag in(3,5,7,8,9,10):
            if len(f)>n*1.02:v,f=_fs.simplify(np.asarray(v,np.float32),np.asarray(f,np.int32),target_reduction=1-n/len(f),agg=ag)
        fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        if (v[f[:,0]]*fn).sum()<0:f=f[:,::-1];fn=-fn
        N=np.zeros((len(v),3))
        for k in range(3):
            for c in range(3):N[:,c]+=np.bincount(f[:,k],fn[:,c],len(v))
        N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);return np.asarray(v,float),N,np.asarray(f,int)
def _even(d,h):
    "make the field count true metres near the surface, so carving depths come out as drawn"
    g=np.gradient(d,h);l=np.sqrt(g[0]**2+g[1]**2+g[2]**2);return d/np.clip(l,.35,3.5)
# ---------------------------------------------------------------- relief of the face, seen from the front: Y north (viewer's right), Z up
FH=.0125;FY=np.arange(-2.7,2.7,FH);FZ=np.arange(13.3,20.3,FH)
def _line(P,Y,Z):
    "distance to a smooth curve through points, and how far along it (0..1)"
    P=np.array(P,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];t/=t[-1];q=np.linspace(0,1,64) if len(P)>2 else np.array([0,1.]);C=np.c_[_pc(t,P[:,0])(q),_pc(t,P[:,1])(q)] if len(P)>2 else P
    b=np.full(Y.shape,9e9);u=np.zeros(Y.shape)
    for i in range(len(C)-1):
        a,e=C[i],C[i+1]-C[i];k=np.clip(((Y-a[0])*e[0]+(Z-a[1])*e[1])/(e@e+1e-12),0,1);d=(Y-a[0]-k*e[0])**2+(Z-a[1]-k*e[1])**2;m=d<b;b=np.where(m,d,b);u=np.where(m,q[i]+(q[i+1]-q[i])*k,u)
    return np.sqrt(b),u
def face_map(det=True):
    Y,Z=np.meshgrid(FY,FZ,indexing='ij');D=np.zeros_like(Y);sh=Y.shape;n=lambda s,g:_nz(sh,s,g/FH);G=lambda d,w:np.exp(-(d/w)**2)
    rough=np.zeros_like(Y)+.25
    def st(P,w,h,ends=.12):
        nonlocal D
        d,u=_line(P,Y,Z);e=_ss(u/ends)*_ss((1-u)/ends) if ends else 1;D=D+h*G(d,w)*(.25+.75*e)
    # cheeks full and high, a hollow running from the nose to the mouth corners, jaw muscles
    for s in(-1,1):
        D+=.15*np.exp(-((Y-s*1.22)/.72)**2-((Z-16.72)/.62)**2)-.05*np.exp(-((Y-s*1.35)/.45)**2-((Z-15.55)/.42)**2)
        st([(s*.72,16.25),(s*.98,15.85),(s*1.22,15.42)],.16,-.045)
    # ---- eyes. The southern one (y<0) is gouged out by weather, the northern keeps ball and lids
    for s in(-1,1):
        dz=0. if s<0 else -.09;c=1.10*s;o=lambda y,z:(s*y,z+dz)
        top=_pc([.30,.45,.78,1.12,1.5,1.86],[17.62,17.86,18.06,18.10,17.98,17.70]);bot=_pc([.30,.48,.8,1.12,1.5,1.86],[17.52,17.42,17.40,17.43,17.52,17.66])
        a=np.clip(s*Y,.30,1.86);t=top(a)+dz;b=bot(a)+dz;ins=np.minimum(np.minimum(t-Z,Z-b),np.minimum(s*Y-.30,1.86-s*Y))       # inside the opening >0
        # deep-set: the whole orbit sinks below the brow, most at the inner corner
        D-=(.29 if s<0 else .23)*_ss((ins+.24)/.36)
        D-=.20*np.exp(-((s*Y-.44)/.20)**2-((Z-17.70-dz)/.24)**2)
        q=np.sqrt(((s*Y-1.10)/.70)**2+((Z-17.74-dz)/.36)**2);ball=np.sqrt(np.clip(1-q*q,0,1))
        if s>0:
            D+=np.where(ins>-.02,.17*ball,0);d,u=_line([o(a_,float(top(a_))) for a_ in(.36,.55,.8,1.12,1.5,1.9)],Y,Z);D+=.10*G(d-.05,.055)*_ss(u/.1)*(Z>t-.03)-.055*G(np.abs(d-.17),.035)*(Z>t)*_ss(u/.15)*_ss((1-u)/.15)
            rough+=.55*_ss((ins-.02)/.12)
        else:
            D+=np.where(ins>-.02,.07*ball,0);w=_ss((ins+.02)/.16);D-=w*(.08+.055*np.clip(n(3,.16),-1.2,1.5)+.035*n(4,.07));rough+=1.1*w
        # lower rim: a crisp step on to the cheek; pale stone below it
        d,u=_line([o(a_,float(bot(a_))-.045) for a_ in(.42,.7,1.12,1.5,1.92)],Y,Z);D+=.05*G(d,.075)*_ss(u/.08)*_ss((1-u)/.08)
        # heavy brow and, above it, the raised band of the eyebrow running out to the temple
        d,u=_line([o(.22,18.20),o(.6,18.36),o(1.1,18.42),o(1.6,18.28),o(2.05,18.02)],Y,Z);D+=.17*G(d,.17)*_ss(u/.06)*(1-.5*_ss((u-.6)/.4))
        d,u=_line([o(1.70,17.93),o(2.1,17.80),o(2.5,17.74)],Y,Z);D+=.03*G(d,.07)
    # ---- the nose is gone: a rough broken patch, narrow between the eyes and wide at the foot, its edges still standing
    hw=_pc([15.70,15.95,16.25,16.7,17.2,17.7,18.1],[.50,.80,.82,.70,.56,.44,.36])(np.clip(Z,15.7,18.1));e=hw-abs(Y-.02);zin=_ss((Z-15.72)/.14)*_ss((18.15-Z)/.3);pat=_ss(e/.16)*zin
    hgt=_pc([15.7,16.0,16.3,16.8,17.3,17.8,18.15],[.02,.02,.02,.03,.05,.07,.05])(np.clip(Z,15.7,18.15));D+=pat*hgt;rough+=.9*pat
    D-=.07*_ss((e-.10)/.22)*zin
    if det:D+=pat*(.055*np.clip(n(11,.17),-1.5,1.5)+.025*n(12,.07))
    D+=.08*np.exp(-((Y+.42)/.23)**2-((Z-16.42)/.30)**2)-.10*np.exp(-((Y+.30)/.12)**2-((Z-16.10)/.13)**2)      # stub of the southern wing
    D+=.08*np.exp(-((Y-.22)/.25)**2-((Z-16.02)/.13)**2)-.035*np.exp(-((Y-.30)/.20)**2-((Z-15.78)/.07)**2)        # lump over the lip, dark hollow below
    d,u=_line([(-.02,18.06),(.0,17.86),(.03,17.62)],Y,Z);D-=.30*G(d,.075)                                      # chisel hole driven in at the root
    d,u=_line([(.52,17.36),(.40,17.0),(.25,16.62),(.18,16.40)],Y,Z);D-=.25*G(d,.085)*_ss(u/.08)*_ss((1-u)/.1)   # the long slanting chisel cut
    d,u=_line([(-.38,17.40),(-.50,17.0),(-.60,16.62)],Y,Z);D-=.09*G(d,.055)
    d,u=_line([(.14,17.50),(.13,17.1),(.05,16.8)],Y,Z);D-=.09*G(d,.06)
    # ---- mouth: wide, nearly straight, the lower lip a full shallow bow; upper lip battered in the middle and north
    ml=lambda y:15.28-.03*y+.035*np.cos(np.clip(y/1.12,-1,1)*math.pi)*-.5-.03*(np.abs(y)/1.1)**2;zm=ml(Y);in_=np.clip(1-(np.abs(Y)/1.22)**2,0,1);t=Z-zm
    up=.30*in_**.55+.02;D+=.12*in_**.45*np.where(t>0,np.sqrt(np.clip(1-((t-up*.42)/(up*.62))**2,0,1)),0)
    lw=.40*in_**.75+.02;D+=.14*in_**.45*np.where(t<=0,np.sqrt(np.clip(1-((t+lw*.44)/(lw*.60))**2,0,1)),0)
    d,u=_line([(y,float(ml(y))) for y in np.linspace(-1.24,1.24,13)],Y,Z);D-=.10*G(d,.040)*_ss(u/.05)*_ss((1-u)/.05)
    if det:
        w=np.exp(-((Y-.22)/.46)**2-((Z-15.40)/.13)**2);D-=w*(.15+.05*n(21,.10));rough+=w;D-=.08*np.exp(-((Y-.02)/.09)**2-((Z-15.62)/.16)**2)
    for s in(-1,1):D-=.085*np.exp(-((Y-s*1.27)/.13)**2-((Z-15.27)/.14)**2);D+=.05*np.exp(-((Y-s*1.48)/.15)**2-((Z-15.25)/.25)**2)
    D-=.085*np.exp(-(Y/.95)**2-((Z-14.70)/.14)**2);D+=.07*np.exp(-(Y/.90)**2-((Z-14.36)/.24)**2)
    # ---- forehead: brow band of the headcloth, the cobra's root, the sheet of stone broken off on the north
    cr=lambda y:18.58+.05*np.sin(y*3.1)-.05*y*y*.5
    D+=.050*_ss((Z-cr(Y))/.05)
    w=_pc([18.65,18.95,19.4,19.8,20.2],[.13,.17,.27,.36,.40])(np.clip(Z,18.65,20.2));e=w-abs(Y-.05);k=_ss((Z-18.62)/.12);D+=k*.11*_ss(e/.12)-k*.07*G(e+.07,.05);D+=k*_ss(e/.09)*(.06*n(31,.12) if det else 0)-k*.05*G(np.abs(Y-.10),.05)*(Z>18.9)
    ed=19.05+.10*np.sin(Y*5.)+.12*(Y-1)+(.10*n(32,.2) if det else 0);D-=.13*_ss((Z-ed)/.05)*_ss((Y-.45)/.08)
    if det:
        # level cracks where the beds part, running right round the face
        for z0,a,y0,y1,w,h in((16.78,.03,-2.7,2.7,.028,.075),(16.55,.02,-1.9,-.8,.022,.05),(16.62,.025,.75,1.95,.034,.09),(15.24,.03,-2.7,-1.25,.034,.10),(15.20,.03,1.25,2.7,.034,.10),(18.47,.07,-2.7,-1.4,.028,.045),(19.42,.05,-2.7,-.9,.026,.06),(14.34,.04,-2.2,2.2,.05,.06)):
            d=Z-z0-a*np.sin(Y*2.3+z0*7)-.022*n(int(z0*10)+int(y0>0),.12);D-=h*G(d,w)*_ss((Y-y0)/.2)*_ss((y1-Y)/.2)*np.clip(.75+.5*n(40+int(z0*10),.35),.1,1.4)
        D+=np.clip(rough,0,1.6)*(.011*n(51,.07)+.010*n(52,.035));p=n(53,.045);D-=.035*np.clip(p-1.9,0,1.5)*(Z<17.3)*np.clip(.5+n(54,.5),0,1.2)
        for y,z in((-1.72,15.62),(-2.0,15.66),(-.72,18.02),(-.62,17.86)):D-=.11*np.exp(-((Y-y)**2+(Z-z)**2)/.045**2)
    return D.astype(np.float32)
# ---------------------------------------------------------------- head
CR=_cv([(13.6,14.30),(14.0,14.62),(14.3,14.80),(14.7,14.78),(15.2,14.78),(15.55,14.72),(15.9,14.56),(16.3,14.32),(16.9,13.98),(17.5,13.84),(18.1,13.78),(18.6,13.56),(19.1,13.10),(19.5,12.62),(19.8,12.0),(19.93,11.2)])   # face down the middle, features left off
FW=_cv([(13.7,1.45),(14.1,1.62),(14.5,1.86),(15.0,2.05),(15.6,2.19),(16.4,2.29),(17.2,2.30),(18.0,2.29),(18.7,2.30),(19.2,2.24),(19.6,2.05),(19.85,1.70),(20.0,1.1)])
FP=_cv([(14,1.75),(15,1.76),(16,1.84),(17,2.0),(18,2.2),(19,2.3),(20,2.3)])
NW=_cv([(15.0,5.14),(15.5,5.08),(16.2,4.86),(16.8,4.60),(17.5,4.22),(18.2,3.76),(18.8,3.32),(19.3,2.88),(19.7,2.36),(19.88,1.9),(19.99,1.0)])      # headcloth, half its width
NX=_cv([(14.8,5.10),(15.2,5.02),(15.7,5.02),(16.3,5.26),(17.1,5.76),(18.0,6.42),(18.75,7.12),(19.4,8.10),(19.72,9.0),(19.88,9.7),(20.0,10.4)])       # its back
NF=_cv([(14.4,10.20),(15.5,10.28),(17.5,10.52),(20.0,10.86)])                                                                                    # its front edge
def _ear(g,s):
    c=np.array([11.18,s*2.66,17.72 if s<0 else 17.42]);e1=np.array([-.66,s*.75,0.]);e3=np.array([.75,s*.66,0.]);e2=np.array([.05,s*.03,1.]);P=[g.X-c[0],g.Y-c[1],g.Z-c[2]];u=P[0]*e1[0]+P[1]*e1[1];w=P[0]*e3[0]+P[1]*e3[1];v=P[2]+u*.10
    W=np.where(v>0,.60,.60-.16*np.clip(-v,0,1)**1.5);q=np.sqrt((u/W)**2+(v/1.02)**2);d2=(q-1)*.62
    r=np.zeros_like(d2);n=_nz(g.sh,60+s,.09/g.h)
    r+=.12*np.exp(-((d2+.10)/.075)**2)*np.clip(1.15+v*.5,0,1.1)                    # rolled rim
    r-=.17*np.exp(-((u+.10)/.24)**2-((v-.02)/.42)**2)                              # bowl
    r+=.10*np.exp(-((np.hypot(u-.02,(v-.1)*.75)-.33)/.07)**2)*(u>-.05)             # inner fold
    r-=.10*np.exp(-((u-.22)/.09)**2-((v-.42)/.30)**2)
    r+=.10*np.exp(-((u+.32)/.13)**2-((v+.42)/.20)**2)                              # stump of the lobe, broken
    r+=.028*n*np.where(v<-.35,2.,1.)
    return _mx(d2,np.abs(w+.02)-.20-r,.07),u,v,w,d2
def head_field(h,det=True):
    g=Gr((3.6,-5.9,10.45),(15.5,5.9,20.35),h);X,Y,Z=g.X,g.Y,g.Z;aY=np.abs(Y);N=lambda s,m:_nz(g.sh,s,np.array(m)/h)
    # headcloth: flat in front, rounded behind
    xf,xb,w=NF(Z),NX(Z),NW(Z);a=np.maximum(xf-xb,.3);d=((np.clip((xf-X)/a,0,9)**2.5+(aY/w)**2.5)**(1/2.5)-1)*np.minimum(a,w)
    sag=.35*np.exp(-((X-8.0)/3.)**2)*0;d=np.maximum(d,X-xf-.06*np.sin(Z*1.7)*0-.10*np.clip((aY-2.5)/2.5,0,1)*-1);d=_mx(d,Z-19.97+.10*(aY/2.2)**2,.12)
    d=_even(d.astype(np.float32),h)
    # torn lower hem, worse on the south and behind
    hem=15.22+.26*np.clip((X-5)/5.5,0,1)*(Y<0)+.05*np.sin(X*2.1)+.07*np.sin(X*5.3+Y)+.05*np.sin(Y*3.7+X*1.3)-(.62*_ss((X-9.45)/.4)*_ss((np.where(Y>0,5.2,4.6)-aY)/.7)).astype(np.float32)
    if det:hem=hem+.10*N(1,(.35,.35,3.))
    d=_mx(d,hem-Z,.05)
    # neck as patched with cement: an upright slab under each wing of the cloth, drawn in at the waist
    w2=_cv([(10.8,3.95),(11.5,4.32),(12.6,4.18),(13.6,4.28),(14.6,4.50),(15.6,4.62),(16.5,4.4)])(Z);b2=_cv([(10.8,4.5),(11.4,4.9),(12.0,5.30),(12.8,5.62),(13.6,5.60),(14.4,5.40),(15.2,5.30),(16.5,6.0)])(Z);f2=_cv([(10.8,10.75),(12.,10.55),(15.5,10.20),(16.5,10.1)])(Z);a=f2-b2
    s2=((np.clip((f2-X)/a,0,9)**2.7+(aY/w2)**2.7)**(1/2.7)-1)*w2;s2=np.maximum(np.maximum(s2,X-f2),Z-16.3)
    # natural neck below the chin, spreading like a cloak on to the chest
    xn=_cv([(10.8,13.9),(11.3,13.25),(11.9,12.90),(12.6,12.78),(13.2,12.96),(13.7,13.26),(14.3,13.6)])(Z);wn=_cv([(10.8,4.1),(11.35,4.0),(11.9,3.2),(12.5,2.45),(13.1,2.02),(13.8,1.86),(15,1.84),(17,1.9)])(Z);wn=wn+(.55*np.exp(-((Z-13.2)/.9)**2)*np.clip((10.9-X)/.9,0,1)+.0*Z)
    nk=((np.abs((X-9.6)/(xn-9.6))**2.2+(aY/wn)**2.2)**(1/2.2)-1)*np.minimum(wn,xn-9.6);nk=np.maximum(nk,Z-16.5)
    nk=_mn(nk,np.sqrt((X-10.75)**2+(Y+2.55)**2+((Z-13.62)*1.5)**2)-.34+(.10*N(18,.2) if det else 0),.35)       # knob on the south shoulder of the neck
    d=_mn(d,s2,.05);nk=_mn(nk,np.maximum(s2+.22,9.9-X)*0+9,.1);d=_mn(d,nk,.18)
    if det:
        # soft beds of the neck, all worn to different depths
        low=_ss((15.2-Z)/.5);t=Z+.03*X+.10*np.sin(Y*.9+X*.5)+.05*N(5,(1.2,1.2,.5));bed=-.10*np.exp(-((t-14.75)/.13)**2)+.10*np.exp(-((t-13.62)/.12)**2)-.07*np.exp(-((t-13.25)/.10)**2)-.10*np.exp(-((t-12.45)/.20)**2)+.09*np.exp(-((t-11.95)/.14)**2)+.05*np.exp(-((t-14.2)/.10)**2)
        d+=(low*(bed*(.7-.45*_ss((X-10.3)/.5))+(.030*N(6,.26)+.022*N(7,.10))*np.where((X>10.45)&(aY<2.4),.5,1.))).astype(np.float32)
        d+=((1-low)*np.where(X<10.9,1,0)*(.007*N(8,.12)*(1+np.clip(N(9,(1.5,1.5,.5)),-.6,1.6))+.05*np.clip(-N(10,(.9,.9,.35))-1.3,0,1.5)-.03*np.exp(-((Z-17.98-.08*np.sin(X*1.3))/.035)**2)-.035*np.exp(-((Z-16.62-.06*np.sin(X*1.7))/.035)**2)-.03*np.exp(-((Z-18.95)/.03)**2))*-1).astype(np.float32)
        d+=(.05*np.exp(-((X-NF(Z))/.12)**2)*np.clip(N(12,.22),-.3,2)*(aY>NW(Z)-.35)*(Z>15.2)).astype(np.float32)     # chipped front edge
    # ledge of pale repair stone under the northern wing, a shorter one on the south
    for y0,y1,z0 in((1.95,4.86,14.60),(-3.85,-2.1,14.70)):
        q=[np.abs(X-10.12)-.50,np.abs(Y-(y0+y1)/2)-(y1-y0)/2,np.abs(Z-z0)-.13];d=_mn(d,np.maximum(np.maximum(q[0],q[1]),q[2])+(.03*N(13,.15) if det else 0),.03)
    # face block
    cz,fw,p=CR(Z),FW(Z),FP(Z);XC=np.minimum(11.95,cz-.7);a=cz-XC;fr=np.clip((X-XC)/a,0,9);f=((fr**p+(aY/fw)**p)**(1/p)-1)*np.minimum(np.maximum(a,.4),fw);f=_even(f.astype(np.float32),h)
    jaw=np.interp(np.arange(0,1),[0],[0]);zj=_cv([(10.,14.95),(11.4,14.62),(12.0,14.28),(13.3,13.93),(14.3,13.90),(14.75,14.06),(15.2,14.4)])(X);f=_mx(f,zj+.10*(aY/1.8)**2-Z,.16)
    bk=11.42-.55*_ss((Z-18.6)/.7)-.9*_ss((Z-19.2)/.5);f=_mx(f,bk-X,.10)
    D=face_map(det);m=(np.abs(f)<.75)&(X>11.55);ii=np.nonzero(m);dv=_mc(D,[(g.ax[1][ii[1]]-FY[0])/FH,(g.ax[2][ii[2]]-FZ[0])/FH],order=1,mode='nearest');k=_ss((g.ax[0][ii[0]]-11.6)/.55);f[ii]-=dv*k;f=_mx(f,Z-19.97+.10*(aY/2.)**2+.13*(np.clip(X-11.2,0,9)/1.6)**2-.07*np.exp(-((Y-.05)/.36)**2)*_ss((X-11.8)/.5),.10)
    if det:f+=(.05*np.clip(N(14,.25),-.5,1.6)*np.exp(-((Z-zj)/.16)**2)+.006*N(15,.09)).astype(np.float32)       # ragged underside of the jaw
    # beard's scar: a rough stump under the chin
    f=_mn(f,np.sqrt(((X-14.05)/.55)**2+(Y/.62)**2+((Z-13.92)/.22)**2)*.3-.3+(.03*N(16,.12) if det else 0),.12)
    # throat side behind the jaw, and a core tying face to cloth
    core=np.maximum(np.maximum(np.maximum(X-11.8,9.-X),aY-1.93-.12*np.sin(Z*2.)),np.maximum(14.6-Z,Z-19.3));d=_mn(d,core.astype(np.float32),.15)
    d=_mn(d,f,.07)
    # forehead cloth reaching back from the brow to the edge of the wings
    q=((np.clip(np.abs(X-11.2)/2.2,0,9)**3+(aY/(FW(Z)-.06))**3)**(1/3)-1)*2.1;q=np.maximum(np.maximum(np.maximum(q,X-12.3),9.5-X),np.maximum(18.5-Z,Z-19.93+.10*(aY/2.)**2));d=_mn(d,q.astype(np.float32),.10)
    for s in(-1,1):
        e,u,v,w_,d2=_ear(g,s)
        # stone left behind the ear so that it grows out of the cloth
        st=np.maximum(np.maximum((np.sqrt((u/.50)**2+((v-.10)/.86)**2)-1)*.5,w_),-w_-1.2);d=_mn(d,st.astype(np.float32),.10);d=_mn(d,e.astype(np.float32),.05)
        if det:    # sockets cut below the ear
            for x0 in(10.95,11.22):d=_mx(d,-(np.maximum(np.maximum(np.abs(X-x0)-.06,np.abs(Y-s*2.05)-.22),np.abs(Z-(15.95 if s<0 else 15.7))-.24)).astype(np.float32),.04)
    if det:d+=.006*N(17,.05)
    return g,d.astype(np.float32)
def head_paint(v,n):
    x,y,z=v.T;a=np.abs(y);R=np.random.default_rng(5);fld=_nz((120,120,100),71,(3,3,2.2));f2=_nz((120,120,100),72,(1.2,1.2,5));smp=lambda F,q:_mc(F,[(x-3)*q%119,(y+6)*q%119,(z-10)*q%99],order=1,mode='nearest')
    n1,n2=smp(fld,8.),smp(f2,9.);C=np.empty((len(v),3));face=(x>11.35)&(z>13.6)&(a<2.75);neck=(z<15.05+.10*n1)&~((x>11.2)&(z>13.85))&~((x>11.4)&(z>14.55))
    C[:]=(.93,.77,.545)                                                    # cloth: tan
    lay=(z+.06*np.sin(x*1.4));dk=np.zeros(len(v))
    for z0,z1 in((15.2,15.55),(16.62,17.02),(17.55,18.72),(19.05,20.1)):dk=np.maximum(dk,_ss((lay-z0+.05*n1)/.12)*_ss((z1-lay+.05*n1)/.12))
    C*=(1-.13*dk*(x<10.9))[:,None];C[:,0]*=1-.02*dk
    red=np.zeros(len(v))
    for z0,z1 in((18.72,19.05),(17.05,17.5),(15.75,16.5)):red=np.maximum(red,_ss((lay-z0)/.08)*_ss((z1-lay)/.08)*np.clip((x-6.4)/3.5,0,1)*np.clip(.55+.45*n2,0,1)*(x<10.9))
    C=C*(1-.42*red[:,None])+np.array([.98,.62,.42])*.42*red[:,None]
    C[face]=(.95,.755,.50)
    s=np.clip(.5+.42*n2,0,1)*face                                           # streaks run down the brow and the jaw
    C=C*(1-.5*s[:,None])+np.array([.80,.53,.30])*.5*s[:,None]
    pale=face*np.exp(-((z-17.16+.02*y+.05*n1)/.22)**2)*_ss((a-.25)/.45)*_ss((2.1-a)/.6)*np.clip(.65+.35*n2,0,1);C=C*(1-.55*pale[:,None])+np.array([.98,.90,.76])*.55*pale[:,None]
    r2=np.maximum(np.exp(-((y+.80)/.42)**2-((z-19.15)/.55)**2),np.exp(-((y-1.15)/.55)**2-((z-18.82)/.16)**2)*.8)*(x>11.8)*np.clip(.75+.4*n2,.2,1);C=C*(1-.72*r2[:,None])+np.array([.66,.27,.16])*.72*r2[:,None]
    r3=.35*np.exp(-((x-11.95)/.18)**2-((z-17.)/.9)**2)*(a>1.8)*(y<0);C=C*(1-r3[:,None])+np.array([.62,.47,.45])*r3[:,None]
    C[neck]=np.array([1.08,.94,.70])*np.ones((neck.sum(),1));cem=neck&((x<10.75)&(a>2.5));C[cem]=(.86,.715,.52)
    lg=(np.abs(z-14.62)<.17)&(y>1.8)&(x>9.55)&(x<10.75);C[lg]=(1.12,1.02,.86)
    C*=(1+.055*n1)[:,None];M=np.where(neck,SBED,np.where(face&(z<18.6),SROCK,SCLOTH));return C,M
# ---------------------------------------------------------------- body
def body_field(h,det=True):
    g=Gr((-37.4,-10.0,-.5),(37.4,10.0,12.7),h);X,Y,Z=g.X,g.Y,g.Z;aY=np.abs(Y);N=lambda s,m:_nz(g.sh,s,np.array(m)/h)
    top=_cv([(-37,2.),(-36,4.6),(-34,7.0),(-32,8.7),(-29.5,10.1),(-26,10.9),(-20,11.0),(-12,10.8),(-4,11.1),(3,11.5),(9,11.9),(14,12.1)])(X)
    w=_cv([(-1,6.35),(1.5,6.2),(3,5.95),(5,5.6),(7,5.1),(8.5,4.7),(10,4.1),(11,3.4),(11.8,2.6)])(Z)
    d=_mx(np.maximum(aY-w,X-9.),Z-top+.35*(aY/3.5)**2,1.0);d=_mx(d,-36.4+.05*Z*Z*.6-X,1.2)
    E=lambda c,r:(np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2)-1)*min(r)
    def B(c,q,r,k=0.):a=[np.abs(X-c[0])-q[0]+r,np.abs(Y-c[1])-q[1]+r+k*Z,np.abs(Z-c[2])-q[2]+r];return np.sqrt(np.maximum(a[0],0)**2+np.maximum(a[1],0)**2+np.maximum(a[2],0)**2)+np.minimum(np.maximum(np.maximum(a[0],a[1]),a[2]),0)-r
    def Cp(a,b,r0,r1):a,b=np.array(a),np.array(b);e=b-a;t=np.clip(((X-a[0])*e[0]+(Y-a[1])*e[1]+(Z-a[2])*e[2])/(e@e),0,1);return np.sqrt((X-a[0]-e[0]*t)**2+(Y-a[1]-e[1]*t)**2+(Z-a[2]-e[2]*t)**2)-(r0+(r1-r0)*t)
    for s in(-1,1):
        d=_mn(d,E((-24.6,s*4.6,3.2),(9.6,4.5,6.3)),1.1);d=_mn(d,B((-14.6,s*7.55,1.15),(6.7,1.5,1.45),.55),.35);d=_mn(d,B((-8.6,s*7.6,.9),(1.7,1.45,1.05),.6),.25)
        for x0,l,q in(((3.6,2.4,3.0),(-3.4,1.7,1.7)) if s<0 else ((-1.,2.2,2.2),)):d=_mn(d,B((x0,s*5.75,q/2-.2),(l,1.38,q/2+.2),.16),.04)
    d=_mn(d,Cp((-34.6,4.5,.8),(-36.,-1.5,.8),.75,.8),.25);d=_mn(d,Cp((-36.,-1.5,.8),(-31.5,-7.2,.85),.8,.8),.25);d=_mn(d,Cp((-31.5,-7.2,.85),(-23.,-8.4,1.),.8,.78),.25);d=_mn(d,Cp((-23,-8.4,1.),(-18.4,-7.6,3.4),.75,.5),.25)
    # chest: broad at the foot, stepping back bed by bed to the neck
    fx=_cv([(-1,18.7),(1.5,18.4),(3,17.6),(4.6,17.1),(6,16.4),(7.4,15.5),(9,14.7),(10.3,14.1),(11.2,13.5),(11.9,12.9)])(Z);cw=_cv([(-1,6.3),(3,6.25),(5,6.15),(7,5.95),(9,5.6),(10.4,5.2),(11.3,4.85),(12,3.9)])(Z);a=fx-4.
    c=((np.clip((X-4.)/a,0,9)**3.1+(aY/cw)**3.1)**(1/3.1)-1)*np.minimum(a,cw);c=np.maximum(np.maximum(c,3.2-X),Z-12.15);d=_mn(d,c,.8)
    d=_mn(d,E((15.5,.3,6.35),(1.45,1.9,.85)),.45);d=_mn(d,E((16.4,-.1,4.95),(1.3,1.25,1.0)),.45)          # worn boss in the middle of the chest
    d=_even(d.astype(np.float32),h)
    if det:
        # beds of rock: rounded ledges over deep, soft seams, drifting along the body
        t=Z+X*.022+.16*np.sin(X*.23+Y*.21)+.10*N(2,(3,2.2,.8));off=np.zeros(g.sh,np.float32);ed=[2.7,4.15,5.35,6.1,7.0,8.15,8.75,9.7,10.45,11.1,11.7,12.4];am=[.30,.36,.20,.34,.40,.20,.34,.26,.24,.18,.15]
        for z0,z1,q in zip(ed[:-1],ed[1:],am):u=(t-z0)/(z1-z0);off+=((u>0)&(u<=1))*(q*(np.sqrt(np.clip(1-(2*u-1)**2,0,1))**.7-.62))
        rock=_ss((Z-4.6-.9*np.sin(X*.17+1)+2.1*_ss((X-8)/4))/.8)*_ss((18.6-X)/1.2);patch=np.clip(.95+.3*N(3,(2.6,2.,1.)),.4,1.4);d-=1.25*off*rock*patch
        d+=rock*(.05*N(4,(.9,.9,.45))+.05*N(5,.36)+.035*np.clip(N(6,.2),-1,2))
        for x0,q in((2.9,.35),(-4.2,.22),(-12.5,.5),(-22.,.3)):d+=(q*np.exp(-((X-x0-.35*np.sin(Z*1.1))/.16)**2)*rock*(aY>1.8)).astype(np.float32)   # upright fissures
        # masonry skins: patches of different age stand proud of one another; joints are left to the shader
        q=1-rock;d+=(q*(.045*np.sign(N(7,(1.7,1.7,.7)))+.012*N(8,.3))*(Z>.3)).astype(np.float32)
    # forelegs: long walls of masonry with rounded backs, ending in four great toes each
    for s in(-1,1):
        zt=_cv([(8,4.5),(14,4.35),(20,4.05),(30,3.75),(33.5,3.55),(35.5,2.8),(36.6,1.6)])(X);l=_mx(np.maximum(np.abs(Y-s*4.72)-2.12+.045*Z*1.4,np.maximum(8.-X,X-34.6)),Z-zt+.10*((Y-s*4.72)/1.)**2,.55)
        for k in(-1.5,-.5,.5,1.5):y0=s*4.72+k*1.13;l=_mn(l,np.maximum(np.maximum(np.sqrt(((X-33.2)/2.9)**2+((Y-y0)/.66)**2)-1,-2)*.66+.05*Z,_mx(-9.*np.ones_like(X),Z-zt+.03,.6)),.10)
        l=_even(l.astype(np.float32),h)
        if det:l+=.02*np.sign(N(20+s,(1.5,1.5,.5)))*(Z>.3)+.008*N(23,.3)
        d=_mn(d,l,.12)
    d=np.maximum(d,-.35-Z);return g,d.astype(np.float32)
def body_paint(v,n):
    x,y,z=v.T;F=_nz((150,60,60),81,(3,3,1.2));G=_nz((150,60,60),82,(4,4,4));sm=lambda F,q,r:_mc(F,[(x+40)*q%149,(y+12)*q%59,(z+2)*r%59],order=1,mode='nearest');n1,n2=sm(F,1.6,4.),sm(G,1.,1.)
    line=4.6+.9*np.sin(x*.17+1)-2.1*_ss((x-8)/4)+.4;rep=((z<line+.25*n2)&(x<18.6))|(x>18.4)|((z<4.3)&(np.abs(y)>2.4)&(x>16.));C=np.empty((len(v),3));t=z+x*.022
    C[:]=(1.10,.955,.72);b=.5+.5*np.sin(t*3.3+np.sin(t*7.1)*.8);C*=(.90+.14*b+.05*n1)[:,None];C[(n[:,2]>.6)&(z>7)]*=1.06
    m=C[rep]*0+np.array([1.0,.85,.625]);m*=(1+.10*np.sign(n2[rep])*.6+.05*n1[rep])[:,None];C[rep]=m;return C,np.where(rep,SREP,SBED)
def _shell(m,v,n,f,C,M):
    k=np.sort(M[f],1)[:,1]
    for q in np.unique(k):
        w=f[k==q];u,i=np.unique(w,return_inverse=True);m.add(v[u],n[u],i.reshape(-1,3),int(q));m.A[-1]=np.c_[np.full(len(u),float(q)),C[u]]
_SF={}
def SPHINX2(lo=False):
    "lo: False near (desktop), 'p' near (phone), True far"
    if not _SF:
        for k,F,h in(('h',head_field,.05),('b',body_field,.13)):_SF[k]=F(float(os.environ.get('SPH_'+k,h)))
    hn,bn={False:(96000,64000),'p':(30000,17000),True:(4600,3000)}[lo];m=M()
    for k,t,P in(('h',hn,head_paint),('b',bn,body_paint)):g,d=_SF[k];v,n,f=g.mesh(d,t);C,Q=P(v,n);_shell(m,v,n,f,C,Q)
    return m
