# motorcycle and rider: x left, y up, z forward, metres
import numpy as np,math,json,base64,gzip,sys
from scipy.ndimage import map_coordinates
W3=(1,1,1)
exec(open('sculpt.py').read().split('def RAM')[0])
import trimesh
PAINT,CHROME,BLACK,ALU,RUBBER,SEAT,LENS,TAIL,JACKET,JEANS,GLOVE,HELMET,VISOR,BOOT,DISC,PLATE,IND,GAUGE,FACE,SPOKE=range(20)
class G:
    def __init__(s):s.v=[];s.f=[];s.m=[];s.n=0
    def add(s,v,f,m):
        v=np.asarray(v,float);f=np.asarray(f,int);c=v-v.mean(0)
        if np.einsum('ij,ij->i',c[f[:,0]],np.cross(c[f[:,1]],c[f[:,2]])).sum()<0:f=f[:,::-1]
        s.v.append(v);s.f.append(f+s.n);s.m.append(np.full(len(v),m));s.n+=len(v)
    def sym(s,fn):
        for k in(1,-1):fn(k)
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def spline(p,n):
    p=np.array(p,float)
    if len(p)==2:return np.linspace(p[0],p[1],max(2,n))
    q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    k=max(2,n//(len(p)-1))
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,k,endpoint=False):
            a,b,c,d=q[i-1:i+3];o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o.append(p[-1]);return np.array(o)
def tube(g,p,r,m,k=10,n=0,cap=True):
    p=spline(p,n) if n else np.array(p,float);r=np.broadcast_to(np.interp(np.linspace(0,1,len(p)),np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r)),(len(p),))
    t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];u=np.cross(t[0],[0,1,0] if abs(t[0][1])<.9 else [1,0,0]);u/=np.linalg.norm(u);V=[]
    for i in range(len(p)):
        u=u-t[i]*(u@t[i]);u/=np.linalg.norm(u);w=np.cross(t[i],u);a=np.arange(k)*2*math.pi/k;V.append(p[i]+r[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    f=[]
    for i in range(len(p)-1):
        for j in range(k):a,b=i*k+j,i*k+(j+1)%k;f+=[[a,b,b+k],[a,b+k,a+k]]
    V=np.vstack(V)
    if cap:
        c0=len(V);V=np.vstack([V,V[:k],V[-k:],p[:1],p[-1:]])
        for j in range(k):f+=[[c0+(j+1)%k,c0+j,c0+2*k],[c0+k+j,c0+k+(j+1)%k,c0+2*k+1]]
    g.add(V,f,m)
def lathe(g,pr,m,c=(0,0,0),ax=(1,0,0),k=32,close=False):
    # profile of (along axis, radius)
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);u=np.cross(ax,[0,1,0] if abs(ax[1])<.9 else [0,0,1]);u/=np.linalg.norm(u);w=np.cross(ax,u);V=[];a=np.arange(k)*2*math.pi/k
    for h,r in pr:V.append(np.array(c)+ax*h+r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    f=[];n=len(pr)
    for i in range(n if close else n-1):
        for j in range(k):a_,b=i*k+j,i*k+(j+1)%k;c_,d=((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k;f+=[[a_,c_,d],[a_,d,b]]
    g.add(np.vstack(V),f,m)
def disc(r,h0,h1,b=.004):return[(h0,0.0001),(h0,r-b),(h0+b,r),(h1-b,r),(h1,r-b),(h1,0.0001)]
def rbox(g,c,h,m,r=.01,R=None):
    s=trimesh.creation.box(extents=(1,1,1)).subdivide().subdivide();v=s.vertices*2;h=np.array(h,float);r=min(r,min(h)*.98);q=np.sign(v)*np.where(abs(v)>.99,h,np.where(abs(v)>.4,h-r*.7,0));i=np.clip(q,-(h-r),h-r);d=q-i;l=np.linalg.norm(d,axis=1);v=i+d/np.maximum(l,1e-9)[:,None]*r
    if R is not None:v=v@R.T
    g.add(v+np.array(c),s.faces,m)
def sdf(g,fn,lo,hi,st,m,tris,off=(0,0,0)):
    S=Sd(lo,hi,st);fn(S);v,f,_,_=measure.marching_cubes(S.d,0,spacing=(st,)*3);v=v+np.array(lo)
    T_=trimesh.Trimesh(v,f);c=[p for p in T_.split(only_watertight=False) if len(p.faces)>60];T_=trimesh.util.concatenate(c)
    v,f=np.asarray(T_.vertices,np.float32),np.asarray(T_.faces)
    if tris<len(f):v,f=_fs.simplify(v,f,1-tris/len(f))
    if trimesh.Trimesh(v,f,process=False).volume<0:f=f[:,::-1]
    g.add(v+np.array(off),f,m)
RA,FA=np.array([0,.31,-.70]),np.array([0,.315,.725])
HEAD=np.array([0,.985,.415]);AX=(HEAD-FA)/np.linalg.norm(HEAD-FA) # steering axis, tilted back
def on(t,x=0,f=0):return FA+AX*t+np.array([x,0,0])+np.cross([1,0,0],AX)*f
def wheel(R,w,rim,front):
    g=G();n=w/2;t=[]
    for a in np.linspace(-2.25,2.25,19):t.append((n*math.sin(a)*(1. if abs(a)<1.6 else .92),R-n*1.02+n*1.02*math.cos(a)))
    lathe(g,t[::-1]+[(0,R-n*1.7)],RUBBER,k=64,close=True)
    q=R-n*1.55;h=n*.80;lathe(g,[(-h,q+.012),(-h-.003,q+.004),(-h+.004,q-.006),(-h*.5,q-.012),(0,q-.020),(h*.5,q-.012),(h-.004,q-.006),(h+.003,q+.004),(h,q+.012)][::-1],CHROME,k=64)
    lathe(g,[(-.075,.001),(-.075,.022),(-.06,.026),(-.055,.045),(-.045,.047),(-.04,.03),(.04,.03),(.045,.047),(.055,.045),(.06,.026),(.075,.022),(.075,.001)][::-1],ALU,k=24)
    for i in range(36):
        s=1 if i%2 else -1;a=i*2*math.pi/36;b=a+(.55 if i%4<2 else -.55);tube(g,[[s*.048,math.cos(b)*.042,math.sin(b)*.042],[s*.012,math.cos(a)*(q-.016),math.sin(a)*(q-.016)]],.0021,SPOKE,k=4,cap=False)
    if front:
        lathe(g,[(.066,.075),(.066,.140),(.071,.140),(.071,.075)][::-1],DISC,k=48,close=True)
        for i in range(6):a=i*math.pi/3;tube(g,[[.066,math.cos(a)*.035,math.sin(a)*.035],[.068,math.cos(a+.35)*.08,math.sin(a+.35)*.08]],.006,BLACK,k=6)
    else:
        lathe(g,disc(.085,-.075,.0,.012)[::-1],ALU,k=36);lathe(g,[(.082,.062),(.082,.092),(.088,.092),(.088,.062)][::-1],DISC,k=40,close=True)
    return g
def steer():
    g=G()
    def leg(k):
        x=.098*k;tube(g,[on(.33,x),on(.80,x)],.0185,CHROME,k=16);tube(g,[on(-.02,x),on(.02,x),on(.36,x),on(.375,x)],[.020,.027,.027,.022],BLACK,k=16,n=0);lathe(g,disc(.022,.80,.812,.004)[::-1],CHROME,c=on(0,x),ax=AX,k=16)
        for j in range(6):lathe(g,[(.385+j*.014,.022),(.391+j*.014,.030),(.397+j*.014,.022)][::-1],BLACK,c=on(0,x),ax=AX,k=14)
        # bars, grips, levers, mirrors
        P=[[.0,1.085,.385],[.10*k,1.09,.385],[.17*k,1.125,.375],[.27*k,1.145,.335],[.40*k,1.135,.255]];tube(g,P,.011,CHROME,k=12,n=24)
        a,b=np.array([.285*k,1.144,.326]),np.array([.405*k,1.134,.252]);tube(g,[a,a+(b-a)*.04,a+(b-a)*.08,a+(b-a)*.95,b],[.021,.021,.0165,.0165,.019],BLACK,k=14)
        rbox(g,[.262*k,1.143,.342],[.020,.022,.024],BLACK,.008);tube(g,[[.262*k,1.14,.36],[.30*k,1.135,.385],[.40*k,1.125,.325]],[.007,.006,.005],ALU,k=8,n=10)
        tube(g,[[.235*k,1.15,.352],[.25*k,1.22,.35],[.31*k,1.30,.33]],.005,BLACK,k=8,n=12);R=rot([0,1,0],-.12*k);lathe(g,[(-.014,.001),(-.014,.030),(-.006,.050),(.004,.052),(.006,.049)],BLACK,c=[.335*k,1.325,.328],ax=R@np.array([0,.05,-1]),k=28);lathe(g,[(.005,.050),(.005,.0005)],CHROME,c=[.335*k,1.325,.328],ax=R@np.array([0,.05,-1]),k=28)
        # indicators
        tube(g,[on(.60,.105*k,.0),on(.60,.185*k,.03)],.006,BLACK,k=8);lathe(g,[(-.03,.001),(-.026,.014),(-.01,.024),(.012,.026),(.014,.025)][::-1],BLACK,c=on(.60,.205*k,.035),k=18,ax=(0,0,1));lathe(g,[(.013,.025),(.022,.016),(.025,.0005)][::-1],IND,c=on(.60,.205*k,.035),k=18,ax=(0,0,1))
    g.sym(leg)
    for t,h in((.50,.020),(.745,.016)):
        R=np.stack([np.array([1.,0,0]),AX,np.cross([1,0,0],AX)],1);rbox(g,on(t),[.128,h,.034],BLACK,.012,R)
    lathe(g,disc(.017,.76,.775,.004)[::-1],CHROME,c=on(0),ax=AX,k=18)
    # headlight
    L=on(.60,0,.115);lathe(g,[(-.095,.001),(-.090,.035),(-.070,.066),(-.035,.086),(.0,.093),(.022,.095)][::-1],BLACK,c=L,ax=(0,-.03,1),k=40);lathe(g,[(.016,.095),(.026,.100),(.034,.098),(.034,.088),(.026,.086)][::-1],CHROME,c=L,ax=(0,-.03,1),k=40,close=False);lathe(g,[(.026,.088),(.036,.070),(.043,.040),(.045,.0005)][::-1],LENS,c=L,ax=(0,-.03,1),k=40)
    for k in(1,-1):tube(g,[on(.60,.098*k),L+np.array([.090*k,0,-.005])],.009,BLACK,k=8);lathe(g,[(-.05,.001),(-.045,.03),(-.01,.040),(.006,.042),(.008,.038)][::-1],BLACK,c=[.048*k,1.115,.455],ax=(0,.86,-.5),k=28);lathe(g,[(.004,.039),(.004,.0005)][::-1],GAUGE,c=[.048*k,1.115,.455],ax=(0,.86,-.5),k=28)
    # caliper, axle, mudguard, cable
    rbox(g,FA+np.array([.072,.075,-.085]),[.022,.040,.028],ALU,.01,rot([1,0,0],.7));tube(g,[FA+[-.13,0,0],FA+[.13,0,0]],.010,CHROME,k=12)
    V=[];F=[];A=np.linspace(-.55,1.75,26);W=np.linspace(-1,1,9)
    for sgn in(0,1):
        for a in A:
            for w in W:r=.352-.028*w*w+(.004*sgn);V.append(FA+[w*.062,math.cos(a)*r,-math.sin(a)*r])
    n=len(W);N=len(A)*n
    for i in range(len(A)-1):
        for j in range(n-1):
            a=i*n+j;F+=[[N+a,N+a+1,N+a+n+1],[N+a,N+a+n+1,N+a+n],[a,a+n+1,a+1],[a,a+n,a+n+1]]
    g.add(V,F,PAINT);
    for k in(1,-1):tube(g,[on(.25,.098*k),FA+[.062*k,.300,-.06]],.006,BLACK,k=8);tube(g,[[.255*k,1.13,.37],[.14*k,1.06,.50],on(.42,.06*k,.05),on(.22,.09*k,-.02)],.0038,BLACK,k=6,n=18)
    return g
def body():
    g=G()
    # frame
    tube(g,[on(.56),on(.72)],.030,BLACK,k=18);tube(g,[[0,.90,.40],[0,.80,.18],[0,.745,-.12]],.020,BLACK,k=12,n=14)
    def fr(k):
        tube(g,[[.015*k,.83,.41],[.05*k,.62,.365],[.085*k,.34,.31],[.10*k,.215,.22],[.105*k,.205,.0],[.105*k,.215,-.20],[.105*k,.33,-.265],[.105*k,.52,-.25],[.105*k,.735,-.20]],.0145,BLACK,k=10,n=48)
        tube(g,[[.03*k,.79,.12],[.105*k,.745,-.18],[.115*k,.775,-.48],[.10*k,.80,-.72]],.0125,BLACK,k=10,n=24);tube(g,[[.105*k,.42,-.26],[.115*k,.62,-.42],[.115*k,.77,-.55]],.011,BLACK,k=8,n=12)
        tube(g,[[.085*k,.39,-.235],[.110*k,.36,-.45],[.115*k,.312,-.70],[.115*k,.310,-.745]],[.021,.018,.018,.016],BLACK,k=12,n=16)
        a,b=np.array([.150*k,.755,-.47]),np.array([.140*k,.340,-.645]);d=(b-a)/np.linalg.norm(b-a);tube(g,[a,a+d*.24],.021,BLACK,k=14);tube(g,[a+d*.2,b],.009,CHROME,k=10);t=np.linspace(0,1,150);u=np.cross(d,[1,0,0]);u/=np.linalg.norm(u);w=np.cross(d,u);tube(g,a+d*(.09+t[:,None]*.27)+.029*(np.cos(t*2*math.pi*10)[:,None]*u+np.sin(t*2*math.pi*10)[:,None]*w),.0048,CHROME,k=6)
        for q in(a,b):lathe(g,disc(.017,-.018,.018,.004)[::-1],BLACK,c=q,k=14)
        # footpegs, engine side covers
        tube(g,[[.10*k,.335,-.10],[.165*k,.335,-.10]],.010,BLACK,k=8);tube(g,[[.165*k,.337,-.10],[.265*k,.340,-.10]],.015,RUBBER,k=10)
        lathe(g,[(.0,.118),(.018,.118),(.034,.108),(.042,.085),(.044,.05),(.046,.0005)] if k>0 else [(-.046,.0005),(-.044,.05),(-.042,.085),(-.034,.108),(-.018,.118),(0,.118)],ALU,c=[.120*k,.355,.07 if k>0 else .04],k=40)
        lathe(g,[(.0,.072),(.018,.072),(.028,.062),(.032,.0005)] if k>0 else [(-.032,.0005),(-.028,.062),(-.018,.072),(0,.072)],ALU,c=[.112*k,.375,-.13],k=30)
        for i in range(7):a_=i*2*math.pi/7;lathe(g,disc(.0065,0,.012,.002)[::-1] if k>0 else disc(.0065,-.012,0,.002)[::-1],CHROME,c=[.136*k,.355+math.sin(a_)*.104,(.07 if k>0 else .04)+math.cos(a_)*.104],k=6)
        # indicator, rear
        tube(g,[[.09*k,.765,-.72],[.165*k,.765,-.735]],.006,BLACK,k=8);lathe(g,[(-.014,.025),(-.012,.026),(.01,.024),(.026,.014),(.03,.001)][::-1],BLACK,c=[.19*k,.765,-.735],ax=(0,0,1),k=18);lathe(g,[(-.025,.0005),(-.022,.016),(-.013,.025)][::-1],IND,c=[.19*k,.765,-.735],ax=(0,0,1),k=18)
    g.sym(fr)
    rbox(g,[0,.355,-.02],[.118,.115,.215],ALU,.045);rbox(g,[0,.245,.0],[.09,.03,.13],ALU,.02)
    R=rot([1,0,0],.16)
    for i in range(10):c=np.array([0,.485+i*.0185,.055+i*.003]);rbox(g,c,[.100-.0*i,.0036,.112],ALU if i>5 else BLACK,.0035,R)
    rbox(g,[0,.575,.07],[.074,.115,.084],BLACK,.03,R)
    for i in range(4):rbox(g,[0,.682+i*.013,.088],[.092-.008*i,.0032,.104-.006*i],ALU,.003,R)
    rbox(g,[0,.700,.09],[.066,.045,.075],ALU,.025,R)
    # intake and filter
    tube(g,[[.0,.66,-.01],[.0,.65,-.10]],.030,BLACK,k=16);rbox(g,[0,.62,-.115],[.036,.055,.035],ALU,.014);lathe(g,disc(.052,-.09,.0,.012)[::-1],BLACK,c=[0,.645,-.16],ax=(0,0,1),k=24)
    # exhaust on the right
    tube(g,[[-.02,.675,.175],[-.035,.655,.245],[-.075,.52,.315],[-.125,.32,.30],[-.150,.235,.18],[-.158,.225,-.02],[-.160,.245,-.24],[-.165,.285,-.38]],.0195,CHROME,k=16,n=60)
    a,b=np.array([-.165,.283,-.36]),np.array([-.178,.40,-.86]);d=(b-a)/np.linalg.norm(b-a);l=np.linalg.norm(b-a);lathe(g,[(0,.021),(.05,.040),(.07,.044),(l-.03,.044),(l-.012,.040),(l,.030),(l+.004,.022),(l-.05,.020)][::-1],CHROME,c=a,ax=d,k=28);rbox(g,a+d*.24+np.array([-.042,.0,0]),[.004,.022,.10],BLACK,.004,rot([1,0,0],.23))
    # chain and guard on the left
    for s in(1,-1):tube(g,[[.088,.375+.032*s,-.13],[.088,.31+.082*s,-.70]],.0065,BLACK,k=6)
    rbox(g,[.092,.425,-.46],[.012,.014,.24],BLACK,.008,rot([1,0,0],-.05))
    # tank, side covers, seat, tail
    def tank(S):
        S.put(S.ell((0,.845,.215),(.150,.125,.215)),0);S.put(S.ell((0,.85,.05),(.118,.105,.235)),.10);S.cut(S.Y-.775,.03)
        for k in(1,-1):S.cut(S.ell((.215*k,.83,.02),(.105,.10,.17)),.05)
        S.cut(S.cap((0,.74,.5),(0,.74,-.3),.045),.02)
    sdf(g,tank,(-.17,.70,-.22),(.17,.99,.45),.006,PAINT,5200)
    lathe(g,[(0,.034),(.008,.034),(.014,.028),(.016,.0005)][::-1],CHROME,c=[0,.950,.13],ax=(0,1,-.10),k=26)
    def side(S):
        for k in(1,-1):S.put(S.ell((.112*k,.625,-.275),(.030,.095,.125)),.02)
        S.cut(-.17-S.Z,.01);S.cut(S.Z+.40,.01)
    sdf(g,side,(-.16,.50,-.42),(.16,.74,-.14),.006,PAINT,1400)
    def seat(S):
        S.put(S.box((0,.845,-.36),(.120,.036,.35),.034),0);S.put(S.ell((0,.862,-.70),(.112,.046,.10)),.05);S.cut(S.ell((0,.965,-.32),(.30,.078,.24)),.05);S.cut(S.ell((.215,.80,-.02),(.115,.12,.13)),.04);S.cut(S.ell((-.215,.80,-.02),(.115,.12,.13)),.04)
    sdf(g,seat,(-.16,.78,-.84),(.16,.95,.02),.006,SEAT,3000)
    V=[];F=[];A=np.linspace(-1.62,.55,22);W=np.linspace(-1,1,9)
    for sgn in(0,1):
        for a in A:
            for w in W:r=.372-.03*w*w+(.004*sgn);V.append(RA+[w*.075,.012+math.cos(a)*r,math.sin(a)*r])
    n=len(W);N=len(A)*n
    for i in range(len(A)-1):
        for j in range(n-1):a=i*n+j;F+=[[N+a,N+a+n+1,N+a+1],[N+a,N+a+n,N+a+n+1],[a,a+1,a+n+1],[a,a+n+1,a+n]]
    g.add(V,F,PAINT)
    rbox(g,[0,.785,-.80],[.045,.024,.030],BLACK,.012);rbox(g,[0,.785,-.832],[.040,.019,.008],TAIL,.006);rbox(g,[0,.690,-.930],[.085,.055,.003],PLATE,.002,rot([1,0,0],-.25));tube(g,[[0,.775,-.81],[0,.735,-.90],[0,.70,-.922]],.009,BLACK,k=8)
    tube(g,[RA+[-.14,0,0],RA+[.14,0,0]],.011,CHROME,k=12);tube(g,[[-.10,.235,-.15],[-.13,.225,-.02],[-.20,.255,.10]],.008,CHROME,k=8,n=10);tube(g,[[.12,.30,-.06],[.15,.285,.06],[.20,.29,.08]],.007,CHROME,k=8,n=10)
    tube(g,[[.10,.215,-.12],[.17,.215,-.32]],.010,BLACK,k=8)
    return g
def rider():
    g=G();rg=np.random.default_rng(4)
    def wr(S,a,f):# cloth folds
        return a*(np.sin(S.X*f*1.1+S.Y*f*1.7+np.sin(S.Z*f*.8)*1.4)*np.sin(S.Y*f*.9-S.Z*f*1.3+S.X*f*.5))
    SH=[(.185,1.375,-.150)];EL=(.335,1.185,.030);HA=(.350,1.158,.262)
    def jk(S):
        S.put(S.ell((0,.985,-.330),(.158,.105,.118)),0);S.put(S.ell((0,1.13,-.275),(.165,.16,.120)),.08);S.put(S.ell((0,1.285,-.205),(.190,.135,.125)),.08);S.put(S.ell((0,1.385,-.175),(.175,.065,.090)),.05)
        for k in(1,-1):
            sh=(.185*k,1.370,-.165);el=(EL[0]*k,EL[1],EL[2]);wa=(HA[0]*k,HA[1]+.004,HA[2]-.085)
            S.put(S.ell(sh,(.080,.074,.080)),.09);S.put(S.cap(sh,el,.066,.054),.05);S.put(S.cap(el,wa,.053,.037),.02)
        S.put(S.cap((0,1.42,-.165),(0,1.47,-.145),.066,.062),.02);S.cut(S.cap((0,1.44,-.155),(0,1.52,-.13),.052),.008)
        S.d+=wr(S,.0055,34)
        S.cut(S.Y-.918-(S.Z+.33)*.25,.01)
    sdf(g,jk,(-.45,.86,-.50),(.45,1.54,.24),.0095,JACKET,9000)
    def jn(S):
        S.put(S.ell((0,.945,-.33),(.165,.095,.130)),0)
        for k in(1,-1):
            hp=(.088*k,.925,-.30);kn=(.205*k,.800,.085);an=(.190*k,.470,-.120);S.put(S.cap(hp,kn,.088,.064),.05);S.put(S.ell((kn[0],kn[1]-.005,kn[2]+.005),(.064,.066,.068)),.03);S.put(S.cap(kn,an,.060,.050),.03)
        S.d+=wr(S,.005,30)
    sdf(g,jn,(-.31,.42,-.50),(.31,1.06,.20),.0095,JEANS,6500)
    def bt(S):
        for k in(1,-1):S.put(S.cap((.190*k,.52,-.115),(.190*k,.40,-.125),.056,.050),0);S.put(S.ell((.193*k,.375,-.055),(.046,.036,.135)),.03);S.put(S.box((.193*k,.348,-.055),(.044,.012,.130),.012),.006);S.put(S.ell((.193*k,.372,-.150),(.043,.040,.045)),.02)
    sdf(g,bt,(-.27,.32,-.24),(.27,.60,.11),.007,BOOT,3400)
    def gl(S):
        for k in(1,-1):
            h=(HA[0]*k,HA[1],HA[2]);S.put(S.cap((HA[0]*k,HA[1]+.006,HA[2]-.095),(HA[0]*k,HA[1]+.012,HA[2]-.03),.040,.038),0);S.put(S.ell((h[0],h[1]+.010,h[2]+.010),(.048,.026,.050)),.02)
            for j in range(4):q=(j-1.5)*.021;S.put(S.cap((h[0]+q,h[1]+.012,h[2]+.045),(h[0]+q,h[1]-.022,h[2]+.052),.0115),.008);S.put(S.cap((h[0]+q,h[1]-.022,h[2]+.052),(h[0]+q,h[1]-.026,h[2]+.020),.011),.006)
            S.put(S.cap((h[0]-.045*k,h[1]+.0,h[2]-.005),(h[0]-.040*k,h[1]-.022,h[2]+.030),.013),.012)
    sdf(g,gl,(-.42,1.09,.14),(.42,1.23,.34),.0055,GLOVE,4600)
    C=(0,1.615,-.115)
    def hm(S):
        S.put(S.ell(C,(.128,.143,.158)),0);S.put(S.ell((0,C[1]-.075,C[2]+.075),(.098,.068,.105)),.05);S.cut(S.Y-C[1]+.142,.02);S.cut(S.ell((0,C[1]-.16,C[2]-.01),(.095,.10,.11)),.02)
        S.cut(S.box((0,C[1]+.008,C[2]+.165),(.112,.042,.090),.030),.008)
    sdf(g,hm,(-.15,1.45,-.30),(.15,1.78,.09),.0065,HELMET,5200)
    def vz(S):S.put(S.ell(C,(.1235,.139,.1535)),0);S.cut(.05-abs(S.Y-C[1]-.008),.004);S.cut(S.Z-C[2]-.02,.004)
    sdf(g,vz,(-.15,1.55,-.12),(.15,1.70,.06),.0065,VISOR,900)
    sdf(g,lambda S:S.put(S.cap((0,1.44,-.155),(0,1.54,-.115),.054,.060),0),(-.08,1.40,-.24),(.08,1.62,-.03),.009,FACE,300)
    return g
def finish(g,smooth=38):
    # split at sharp edges, then normals by angle
    v=np.vstack(g.v);f=np.vstack(g.f);m=np.concatenate(g.m);p=np.round(v,5);_,ix=np.unique(np.c_[p,m],axis=0,return_inverse=True);ix=ix.ravel()
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];fn=np.cross(b-a,c-a);ar=np.linalg.norm(fn,axis=1);ok=ar>1e-12;f=f[ok];fn=fn[ok]/ar[ok][:,None];ar=ar[ok];w=ix[f];ct=math.cos(math.radians(smooth))
    inc={}
    for i,t in enumerate(w):
        for q in t:inc.setdefault(int(q),[]).append(i)
    V=[];N=[];M_=[];F=np.zeros_like(f);key={}
    for i in range(len(f)):
        for j in range(3):
            q=int(w[i,j]);l=np.array(inc[q]);s=l[fn[l]@fn[i]>ct];n=(fn[s]*ar[s][:,None]).sum(0);n/=np.linalg.norm(n);k=(q,)+tuple(np.round(n,2))
            r=key.get(k)
            if r is None:r=key[k]=len(V);V.append(v[f[i,j]]);N.append(n);M_.append(m[f[i,j]])
            F[i,j]=r
    return np.array(V),np.array(N),np.array(M_),F
if __name__=='__main__':
    import pickle,struct,os
    parts=dict(body=body(),steer=steer(),fw=wheel(.315,.095,0,True),rw=wheel(.31,.12,0,False),rider=rider());R={k:finish(g) for k,g in parts.items()}
    pickle.dump((R,FA,RA,AX,HEAD),open('bike.pkl','wb'))
    exec(open('export.py').read().split('def split')[0]);off=dict(fw=FA,rw=RA);V=[];N=[];F=[];n=0;S0={}
    for k,(v,nn,m,f) in R.items():V.append(v+off.get(k,0));N.append(nn);F.append(f+n);S0[k]=(n,len(v));n+=len(v)
    V=np.vstack(V);N=np.vstack(N);F=np.vstack(F);ao=bake(V*20,N,F,rays=90,R=9.)
    H={};B=b'';sc=1.8/32000
    for k,(v,nn,m,f) in R.items():
        a0,c0=S0[k];a=ao[a0:a0+c0]
        w=np.zeros(len(v))
        if k=='rider':w=np.where(np.isin(m,[JACKET,GLOVE])&(abs(v[:,0])>.17)&(v[:,1]>1.05),np.clip((v[:,2]+.10)/.27,0,1),0);w=w*w*(3-2*w)
        assert len(v)<65536
        q=np.zeros((len(v),4),'<i2');q[:,:3]=np.round(v/sc);b=np.zeros((len(v),4),np.int8);b[:,:3]=np.round(nn*127);c=np.zeros((len(v),4),np.uint8);c[:,0]=m;c[:,1]=np.round(a*255);c[:,2]=np.round(w*255)
        H[k]=[len(B),len(v),len(f)*3];x=q.tobytes()+b.tobytes()+c.tobytes()+f.astype('<u2').tobytes();x+=b'\0'*(-len(x)%4);B+=x
    h=json.dumps(dict(scale=sc,parts=H,front=FA.tolist(),rear=RA.tolist(),axis=AX.tolist(),head=HEAD.tolist())).encode();h+=b' '*(-len(h)%4);z=gzip.compress(struct.pack('<I',len(h))+h+B,9);json.dump(dict(b64=base64.b64encode(z).decode()),open('site/bike.json','w'));print({k:v[1:] for k,v in H.items()},os.path.getsize('site/bike.json'))
