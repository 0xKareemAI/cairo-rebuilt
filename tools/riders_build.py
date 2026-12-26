# Two and three wheels: the tuk-tuk, a commuter motorcycle, a classic scooter and a cargo tricycle, with the people on them.
# Run from cars.py (it shares that file's helpers). References: refs/traffic.md
from skimage import measure
import fast_simplification as _fs
exec(open('sculpt.py').read().split('    def mesh(')[0])
TUKY,ACC,ALU,BOXC,HELM,SHOE=23,24,25,26,27,28
RAKE=.46;AX_=A(0,math.cos(RAKE),-math.sin(RAKE));FORK,ARM,LEG=16,20,24
def last(b,n0,code,dm=None,uv=None):
    for p in b.p[n0:]:
        p['code']=code
        if dm is not None:p['dm']=dm(p['v'])
        if uv is not None:p['uv']=np.tile(uv,(len(p['v']),1))
def sdf(bag,fn,lo,hi,st,part,tris,opt=0,uv=None,sym=False,crease=80):
    S=Sd(lo,hi,st);fn(S)
    if sym:S.d=S.d
    v,f,_,_=measure.marching_cubes(np.pad(S.d,1,constant_values=9),0);v=(v-1)*st+A([a[0] for a in S.ax]);f=f[:,::-1]
    if tris<len(f):v,f=_fs.simplify(v.astype(np.float32),f.astype(np.int32),target_reduction=1-tris/len(f))
    v=np.asarray(v,float);f=np.asarray(f);
    if np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()<0:f=f[:,::-1]
    bag.add(v,f,part,crease=crease,opt=opt,sym=False,out='keep',uv=None if uv is None else np.tile(uv,(len(v),1)))
def rotab(a,b):
    a,b=nrm(A(*a)),nrm(A(*b));v=np.cross(a,b);c=a@b;K=A([0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]);return np.eye(3)+K+K@K/(1+c)
def skin(v,J0,J1):
    """how far each point moves when a chain of joints goes from pose J0 to pose J1"""
    D=[];T_=[]
    for i in range(len(J0)-1):
        a,b,c,d=A(*J0[i]),A(*J0[i+1]),A(*J1[i]),A(*J1[i+1]);u=b-a;t=np.clip(((v-a)@u)/(u@u),0,1);D.append(np.linalg.norm(v-a-t[:,None]*u,axis=1));T_.append((v-a)@rotab(b-a,d-c).T+c)
    D=np.array(D);w=np.exp(-(D-D.min(0))/.022);w/=w.sum(0);return np.einsum('ij,ijk->jk',w,np.array(T_))-v
def folds(S,a,f):return a*(np.sin(S.X*f*1.1+S.Y*f*1.7+np.sin(S.Z*f*.8)*1.4)*np.sin(S.Y*f*.9-S.Z*f*1.3+S.X*f*.5))
MIR=lambda p,k:(p[0]*k,p[1],p[2])
def person(c,J,opt,tag=(.13,.63),sleeve='short',hair=True,dress=False,s=1.,down=None,pivot=None,tash=False,helmet=0,q=1.,sandal=False):
    """J: hip, chest, neck, head centres; shoulder, elbow, hand, knee, ankle, toe given for the left side (or pairs)"""
    pr=lambda k:J[k] if isinstance(J[k][0],(tuple,list)) else (J[k],MIR(J[k],-1));hp,ch,nk,hd=[A(*J[k]) for k in('hip','chest','neck','head')];L=[(pr('sh')[i],pr('el')[i],pr('ha')[i],pr('kn')[i],pr('an')[i],pr('to')[i]) for i in(0,1)];hw=.088*s
    allp=np.vstack([hp,ch,nk,hd]+[A(*p) for l in L for p in l]);lo=allp.min(0)-.2*s;hi=allp.max(0)+.2*s;fd=nrm(A(0,0,1)+.0*hd)
    def shirt(S):
        S.put(S.ell((hp[0],hp[1]+.05*s,hp[2]),(.155*s,.11*s,.115*s)),0);S.put(S.cap(hp+A(0,.08*s,0),ch,.115*s,.125*s),.08);S.put(S.ell(ch+A(0,.02,0),(.175*s,.135*s,.115*s)),.07)
        for sh,el,ha,*_ in L:
            S.put(S.cap(ch+A(0,.10*s,-.01),sh,.075*s,.070*s),.06);e=A(*sh)+(A(*el)-A(*sh))*(1. if sleeve!='short' else .72);S.put(S.cap(sh,e,.062*s,.055*s if sleeve!='short' else .064*s),.03)
            if sleeve!='short':S.put(S.cap(el,A(*el)+(A(*ha)-A(*el))*.82,.052*s,.040*s),.02)
        S.put(S.cap(nk-A(0,.05,0)*s,nk,.068*s,.062*s),.03);S.d+=folds(S,.0045*s,34)
        if dress:
            for k,(_,_,_,kn,an,_) in zip((1,-1),L):S.put(S.cap(hp+A(hw*k,0,0),kn,.125*s,.105*s),.08);S.put(S.cap(kn,A(*an)+A(0,.03,0),.105*s,.10*s),.06)
        S.cut(S.cap(nk+A(0,.0,.01),nk+A(0,.09,.03)*s,.052*s),.006)
    def legs(S):
        S.put(S.ell(hp+A(0,.0,-.01),(.155*s,.095*s,.125*s)),0)
        for k,(_,_,_,kn,an,_) in zip((1,-1),L):a=hp+A(hw*k,-.01,.02);S.put(S.cap(a,kn,.085*s,.062*s),.04);S.put(S.cap(kn,A(*an)+(A(*kn)-A(*an))*.10,.060*s,.056*s),.025)
        S.d+=folds(S,.005*s,30)
    def flesh(S):
        S.put(S.ell(hd,(.074*s,.100*s,.092*s)),0);S.put(S.ell(hd+A(0,-.055,.028)*s,(.054*s,.058*s,.062*s)),.03);S.put(S.cap(hd+A(0,.014,.078)*s,hd+A(0,-.018,.089)*s,.009*s,.0135*s),.014);S.put(S.ell(hd+A(0,.032,.076)*s,(.050*s,.012*s,.016*s)),.012);S.put(S.ell(hd+A(0,-.052,.088)*s,(.022*s,.010*s,.010*s)),.01)
        for k in(1,-1):S.put(S.ell(hd+A(.076*k,-.005,-.005)*s,(.010*s,.028*s,.018*s)),.008);S.cut(S.ell(hd+A(.030*k,.010,.094)*s,(.016*s,.010*s,.010*s)),.008)
        S.put(S.cap(nk-A(0,.03,.0)*s,hd+A(0,-.05,-.02)*s,.052*s,.050*s),.02)
        for sh,el,ha,*_ in L:
            e=A(*sh)+(A(*el)-A(*sh))*.6 if sleeve=='short' else A(*el)+(A(*ha)-A(*el))*.7
            if sleeve=='short':S.put(S.cap(e,el,.046*s,.041*s),0);S.put(S.cap(el,ha,.041*s,.029*s),.012)
            else:S.put(S.cap(e,ha,.030*s,.029*s),0)
            S.put(S.ell(A(*ha)+A(0,.008,.018)*s,(.040*s,.028*s,.042*s)),.015);S.put(S.ell(A(*ha)+A(0,-.018,.026)*s,(.034*s,.022*s,.026*s)),.01)
    def shoes(S):
        for _,_,_,kn,an,to in L:an,to=A(*an),A(*to);S.put(S.cap(an-A(0,.045,.03)*s,to-A(0,.0,.0),.040*s,.034*s),0);S.put(S.cap(an-A(0,.03,.02)*s,an+A(0,.045,0)*s,.040*s,.042*s),.02)
    def haircut(S):
        S.put(S.ell(hd+A(0,.022,-.014)*s,(.082*s,.094*s,.098*s)),0);S.cut(S.Y-(hd[1]-.004*s)-.74*(S.Z-hd[2]),.01);S.d+=.0025*np.sin(S.X*160)*np.sin(S.Z*170)
    def scarf(S):
        S.put(S.ell(hd+A(0,.008,-.012)*s,(.096*s,.120*s,.112*s)),0);S.put(S.ell(hd+A(0,-.15,.0)*s,(.115*s,.10*s,.105*s)),.06);S.put(S.ell(ch+A(0,.10,.0)*s,(.165*s,.075*s,.125*s)),.05);S.d+=folds(S,.004,40);S.cut(S.ell(hd+A(0,-.012,.105)*s,(.056*s,.078*s,.050*s)),.01)
    def helm(S):
        S.put(S.ell(hd+A(0,.025,-.01)*s,(.125*s,.135*s,.145*s)),0);S.cut(S.box(hd+A(0,-.045,.14)*s,(.095*s,.085*s,.12*s),.03),.01);S.cut(S.Y-hd[1]+.095*s,.01)
    def shaped(fn,part,n0,n1,o,uv,code=None):
        for b,n in((c.n,int(n0*q)),(c.f,n1)):
            k=len(b.p);sdf(b,fn,lo,hi,.0125 if s>.8 else .010,part,n,o,uv);p=b.p[k]
            if code=='arm' and pivot is not None:
                v=p['v'];w=np.zeros(len(v))
                for sh,el,ha,*_ in L:
                    ch_=[A(*sh),A(*el),A(*ha)];l0=np.linalg.norm(ch_[1]-ch_[0]);l1=np.linalg.norm(ch_[2]-ch_[1]);D=[];T_=[]
                    for a,e,z,ln in((ch_[0],ch_[1],0,l0),(ch_[1],ch_[2],l0,l1)):t=np.clip((v-a)@(e-a)/ln**2,0,1);D.append(np.linalg.norm(v-a-t[:,None]*(e-a),axis=1));T_.append((z+t*ln)/(l0+l1))
                    i=np.argmin(D,0);d=np.min(D,0);w=np.where(d<.075*s,np.maximum(w,np.where(i,T_[1],T_[0])),w)
                w=np.where(v[:,1]>hd[1]-.12*s,0,w);p['code']=np.where(w>0,ARM,0);p['dm']=np.cross(AX_,v-pivot)*w[:,None]
            if code=='leg' and down is not None:
                v=p['v'];l=L[0];h=tuple(hp+A(hw,-.01,.02));J0=[tuple(hp),h,l[3],l[4],l[5]];J1=[tuple(hp),h,*down];m=v[:,0]>hp[0]+.015;d=skin(v,J0,J1);d[~m]=0;k_=np.clip((v[:,0]-hp[0]-.015)/.05,0,1)[:,None];p['dm']=d*k_;p['code']=np.where(np.abs(p['dm']).max(1)>1e-3,LEG,0)
    shaped(shirt,CLOTH,470 if not dress else 700,64 if not dress else 90,opt,(tag[0],.9 if dress else .25),'arm')
    if not dress:shaped(legs,CLOTH,430,60,opt,(tag[1],.75),'leg')
    shaped(flesh,SKIN,620,56,opt,(tag[0],.5),'arm');shaped(shoes,SKIN if sandal else SHOE,150,20,opt,(tag[1],.5),'leg')
    if dress:shaped(scarf,CLOTH,330,40,opt,(tag[1],.35))
    else:
        if hair:shaped(haircut,TYRE,120,20,opt,(0,0))
        for k in(1,-1):block(c.n,hd+A(.030*k,.033,.0800)*s,A(.017,.0038,.006)*s,TYRE,r=0,opt=opt)
        if tash:block(c.n,hd+A(0,-.037,.0905)*s,A(.024,.0055,.007)*s,TYRE,r=0,opt=opt)
    for k in(1,-1):ball(c.n,hd+A(.030*k,.010,.0775)*s,.0085*s,TRIM,k=5,m=3,opt=opt)
    if helmet:shaped(helm,HELM,260,40,helmet,(0,0))
# ---- shared parts of the motorcycles
def spoked(c,R,w,rim,drum,n=16):
    """wire wheel: tyre, bright rim, crossed spokes, drum hub"""
    h=w/2;b=c.wn;pr=[(h*math.sin(a),R-h*.95+h*.95*math.cos(a)) for a in np.linspace(-2.1,2.1,9)];lathe(b,pr[::-1]+[(0,rim)],TYRE,k=24,uv=True,crease=60,close=True)
    lathe(b,[(-h*.62,rim+.012),(-h*.55,rim-.010),(0,rim-.016),(h*.55,rim-.010),(h*.62,rim+.012)],CHROME,k=24,crease=60);lathe(b,[(-.058,.0),(-.058,drum*.8),(-.045,drum),(-.004,drum),(.004,drum*.5),(.05,drum*.5),(.058,.02),(.058,0)],ALU,k=14)
    for i in range(n*2):
        a=i*math.pi/n;e=a+(.42 if i%4<2 else -.42);s=1 if i%2 else -1;r0=drum*(.98 if s<0 else .5);p=A(s*.042,r0*math.cos(e),r0*math.sin(e));o=A(s*.006,(rim-.012)*math.cos(a),(rim-.012)*math.sin(a));t=nrm(np.cross(o-p,A(1,0,0)))*.0022
        b.add([p-t,p+t,o+t,o-t],[(0,1,2),(0,2,3)],CHROME,sym=False,out='keep')
    g=c.wf;lathe(g,[(-h,rim),(-h*.6,R),(h*.6,R),(h,rim)],TYRE,k=12,uv=True,crease=60);lathe(g,[(-h*.5,rim+.01),(h*.5,rim+.01),(h*.5,rim-.018),(-h*.5,rim-.018)],CHROME,k=12,close=True);lathe(g,[(-.05,0),(-.05,drum),(.05,drum),(.05,0)],ALU,k=6)
    for i in range(6):a=i*math.pi/6;d=A(0,math.cos(a),math.sin(a))*(rim-.01);t=nrm(np.cross(d,A(1,0,0)))*.003;g.add([-d-t,-d+t,d+t,d-t],[(0,1,2),(0,2,3)],CHROME,sym=False,out='keep')
    c.rt=R;c.ws=3
def forked(c,FA,fn):
    """what fn adds turns with the handlebar, about the raked steering axis through the front axle"""
    n0,f0=len(c.n.p),len(c.f.p);fn()
    for b,k in((c.n,n0),(c.f,f0)):last(b,k,FORK,lambda v:np.tile(FA,(len(v),1)))
def guard(b,C,R,w,a0,a1,k,part,th=.004,drop=.022,j=3):
    v=[]
    for sg in(0,1):
        for a in np.linspace(a0,a1,k):
            for x in np.linspace(-1,1,j):r=R-drop*x*x-th*sg;v.append((C[0]+x*w,C[1]+r*math.sin(a),C[2]+r*math.cos(a)))
    N=k*j;f=[]
    for i in range(k-1):
        for q in range(j-1):p=i*j+q;f+=[(p,p+1,p+1+j),(p,p+1+j,p+j),(N+p,N+p+1+j,N+p+1),(N+p,N+p+j,N+p+1+j)]
    n=nrm(A(*v)-A(*C));b.add(v,f,part,uv=BL(0,range(len(v))),crease=60,sym=False,out=lambda q:np.where((np.linalg.norm((q-A(*C))[:,1:],axis=1)>0)[:,None],0,0)+0*q+1e-9 if 0 else _side(q,C,R,drop,th,w))
def _side(q,C,R,drop,th,w):
    d=q-A(*C);x=d[:,0]/w;r=np.linalg.norm(d[:,1:],axis=1);o=(r>R-drop*x*x-th*.75)*2.-1;n=nrm(d*A(0,1,1));return n*o[:,None]
def handlebar(c,P,hand,light=None,mir=True):
    b=c.n;tube(b,[A(*p) for p in P],.011,CHROME,k=6,sym=True);d=nrm(A(*P[-1])-A(*P[-2]));e=A(*P[-1]);tube(b,[e-d*.12,e],.0165,TRIM,k=7,sym=True,cap=True);tube(b,[e-d*.13+A(0,-.004,.035),e-d*.01+A(0,-.010,.045)],.005,ALU,k=4,sym=True);block(b,e-d*.15,(.018,.018,.02),TRIM,r=.006,sym=True)
    tube(c.f,[A(*P[0]),e],.014,TRIM,k=3,sym=True)
    if mir:m=e-d*.13+A(.06,.20,.03);tube(b,[e-d*.15,e-d*.14+A(.015,.12,.03),m],.0045,TRIM,k=4,sym=True);ball(b,m,(.062,.040,.016),TRIM,k=8,m=5,sym=True);v=[m+A(.054*math.cos(t),.034*math.sin(t),-.0165) for t in np.arange(8)*math.pi/4];b.add(v,[(0,i+1,i) for i in range(1,7)],CHROME,out=(0,0,-1));block(c.f,m,(.055,.034,.014),TRIM,r=0,sym=True)
def lampm(c,p,r):
    n=c.n;p=A(*p);lathe(n,[(-.095,.0),(-.085,r*.55),(-.045,r*.92),(.0,r*1.02)],TRIM,c=p,ax='z',k=14);lathe(n,[(0,r*1.02),(.014,r*1.07),(.020,r*.98),(.004,r*.90)],CHROME,c=p,ax='z',k=14);lathe(n,[(.006,r*.93),(.022,r*.55),(.026,0)],BOWL,c=p,ax='z',k=14);ball(n,p+A(0,0,.02),.012,WHITE,k=5,m=3);lathe(c.f,[(-.09,.01),(.0,r)],TRIM,c=p,ax='z',k=6);lathe(c.f,[(0,r),(.012,0)],BOWL,c=p,ax='z',k=6)
def blink(b,p,s=1.,sym=True):block(b,p,A(.024,.018,.022)*s,AMBER,r=.007,sym=sym)
RID=dict(hip=(0,.88,-.30),chest=(0,1.22,-.245),neck=(0,1.405,-.205),head=(0,1.575,-.155),sh=(.185,1.345,-.215),el=(.315,1.13,-.05),ha=(.345,1.050,.205),kn=(.205,.735,.075),an=(.205,.385,-.095),to=(.215,.335,.045));RDOWN=((.245,.515,-.12),(.315,.115,-.06),(.335,.045,.075))
def shift(J,d):
    f=lambda p:tuple(A(*p)+A(*d));return {k:(f(v) if not isinstance(v[0],tuple) else tuple(f(q) for q in v)) for k,v in J.items()}
def front(c,FA,big=0.,plate_=True):
    """fork, wheel guard, lamp, clocks and bars of the commuter bike; the axis runs back from the axle at 26 degrees"""
    n,f=c.n,c.f;on=lambda t,x=0,o=0:FA+AX_*t+A(x,0,0)+np.cross(A(1,0,0),AX_)*o
    def go():
        tube(n,[on(-.01,.088),on(.36,.088)],.024+big,ALU,k=8,sym=True);tube(n,[on(.36,.088),on(.72,.088)],.017+big,CHROME,k=8,sym=True)
        for j in range(4):lathe(n,[(-.012,.02+big),(0,.031+big),(.012,.02+big)],TRIM,c=on(.38+j*.026,.088),ax='y',k=8,sym=True)
        for t in(.50,.71):block(n,on(t),(.115,.016,.030),TRIM,r=.008,rot=RX(-RAKE))
        tube(f,[on(.0,.088),on(.71,.088)],.026,ALU,k=3,sym=True)
        guard(n,FA,c.rt+.030,.062,.10,2.75,12,PAINT);guard(f,FA,c.rt+.030,.062,.10,2.75,4,PAINT,j=2,drop=.0)
        for z in(.30,.95):tube(n,[FA+A(.05,.0,.0),FA+A(.055,(c.rt+.012)*math.sin(1.2+z),(c.rt+.012)*math.cos(1.2+z))],.0045,CHROME,k=4,sym=True)
        L=on(.60,0,.13);lampm(c,L,.082);tube(n,[on(.58,.088),L+A(.082,0,-.02)],.008,TRIM,k=4,sym=True);c.lf=[[0,round(float(L[1]),3),round(float(L[2])+.03,3)]]
        for x in(.052,):lathe(n,[(-.03,.0),(-.025,.034),(.006,.042),(.010,.038)],TRIM,c=on(.755,x,.055),ax='y',k=10,sym=True);lathe(n,[(.008,.038),(.008,0)],LED,c=on(.755,x,.055),ax='y',k=10,sym=True,uv=True)
        blink(n,on(.56,.155,.10));tube(n,[on(.56,.09,.05),on(.56,.15,.09)],.005,TRIM,k=4,sym=True)
        h=on(.72);handlebar(c,[(0,h[1]+.035,h[2]+.01),(.09,h[1]+.04,h[2]+.01),(.17,h[1]+.10,h[2]-.02),(.255,h[1]+.115,h[2]-.06),(.375,h[1]+.10,h[2]-.115)],None)
        if plate_:
            k=len(n.p);plate(c,L[2]+.045,L[1]-.155,'f',.35,.55)
        for x in(.05,-.03):tube(n,[h+A(x,.08,.0),on(.62,x*1.6,.09),on(.42,x,.03),on(.25,x*.3,-.03)],.0035,TRIM,k=3)
    forked(c,FA,go)
def engine(c,dz):
    n=c.n;z=lambda *p:A(p[0],p[1],p[2]+dz)
    def cr(S):S.put(S.box((0,.345,.02),(.095,.105,.19),.05),0);S.put(S.ell((.0,.36,.09),(.125,.105,.105)),.03);S.put(S.ell((0,.36,-.10),(.115,.085,.085)),.03);S.put(S.box((0,.26,.02),(.07,.05,.13),.03),.03)
    k=len(n.p);sdf(n,cr,(-.16,.18,-.24),(.16,.52,.26),.011,ALU,420,crease=45);n.p[k]['v']+=A(0,0,dz)
    for i in range(6):block(n,z(0,.480+i*.024,.075+i*.004),(.082,.0045,.090),ALU if i>3 else TRIM,r=0,rot=RX(.16))
    block(n,z(0,.55,.085),(.058,.090,.066),TRIM,r=.01,rot=RX(.16));block(n,z(0,.645,.10),(.062,.030,.070),ALU,r=.014,rot=RX(.16));tube(n,[z(0,.62,.03),z(0,.63,-.09)],.024,TRIM,k=6);ball(n,z(0,.60,-.15),(.05,.055,.06),TRIM,k=8,m=5)
    block(c.f,z(0,.44,.05),(.09,.17,.15),ALU,r=0)
def tankseat(c,dz,seat=(-.05,-.74),tk=(.128,.098,.215)):
    n=c.n
    def tank(S):
        S.put(S.ell((0,.815,.185),(tk[0],tk[1],tk[2])),0);S.put(S.ell((0,.815,.03),(tk[0]*.78,tk[1]*.85,.19)),.08);S.cut(S.Y-.745,.03)
        for k in(1,-1):S.cut(S.ell((.185*k,.79,.0),(.09,.085,.15)),.04)
    for b,m in((n,520),(c.f,50)):k=len(b.p);sdf(b,tank,(-.17,.70,-.20),(.17,.96,.45),.011,PAINT,m,uv=(.5,(2304+32)/AH));b.p[k]['v']+=A(0,0,dz)
    lathe(n,[(0,.030),(.010,.030),(.014,0)],CHROME,c=(0,.908,.13+dz),ax='y',k=10);z0,z1=seat;L=(z0-z1)/2;m=(z0+z1)/2
    def st(S):S.put(S.box((0,.805,m),(.118,.036,L),.034),0);S.put(S.ell((0,.835,z1+.09),(.115,.040,.13)),.05);S.cut(S.ell((0,.905,m+.10),(.30,.070,.20)),.04)
    for b,q in((n,300),(c.f,28)):k=len(b.p);sdf(b,st,(-.16,.74,z1-.06),(.16,.92,z0+.05),.011,TRIM,q);b.p[k]['v']+=A(0,0,dz)
def moto():
    c=Car('moto',-1,1.96,.76,1.06);n,f=c.n,c.f;R=.300;FA,RA=A(0,R,.64),A(0,R,-.62);spoked(c,R,.080,.236,.075);c.wheels=[[0,R-.003,.64,2],[0,R-.003,-.62,3]];front(c,FA);engine(c,0);tankseat(c,0)
    T_=lambda p,r,k=6,part=TRIM,sym=True:tube(n,[A(*q) for q in p],r,part,k=k,sym=sym)
    T_([(0,.88,.35),(0,.76,.15),(0,.73,-.14)],.018,sym=False);T_([(.02,.80,.36),(.05,.55,.30),(.055,.25,.20),(.075,.22,-.10),(.095,.35,-.24),(.10,.72,-.20)],.014);T_([(.095,.72,-.16),(.105,.76,-.50),(.095,.78,-.78)],.011);T_([(.095,.42,-.24),(.105,.72,-.52)],.010)
    T_([(.085,.37,-.23),(.098,R,-.62),(.098,R,-.68)],.017);a,b=A(.135,.72,-.50),A(.125,.33,-.61);T_([a,b],.010,part=CHROME);T_([a+(b-a)*.12,a+(b-a)*.62],.030,part=CHROME,k=8);T_([a,a+(b-a)*.12],.022);tube(f,[a,b],.026,CHROME,k=3,sym=True)
    for y,z,w in((.60,-.25,.085),):
        def side(S):
            for k in(1,-1):S.put(S.ell((.105*k,.60,-.265),(.028,.090,.125)),0)
        for q,m in((n,150),(f,16)):sdf(q,side,(-.15,.48,-.42),(.15,.72,-.12),.011,PAINT,m,uv=(.5,(2304+32)/AH))
    guard(n,RA,R+.045,.072,.35,2.55,11,PAINT);guard(f,RA,R+.045,.072,.35,2.55,4,PAINT,j=2,drop=0)
    # exhaust on the right, chain case on the left, pegs, stand, rear lamp, carrier
    T_([(-.02,.62,.17),(-.05,.56,.26),(-.10,.36,.29),(-.125,.24,.16),(-.135,.235,-.20)],.019,part=CHROME,k=7,sym=False);T_([(-.140,.24,-.18),(-.150,.27,-.36),(-.158,.33,-.86)],.041,part=CHROME,k=9,sym=False);lathe(n,[(-.001,.041),(0,.02)],UNDER,c=(-.158,.33,-.862),ax='z',k=9);tube(f,[A(-.140,.24,-.10),A(-.158,.33,-.86)],.042,CHROME,k=4)
    block(n,(.088,R+.015,-.40),(.014,.058,.27),ALU,r=.012,rot=RX(0));T_([(.09,.285,-.035),(.255,.290,-.035)],.013,k=6);T_([(.10,.36,-.40),(.225,.355,-.40)],.012,k=5);T_([(.10,.24,-.05),(.19,.10,.12)],.008,part=CHROME,sym=False);tube(f,[A(-.25,.29,-.035),A(.25,.29,-.035)],.016,TRIM,k=3)
    T_([(.085,.79,-.55),(.10,.835,-.70),(.105,.84,-.93),(0,.84,-.965)],.009,part=CHROME,k=5);T_([(.105,.84,-.90),(.10,.62,-.63)],.007,part=CHROME,k=4)
    for z in(-.76,-.84,-.91):T_([(-.105,.84,z),(.105,.84,z)],.006,part=CHROME,k=4,sym=False)
    for q in(n,f):block(q,(0,.735,-.90),(.050,.030,.022),RED,r=.008 if q is n else 0)
    c.lr=[[0,.735,-.93]];blink(n,(.13,.735,-.88));T_([(0,.735,-.88),(.12,.735,-.88)],.005,k=4);plate(c,-.945,.63,'r',.25,.55)
    T_([(.17,.23,.17),(.20,.40,.29),(.20,.55,.30),(.09,.62,.30)],.010,part=CHROME,k=5)
    # riders
    person(c,RID,3,(.13,.63),down=RDOWN,pivot=FA,tash=True,helmet=7)
    P2=dict(hip=(0,.905,-.625),chest=(0,1.245,-.60),neck=(0,1.43,-.565),head=(0,1.60,-.52),sh=(.18,1.37,-.585),el=(.285,1.13,-.50),ha=(.185,1.03,-.30),kn=(.265,.775,-.27),an=(.215,.445,-.43),to=(.220,.395,-.30))
    person(c,P2,4,(.37,.81),sleeve='long');person(c,dict(P2,ha=((.17,1.22,-.36),(-.17,1.04,-.32)),el=((.27,1.16,-.50),(-.285,1.13,-.50))),5,(.55,.21),sleeve='long',dress=True)
    person(c,dict(hip=(0,.945,.02),chest=(0,1.13,.03),neck=(0,1.235,.045),head=(0,1.345,.06),sh=(.115,1.19,.03),el=(.17,1.08,.12),ha=(.11,1.03,.24),kn=(.15,.86,.19),an=(.165,.66,.12),to=(.165,.63,.20)),6,(.71,.93),s=.66,q=.6)
    for q in(n,f):
        near=q is n;block(q,(0,1.055,-.80),(.205,.205,.185),BOXC,r=.02 if near else 0,opt=2)
        if near:block(q,(0,1.225,-.80),(.212,.012,.192),TRIM,r=.004,opt=2);block(q,(0,.848,-.80),(.15,.010,.16),TRIM,r=0,opt=2)
    def sack(S):S.put(S.ell((0,.98,-.80),(.23,.15,.16)),0);S.put(S.ell((-.05,1.12,-.80),(.19,.12,.14)),.03);S.d+=folds(S,.010,26)
    for q,m in((n,260),(f,34)):sdf(q,sack,(-.32,.80,-1.02),(.32,1.32,-.56),.018,CARGO,m,8,uv=(.31,.5))
    c.g=Bag();c.band=None;c.rmeta=[1,1];return c
def scoot():
    c=Car('scoot',-1,1.78,.72,1.05);n,f=c.n,c.f;R=.215;FA,RA=A(0,R,.64),A(0,R,-.60);h=.045
    lathe(c.wn,[(-h,.13),(-h-.003,.17),(-h*.7,R-.008),(-h*.25,R),(h*.25,R),(h*.7,R-.008),(h+.003,.17),(h,.13)],TYRE,k=20,uv=True,crease=50)
    for s in(1,-1):lathe(c.wn,[(s*h,.13),(s*.030,.115),(s*.022,.07),(s*.045,.05),(s*.048,0)],ALU,k=16)
    lathe(c.wf,[(-h,0),(-h,.13),(-h*.8,R),(h*.8,R),(h,.13),(h,0)],[TYRE]*0 or TYRE,k=9,uv=True,crease=50);c.rt=R;c.ws=3;c.wheels=[[0,R-.003,.64,2],[0,R-.003,-.60,3]];U=(.5,(2304+32)/AH)
    def fr():
        def fen(S):
            S.put(S.ell((0,R+.045,.65),(.105,.235,.285)),0);S.cut(S.ell((0,R+.01,.65),(.075,.225,.265)),.01);S.cut(S.Y-R-.045+(S.Z-.65)*.05,.01)
        for b,m in((n,420),(f,44)):sdf(b,fen,(-.13,.20,.33),(.13,.52,.96),.0095,PAINT,m,uv=U)
        on=lambda t,x=0:FA+AX_*t+A(x,0,0);tube(n,[FA+A(.062,0,-.02),on(.14,.055)+A(0,0,-.02),on(.25,.0)],.016,ALU,k=6);
        def hs(S):S.put(S.ell((0,1.015,.265),(.088,.072,.105)),0);S.put(S.cap((-.24,1.012,.225),(.24,1.012,.225),.024),.04)
        for b,m in((n,260),(f,40)):sdf(b,hs,(-.28,.92,.12),(.28,1.11,.39),.0095,PAINT,m,uv=U)
        lampm(c,(0,1.02,.352),.060);c.lf=[[0,1.02,.385]];handlebar(c,[(.0,1.012,.225),(.22,1.012,.222),(.365,1.000,.195)],None);tube(n,[on(.2),on(.86)],.022,PAINT,k=8,sym=False);n.p[-1]['uv'][:]=U
    forked(c,FA,fr)
    def shield(S):
        S.put(S.box((0,.565,.385),(.235,.315,.030),.03),0);S.d=np.maximum(S.d,-(S.d+.0+.011)) if 0 else S.d;S.put(S.box((0,.255,.13),(.205,.022,.285),.02),.05);S.put(S.cap((0,.30,.40),(0,.86,.325),.050,.040),.03)
    def bend(S):S.Z=S.Z+.55*np.clip(np.abs(S.X)-.03,0,None)**1.45+.18*(S.Y-.56)*(S.Y>.3);shield(S)
    for b,m in((n,560),(f,60)):sdf(b,bend,(-.26,.20,-.20),(.26,.93,.47),.0115,PAINT,m,uv=U)
    def rear(S):
        S.put(S.box((0,.545,-.44),(.115,.185,.40),.07),0);S.put(S.ell((.125,.475,-.555),(.115,.165,.285)),.02);S.put(S.ell((-.125,.475,-.555),(.115,.165,.285)),.02);S.cut(S.cap((-.06,R,-.60),(.06,R,-.60),R+.022),.01);S.cut(S.Y-.30,.02)
    for b,m in((n,760),(f,80)):sdf(b,rear,(-.27,.24,-.88),(.27,.78,-.0),.012,PAINT,m,uv=U)
    def st(S):S.put(S.box((0,.775,-.40),(.125,.045,.355),.045),0);S.cut(S.ell((0,.865,-.27),(.3,.065,.17)),.04)
    for b,m in((n,260),(f,28)):sdf(b,st,(-.16,.70,-.80),(.16,.87,-.0),.011,TRIM,m)
    for x in(.07,.13):block(n,(x,.283,.12),(.010,.005,.22),TRIM,r=0,sym=True)
    trimp=[(.245,.27,.36),(.245,.55,.36),(.235,.82,.34)];tube(n,[A(*p) for p in trimp],.008,CHROME,k=5,sym=True);tube(n,[(-.09,.30,-.40),(-.12,.20,-.62),(-.12,.22,-.80)],.032,UNDER,k=7);block(n,(0,.24,-.36),(.07,.07,.18),ALU,r=.03)
    for q in(n,f):block(q,(0,.60,-.862),(.045,.040,.022),RED,r=.008 if q is n else 0)
    c.lr=[[0,.60,-.885]];blink(n,(.150,.60,-.82));blink(n,(.17,.80,.40),.8);plate(c,-.885,.46,'r',.1,.55)
    tube(n,[(.09,.80,-.62),(.10,.86,-.76),(.0,.865,-.88)],.009,CHROME,k=5,sym=True);tube(n,[(.10,.86,-.80),(.10,.56,-.84)],.007,CHROME,k=4,sym=True)
    lathe(n,[(-.045,.12),(-.045,.17),(-.03,.205),(.03,.205),(.045,.17),(.045,.12)],TYRE,c=(0,.72,-.90),ax='z',k=16,uv=True,opt=8) if 0 else None
    J=dict(RID,hip=(0,.90,-.30),chest=(0,1.245,-.285),neck=(0,1.43,-.255),head=(0,1.60,-.205),sh=(.185,1.37,-.27),el=(.325,1.145,-.10),ha=(.335,1.022,.185),kn=(.165,.735,.095),an=(.135,.355,.075),to=(.150,.305,.205))
    person(c,J,3,(.13,.63),sleeve='long',down=((.255,.525,-.14),(.315,.115,-.09),(.335,.045,.04)),pivot=FA,helmet=7,sandal=True)
    P2=dict(hip=(0,.915,-.63),chest=(0,1.25,-.61),neck=(0,1.435,-.58),head=(0,1.605,-.535),sh=(.175,1.375,-.60),el=(.275,1.14,-.52),ha=(.175,1.05,-.33),kn=(.285,.80,-.30),an=(.285,.45,-.40),to=(.29,.40,-.27))
    person(c,P2,4,(.37,.81));person(c,P2,5,(.55,.21),sleeve='long',dress=True)
    person(c,dict(hip=(0,.56,.16),chest=(0,.80,.17),neck=(0,.905,.18),head=(0,1.015,.12),sh=(.115,.86,.16),el=(.17,.80,.20),ha=(.12,.86,.29),kn=(.07,.42,.22),an=(.075,.30,.10),to=(.08,.295,.16)),6,(.71,.93),s=.62,q=.6) if 0 else None
    for q in(n,f):
        near=q is n;block(q,(0,1.085,-.71),(.20,.205,.18),BOXC,r=.02 if near else 0,opt=2)
        if near:block(q,(0,1.255,-.71),(.207,.012,.187),TRIM,r=.004,opt=2)
    def bag_(S):S.put(S.ell((0,.42,.21),(.15,.13,.095)),0);S.d+=folds(S,.008,34)
    for q,m in((n,160),(f,22)):sdf(q,bag_,(-.2,.26,.08),(.2,.6,.34),.016,CARGO,m,8,uv=(.31,.5))
    c.g=Bag();c.band=None;c.rmeta=[1,1];return c
def trike():
    c=Car('trike',-1,3.28,1.28,1.32);n,f=c.n,c.f;dz=.68;R=.300;FA=A(0,R,1.32)
    h=.048;lathe(c.wn,[(-h,.17),(-h-.004,.22),(-h*.75,R-.012),(-h*.3,R),(h*.3,R),(h*.75,R-.012),(h+.004,.22),(h,.17)],TYRE,k=22,uv=True,crease=50)
    for s in(1,-1):lathe(c.wn,[(s*h,.17),(s*(h-.012),.150),(s*.012,.135),(s*.010,.08),(s*.052,.07),(s*.058,0)],RIM,k=18,uv=True);c.wn.p[-1]['uv'][:,0]/=.17
    lathe(c.wf,[(-h,0),(-h,.17),(-h*.8,R),(h*.8,R),(h,.17),(h,0)],TYRE,k=9,uv=True,crease=50);c.rt=R;c.ws=2;c.wheels=[[0,R-.003,1.32,2],[.485,R-.003,-.86,0]]
    front(c,FA,.004);engine(c,dz);tankseat(c,dz,(-.05,-.46))
    T_=lambda p,r,k=6,part=TRIM,sym=True:tube(n,[A(*q) for q in p],r,part,k=k,sym=sym)
    T_([(0,.88,1.03),(0,.76,.83),(0,.70,.40),(0,.62,.0)],.022,sym=False);T_([(.02,.80,1.04),(.05,.50,.98),(.07,.25,.86),(.09,.22,.40),(.16,.40,.12),(.22,.50,-.10)],.017);T_([(.24,.50,.06),(.24,.50,-1.55)],.024,k=4);T_([(.24,.50,.06),(.10,.72,.30)],.015)
    T_([(-.44,R,-.86),(.44,R,-.86)],.032,part=UNDER,k=6,sym=False);ball(n,(0,R,-.86),(.10,.09,.09),UNDER,k=8,m=5);T_([(0,.30,-.80),(0,.38,.45)],.020,part=UNDER,sym=False)
    for q in(-1,1):T_([(.40,.42,-.86-.36),(.40,.35,-.86),(.40,.42,-.86+.36)],.014,part=UNDER,k=4) if q>0 else None
    T_([(.12,.285,.645),(.27,.290,.645)],.014);tube(f,[A(-.27,.29,.645),A(.27,.29,.645)],.016,TRIM,k=3)
    T_([(-.02,.62,.85),(-.05,.56,.94),(-.10,.36,.97),(-.13,.24,.84),(-.14,.235,.40)],.019,part=CHROME,k=7,sym=False);T_([(-.14,.235,.42),(-.15,.25,.0)],.040,part=UNDER,k=8,sym=False)
    # cargo bed: pressed sides, rails, ladder rack behind the rider
    W,y0,y1,z0,z1=.61,.60,.90,-1.60,.10
    for b,near in c.two():
        for q in(0,1):
            x=W-.018*q;b.add([(x,y0,z0),(x,y0,z1),(x,y1,z1),(x,y1,z0)],[(0,1,2),(0,2,3)],PAINT,uv=BL(0,range(4)),out=(1-2*q,0,0))
        for z,o in((z0,-1),(z0+.018,1),(z1,1),(z1-.018,-1)):b.add([(-W,y0,z),(W,y0,z),(W,y1,z),(-W,y1,z)],[(0,1,2),(0,2,3)],PAINT,uv=BL(0,range(4)),out=(0,0,o),sym=False)
        for y,o in((y0,-1),(y0+.02,1)):b.add([(-W,y,z0),(W,y,z0),(W,y,z1),(-W,y,z1)],[(0,1,2),(0,2,3)],UNDER if o<0 else PLAST,out=(0,o,0),sym=False)
    for y in(y0+.02,y1-.012):T_([(W+.006,y,z0),(W+.006,y,z1)],.014,part=PAINT,k=4);n.p[-1]['uv'][:]=(.5,(2304+32)/AH);tube(n,[(-W,y,z0-.004),(W,y,z0-.004)],.014,PAINT,k=4);n.p[-1]['uv'][:]=(.5,(2304+32)/AH)
    for z in np.linspace(z0+.02,z1-.02,6):block(n,(W+.008,(y0+y1)/2,z),(.010,(y1-y0)/2+.0,.022),PAINT,r=0,sym=True);n.p[-1]['uv'][:]=(.5,(2304+32)/AH)
    pc=lambda:n.p[-1]['uv'].__setitem__(slice(None),(.5,(2304+32)/AH))
    T_([(W,1.04,z0),(W,1.04,z1)],.012,k=5,part=PAINT);pc();tube(f,[(W,1.04,z0),(W,1.04,z1)],.014,PAINT,k=3,sym=True);f.p[-1]['uv'][:]=(.5,(2304+32)/AH)
    for z in np.linspace(z0,z1,5):T_([(W,y1,z),(W,1.04,z)],.010,k=4,part=PAINT);pc()
    T_([(W,y1,z1),(W,1.30,z1),(0,1.30,z1)],.014,k=5,part=PAINT);pc();tube(n,[(-W,1.10,z1),(W,1.10,z1)],.012,PAINT,k=5);pc();tube(f,[(-W,1.30,z1),(W,1.30,z1)],.016,PAINT,k=3);f.p[-1]['uv'][:]=(.5,(2304+32)/AH)
    for z in(z0,(z0+z1)/2,z1):tube(f,[(W,y1,z),(W,1.04 if z<z1 else 1.30,z)],.013,PAINT,k=3,sym=True);f.p[-1]['uv'][:]=(.5,(2304+32)/AH)
    for x in(.0,.30):T_([(x,y1,z1),(x,1.30,z1)],.010,k=4,part=PAINT,sym=x>0);pc()
    for b,near in c.two():block(b,(.50,.70,z0-.022),(.055,.035,.012),RED,r=.008 if near else 0,sym=True);block(b,(.36,.70,z0-.022),(.04,.035,.012),AMBER,r=.008 if near else 0,sym=True)
    c.lr=[[.50,.70,-1.64]];plate(c,z0-.03,.52,'r',0,.6);guard(n,(.485,R,-.86),R+.045,.085,.25,2.9,8,UNDER) if 0 else None
    block(n,(.0,.42,z0-.01),(.58,.030,.018),PAINT,r=.006);pc();T_([(.40,.42,z0),(.40,.52,z0+.05)],.014,k=4)
    person(c,shift(RID,(0,0,dz)),3,(.13,.63),down=tuple(tuple(A(*p)+A(0,0,dz)) for p in RDOWN) if 0 else None,pivot=FA,tash=True,sandal=True)
    # loads: sacks, crates, somebody sitting in the back
    rg=np.random.default_rng(8)
    def sacks(S):
        for i,(x,y,z,w) in enumerate([(-.28,.73,-1.30,.0),(.28,.73,-1.28,.1),(-.27,.73,-.82,.2),(.29,.73,-.80,.0),(-.28,.73,-.34,.1),(.28,.73,-.33,.0),(0,.93,-1.10,.1),(-.06,.93,-.60,.0)]):S.put(S.ell((x,y,z),(.29,.125,.235),0,w),.012)
        S.d+=folds(S,.010,22)
    for b,m in((n,900),(f,70)):sdf(b,sacks,(-.60,.60,-1.58),(.60,1.09,-.06),.022,CARGO,m,2,uv=(.31,.5))
    for b,near in c.two():
        for i in range(3):
            for j in range(2):
                for k in range(2 if i else 3):block(b,(.29*(2*j-1),.745+.23*k,-1.32+.48*i),(.26,.108,.215),CARGO,r=.012 if near else 0,opt=4,tag=(i*.31+j*.17+k*.43+.05)%1)
    S0=dict(hip=(.26,.70,-.95),chest=(.26,1.03,-1.01),neck=(.26,1.21,-1.0),head=(.26,1.375,-.96),sh=((.44,1.15,-1.01),(.08,1.15,-1.01)),el=((.52,.96,-.86),(.02,.93,-.86)),ha=((.50,1.02,-.62),(.12,.86,-.64)),kn=((.38,.98,-.62),(.14,.98,-.62)),an=((.36,.68,-.42),(.16,.68,-.42)),to=((.36,.645,-.30),(.16,.645,-.30)))
    person(c,S0,5,(.37,.81),q=.8)
    c.g=Bag();c.band=None;c.rmeta=[1,1];return c
# ---- the tuk-tuk: black body, yellow windscreen surround, canvas hood
def tuk():
    c=Car('tuk',-1,2.66,1.32,1.72);n,f=c.n,c.f;zf,zr,rt=1.08,-.90,.208
    lathe(c.wn,[(-.045,.112),(-.050,.155),(-.038,.198),(-.015,rt),(.015,rt),(.038,.198),(.050,.155),(.045,.112)],TYRE,k=18,uv=True,crease=50);lathe(c.wn,[(.045,.112),(.040,.106),(.012,.095),(.010,.060),(.036,.048),(.041,.02),(.042,0)],RIM,k=18,uv=True);c.wn.p[-1]['uv'][:,0]/=.112;c.ws=2;lathe(c.wn,[(-.045,.112),(-.02,.09),(-.02,0)],RIM,k=14,uv=True);lathe(c.wf,[(-.045,0),(-.045,.12),(-.04,rt),(.04,rt),(.045,.12),(.045,0)],TYRE,k=8,uv=True,crease=50);c.rt=rt;c.wheels=[[0,rt-.003,zf,2],[.555,rt-.003,zr,0]]
    U1=(.5,(2304+32)/AH)
    # rear tub
    W=lambda z,y:.655-ell(-z,.95,1.35,.035)-.02*np.clip((.45-y)/.2,0,1)**2-.012*np.clip((y-.74)/.1,0,1)
    K=[(-.40,.24,0,.0,.02),(-.41,.62,.03,.0,.02),(-.44,.82,.03,.0,.025),(-1.20,.85,.04,.0,.03),(-1.295,.81,.05,.02,.045),(-1.315,.44,.0,.03,.05),(-1.285,.30,.03,.03,.04),(-1.21,.25,0,.02,.03)]
    ar=.268
    for bag,near in c.two():
        L=Shell(K,W,.65,near,.2 if near else 9);c.shell=L if near else c.shell;op=L.xy([(0,-.48),(.575,-.48),(.575,-1.14),(0,-1.14)],'f','z');L.ribbon(bag,holes=[op],rg=None if near else [FABRIC],uv=BL,cols=(0,.5,1,1.33,1.67,2) if near else (0,1,2));L.side(bag,arch(zr,rt+.03,ar,.2,13 if near else 5).union(sbox(-9,-1,9,.27)),uv=lambda z,y:BL(0,np.asarray(z)),d=.15 if near else 9,flange=.04 if near else 0)
    L=c.shell;liners(c,W,[(zr,rt+.03,ar)],.27,8);a=np.linspace(.12,math.pi-.12,14);p=np.c_[zr+(ar+.008)*np.cos(a),rt+.03+(ar+.008)*np.sin(a)];q=L.sp(p);trim(n,q,np.tile([1.,0,0],(14,1)),[(-.016,-.002),(-.014,.016),(.014,.016),(.016,-.002)],ACC,closed=False)
    for b,near in c.two():
        P=[(.50,.235,-.42),(.52,.235,.52),(.45,.235,.72),(.30,.235,.80),(0,.235,.80),(0,.235,-.42)];q=len(P);b.add(P+[(x,y+.045,z) for x,y,z in P],[(0,1,2),(0,2,5),(2,3,4),(2,4,5),(6,7,8),(6,8,11),(8,9,10),(8,10,11)]+[t for i in range(4) for t in((i,i+1,i+1+q),(i,i+1+q,i+q))],[UNDER]*4+[TRIM]*4+[ACC]*8,crease=30,out=lambda c_:np.where(c_[:,1:2]>.275,A(0,1,0),np.where(c_[:,1:2]<.24,A(0,-1,0),(c_-A(0,.2575,.2))*A(1,0,1))))
    # front cowl: outlines at several heights, joined; the screen opening is cut out of it
    from scipy.interpolate import PchipInterpolator as PI
    RW=A([.235,.400,1.02,.70],[.34,.430,1.075,.62],[.55,.470,1.10,.575],[.80,.505,1.105,.555],[.96,.515,1.085,.55],[1.06,.515,1.05,.55],[1.30,.508,.915,.535],[1.52,.498,.775,.52],[1.60,.485,.70,.50],[1.635,.44,.62,.48]);I=PI(RW[:,0],RW[:,1:]);UL=1.
    def out(y):
        w,z0,z1=I(y);q=[(0,z0),(w*.55,z0-.012),(w,z0-.085),(w+.004,z1)];Q=fillet(q,[0,.30,.105,0],5);p=np.array([x[0] for x in Q]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return p,d
    def loft(uy):
        o=[]
        for u,y in uy:p,d=out(y);t=u*d[-1];o.append((np.interp(t,d,p[:,0]),y,np.interp(t,d,p[:,1])))
        return A(*o)
    def ux(x,y):p,d=out(y);i=np.argmax(p[:,0]>=x-1e-9) if x>0 else 0;return 0 if x<=0 else float(np.interp(x,p[:i+1,0],d[:i+1])/d[-1])
    cen=A(0,.9,.55)
    def surf(b,y0,y1,holes,part,k,m,regions=None,off=0.):
        ys=np.unique(np.r_[y0,y1,[r for r in RW[:,0] if y0<r<y1] if m>4 else [],np.linspace(y0,y1,m)]);us=np.linspace(0,1,k);H=[[(ux(x,y),y) for x,y in h] for h in holes];hp=[Polygon(h) for h in H];g=[(u,y) for u in us for y in ys if not any(h.buffer(.02).contains(Point(u,y)) for h in hp)]
        v,fc,r=tri([(u,y0) for u in us]+[(1,y) for y in ys[1:-1]]+[(u,y1) for u in us[::-1]]+[(0,y) for y in ys[1:-1][::-1]],H,A(*g),True);
        if regions is None:fc=fc[r==0];pt=part
        else:pt=np.array([part,*regions])[r]
        x=loft(v);b.add(x,fc,pt,uv=BL(0,range(len(v))),out=lambda q:(q-cen)*A(1,.15,1),crease=50);return x
    scr=half([(0,1.135),(.425,1.135),(.405,1.515),(0,1.515)],.075,4,.12);well=[(0,.2351),(.150,.2351),(.150,.40),(.115,.475),(0,.49)]
    for b,k,m in((n,15,12),(f,6,2)):
        near=b is n;s0=scr if near else [(0,1.135),(.425,1.135),(.405,1.515),(0,1.515)];surf(b,.235,1.055,[well],PAINT,k,m,None);surf(b,1.055,1.635,[s0],TUKY,k,max(4,m//2) if near else 2,None if near else [FGLASS])
        e=loft([(1,y) for y in np.linspace(.235,1.635,8 if near else 3)]);b.add(np.vstack([e,e*A(1,1,1)-A(.05,0,0)]),[t for j in range(len(e)-1) for t in((j,j+1,j+1+len(e)),(j,j+1+len(e),j+len(e)))],TRIM,out=(0,0,-1),crease=30)
    x=loft([(ux(a_,b_),b_) for a_,b_ in scr]);m_=[i for i in range(len(scr)) if scr[i][0]>1e-6 or 1];o=[i for i in range(len(scr))];nn=nrm((x-A(0,1.3,.2))*A(.5,.25,1));k0=[i for i,p_ in enumerate(scr) if p_[0]<=1e-9]
    i0=max(k0) if (max(k0)+1)%len(scr) not in k0 else [i for i in k0 if (i+1)%len(scr) not in k0][0];od=[(i0+j)%len(scr) for j in range(len(scr)) if (i0+j)%len(scr)==i0 or scr[(i0+j)%len(scr)][0]>1e-9];od.append([i for i in k0 if (i-1)%len(scr) not in k0][0]);pp,nm=x[od],nn[od];bb=np.cross(nrm(np.gradient(pp,axis=0)),nm);trim(n,pp,nm,[(.016,-.001),(.013,.008),(-.008,.008),(-.012,-.012)],TRIM,closed=False,flip=np.einsum('ij,ij->i',bb,pp-A(0,1.32,.9)).sum()<0)
    gv,gf=tri(scr,(),A(*[(a_,b_) for a_ in(.1,.2,.3) for b_ in(1.23,1.33,1.43)]));gx=loft([(ux(a_,b_),b_) for a_,b_ in gv])-A(0,0,.012);c.g.add(gx,gf,G_WIND,uv=np.c_[gv[:,0]/4+.5,(gv[:,1]-1.135)/4],out=(0,.3,1))
    tube(n,[(.02,1.10,1.055),(-.05,1.20,1.005),(-.19,1.40,.890)],.0045,TRIM,k=4);tube(n,[(.0,1.565,.765),(0,1.50,.74)],.004,TRIM,k=3);block(n,(0,1.475,.735),(.10,.028,.010),PLAST,r=.008)
    # twin lamps, lower dimples, vents, blinkers in the yellow band
    for x_,y_,r in((.315,.845,.078),):
        p=loft([(ux(x_,y_),y_)])[0]+A(0,0,-.002);lathe(n,[(-.03,r+.010),(.012,r+.010),(.020,r+.002),(.010,r-.006)],CHROME,c=p,ax='z',k=18,sym=True);lathe(n,[(.012,r-.006),(-.02,r*.6),(-.04,0)],BOWL,c=p,ax='z',k=18,sym=True);ball(n,p+A(0,0,-.015),.014,WHITE,k=5,m=4,sym=True);lathe(c.g,[(.012,r-.004),(.026,r*.5),(.030,0)],G_LENS,c=p,ax='z',k=16,sym=True);lathe(f,[(.0,r+.008),(.014,r),(.014,0)],BOWL,c=p,ax='z',k=7,sym=True);c.lf=[[x_,y_,round(float(p[2])+.03,3)]]
    for y_ in(.66,.695,.73):p=loft([(0,y_)])[0];block(n,p+A(0,0,.002),(.085,.008,.008),GRILLE,r=0)
    p=loft([(0,.86)])[0];block(n,p,(.13,.055,.012),TRIM,r=.01)
    for b,near in c.two():p=loft([(ux(.375,1.093),1.093)])[0];block(b,p-A(0,0,.004),(.068,.019,.014),AMBER,r=.006 if near else 0,sym=True,rot=RY(.35));block(b,(.52,.66,-1.322),(.045,.085,.012),RED,r=.01 if near else 0,sym=True);block(b,(.425,.66,-1.324),(.04,.06,.011),AMBER,r=.01 if near else 0,sym=True)
    c.lr=[[.52,.66,-1.34]];plate(c,-1.352,.50,'r',.0,.8)
    # rounded hood over the front wheel
    def mg(S):S.put(S.ell((0,rt+.075,zf+.03),(.125,.205,.262)),0);S.cut(S.ell((0,rt+.035,zf+.0),(.092,.200,.235)),.01);S.cut(S.Y-rt-.075-np.clip(zf-.05-S.Z,0,1)*.2,.01)
    for b,m in((n,380),(f,40)):sdf(b,mg,(-.15,.15,.80),(.15,.52,1.40),.0105,PAINT,m,uv=U1)
    tube(n,[(.062,rt,zf),(.066,.48,zf-.10)],.016,TRIM,k=6,sym=True);block(n,(0,.42,.86),(.15,.16,.02),UNDER,r=0)
    # canvas hood on hoops
    WC=lambda z,y:.600-.16*np.clip((y-1.46)/.28,0,1)**2+.045*np.clip((1.45-y)/.6,0,1)-.080*np.clip((z+.1)/.80,0,1)
    KC=[(.700,1.585,0,.0,.03),(.665,1.640,.05,.03,.07),(.10,1.700,.5,.040,.11),(-.60,1.715,.3,.045,.12),(-1.14,1.665,.16,.045,.11),(-1.300,1.32,.14,.03,.07),(-1.312,.83,0,.0,.03)]
    for bag,near in c.two():
        C=Shell(KC,WC,.60,near,.22 if near else 9);rw=half([(0,1.17),(.33,1.17),(.31,1.42),(0,1.42)],.05 if near else 0,4,.3 if near else 9);uv=lambda S,v,C=C:np.c_[S/C.S,v/1.4]
        C.ribbon(bag,CANVAS,holes=[C.xy(rw,'r')],rg=None if near else [FGLASS],uv=uv,cols=(0,.34,.67,1,1.33,1.67,2) if near else (0,1,2));m=Polygon([(-9,0),(-9,3),(9,3),(9,1.515),(-.44,1.515),(-.56,1.42),(-.62,1.22),(-.64,.84),(-.64,0)]);C.side(bag,sbox(-9,-1,9,.84),part=CANVAS,uv=lambda z,y:np.c_[(np.asarray(z)+1.4)/2.4,np.asarray(y)/2+.0],mask=m,d=.15 if near else 9,flange=.015 if near else 0)
        if near:c.gshell=C;ribwin(c,C,rw,'r',G_SIDE,CANVAS,w=.03)
    C=c.gshell
    for z in(.10,-.55,-1.10):p=[(float(WC(np.array([z]),np.array([y]))[0])-.02,y,z) for y in((.85,1.2,1.5) if z<-.3 else (1.46,1.5))]+[(.40,1.64-.04*(z<-1),z),(0,1.675-.06*(z<-1),z)];tube(n,p,.012,TRIM,k=5,sym=True)
    tube(n,[(.585,.27,-.33),(.585,.85,-.33),(.575,1.51,-.30)],.015,TRIM,k=6,sym=True);tube(f,[(.585,.27,-.33),(.575,1.51,-.30)],.017,TRIM,k=3,sym=True);tube(n,[(-.57,1.02,-.33),(.57,1.02,-.33)],.013,TRIM,k=5);tube(n,[(.52,1.52,.52),(.585,1.515,-.36)],.013,TRIM,k=5,sym=True)
    zz=np.linspace(-.40,.60,18)
    for i in range(17):
        z0,z1=zz[i],zz[i+1];x0,x1=[float(WC(np.array([z]),np.array([1.505]))[0]) for z in(z0,z1)];n.add([(x0,1.520,z0),(x1,1.520,z1),(x0+(x1-x0)*.5+.004,1.450,(z0+z1)/2)],[(0,1,2)],LED,uv=[(.9,(i%6)/6+.02)]*3,out=(1,0,0),opt=6)
    # inside
    seat(c,0,.63,.06,.24,.30,.10,head=False);block(n,(0,.42,.06),(.23,.17,.21),TRIM,r=.02);block(f,(0,.44,.06),(.23,.18,.21),TRIM,r=0);block(n,(0,.64,-.74),(.57,.08,.24),FABRIC,r=.05);block(n,(0,.97,-1.08),(.56,.26,.06),FABRIC,r=.05,rot=RX(-.15));tube(n,[(0,.45,.86),(0,1.02,.66)],.032,TRIM,k=7)
    tube(n,[(.0,1.04,.63),(.20,1.045,.62),(.375,1.02,.53)],.014,TRIM,k=6,sym=True);block(n,(0,1.045,.64),(.13,.05,.05),TRIM,r=.02);block(n,(0,.98,.74),(.44,.025,.10),TRIM,r=.02)
    J=dict(hip=(0,.785,.02),chest=(0,1.115,-.015),neck=(0,1.295,.005),head=(0,1.455,.04),sh=(.18,1.235,-.01),el=(.31,1.03,.17),ha=(.345,1.045,.50),kn=(.175,.785,.44),an=(.165,.38,.40),to=(.175,.325,.53));person(c,J,3,(.13,.63),tash=True)
    Q=dict(hip=(.27,.80,-.78),chest=(.27,1.125,-.88),neck=(.27,1.305,-.86),head=(.27,1.465,-.82),sh=((.45,1.245,-.87),(.09,1.245,-.87)),el=((.50,1.02,-.74),(.05,1.02,-.74)),ha=((.40,.91,-.52),(.16,.91,-.52)),kn=((.38,.80,-.37),(.16,.80,-.37)),an=((.38,.40,-.28),(.17,.40,-.28)),to=((.385,.345,-.15),(.175,.345,-.15)));person(c,Q,4,(.37,.81),q=.75);person(c,shift(Q,(-.54,0,.01)),5,(.55,.21),sleeve='long',dress=True,q=.75)
    m=A(.60,1.40,.72);tube(n,[(.515,1.18,.80),(.57,1.36,.76),m],.007,TRIM,k=5,sym=True);ball(n,m+A(.0,.0,.01),(.058,.058,.022),CHROME,k=10,m=6,sym=True);v=[m+A(.052*math.cos(t),.052*math.sin(t),-.0135) for t in np.arange(10)*math.pi/5];n.add(v,[(0,i+1,i) for i in range(1,9)],CHROME,out=(0,0,-1));block(f,m,(.05,.05,.018),CHROME,r=0,sym=True)
    beads(c,.70,1.49,.17)
    for b,near in c.two():block(b,(.30,.335,-1.335),(.28,.030,.014),ACC,r=.008 if near else 0,sym=True)
    tube(n,[(-.60,.29,-1.355),(.60,.29,-1.355)],.016,CHROME,k=6);block(n,(0,.70,-1.325),(.24,.11,.010),TRIM,r=.012);under(c,.55,-1.2,-.4,.26);c.band=None;c.rmeta=[1,1];return c
