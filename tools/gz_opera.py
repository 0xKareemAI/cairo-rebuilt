# The Cairo Opera House grounds, from photographs and the satellite view (notes: refs/opera.md).  Run by gz_models.py, which holds the kit.
# opera: the Opera House.  arts: the museum, palace, library, round pavilion, gate.  zagh: the Zaghloul monument.  artsw: domed hall, Hanager, offices, creativity centre.
# DOM and CLAD (surfaces 29, 30) take their tint as (glow at night, brightness, -); LACE (31) is pierced stone
DOM,CLAD,LACE=29,30,31
exec(open('./export.py').read().split('def split')[1].split('\ndef pack')[0].join(['def split','']).replace('add_a.append(a[p])','add_a.append((a[p]+a[r])/2)'))
arch_=arch
def arch(xc,w,y0,h,kind='pointed',n=7):
    if kind!='seg':return arch_(xc,w,y0,h,kind,n)
    k=.2*w;R=(w*w/4+k*k)/2/k;t=math.asin(w/2/R);q=[(xc+R*math.sin(a),y0+h-R+R*math.cos(a)) for a in np.linspace(t,-t,n+1)];return Polygon([(xc-w/2,y0),(xc+w/2,y0)]+q).buffer(0)
LITE=[False]     # phone version: no roof plant, table sets, lamps or string courses; coarser domes; battlements joined to a band
K_=lambda g=0.,b=1.:(g,b,1.)
NICE=(1.02,.93,.80);PLC=(1.24,1.16,.98);SHADE=(.62,.56,.47)
def glowz(m,i0,z0,z1,g0,g1,mats=(CLAD,DOM)):
    """lamp light on a wall: from g0 at height z0 to g1 at z1"""
    for k in range(i0,len(m.A)):
        a=np.array(m.A[k]);w=np.isin(a[:,0],mats)
        if w.any():t=np.clip((m.V[k][:,2]-z0)/(z1-z0),0,1);a[w,1]=(g0+(g1-g0)*t**.7)[w];m.A[k]=a
def dome3(m,x,y,z,r,rise,n,k,g=1.7):
    if LITE[0]:n,k=n*5//8,k//2
    i=len(m.A);m.surf(lambda U,T:np.stack([x+r*np.cos(T*math.pi/2*.998)**.92*np.cos(U*2*math.pi),y+r*np.cos(T*math.pi/2*.998)**.92*np.sin(U*2*math.pi),z+rise*np.sin(T*math.pi/2*.998)],-1),n,k,DOM,K_(0,1.18));glowz(m,i,z,z+rise*.72,g,0.)
def lamp(m,p,z,s=.16):
    if not LITE[0]:m.box(p[0],p[1],z,s,s,s*2.4,0,GLOW,(1.,.78,.46))
def label(m,s,h,fr,x,y,d=.05,mat=BRNZ,col=(.9,.85,.8)):
    t=text(s,h);m.flat(af.translate(t,x,y).simplify(.012),fr,d,mat,col)
def pole(m,x,y,z,h,flag=None,a=.6):
    m.lathe(x,y,z,[(.06,0),(.035,h)],5,PAINT,(.62,.62,.60),cap=False)
    if flag:
        u=np.array([math.cos(a),math.sin(a),0.]);v=np.array([0,0,1.]);n=np.array([u[1],-u[0],0.]);o=np.array([x,y,z+h-1.35])
        for i,c in enumerate(flag):m.flat(rect(.04,.42*(2-i),1.9,.42*(3-i)),(o,u,v,n),0,PAINT,c);m.flat(rect(.04,.42*(2-i),1.9,.42*(3-i)),(o,u,v,n),0,PAINT,c,True)
EG=((.62,.03,.03),(.92,.92,.90),(.02,.02,.02));RD=((.55,.02,.10),)*3
def opera(lo=False):
    m=M();so=[];F=Fr((-1657.,-727.),(.793,.609));B=lambda u0,u1,v0,v1:F.poly(Bx(u0,v0,u1,v1))
    def blk(p,z0,z1,cren=True,kids=None,b=1.,roof=(.86,.78,.68),hole=None,solid=True,glow=None,par=.8,cb=None):
        """a stone-clad block: joints, string course, parapet, stepped battlements"""
        i0=len(m.A);p=orient_(p)
        for a,c in edges(p):
            fr,L=fr_edge(a,c,z0);nu,nv=float(fr[3][:2]@F.u),float(fr[3][:2]@F.v);K=kids(round(nu),round(nv),L,z1-z0) if kids else []
            if lo:
                m.flat(rect(0,0,L,z1-z0),fr,0,CLAD,K_(0,b))
                for k in K:
                    if k[0].area>3:m.flat(k[0].simplify(.35),fr,.05,k[2],k[3] if len(k)>3 else W3)
            else:
                m.face(rect(0,0,L,z1-z0),fr,CLAD,K_(0,b),K)
                if cren and L>1.4:
                    m.extr(rect(-.05,z1-z0-.75,L+.05,z1-z0-.62),fr,0,.07,CLAD,K_(0,b*.93),back=False);f2=(fr[0]+np.array([0,0,z1-z0]),*fr[1:]);n=max(1,int(L/(3.5 if LITE[0] else 1.75)))
                    for j in range(n):x=(j+.5)*L/n;m.extr(rect(x-.40,0,x+.40,.40),f2,-.34,0,CLAD,K_(0,b),back=False)
        if glow:glowz(m,i0,*glow)
        if lo:m.flat(p if hole is None else p.difference(hole),UP,z1,CONC,roof)
        else:
            q=p.buffer(-.38,join_style='mitre');m.flat(p.difference(q),UP,z1,CLAD,K_(0,b*.96));r=q if hole is None else q.difference(hole);m.flat(r,UP,z1-par,CONC,roof)
            for g in polys(q):
                for a,c in edges(g):fr,L=fr_edge(c,a,z1-par);m.flat(rect(0,0,L,par),fr,0,CLAD,K_(0,b*.9))
        if solid:so.append((p,z1))
    slit=lambda x,y,w=.62,h=2.0:(rect(x-w/2,y,x+w/2,y+h),.16,LACE,(.80,.70,.56))
    pair=lambda x,y,h=1.9:[slit(x-.55,y,h=h),slit(x+.55,y,h=h)]
    lanterns=[]
    # ---- fly tower, eight-sided drum, great dome
    x,y=F(0,0);tw=B(-11.3,11.3,-11.3,11.3).union(B(-11.7,11.7,-7.4,7.4)).union(B(-7.4,7.4,-11.7,11.7));blk(tw,0,29.6,False,par=1.)
    oc=lambda r:Polygon([(x+r*math.cos(F.a+math.pi/8+i*math.pi/4),y+r*math.sin(F.a+math.pi/8+i*math.pi/4)) for i in range(8)])
    def dr(nu,nv,L,H):
        if abs(nu)+abs(nv)==1:return [(rect(L/2+d-.42,.9,L/2+d+.42,3.0),.4,GLASS,(.7,.7,.7)) for d in(-1.0,0,1.0)]
        return [(rect(L/2+d-.4,.9,L/2+d+.4,3.0),.18,LACE,(.80,.70,.56)) for d in(-1.1,1.1)]
    blk(oc(10.1),28.6,34.4,False,kids=lambda nu,nv,L,H:[(k[0],*k[1:]) for k in dr(nu,nv,L,H)],solid=False,glow=(28.6,35.,1.5,.55))
    if not lo:
        for a,c in edges(oc(10.1)):fr,L=fr_edge(a,c,33.4);m.extr(rect(-.1,0,L+.1,.62),fr,0,.14,PLAS,(.72,.58,.46),back=False);[lamp(m,(a[0]*.985+x*.015,a[1]*.985+y*.015),34.4,.2)]
    dome3(m,x,y,34.0,9.0,6.0,16 if lo else 40,5 if lo else 12)
    # ---- fan-shaped auditorium with a pleated band under its roof
    side=[(10,12.),(24,13.3),(33,12.),(39.5,8.2),(43.2,3.),(43.2,-3.),(39.5,-8.2),(33,-12.),(24,-13.3),(10,-12.)];fan=orient_(F.poly(Polygon(side)));blk(fan,0,22.4,False,solid=False)
    if not lo:
        for a,c in edges(fan):
            fr,L=fr_edge(a,c,18.4)
            if L>30 or L<2:continue
            n=int(L/1.15)
            for j in range(n):m.extr(rect((j+.28)*L/n,0,(j+.72)*L/n,2.9),fr,0,.17,CLAD,K_(0,.96),back=False)
    blk(B(9,45.6,-18,18),0,17.6,kids=lambda nu,nv,L,H:pair(6,9)+pair(L-6,9)+pair(6,12.6)+pair(L-6,12.6) if nv and L>9 else [])
    for s in(1,-1):
        blk(B(18.6,37.3,min(s*18,s*22.4),max(s*18,s*22.4)),0,14.4,kids=lambda nu,nv,L,H:sum([pair(q*L,z) for q in(.2,.55) for z in(4.4,8.2)],[])+[slit(L*.9,z) for z in(3.,6.4,9.8)] if nv==s else [])
    # ---- scene docks, workshops and stores behind and beside
    gate=lambda w,h,L:[(arch(L/2,w,.05,h,'seg',7),.9,CLAD,K_(0,.92),[(rect(L/2-w*.40,.05,L/2+w*.40,h*.62),.12,RIB,(.80,.79,.74)),(rect(L/2-.5,h*.72,L/2+.5,h*.86),.1,GLASS)]),(rect(L/2-w*.5-1.9,1.6,L/2-w*.5-1.2,h*.95),.14,LACE,(.80,.70,.56)),(rect(L/2+w*.5+1.2,1.6,L/2+w*.5+1.9,h*.95),.14,LACE,(.80,.70,.56))]
    blk(B(-10,8.4,11.5,43.6),0,14.2,kids=lambda nu,nv,L,H:gate(6.6,9.2,L) if nv==1 else pair(L-7,5)+pair(L-7,9) if nu==-1 else [])
    blk(B(-26,-10,11.5,28.8),0,12.2,kids=lambda nu,nv,L,H:pair(4,4.)+pair(4,7.6)+pair(L-4,7.6) if nv==1 else []);blk(B(-36.6,-26,16.4,27),0,10.2,kids=lambda nu,nv,L,H:pair(L/2,3.)+pair(L/2,6.2) if nv==1 or nu==-1 else [])
    blk(B(-39.6,-11.2,-5,16.4),0,13.,kids=lambda nu,nv,L,H:sum([pair(q*L,z) for q in(.2,.5,.8) for z in(4.,8.)],[]) if nu==-1 else [])
    blk(B(-36.5,-26.8,2,12.6).difference(B(-35.9,-27.4,2.6,12.)) if not lo else B(-36.5,-26.8,2,12.6),12.1,13.9,False,solid=False)
    blk(B(-28.6,-9.6,-22,-5),0,12.2);blk(B(-38.6,-28.6,-19,-5),0,9.6,kids=lambda nu,nv,L,H:pair(L/2,3.)+pair(L/2,6.) if nu==-1 else [])
    # the long front towards Tahrir street: a row of arched windows upstairs, one great arch
    def sth(big):
        def k(nu,nv,L,H):
            if nv==1 or L<9:return []
            n=max(1,round((L-1.6)/3.3));s=(L-1.6)/n;o=[]
            for j in range(n):
                q=.8+(j+.5)*s
                if big and abs(q-L/2)<4.9:continue
                o+=[(arch(q,s*.62,5.6,2.9,'seg',5),.34,CLAD,K_(0,.9),[(rect(q-s*.26,5.7,q+s*.26,7.7),.1,GLASS)]),(rect(q-.5,1.6,q+.5,3.2),.2,LACE,(.8,.7,.56))]
            return o+([(arch(L/2,7.4,.3,8.6,'seg',9),1.1,CLAD,K_(0,.9),[(rect(L/2-2.9,3.6,L/2+2.9,6.8),.15,GLASS),(rect(L/2-1.1,.35,L/2+1.1,3.),.15,WOOD,(1.3,1.2,1.1))])] if big else [])
        return k
    blk(B(-38.6,-11.4,-33,-19),0,9.6,kids=sth(0));blk(B(-11.4,3,-44,-11.5),0,11.4,kids=lambda nu,nv,L,H:sth(1)(nu,nv,L,H) if nv==-1 else [],cren=False);blk(B(3,33.4,-46,-18),0,10.2,kids=sth(0),cren=False);blk(B(5.6,14.6,-34.6,-22.4),9.2,12.,False,solid=False)
    # north-west workshop with the green cooling tanks
    pit=B(15.2,37,43.6,50.4);blk(B(14.4,39.8,27.4,52),0,10.6,hole=pit if not lo else None,kids=lambda nu,nv,L,H:sum([pair(q*L,6.) for q in(.12,.3,.5,.7,.88)],[])+[(rect(L*.42,.05,L*.42+3.4,3.6),.15,RIB,(.85,.84,.80)),(rect(L*.75,.05,L*.75+1.2,2.4),.12,PAINT,(.45,.42,.38))] if nv==1 else pair(L*.3,3.)+pair(L*.3,6.4)+pair(L*.7,6.4) if nu else [])
    blk(B(8.4,45.6,17.9,28),0,8.8,cren=False)
    if lo:m.flat(pit,UP,10.7,PAINT,(.08,.26,.25))
    else:
        TE=(.10,.33,.31);m.flat(pit,UP,8.4,PAINT,(.05,.16,.15))
        for a,c in edges(pit):fr,L=fr_edge(c,a,8.4);m.flat(rect(0,0,L,1.4),fr,0,PAINT,TE);fr,L=fr_edge(a,c,9.8);m.extr(rect(0,0,L,.5),fr,0,.12,PAINT,TE)
        for i in range(1,5):a=F(15.2+i*4.36,47.);m.box(*a,9.7,.35,6.8,.5,F.a,PAINT,TE)
        for u,v,l,w,h in((19,38,4.4,2.6,1.9),(24.5,38.2,4.4,2.6,1.9),(32,34,9,2.2,1.3),(31,39.4,11,1.1,1.0),(35.2,31,2,2,1.4),(18,31.5,2.4,1.6,1.3)):m.box(*F(u,v),9.8,l,w,h,F.a,CONC,(1.5,1.5,1.45))
        for u,v,z in((-2,20,13.4),(-2,26,13.4),(-18,20,11.4),(-20,24,11.4),(-15,20,11.4),(-20,-12,11.4),(10,-28,9.4),(22,-30,9.4),(26,-38,9.4),(-4,-24,10.6),(40,-14,16.8),(40,14,16.8),(60,24,8.8),(66,24,8.8),(52,-15,7.6),(60,-15,7.6)):m.box(*F(u,v),z,1.6,1.,1.1,F.a,CONC,(1.4,1.4,1.35))
    # ---- foyer: tall blank front with lattice strips at the corners, two arched openings with a balcony between, small dome
    fy=orient_(F.poly(Polygon([(45.6,-10.8),(67.6,-10.8),(67.6,-9.5),(69,-9.5),(69,9.5),(67.6,9.5),(67.6,10.8),(45.6,10.8)])))
    def fk(nu,nv,L,H):
        if nu==1 and L<2:return [(rect(L/2-.46,7.6,L/2+.46,15.6),.2,LACE,(.74,.62,.47))]
        if nu==1:
            c=L/2;return [(arch(c,6.6,11.3,3.0,'seg',9),1.5,CLAD,K_(1.2,1.),[(rect(c-1.2,11.35,c+1.2,13.),.15,GLASS)]),(arch(c,7.6,6.9,2.2,'seg',9),1.1,CLAD,K_(1.5,1.),[(rect(c-2.9+j*1.25,7.3,c-2.2+j*1.25,8.0),.1,GLASS) for j in range(5)])]
        if nv and L>9:c=L*.56 if nv==1 else L*.44;return [(arch(c,5.2,9.8,3.4,'seg',8),1.,CLAD,K_(.4,.95),[(rect(c+d-.5,10.2,c+d+.5,12.2),.12,LACE,(.8,.7,.56)) for d in(-1.2,1.2)])]
        return []
    i0=len(m.A);blk(fy,0,16.8,False,kids=fk,par=1.);
    if True:glowz(m,i0,8.2,16.8,1.35,.12,(CLAD,))
    f=(np.array([*F(69.,-9.5),0.]),np.array([*F.v,0]),np.array([0,0,1.]),np.array([*F.u,0.]));c=9.5
    if not lo:
        for s in(-1,1):m.extr(rect(c+s*4.5-.07,8.,c+s*4.5+.07,16.8),f,0,.10,CLAD,K_(.3,.95),back=False)
    bal=rect(c-5.1,9.1,c+5.1,11.3).difference(arch(c,7.4,6.,3.35,'seg',9));m.extr(bal,f,0,1.5,CLAD,K_(.5,1.03),back=False);m.flat(F.poly(Bx(69,-5.1,70.5,5.1)),UP,11.3,CLAD,K_(.6,1.))
    cx,cy=F(57.3,0);o2=lambda r:Polygon([(cx+r*math.cos(F.a+math.pi/8+i*math.pi/4),cy+r*math.sin(F.a+math.pi/8+i*math.pi/4)) for i in range(8)])
    blk(o2(7.5),15.8,18.6,False,kids=lambda nu,nv,L,H:[(rect((j+.5)*L/6-.24,1.5,(j+.5)*L/6+.24,2.3),.35,GLASS) for j in range(6)],solid=False,glow=(16.,18.6,.9,1.3),par=.35)
    dome3(m,cx,cy,18.2,6.2,3.9,14 if lo else 32,5 if lo else 10)
    # low roofs either side of the foyer
    blk(B(45.6,70,10.8,21.4),0,8.3,cren=False);blk(B(43.6,70,-18.2,-10.8),0,8.3,cren=False)
    # ---- the entrance court: tall arcades on three sides
    def tall(a,b,n,z=8.6,w=.70,h=6.9,dep=2.,back=True):
        fr,L=fr_edge(a,b,0.);s=L/n;i=len(m.A)
        if lo:m.flat(rect(0,0,L,z),fr,0,CLAD,K_(.25,1.));[m.flat(arch((j+.5)*s,s*w,.1,h,'seg',4),fr,.05,PLAS,SHADE) for j in range(n)];return
        m.face(rect(0,0,L,z),fr,CLAD,K_(0,1.),[(arch((j+.5)*s,s*w,.02,h,'seg',7),dep,CLAD,K_(.7,.93),[(rect((j+.5)*s-.55,.05,(j+.5)*s+.55,2.7),.12,LACE if j%2 else GLASS,(.8,.7,.56) if j%2 else W3)] if back else []) for j in range(n)]);glowz(m,i,0.,7.,.95,.25,(CLAD,))
        for j in range(n+1):q=fr[0]+fr[1]*min(L-.4,max(.4,j*s))+fr[3]*.1;lamp(m,q,2.9)
    for s in(1,-1):
        w=B(70,90.6,min(s*11.5,s*21.4),max(s*11.5,s*21.4));a,b=(F(90.6,11.5),F(70,11.5)) if s>0 else (F(70,-11.5),F(90.6,-11.5));tall(a,b,6)
        a,b=(F(70,21.4),F(90.6,21.4)) if s>0 else (F(90.6,-21.4),F(70,-21.4));a,b=(b,a) if (lambda f_:f_[3][:2]@F.v*s<0)(fr_edge(a,b,0.)[0]) else (a,b);tall(a,b,6)
        for a,b in edges(w):
            fr,L=fr_edge(a,b,0.)
            if abs(fr[3][:2]@F.u)>.9:m.flat(rect(0,0,L,8.6),fr,0,CLAD,K_())
        m.flat(w,UP,8.0 if not lo else 8.6,CONC,(.86,.78,.68));so.append((w,8.6))
        if not lo:
            for a,b in edges(w.buffer(-.4,join_style='mitre')):fr,L=fr_edge(b,a,8.);m.flat(rect(0,0,L,.6),fr,0,CLAD,K_(0,.92))
            m.flat(w.difference(w.buffer(-.4,join_style='mitre')),UP,8.6,CLAD,K_(0,.96));m.box(*F(79,s*17),8.,9,2.2,.9,F.a,CONC,(1.3,1.25,1.15));m.box(*F(86,s*15),8.,2.4,1.6,1.2,F.a,CONC,(1.45,1.45,1.4))
        # the front: plain pier, blind arch with a figure, plain pier, with slots of light between them
        for v0,v1,u1,h,kd in((9.5,12.4,94.,8.7,0),(12.95,18.15,93.6,8.45,1),(18.7,21.6,94.,8.7,0)):
            p=orient_(B(90.4,u1,min(s*v0,s*v1),max(s*v0,s*v1)))
            for a,b in edges(p):
                fr,L=fr_edge(a,b,0.);nu=fr[3][:2]@F.u;K=[(arch(L/2,3.9,.35,6.0,'seg',9),1.0,CLAD,K_(0,1.03))] if kd and nu>.9 else [];i=len(m.A)
                if lo:
                    m.flat(rect(0,0,L,h),fr,0,CLAD,K_())
                    if K:m.flat(K[0][0].simplify(.2),fr,.04,CLAD,K_(1.2,.86))
                else:
                    m.face(rect(0,0,L,h),fr,CLAD,K_(),K)
                    if K:glowz(m,i+1,.3,6.4,2.2,.35,(CLAD,))
            m.flat(p,UP,h,CLAD,K_(0,.97));so.append((p,h))
        for v in(12.67,18.42):
            q=B(91.4,91.6,s*v-.3,s*v+.3);i=len(m.A);m.prism(q,0,8.4,CLAD,K_(0,.95),top=False);glowz(m,i,0.,8.4,3.,.7);so.append((B(90.4,93.2,s*v-.3,s*v+.3),8.))
        if not lo:
            X,Y=F(93.1,s*15.55);m.box(X,Y,0,1.0,.8,.55,F.a,GRAN,(1.3,1.25,1.2));m.lathe(X,Y,.55,[(.24,0),(.30,.5),(.25,1.05),(.32,1.35),(.30,1.62),(.12,1.72),(.15,1.86),(.14,2.04),(.02,2.12)],9,GRAN,(.62,.58,.56),cap=False);lamp(m,F(93.45,s*14.4),.05,.2);lamp(m,F(93.45,s*16.7),.05,.2)
    tall(F(70,-11.5),F(70,11.5),6) if fr_edge(F(70,-11.5),F(70,11.5))[0][3][:2]@F.u>0 else tall(F(70,11.5),F(70,-11.5),6)
    so.append((B(69,70.2,-11.5,11.5),8.6))
    # porch across the front: five arches, the middle one in a taller box open to the sky
    a,b=F(93.5,-9.5),F(93.5,9.5)
    if fr_edge(a,b)[0][3][:2]@F.u<0:a,b=b,a
    for dep,uu in((0,93.5),(1,90.6)):
        A,B_=(np.array(a),np.array(b));q=F.u*(uu-93.5);fr,L=fr_edge(A+q,B_+q,0.);op=[arch(1.75,2.2,0,3.9,'seg',6),arch(4.3,2.0,0,3.9,'seg',6),arch(L/2,5.5,0,4.7,'seg',9),arch(L-4.3,2.0,0,3.9,'seg',6),arch(L-1.75,2.2,0,3.9,'seg',6)]
        sc=shapely.union_all([rect(0,0,L,5.05),rect(L/2-4.3,5.,L/2+4.3,6.7)]).difference(shapely.union_all(op));i=len(m.A);m.extr(sc,fr,-.55,0,CLAD,K_(.25,1.02));glowz(m,i,0.,5.5,.55,.05)
        if not lo and not dep:
            for x_ in(3.02,5.6,L-5.6,L-3.02):lamp(m,fr[0]+fr[1]*x_+fr[3]*.12,2.7,.18)
            m.flat(rect(L/2+3.0,1.7,L/2+4.1,2.7),fr,.04,MARB,(1.3,1.3,1.3))
    for v0,v1 in((-9.5,-4.3),(4.3,9.5)):m.flat(B(90.1,93.4,v0,v1),UP,4.8,CONC,(.9,.82,.7));m.flat(B(90.1,93.4,v0,v1),UP,4.3,CLAD,K_(.9,.9),True)
    m.flat(B(90.1,93.4,-4.3,4.3),UP,5.3,CONC,(.9,.82,.7));m.flat(B(90.1,93.4,-4.3,4.3),UP,5.1,CLAD,K_(.9,.9),True)
    for s in(-1,1):
        fr,L=fr_edge(F(90.1,s*4.3),F(93.4,s*4.3));fr=fr if fr[3][:2]@F.v*s>0 else fr_edge(F(93.4,s*4.3),F(90.1,s*4.3))[0];m.extr(rect(0,4.6,L,6.7),fr,-.4,0,CLAD,K_(0,1.))
        for v,w in((3.5,1.5),(5.85,.7),(8.95,.9)):
            for u in(93.2,90.3):so.append((B(u-.35,u+.35,min(s*(v-w/2),s*(v+w/2)),max(s*(v-w/2),s*(v+w/2))),5.))
    # ---- garden court to the north-west: low arcades, a two-storey gallery, a roof terrace with tables
    kw=dict(kind='seg',th=.6,mat=CLAD,col=K_(.22,1.),lo=lo,frieze=False,rise=.70)
    def walk(p,sides,H=5.3,bay=3.3):
        """covered walk: arches on the given sides (a,b with the outside on the right), flat roof"""
        m.flat(p,UP,H,CONC,(1.0,.93,.82));m.flat(p,UP,H-.45,CLAD,K_(.55,.9),True)
        for a,b in sides:arcade(m,a,b,0,H,bay,pier=1.0,**kw);fr,L=fr_edge(a,b,H);m.extr(rect(0,0,L,.32),fr,-.3,0,CLAD,K_(0,.97),back=not lo)
    def cor(u0,u1,v0,v1):return [F(u0,v0),F(u1,v0),F(u1,v1),F(u0,v1)]
    c4=cor(70,73.4,28.8,50);walk(B(70,73.4,28.8,50),[(c4[1],c4[2]),(c4[3],c4[0])]);d4=cor(45.7,70,47,50);walk(B(45.7,70,47,50),[(d4[2],d4[3]),(d4[0],d4[1])]);fr,L=fr_edge(c4[2],c4[3]);arcade(m,c4[2],c4[3],0,5.3,3.3,pier=1.,**kw)
    P_=lambda u,v,w=.55:so.append((B(u-w,u+w,v-w,v+w),5.2))
    for v in np.linspace(28.8,50,7):P_(73.1,v);P_(70.3,min(v,47.)) 
    for u in np.linspace(45.7,70,8)[:-1]:P_(u,49.7);P_(u,47.3)
    g4=cor(45.6,73.4,21.4,28.8);G_=B(45.6,73.4,21.4,28.8)
    for a,b in edges(G_):
        fr,L=fr_edge(a,b,0.);nv=fr[3][:2]@F.v;i=len(m.A)
        if nv>.9:
            n=8;s=L/n;K=[(arch((j+.5)*s,s*.70,.02,4.1,'seg',6),1.9,CLAD,K_(.6,.92),[(rect((j+.5)*s-.6,.05,(j+.5)*s+.6,2.6),.1,GLASS)] if j%2 else []) for j in range(n)]+[(arch((j+.5)*s,s*.70,5.6,2.7,'seg',6),1.6,CLAD,K_(.6,.9)) for j in range(n)]
            if lo:m.flat(rect(0,0,L,9.4),fr,0,CLAD,K_());[m.flat(k[0].simplify(.3),fr,.05,PLAS,SHADE) for k in K]
            else:m.face(rect(0,0,L,9.4),fr,CLAD,K_(),K);glowz(m,i,0.,9.4,.5,.2,(CLAD,))
        else:m.face(rect(0,0,L,9.4),fr,CLAD,K_(),[] if lo or abs(nv)>.5 else [(arch(L/2,3.2,.1,5.,'seg',6),1.,CLAD,K_(.5,.9))])
        if not lo and nv>-.5:
            f2=(fr[0]+np.array([0,0,9.4]),*fr[1:]);n=int(L/1.75);[m.extr(rect((j+.5)*L/n-.4,0,(j+.5)*L/n+.4,.4),f2,-.34,0,CLAD,K_(),back=False) for j in range(n)]
    m.flat(G_,UP,9.4 if lo else 9.0,CONC,(.86,.78,.68));so.append((G_,9.4))
    T_=B(39.8,45.7,27.8,50);blk(T_,0,5.4,cren=False,kids=lambda nu,nv,L,H:[(arch((j+.5)*L/6,2.3,.05,3.7,'seg',5),1.,CLAD,K_(.5,.9)) for j in range(6)] if nu==1 else [],roof=(1.75,1.72,1.6),par=.25)
    if not lo:
        for i,(u,v) in enumerate([(41.4+1.7*(k%3),31+3.1*k) for k in range(6)]):X,Y=F(u,v);m.lathe(X,Y,5.15,[(.03,0),(.03,.72),(.45,.72),(.45,.76),(.01,.77)],7,PAINT,(.25,.24,.22),cap=False);[m.box(X+.75*math.cos(q),Y+.75*math.sin(q),5.15,.4,.4,.46,q,WOOD,(1.6,1.4,1.2)) for q in(.4+i,2.5+i,4.6+i)]
    # its garden: four lawns, a white cross and a star fountain
    I=Bx(45.9,29.,69.8,46.9);m.flat(F.poly(I),UP,.03,MARB,(1.35,1.35,1.35));cu,cv=57.8,38.
    for su in(-1,1):
        for sv in(-1,1):q=F.poly(Bx(*sorted((cu+su*2.,cu+su*10.2))[:1],*sorted((cv+sv*2.,cv+sv*7.3))[:1],*sorted((cu+su*2.,cu+su*10.2))[1:],*sorted((cv+sv*2.,cv+sv*7.3))[1:]));m.prism(q,0,.28,GRASS,(1.25,1.3,1.1))
    def star(u,v,r):
        X,Y=F(u,v);s1=Polygon([(X+(r if i%2==0 else r*.72)*math.cos(i*math.pi/8),Y+(r if i%2==0 else r*.72)*math.sin(i*math.pi/8)) for i in range(16)]);m.prism(s1,0,.42,MARB,(1.25,1.22,1.18));m.flat(s1.buffer(-.28),UP,.44,PAINT,(.05,.20,.22));m.lathe(X,Y,.42,[(.10,0),(.10,.5),(.42,.62),(.42,.70),(.02,.72)],8 if lo else 14,MARB,(1.3,1.3,1.3),cap=False);so.append((s1,.6))
    star(cu,cv,1.7)
    # ---- open-air theatre court to the south-east: white patterned floor between low arcades, raised terrace behind
    blk(B(33.4,43.6,-46,-18),0,5.4,cren=False,kids=lambda nu,nv,L,H:[(arch((j+.5)*L/7,2.6,.05,3.8,'seg',5),1.2,CLAD,K_(.6,.9),[(rect((j+.5)*L/7-.8,.05,(j+.5)*L/7+.8,2.6),.1,GLASS)]) for j in range(7)] if nu==1 else [],roof=(1.75,1.72,1.6),par=.3)
    c4=cor(66.6,70,-46,-18.2);walk(B(66.6,70,-46,-18.2),[(c4[1],c4[2]),(c4[3],c4[0])]);d4=cor(43.6,66.6,-46,-42.8);walk(B(43.6,66.6,-46,-42.8),[(d4[0],d4[1]),(d4[2],d4[3])]);arcade(m,c4[0],c4[1],0,5.3,3.3,pier=1.,**kw)
    for v in np.linspace(-46,-18.2,9):P_(69.7,v);P_(66.9,max(v,-42.8))
    for u in np.linspace(43.6,66.6,8)[:-1]:P_(u,-45.7);P_(u,-43.1)
    J=Bx(43.7,-42.7,66.5,-18.3);m.flat(F.poly(J),UP,.03,MARB,(1.4,1.4,1.38))
    if not lo:
        for d,w in((1.6,.5),(3.,.16)):o=J.buffer(-d,join_style='mitre');m.flat(F.poly(o.difference(o.buffer(-w,join_style='mitre'))),UP,.045,MARB,(.80,.62,.52))
    star(55.1,-30.5,1.7)
    return m,so,F(20,0),0.
def cart(m,p,H,lo,kids,col=PLC,mat=PLAS,z0=0.,top=None,par=.7,roof=(1.02,.96,.86),corn=True,out=.28,solid=None,skip=None):
    """a rendered block: openings from kids(normal,L), string course, cornice, parapet"""
    p=orient_(p)
    for a,b in edges(p):
        fr,L=fr_edge(a,b,z0);K=kids(fr[3][:2],L) if kids else []
        if skip and skip(fr[3][:2]):continue
        if lo:
            m.flat(rect(0,0,L,H-z0),fr,0,mat,col)
            for k in K:
                if k[0].area>2.2:m.flat(k[0].simplify(.35),fr,.05,k[2],k[3] if len(k)>3 else W3)
        else:
            m.face(rect(0,0,L,H-z0),fr,mat,col,K)
            if corn:m.extr(rect(-out,H-z0-.85,L+out,H-z0-.45),fr,0,out,mat,col,back=False);m.extr(rect(-out*.5,H-z0-1.1,L+out*.5,H-z0-.85),fr,0,out*.5,mat,col,back=False)
    if lo:m.flat(p,UP,H,CONC,roof)
    else:
        q=p.buffer(-.32,join_style='mitre');m.flat(p.difference(q),UP,H,mat,col)
        for g in polys(q):
            m.flat(g,UP,H-par,CONC,roof)
            for a,b in edges(g):fr,L=fr_edge(b,a,H-par);m.flat(rect(0,0,L,par),fr,0,mat,tuple(c*.92 for c in col))
    if solid is not None:solid.append((p,H))
def grille(x,y,w,h,kind='rect',d=.22):return (rect(x-w/2,y,x+w/2,y+h) if kind=='rect' else arch(x,w,y,h,kind,6),d,GLASS,W3)
def museum(m,so,lo):
    """Museum of Modern Egyptian Art: four tall piers on round stumps, three pointed windows under pierced stone, terrace with two stairs and a ramp"""
    a=math.radians(2.2);F=Fr((-1567.5,-613.6),(math.cos(a),math.sin(a)));B=lambda u0,u1,v0,v1:F.poly(Bx(u0,v0,u1,v1));C=(1.26,1.15,.93);ST=(1.12,1.0,.80);Z=1.1
    side=lambda n:(round(float(n@F.u)),round(float(n@F.v)))
    def low(n,L):
        u,v=side(n);k=max(1,round(L/5.4)) if L>8 else 0;s=L/k if k else 1;o=[]
        for j in range(k):
            x=(j+.5)*s
            if L>40 and abs(x-L/2)<(13.5 if v<0 else 18.5):continue
            o+=[grille(x,6.7,3.1,1.7),grille(x,1.5,3.0,3.7,'pointed')]
        return o
    cart(m,B(-32.3,32.3,6.4,40.8),10.4,lo,low,C,solid=so);up=B(-32.3,32.3,9.8,40.8);cart(m,up,12.,lo,None,C,z0=10.3)
    cart(m,B(-8.4,8.4,14,33),16.6,lo,None,C,z0=14.);so.append((B(-12.4,12.4,0,46),14.6))
    # the tall middle, south and north
    def mid(nm,half,v0,porch):
        s=-1 if porch else 1;p,q=(F(-half,v0),F(half,v0)) if porch else (F(half,v0),F(-half,v0));fr,L=fr_edge(p,q,0.);c=L/2;K=[];P3=(-5.8,0,5.8);w=4.1
        for d in P3:
            K+=[(arch(c+d,3.7,7.9,5.1,'tudor',9),.55,CURT,(1.,.9,.8)),(rect(c+d-2.0,7.05,c+d+2.0,7.7),.05,LACE,ST)]
            up_=rect(c+d-2.0,7.9,c+d+2.0,13.5).difference(arch(c+d,3.96,7.,6.12,'tudor',9));K+=[(g,.10,LACE,ST) for g in polys(up_)]
            K.append((rect(c+d-2.0,0 if not porch else Z,c+d+2.0,5.1),2.6 if porch else 1.2,PLAS,(.95,.88,.74),[(rect(c+d-1.35,(Z if porch else 0)+.02,c+d+1.35,(Z if porch else 0)+3.1),.15,GLASS if d==0 else WOOD,W3 if d==0 else (2.4,1.9,1.4))]))
        for s_ in(-1,1):
            x=c+s_*(9.9+ (half-12.4)*.35);K+=[grille(x,2.3,1.05,3.),grille(x,7.9,1.05,2.1)]
            if half>14:K+=[grille(c+s_*14.6,2.3,1.6,2.2),grille(c+s_*14.6,6.6,1.6,1.9)]
        if lo:
            m.flat(rect(0,0,L,14.6),fr,0,PLAS,C);[m.flat(k[0].simplify(.3),fr,.05,k[2],k[3]) for k in K if k[0].area>6 and k[2]!=LACE]
        else:
            m.face(rect(0,0,L,14.6),fr,PLAS,C,K);m.extr(rect(-.4,13.7,L+.4,14.25),fr,0,.42,PLAS,C,back=False);m.extr(rect(-.2,13.45,L+.2,13.7),fr,0,.2,PLAS,C,back=False)
        o,u,v,n=fr
        for d in(-8.7,-2.9,2.9,8.7):
            x=c+d;q=o+u*x+n*.55;z=Z if porch else 0
            if lo:m.box(q[0],q[1],z,1.7,1.7,16.-z,F.a,PLAS,C);continue
            m.lathe(q[0],q[1],z,[(1.0,0),(1.0,.25),(.86,.35),(.84,3.2),(.95,3.45),(1.08,3.6),(1.08,3.9)],14,PLAS,(1.3,1.22,1.05),cap=False);m.box(q[0],q[1],z+3.9,1.8,1.7,16.-z-3.9,F.a,PLAS,C,bottom=True);m.box(q[0],q[1],15.6,2.3,2.2,.7,F.a,PLAS,C,bottom=True);so.append((shapely.Point(q[:2]).buffer(1.1,quad_segs=2),14.))
            if porch:pole(m,q[0],q[1],16.3,5.,EG if d in(-2.9,2.9) else None,.7)
    mid('s',12.4,0,True);mid('n',17.2,46.,False)
    for a_,b_ in((F(12.4,0),F(12.4,9)),(F(-12.4,9),F(-12.4,0)),(F(17.2,40),F(17.2,46)),(F(-17.2,46),F(-17.2,40))):gwall(m,a_,b_,0,14.6,PLAS,C)
    for q in(B(-12.4,12.4,0,14),B(-17.2,17.2,33,46),B(-12.4,-8.4,14,33),B(8.4,12.4,14,33)):m.flat(q,UP,14.,CONC,(1.02,.96,.86))
    for a_,b_ in((F(12.4,9),F(12.4,33)),(F(-12.4,33),F(-12.4,9)),(F(17.2,33),F(17.2,40)),(F(-17.2,40),F(-17.2,33)),(F(-17.2,33),F(-12.4,33)),(F(12.4,33),F(17.2,33))):gwall(m,a_,b_,9.,14.4,PLAS,C)
    so.append((B(-17.2,17.2,40.8,46),14.6))
    for s in(-1,1):   # half-round turrets in the corners
        X,Y=F(s*14.9,6.);n=12 if lo else 26;m.lathe(X,Y,0,[(2.45,0),(2.45,10.4),(2.75,10.6),(2.75,11.1),(2.3,11.3),(2.3,11.9),(2.85,12.2),(2.85,12.9),(2.5,13.),(.01,13.)],n,PLAS,C,cap=False);so.append((shapely.Point(X,Y).buffer(2.4,quad_segs=3),12.))
        if not lo:
            fr=(np.array([*F(s*14.9,6.-2.42),0.]),np.array([*F.u,0]),np.array([0,0,1.]),np.array([*(-F.v),0]))
            for y in(2.2,6.9):m.extr(rect(-.8,y,.8,y+2.),fr,-.3,.04,GLASS,back=False)
    # terrace, stairs, ramp
    T=(1.12,.95,.90);m.prism(B(-13.2,13.2,-7.6,0),0,Z,GRAN,T);so.append((B(-13.2,13.2,-16.6,0),1.1))
    for s in(-1,1):
        for i in range(7):m.prism(B(min(s*4.6,s*12.4),max(s*4.6,s*12.4),-7.6-(i+1)*.36,-7.6-i*.36),0,Z-(i+1)*.157+.0,GRAN,T) if not lo or i%3==0 else None
        for u in(4.2,12.8):w=[F(s*u-.3,-7.6),F(s*u+.3,-7.6),F(s*u+.3,-15.8 if u<5 else -10.6),F(s*u-.3,-15.8 if u<5 else -10.6)];Zs=(1.75,1.75,.35 if u<5 else .7,.35 if u<5 else .7);V=np.array([[*w[k],Zs[k]] for k in range(4)]);G_=np.array([[*w[k],0.] for k in range(4)]);nn=np.cross(V[1]-V[0],V[3]-V[0]);nn/=np.linalg.norm(nn);nn*=np.sign(nn[2]);m.add(V,nn,[[0,2,1],[0,3,2]] if np.cross(V[2]-V[0],V[1]-V[0])[2]>0 else [[0,1,2],[0,2,3]],GRAN,T);[(lambda A_,B_,C_,D_,nq:m.add([A_,B_,C_,D_],nq,[[0,1,2],[0,2,3]] if np.cross(B_-A_,C_-A_)@nq>0 else [[0,2,1],[0,3,2]],GRAN,T))(G_[i],G_[j],V[j],V[i],np.array([*(F.u*(1 if i==1 else -1)),0.]) if i in(1,3) else np.array([*(-F.v),0.])) for i,j in((1,2),(3,0),(2,3))]
    r=[F(-3.9,-7.6),F(3.9,-7.6),F(3.9,-16.),F(-3.9,-16.)];V=np.array([[*r[0],Z],[*r[1],Z],[*r[2],.03],[*r[3],.03]]);nn=np.array([*(-F.v*.13),.99]);m.add(V,nn/np.linalg.norm(nn),[[0,2,1],[0,3,2]] if np.cross(V[2]-V[0],V[1]-V[0])[2]>0 else [[0,1,2],[0,2,3]],GRAN,(1.32,1.18,1.12))
    for s in(-1,1):   # planted side terraces: a low wall all round
        o=Bx(min(s*13.4,s*31.6),-6.2,max(s*13.4,s*31.6),3.2);ring_=o.difference(o.buffer(-.4,join_style='mitre')).difference(Bx(-13.5,-7,13.5,4));q=F.poly(ring_);m.prism(q,0,.85,GRAN,T);so.append((q,.9))
    if not lo:
        fr=(np.array([*F(0,-.02),0.]),np.array([*F.u,0]),np.array([0,0,1.]),np.array([*(-F.v),0]));label(m,'متحف الفن المصري الحديث',.46,fr,0,6.15,.06,PAINT,(.07,.05,.04));label(m,'MUSEUM OF MODERN EGYPTIAN ART',.185,fr,0,5.75,.06,PAINT,(.07,.05,.04))
        for u,v,l,w,h,z in((-22,18,5,2.2,1.6,11.3),(-25,30,3,2,1.4,11.3),(22,18,2.2,5,1.6,11.3),(24,31,3.4,2.2,1.5,11.3),(-20,33,8,.7,.7,11.3),(20,25,.7,9,.7,11.3),(-14.8,20,1.8,6,1.7,11.3),(14.8,26,1.8,7,1.7,11.3)):m.box(*F(u,v),z,l,w,h,F.a,CONC,(1.35,1.32,1.22))
def palace(m,so,lo):
    """Palace of Arts (1998): long upper hall, rounded gable over a pointed door, oriel at the corner, glass lantern roofs, stepped free-standing arches"""
    p,_=poly_at(-1456,-609);p=orient_(p);C=(1.27,1.17,.90);D=Fr((-1472.9,-625.3),(6.9,-5.1))   # u along the front to the south-east, front looks south-west
    D=Fr((-1472.9,-625.3),(.804,-.594));front=lambda n:n@(-D.v)>.97
    hs=Polygon([(-1470,-617),(-1427,-605.6),(-1420,-640),(-1480,-640)]);S_=max(polys(p.intersection(hs).buffer(-.01)),key=lambda g:g.area);N_=max(polys(p.difference(hs).buffer(-.01)),key=lambda g:g.area)
    def kN(n,L):return [] if L<6 or front(n) else [grille((j+.5)*L/int(L/5),6.4,1.3,1.8) for j in range(int(L/5))]+[(arch((j+.5)*L/int(L/5),2.4,.4,3.2,'seg',5),.3,GLASS) for j in range(int(L/5)) if j%2]
    def kS(n,L):
        if L<6 or front(n):return []
        k=int(L/4.4);return [(rect((j+.5)*L/k-1.5,9.6,(j+.5)*L/k+1.5,12.),.2,PLAS,(1.05,.94,.72)) for j in range(k)]+[(arch((j+.5)*L/k,1.7,4.8,2.6,'seg',5),.25,GLASS) for j in range(k)]+[(rect((j+.5)*L/k-1.2,.6,(j+.5)*L/k+1.2,3.4),.12,STONE,(1.05,1.05,1.)) for j in range(k)]
    cart(m,N_,10.4,lo,kN,C,out=.12,solid=so);cart(m,S_,13.2,lo,kS,C,out=.12,solid=so)
    q=N_.buffer(-4.5);m.prism(q,9.5,10.9,PLAS,C,tmat=CONC)
    # the front: a gable rising in steps to a round head
    w=8.7;fr=(np.array([*D(-w,0),0.]),np.array([*D.u,0]),np.array([0,0,1.]),np.array([*(-D.v),0]));L=2*w;c=w
    sh=shapely.union_all([rect(0,0,L,10.6),rect(1.6,0,L-1.6,11.4),arch(c,8.6,0,13.1,'seg',12)])
    K=[(arch(c,3.3,.1,5.6,'pointed',9),.55,STONE,(1.1,1.06,.98),[(arch(c,2.6,.1,4.95,'pointed',9),.35,WOOD,(2.3,1.55,1.),[(rect(c-.04,.1,c+.04,4.8),-.05,BRNZ)])]),(arch(c,2.7,7.4,2.6,'seg',7),.35,GLASS),(rect(c-4.0,7.5,c-3.1,9.4),.2,LACE,(1.1,1.05,.95)),(rect(c+3.1,7.5,c+4.0,9.4),.2,LACE,(1.1,1.05,.95)),(arch(1.9,2.2,.5,2.9,'seg',6),.35,GLASS),(arch(L-2.6,2.2,.5,2.9,'seg',6),.35,GLASS)]
    f1=(fr[0]+fr[3]*1.35,*fr[1:])
    if lo:m.extr(sh.simplify(.2),f1,-1.2,0,PLAS,C);[m.flat(k[0].simplify(.2),f1,.05,WOOD if k[2]==STONE else k[2],(2.3,1.55,1.) if k[2]==STONE else W3) for k in K[:2]]
    else:
        op=shapely.union_all([k[0] for k in K]);[m.flat(sh.difference(op).intersection(rect(i*2.9,j*2.7,(i+1)*2.9,(j+1)*2.7)),f1,0,PLAS,C) for i in range(6) for j in range(5)];m.face(op.buffer(.0001),f1,PLAS,C,K);m.rim(sh,f1,-1.6,0,PLAS,C);m.flat(sh.difference(rect(0,0,L,10.)),f1,-1.6,PLAS,C,True);None
        ash=rect(0,0,L,3.5).difference(shapely.union_all([k[0].buffer(.02) for k in K]));m.extr(ash,f1,0,.07,STONE,(1.12,1.10,1.02),back=False)
        fm=arch(c,2.95,7.28,2.86,'seg',7).difference(arch(c,2.5,7.5,2.4,'seg',7)).union(rect(c-.05,7.4,c+.05,9.9)).union(rect(c-1.3,8.6,c+1.3,8.7));m.extr(fm,f1,-.2,.08,PAINT,(.86,.85,.80),back=False)
        label(m,'قصر الفنون',.95,f1,c,6.1);label(m,'PALACE OF ARTS',.34,f1,c,5.7)
        for x0 in(1.0,L-3.6):m.extr(rect(x0,3.9,x0+2.6,10.),f1,.05,.10,PAINT,(.13,.025,.03),back=False);[m.extr(rect(x0+.25,y,x0+2.35,y+h),f1,.1,.12,PAINT,(.62,.50,.30),back=False) for y,h in((4.4,.10),(4.65,.30),(9.3,.10))]
        # oriel
        X,Y=D(w-1.2,-2.1);m.lathe(X,Y,5.2,[(.3,0),(1.75,1.1),(1.75,1.9)],8,STONE,(1.12,1.1,1.02),smooth=False,rot=D.a+math.pi/8,cap=False);m.lathe(X,Y,7.1,[(1.6,0),(1.6,2.1)],8,GLASS,smooth=False,rot=D.a+math.pi/8,cap=False);m.lathe(X,Y,9.2,[(1.8,0),(1.8,.25),(.05,1.5)],8,PLAS,(.95,.50,.40),smooth=False,rot=D.a+math.pi/8,cap=False)
        for i in range(8):t=D.a+math.pi/8+i*math.pi/4;m.box(X+1.64*math.cos(t),Y+1.64*math.sin(t),7.1,.14,.14,2.1,t,PAINT,(.86,.85,.80))
    so.append((shapely.Polygon([D(-w,-1.4),D(w,-1.4),D(w,1),D(-w,1)]),11.))
    # arches standing in front, stepping down to the right
    R_=(.80,.43,.34)
    for us,hs_ in(((-10.4,-7.2,-4.0),(3.3,3.3)),((3.0,6.2,9.4,12.4),(3.7,3.3,2.7))):
        f3=(np.array([*D(0,-5.2),0.]),np.array([*D.u,0]),np.array([0,0,1.]),np.array([*(-D.v),0]));o=shapely.union_all([rect(a,0,b,h) for a,b,h in zip(us[:-1],us[1:],hs_)]).difference(shapely.union_all([arch((a+b)/2,b-a-.8,0,h-.65,'seg',6) for a,b,h in zip(us[:-1],us[1:],hs_)]));m.extr(o,f3,-.55,0,PLAS,R_)
        for a in us:so.append((D.poly(Bx(a-.45,-5.3,a+.45,-4.6)),3.))
    # lantern roofs of glass with white ribs
    for (X,Y),r,z in((D(0,4.6),3.2,12.6),((-1437.5,-603.),3.,10.4),((-1433.5,-601.),1.9,10.2)):
        m.lathe(X,Y,z-2.6,[(r,0),(r,2.6)],8,PLAS,C,smooth=False,cap=False);m.lathe(X,Y,z,[(r*.97,0),(r*.97,.9)],8,GLASS,smooth=False,cap=False);m.lathe(X,Y,z+.9,[(r*1.08,0),(r*1.08,.15),(r*.62,1.4),(.02,3.1)],8,CURT,(1.6,1.7,1.9),smooth=False,cap=False)
        if not lo:
            for i in range(8):
                t=i*math.pi/4;P=[np.array([X+q*math.cos(t),Y+q*math.sin(t),z+h]) for q,h in((r*1.09,.95),(r*.64,2.36),(.03,4.08))]
                for a,b in zip(P[:-1],P[1:]):
                    d=(b-a)/np.linalg.norm(b-a);e=np.array([-math.sin(t),math.cos(t),0]);n_=np.cross(d,e);n_*=np.sign(n_[2]);m.add([a-e*.09+n_*.05,b-e*.09+n_*.05,b+e*.09+n_*.05,a+e*.09+n_*.05],n_,[[0,1,2],[0,2,3]],PAINT,(.88,.87,.84));m.add([a-e*.09+n_*.05,b-e*.09+n_*.05,b+e*.09+n_*.05,a+e*.09+n_*.05],n_,[[0,2,1],[0,3,2]],PAINT,(.88,.87,.84))
            for h,q in((.55,.92),(1.75,.60),(2.6,.33)):m.lathe(X,Y,z+.9+h*.8,[(r*q+.08,0),(r*q+.08,.12)],8,PAINT,(.88,.87,.84),smooth=False,cap=False)
def library(m,so,lo):
    """Music Library: arched loggia, a round reading room with an open drum above, a slim tower"""
    p,_=poly_at(-1451,-661);p=orient_(p.simplify(.3));C=(1.25,1.17,.95)
    def k(n,L):
        if L>30:
            c=13;s=(L-5)/c;return [(arch(1.5+(j+.5)*s,s*.60,.5,5.2,'seg',6),1.1,PLAS,(.86,.79,.66),[(rect(1.5+(j+.5)*s-.75,.55,1.5+(j+.5)*s+.75,3.6),.1,GLASS)]) for j in range(c)]
        return [(arch((j+.5)*L/max(1,round(L/2.6)),1.35,3.9,1.7,'round',6),.3,GLASS) for j in range(max(1,round(L/2.6)))] if L>1.8 else []
    cart(m,p,7.4,lo,k,C,out=.16,solid=so);x,y=-1462.5,-667.;m.lathe(x,y,6.6,[(5.7,0),(5.7,5.4),(5.35,5.4),(5.35,.9)],16 if lo else 40,PLAS,C,cap=False);m.lathe(x,y,7.5,[(5.35,0),(2.2,1.3),(.02,2.6)],14 if lo else 30,CONC,(1.35,1.3,1.18),cap=False)
    t=(-1467.2,-673.);m.box(*t,0,3.4,4.8,15.2,.45,PLAS,C);so.append((shapely.Point(t).buffer(2.4,quad_segs=2),15.))
    W=p.buffer(2.6).difference(p.buffer(2.25)).intersection(Polygon([(-1490,-652),(-1468.5,-652),(-1464,-690),(-1490,-690)]));m.prism(W,0,1.5,PLAS,C);so.append((W,1.5))
    if not lo:
        for i in range(5):m.box(t[0],t[1],2.5+i*2.4,3.5,.5,1.3,.45,GLASS);m.box(t[0],t[1],2.5+i*2.4,.5,4.9,1.3,.45,GLASS)
def pavilion(m,so,lo):
    """the round pavilion east of the museum: a two-storey rotunda with columns and a low round hall beside it"""
    C=(1.25,1.16,.95);n=18 if lo else 40;x,y=-1516.3,-583.6;m.lathe(x,y,0,[(8.7,0),(8.7,3.4),(9.0,3.55),(9.0,4.3),(8.6,4.4),(8.6,3.9),(4.9,4.0),(4.9,4.9),(.02,5.5)],n,PLAS,C,cap=False);so.append((shapely.Point(x,y).buffer(8.7,quad_segs=5),4.4))
    X,Y=-1503.4,-585.9;m.lathe(X,Y,0,[(6.6,0),(6.6,2.9),(6.8,3.),(6.8,3.6),(6.4,3.7),(5.0,3.7),(5.0,8.2),(5.8,8.4),(5.8,10.4),(5.5,10.6),(5.5,10.1),(.02,10.5)],n,PLAS,C,cap=False);so.append((shapely.Point(X,Y).buffer(6.6,quad_segs=5),10.4))
    for i in range(12):
        a=i/12*2*math.pi;c,s=math.cos(a),math.sin(a)
        if lo:continue
        m.box(X+5.25*c,Y+5.25*s,3.7,.55,.6,4.6,a,PLAS,C);b=a+math.pi/12;m.box(X+4.95*math.cos(b),Y+4.95*math.sin(b),4.2,.22,1.5,3.6,b,GLASS);m.box(X+6.55*math.cos(b),Y+6.55*math.sin(b),.7,.2,1.6,1.7,b,GLASS);m.box(x+8.65*c,y+8.65*s,.8,.25,1.7,2.,a,GLASS)
def gateway(m,so,lo):
    """main gate on the square: a high block with a square recess, two fluted columns, a pointed arch between two small ones; lattice wings either side"""
    G=Fr((-1398.6,-624.7),(-.181,.983));C=(1.22,1.08,.80);RG=(.62,.37,.32);ar=arch(0,3.9,0,7.7,'pointed',10);sd=[arch(s*4.02,1.15,0,5.1,'pointed',6) for s in(-1,1)];op=shapely.union_all([ar,*sd]);rc=rect(-5.1,0,5.1,9.6)
    for s in(1,-1):
        fr=(np.array([*G(0,s*1.95),0.]),np.array([*(G.u*(-s)),0.]),np.array([0,0,1.]),np.array([*(G.v*s),0.]));fr=fr if np.cross(fr[1],fr[2])@fr[3]>0 else (fr[0],-fr[1],fr[2],fr[3])
        m.flat(rect(-7,0,7,12.4).difference(rc),fr,0,PLAS,C);f2=(fr[0]-fr[3]*.95,*fr[1:]);m.rim(rc,fr,-.95,0,PLAS,(1.3,1.25,1.1),inward=True)
        lat=[rect(-1.95,5.,1.95,9.2).difference(ar.buffer(.25)),*[rect(q*4.02-.72,5.5,q*4.02+.72,9.2) for q in(-1,1)]];L_=shapely.union_all(lat);m.flat(rc.difference(op).difference(L_),f2,0,PLAS,(1.28,1.2,1.02));m.flat(L_,f2,0,LACE,(1.22,1.05,.78))
        if not lo:
            for o in(ar,*sd):q=o.buffer(.24,join_style='mitre').difference(o).intersection(rect(-9,.0,9,12));m.extr(q,f2,0,.10,PLAS,(1.3,1.22,1.05),back=False)
            m.extr(rect(-5.5,0,5.5,10.).difference(rc.buffer(.02)),fr,0,.12,PLAS,(1.3,1.25,1.1),back=False)
            m.extr(rect(-7.35,12.,7.35,12.4),fr,0,.35,PLAS,(1.15,1.0,.78));m.extr(rect(-7.2,11.75,7.2,12.),fr,0,.2,PLAS,(1.0,.86,.66),back=False)
        for q in(-1,1):
            m.extr(rect(*sorted((q*5.1,q*7.02))[:1],0,*sorted((q*5.1,q*7.02))[1:],1.45),fr,0,.08,GRAN,RG,back=False)
            x,y=G(q*2.72,s*1.75);n=10 if lo else 20;m.lathe(x,y,0,[(.66,0),(.66,1.45),(.60,1.5)],n,GRAN,RG,cap=False);m.lathe(x,y,1.5,[(.57,0),(.54,7.2)],n,PLAS,(1.34,1.3,1.18),smooth=lo,cap=False);m.lathe(x,y,8.7,[(.54,0),(.72,.3),(.72,.9)],n,PLAS,(1.3,1.2,1.),cap=False)
            if not lo:
                for i in range(12):t=i/12*2*math.pi;m.box(x+.56*math.cos(t),y+.56*math.sin(t),1.5,.09,.13,7.1,t,PLAS,(1.34,1.3,1.18))
    f0=(np.array([*G(0,0),0.]),np.array([*G.u,0.]),np.array([0,0,1.]),np.array([*(-G.v),0.]));m.rim(op,f0,-1.,1.,PLAS,(1.28,1.2,1.02),inward=True);m.flat(G.poly(Bx(-7,-1.95,7,1.95)),UP,12.4,CONC,(1.05,.98,.85))
    for s in(-1,1):a,b=(G(s*7,-1.95),G(s*7,1.95)) if s>0 else (G(s*7,1.95),G(s*7,-1.95));gwall(m,a,b,0,12.4,PLAS,C)
    for a,b in((-5.0,-4.62),(-3.42,-2.05),(2.05,3.42),(4.62,7.),(-7.,-4.62)):so.append((G.poly(Bx(a,-2.3,b,2.3)),12.))
    for s in(-1,1):
        q=orient_(G.poly(Bx(min(s*7,s*12.5),-1.55,max(s*7,s*12.5),1.55)));so.append((q,8.))
        for a,b in edges(q):
            fr,L=fr_edge(a,b,0.);K=[(rect(.85,1.6,L-.85,7.3),.16,LACE,(1.22,1.05,.78))] if L>4 else []
            if lo:m.flat(rect(0,0,L,8.1),fr,0,PLAS,C);[m.flat(k[0],fr,.04,LACE,k[3]) for k in K]
            else:m.face(rect(0,0,L,8.1),fr,PLAS,C,K);m.extr(rect(-.3,7.75,L+.3,8.1),fr,0,.3,PLAS,(1.15,1.0,.78),back=False)
            m.extr(rect(-.08,0,L+.08,1.45),fr,0,.08,GRAN,RG,back=False)
        m.flat(q.buffer(.3,join_style='mitre'),UP,8.1,PLAS,(1.15,1.0,.78))
    if not lo:
        for i,u in enumerate((-6.4,-3.3,0,3.3,6.4)):pole(m,*G(u,0),12.4,(2.6,4.6,5.,4.6,2.6)[i],EG if i==3 else RD if i==1 else None,-.5)
        for s in(1,-1):
            for q in(-3.4,3.4):lamp(m,G(q,s*1.3),3.2,.2)
ZX,ZY=-1339.,-617.
def zagh(lo=False):
    """Saad Zaghloul by Mahmoud Mokhtar (from photographs): steps, a bronze frieze of Nile boats, a round drum, four bundles of papyrus tied with five bands, bronze women between them, a stepped cap, and the man facing the bridge"""
    m=M();so=[];x,y=ZX,ZY;GP=(1.05,1.10,.86);bz=(.120,.108,.082);DKZ=(.085,.080,.066);lite=LITE[0];n=10 if lo else 24 if lite else 40
    oct_=lambda w:Polygon([(x+w/2*a,y+w/2*b) for a,b in((1,-.46),(1,.46),(.46,1),(-.46,1),(-1,.46),(-1,-.46),(-.46,-1),(.46,-1))])
    for w,h in((13.4,.32),(11.8,.64),(10.2,.96)):m.prism(oct_(w),0,h,GRAN,GP)
    m.box(x,y,.96,6.9,6.9,1.25,0,GRAN,GP);so.append((oct_(10.2),1.));so.append((Bx(x-3.5,y-3.5,x+3.5,y+3.5),17.))
    SD=[(np.array([a,b,0.]),np.array([-b,a,0.])) for a,b in((1.,0.),(0.,1.),(-1.,0.),(0.,-1.))];up=np.array([0,0,1.]);O=np.array([x,y,0.])
    if not lo:
        for N,U in SD:                                             # a short flight between sloping cheeks on every side
            for k in range(4):c=O+N*(3.45+.18+.32*(3-k)/1.);w=.36;m.box(c[0],c[1],.96,*( (w,2.) if abs(N[0])>.5 else (2.,w)),.30*(k+1),0,GRAN,GP)
            for s in(-1,1):
                fr=(O+N*3.45+U*(s*1.25)-U*.22,N,up,-U);p=Polygon([(0,.96),(1.75,.96),(1.75,1.12),(.25,2.21),(0,2.21)]);m.extr(p,fr,-.44,0,GRAN,GP)
    z=2.21                                                             # the bronze die, leaning in a little
    m.lathe(x,y,z,[(5.9/2*2**.5,0),(5.5/2*2**.5,2.2)],4,PAINT,DKZ,smooth=False,rot=math.pi/4,cap=False);m.box(x,y,z+2.2,5.6,5.6,.12,0,GRAN,GP,bottom=True)
    if not lo:
        for q,(N,U) in enumerate(SD):
            v=up-N*(.2/2.2);v/=np.linalg.norm(v);nn=np.cross(U,v);fr=(O+N*2.95+up*z,U,v,nn);R=[];rg=np.random.default_rng(q+3);LB=tuple(c*1.35 for c in bz)
            if q%2==0:                                                  # feluccas on the river
                for b,(cx,k) in enumerate(((-1.75,.95),(-.2,1.12),(1.55,1.0))):
                    f=-1 if b%2 else 1;P=lambda L:Polygon([(cx+f*a*k,.42+c*k) for a,c in L]);R+=[P([(-.78,.14),(-.62,-.06),(.55,-.06),(.86,.20),(.5,.12)]),P([(-.10,.12),(-.05,.12),(-.12,1.05),(-.16,1.05)]),P([(-.66,.24),(.30,.30),(.62,1.42)]),P([(.36,.22),(.70,.26),(.74,.78)])]
                    for d in(-.45,-.25,.15,.32):R.append(shapely.Point(cx+f*d*k,.42+.24*k).buffer(.055*k,quad_segs=2))
                for h in(.10,.20,.30):t=np.linspace(-2.72,2.72,30 if not lite else 14);w=np.sin(t*7+h*30)*.025;R.append(Polygon(np.r_[np.c_[t,h+w],np.c_[t,h+w-.035][::-1]]))
            else:                                                       # a procession
                for b in range(9):
                    cx=-2.3+b*.575;h=1.62+.10*rg.uniform(-1,1);l=.07*(-1 if b%2 else 1);R+=[Polygon([(cx-.17,.14),(cx+.17,.14),(cx+.13,h*.62),(cx+.17,h*.83),(cx+.05,h*.88),(cx-.05,h*.88),(cx-.17,h*.83),(cx-.13,h*.62)]),shapely.Point(cx+l*.4,h*.95).buffer(.095,quad_segs=2),Polygon([(cx+.12,h*.82),(cx+.17,h*.78),(cx+.30,h*(1.02 if b%3 else .55)),(cx+.25,h*(1.04 if b%3 else .53))])]
                R.append(rect(-2.72,.06,2.72,.13))
            for i,p in enumerate(R):m.extr(p.buffer(0),fr,0,.055+.012*(i%4),PAINT,LB,back=False)
    z=4.53;m.lathe(x,y,z,[(2.66,0),(2.74,.16),(2.74,.42),(2.60,.60),(2.45,.66)],n,GRAN,GP);z=5.19-.02
    # the bundles: eight stems each, swelling at the foot, tied under the closed buds
    Hc=9.3;prof=np.array([(0,.90),(.25,1.02),(.8,1.13),(1.7,1.15),(3.2,1.08),(5.2,1.0),(6.55,.95),(6.62,.99),(7.40,.98),(7.46,.96),(7.75,1.10),(8.15,1.13),(8.8,1.02),(9.3,.93)]);lob=np.array([.05,.09,.10,.10,.10,.10,.10,.015,.015,.10,.11,.11,.10,.09])
    for sx in(-1,1):
        for sy in(-1,1):
            X,Y=x+sx*1.19,y+sy*1.19
            if lo:m.lathe(X,Y,z,[(1.0,0),(1.1,1.2),(.93,6.5),(.96,7.4),(1.08,8.),(.9,Hc)],8,GRAN,GP,cap=False);continue
            def fn(U_,T_):
                h=T_*Hc;r=np.interp(h,prof[:,0],prof[:,1]);k=np.interp(h,prof[:,0],lob);a=U_*2*math.pi+.3927;w=np.abs(np.cos(4*a));r=r*(1-k+k*np.sqrt(np.clip(1-(1-w)**2,0,1))*1.05);return np.stack([X+r*np.cos(a),Y+r*np.sin(a),z+h],-1)
            m.surf(fn,32 if lite else 64,prof[:,0]/Hc if not lite else prof[[0,2,4,6,7,8,9,11,13],0]/Hc,GRAN,GP)
            for i in range(5):h=6.64+i*.155;m.lathe(X,Y,z+h,[(.965,0),(1.045,.035),(1.045,.095),(.965,.13)],16 if lite else 28,GRAN,GP,cap=False) if not(lite and i%2) else None
    if not lo:                                                          # stone behind, and a bronze woman standing in each gap
        m.box(x,y,z,2.5,2.5,Hc,0,GRAN,(.80,.70,.62))
        for q,(N,U) in enumerate(SD):
            fr=(O+N*2.10+up*z,U,up,N);m.extr(rect(-.62,0,.62,3.0),fr,-.6,0,GRAN,GP,back=False);g=1 if q%2 else -1
            for r0,sy_,cx,cz,h,e in((.27,.55,0,.12,1.75,0),):
                def gown(U_,T_):a=-U_*2*math.pi;rr=np.interp(T_,[0,.08,.45,.62,.80,.93,1.],[.31,.29,.26,.215,.29,.25,.09]);p=np.stack([rr*np.cos(a),rr*.62*np.sin(a)],-1);return O+N*2.16+up*(z+.10)+U*p[...,:1]+N*p[...,1:]+up*(T_*2.18)[...,None]
                m.surf(gown,12 if lite else 20,9,PAINT,bz)
            def ball(U_,T_,c=(0.,2.42),r=(.125,.165)):a=-U_*2*math.pi;b=(T_-.5)*math.pi*.998;return O+N*2.18+up*(z+.10+c[1])+U*(r[0]*np.cos(b)*np.cos(a))[...,None]+N*(r[0]*np.cos(b)*np.sin(a))[...,None]+up*(r[1]*np.sin(b))[...,None]
            m.surf(ball,10,6,PAINT,bz);m.surf(lambda U_,T_:ball(U_,T_,(-.0,2.38),(.165,.20))-N*.05,10,5,PAINT,DKZ)
            for pts in(((g*.27,2.02),(g*.43,1.70),(g*.45,2.35)),((-g*.27,2.02),(-g*.36,1.45),(-g*.33,1.02))):
                for (a,b),(c,d) in zip(pts[:-1],pts[1:]):
                    A_=O+N*2.24+U*a+up*(z+.1+b);B_=O+N*2.26+U*c+up*(z+.1+d);D=(B_-A_)/np.linalg.norm(B_-A_);E1=np.cross(D,N);E1/=np.linalg.norm(E1);m.surf(lambda U_,T_:A_+(B_-A_)*T_[...,None]+(E1*np.cos(U_*2*math.pi)[...,None]+np.cross(D,E1)*np.sin(U_*2*math.pi)[...,None])*(.075-.025*T_)[...,None],7,1,PAINT,bz)
            m.box(*(O+N*2.24)[:2],z,.75 if abs(N[1])>.5 else .5,.5 if abs(N[1])>.5 else .75,.10,0,PAINT,bz)
    z+=Hc
    for s in(-1,1):                                                     # the cap: a split block, then three set-backs
        for t in(-1,1):m.box(x+s*1.21,y+t*1.21,z,2.36,2.36,.32,0,GRAN,GP,bottom=True)
    m.box(x,y,z+.32,4.80,4.80,1.15,0,GRAN,GP,bottom=True);m.box(x,y,z+1.47,4.1,4.1,.22,0,GRAN,GP);m.box(x,y,z+1.69,3.5,3.5,.70,0,GRAN,GP);m.box(x,y,z+2.39,3.2,3.2,.24,0,GRAN,GP);z+=2.63
    import sys as _s;_s.path.insert(0,'.');import zagh_body as ZB;k=3.02;Q=np.array([[0,1.,0],[-1.,0,0],[0,0,1.]])      # his right is south, he looks east
    for nm,v,nr,f in ZB.parts(.10 if lo else .42 if lite else 1.,.08 if lo else .30 if lite else 1.):m.add((v+np.array([.06,.13,.0]))*k@Q.T+np.array([x,y,z]),nr@Q.T,f,PAINT,bz)
    return m,so,(x,y),0.
def shawqi(lo=False):
    """the poet Ahmed Shawqi, seated, on a granite block in the garden north of the bridge"""
    m=M();x,y=-1302.,-475.5;lite=LITE[0];bz=(.105,.098,.078);GP=(1.10,1.02,.88);m.box(x,y,0,3.1,3.7,.22,0,GRAN,GP);m.box(x,y,.22,2.0,2.7,1.05,0,GRAN,GP);m.box(x,y,1.27,1.75,2.35,.14,0,PAINT,bz)
    import sys as _s;_s.path.insert(0,'.');import shawqi_body as SB;k=1.75;Q=np.array([[-1.,0,0],[0,-1.,0],[0,0,1.]])     # he looks south, down the garden
    for nm,v,nr,f in SB.parts(.06 if lo else .30 if lite else .8,.06 if lo else .25 if lite else .9):m.add((v+np.array([0,-.22,0]))*k@Q.T+np.array([x,y,1.41]),nr@Q.T,f,PAINT,bz)
    return m,[(Bx(x-1.5,y-1.8,x+1.5,y+1.8),3.6)],(x,y),0.
def arts(lo=False):
    m=M();so=[];museum(m,so,lo);palace(m,so,lo);library(m,so,lo);pavilion(m,so,lo);gateway(m,so,lo)
    for k in range(len(m.A)):   # smooth stone-coloured cladding in slabs, not the rough plaster of the clubs
        a=np.array(m.A[k]);w=a[:,0]==PLAS
        if w.any():a[w,1:4]*=np.array([.98,.90,.77]);a[w,0]=PAVE;m.A[k]=a
    # small mosque among the trees between the museum and the Opera
    q=Fr((-1617,-612),(.96,-.26)).poly(Bx(-6,-6,6,6));pav(m,so,q,5.4,lo,col=(1.2,1.12,.98),bay=3.4,style='arc',seed=3,lit=True);minaret(m,-1624.5,-606.,0,17.,1.25,'mamluk',0.,STONE,(1.2,.98,.86),top='bulb',lo=lo);so.append((shapely.Point(-1624.5,-606).buffer(1.6),17.))
    p,_=poly_at(-1452,-563);pav(m,so,p,4.6,lo,col=WHT,style='win',seed=1452%89)
    return m,so,(-1490.,-615.),0.
def artsw(lo=False):
    m=M();so=[];ST=(1.24,1.16,.98)
    # the domed hall by the bridge road: stone pilasters, two rows of wide windows over carved aprons, a three-arched porch, a lantern dome with petals, the stepped stair tower
    p,_=poly_at(-1737,-820);p=orient_(p.simplify(.3));H=12.4
    def k(n,L):
        if L<5:return []
        if 24<L<30 and n[0]>.9:
            c=L/2;return [(arch(c+d,2.7,.05,5.4,'pointed',8),1.6,PLAS,(1.,.92,.78),[(rect(c+d-.9,.1,c+d+.9,3.4),.1,GLASS)]) for d in(-3.6,0,3.6)]+[grille(c+d,7.3,2.6,2.6) for d in(-3.6,0,3.6)]+[grille(c+s*d,y,1.6,h) for s in(-1,1) for d in(8.2,11.2) for y,h in((1.4,3.4),(7.,3.))]
        c=max(1,round(L/6.2));s=L/c;return [grille((j+.5)*s,y,min(3.2,s*.55),2.3) for j in range(c) for y in(1.7,7.2)]+[(rect((j+.5)*s-1.4,5.0,(j+.5)*s+1.4,5.9),.1,LACE,(.95,.88,.74)) for j in range(c)]
    cart(m,p,H,lo,k,ST,mat=PAVE,solid=so)
    if not lo:
        for a,b in edges(p):
            fr,L=fr_edge(a,b,0.);c=max(1,round(L/6.2))
            for j in range(c+1):x=min(L-.45,max(.45,j*L/c));m.extr(rect(x-.42,0,x+.42,H-.9),fr,0,.24,PAVE,ST,back=False) if L>5 and not(24<L<30 and fr[3][0]>.9 and 3<x<L-3) else None
        a,b=[e for e in edges(p) if 24<np.hypot(*(np.array(e[1])-e[0]))<30 and fr_edge(*e)[0][3][0]>.9][0];fr,L=fr_edge(a,b,0.)
        for d in(-5.4,-1.8,1.8,5.4):q=fr[0]+fr[1]*(L/2+d)+fr[3]*.35;m.lathe(q[0],q[1],0,[(.55,0),(.5,.4),(.42,4.2),(.6,4.6),(.6,5.1)],10,PAVE,ST,cap=False)
    x,y=-1730.,-810.;n=18 if lo else 44
    m.lathe(x,y,11.7,[(17.2,0),(17.2,1.4),(15.4,1.5)],n,PLAS,ST,cap=False);m.lathe(x,y,13.1,[(13.9,0),(13.9,2.2)],n,GLASS,cap=False)
    if not lo:
        for i in range(30):a=i/30*2*math.pi;m.box(x+14.1*math.cos(a),y+14.1*math.sin(a),13.1,.8,.6,2.3,a,PLAS,ST)
    m.lathe(x,y,15.3,[(15.1,0),(15.6,.5),(15.6,1.7),(14.9,3.4),(12.8,5.0),(9.,6.4),(8.7,6.8),(4.8,7.7),(.01,8.3)],n,PLAS,(1.45,1.42,1.36),cap=False)
    if not lo:
        for i in range(12):a=i/12*2*math.pi;ca,sa=math.cos(a),math.sin(a);v=lambda r,w,z:(x+r*ca-w*sa,y+r*sa+w*ca,15.3+z);m.add([v(4.2,-.4,8.0),v(4.2,.4,8.0),v(8.5,1.4,7.0),v(8.5,-1.4,7.0)],(ca*.25,sa*.25,.97),[[0,2,1],[0,3,2]],PLAS,(.80,.76,.70))
    for i,(w,h) in enumerate(((9.,14.),(7.6,18.),(6.2,22.),(4.8,25.5),(3.2,28.))):
        m.box(-1757.+i*.7,-852.5+i*.5,0 if i==0 else h-5,w,w,h if i==0 else 5,.60,STONE,(1.15,.92,.70))
        if not lo:m.box(-1757.+i*.7,-852.5+i*.5,h-2.6,w+.12,.8,1.5,.60,GLASS);m.box(-1757.+i*.7,-852.5+i*.5,h-2.6,.8,w+.12,1.5,.60,GLASS)
    so.append((shapely.Point(-1757,-852.5).buffer(5.6,quad_segs=3),20.))
    # Hanager Arts Centre: low glazed front between white piers under a dark fascia, a pale pitched roof
    p,_=poly_at(-1780,-596);p=orient_(p.simplify(.3));E_=max((e for e in edges(p) if fr_edge(*e)[0][3][1]<-.8),key=lambda e:np.hypot(*(np.array(e[1])-e[0])));WH=(1.45,1.62,2.0);DK=(.060,.062,.062)
    for a,b in edges(p):
        fr,L=fr_edge(a,b,0.);n=max(1,round(L/4.4));s=L/n;K=[(rect((j+.5)*s-s*.39,.15,(j+.5)*s+s*.39,3.3),.3,CURT,(1.6,1.6,1.4)) for j in range(n)] if L>6 else []
        if lo:m.flat(rect(0,0,L,3.5),fr,0,PLAS,WH);[m.flat(q[0],fr,.04,CURT) for q in K]
        else:
            m.face(rect(0,0,L,3.5),fr,PLAS,WH,K)
            for j in range(n if L>6 else 0):
                c=(j+.5)*s;br=shapely.union_all([rect(c-s*.39,.15,c+s*.39,.3),rect(c-s*.39,2.55,c+s*.39,2.65),rect(c-s*.39,1.,c+s*.39,1.08),*[rect(c+d*s*.39-.05,.15,c+d*s*.39+.05,3.3) for d in(-.95,-.4,0,.4,.95)]]);m.flat(br,fr,-.24,PAINT,(.80,.77,.66))
        m.extr(rect(-.5,3.5,L+.5,4.7),fr,0,.5,PAINT,DK)
        if not lo and np.allclose(a,E_[0]) and np.allclose(b,E_[1]):label(m,'مركز الهناجر للفنون',.72,(fr[0]+fr[3]*.5,*fr[1:]),L/2,3.75,.05,PAINT,(.80,.74,.50))
    so.append((p,4.7));fr,hl,hw=rot_rect(p);q=p.buffer(.5,join_style='mitre');m.flat(q,UP,4.7,RIB,(.78,.76,.70));r=fr.poly(Bx(-hl*.86,-3.5,hl*.86,3.5)).intersection(p.buffer(-1.5));m.prism(r,4.6,5.9,PLAS,WH,tmat=RIB)
    # offices along the west road: a shaded walk of concrete fins below, a long row of small arched windows above
    p,_=poly_at(-1727,-688);p=orient_(p.simplify(.4))
    def ko(n,L):
        if L<5:return []
        c=max(1,round(L/3.4));s=L/c;return [(arch((j+.5)*s,s*.62,5.1,2.0,'seg',5),.25,GLASS) for j in range(c)]+[(rect((j+.5)*s-s*.38,.1,(j+.5)*s+s*.38,3.2),.5,GLASS if j%3 else WOOD,W3) for j in range(c)]
    cart(m,p,8.6,lo,ko,(1.18,1.10,.94),solid=so,out=.14)
    for a,b in edges(p):
        fr,L=fr_edge(a,b,0.)
        if L>60 and fr[3][0]>0:
            m.extr(rect(1,3.6,L-1,3.9),fr,0,1.9,CONC,(1.4,1.35,1.2))
            if not lo:
                for j in range(int(L/3.4)):m.extr(rect(1+j*3.4,3.1,1.25+j*3.4,4.5),fr,0,2.1,CONC,(1.4,1.35,1.2),back=False)
            for j in range(int(L/6.8)+1):q=fr[0]+fr[1]*(1.2+j*6.8)+fr[3]*1.75;m.box(q[0],q[1],0,.3,.3,3.6,0,CONC,(1.4,1.35,1.2));so.append((shapely.Point(q[:2]).buffer(.2,quad_segs=1),3.6))
    # creativity centre: white blocks, slit windows, a round bay of dark glass, a canopy
    p,_=poly_at(-1898,-584);pav(m,so,p,11.6,lo,col=WHT,style='win',bay=5.2,ww=.16,wh=.40,seed=(1902)%89,lit=True);n=12 if lo else 26;X,Y=-1874.2,-598.;m.lathe(X,Y,0,[(3.1,0),(3.1,8.6)],n,CURT,(1.2,1.1,1.),cap=False);m.lathe(X,Y,8.6,[(3.1,0),(3.5,.1),(3.5,3.),(.02,3.)],n,PLAS,WHT,cap=False);so.append((shapely.Point(X,Y).buffer(3.2,quad_segs=3),11.));m.box(-1871.,-587.5,3.3,5.,9.,.9,-.07,PLAS,WHT,bottom=True)
    for s in(-1,1):m.box(-1869.2,-587.5+s*3.6,0,.35,.35,3.3,0,PLAS,WHT);so.append((shapely.Point(-1869.2,-587.5+s*3.6).buffer(.3,quad_segs=1),3.3))
    if not lo:
        a,b=max(edges(p),key=lambda e:fr_edge(*e)[0][3][0]*np.hypot(*(np.array(e[1])-e[0])));fr,L=fr_edge((-1868.45,-592.),(-1868.45,-583.),0.);label(m,'مركز الإبداع الفني',.62,fr,L/2,3.45,.06)
    for X,Y,h,st,c in((-1823,-588,8.,'strip',(1.14,1.08,.96)),(-1843,-578,5.,'win',(1.14,1.08,.96)),(-1744,-601,5.,'win',(1.14,1.08,.96)),(-1730,-605,5.6,'win',(1.14,1.08,.96)),(-1663,-572,6.,'win',WHT)):
        q,_=poly_at(X,Y);pav(m,so,q,h,lo,col=c,style=st,seed=int(-X)%89)
    return m,so,(-1790.,-690.),0.
