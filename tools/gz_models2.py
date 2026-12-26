# clubs, stands, halls, hotels
PLAN=pickle.load(open(HERE+'/work/plan.pkl','rb'));SPU=PLAN['SP'];shapely.prepare(SPU);KILL=[];TAKEN=[];DONE=[]
_b=[]
for i,r in enumerate(BLD):
    q=Polygon(np.array(r[4][0]).reshape(-1,2)/10).buffer(0)
    if PLAN['AREA'].contains(q.centroid):_b.append((i,max(polys(q),key=lambda t:t.area) if polys(q) else q,r[0]/10,r[2]))
RES=Polygon([(-1535,905),(-1535,700),(-1500,600),(-1478,560),(-1452,478),(-1390,478),(-1380,905)]);NORTH=780
def at(x,y,r=14.):
    c=[t for t in _b if t[1].contains(shapely.Point(x,y))]
    if c:return min(c,key=lambda t:t[1].area)
    b=min(_b,key=lambda t:math.hypot(t[1].centroid.x-x,t[1].centroid.y-y));return b if math.hypot(b[1].centroid.x-x,b[1].centroid.y-y)<r else None
def generic(m,so,reg,lo,named=(),tall={}):
    """every other mapped building of the area: clubhouses, offices, kiosks, shade roofs"""
    names=[at(*n)[0] for n in named if at(*n)]
    for i,p,h,nm in _b:
        c=p.centroid
        if not reg.contains(c) or i in names or RES.contains(c) or c.y>NORTH or i in DONEB:continue
        if SPU.intersection(p).area>.33*p.area or PLAN['LAKE'].contains(c):continue
        h=tall.get(i,min(h,11.5));s=(i*73)%97;a=p.area;south=c.y<-880
        col=[WHT,CR,BEI,OCH,WARM,(1.22,1.24,1.18)][s%6]
        if a<70:
            h=min(h,3.4);g=orient_(p.minimum_rotated_rectangle);tc=(.10,.42,.44) if south and s%2 else (.62,.24,.20) if s%5==0 else (.46,.44,.40);m.prism(g,0,h-.2,PLAS+Q,col,top=False);m.prism(g.buffer(.45,join_style='mitre'),h-.2,h,PAINT+Q,tc,bottom=True);so.append((g,h))
            if not lo:
                for e in edges(g):
                    fr,L=fr_edge(*e,0.)
                    if L>2.2:m.flat(rect(.5,.95,L-.5,h-.7),fr,.02,CURT+Q)
        elif h<3.2 and a>150:shed(m,so,p,3.1,lo,[(.74,.72,.66),(.55,.62,.55),(.70,.60,.48)][s%3])
        else:pav(m,so,p,max(3.6,h),lo,col=col,seed=s,style=['win','win','strip','glass','arc'][s%5] if h<8 else ['win','strip'][s%2],bay=3.5+.25*(s%4),fw=True)
def terrace(m,so,F,L,rows,run=.85,rise=.46,seat=(.45,.10,.08),z0=.9,lo=False,blocks=4,back=1.2):
    """open concrete stand: rows of seats rising away from the pitch. F: front line runs along +u from 0 to L, +v goes up and back"""
    H=z0+rows*rise;D=rows*run;P=[(0,0),(0,z0)]
    if lo:P+=[(D,H)]
    else:
        for i in range(rows):P+=[(i*run,z0+(i+1)*rise),((i+1)*run,z0+(i+1)*rise)]
    P+=[(D,H+back),(D+.3,H+back),(D+.3,0)];pr=Polygon(P).buffer(0);o=lambda u:np.array([*F(u,0),0.]);U=np.array([*F.u,0]);V=np.array([*F.v,0]);Z=np.array([0,0,1.])
    m.flat(pr,(o(L),V,Z,U),0,CONC+Q,(1.1,1.08,1.02));m.flat(pr,(o(0),V,Z,U),0,CONC+Q,(1.1,1.08,1.02),flip=True)
    c=np.array(orient_(pr).exterior.coords)
    for a,b in zip(c[:-1],c[1:]):
        e=b-a;l=np.hypot(*e)
        if l<1e-6 or a[1]<1e-6 and b[1]<1e-6:continue
        nn=(V*e[1]-Z*e[0])/l;q=[o(0)+V*a[0]+Z*a[1],o(L)+V*a[0]+Z*a[1],o(L)+V*b[0]+Z*b[1],o(0)+V*b[0]+Z*b[1]];m.add(q,nn,[[0,1,2],[0,2,3]],CONC+Q,(1.1,1.08,1.02))
        if np.cross(q[1]-q[0],q[2]-q[0])@nn<0:m.F[-1]=m.F[-1][:,::-1]
    for k in range(blocks):
        u0,u1=k*L/blocks+.7,(k+1)*L/blocks-.7
        if lo:
            nn=(Z*D-V*(H-z0))/math.hypot(D,H-z0);q=[o(u0)+V*.2+Z*(z0+.3),o(u1)+V*.2+Z*(z0+.3),o(u1)+V*D+Z*(H+.2),o(u0)+V*D+Z*(H+.2)];m.add(q,nn,[[0,1,2],[0,2,3]],SEAT+Q,seat)
            if np.cross(q[1]-q[0],q[2]-q[0])@nn<0:m.F[-1]=m.F[-1][:,::-1]
        else:
            for i in range(rows):
                y=z0+(i+1)*rise;p=F.poly(Bx(u0,(i+.42)*run,u1,(i+.86)*run));m.prism(p,y+.05,y+.34,SEAT+Q,seat,bottom=False);m.prism(F.poly(Bx(u0,(i+.82)*run,u1,(i+.90)*run)),y+.3,y+.66,SEAT+Q,seat)
    so.append((F.poly(Bx(0,-.1,L,D+.4)),H))
DONEB=set()
def hold(*pts):
    r=[]
    for x,y in pts:
        b=at(x,y)
        if b:DONEB.add(b[0]);r.append(b)
        else:print('nothing at',x,y)
    return r
def ahly(lo=False):
    m=M();so=[]
    a,b=np.array((-1615.7,-439.2)),np.array((-1663.7,-385.7));L=float(np.hypot(*(b-a)));F=Fr(a,b-a)  # front line, the pitch lies to the south-west
    if F.inv((-1688,-442))[1]>0:F=Fr(b,a-b)
    terrace(m,so,F,L,16,lo=lo,blocks=5,seat=(.40,.085,.07));
    # press box and glass cabins on top of the stand
    m.prism(F.poly(Bx(L*.30,14.,L*.70,18.6)),0,11.4,PLAS+Q,WHT,tmat=CONC+Q);so.append((F.poly(Bx(L*.30,14.,L*.70,18.6)),11.));
    fr,LL=fr_edge(F(L*.30,13.98),F(L*.70,13.98),0.);m.flat(rect(.5,8.7,LL-.5,10.7),fr,.03,CURT+Q)
    hold((-1627,-403),(-1658,-362),(-1658,-350))
    for x,y,h,w in((-1749,-530,14.,(.62,.60,.55)),(-1708,-553,12.5,(.60,.59,.56)),(-1379,-413,10.5,(.66,.62,.54)),(-1594,-446,8.,(.68,.66,.60)),(-1686,-335,8.2,(.66,.62,.55))):
        for i,p,_,_ in hold((x,y)):hall(m,so,p if x!=-1686 else p.minimum_rotated_rectangle.buffer(-3),h,lo,wall=w,rise=2.8 if p.area>1500 else 1.6)
    # the pool terrace building with its curved roof garden, the clubhouse
    for i,p,_,_ in hold((-1811,-447)):pav(m,so,p,5.2,lo,col=WHT,style='glass',seed=3)
    for i,p,_,_ in hold((-1850,-500)):pav(m,so,p,8.4,lo,col=BEI,style='arc',seed=5)
    for i,p,_,_ in hold((-1915,-491)):pav(m,so,p,8.,lo,col=CR,style='strip',seed=6)
    # teachers' hospital, the hotel beside the tower
    for i,p,_,_ in hold((-1562,-488)):pav(m,so,p,14.2,lo,col=(1.3,1.36,1.5),style='win',bay=3.1,seed=11,ww=.6)
    HC=(1.42,1.30,.98);p0=hold((-1399,-457))[0][1];tw=hold((-1374,-489))[0][1];p1=orient_(p0.difference(tw.buffer(.2)));
    for q in polys(p1):
        if q.area>60:pav(m,so,q,7.4,lo,col=HC,style='glass',seed=2,bay=4.)
    fr,hl,hw=rot_rect(tw);t=orient_(tw.minimum_rotated_rectangle);H=41.
    for a,b in edges(t):
        f,L2=fr_edge(a,b,0.);K=[]
        if L2>hw*2+4:
            n=int(L2/3.5);s=L2/n
            for k in range(10):
                for j in range(n):K.append((rect((j+.5)*s-1.15,8.6+k*3.1,(j+.5)*s+1.15,10.2+k*3.1),.35,GLASS+Q))
        else:K=[(rect(L2/2-.7,8.6+k*3.1,L2/2+.7,10.2+k*3.1),.3,GLASS+Q) for k in range(10)]
        if lo:
            m.flat(rect(0,0,L2,H),f,0,PLAS+Q,HC)
            if len(K)>10:[m.flat(rect(1.,8.6+k*3.1,L2-1.,10.2+k*3.1),f,.05,GLASS+Q) for k in range(10)]
        else:
            m.face(rect(0,0,L2,H),f,PLAS+Q,HC,K)
            for y in(7.6,39.6):m.extr(rect(-.1,y,L2+.1,y+.5),f,0,.25,PLAS+Q,HC,back=False)
    m.flat(t,UP,H-.6,CONC+Q,(.9,.85,.78));m.prism(fr.poly(Bx(-hl*.5,-hw*.6,hl*.1,hw*.6)),H-.7,H+3.2,PLAS+Q,HC);so.append((t,H))
    tall={at(-1448,-389)[0]:8.4,at(-1566,-337)[0]:13.6,at(-1678,-308)[0]:12.}
    reg=Polygon([(-2000,-262),(-1660,-262),(-1655,-262),(-1652,-355),(-1575,-385),(-1575,-262),(-1370,-262),(-1345,-380),(-1345,-540),(-1440,-556),(-1520,-540),(-1600,-560),(-1660,-590),(-1960,-520)])
    twr=[at(*q)[0] for q in((-1609,-346),(-1637,-333),(-1610,-370),(-1586,-316),(-1583,-281),(-1624,-276),(-1591,-331),(-1596,-287),(-1593,-295),(-1605,-275)) if at(*q)];DONEB.update(twr);DONEB.discard(-1)
    generic(m,so,reg,lo,tall=tall);return m,so,(-1690.,-430.),0.
def pclub(lo=False):
    """the officers' and youth clubs north of Al-Borg street, with the round-court hotel"""
    m=M();so=[];reg=Polygon([(-2010,-262),(-1372,-262),(-1372,-15),(-2010,-15)]);tall={}
    for q,h in(((-1740,-136),13.),((-1803,-218),12.),((-1648,-191),11.8),((-1926,-258),11.),((-1913,-225),9.)):
        if at(*q):tall[at(*q)[0]]=h
    # the riverside mosque by the bridge: crenellated stone hall, arcaded porch, slender minaret
    p=orient_(at(-1316,-63)[1].simplify(.5));DONEB.add(at(-1316,-63)[0]);sc=(1.18,1.0,.80);fr,hl,hw=rot_rect(p);hall_=fr.poly(Bx(-hl,-hw,hl*.35,hw));por=fr.poly(Bx(hl*.35+.05,-hw*.85,hl,hw*.85))
    for a,b in edges(hall_):
        f,L=fr_edge(a,b,0.);n=max(1,int(L/3.4));m.face(rect(0,0,L,7.6),f,STONE,sc,[] if lo else [(arch((j+.5)*L/n,1.3,2.2,3.2,'pointed',6),.35,GLASS) for j in range(n)])
        if not lo:merlons(m,[(a,b)],7.6,'step',.8,.8,.3,STONE,sc);cornice(m,[(a,b)],6.9,mat=STONE,col=sc)
    m.flat(hall_,UP,7.4,CONC,(.9,.85,.78));so.append((hall_,7.6))
    for a,b in edges(por):arcade(m,a,b,0,5.4,3.6,pier=.8,kind='pointed',th=.6,mat=STONE,col=sc,lo=lo,frieze=False,rise=.76)
    m.flat(por,UP,5.38,CONC,(.9,.85,.78));m.flat(por,UP,5.2,STONE,sc,True)
    for c in list(por.exterior.coords)[:4]:so.append((shapely.Point(c).buffer(.6,quad_segs=2),5.))
    mx,my=fr(-hl+2.4,hw-2.4);m.box(mx,my,0,4.2,4.2,9.4,fr.a,STONE,sc);minaret(m,mx,my,9.4,22.5,1.55,'mamluk',fr.a,STONE,sc,top='bulb',lo=lo)
    generic(m,so,reg,lo,tall=tall);return m,so,(-1720.,-150.),0.
def gclub(lo=False):
    m=M();so=[]
    # indoor-size arena: white roofed stands round a small green court, cut-corner outline
    (i,p,_,_),=hold((-1704,719));inn=Bx(-1720,694,-1694,742);out=orient_(p.simplify(.6));oc=lambda d:inn.buffer(d,join_style='bevel' if d>7 else 'mitre').intersection(out)
    for k in range(4 if lo else 9):
        n=4 if lo else 9;d0,d1=1.5+k*13./n,1.5+(k+1)*13./n;z=.8+(k+1)*5.2/n;r=oc(d1).difference(oc(d0));
        for q in polys(r):m.prism(q,0 if k==0 else z-5.2/n-.05,z,SEAT+Q,(.66,.68,.70) if k%2 else (.20,.30,.42))
    wall=out.difference(out.buffer(-.5,join_style='mitre'))
    for q in polys(wall):m.prism(q,0,9.6,PLAS+Q,WHT)
    for a,b in edges(out):
        fr,L=fr_edge(a,b,0.)
        for j in range(max(1,int(L/5.5))):
            s=L/max(1,int(L/5.5));x=(j+.5)*s;m.flat(rect(x-s*.36,1.,x+s*.36,3.6),fr,.03,GLASS+Q);m.flat(rect(x-s*.36,5.2,x+s*.36,7.6),fr,.03,GLASS+Q)
            if not lo:m.extr(rect(x-s/2-.2,0,x-s/2+.2,9.9),fr,0,.45,PLAS+Q,WHT,back=False)
    # sloping white canopy
    A=np.array(out.buffer(.6,join_style='mitre').exterior.coords);C0=np.array(out.centroid.coords[0]);B2=C0+(A-C0)*.60
    for (a,b),(c_,d_) in zip(zip(A[:-1],A[1:]),zip(B2[:-1],B2[1:])):
        q=np.array([[*a,9.8],[*b,9.8],[*d_,11.6],[*c_,11.6]]);n=np.cross(q[1]-q[0],q[2]-q[0]);n/=np.linalg.norm(n);s=1 if n[2]>0 else -1;f=[[0,1,2],[0,2,3]] if s>0 else [[0,2,1],[0,3,2]];m.add(q,n*s,f,PAINT+Q,(.80,.80,.78));m.add(q-[0,0,.12],-n*s,[t[::-1] for t in f],PAINT+Q,(.55,.55,.54))
    so.append((out.difference(inn.buffer(1.6)),9.8))
    # clubhouse round the heart-shaped pool: wide terraces, white slabs
    (i,p,_,_),=hold((-1660,447));pav(m,so,p,7.6,lo,col=WHT,style='glass',bay=4.6,seed=8,trim=(1.45,1.6,1.98))
    if not lo:
        for q in polys(p.buffer(1.4,join_style='mitre').difference(p)):m.prism(q,3.7,3.95,PAINT+Q,(.82,.81,.78),bottom=True)
    (i,p,_,_),=hold((-1771,718));pav(m,so,p,9.5,lo,col=WARM,style='strip',seed=12)
    (i,p,_,_),=hold((-1826,521));hall(m,so,p,8.,lo,rise=1.4,wall=(.72,.70,.64))
    (i,p,_,_),=hold((-1601,480));pav(m,so,p,8.4,lo,col=OCH,style='arc',seed=14)
    (i,p,_,_),=hold((-1589,392));shed(m,so,p,2.9,lo,(.50,.54,.50))
    # low stands beside the main pitch
    F=Fr((-1688.,520.),(-.09,-1.));F=Fr((-1693,610),(-.09,-1.))
    if F.inv((-1725,571))[1]>0:F=Fr((-1701,520),(.09,1.))
    terrace(m,so,F,86.,6,lo=lo,blocks=5,seat=(.12,.22,.40),back=.8)
    # triangular shade sails over the playground
    for k in range(10):
        x,y=-1694+7.6*(k%5)+(k//5)*3,86-17*(k//5)-(k%5)*1.6;t=Polygon([(x,y),(x+7.2,y-1.),(x+3.4,y-15)]);m.prism(t,4.3 if k%2 else 5.,4.4 if k%2 else 5.1,PAINT+Q,(.62,.52,.22) if k%2 else (.34,.42,.38),bottom=True)
        if not lo:[m.box(a,b,0,.14,.14,5.,0,PAINT+Q,(.4,.4,.4)) for a,b in list(t.exterior.coords)[:3]]
    reg=Polygon([(-2040,-15),(-1400,-15),(-1400,480),(-1452,480),(-1500,600),(-1540,700),(-1590,775),(-2040,775)]);generic(m,so,reg,lo);return m,so,(-1690.,430.),0.
def south(lo=False):
    m=M();so=[]
    # the round hotel tower at the tip of the island: brown ribs, deep balconies, a gold band under the top
    (i,p,_,_),=hold((-1580,-1138));x,y=p.centroid.coords[0];BR_=(1.22,.92,.72);R=17.6;n=20 if lo else 48;fl=3.45;nf=27
    m.lathe(x,y,0,[(21.5,0),(21.5,7.6),(20.9,8.2),(17.5,8.4)],n,PLAS+Q,(1.32,1.05,.86),cap=False);m.lathe(x,y,8,[(R-1.8,0),(R-1.8,nf*fl)],n,GLASS+Q,cap=False)
    for k in range(nf):z=8.2+k*fl;m.lathe(x,y,z,[(R-1.7,0),(R,0),(R,1.15),(R-.2,1.15)] if not lo else [(R,0),(R,1.35)],n,PLAS+Q,BR_,cap=False)
    if not lo:
        for k in range(36):a=k/36*2*math.pi;m.box(x+(R-.75)*math.cos(a),y+(R-.75)*math.sin(a),8.2,1.7,.36,nf*fl-3.,a,PLAS+Q,BR_)
    m.lathe(x,y,8.2+nf*fl,[(R-1.7,0),(R+.5,.2),(R+.5,4.4),(R-.6,5.),(R-4,5.1),(R-4,8.),(.01,8.1)],n,PLAS+Q,(1.55,1.32,.70),cap=False);so.append((shapely.Point(x,y).buffer(21.4,quad_segs=5),104.))
    # shell of curved ribs on the river terrace
    (i,p,_,_),=hold((-1475,-1025));c=np.array((-1484.,-1040.))
    for k in range(9):
        a0=.35+k*.27;a1=a0+.25;q=[];N=4 if lo else 9
        for a in(a0,a1):q.append([(c[0]+math.cos(a)*30*(1-math.cos(t)*.0)*math.sin(t+.12),c[1]+math.sin(a)*34*math.sin(t+.12),15.5*math.cos(t)+.4) for t in np.linspace(.05,1.42,N)])
        A,B=np.array(q[0]),np.array(q[1]);V=np.vstack([A,B]);j=np.arange(N-1);f=np.concatenate([np.c_[j,j+1,j+N+1],np.c_[j,j+N+1,j+N]]);nn=V-np.array([*c,0]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)
        if np.cross(V[f[0][1]]-V[f[0][0]],V[f[0][2]]-V[f[0][0]])@nn[f[0][0]]<0:f=f[:,::-1]
        cl=(.42,.19,.12) if k%2 else (.52,.27,.17);m.add(V,nn,f,PAINT+Q,cl);m.add(V-nn*.12,-nn,f[:,::-1],PAINT+Q,tuple(t*.6 for t in cl))
    pav(m,so,p.difference(shapely.Point(*c).buffer(1)).buffer(-1.),3.8,lo,col=(1.25,1.1,.95),style='glass',seed=2)
    # Mukhtar museum: a low stone hall behind a colonnade of square piers
    (i,p,_,_),=hold((-1733,-948));p=orient_(p.simplify(.6));pav(m,so,p,7.2,lo,col=(1.2,1.12,.95),mat=PAVE,style='strip',seed=1,lit=True);fr,hl,hw=rot_rect(p)
    for j in range(8):a=fr(-hl*.55+j*hl*1.1/7,hw+2.2);m.box(*a,0,.7,.7,6.2,fr.a,PAVE,(1.2,1.12,.95))
    m.prism(fr.poly(Bx(-hl*.62,hw-.4,hl*.62,hw+3.)),6.2,7.,PAVE,(1.2,1.12,.95),bottom=True);so.append((fr.poly(Bx(-hl*.62,hw+1.8,hl*.62,hw+2.6)),6.))
    (i,p,_,_),=hold((-1548,-1052));hall(m,so,p,8.6,lo,wall=(.72,.68,.60),rise=1.8)
    (i,p,_,_),=hold((-1688,-1124));pav(m,so,p,8.6,lo,col=WHT,style='glass',seed=7)
    ARTS=[(-1570,-579),(-1466,-602),(-1511,-585),(-1461,-664),(-1730,-804),(-1733,-694),(-1784,-600),(-1823,-588),(-1843,-578),(-1744,-601),(-1730,-605),(-1902,-583),(-1452,-563),(-1663,-572),(-1650,-724),(-1561,-611),(-1584,-623),(-1539,-662),(-1546,-626),(-1556,-621),(-1658,-587),(-1723,-851)]
    hold(*[q for q in ARTS if at(*q)]);tall={at(-1901,-612)[0]:22.} if at(-1901,-612) else {}
    reg=Polygon([(-2040,-520),(-1960,-520),(-1660,-590),(-1290,-640),(-1290,-1200),(-2040,-1200)]);generic(m,so,reg,lo,tall=tall);return m,so,(-1640.,-960.),0.
REG.update(ahly=(ahly,dict(mx=26.,fmx=40.)),pclub=(pclub,dict(mx=26.,fmx=40.)),gclub=(gclub,dict(mx=26.,fmx=40.)),south=(south,dict(mx=26.,fmx=40.)))
