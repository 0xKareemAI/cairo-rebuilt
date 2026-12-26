# The cat's body as one smooth surface: bones first, then flesh around them. Metres; x = left, y = up, z = forward.
# Measured from side and front photographs of short-haired cats and a mounted skeleton (see refs/cats.md). Nothing is copied: only proportions.
import numpy as np
from scipy.interpolate import PchipInterpolator as PC
# ---- skeleton: name, parent, joint position at rest (standing square)
B=[('pelvis',-1,(0,.236,-.160)),('spine1',0,(0,.243,-.105)),('spine2',1,(0,.244,-.045)),('chest',2,(0,.236,.030)),
('neck1',3,(0,.232,.128)),('neck2',4,(0,.256,.166)),('head',5,(0,.277,.196)),
('earL',6,(.0215,.303,.215)),('earR',6,(-.0215,.303,.215))]
TAIL=[(0,.243,-.199),(0,.222,-.226),(0,.190,-.243),(0,.153,-.255),(0,.114,-.269),(0,.079,-.292),(0,.057,-.323),(0,.053,-.360)]
for i in range(7):B.append((f'tail{i+1}',0 if i==0 else len(B)-1,TAIL[i]))
S1=dict(scap=(.026,.257,.092),hum=(.036,.196,.147),rad=(.0345,.139,.080),mc=(.031,.044,.094),toe=(.031,.0125,.109))
H1=dict(fem=(.024,.215,-.166),tib=(.038,.139,-.094),mt=(.0315,.066,-.181),toh=(.031,.0125,-.164))
for sd,s in(('L',1),('R',-1)):
    p=3
    for k in('scap','hum','rad','mc','toe'):x,y,z=S1[k];B.append((k+sd,p,(x*s,y,z)));p=len(B)-1
    p=0
    for k in('fem','tib','mt','toh'):x,y,z=H1[k];B.append((k+sd,p,(x*s,y,z)));p=len(B)-1
NAME=[b[0] for b in B];PAR=np.array([b[1] for b in B]);REST=np.array([b[2] for b in B],float);IX={n:i for i,n in enumerate(NAME)}
FTIP=(.031,.007,.128);HTIP=(.031,.007,-.146)
# ---- distance helpers
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def ell(P,c,r,R=None):
    q=P-np.array(c)
    if R is not None:q=q@R            # columns of R are the ellipsoid's own axes
    r=np.array(r);k0=np.sqrt(((q/r)**2).sum(-1));k1=np.sqrt(((q/r**2)**2).sum(-1));return k0*(k0-1)/np.maximum(k1,1e-6)
def cone(P,a,b,ra,rb,sx=1.):
    a=np.array(a,float);b=np.array(b,float);s=np.array([sx,1,1]);Q=(P-a)/s;d=(b-a)/s;l2=d@d;t=np.clip(Q@d/l2,0,1);return(np.sqrt(((Q-t[...,None]*d)**2).sum(-1))-(ra+(rb-ra)*t))*min(1,sx)
def loft(u,v,w,pu,pw,front,back,n=2.):
    # sections along u: half width pw(u), extents along v from back(u) to front(u)
    W=pw(u);t=front(u);b=back(u);c=(t+b)/2;h=(t-b)/2;q=np.abs(w)/W;r=np.abs(v-c)/h;k0=(q**n+r**n)**(1/n)+1e-9;g=np.sqrt((w/W**2)**2+((v-c)/h**2)**2)+1e-9;return k0*(k0-1)/g
rx=lambda a:np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
ry=lambda a:np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
rz=lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
def ip(z,*c):
    c=np.array(c);f=[PC(c[:,0],c[:,i]) for i in range(1,c.shape[1])];return[lambda x,g=g,a=c[0,0],b=c[-1,0]:g(np.clip(x,a,b)) for g in f]
#            z     top   bottom half-width
top,bot,wid=ip(0,(-.222,.236,.200,.012),(-.208,.250,.180,.026),(-.185,.262,.170,.034),(-.150,.272,.170,.0385),(-.105,.2775,.169,.0380),(-.055,.2795,.1595,.0385),(-.005,.2775,.1500,.0415),(.045,.2715,.1445,.0435),(.095,.2665,.146,.0405),(.135,.262,.153,.034),(.160,.252,.168,.026),(.178,.235,.186,.010))
EYE=np.array([.0160,.2838,.2470]);EYR=.0094;GAZE=ry(np.radians(24))@rx(np.radians(-6))   # eyeball centre and where it looks (its own axes in columns)
HO=np.array([0,.277,.196])        # back of the skull
def head(P):
    q=(P-HO)@rx(np.radians(3))            # tip the skull slightly down
    f=ell(q,(0,.0085,.0265),(.0285,.0262,.0325))                         # braincase
    f=smin(f,ell(q,(.0190,-.0040,.0370),(.0158,.0165,.0215)),.014)       # cheek bones
    f=smin(f,cone(q,(0,.0175,.0420),(0,.0030,.0690),.0165,.0078,1.02),.010)  # forehead running down the nose
    f=smin(f,ell(q,(.0065,-.0098,.0645),(.0098,.0082,.0112)),.0075)      # whisker pads
    f=smin(f,cone(q,(0,-.0140,.0380),(0,-.0172,.0645),.0150,.0070),.008) # lower jaw and chin
    f=smin(f,ell(q,(0,-.0005,.0738),(.0050,.0040,.0044)),.0035)          # nose
    f=f+.0010*np.exp(-(np.abs(q[...,0])/.0011)**2-((q[...,1]+.0085)/.0040)**2)*(q[...,2]>.062)       # the split under the nose
    f=f+.0012*np.exp(-((q[...,1]+.0128+.16*np.abs(q[...,0]))/.0011)**2)*np.clip((q[...,2]-.044)/.01,0,1)*np.clip((.0155-np.abs(q[...,0]))/.003,0,1) # mouth
    return f
def eyes(P,f):
    q=(P-EYE)@GAZE;r=np.sqrt((q**2).sum(-1));lid=r-(EYR+.0007);f=smin(f,lid,.007)
    a=np.arctan2(q[...,0],q[...,2]);b=np.arctan2(q[...,1],np.hypot(q[...,0],q[...,2]));tl=np.radians(14);a,b=a*np.cos(tl)+b*np.sin(tl),b*np.cos(tl)-a*np.sin(tl)  # outer corner higher
    A=np.radians(52);up=np.radians(29);dn=np.radians(31);t=np.clip(np.abs(a)/A,0,1);e=(1-t**2.0)**.72;hole=np.maximum(np.where(b>0,b-up*e,-b-dn*e),np.abs(a)-A)*EYR;hole=np.where(q[...,2]>0,hole,.01)
    return smax(f,-np.maximum(hole,-(r-EYR*.80)),.0011)
# the ear: a leaf-shaped cup, open to the front and outwards
EB=np.array([.0222,.2935,.2215]);ER=ry(np.radians(38))@rz(np.radians(-15))@rx(np.radians(-4))
EH=.0465
ew=PC([-.3,0,.12,.3,.55,.8,.94,1.0],[.0150,.0172,.0170,.0152,.0108,.0056,.0026,.0008]);ed=PC([-.3,0,.3,.6,.9,1.],[.0110,.0125,.0092,.0058,.0026,.0010])
def ear(P,f):
    q=(P-EB)@ER;t=q[...,1]/EH;tc=np.clip(t,-.3,1);w=ew(tc);d=ed(tc);x=q[...,0]+.0020*tc**2;z=q[...,2]-.0050*tc**2+.002;end=np.maximum((t-1)*EH,(-.3-t)*EH)
    k0=np.sqrt((x/w)**2+(z/d)**2)+1e-9;g=np.sqrt((x/w**2)**2+(z/d**2)**2)+1e-9;o=np.maximum(np.maximum(k0*(k0-1)/g,z-.0014),end)
    th=.0019;w2=np.maximum(w-th,.0004);d2=np.maximum(d-th,.0004);z2=np.minimum(z,0);k2=np.sqrt((x/w2)**2+(z2/d2)**2)+1e-9;g2=np.sqrt((x/w2**2)**2+(z2/d2**2)**2)+1e-9
    cav=np.maximum(np.maximum(k2*(k2-1)/g2,(.13-t)*EH),z-.010);return smax(smin(f,o,.0075),-cav,.0010)
def tube(P,pts,rad,sx=1.,n=9,k=0):
    # a limb or tail as one smooth tapering tube through its joints
    pts=np.array(pts,float);u=np.arange(len(pts));c=PC(u,pts);r=PC(u,np.array(rad,float));s=np.linspace(0,u[-1],n*u[-1]+1);p=c(s);q=r(s);g=None
    for i in range(len(s)-1):
        d=cone(P,p[i],p[i+1],q[i],q[i+1],sx);g=d if g is None else np.minimum(g,d)
    return g
def paw(P,c,tip,big):
    f=ell(P,(c[0],.0118,c[2]+.004),(.0118*big,.0114,.0175))
    for dx,dz,r in((-.0114,-.0035,.0052),(-.0040,.0015,.0058),(.0040,.0015,.0058),(.0114,-.0035,.0052)):
        f=smin(f,ell(P,(c[0]+dx*big*.92,.0076,tip[2]-.0095+dz),(r*big,.0080,.0128)),.0020)
    return f
class Rest:
    # where a point fixed to a bone sits, and how that bone is turned; at rest nothing moves
    def X(s,b,p):return np.array(p,float)
    def R(s,b):return np.eye(3)
    def inv(s,b,P):return P
    def spine(s,P):return P[...,2],P[...,1]
TC=np.linspace(-.224,.165,30);SPB=[('pelvis',-.160),('spine1',-.078),('spine2',-.008),('chest',.062)]
class Posed:
    def __init__(s,W,p):
        s.W=W;s.p=p;z=TC;cy=(top(z)+bot(z))/2;ks=np.array([k[1] for k in SPB]);ww=np.stack([np.interp(z,ks,np.eye(4)[i]) for i in range(4)],1);from scipy.ndimage import gaussian_filter1d as G
        ww=G(ww,2.0,axis=0,mode='nearest');C=np.zeros((len(z),3));Rt=np.zeros((len(z),3,3))
        for i,(b,_) in enumerate(SPB):
            C+=ww[:,i:i+1]*np.array([s.X(b,(0,y,q)) for y,q in zip(cy,z)]);Rt+=ww[:,i,None,None]*W[IX[b]]
        u,_,vt=np.linalg.svd(Rt);s.F=u@vt;s.C=C;s.cy=cy
    def X(s,b,p):i=IX[b];return s.W[i]@(np.array(p,float)-REST[i])+s.p[i]
    def R(s,b):return s.W[IX[b]]
    def inv(s,b,P):i=IX[b];return(P-s.p[i])@s.W[i]+REST[i]
    def spine(s,P):
        Q=P.reshape(-1,3);n=len(TC);d=Q[:,None]-s.C[None];g=np.einsum('pcx,cx->pc',d,s.F[:,:,2]);up=np.einsum('pcx,cx->pc',d,s.F[:,:,1]);best=np.full(len(Q),1e9);Z=np.zeros(len(Q));Y=np.zeros(len(Q))
        for i in range(n-1):
            a,b=g[:,i],g[:,i+1];ok=(a>=0)&(b<0);t=np.where(ok,a/np.maximum(a-b,1e-12),0);y=up[:,i]*(1-t)+up[:,i+1]*t;m=ok&(np.abs(y)<best);best[m]=np.abs(y)[m];Z[m]=(TC[i]+(TC[i+1]-TC[i])*t)[m];Y[m]=(s.cy[i]+(s.cy[i+1]-s.cy[i])*t+y)[m]
        m=(g[:,0]<0)&(np.hypot(up[:,0],g[:,0])<best);best[m]=np.hypot(up[:,0],g[:,0])[m];Z[m]=TC[0]+g[m,0];Y[m]=s.cy[0]+up[m,0]
        e=np.hypot(up[:,-1],g[:,-1]);m=(g[:,-1]>=0)&(e<best);Z[m]=TC[-1]+g[m,-1];Y[m]=s.cy[-1]+up[m,-1];return Z.reshape(P.shape[:-1]),Y.reshape(P.shape[:-1])
def body(P,K=Rest(),with_tail=True):
    X=K.X;x=P[...,0];zz,yy=K.spine(P)
    def T(l):return[X(b,p) for b,p in l]
    f=loft(zz,yy,x,0,wid,top,bot,2.15);f=smax(smax(f,zz-.152,.030),-.217-zz,.034)
    f=smin(f,tube(P,T([('chest',(0,.2080,.1020)),('neck1',(0,.2290,.1480)),('neck2',(0,.2540,.1800)),('head',(0,.2720,.2060))]),[.0520,.0405,.0325,.0280],.90),.022)            # neck
    f=smin(f,ell(P,X('chest',(0,.1930,.1340)),(.0300,.0370,.0400),K.R('chest')),.030)            # breast
    sc,hu,ra,mc,to=[np.array(S1[k]) for k in('scap','hum','rad','mc','toe')]
    f=smin(f,cone(K.inv('scapL',P),(.0265,.2560,.0900),(.0330,.2040,.1370),.0110,.0180,.60),.018)      # shoulder blade
    f=smin(f,ell(P,X('humL',(.0325,.1820,.1120)),(.0145,.0330,.0400),K.R('humL')@rx(np.radians(38))),.020)    # upper arm muscle
    f=smin(f,tube(P,T([('humL',hu+(-.004,-.004,-.006)),('humL',(.0335,.1660,.1080)),('radL',ra+(-.0005,.001,.004)),('radL',(.0332,.1160,.0855)),('radL',(.0325,.080,.0885)),('mcL',mc+(0,.001,0)),('mcL',(.031,.029,.1015)),('toeL',to+(0,.004,-.002))]),[.0190,.0195,.0182,.0166,.0133,.0112,.0106,.0108],.86),.010)
    f=smin(f,ell(P,X('radL',ra+np.array((0,.006,-.0095))),(.0062,.0100,.0070),K.R('radL')),.008)              # point of the elbow
    f=smin(f,ell(P,X('radL',mc+np.array((0,-.004,-.0078))),(.0042,.0060,.0042),K.R('radL')),.006)             # wrist pad
    f=smin(f,paw(K.inv('toeL',P),to,FTIP,1.),.005)
    fe,ti,mt,th=[np.array(H1[k]) for k in('fem','tib','mt','toh')]
    f=smin(f,ell(P,X('femL',(.0265,.1950,-.1560)),(.0165,.0500,.0450),K.R('femL')@rx(np.radians(-28))),.018)  # rump and thigh
    f=smin(f,cone(K.inv('femL',P),(.0275,.2020,-.1560),(.0350,.1500,-.1080),.0300,.0205,.60),.018)
    f=smin(f,cone(P,X('pelvis',(.0250,.2020,-.1940)),X('tibL',(.0325,.1380,-.1430)),.0165,.0155,.74),.018)    # back of the thigh
    f=smin(f,cone(P,X('spine1',(.0240,.1840,-.0900)),X('femL',(.0330,.1500,-.0980)),.0100,.0110,.45),.020)    # skin fold from knee to belly
    f=smin(f,np.minimum(tube(K.inv('tibL',P),[ti+(-.002,.012,-.004),ti+(-.002,-.006,-.007),(.0345,.108,-.1300),(.0322,.084,-.1600),mt+(0,.004,.003)],[.0175,.0182,.0168,.0132,.0112],.80),tube(K.inv('mtL',P),[mt+(0,.004,.003),(.0312,.040,-.1735),th+(0,.005,-.002)],[.0112,.0103,.0104],.80)),.010)
    f=smin(f,cone(P,X('tibL',(.0325,.106,-.1540)),X('mtL',mt+(0,.0120,-.0070)),.0058,.0050,.85),.012)     # tendon down to the heel
    f=smin(f,ell(P,X('mtL',mt+np.array((0,.0085,-.0068))),(.0058,.0090,.0062),K.R('mtL')),.009)             # heel
    f=smin(f,paw(K.inv('tohL',P),th,HTIP,.94),.005)
    if with_tail:f=smin(f,tube(P,T([('pelvis',(0,.2520,-.175))]+[(f'tail{min(i+1,7)}',p) for i,p in enumerate(TAIL)]),[.0195,.0150,.0124,.0112,.0106,.0102,.0097,.0088,.0064],1.,7),.016)
    Q=K.inv('head',P);f=smin(f,head(Q),.013);return eyes(Q,ear(Q,f))
def mesh(h=.0015):
    # work in small blocks near the surface only, one half; mirror the grid afterwards
    from skimage.measure import marching_cubes as MC
    lo=np.array([0,-.004,-.372]);hi=np.array([.078,.365,.300]);n=np.ceil((hi-lo)/h).astype(int)+1;V=np.full(n,.02,np.float32);K=20
    for i in range(0,n[0],K):
        cs=np.array([[(i+K/2)*h+lo[0],(j+K/2)*h+lo[1],(k+K/2)*h+lo[2]] for j in range(0,n[1],K) for k in range(0,n[2],K)]);f=body(cs);d=K*h*.87*1.6+.012
        for (j,k),v in zip([(j,k) for j in range(0,n[1],K) for k in range(0,n[2],K)],f):
            sl=(slice(i,min(i+K,n[0])),slice(j,min(j+K,n[1])),slice(k,min(k+K,n[2])))
            if abs(v)<d:
                g=np.stack(np.meshgrid(*[np.arange(s.start,s.stop)*h+lo[a] for a,s in enumerate(sl)],indexing='ij'),-1);V[sl]=body(g)
            elif v<0:V[sl]=-.02
    W=np.concatenate([V[:0:-1],V],0);v,f,_,_=MC(W,0.);v=v*h+lo;v[:,0]-=(n[0]-1)*h;return v,f[:,::-1].copy()
def sph(c,r,nu=20,nv=14,ax=None):
    # eyeball cap: only the front, with its own coordinates kept for the iris
    v=[];uv=[];f=[]
    for i in range(nv+1):
        a=i/nv*np.radians(68)
        for j in range(nu):b=j/nu*2*np.pi;d=np.array([np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),np.cos(a)]);v.append(c+ax@(d*r));uv.append((d[0],d[1]))
    for i in range(nv):
        for j in range(nu):p,q=i*nu+j,i*nu+(j+1)%nu;f+=[(p,p+nu,q+nu),(p,q+nu,q)] if i else [(p,p+nu,q+nu)]
    return np.array(v),np.array(uv),np.array(f)
if __name__=='__main__':
    import sys,time;t=time.time();v,f=mesh(float(sys.argv[1]) if len(sys.argv)>1 else .002);np.savez('./work/catwork/raw.npz',v=v,f=f);print(len(v),len(f),v.min(0),v.max(0),round(time.time()-t,1))
