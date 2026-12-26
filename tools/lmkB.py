def LK(L,H,D):return []
F0=lambda x,y:0.
NEARB=[]
def wall_run(m,so,c,closed,lo,h=10.5,th=2.6,col=(.96,.91,.83),mer='round',road=None,step=9,gate_h=7.4):
    c=np.array(c,float);P=[]
    if closed:c=np.vstack([c,c[:1]])
    for a,b in zip(c[:-1],c[1:]):
        k=max(1,int(np.hypot(*(b-a))/(step*3 if lo else step)));P+=[a+(b-a)*i/k for i in range(k)]
    P.append(c[-1]);
    for a,b in zip(P[:-1],P[1:]):
        sg=shapely.LineString([a,b]);fr,Ls=fr_edge(a,b,-.5)
        if Ls<.3:continue
        gate=road is not None and road.intersects(sg.buffer(1.4));S=rect(0,0,Ls,h+.5);ops=None
        if gate:
            gx=road.intersection(sg.buffer(1.4));cx=sg.project(gx.centroid);w=min(Ls-1.2,5.2)
            if w<2.2:continue
            ops=arch(min(max(cx,w/2+.4),Ls-w/2-.4),w,-1,gate_h,'round',9)
        S2=S.difference(ops) if ops is not None else S;K=[] if lo or ops is not None or Ls<3 else [(rect(Ls*.5-.12,h-4,Ls*.5+.12,h-2.4),.5,GLASS)]
        m.face(S2,fr,STONE,col,K);m.flat(S2,fr,-th,STONE,col,True)
        if ops is not None:m.rim(ops,fr,-th,0,STONE,inward=True)
        o,u,v,n=fr;B=lambda x0,x1,y0,y1:af.affine_transform(Bx(x0,y0,x1,y1),[u[0],n[0],u[1],n[1],o[0],o[1]]);m.flat(B(0,Ls,-th,0),UP,h,STONE,(.85,.80,.72))
        if not lo:merlons(m,[(a,b)],h,mer,1.15,1.4,.55,STONE,col)
        s=B(0,Ls,-th,0)
        if ops is not None:s=s.difference(B(ops.bounds[0],ops.bounds[2],-9,9))
        so+=[(q,h) for q in polys(s)]
def gate2(m,so,ctr,d,lo,kind='round',pw=4.8,tw=7.6,dep=13.,H=20.,z=0.,col=(1,.95,.87)):
    """city gate: two towers and an arched passage. d = direction pointing out of the city"""
    F=Fr(ctr,d);a=pw/2
    for s in(-1,1):
        c0,c1=sorted((s*a,s*(a+tw)));body=Bx(-dep*.55,c0,dep*.45-(tw/2 if kind=='round' else 0),c1)
        if kind=='round':body=body.union(shapely.Point(dep*.45-tw/2,s*(a+tw/2)).buffer(tw/2,8))
        p=F.poly(body).simplify(.05);
        for e in edges(p):
            fr,L=fr_edge(*e,z);m.face(rect(0,0,L,H),fr,STONE,col,[] if lo or L<2.5 else [(rect(L/2-.14,H*.62,L/2+.14,H*.62+1.8),.5,GLASS)])
        m.flat(p,UP,z+H,STONE,(.88,.83,.75));so.append((p,H))
        if not lo:cornice(m,p,z+H*.58,((0,0),(.18,.1),(.18,.4),(0,.5)),STONE,col);merlons(m,p,z+H,'round' if kind=='round' else 'step',1.3,1.7,.5,STONE,col,inset=0)
    for x0,x1 in((-dep*.55,dep*.10),):
        A=F(x1,-a);B=F(x1,a);fr,L=fr_edge(A,B,z);o=arch(L/2,pw*.86,0,8.6,'round',12);S=rect(0,0,L,H-2.);S2=S.difference(o);m.flat(S2,fr,0,STONE,col);m.rim(o,fr,-(x1-x0),0,STONE,col,inward=True);m.flat(S2,fr,-(x1-x0),STONE,col,True);m.flat(F.poly(Bx(x0,-a,x1,a)),UP,z+H-2.,STONE)
        if not lo:
            for i,k in enumerate((.35,.75)):m.extr(arch(L/2,pw*.86+.5+k,0,8.9+k*.6,'round',12).difference(arch(L/2,pw*.86+.1+k-.3,-1,9.7+k*.6-.3,'round',12)).intersection(rect(0,0,L,99)),fr,0,.12+.1*i,STONE,col,back=False)
            merlons(m,[(A,B)],z+H-2,'step',1.2,1.5,.5,STONE,col)
    return F
# ------------------------------------------------------------------ Al-Azhar, with Abu al-Dahab beside it
def azhar(lo=False):
    m=M();so=[];p=orient_(WAYG['El Azhar Mosque'][0].simplify(1.6));z=.1;Q=unit((2064,-293),(2137,-343));F=Fr(((2064+2014)/2,(-293-365)/2),Q);C=(1.06,1.02,.95)
    court=F.poly(Bx(24,-23.5,57.,23.5));gate=F(0,-1.)
    def kids(L,H,D):
        n=max(1,int(L/4.6));K=[]
        for i in range(n):
            x=(i+.5)*L/n
            if any(abs(x-d[0])<4.2 for d in D):continue
            K.append((stal(x,2.5,1.2,H*.72),.32,STONE,(.95,.92,.86),[win('rect',x,1.8,1.2,2.0,.3),win('pointed',x,5.0,1.1,2.1,.3)]))
        return K
    hypo(m,so,p,court,z,11.,dict(col=C,kids=kids,doors=[(gate,3.2,5.4),(F(60,-52),3.,5.),(F(60,44),3.,5.)],bay=4.3,pier=.6,ath=.65,rise=.80,rows=3,qrows=8,qibla=Q,sp=5.6,colm=.24,kind='keel',mer='step',mw=1.25,mh=1.9,amat=PLAS,acol=(1.22,1.18,1.10),floor=(1.18,1.16,1.12),carpet=(.30,.075,.06)),lo)
    if not lo:   # carved roundels and keel panels above the court arches
        for a,b in edges(court):
            fr,L=fr_edge(b,a,z);n=max(1,round(L/4.3))
            for i in range(n):
                x=(i+.5)*L/n;m.extr(circ(x,9.0,.55,16).difference(circ(x,9.0,.36,16)),fr,0,.09,PLAS,(1.3,1.26,1.18),back=False)
                if i:m.extr(arch(i*L/n,1.1,6.7,2.2,'keel',5).difference(arch(i*L/n,.75,6.85,1.8,'keel',5)),fr,0,.09,PLAS,(1.3,1.26,1.18),back=False)
    # main gate block with twin arches
    a,b=F(0,-12),F(0,10);fr,L=fr_edge(b,a,z)
    if fr[3][:2]@Q>0:fr,L=fr_edge(a,b,z)
    if not lo:
        o,u,v,n=fr;S=rect(0,0,L,14.5);ops=[arch(L/2+s*3.4,3.6,0,7.2,'round',10) for s in(-1,1)];K=[(o_,.9,GLASS) for o_ in ops]+[(rect(1,8.6,L-1,10.),.12,ABLQ),(rect(1,11.,L-1,12.4),.12,FAI,(.8,1.,.9))];S=S.difference(ops[0]);m.face(S,(o+n*.9,u,v,n),STONE,(1.08,1.,.88),K[1:]);m.rim(ops[0],(o+n*.9,u,v,n),-.95,0,STONE,inward=True);m.rim(rect(0,0,L,14.5),(o+n*.9,u,v,n),-2.4,0,STONE,(1.08,1.,.88));m.flat(rect(0,10.5,L,14.5),(o+n*.9,u,v,n),-2.4,STONE,W3,True);merlons(m,[(o[:2]+n[:2]*.9,(o+u*L)[:2]+n[:2]*.9)],z+14.5,'fleur',1.1,1.5,.35)
    for u,v,H,w,t in((9.,-14.,40.,3.8,'bulb'),(13.,10.,46.,4.0,'bulb'),(17.,18.,52.,5.2,'double')):minaret(m,*F(u,v),z,H,w,'mamluk',F.a,STONE,(1.05,1.,.92),lo=lo,top=t)
    for u,v in((92,-54),(84,38)):minaret(m,*F(u,v),z,34.,3.2,'ottoman',F.a,STONE,(1.05,1.,.92),lo=lo)
    dome(m,*F(10,25),z+10.6,5.6,'mamluk',FAI,drum=.6,nw=12,dmat=STONE,hk=1.1,lo=lo);dome(m,*F(59,0),z+10.4,3.4,'mamluk',PLAS,(1.2,1.16,1.1),drum=.7,nw=10,ribs=20,lo=lo);dome(m,*F(92,30),z+10.4,3.6,'mamluk',STONE,drum=.6,nw=10,ribs=22,hk=1.2,lo=lo);dome(m,*F(88,0),z+10.4,3.0,'mamluk',PLAS,(1.2,1.16,1.1),drum=.5,nw=8,lo=lo)
    # Abu al-Dahab: one broad stone dome on a square, galleries round it
    g=RELG[15921523].minimum_rotated_rectangle.buffer(-.2);E=edges(orient_(g));H=9.6
    def k2(i,L,H,a,b):return [(arch((j+.5)*L/6,2.6,.8,5.4,'round',9),.35,STONE,(.94,.9,.84),[win('round',(j+.5)*L/6,1.3,1.6,3.9,.3)]) for j in range(6)]
    solid_body(m,orient_(g),z,H,k2,STONE,(1.02,.96,.86),('fleur',1.,1.3),lo);G=Fr(g.centroid.coords[0],unit(*E[0]));m.prism(G.poly(Bx(-9.6,-9.6,9.6,9.6)),z+H-1,z+H+4.5,STONE,(1.02,.96,.86));m.lathe(*G(0,0),z+H+4.5,[(9.7,0),(9.4,3.4)],16,STONE,(1.02,.96,.86),smooth=False);dome(m,*G(0,0),z+H+7.9,8.6,'mamluk',STONE,(1.02,.96,.86),drum=.25,nw=16,hk=.92,lo=lo);so.append((g,18))
    q=G(min(14,abs(G.inv(E[0][0])[0])-3),-abs(G.inv(E[0][0])[1])+3);minaret(m,*q,z,31.,4.6,'mamluk',G.a,STONE,(1.02,.96,.86),lo=lo,top='bulb')
    return m,so,p.centroid.coords[0],0.,[p.buffer(1.2),g.buffer(1.2)]
orient_=lambda p:shapely.geometry.polygon.orient(p,1)
def hussein(lo=False):
    m=M();p=orient_(WAYG['Hussein Mosque'][0].minimum_rotated_rectangle);z=.1;H=15.;C=(1.0,.93,.82);so=[(p,H)];E=edges(p)
    def kids(i,L,H,a,b):
        n=max(3,int(L/6.));K=[]
        for j in range(n):
            x=(j+.5)*L/n;d=j in((n-1)//2,) or (L>70 and j in(1,n-2));w=3.4
            K.append((arch(x,w,.2 if d else 1.,11.2 if d else 10.4,'pointed',10),.55,STONE,(.95,.9,.84),[(arch(x,2.2,.25,4.6,'flat'),.3,WOOD),win('pointed',x,5.6,2.0,4.4,.3)] if d else [win('rect',x,1.6,1.7,2.6,.3),win('pointed',x-.72,5.4,.95,3.4,.3),win('pointed',x+.72,5.4,.95,3.4,.3)]))
        return K+[(rect(.4,H*.86,L-.4,H*.90),.10,ABLQ)]
    solid_body(m,p,z,H,kids,STONE,C,('fleur',1.3,1.8),lo)
    w=[V2(a) for a,_ in E];s=sorted(w,key=lambda q:q[1]);cen=V2(p.centroid.coords[0]);F=Fr(cen,unit(*E[0]))
    for q,H2,st in((s[0],62.,'ottoman'),(s[1],36.,'mamluk'),(s[3],40.,'ottoman')):
        q=q+(cen-q)/np.hypot(*(cen-q))*4.6;minaret(m,*q,z,H2,4.6,st,F.a,STONE,C,lo=lo)
    c=cen+np.array([-6.,-22.]);m.lathe(*c,z+H-1,[(8.,0),(8.,3.)],8,STONE,C,smooth=False,rot=F.a+math.pi/8);dome(m,*c,z+H+2,7.0,'mamluk',LEAD,drum=.5,nw=16,dmat=STONE,col=(1.0,1.03,1.0),ribs=0,hk=1.12,lo=lo)
    for v in(4,20):
        c=cen+np.array([4+v*.35,v*1.0]);m.prism(shapely.Point(c).buffer(4.2,4),z+H-1,z+H+1.6,STONE,C);dome(m,*c,z+H+1.6,3.6,'mamluk',STONE,C,drum=.3,nw=8,lo=lo)
    return m,so,tuple(cen),0.,[p.buffer(1.2)]
def hakim(lo=False):
    m=M();so=[];g=polys(RELG[445498])[0];z=.1;Q=unit((2179,700),(2277,614));ho=Polygon(g.interiors[0]).minimum_rotated_rectangle;F=Fr(ho.centroid.coords[0],Q);us=[F.inv(p) for p in ho.exterior.coords[:4]];U=max(u for u,_ in us);V=max(v for _,v in us);w=[F.inv(p) for p in ((2112,596),(2179,700),(2277,614),(2196,523))];u0=(w[0][0]+w[1][0])/2;u1=(w[2][0]+w[3][0])/2;v0=(w[0][1]+w[3][1])/2;v1=(w[1][1]+w[2][1])/2
    o=orient_(F.poly(Bx(u0,v0,u1,v1)));C=(1.12,1.09,1.02);kid=plain_kids(6.6,.62,1.1,1.8,'pointed',.4)
    hypo(m,so,o,F.poly(Bx(-U,-V,U,V)),z,11.,dict(col=C,kids=kid,doors=[(F(u0,(v0+v1)/2),3.6,5.6),(F(u0,v0+22),2.8,4.6),(F(u0,v1-22),2.8,4.6)],bay=5.6,pier=1.5,ath=1.2,rise=.82,rows=2,qrows=4,qibla=Q,sp=5.4,mer='step',mw=1.4,mh=1.8,amat=STONE,acol=C,floor=(1.22,1.21,1.18),carpet=(.5,.45,.38)),lo)
    # projecting porch and the two minarets in their square casings
    pc=F(u0,(v0+v1)/2);a,b=F(u0,(v0+v1)/2+7.8),F(u0,(v0+v1)/2-7.8);fr,L=fr_edge(a,b,z)
    if fr[3][:2]@Q>0:fr,L=fr_edge(b,a,z)
    o_,u,v,n=fr;fr2=(o_+n*5.5,u,v,n);K=[] if lo else [(arch(L/2+s*5.4,2.2,1.4,4.4,'keel',6),.35,STONE,(.95,.9,.82)) for s in(-1,1)]+[(rect(.5,8.6,L-.5,9.4),.1,STONE,(.85,.8,.72))];dr=arch(L/2,3.4,0,6.2,'pointed',9);m.face(rect(0,0,L,12.4).difference(dr),fr2,STONE,C,K);m.rim(dr,fr2,-5.6,0,STONE,C,inward=True);m.rim(rect(0,0,L,12.4),fr2,-5.6,0,STONE,C)
    if not lo:merlons(m,[(fr2[0][:2],(fr2[0]+u*L)[:2])],z+12.4,'step',1.4,1.8,.4,STONE,C)
    for s in(-1,1):
        q=af.affine_transform(Bx(L/2+s*4.75-3.05,-.0,L/2+s*4.75+3.05,5.5),[u[0],n[0],u[1],n[1],o_[0],o_[1]]);so.append((q,12))
    for vv in(v0+3.,v1-3.):
        c=F(u0+1.,vv);R=8.6;q=Fr(c,Q).poly(Bx(-R,-R,R,R));
        for a,b in edges(q):
            fr,L=fr_edge(a,b,z);m.face(rect(0,0,L,12.5),fr,STONE,C,[] if lo else [(rect(1.,9.,L-1,9.9),.10,STONE,(.85,.8,.72))])
        m.flat(q,UP,z+12.5,STONE,C);q2=Fr(c,Q).poly(Bx(-R*.68,-R*.68,R*.68,R*.68));m.prism(q2,z+12.5,z+20.,STONE,C);so.append((q,14))
        if not lo:merlons(m,q,z+12.5,'step',1.4,1.8,.4,STONE,C);merlons(m,q2,z+20,'step',1.2,1.4,.35,STONE,C)
        niche8(m,*c,z+20,3.3,8.,8,STONE,C,lo=lo);zf=balcony(m,*c,z+28,3.2,8,1.35,STONE,C,lo=lo);niche8(m,*c,zf,2.3,5.4,8,STONE,C,lo=lo,kind='pointed');m.lathe(*c,zf+5.4,[(2.3,0),(3.0,.7),(3.0,1.),(2.2,1.)],8,STONE,C,smooth=False);dome(m,*c,zf+6.4,2.2,'mamluk',STONE,C,drum=.2,nw=0,ribs=14,hk=1.35,lo=lo)
    dome(m,*F(u1-7,0),z+10.6,4.2,'mamluk',STONE,C,drum=.6,nw=12,lo=lo)
    return m,so,o.centroid.coords[0],0.,[o.buffer(1.5),shapely.Point(F(u0-3,(v0+v1)/2)).buffer(8)]
def amr(lo=False):
    m=M();so=[];g=polys(RELG[1399806])[0];z=.1;o=orient_(Polygon(g.exterior).simplify(2.5));c=Polygon(g.interiors[0]).minimum_rotated_rectangle;Q=unit((-775,-4236),(-678,-4307)) if False else np.array([.63,-.777]);E=edges(o);mid=[(V2(a)+V2(b))/2 for a,b in E]
    nw=min(mid,key=lambda p:p@Q);C=(1.2,1.12,.98);kid=lambda L,H,D:[(arch((i+.5)*L/int(max(1,L/5.4)),2.2,1.2,6.4,'pointed',7),.3,PLAS,(1.05,.97,.85),[win('pointed',(i+.5)*L/int(max(1,L/5.4)),3.4,1.1,2.6,.3)]) for i in range(int(max(1,L/5.4))) if all(abs((i+.5)*L/int(max(1,L/5.4))-d[0])>3.6 for d in D)]
    d=[(tuple(nw+np.array([-Q[1],Q[0]])*k),3.,5.) for k in(-22,0,22)]
    hypo(m,so,o,orient_(c),z,9.6,dict(mat=PLAS,col=C,kids=kid,doors=d,bay=4.8,pier=.6,ath=.6,rise=.84,rows=4,qrows=7,qibla=Q,sp=5.4,colm=.25,kind='round',mer='step',mw=1.3,mh=1.6,amat=PLAS,acol=(1.25,1.2,1.1),floor=(1.2,1.19,1.16),carpet=(.1,.28,.16)),lo)
    k=c.centroid.coords[0];m.lathe(*k,z,[(4.2,0),(4.2,.4)],8,MARB,smooth=False);[m.lathe(k[0]+3.4*math.cos(i*math.pi/4),k[1]+3.4*math.sin(i*math.pi/4),z+.4,[(.2,0),(.15,.3),(.15,3.4),(.3,3.8)],8,MARB,cap=False) for i in range(8)];dome(m,*k,z+4.6,3.6,'mamluk',WOOD,(1.5,1.3,1.1),drum=.15,nw=0,lo=lo);m.lathe(*k,z+4.1,[(4.3,0),(4.4,.5),(3.6,.6)],8,WOOD,smooth=False)
    q=min((V2(a) for a,_ in E),key=lambda p:p@Q);q=q+(V2(k)-q)*.09;minaret(m,*q,z,34.,4.0,'mamluk',math.atan2(Q[1],Q[0]),PLAS,C,lo=lo)
    return m,so,o.centroid.coords[0],0.,[o.buffer(1.2)]
def muizz(lo=False):
    m=M();so=[];z=.1;E_=np.array([.92,-.38]);clr=[]
    def one(g,H,col,bay,lv,mer=('step',1.5,1.9),small=False,portal_at=None):
        o=orient_(Polygon(polys(g)[0].exterior).simplify(1.2));h=[orient_(Polygon(r).simplify(.6)) for r in polys(g)[0].interiors if Polygon(r).area>40];ct=h[0] if h else None
        def kids(i,L,H,a,b):
            if portal_at is not None and shapely.LineString([a,b]).distance(shapely.Point(portal_at))<1.5:return [k for k in mamluk_kids(L,H,bay,lv,tall=.84) if k[0].distance(shapely.Point(shapely.LineString([a,b]).project(shapely.Point(portal_at)),H/2))>5]
            return mamluk_kids(L,H,bay,lv,tall=.84) if L>4 else []
        solid_body(m,o,z,H,kids,STONE,col,mer,lo,court=ct)
        if ct is not None:
            m.flat(ct,UP,z+.15,PAVE)
            for a,b in edges(ct):
                fr,L=fr_edge(b,a,z);m.face(rect(0,0,L,H-.8),fr,STONE,col,[] if lo else [(arch(L/2,min(L*.6,9.),.2,H*.74,'pointed',10),3.,STONE,(.7,.66,.6))])
        if portal_at is not None:
            for a,b in edges(o):
                ln=shapely.LineString([a,b])
                if ln.distance(shapely.Point(portal_at))<1.5:fr,L=fr_edge(a,b,z);portal(m,fr,L,ln.project(shapely.Point(portal_at)),7.6,min(H*.98,19.),style='stal',proj=.25,dw=2.,dh=3.6,col=col);break
        so.append((o,H));clr.append(o.buffer(.6));return o
    C1=(1.0,.94,.84);q=one(RELG[16842646],20.,C1,5.,4,portal_at=(1937,54));
    minaret(m,1934.5,70.5,z,55.,8.6,'mamluk',math.atan2(E_[1],E_[0]),STONE,C1,lo=lo);G=(1922,56);m.lathe(*G,z+19.2,[(8.6,0),(8.6,5.5)],8,STONE,C1,smooth=False,rot=.2);dome(m,*G,z+24.7,7.6,'mamluk',STONE,C1,drum=.45,nw=16,hk=1.1,lo=lo)
    one(RELG[16842647],15.,(.98,.92,.82),4.6,2,portal_at=(1940.7,85.5));minaret(m,1937.,84.5,z,33.,4.6,'mamluk',-.39,PLAS,(1.1,1.03,.92),lo=lo)
    one(RELG[16821945],16.5,(1.02,.96,.87),4.4,3,('fleur',1.2,1.6),portal_at=(1950.5,119));minaret(m,1953.5,140.,z,48.,5.4,'mamluk',-.39,STONE,(1.02,.96,.87),lo=lo);dome(m,1945.,130.,z+16.,6.2,'mamluk',STONE,(1.02,.96,.87),drum=.55,nw=14,hk=1.12,lo=lo)
    return m,so,(1920.,85.),0.,clr
def gates(lo=False):
    m=M();so=[];rd=ROADN;c=[tuple(PTW(p)) for p in OSML[29421555]['geometry']][:22];C=(1.04,.99,.90)
    wall_run(m,so,c[::-1] if False else c,False,lo,h=10.5,th=2.6,col=C,road=rd,step=10)
    F=gate2(m,so,(2134.,731.),(-.55*-1,.84),lo,'round',4.9,7.8,14.,20.,col=C);F2=gate2(m,so,(2310.,583.),(.72,.69),lo,'square',4.8,8.,13.,20.,col=C)
    clr=[shapely.LineString(c).buffer(2.8),F.poly(Bx(-8,-10.5,7,10.5)),F2.poly(Bx(-8,-10.8,7,10.8))];return m,so,(2140.,720.),0.,clr
def zuweila(lo=False):
    m=M();so=[];C=(1.02,.96,.87);d=unit((1624.,-659.3),(1603.2,-691.0));F=gate2(m,so,(1611.5,-678.5),d,lo,'round',4.9,8.0,14.5,20.,col=C)
    for s in(-1,1):minaret(m,*F(1.5,s*6.45),20.,32.,4.4,'mamluk',F.a,STONE,(1.05,.99,.9),lo=lo)
    return m,so,(1611.5,-678.5),0.,[F.poly(Bx(-8.5,-11,7.,11))]
# ------------------------------------------------------------------ Cairo Tower
def tower(lo=False):
    m=M();so=[];c=WAYG['Cairo Tower'][0].centroid.coords[0];x,y=c;z=.1;Rz=lambda h:np.interp(h,[0,8,30,70,105,122,134,143,148],[8.6,8.0,6.7,5.9,5.75,6.3,7.7,8.9,9.1]);C=(1.12,1.05,.96)
    for i,(r,h) in enumerate(((15.5,.35),(14.8,.7),(14.1,1.05),(13.4,1.4))):m.lathe(x,y,z,[(r,0),(r,h),(.01,h)],24 if lo else 48,GRAN,(.95,.95,.95),smooth=False,cap=False)
    z+=1.4;m.lathe(x,y,z,[(Rz(0)-1.6,0),(Rz(30)-1.7,30),(Rz(105)-1.7,105),(Rz(134)-1.9,134),(Rz(143)-1.9,143)],24 if lo else 40,CONC,(.62,.58,.54),cap=False)
    n=12 if lo else 16;ns=22 if lo else 72;H=143.;tw=math.pi*2*(H/ (2*math.pi*6.2/ n *2.05) /n)
    def strand(k,sg,w=.62,d=.55,ns=ns):
        hs=np.linspace(0,H,ns+1);a=k/n*2*math.pi+sg*hs/H*tw/2;R=Rz(hs);ca,sa=np.cos(a),np.sin(a);dw=w/2/R
        for (rr,sgn) in((0,1),):
            p=lambda off,dr:np.c_[x+(R+dr)*np.cos(a+off),y+(R+dr)*np.sin(a+off),z+hs]
            A,B_,C_,D=p(-dw,0),p(dw,0),p(dw,-d),p(-dw,-d);i=np.arange(ns)
            nr=np.c_[ca,sa,np.zeros_like(ca)];nt=np.c_[-sa,ca,np.zeros_like(ca)]
            for P,Q_,nn in((A,B_,nr),(B_,C_,nt),(D,A,-nt)):
                N=ns+1;m.add(np.vstack([P,Q_]),np.vstack([nn,nn]),np.concatenate([np.c_[i,i+N,i+N+1],np.c_[i,i+N+1,i+1]]),CONC,C)
    for k in range(n):strand(k,1);strand(k,-1)
    for h in ([20,60,100,134] if lo else np.arange(0,143,8.9)):
        r=float(Rz(h));m.lathe(x,y,z+h,[(r-.6,0),(r-.02,0),(r-.02,.35),(r-.6,.35)],24 if lo else 40,CONC,C,cap=False)
    # crown: petals, decks, restaurant, mast
    zc=z+H;m.lathe(x,y,zc-1,[(8.7,0),(9.4,.4),(9.4,1.2),(8.9,1.4),(8.9,1.5)],48,CONC,C);m.lathe(x,y,zc+.5,[(7.4,0),(7.4,3.0)],32,GLASS,cap=False);m.lathe(x,y,zc+3.5,[(7.4,0),(8.6,.2),(8.6,.7),(8.0,.8)],48,CONC,C)
    if not lo:
        for i in range(48):
            a=i/48*2*math.pi;m.lathe(x+8.7*math.cos(a),y+8.7*math.sin(a),zc+.5,[(.04,0),(.04,1.15)],4,BRNZ,cap=False)
        m.lathe(x,y,zc+1.6,[(8.74,0),(8.74,.08),(8.66,.08)],48,BRNZ,cap=False)
        for i in range(16):
            a=(i+.5)/16*2*math.pi;w=2*math.pi*8.9/16*.92;fr=(np.array([x+8.75*math.cos(a),y+8.75*math.sin(a),zc-9.5]),np.array([-math.sin(a),math.cos(a),0]),np.array([math.cos(a)*.17,math.sin(a)*.17,.985]),np.array([math.cos(a)*.985,math.sin(a)*.985,-.17]));m.extr(Polygon([(-w*.18,0),(w*.18,0),(w*.46,5.2),(w*.40,8.4),(0,10.2),(-w*.40,8.4),(-w*.46,5.2)]).difference(Polygon([(-w*.05,1.5),(w*.05,1.5),(w*.27,5.2),(w*.22,7.6),(0,8.9),(-w*.22,7.6),(-w*.27,5.2)])),fr,-.35,0,CONC,C)
    m.lathe(x,y,zc+4.3,[(5.2,0),(5.0,3.6),(5.9,3.8),(5.9,4.3),(3.6,4.5),(3.4,8.),(4.2,8.2),(4.2,8.6),(2.0,8.8),(1.8,12.2)],24 if lo else 36,CONC,C);zz=zc+16.5;top=1.5+187-zz
    m.lathe(x,y,zz,[(1.1,0),(.9,top*.35),(.6,top*.36),(.5,top*.7),(.25,top*.71),(.12,top)],8 if lo else 12,BRNZ,(3.2,1.0,.8));
    for f in(.35,.70,.985):m.lathe(x,y,zz+top*f,[(.35,0),(.35,.5)],8,GLOW,(1.,.05,.03))
    # entrance canopy and the eagle over it
    a=-1.35;F=Fr((x,y),(math.cos(a),math.sin(a)));m.prism(F.poly(Bx(6.5,-4.,14.4,4.)),z+4.2,z+4.9,CONC,C,bottom=True)
    for s in(-3.6,3.6):m.lathe(*F(13.8,s),z,[(.3,0),(.3,4.2)],12,GRAN)
    e0,e1=F(8.25,-1.9),F(8.25,1.9);fr,L=fr_edge(e0,e1,z);m.extr(rect(0,0,L,3.4),fr,-1.,0,GLASS)
    if not lo:
        b=F(8.1,0);fr,L=fr_edge(F(8.2,-2.4),F(8.2,2.4),z+6.2);m.extr(Polygon([(2.4,0),(2.9,.8),(2.8,2.2),(4.6,4.6),(4.3,1.6),(3.2,.2)]).union(Polygon([(2.4,0),(1.9,.8),(2.0,2.2),(.2,4.6),(.5,1.6),(1.6,.2)])).union(Polygon([(2.0,.3),(2.8,.3),(2.75,3.4),(2.4,4.3),(2.05,3.4)])),fr,0,.5,BRNZ,(2.4,2.,1.2))
    so.append((shapely.Point(x,y).buffer(8.7,6),187));return m,so,c,0.,[shapely.Point(x,y).buffer(16)]
# ------------------------------------------------------------------ Egyptian Museum
def museum(lo=False):
    m=M();W_=shapely.union_all(WAYG['Egyptian Museum']);so=[(W_,20)];z=.1;C=W3;WH=(1.12,1.06,.96);Y0=-192.;full=orient_(polys(W_)[0].simplify(.3));H=16.
    def kids(i,L,H,a,b):
        if L<6:return []
        n=max(1,int(L/4.4));K=[]
        for j in range(n):
            x=(j+.5)*L/n;K+=[(rect(x-1.35,1.,x+1.35,6.6),.18,PINK,(.92,.92,.92),[win('rect',x,2.0,1.5,3.4,.35)]),(arch(x,2.5,8.2,5.6,'round',9),.25,PINK,(.92,.92,.92),[win('round',x,8.7,1.7,4.4,.35)])]
        return K
    def bands(p,H):
        if lo:return
        for h,pr in((.0,((0,0),(.35,0),(.35,.9),(0,1.0))),(7.1,((0,0),(.2,.1),(.2,.6),(0,.7))),(H-2.,((0,0),(.18,.1),(.18,.5),(.45,.8),(.45,1.3),(.7,1.5),(.7,2.),(0,2.1)))):cornice(m,p,z+h,pr,STONE,WH)
    for a,b in edges(full):
        fr,L=fr_edge(a,b,z);S_=rect(0,0,L,H);S_=S_.difference(shapely.union_all([rect(*sorted((shapely.LineString([a,b]).project(shapely.Point(-711.2-5.4,b[1])),shapely.LineString([a,b]).project(shapely.Point(-711.2+5.4,b[1])))),0,0)])) if False else (S_ if not(abs(a[1]-b[1])<.6 and a[1]<-185 and min(a[0],b[0])<-711.2<max(a[0],b[0])) else S_.difference(rect(abs(-722.2-a[0]),0,abs(-700.2-a[0]),H)));m.face(S_,fr,PINK,C,[] if lo else kids(0,L,H,a,b));m.flat(rect(0,H-1.6,L,H),fr,-.4,PINK,C,True)
    m.flat(full,UP,z+H-1.2,PLAS,(.92,.88,.82));bands(full,H)
    if not lo:
        for a,b in edges(full):
            fr,L=fr_edge(a,b,z+H)
            for i in range(int(L/3)):
                x=(i+.5)*L/int(L/3);m.extr(rect(x-.18,0,x+.18,.9),fr,-.35,0,STONE,WH)
            m.extr(rect(0,.85,L,1.1),fr,-.42,.05,STONE,WH);m.extr(rect(0,0,L,.18),fr,-.42,.05,STONE,WH)
    # raised front wing, end pavilions
    fw=Bx(-773.,-182.,-652.,-162.);m.prism(fw,z+H-1.2,z+20.,PINK,C,tmat=PLAS);so
    if not lo:
        cornice(m,orient_(fw),z+18.6,mat=STONE,col=WH)
        for a,b in edges(orient_(fw)):
            fr,L=fr_edge(a,b,z+H);[m.extr(q,fr,.02,.05,GLASS,back=False) for q in[arch((i+.5)*L/int(L/4.4),1.6,.2,2.0,'round',7) for i in range(int(L/4.4))]]
    for x0 in(-774.,-668.):
        w=16. if x0<-700 else 17.;p=orient_(Bx(x0,-192.6,x0+w,-160.));m.prism(p,z+H-1.,z+18.5,PINK,C,tmat=PLAS)
        fr,L=fr_edge((x0,-192.6),(x0+w,-192.6),z);
        if not lo:
            cornice(m,p,z+17.4,mat=STONE,col=WH);A=arch(L/2,6.6,1.0,12.6,'round',14);m.face(rect(.6,1.,L-.6,15.4),(fr[0]+np.array([0,-.35,0]),*fr[1:]),STONE,WH,[(A,.8,PINK,(.92,.92,.92),[win('rect',L/2,1.6,3.,4.2,.4),(arch(L/2,4.4,7.,5.6,'round',12),.4,GLASS)])]);m.rim(rect(.6,1.,L-.6,15.4),(fr[0]+np.array([0,-.35,0]),*fr[1:]),-.4,0,STONE,WH)
            for sx in(-1,1):m.lathe(fr[0][0]+L/2+sx*(L/2-1.8),-193.1,z+1.,[(.7,0),(.7,.5),(.5,.7),(.44,9.4),(.75,10.2),(.75,10.6)],14,MARB,(1.05,1.,.95))
    # the great central arch
    cx=-711.2;w=22.;yy=-191.8;p=orient_(Bx(cx-w/2,yy,cx+w/2,-172.));m.prism(orient_(Bx(cx-w/2,yy+4.,cx+w/2,-172.)),z,z+22.5,PINK,C,tmat=PLAS);m.flat(p,UP,z+22.5,PLAS);so.append((p,22));fr,L=fr_edge((cx-w/2,yy),(cx+w/2,yy),z)
    A=arch(L/2,9.6,.0,16.2,'round',22);K=[(A,3.4,STONE,WH,[(arch(L/2,3.6,.9,5.4,'round',12),.5,WOOD,(1.6,1.3,1.1)),(arch(L/2,8.0,8.3,6.8,'round',18),.4,GLASS)]+([] if lo else [(rect(L/2-4.4,6.9,L/2+4.4,7.8),-.25,STONE,WH)]),STONE)]
    if not lo:K+=[(arch(L/2+s*8.2,2.0,1.6,6.2,'round',10),.9,STONE,(.95,.9,.82)) for s in(-1,1)]+[(rect(L/2+s*8.2-1.1,9.6,L/2+s*8.2+1.1,13.4),.3,GLASS) for s in(-1,1)]
    m.face(rect(0,0,L,20.4),(fr[0]+fr[3]*.5,*fr[1:]),STONE,WH,K);m.rim(rect(0,0,L,22.5),(fr[0]+fr[3]*.5,*fr[1:]),-4.6,0,PINK,C);m.flat(rect(0,20.4,L,22.5),fr,.5,STONE,WH)
    if not lo:
        cornice(m,p,z+20.6,mat=STONE,col=WH);fa=(fr[0]+fr[3]*.5,*fr[1:]);m.extr(arch(L/2,11.4,0,17.1,'round',22).difference(arch(L/2,9.7,-1,17.25,'round',22)).intersection(rect(0,0,L,30)),fa,0,.35,MARB,(1.08,1.03,.96),back=False);m.extr(Polygon([(L/2-1.,15.6),(L/2+1.,15.6),(L/2+1.4,19.2),(L/2-1.4,19.2)]),fa,0,.8,MARB,(1.08,1.03,.96));m.extr(circ(L/2,17.7,.72,16),fa,.8,1.1,MARB,(1.08,1.03,.96))
        for s in(-1,1):
            for d in(6.2,10.2):
                q=fa[0]+fa[1]*(L/2+s*d)+fa[3]*.75;m.lathe(q[0],q[1],z,[(.62,0),(.62,1.1),(.46,1.3),(.40,8.9),(.40,9.1),(.72,9.7),(.72,10.)],14,MARB,(1.05,1.,.95))
            q=fa[0]+fa[1]*(L/2+s*8.2)-fa[3]*.3;m.lathe(q[0],q[1],z+1.6,[(.62,0),(.55,2.0),(.7,3.2),(.3,3.6),(.34,4.4),(.1,4.8)],10,MARB)
        steps(m,(fa[0]+fa[1]*(L/2-5.5),*fa[1:]),11,5,.17,.36,MARB)
    dome(m,-710.,-172.3,z+20.,8.9,'ottoman',LEAD,(1.0,.98,.92),drum=.62,nw=16,ribs=24,dmat=STONE,hk=.86,lo=lo)
    # long glazed hall behind
    h=Bx(-721.,-162.,-700.5,-77.);m.prism(h,z+H-1.2,z+19.,PINK,C,top=False)
    for k in range(1 if lo else 17):
        n=1 if lo else 17;y0=-162+k*85/n;y1=-162+(k+1)*85/n-(0 if lo else .25)
        for s in(-1,1):
            a=(-710.75+s*10.25);v=np.array([[a,y0,z+19.],[a,y1,z+19.],[-710.75,y1,z+23.4],[-710.75,y0,z+23.4]]);nn=np.array([s*4.4,0,10.25]);nn/=np.linalg.norm(nn);m.add(v,nn,[[0,1,2],[0,2,3]] if s>0 else [[0,2,1],[0,3,2]],GLASS,(1.6,1.7,1.8))
    m.prism(Bx(-711.,-162,-710.5,-77),z+23.3,z+23.7,LEAD);m.extr(Polygon([(-721,19.),(-700.5,19.),(-710.75,23.4)]),(np.array([0,-77.,z]),np.array([-1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0])),-.3,0,PINK) if False else m.add([[-721,-77,z+19],[-700.5,-77,z+19],[-710.75,-77,z+23.4]],(0,1,0),[[0,2,1]],PINK)
    if not lo:   # garden: papyrus pond, sphinxes, statues, railings
        pd=af.scale(shapely.Point(-711.3,-219.).buffer(1,10),4.2,9.2);m.prism(pd.buffer(.45).difference(pd),z-.05,z+.42,MARB);m.flat(pd,UP,z+.22,GLASS,(.9,1.5,1.4));rg=np.random.default_rng(4)
        for _ in range(110):
            a=rg.uniform(0,6.28);r=rg.uniform(.2,.88)**.5;px,py=-711.3+4.0*r*math.cos(a),-219+8.8*r*math.sin(a)
            if abs(py+219)<2.2:continue
            h_=rg.uniform(.7,1.7);m.lathe(px,py,z+.2,[(.02,0),(.015,h_),(.20,h_+.14),(.02,h_+.2)],5,GRASS,(1.5,1.7,1.),cap=False)
        for qx,qy in((-719,-227),(-703.4,-227),(-719,-215),(-703.4,-215)):
            m.box(qx,qy,z,1.5,3.0,1.1,0,GRAN,(1.,.95,.9));
            if qy<-220:m.join(RAM(lo),None,(qx,qy,z+1.1),.62)
            else:m.join(STATUE(),None,(qx,qy,z+1.1),1.)
        gl=Bx(-770,-240.5,-654,-240.2)
        for x_ in np.arange(-770,-653,.32):
            if abs(x_+711)>4:m.box(x_,-243.,z+.5,.05,.05,2.1,0,BRNZ)
        for a_,b_ in((-770,-715.),(-707.,-654)):m.box((a_+b_)/2,-243.,z,b_-a_,.45,.5,0,STONE,WH);m.box((a_+b_)/2,-243.,z+2.45,b_-a_,.07,.07,0,BRNZ);[m.box(x_,-243.,z,.9,.9,3.1,0,STONE,WH) for x_ in np.linspace(a_,b_,6)]
    so+=[(Bx(-770,-243.3,-715,-242.7),2),(Bx(-707,-243.3,-654,-242.7),2),(af.scale(shapely.Point(-711.3,-219.).buffer(1,4),4.6,9.6),1)];return m,so,(-712.,-150.),0.,[W_.buffer(2.),af.scale(shapely.Point(-711.3,-219.).buffer(1,8),9.,13.)]
def obelisk_mesh(m,x,y,z,H=17.,w=1.75,a=0.):
    c,s=math.cos(a),math.sin(a);R=np.array([[c,-s],[s,c]]);A=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])*w/2;loft(m,x,y,A@R.T,z,A@R.T*.70,z+H-1.6,GRAN);loft(m,x,y,A@R.T*.70,z+H-1.6,A@R.T*.02,z+H,GRAN,(1.1,1.,.9))
    P=[(x+q[0],y+q[1]) for q in A@R.T]
    rg=np.random.default_rng(3)
    for i in range(4):   # columns of carved signs
        fr,L=fr_edge(P[i],P[(i+1)%4],z);v=np.array([*(np.array([x,y])-(np.array(P[i])+np.array(P[(i+1)%4]))/2)*.30/(H-1.6),1.]);v/=np.linalg.norm(v);n=np.cross(fr[1],v)
        for k in range(26):
            yy=1.+k*(H-3.4)/26
            for cx in(.32,.68):
                q=rg.integers(4);X=L*(cx-.5)*(1-.3*yy/H)+L/2;sh=[rect(X-.16,yy,X+.16,yy+.07).union(rect(X-.04,yy,X+.04,yy+.36)),circ(X,yy+.18,.15,8).difference(circ(X,yy+.18,.08,8)),Polygon([(X-.17,yy),(X+.17,yy),(X+.05,yy+.34),(X-.12,yy+.26)]),rect(X-.17,yy+.02,X+.17,yy+.10).union(rect(X-.17,yy+.2,X+.17,yy+.28))][q];m.extr(sh,(fr[0],fr[1],v,n),.004,.035,GRAN,(.55,.52,.5),back=False)
def tahrir(lo=False):
    m=M();so=[];x,y=-505.,-508.;z=.1
    for r,h0,h1,mt,c in((21.,0,.35,PAVE,(1.1,1.05,1.)),(17.5,.35,.7,PAVE,(1.,.95,.9)),(8.2,.7,1.05,GRAN,W3)):m.lathe(x,y,z,[(r,h0),(r,h1),(.01,h1)],32 if lo else 64,mt,c,smooth=False,cap=False)
    # ring of water with jets
    if not lo:
        w=shapely.Point(x,y).buffer(15.6,24).difference(shapely.Point(x,y).buffer(11.2,24));m.flat(w,UP,z+.86,GLASS,(1.2,1.9,2.));m.prism(shapely.Point(x,y).buffer(16.,24).difference(shapely.Point(x,y).buffer(15.6,24)),z+.7,z+1.1,GRAN);m.prism(shapely.Point(x,y).buffer(11.2,24).difference(shapely.Point(x,y).buffer(10.8,24)),z+.7,z+1.1,GRAN)
    m.box(x,y,z+1.05,4.4,4.4,1.,.2,GRAN);m.box(x,y,z+2.05,3.3,3.3,1.7,.2,GRAN);obelisk_mesh(m,x,y,z+3.75,16.4,1.8,.2) if not lo else loft(m,x,y,ring_pts(4,4,.9,.785),z+3.75,ring_pts(4,4,.5,.785),z+20.,GRAN)
    for i in range(4):
        a=.2+math.pi/4+i*math.pi/2;c=(x+7.0*math.cos(a),y+7.0*math.sin(a));m.box(*c,z+1.05,3.6,1.7,1.5,a,GRAN);R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])@np.array([[0,1,0],[-1,0,0],[0,0,1.]]);m.join(RAM(lo),R,(*c,z+2.55),1.)
    so+=[(shapely.Point(x,y).buffer(16.2,8).difference(shapely.Point(x,y).buffer(10.6,8)),1),(shapely.Point(x,y).buffer(3.2,2),19)];return m,so,(x,y),0.,[shapely.Point(x,y).buffer(22)]
def lions(lo=False):
    m=M();so=[];z=.1;d=unit((-1294.,-609.),(-892.,-559.));n=np.array([-d[1],d[0]]);clr=[]
    for c,s in(((-1294.,-609.2),-1),((-893.,-558.9),1)):
        for k in(-1,1):
            p=V2(c)+n*k*11.6+d*s*3.;a=math.atan2(*(d*s)[::-1]);m.box(*p,z,6.6,3.1,.5,a,GRAN);m.box(*p,z+.5,5.9,2.4,2.9,a,GRAN,(1.05,1.,1.));m.box(*p,z+3.4,6.3,2.8,.35,a,GRAN)
            R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])@np.array([[0,1,0],[-1,0,0],[0,0,1.]]);m.join(LION(lo),R,(*p,z+3.75),1.75);so.append((Fr(p,d).poly(Bx(-3.3,-1.6,3.3,1.6)),4))
            q=V2(c)+n*k*9.8-d*s*13.;obw=1.5;m.box(*q,z,3.,3.,1.4,a,GRAN);loft(m,*q,ring_pts(4,4,1.0,.785+a),z+1.4,ring_pts(4,4,.62,.785+a),z+13.,GRAN);loft(m,*q,ring_pts(4,4,.62,.785+a),z+13.,ring_pts(4,4,.03,.785+a),z+14.2,GRAN);so.append((shapely.Point(q).buffer(1.7,2),12));clr+=[shapely.Point(p).buffer(3.4),shapely.Point(q).buffer(2.)]
    # bridge parapet lamps
    if not lo:
        ln=shapely.LineString([(-1285,-608.),(-900,-560.)])
        for t in np.arange(14,ln.length,26):
            p=V2(ln.interpolate(t).coords[0])
            for k in(-1,1):
                q=p+n*k*6.9;zq=.2+min(6.3,min(t+9,ln.length+7-t)*.062)+.9;m.lathe(*q,zq,[(.22,0),(.22,.5),(.09,.7),(.07,4.2),(.12,4.3)],8,BRNZ);[m.lathe(q[0]+d[0]*e,q[1]+d[1]*e,zq+4.1,[(.05,0),(.17,.08),(.19,.34),(.05,.5)],8,GLOW,(1.,.8,.5)) for e in(-.5,.5)];m.box(*q,zq+4.15,1.0,.06,.06,math.atan2(d[1],d[0]),BRNZ)
    return m,so,(-1093.,-584.),0.,clr
# ------------------------------------------------------------------ Grand Egyptian Museum
def gem(lo=False):
    m=M();g=max(polys(RELG[16783121]),key=lambda p:p.area);p=orient_(Polygon(g.exterior).simplify(1.5));z0=min(gzg(*q) for q in p.exterior.coords);z=z0+.1;H=34.;so=[(p,H)];C=(1.05,.98,.88);b=V2((-11520,-6247));apex=V2((-11965,-5760))
    hz=lambda q:H
    for a,e in edges(p):
        fr,L=fr_edge(a,e,z-3);hh=H+3
        if lo or L<14:m.flat(rect(0,0,L,hh),fr,0,ALAB if L>=14 else CONC,C);continue
        # big triangles, each split into smaller stone and glass triangles
        S=17.;n=max(1,round(L/S));w=L/n;T=[]
        for i in range(n):
            x0=i*w;T+=[(Polygon([(x0,0),(x0+w,0),(x0+w/2,hh)]),0),(Polygon([(x0,0),(x0+w/2,hh),(x0,hh)]),1),(Polygon([(x0+w,0),(x0+w,hh),(x0+w/2,hh)]),1)]
        def sub(t,k):
            c=np.array(t.exterior.coords)[:3];
            if k==0:return [t]
            ab,bc,ca=(c[0]+c[1])/2,(c[1]+c[2])/2,(c[2]+c[0])/2;return [y for q in((c[0],ab,ca),(ab,c[1],bc),(ca,bc,c[2]),(ab,bc,ca)) for y in sub(Polygon(q),k-1)]
        m.flat(rect(0,0,L,hh),fr,-.9,CONC,(.7,.68,.65));rg=np.random.default_rng(int(L*10))
        for t,k in T:
            for i,q in enumerate(sub(t,2)):
                q=q.buffer(-.16,join_style='mitre')
                if q.area<.3:continue
                mt,d,cl=((ALAB,.0,(1.12,1.08,1.)) if (i%4!=3) else (GLASS,-.45,(1,1,1))) if k==0 else ((CONC,-.12,C) if i%4!=3 else (ALAB,-.4,(1.,.95,.86)));m.extr(q,fr,-.9,d,mt,cl,back=False)
    m.flat(p,UP,z+H-1.,CONC,(.92,.86,.76))
    # folded roof: long ridges fanning out from the narrow end
    B=[V2(q) for q in((-11517,-6247),(-11700,-6312))];cen=V2((-11965,-5757))
    for i in range(9):
        t0=i/9;t1=(i+1)/9;P0=V2((-11560,-6180))+(V2((-11718,-6308))-V2((-11560,-6180)))*t0;P1=V2((-11560,-6180))+(V2((-11718,-6308))-V2((-11560,-6180)))*t1;q=Polygon([cen,P0,P1]).buffer(-.4).intersection(p.buffer(-4))
        for r in polys(q):
            if r.area>300:m.prism(r,z+H-1.,z+H+(2.6 if i%2 else .8),CONC,(1.05,.98,.88) if i%2 else (.85,.8,.72))
    return m,so,p.centroid.coords[0],z0,[p.buffer(1.5)]
_gt=json.load(open('./site/giza_terrain.json'));(_tx,_ty,_TR,_TW,_TH),_HT=_gt[0],np.array(_gt[1])
def gzg(x,y):
    a=(x-_tx)/_TR;b=(y-_ty)/_TR
    if a<0 or b<0 or a>=_TW-1 or b>=_TH-1:return 0.
    i,j=int(a),int(b);u,v=a-i,b-j;k=j*_TW+i;A,D=_HT[k],_HT[k+_TW+1];return float((A+(_HT[k+1]-A)*u+(D-_HT[k+1])*v) if u>v else (A+(_HT[k+_TW]-A)*v+(D-_HT[k+_TW])*u))/10
exec(open('./sculpt.py').read())
_e=[]
for e in json.load(open('./site/streets.json')):
    if not e[3]:
        q=np.array(e[4],float).reshape(-1,2)/10
        if len(q)>1 and q[:,0].max()>1850 and q[:,1].max()>480:_e.append(shapely.LineString(q).buffer(e[1]/20+.2,cap_style='flat'))
ROADN=shapely.union_all(_e);PTW=_g['PT']
REGB=dict(azhar=('Al-Azhar Mosque',azhar,dict(mx=9.,fmx=16.)),hussein=('Al-Hussein Mosque',hussein),hakim=('Mosque of al-Hakim',hakim,dict(mx=9.,fmx=16.)),amr=('Mosque of Amr ibn al-As',amr,dict(mx=9.,fmx=16.)),muizz=('Qalawun Complex',muizz),gates=('Bab al-Futuh and Bab al-Nasr',gates),zuweila=('Bab Zuweila',zuweila),tower=('Cairo Tower',tower),museum=('Egyptian Museum',museum),tahrir=('Obelisk of Ramses II',tahrir),lions=('Qasr el-Nil Bridge',lions),gem=('Grand Egyptian Museum',gem,dict(fmx=0,mx=0)))
