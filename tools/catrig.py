# Poses and movements of the cat. Feet are placed first and the joints solved to reach them, so planted paws never slide.
import numpy as np
from catshape import NAME,PAR,REST,IX,TAIL
NB=len(NAME);OFF=np.array([REST[i]-(REST[PAR[i]] if PAR[i]>=0 else 0) for i in range(NB)])
RX=lambda d:(lambda a:np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]))(np.radians(d))   # + tips the nose down
RY=lambda d:(lambda a:np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]))(np.radians(d))   # + turns to the cat's left
RZ=lambda d:(lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]))(np.radians(d))   # + leans to the right side (left side up)
def E(p=0,y=0,r=0):return RY(y)@RX(p)@RZ(r)
nrm=lambda v:v/np.linalg.norm(v)
def fr(d,n):d=nrm(d);n=nrm(n-d*(n@d));return np.stack([d,n,np.cross(d,n)],1)
class Pose:
    def __init__(s):
        s.W=[None]*NB;s.L=[np.eye(3) for _ in range(NB)];s.t={0:REST[0].copy()};s.tr=np.zeros((3,3))  # extra slides: pelvis, left and right shoulder blade
    def pos(s,i):
        p=PAR[i]
        return s.t[i]
    def loc(s,n,R):s.L[IX[n]]=R
    def fk(s,upto=None):
        for i in range(NB):
            p=PAR[i]
            if p<0:s.W[i]=s.L[i];s.t[i]=REST[0]+s.tr[0]
            else:
                o=OFF[i].copy()
                if NAME[i]=='scapL':o=o+s.tr[1]
                if NAME[i]=='scapR':o=o+s.tr[2]
                s.W[i]=s.W[p]@s.L[i];s.t[i]=s.t[p]+s.W[p]@o
    def world(s,n,R):i=IX[n];s.L[i]=s.W[PAR[i]].T@R;s.W[i]=R
    def limb(s,a,b,c,d,toe,Rm,Rt,pole,side):
        # a upper, b lower, c foot bone, d toes: toe joint at `toe`, foot bone turned by Rm, toes by Rt
        a,b,c,d=[IX[k+side] for k in(a,b,c,d)];s.fk();C=np.array(toe,float)-Rm@OFF[d];A=s.t[a];la,lb=np.linalg.norm(OFF[b]),np.linalg.norm(OFF[c]);D=C-A;L=np.linalg.norm(D);miss=max(0,L-(la+lb)*.997)
        if miss:D=D/L*(la+lb)*.997;L=(la+lb)*.997
        if L<abs(la-lb)*1.02:D=nrm(D)*abs(la-lb)*1.02;L=abs(la-lb)*1.02
        x=(la*la-lb*lb+L*L)/(2*L);h=np.sqrt(max(0,la*la-x*x));u=D/L;p=np.array(pole,float);p=nrm(p-u*(p@u));K=A+u*x+p*h
        n0=np.cross(OFF[b],OFF[c]);n1=np.cross(K-A,A+D-K)
        if np.linalg.norm(n1)<1e-7:n1=n0
        # keep the hinge axis on the same side as at rest
        Ra=fr(K-A,n1)@fr(OFF[b],n0).T;Rb=fr(A+D-K,n1)@fr(OFF[c],n0).T
        s.world(NAME[a],Ra);s.world(NAME[b],Rb);s.world(NAME[c],Rm);s.world(NAME[d],Rt);s.fk();return miss
    def out(s):
        s.fk();return np.array([q_of(R) for R in s.L]),s.tr.copy()
def q_of(m):
    t=np.trace(m)
    if t>0:r=np.sqrt(1+t)*2;q=[(m[2,1]-m[1,2])/r,(m[0,2]-m[2,0])/r,(m[1,0]-m[0,1])/r,r/4]
    else:
        i=int(np.argmax(np.diag(m)));j,k=(i+1)%3,(i+2)%3;r=np.sqrt(1+m[i,i]-m[j,j]-m[k,k])*2;q=[0]*4;q[i]=r/4;q[3]=(m[k,j]-m[j,k])/r;q[j]=(m[j,i]+m[i,j])/r;q[k]=(m[k,i]+m[i,k])/r
    q=np.array(q);return q/np.linalg.norm(q)
SG={'L':1,'R':-1}
def fore(P,sd,x,y,z,lean=25.5,toe=0,yaw=0,pole=(0,.12,-1),out=0):
    # lean: how far the foot bone tips back from upright (rest 25.5)
    s=SG[sd];return P.limb('hum','rad','mc','toe',(x*s,y,z),RY(yaw*s)@RX(25.5-lean),RY(yaw*s)@RX(toe),(pole[0]*s+out*s,pole[1],pole[2]),sd)
def hind(P,sd,x,y,z,lean=17.6,toe=0,yaw=0,pole=(.18,.25,1)):
    s=SG[sd];return P.limb('fem','tib','mt','toh',(x*s,y,z),RY(yaw*s)@RX(17.6-lean),RY(yaw*s)@RX(toe),(pole[0]*s,pole[1],pole[2]),sd)
def scap(P,sd,pitch,up=0,fwd=0):P.loc('scap'+sd,RX(pitch));P.tr[1 if sd=='L' else 2]=(0,up,fwd)
def tail(P,pitch,yaw=None):
    for i in range(7):P.loc(f'tail{i+1}',E(pitch[i],0 if yaw is None else yaw[i]))
def headto(P,p=0,y=0,r=0,share=(.35,.35)):
    # head's direction in the world; the neck shares the turn
    P.fk();Wc=P.W[IX['chest']];from scipy.spatial.transform import Rotation as Q
    T=E(p,y,r);D=Q.from_matrix(Wc.T@T).as_rotvec();a=Q.from_rotvec(D*share[0]).as_matrix();b=Q.from_rotvec(D*share[1]).as_matrix();P.loc('neck1',a);P.loc('neck2',b);P.fk();P.world('head',T)
def ears(P,l=(0,0),r=None):
    r=l if r is None else r;P.loc('earL',E(l[0],l[1]));P.loc('earR',E(r[0],-r[1]))
def ease(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def keys(t,*k):
    # smooth curve through (time,value) keys, looping over 0..1
    from scipy.interpolate import CubicSpline as CS
    k=sorted(k);a=np.array([q[0] for q in k]);v=np.array([q[1] for q in k],float);a2=np.r_[a-1,a,a+1];v2=np.r_[v,v,v]
    from scipy.interpolate import PchipInterpolator as PC;return float(PC(a2,v2)(t%1))
SI=lambda t,p=0:np.sin(2*np.pi*(t+p))
def gait(t,L,duty,ph,lift,z0,rng_scale=1.):
    # returns z offset, height, stance?, progress for a foot whose touchdown is at phase ph
    u=(t-ph)%1;R=L*duty
    if u<duty:return z0+R/2-L*u,0.,True,u/duty
    s=(u-duty)/(1-duty);# swing: leaves and lands at ground speed, so it joins the planted part without a jerk
    z1=-R/2;z2=R/2;m=-L*(1-duty);h=(2*s**3-3*s**2+1)*z1+(s**3-2*s**2+s)*m*.55+(-2*s**3+3*s**2)*z2+(s**3-s**2)*m*.35
    return z0+h,lift*np.sin(np.pi*s**.80)**1.25,False,s
def step(kind,t):
    P=Pose()
    if kind=='walk':L,du,ph,lf,lh=.46,.64,{'hL':0,'fL':.21,'hR':.5,'fR':.71},.030,.022;zf,zh=.120,-.160;low=.006;bob,sw=.0026,1.
    else:L,du,ph,lf,lh=.70,.42,{'hL':0,'fR':.02,'hR':.5,'fL':.52},.040,.038;zf,zh=.122,-.160;low=.013;bob,sw=.0065,.55
    P.tr[0]=(.004*sw*SI(t,.08),-low+bob*SI(2*t,.05 if kind=='walk' else .30),0)
    P.loc('pelvis',E(1.0+1.2*SI(2*t,.3),5.0*sw*SI(t,.18),2.6*sw*SI(t,-.02)));P.loc('spine1',E(.6*SI(2*t,.1),-2.6*sw*SI(t,.15),-1.0*sw*SI(t)));P.loc('spine2',E(-1.5,-3.2*sw*SI(t,.12),-.9*sw*SI(t)));P.loc('chest',E(.5-1.2*SI(2*t,.3),-2.4*sw*SI(t,.08),-1.6*sw*SI(t,.3)))
    pre={}
    for sd in'LR':
        z,y,st,u=gait(t,L,du,ph['f'+sd],lf,zf);k=(z-zf)/(L*du/2);pre[sd]=(z,y,st,u);scap(P,sd,-13*k-(0 if st else 5*np.sin(np.pi*u)),(.0065 if kind=='walk' else .004)*(np.sin(np.pi*u) if st else -.8*np.sin(np.pi*u)),.012*k)
    miss=0
    for sd in'LR':
        z,y,st,u=pre[sd];T=ph['f'+sd];d=du
        lean=keys(t-T,(0,42),(.10*d,30),(.5*d,20),(.85*d,-6),(d,-30),(d+.30*(1-d),-78),(d+.62*(1-d),-30),(d+.88*(1-d),38));toe=0 if st else keys(u*.999,(0,16),(.3,70),(.62,30),(.86,-12),(.98,0))
        if st:toe=22*ease((u-.90)/.10)*0
        else:toe*=ease(u/.12)*ease((1-u)/.10)
        miss=max(miss,fore(P,sd,.024+.004*(not st)*np.sin(np.pi*u),.0125+y,z,lean,toe))
        z,y,st,u=gait(t,L,du,ph['h'+sd],lh,zh);T=ph['h'+sd]
        lean=keys(t-T,(0,40),(.15*d,33),(.5*d,24),(.85*d,4),(d,-12),(d+.30*(1-d),44),(d+.60*(1-d),52),(d+.9*(1-d),42));toe=0 if st else keys(u*.999,(0,10),(.3,55),(.65,20),(.9,-8),(.98,0))*ease(u/.12)*ease((1-u)/.10)
        miss=max(miss,hind(P,sd,.024,.0125+y,z,lean,toe))
    if kind=='walk':headto(P,7+1.6*SI(2*t,.2),1.2*SI(t,.1));tail(P,[10+2*SI(2*t),6,-4,-10,-16,-20,-18],[5*SI(t,.1),5*SI(t,0),5*SI(t,-.1),5*SI(t,-.2),5*SI(t,-.3),5*SI(t,-.4),5*SI(t,-.5)])
    else:headto(P,6+1.2*SI(2*t,.45),0);tail(P,[34+3*SI(2*t),10,2,-8,-12,-16,-14],[4*SI(t,-.1*i) for i in range(7)])
    ears(P,(0,0) if kind=='walk' else (4,-14));return P,miss
def stand(t):
    P=Pose();P.tr[0]=(.003*SI(t),-.0012+.0006*SI(3*t),0);P.loc('pelvis',E(0,1.2*SI(t),0));P.loc('chest',E(-.35*SI(3*t),-1.2*SI(t),0));P.fk();m=0
    for sd in'LR':scap(P,sd,0,.0008*SI(3*t));
    for sd in'LR':m=max(m,fore(P,sd,.029,.0125,.109),hind(P,sd,.031,.0125,-.164))
    headto(P,2,0);tail(P,[2,2,-2,-6,-10,-14,-16],[7*SI(t,-.09*i) for i in range(7)]);return P,m
def sitbase(P,b=0,lean=0):
    # rump on the ground, back in a long curve, front legs upright
    p=[-70,18,20,14];P.loc('pelvis',E(p[0]));P.loc('spine1',E(p[1]));P.loc('spine2',E(p[2]+b*.5));P.loc('chest',E(p[3]-b,0,lean));P.tr[0]=np.array((0,.0640,-.070))-REST[0]
    for sd in'LR':scap(P,sd,-2,-.012+.0006*b,-.008)
def sithind(P):
    m=0
    for sd in'LR':m=max(m,hind(P,sd,.042,.0125,.026,86,0,9,(.24,1,.35)))
    return m
WRAP=[(-8,-24),(-12,-30),(-2,-26),(2,-24),(1,-22),(0,-20),(-2,-16)]
def flat_tail(P,yaws,y0=.0085):
    # lay the tail along the ground, turning by the given amounts
    P.fk();yaw=180.;R0=None
    dirs=[];a=0
    for i in range(7):
        a+=yaws[i];dirs.append(a)
    for i in range(7):
        n=f'tail{i+1}';j=IX[n];P.fk();h=P.t[j][1];nx=TAIL[i+1] if i<7 else None;d0=np.array(TAIL[i+1])-np.array(TAIL[i]);l=np.linalg.norm(d0);tgt=[.0135,.0105,.0095,.009,.0085,.008,.007][i];dy=np.clip(tgt-h,-l*.92,l*.5);r=np.sqrt(l*l-dy*dy);d=np.array([np.sin(np.radians(dirs[i]))*r,dy,-np.cos(np.radians(dirs[i]))*r])
        up=np.array([1.,0,0]);P.world(n,fr(d,np.cross([0,1.,0],d))@fr(d0,np.cross([0,1.,0],d0)).T)
    P.fk()
def sit(t,look=0):
    P=Pose();b=.7*SI(3*t);sitbase(P,b);m=0
    for sd in'LR':m=max(m,fore(P,sd,.022,.0125,.118,24,0,4))
    m=max(m,sithind(P));headto(P,3-.3*b,0);tw=4*SI(t)+9*max(0,SI(2*t,.2))**3;flat_tail(P,[36,34,32,28,24,18+tw*.6,12+tw*1.6]);return P,m
def low(P,b,py=.063,ch=.0):
    # belly on the ground
    P.loc('pelvis',E(-20));P.loc('spine1',E(5));P.loc('spine2',E(9+b*.3));P.loc('chest',E(8-b*.6+ch));P.tr[0]=np.array((0,py+.0008*b,-.130))-REST[0]
def lowhind(P):
    m=0
    for sd in'LR':m=max(m,hind(P,sd,.044,.0125,-.076,87,0,12,(.20,.10,1)))
    return m
def loaf(t):
    P=Pose();b=SI(3*t);low(P,b);m=0
    for sd in'LR':scap(P,sd,-8,-.004,-.010)
    for sd in'LR':m=max(m,fore(P,sd,.024,.0190,.124,-90,150,-14,(.12,.0,-1)))
    m=max(m,lowhind(P));headto(P,5-.4*b,0);flat_tail(P,[44,40,34,28,20,14,12+5*SI(t)]);return P,m
def lie(t):
    # resting like a sphinx, front legs stretched out
    P=Pose();b=SI(3*t);low(P,b,.063,-3);m=0
    for sd in'LR':scap(P,sd,-10,-.002,-.002)
    m=max(m,fore(P,'L',.030,.0125,.212,80,0,2,(.2,.0,-1)),fore(P,'R',.026,.0125,.197,80,0,-6,(.2,.0,-1)));m=max(m,lowhind(P));headto(P,2-.4*b,0);flat_tail(P,[30,22,8,-4,-14,-20+8*SI(t),-22+14*SI(t,-.1)]);return P,m
def groom(t):
    # lick the paw five times, then wipe it over the ear and cheek twice
    P=Pose();sitbase(P,.4*SI(3*t),-3);w=ease((t-.50)/.07)*(1-ease((t-.93)/.07));li=1-w;k=SI(t*12)*(1 if t<.5 else 0)*ease(t/.04)*ease((.5-t)/.04);wp=SI((t-.57)/.36*2.,-.25)*.5+.5;wp*=w
    P.loc('spine2',E(14,3,0));P.loc('chest',E(15,6,-4));m=fore(P,'L',.018,.0125,.114,24,0,2);m=max(m,sithind(P))
    headto(P,(34+7*k)*li+(20+20*wp)*w,-8*li+(-6+10*wp)*w,(-10)*li+(26-10*wp)*w,(.42,.38));P.fk();H=P.W[IX['head']];hp=P.t[IX['head']]
    a=hp+H@np.array([-.004,-.026+.006*k,.098]);bb=hp+H@np.array([-.040,.030-.044*wp,.030+.030*wp]);T=a*li+bb*w;s=-1
    Rm=H@RX(-104)@RZ(-8) if li>.5 else H@RX(-104)@RZ(-8);R1=RY(-6)@RX(-150);R2=RY(28)@RX(-128)@RZ(24);from scipy.spatial.transform import Rotation as Q,Slerp;Rm=Slerp([0,1],Q.from_matrix([R1,R2]))(w).as_matrix()
    m=max(m,P.limb('hum','rad','mc','toe',T,Rm,Rm@RX(-14),(-.5,-.5,-.6),'R'));ears(P,(0,0),(8*w,-30*w*wp));flat_tail(P,[36,34,32,28,24,18,12+6*SI(t*2)]);return P,m
def stretch(t):
    # front legs forward, chest down, rump up; then back to standing
    P=Pose();k=ease(t/.30)*(1-ease((t-.72)/.26));q=.5+.5*SI(t*3);P.tr[0]=(0,-.004*k,-.030*k);P.loc('pelvis',E(15*k));P.loc('spine1',E(5*k));P.loc('spine2',E(-3*k));P.loc('chest',E(4*k));P.fk();m=0
    for sd in'LR':scap(P,sd,-34*k,.010*k,.004*k)
    a=ease(t/.22)*(1-ease((t-.80)/.20))
    for i,sd in enumerate('LR'):
        # each front paw steps out in turn, and back again
        g=ease((t-.02-.10*i)/.12)*(1-ease((t-.76-.10*i)/.12));up=np.sin(np.pi*g)*.018;m=max(m,fore(P,sd,.029,.0125+up,.109+.086*g,25.5+52*g,0,0,(.25,.1,-1)))
    for sd in'LR':m=max(m,hind(P,sd,.031,.0125,-.164,17.6-10*k))
    headto(P,2-14*k,0,0);tail(P,[2+38*k,2+26*k,-2+14*k,-6,-10-10*k,-14-16*k,-16-16*k]);ears(P,(6*k,-24*k));return P,m
def pet(t):
    # leaning into a hand: back rises, head pushes up and tilts, tail straight up
    P=Pose();a=SI(t);P.tr[0]=(.012*a,.008+.004*SI(2*t),.004*SI(t,.25));P.loc('pelvis',E(9,2*a,-3*a));P.loc('spine1',E(5,3*a,0));P.loc('spine2',E(-6,3*a,1));P.loc('chest',E(-9,2*a,2*a));P.fk();m=0
    for sd in'LR':scap(P,sd,2,.002)
    for sd in'LR':m=max(m,fore(P,sd,.029,.0125,.109),hind(P,sd,.031,.0125,-.164,17.6-4))
    headto(P,-16+7*SI(2*t,.1),12*a,17*SI(t,.12));tail(P,[62,34,16,6,-4,-14-8*SI(2*t),-30-16*SI(2*t,-.1)],[5*SI(t,-.05*i) for i in range(7)]);ears(P,(4,-10));return P,m
CL=[('walk',32,46.4,lambda t:step('walk',t),1),('trot',24,63,lambda t:step('trot',t),1),('stand',48,8,stand,1),('sit',48,8,sit,1),('loaf',36,6,loaf,1),('lie',36,6,lie,1),('groom',96,20,groom,1),('stretch',64,18,stretch,0),('pet',40,16,pet,1)]
def bake():
    out=[];i=0
    for n,F,fps,fn,lp in CL:
        Q=[];T=[];mm=0
        for f in range(F):
            P,m=fn(f/F if lp else f/(F-1));q,t=P.out();Q.append(q);T.append(t);mm=max(mm,m)
        Q=np.array(Q);T=np.array(T)
        for f in range(1,F):
            s=np.sign((Q[f]*Q[f-1]).sum(-1));s[s==0]=1;Q[f]*=s[:,None]
        out.append((n,F,fps,lp,Q,T));print(n,F,'reach short by mm',round(mm*1000,1))
    return out
def fkq(q,t):
    # q (NB,4), t (3,3) -> world rotations and positions
    x,y,z,w=q.T;M=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(-1,3,3);W=np.zeros((NB,3,3));P=np.zeros((NB,3))
    for i in range(NB):
        p=PAR[i]
        if p<0:W[i]=M[i];P[i]=REST[0]+t[0]
        else:
            o=OFF[i]+(t[1] if NAME[i]=='scapL' else t[2] if NAME[i]=='scapR' else 0);W[i]=W[p]@M[i];P[i]=P[p]+W[p]@o
    return W,P
if __name__=='__main__':
    import pickle;C=bake();pickle.dump(C,open('./work/catwork/clips.pkl','wb'))
