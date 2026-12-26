# animals and vehicles of the plateau, modelled for this project; all face +y here and are turned to +z for the site
exec(open('./kit.py').read());exec(open('./export.py').read());exec(open('./sculpt.py').read())
import json,sys
C=CLOTH
def paint(o,fn):
    "new mesh with colour chosen triangle by triangle"
    v,n,f,a=o.get();m=M();k=fn(v[f].mean(1),n[f].mean(1));q=np.round(k*200).astype(int)
    for u in np.unique(q,axis=0):
        w=(q==u).all(1);i,inv=np.unique(f[w],return_inverse=True);m.add(v[i],n[i],inv.reshape(-1,3),C,tuple(u/200))
    return m
def seg(s,P,k=.05):
    for (a,ra),(b,rb) in zip(P[:-1],P[1:]):s.put(s.cap(a,b,ra,rb),k)
def horse(t=2600):
    s=Sd((-.5,-1.35,-.02),(.5,1.65,2.15),.03);s.put(s.ell((0,-.52,1.12),(.27,.42,.33)),0);s.put(s.ell((0,.0,1.08),(.27,.62,.31)),.12);s.put(s.ell((0,.42,1.13),(.24,.34,.34)),.12)
    seg(s,[((0,.55,1.25),.20),((0,.82,1.55),.145),((0,1.00,1.80),.115)],.10);seg(s,[((0,1.0,1.84),.115),((0,1.20,1.74),.095),((0,1.44,1.56),.062)],.05);s.put(s.ell((0,1.10,1.74),(.075,.13,.12)),.04)
    for x in(-1,1):
        s.put(s.cap((x*.05,.985,1.93),(x*.062,.99,2.05),.030,.012),.02)
        seg(s,[((x*.15,.44,.98),.12),((x*.15,.46,.60),.062),((x*.15,.45,.52),.055),((x*.15,.45,.16),.036),((x*.15,.49,.09),.045),((x*.15,.52,.02),.058)],.03)
        seg(s,[((x*.15,-.60,1.0),.17),((x*.16,-.52,.72),.095),((x*.16,-.72,.53),.055),((x*.16,-.68,.17),.038),((x*.16,-.63,.09),.045),((x*.16,-.60,.02),.058)],.04)
    seg(s,[((0,-.92,1.22),.05),((0,-1.06,1.05),.06),((0,-1.08,.70),.055),((0,-1.05,.46),.02)],.03)
    seg(s,[((0,.50,1.47),.035),((0,.72,1.66),.045),((0,.90,1.90),.04)],.02)
    s.put(s.box((0,-.02,1.36),(.29,.33,.09),.05),.04);s.put(s.cap((0,.20,1.50),(0,.22,1.56),.05),.04);s.put(s.cap((-.12,-.27,1.48),(.12,-.27,1.48),.05),.05)
    def col(c,n):
        x,y,z=c.T;k=np.empty((len(c),3));k[:]=(.34,.17,.085);k[(z<.62)]=(.10,.06,.045);k[(y<-.93)]=(.05,.035,.03);mane=(y>.5)&(y<1.0)&(abs(x)<.055)&(z>1.45)&(n[:,2]>-.2)&(z-1.47>(y-.5)*.98);k[mane]=(.05,.035,.03);k[(y>1.33)]=(.12,.08,.06);rug=(abs(y+.02)<.36)&(z>.98)&(z<1.6);k[rug]=(.42,.05,.05);k[rug&(abs(abs(y+.02)-.29)<.04)]=(.72,.55,.22);k[rug&(z>1.40)]=(.16,.075,.035);return k
    return paint(s.mesh(C,W3,t,0.),col)
def camel_down(t=2800):
    "a camel resting with its legs folded under it, saddle rug on"
    s=Sd((-.75,-1.55,-.02),(.75,1.95,2.05),.035);s.put(s.ell((0,-.1,.62),(.42,1.05,.46)),0);s.put(s.ell((0,-.15,1.02),(.27,.48,.40)),.18);s.put(s.ell((0,.62,.62),(.33,.48,.40)),.15)
    seg(s,[((0,.88,.66),.21),((0,1.22,.62),.155),((0,1.42,.92),.12),((0,1.48,1.35),.10),((0,1.50,1.58),.10)],.09);seg(s,[((0,1.50,1.62),.115),((0,1.70,1.58),.085),((0,1.86,1.51),.06)],.05)
    for x in(-1,1):
        s.put(s.cap((x*.08,1.42,1.70),(x*.12,1.40,1.77),.028,.014),.02);seg(s,[((x*.30,.72,.50),.14),((x*.33,1.02,.16),.09),((x*.32,.62,.09),.065),((x*.32,.46,.07),.085)],.05);seg(s,[((x*.36,-.62,.55),.21),((x*.43,-.12,.20),.11),((x*.42,-.62,.09),.075),((x*.40,-.80,.07),.09)],.06)
    seg(s,[((0,-1.12,.72),.035),((0,-1.28,.40),.035),((0,-1.27,.22),.05)],.02);s.put(s.box((0,-.13,1.12),(.36,.44,.22),.16),.10);s.put(s.cap((0,.27,1.35),(0,.30,1.50),.045,.04),.03);s.put(s.cap((0,-.52,1.32),(0,-.56,1.47),.045,.04),.03)
    def col(c,n):
        x,y,z=c.T;k=np.empty((len(c),3));k[:]=(.50,.345,.205);k[(z>1.30)&(y<.6)]=(.36,.24,.14);rug=(abs(y+.13)<.50)&(z>.62);k[rug]=(.50,.055,.06);b=np.floor((y+.63)/.11).astype(int)%5;pal=np.array([(.50,.055,.06),(.10,.10,.32),(.70,.42,.08),(.50,.055,.06),(.08,.24,.16)]);k[rug]=pal[b[rug]];k[rug&(np.sin(z*46)>.55)]=(.78,.70,.55);k[(z>1.36)&rug]=(.22,.12,.06);k[(y>1.80)]=(.36,.25,.17);hal=(y>1.56)&(y<1.61);k[hal]=(.60,.07,.07);return k
    return paint(s.mesh(C,W3,t,0.),col)
def rider(t=1300,rb=(.80,.78,.72),tb=(.86,.85,.80)):
    "a man in a long shirt and head cloth, sitting; the seat is at 0"
    s=Sd((-.62,-.42,-.75),(.62,.80,1.05),.028);s.put(s.ell((0,-.02,.14),(.24,.21,.20)),0);seg(s,[((0,-.02,.15),.19),((0,.0,.48),.19)],.08);s.put(s.ell((0,.0,.53),(.235,.125,.10)),.06);s.put(s.cap((0,.01,.60),(0,.02,.70),.055),.03);s.put(s.ell((0,.03,.79),(.082,.10,.115)),.02);s.put(s.ell((0,.0,.86),(.125,.135,.085)),.02);s.put(s.cap((.03,-.10,.82),(.05,-.12,.60),.05,.03),.03)
    for x in(-1,1):seg(s,[((x*.12,.06,.08),.125),((x*.29,.40,.03),.105),((x*.33,.44,-.42),.075)],.07);s.put(s.ell((x*.33,.52,-.50),(.045,.12,.04)),.03);seg(s,[((x*.235,.0,.53),.068),((x*.28,.16,.29),.056),((x*.10,.38,.24),.045)],.03);s.put(s.ell((x*.08,.42,.24),(.04,.05,.035)),.02)
    def col(c,n):
        x,y,z=c.T;k=np.empty((len(c),3));k[:]=rb;k[(z>.72)&(z<.83)&(y>.03)]=(.30,.17,.10);k[(z>.81)|((z>.58)&(y<-.07))]=tb;k[(z<-.42)]=(.09,.07,.055);k[(y>.36)&(z>.19)&(z<.30)&(abs(x)<.16)]=(.30,.17,.10);return k
    return paint(s.mesh(C,W3,t,None),col)
def wheel(m,x,y,z,r,w=.24,hub=(.55,.55,.55)):
    fr=(np.array([x,y,z]),np.array([0,1.,0]),np.array([0,0,1.]),np.array([1.,0,0]));m.extr(circ(0,0,r,16),fr,-w/2,w/2,C,(.045,.045,.045));[m.flat(circ(0,0,r*.58,12),fr,s*(w/2+.006),LEAD,hub,flip=s<0) for s in(-1,1)]
def bus(L,W,H,body,low,wb,electric=True,rows=5):
    m=M();z0=.34;hw=W/2;P=lambda s:(np.array([s*hw,0,0.]),np.array([0,s*1.,0]),np.array([0,0,1.]),np.array([s*1.,0,0]))
    side=Polygon([(-L/2+.12,z0),(L/2-.10,z0),(L/2-.02,z0+.35),(L/2-.02,1.25),(L/2-.34,H-.28),(L/2-.60,H),(-L/2+.22,H),(-L/2+.02,H-.3),(-L/2+.02,z0+.25)])
    wa=[circ(y,.46,.56,14) for y in(L/2-wb[0],-L/2+wb[1])];top=H-.52;sill=1.12
    for s in(-1,1):
        fr=P(s);S0=side if s>0 else af.scale(side,-1,1,origin=(0,0));S0=S0.difference(shapely.union_all(wa if s>0 else [af.scale(q,-1,1,origin=(0,0)) for q in wa]));fx=1 if s>0 else -1;y0,y1=-L/2+.35,L/2-1.05;n=rows;win_=[rect(min(fx*a,fx*b),sill,max(fx*a,fx*b),top) for a,b in((y0+i*(y1-y0)/n+.05,y0+(i+1)*(y1-y0)/n-.05) for i in range(n))]
        K=[(q,.02,GLASS) for q in win_]
        if s>0:K+= [(rect(L/2-1.0,.55,L/2-.30,top),.03,GLASS)]
        lowp=S0.intersection(rect(-99,0,99,.92));m.face(S0.difference(rect(-99,0,99,.92)),fr,C,body,K);m.flat(lowp,fr,0,C,low)
        m.flat(rect(-L/2+.3,.94,L/2-.5,1.0).intersection(S0),fr,.004,C,(.62,.48,.22))
    sh=np.array(orient(side,1).exterior.coords)[:-1]
    for i in range(len(sh)):
        a,b=sh[i],sh[(i+1)%len(sh)];A=np.array([[-hw,a[0],a[1]],[hw,a[0],a[1]],[hw,b[0],b[1]],[-hw,b[0],b[1]]]);n=np.array([0,b[1]-a[1],-(b[0]-a[0])]);n/=np.linalg.norm(n);mid=(a+b)/2;k=(GLASS,W3) if n[1]>.5 and 1.2<mid[1]<H-.25 else (C,low if mid[1]<.9 else body);nn=np.cross(A[1]-A[0],A[2]-A[0]);m.add(A,n,[[0,1,2],[0,2,3]] if nn@n>0 else [[0,2,1],[0,3,2]],*k)
    fr=(np.array([0,L/2-.02,0]),np.array([-1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]));[m.flat(rect(x-.18,.72,x+.18,.90),fr,.02,PAVE,(1.6,1.6,1.6)) for x in(-hw+.34,hw-.34)];m.flat(rect(-.55,H-.62+.0,.55,H-.42),(fr[0]+np.array([0,-.26,0]),*fr[1:]),.02,C,(.03,.03,.03))
    fr=(np.array([0,-L/2+.02,0]),np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,-1.,0]));m.flat(rect(-hw+.25,1.35,hw-.25,H-.6),fr,.01,GLASS);[m.flat(rect(x-.1,.8,x+.1,1.15),fr,.012,C,(.45,.03,.03)) for x in(-hw+.2,hw-.2)]
    m.prism(Bx(-hw+.35,-L/2+1.2,hw-.35,-L/2+3.2 if electric else -L/2+2.8),H-.01,H+.2,C,(.66,.66,.65));(m.prism(Bx(-hw+.35,.4,hw-.35,2.4),H-.01,H+.2,C,(.66,.66,.65)) if electric else None)
    m.flat(Bx(-hw+.05,-L/2+.3,hw-.05,L/2-.3),UP,z0,C,(.05,.05,.05),flip=True)
    for y in(L/2-wb[0],-L/2+wb[1]):
        for x in(-1,1):wheel(m,x*(hw-.14),y,.46,.46)
    for x in(-1,1):m.box(x*(hw+.12),L/2-.35,1.75,.10,.16,.42,0,C,(.05,.05,.05))
    return m
from shapely.geometry.polygon import orient
def cart():
    m=M();m.prism(Bx(-.6,-1.55,.6,1.5),.26,.42,C,(.05,.05,.05),bottom=True);m.extr(Polygon([(1.0,.42),(1.62,.42),(1.62,.72),(1.05,.98)]),(np.array([-.6,0,0]),np.array([0,1.,0]),np.array([0,0,1.]),np.array([1.,0,0])),0,1.2,C,(.80,.79,.74))
    for y in(.25,-.55,-1.25):m.prism(Bx(-.55,y-.24,.55,y+.24),.42,.74,C,(.38,.28,.18));m.prism(Bx(-.55,y-.30,.55,y-.20),.74,1.16,C,(.42,.32,.21))
    m.prism(Bx(-.66,-1.6,.66,1.25),1.93,2.0,C,(.82,.81,.77),bottom=True)
    for x in(-.6,.6):
        for y in(-1.5,-.1,1.02):m.box(x,y,.4,.045,.045,1.54,0,C,(.08,.08,.08))
        for y in(-1.05,1.12):wheel(m,x*.92,y,.24,.24,.18)
    m.box(-.25,.86,.75,.30,.05,.30,0,C,(.05,.05,.05));return m
def carriage():
    "the open two-wheeler with a folding hood that waits for visitors, its horse in the shafts"
    m=M();red=(.36,.045,.04);bl=(.05,.045,.045)
    def wh(x,y,r):
        fr=(np.array([x,y,r]),np.array([0,1.,0]),np.array([0,0,1.]),np.array([1.,0,0]));m.extr(circ(0,0,r,20).difference(circ(0,0,r-.055,20)),fr,-.025,.025,C,bl);m.extr(circ(0,0,.09,8),fr,-.07,.07,C,(.55,.42,.16))
        for i in range(10):
            a=i*math.pi/5;d=np.array([math.cos(a),math.sin(a)]);e=np.array([-d[1],d[0]])*.016;m.extr(Polygon([d*.08-e,d*(r-.05)-e,d*(r-.05)+e,d*.08+e]),fr,-.014,.014,C,(.62,.10,.08))
    for x in(-.72,.72):wh(x,-.55,.62);wh(x*.8,.75,.40)
    sd=(np.array([-.52,0,0]),np.array([0,1.,0]),np.array([0,0,1.]),np.array([1.,0,0]));m.extr(Polygon([(-1.05,.72),(.0,.62),(.05,.50),(.55,.50),(.62,.95),(.56,.97),(.48,.60),(.10,.60),(.06,1.0),(-.45,1.02),(-.95,1.12),(-1.15,1.45),(-1.22,1.42)]).buffer(0),sd,0,1.04,C,red)
    m.prism(Bx(-.48,-.95,.48,-.40),1.0,1.10,C,(.25,.06,.05));m.box(0,.75,.55,.9,.4,.55,0,C,red);m.box(0,.75,1.1,.9,.42,.08,0,C,(.10,.05,.04))
    th=np.linspace(.15,2.05,9);o=[(-.75-.0+.95*math.cos(t+.35)*-1*-1*0-.95*math.sin(t-.55)*1.0+.25,1.25+.95*math.cos(t-.55)) for t in th];m.extr(Polygon(o+[(a*.97-.02,b*.97) for a,b in o[::-1]]).buffer(0),sd,-.05,1.09,C,bl)
    for x in(-.42,.42):
        a,b=np.array([x,.9,.62]),np.array([x,3.05,.98]);
        for p,q in((np.array([.02,0,0]),np.array([0,0,.022])),):
            for s0,s1 in((p,q),(q,-p),(-p,-q),(-q,p)):nn=s0+s1;m.add([a+s0,a+s1,b+s1,b+s0],nn/np.linalg.norm(nn),[[0,1,2],[0,2,3]],C,(.16,.08,.04));m.add([a+s0,a+s1,b+s1,b+s0],nn/np.linalg.norm(nn),[[0,2,1],[0,3,2]],C,(.16,.08,.04))
    m.join(horse(2200),None,(0,2.75,0));return m
T180=np.array([[-1.,0,0],[0,-1.,0],[0,0,1.]])
def turned(o):m=M();m.join(o,T180);return m
P=dict(horse=horse(),camel=camel_down(),rider=rider(),bus=bus(8.6,2.3,3.0,(.80,.80,.77),(.68,.58,.42),(1.7,2.0)),coach=bus(12.0,2.55,3.55,(.80,.80,.79),(.72,.72,.71),(2.5,3.1),False,7),cart=cart(),carriage=carriage())
out={k:pack(turned(o),(0,0),0,mx=0,R=1.6) for k,o in P.items()};json.dump(out,open('./work/c_pyramids/site/plateau_props.json','w'),separators=(',',':'));print({k:(q['nt'],len(q['d'])//1000) for k,q in out.items()})
