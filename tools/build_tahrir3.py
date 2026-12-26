model('island')
PK=(1.02,.86,.80);PK2=(.93,.80,.76)
_s={**_k};_s['json']=json
exec(open('sculpt.py').read().replace('2600 if lo else 9000','1100 if lo else 5600'),_s)
def cone(g,r0,z0,r1,z1,n,mat,col,wash=0.,lamp=None):
    a=np.arange(n+1)/n*2*math.pi;l=math.hypot(r1-r0,z1-z0);nz=(r0-r1)/l;nr=(z1-z0)/l;c,s=np.cos(a),np.sin(a)
    v=np.r_[np.c_[CX+r0*c,CY+r0*s,np.full(n+1,z0)],np.c_[CX+r1*c,CY+r1*s,np.full(n+1,z1)]];nn=np.c_[c*nr,s*nr,np.full(n+1,nz)];i=np.arange(n)
    rm=max(r0,r1);uv=np.r_[np.c_[a/(2*math.pi)*round(2*math.pi*rm),np.zeros(n+1)],np.c_[a/(2*math.pi)*round(2*math.pi*rm),np.full(n+1,l)]]
    g.add(v,np.r_[nn,nn],np.r_[np.c_[i,i+1,i+n+2],np.c_[i,i+n+2,i+n+1]],mat,col,0,uv,wash);g.A[-1][:,8]=np.clip(v[:,2]-(z0 if lamp is None else lamp),0,60)
def island(g,r,lo):
    n=40 if lo else 96;disc=lambda R:Polygon([(CX+R*math.cos(a),CY+R*math.sin(a)) for a in np.arange(n)/n*2*math.pi])
    L=[(25.5,0,.75),(20.7,.75,1.45),(16.,1.45,1.95),(14.9,1.95,2.3)]
    for i,(R,z0,z1) in enumerate(L):
        cut=U([af.rotate(RECT(CX+R-(1.6 if i<2 else .9),CY-1.7,CX+R+2,CY+1.7),ROT+k*math.pi/2,origin=(CX,CY),use_radians=True) for k in range(4)]) if not lo else Point(0,0).buffer(.1)
        d=disc(R).difference(cut);g.prism(d,z0,z1,BLOCK,PK,False,ao=(.72,1.));R2=L[i+1][0] if i<3 else 14.3;g.flat(d.difference(disc(R2-.05 if i<3 else R2)),z1,SLAB,(1.,1.,1.))
        if not lo:
            ns=5 if i<2 else 3;dp=(1.6 if i<2 else .9)/ns
            for k in range(4):
                for q in range(ns):
                    x=R-(q+.5)*dp;a=ROT+k*math.pi/2;h=(z1-z0)*(q+1)/(ns+0);g.box(CX+x*math.cos(a),CY+x*math.sin(a),z0,dp+.01,3.4,h-.005,a,SLAB,(.98,.97,.95),ao=(.8,1.))
            g.prism(disc(R+.03).difference(disc(R-.35)).difference(cut.buffer(.05)),z1,z1+.10,BLOCK,(1.08,.93,.86))
    RD=(1.,1.,1.);cone(g,14.3,2.3,12.4,3.75,n,CASC,RD,.45,2.3);g.flat(disc(12.4).difference(disc(12.1)),3.75,BLOCK,PK2);g.flat(disc(12.1).difference(disc(10.6)),3.68,WATER,(.55,.5,.46));cone(g,10.6,3.66,3.6,4.95,n,CASC,RD,.7,3.6);g.flat(disc(3.6),4.95,BLOCK,PK)
    for k in range(4):
        a=ROT+math.pi/4+k*math.pi/2;x,y=CX+8.0*math.cos(a),CY+8.0*math.sin(a);g.box(x,y,3.0,5.6,2.5,2.45,a,BLOCK,PK,wash=.7,lamp=3.);g.box(x,y,5.45,5.3,2.2,.30,a,GRAN,(1.25,.95,.75),wash=.5,lamp=3.)
        Rm=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])@np.array([[0,1,0],[-1,0,0],[0,0,1.]]);g.kit(_s['RAM'](lo),SAND,(1.0,.96,.90),Rm,(x+.35*math.cos(a),y+.35*math.sin(a),5.73),1.02,.9,5.2)
    q=ROT;b=lambda z,w,h,m,c,**kw:g.box(CX,CY,z,w,w,h,q,m,c,**kw)
    b(4.9,5.3,.35,BLOCK,PK2,wash=.6,lamp=4.9);b(5.25,4.7,4.75,BLOCK,PK,wash=1.,lamp=4.9);b(10.,4.9,.12,GRAN,(.55,.5,.5));b(10.12,4.7,.68,BLOCK,PK,wash=.5,lamp=5);b(10.8,3.4,.26,BLOCK,PK2,wash=.9,lamp=10.6)
    if not lo:
        for k in range(4):
            a=q+k*math.pi/2;o=np.array([math.cos(a),math.sin(a)]);t=np.array([-o[1],o[0]]);c=np.array([CX,CY])+o*2.36;g.wall(c-t*1.15,c+t*1.15,5.9,9.4,BLOCK,(.86,.76,.74),1,(0,2.3,0,3.5),1.,4.9)
            for sx in(-1.22,1.22):g.box(*(c+t*sx),5.85,.12,.08,3.6,a+math.pi/2,BLOCK,PK)
    z=11.06;H=16.;w0=1.8;w1=1.24;zt=z+H-1.55;hs=[0,.13,.30,.46,.62,.80,1.];TN=[(1.22,1.0,.92),(1.02,.80,.70),(1.12,.92,.84),(1.0,.78,.70),(1.16,.95,.86),(1.05,.84,.75)]
    P0=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])@np.array([[math.cos(q),math.sin(q)],[-math.sin(q),math.cos(q)]])/2
    for k in range(4):
        A,Bb=P0[k],P0[(k+1)%4];o=np.array([(Bb-A)[1],-(Bb-A)[0]]);o/=np.hypot(*o);sl=(w0-w1)/2/(zt-z);nv=np.array([*o,sl]);nv/=np.linalg.norm(nv);C=np.array([CX,CY])
        for j in range(6):
            za,zb=z+(zt-z)*hs[j],z+(zt-z)*hs[j+1];wa=w0+(w1-w0)*hs[j];wb=w0+(w1-w0)*hs[j+1];g.add([[*(C+A*wa),za],[*(C+Bb*wa),za],[*(C+Bb*wb),zb],[*(C+A*wb),zb]],nv,[[0,1,2],[0,2,3]],GRAN,TN[j],0,[[0,za],[1,za],[1,zb],[0,zb]],1.25);g.A[-1][:,8]=[za-10.6,za-10.6,zb-10.6,zb-10.6]
        n2=np.array([*o,w1/2/1.55]);n2/=np.linalg.norm(n2);g.add([[*(C+A*w1),zt],[*(C+Bb*w1),zt],[*C,z+H]],n2,[[0,1,2]],GRAN,(1.2,.98,.9),0,[[0,0],[1,0],[.5,1]],1.);g.A[-1][:,8]=zt-10.6
        if lo:continue
        rg=np.random.default_rng(3+k);u=np.r_[(Bb-A),0.];v=np.cross(nv,u);km=KM()
        for i in range(31):
            yy=.7+i*.44
            if hs[1]<yy/(zt-z)<hs[2]-.02 or hs[4]+.03<yy/(zt-z)<hs[5]-.06 or rg.random()<.10:continue   # plain new stone between the old pieces
            m=int(rg.integers(7));sc=.95-.25*yy/(zt-z);S=[RECT(-.32,0,.32,.09).union(RECT(-.05,0,.05,.32)),Point(0,.16).buffer(.17,quad_segs=4).difference(Point(0,.16).buffer(.09,quad_segs=4)),Polygon([(-.34,0),(.34,0),(.12,.33),(-.2,.26)]),U([RECT(-.33,.0,.33,.07),RECT(-.33,.15,.33,.22),RECT(-.33,.29,.33,.36)]),RECT(-.10,0,.10,.36).difference(RECT(-.04,.08,.04,.28)),Polygon([(-.05,0),(.05,0),(.07,.2),(.26,.3),(.18,.37),(0,.25),(-.2,.36),(-.27,.3),(-.07,.2)]),U([RECT(-.3,0,-.18,.34),RECT(-.05,0,.05,.34),RECT(.18,0,.3,.34)])][m]
            zc=z+yy;w=w0+(w1-w0)*yy/(zt-z);p=C+(A+Bb)/2*w;fr=(np.array([*p,zc]),u/np.linalg.norm(u),v/np.linalg.norm(v),nv);km.flat(af.scale(S,sc,1,origin=(0,0)),fr,.012,0)
        g.kit(km,GRAN,(.46,.36,.32),wash=1.,z0=10.6)
both('island',island);SOLID+=[[2.3,Point(CX,CY).buffer(25.5,quad_segs=8)],[5.5,Point(CX,CY).buffer(10.8,quad_segs=5)],[26,Point(CX,CY).buffer(2.6,quad_segs=1)]]
# ------------------------------------------------------------------ small things standing on the square, one mesh: kerbs, hedges, kiosks, stairs to the metro, vents, ramps
model('small');HOARD=[]
def small(g,r,lo):
    ker=lambda poly,w=.26,h=.13,c=(1.,.98,.94),ho=True:[g.prism(q.difference(q.buffer(-w,join_style='mitre')),0,h,SLAB if 0 else BLOCK,c,ao=(.8,1.)) for q in polys(poly)]
    for p in PAV:
        if p in(SW1,SW2,SW3,SW4,SW5):
            q=p.exterior.intersection(AREA.buffer(-.4)).intersection(ASPH.buffer(.6));e=q.buffer(.13,cap_style='flat').intersection(p);g.prism(e,0,.13,BLOCK,(1.,.98,.94),ao=(.8,1.))
        else:ker(p.simplify(.06))
    if lo:return
    for q in polys(LAWN.intersection(U([P1,P2,P2b,P5,P7,RING]))):g.prism(q.buffer(.12).difference(q),0,.10,BLOCK,(1.05,1.,.93))
    for q in polys(HEDGE):g.prism(q.simplify(.05),0,.85,LEAF,(.62,.78,.5),ao=(.45,1.))
    for q in polys(HED2.simplify(.08)):
        c=q.buffer(-.12);g.prism(q,0,.55,LEAF,(.7,.85,.55),False,ao=(.4,.9));g.flat(q,.55,LEAF,(.8,.95,.6));g.A[-1][:,4]=1
    for x,y,lx,ly,h,a in KSK:
        c=(1.38,1.30,1.12);b=P([(-lx/2,-ly/2),(lx/2,-ly/2),(lx/2,ly/2),(-lx/2,ly/2)]);b=af.translate(af.rotate(b,a,origin=(0,0),use_radians=True),x,y);e=np.array(orient(b,1).exterior.coords)
        for u,v in zip(e[:-1],e[1:]):
            l=np.hypot(*(v-u));g.wall(u,v,0,.5,BLOCK,(.95,.92,.86),ao=(.7,1));g.wall(u,v,.5,h,WALL,c,14,(0,max(1,round(l/3)),0,1),.14,.2)
        g.prism(b.buffer(.25,join_style='mitre'),h,h+.28,PLAIN,c,bottom=True)
    # stairs down to the station: parapet, treads fading into the dark, a map board, a lit strip over the opening
    for x,y,a,w,l in METRO:
        R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]);q=lambda u,v:np.array([x,y])+R@np.array([u,v]);C=(1.12,1.,.88)
        for v in(-w/2,w/2):g.box(*q(0,v),0,l,.24,.98,a,BLOCK,C);g.box(*q(0,v),.60,l+.02,.26,.22,a,GRAN,(.95,.55,.42));g.box(*q(0,v),.98,l+.1,.34,.08,a,SLAB)
        g.box(*q(l/2-.12,0),0,.24,w,1.35,a,BLOCK,C);g.box(*q(l/2-.12,0),1.35,.36,w+.2,.1,a,SLAB)
        ns=11
        for k in range(ns):
            t=k/(ns-1);f=(1-t)**1.6;u0=-l/2+k*(l-.6)/ns;p=RECT(u0,-w/2+.12,u0+(l-.6)/ns-.03,w/2-.12);p=P([tuple(q(*c)) for c in p.exterior.coords[:-1]]);g.flat(p,.03,SLAB,(.05+.62*f,.05+.60*f,.05+.56*f));p=RECT(u0,-w/2+.12,u0+.07,w/2-.12);p=P([tuple(q(*c)) for c in p.exterior.coords[:-1]]);g.flat(p,.034,SLAB,(.12+1.1*f,.12+1.05*f,.12+1.0*f))
        g.wall(q(l/2-.9,-w/2+.1),q(l/2-.9,w/2-.1),.02,.03,GLASS);p=P([tuple(q(*c)) for c in ((l/2-1.5,-w/2+.12),(l/2-.2,-w/2+.12),(l/2-.2,w/2-.12),(l/2-1.5,w/2-.12))]);g.flat(p,.035,GLASS,(.1,.1,.1))
        A=q(l/2-.27,w/2-.3);Bb=q(l/2-.27,-w/2+.3);g.wall(A,Bb,.82,1.1,TEXT,W3,2,(0,1,0,1))
        m0=q(-l/2+.4,w/2+.55);g.box(*m0,0,.10,.10,1.,a,METAL,(.2,.3,.6));c0,c1=q(-l/2-.1,w/2+.56),q(-l/2+.9,w/2+.56);[ (g.wall(u,v,1.,2.35,TEXT,W3,3,(0,1,0,1))) for u,v in((c0,c1),(c1,c0))]
        I['metro'].append([*[round(float(v),2) for v in q(-l/2-.3,-w/2-.55)],round(a+math.pi/2,3),1.])
        SOLID.append([1.,af.rotate(RECT(x-l/2-.1,y-w/2-.15,x+l/2+.1,y+w/2+.15),a,origin=(x,y),use_radians=True)])
    for x,y,a,w,l in VENT:
        b=af.rotate(RECT(x-w/2,y-l/2,x+w/2,y+l/2),a,origin=(x,y),use_radians=True);g.prism(b.difference(b.buffer(-.32,join_style='mitre')),0,.95,BLOCK,(1.25,1.2,1.12));g.flat(b.buffer(-.3,join_style='mitre'),.8,RAIL if 0 else METAL,(.10,.10,.11));g.A[-1][:,4]=2;SOLID.append([1.,b])
    # the garage: walls along the ramps, the portal, its blue sign
    for d in(RAMP2,RAMP3):
        q=d.buffer(.28,cap_style='flat',join_style='mitre').difference(d.buffer(.02,cap_style='flat'));mouth=U([Point(-582.5,-424).buffer(3.4),Point(-673,-596).buffer(3.),Point(-637,-624).buffer(1.)]);g.prism(q.difference(mouth),0,1.0,BLOCK,(1.12,1.06,.96),ao=(.75,1.));SOLID.append([1.,d])
    a=.86;g.box(-590,-432.5,2.5,7.2,8.6,.5,a,PLAIN,(1.2,1.15,1.05),bottom=True)
    for s in(-1,1):p=np.array([-590,-432.5])+np.array([-math.sin(a),math.cos(a)])*s*3.5;g.box(*p,0,7.,.4,2.5,a,PLAIN,(1.2,1.15,1.05))
    g.box(-590,-432.5,0,6.,6.6,2.5,a,GLASS,(.05,.05,.05),top=False)
    f=np.array([-590,-432.5])+np.array([math.cos(a),math.sin(a)])*3.72;t=np.array([-math.sin(a),math.cos(a)]);g.wall(f-t*3,f+t*3,2.45,3.25,TEXT,W3,4,(0,1,0,1))
    # raised terrace with its steps in the southern garden, plinth and bronze figure of Omar Makram
    t=TER;g.prism(t,0,.55,BLOCK,(1.15,1.08,.98),False);g.flat(t,.55,SLAB)
    for k in range(3):g.prism(RECT(-634,-553.5,-625,-553.5+.36*(3-k)),0,.14*(k+1)+.0,SLAB)
    SOLID.append([.55,t]);x,y=-609.5,-551.;g.box(x,y,0,3.,3.,.4,.1,BLOCK,PK2);g.box(x,y,.4,2.,2.,3.,.1,BLOCK,PK);g.kit(_s['STATUE'](),METAL,(.75,.62,.45),np.array([[0,1,0],[-1,0,0],[0,0,1.]])@np.eye(3),(x,y,3.4),1.15);SOLID.append([5,RECT(x-1.5,y-1.5,x+1.5,y+1.5)])
    # the Mogamma is being turned into a hotel: plain site hoarding along its front, with a gate
    for q in shapely.get_parts(MF.buffer(6.5,join_style='mitre').exterior.intersection(P([(-612,-640),(-598,-626),(-520,-640),(-512,-668),(-530,-690),(-600,-672)]))):
        if q.geom_type!='LineString' or q.length<6:continue
        n=int(q.length/2.45);pp=[np.array(q.interpolate(k/n,normalized=True).coords[0]) for k in range(n+1)]
        for k,(u,v) in enumerate(zip(pp[:-1],pp[1:])):
            d=v-u;l=np.hypot(*d);an=math.atan2(d[1],d[0]);gate=abs(k-n//2)<2;g.box(*((u+v)/2),0,l-.03,.07,2.45,an,WHITE,(.62,.70,.66) if gate else (1.25,1.24,1.18),ao=(.75,1.));g.box(*u,0,.09,.16,2.6,an,METAL,(.5,.5,.5))
        SOLID.append([2.5,q.buffer(.25,cap_style='flat')]);HOARD.append(q)
    # police kiosk, plain
    for x,y in((-476,-590.5+3),(-566,-484.5)):
        if PAVE.contains(Point(x,y)):g.lathe(x,y,0,[(1.05,0),(1.05,2.3),(1.3,2.35),(1.3,2.5),(.2,3.1),(.05,3.4)],8,PLAIN,(1.6,1.6,1.65),False);SOLID.append([3,Point(x,y).buffer(1.1,quad_segs=2)])
both('small',small)
for x,y,lx,ly,h,a in KSK:SOLID.append([h,af.rotate(RECT(x-lx/2,y-ly/2,x+lx/2,y+ly/2),a,origin=(x,y),use_radians=True)])
SOLID.append([3,af.rotate(RECT(-593.6,-436.8,-586.4,-428.2),.86,origin=(-590,-432.5),use_radians=True)])
# ------------------------------------------------------------------ things repeated: one model each, drawn many times
def ball(g,c,r,col,nu=9,nv=6,pat=0,sd=0):
    rg=np.random.default_rng(sd);a=np.linspace(0,2*math.pi,nu+1);b=np.linspace(-math.pi/2,math.pi/2,nv+1);J=1+rg.uniform(-.09,.09,(nv+1,nu+1));J[:,-1]=J[:,0];v=[];n=[]
    for i,q in enumerate(b):
        for j,t in enumerate(a):
            d=np.array([math.cos(q)*math.cos(t),math.cos(q)*math.sin(t),math.sin(q)]);v.append(np.array(c)+d*np.array(r)*J[i,j]);k=d/np.array(r);n.append(k/np.linalg.norm(k))
    f=[]
    for i in range(nv):
        for j in range(nu):
            k=i*(nu+1)+j
            if i>0:f.append([k,k+1,k+nu+2])
            if i<nv-1:f.append([k,k+nu+2,k+nu+1])
    v=np.array(v);g.add(v,np.array(n),f,LEAF,col,pat,np.c_[np.tile(a,nv+1)*1.2,np.repeat(b,nu+1)*1.2]);z=(v[:,2]-(c[2]-r[2]))/(2*r[2]);g.A[-1][:,9]=.35+.65*np.clip(z,0,1)
def bush(g,c,r,col,nu=9,nv=6,pat=0,sd=0):ball(g,c,r,col,nu,nv,pat,sd);ball(g,c,tuple(v*1.10 for v in r),col,nu,nv,2,sd)
def limb(g,p,q,r0,r1,n=6,col=(.42,.36,.29)):
    p=np.array(p,float);q=np.array(q,float);d=q-p;d/=np.linalg.norm(d);u=np.cross(d,[0,1,.2]);u/=np.linalg.norm(u);w=np.cross(d,u);a=np.arange(n+1)/n*2*math.pi;o=np.outer(np.cos(a),u)+np.outer(np.sin(a),w);v=np.r_[p+o*r0,q+o*r1];i=np.arange(n);g.add(v,np.r_[o,o],np.r_[np.c_[i,i+1,i+n+2],np.c_[i,i+n+2,i+n+1]],WOOD,col)
OLV=(.44,.50,.34);FIC=(.42,.60,.30)
g=G()
for q,r0 in(((-.55,.1,1.5),.17),((.6,-.1,1.6),.17),((.1,.5,1.75),.12)):limb(g,(0,0,-.05),(q[0]*.45,q[1]*.45,.8),r0,r0*.8);limb(g,(q[0]*.45,q[1]*.45,.78),q,r0*.8,r0*.45)
for k,(c,r) in enumerate((((-.95,.1,2.05),(.95,.85,.55)),((.95,-.15,2.2),(1.0,.9,.58)),((.1,.75,2.35),(.85,.8,.52)),((.0,-.5,2.4),(.9,.75,.5)))):bush(g,c,r,OLV,10,6,0,k)
IN=dict(olive=g)
g=G();TB=(.42,.46,.50)
b0=RECT(-.85,-.85,.85,.85);g.prism(b0,0,.95,PLAIN,TB,False,ao=(.7,1.));g.prism(b0.difference(RECT(-.74,-.74,.74,.74)),.90,.97,PLAIN,TB);g.flat(RECT(-.74,-.74,.74,.74),.88,WOOD,(.3,.22,.15));limb(g,(0,0,.85),(.05,.05,1.9),.09,.06)
for k,(c,r) in enumerate((((0,0,2.45),(.85,.85,.72)),((.35,.2,2.9),(.55,.55,.45)))):bush(g,c,r,OLV,9,6,0,10+k)
IN['tub']=g
g=G();limb(g,(0,0,-.05),(0,0,.5),.06,.05,5);bush(g,(0,0,1.0),(.72,.72,.68),FIC,9,6,0,20);IN['shrub']=g
g=G();b0=RECT(-1.25,-.6,1.25,.6);g.prism(b0,0,.52,PLAIN,TB,False,ao=(.7,1.));g.prism(b0.difference(RECT(-1.17,-.52,1.17,.52)),.48,.53,PLAIN,TB)
for k in range(3):ball(g,(-.78+.78*k,0,.52),(.55,.52,.34),(.5,.66,.34),8,5,1,30+k)
IN['flower']=g
g=G();g.prism(RECT(-1.2,-.27,1.2,.27),.06,.46,BLOCK,(1.35,1.3,1.22),ao=(.7,1.));g.prism(RECT(-1.05,-.2,1.05,.2),0,.06,METAL,(.2,.2,.2),False)
for s in(-1,1):
    for x in(-.58,.58):g.wall((x-s*.48,-s*.274),(x+s*.48,-s*.274),.17,.35,GLASS,(.2,.2,.2))
IN['bench']=g
g=G();g.lathe(0,0,0,[(.10,0),(.10,.08),(.07,.1),(.07,.72),(.085,.74),(.085,.82),(.03,.86)],8,METAL,(.55,.55,.57));IN['bollard']=g
g=G();g.lathe(0,0,0,[(.17,0),(.17,.5),(.10,.62),(.085,3.),(.06,8.6)],7,METAL,(.10,.10,.11));limb(g,(0,0,8.5),(.35,0,9.05),.05,.045,5,(.1,.1,.11));limb(g,(.35,0,9.05),(1.0,0,9.25),.045,.04,5,(.1,.1,.11));g.A[-1][:,0]=METAL;g.A[-2][:,0]=METAL
R9=np.array([[math.cos(.22),0,-math.sin(.22)],[0,1,0],[math.sin(.22),0,math.cos(.22)]]);h=G();h.prism(RECT(0,-.14,.95,.14),0,.09,METAL,(.10,.10,.11));h.flat(RECT(.12,-.10,.9,.10),-.005,GLOW,(1.,.86,.62),True);g.join(h,R9,(.95,0,9.2));IN['lamp']=g
g=G();g.lathe(0,0,0,[(.09,0),(.07,.3),(.06,3.6)],6,METAL,(.1,.1,.1));g.box(0,.0,2.7,.30,.28,.95,0,METAL,(.06,.06,.07));
for k,c in enumerate(((.05,.5,.2),(.5,.35,.05),(1.,.06,.03))):
    m=KM();m.lathe(0,0,0,[(.0,0),(.09,.0)],8,0,cap=False);g.add([[.155,-.1,2.78+.29*k],[.155,.1,2.78+.29*k],[.155,.1,2.98+.29*k],[.155,-.1,2.98+.29*k]],(1,0,0),[[0,1,2],[0,2,3]],GLOW if k==2 else GLASS,c)
IN['signal']=g
# station sign: an eight-pointed star on a ring, with a red M
g=G();NB=(.10,.13,.30);g.lathe(0,0,0,[(.16,0),(.16,.12),(.07,.14),(.07,3.6)],8,METAL,NB);sq=RECT(-.52,-.52,.52,.52);star=U([sq,af.rotate(sq,45)])
fr=(np.array([0,0,4.42]),np.array([0,1.,0]),np.array([0,0,1.]),np.array([1.,0,0]));Mf=P([(-.36,-.36),(-.2,-.36),(-.2,.08),(0,-.2),(.2,.08),(.2,-.36),(.36,-.36),(.36,.22),(.22,.22),(0,-.06),(-.22,.22),(-.36,.22)])
def ex2(p,d0,d1,mat,c):m=KM();m.extr(p,fr,d0,d1,0);g.kit(m,mat,c)
ex2(star,-.07,.07,METAL,(.62,.64,.68));ex2(star.buffer(-.07,join_style='mitre'),-.09,.09,METAL,NB);ex2(Point(0,0).buffer(.84,quad_segs=6).difference(Point(0,0).buffer(.76,quad_segs=6)),-.04,.04,METAL,(.42,.08,.09));ex2(Mf,-.12,.12,GLOW,(.62,.03,.05));IN['metro']=g
g=G();g.lathe(0,0,0,[(.06,0),(.06,.18)],6,METAL,(.2,.2,.2));limb(g,(0,0,.2),(.0,0,.55),.13,.15,7,(.5,.55,.55));g.A[-1][:,0]=METAL;IN['spot']=g
I.pop('vent',None)
# ------------------------------------------------------------------ write
def tri(polylist):
    xy=[];ix=[];cl=[];n=0
    for p0,c in polylist:
        for q in polys(p0):
            q=orient(q.simplify(.03),1);rs=[np.array(r.coords)[:-1] for r in [q.exterior,*q.interiors]];v=np.concatenate(rs);t=ec.triangulate_float64(v,np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1,3).astype(int)
            a=v[t[:,1]]-v[t[:,0]];b=v[t[:,2]]-v[t[:,0]];k=a[:,0]*b[:,1]-a[:,1]*b[:,0]<0;t[k]=t[k][:,::-1];xy+=np.round(v*100).astype(int).ravel().tolist();ix+=(t+n).ravel().tolist();cl+=[c]*len(v);n+=len(v)
    return [xy,ix,cl]
zeb=[]
for a,b in(((-477.5,-571),(-456.5,-567)),((-551.5,-563),(-572.6,-551.5)),((-570.5,-492),(-561,-502.5)),((-561,-518.4),(-582,-533)),((-542.3,-466),(-559,-468)),((-491.4,-460),(-469,-459.5)),(pt(33.4,ROT+math.pi/2),(-514,-464)),(pt(33.4,ROT),(-464,-503)),(pt(33.4,ROT-math.pi/2),(-503,-563)),(pt(33.4,ROT+math.pi),(-556,-511)),((-456,-505),(-446,-510)),((-549,-583.4),(-549,-575.6)),((-481.2,-603),(-459.4,-604.5)),((-446,-590),(-446,-601))):
    a=np.array(a);b=np.array(b);d=b-a;l=np.hypot(*d);t=d/l;n=np.array([-t[1],t[0]]);k=.45
    while k<l-.5:
        p=a+t*k;zeb.append(P([tuple(p+n*1.7),tuple(p-n*1.7),tuple(p+t*.5-n*1.7),tuple(p+t*.5+n*1.7)]));k+=1.05
ZB=U(zeb).intersection(ASPH.buffer(-.25))
SWK=U([SW1,SW2,SW3,SW4,SW5]).intersection(AREA)
PV=PAVE.difference(U([SWK,RAMP1,RAMP3,DARK]))
ground=dict(road=tri([(ASPH,0)]),pave=tri([(PV.difference(Point(CX,CY).buffer(25.4)),0),(SWK,5),(GRAV,3),(LAWN,2),(HED2.union(HEDGE),6),(DARK,4),(ZB,7)]))
CUT=U([AREA,MF.buffer(1)]).buffer(-.3).simplify(.5)
cutr=[[int(round(v*10)) for c in list(p.exterior.coords)[:-1] for v in c] for p in polys(CUT)]
BARE=U([AREA.buffer(-.2)]).difference(U([q.buffer(.05) for q in(P1,P2,P4,P5,P6,P7,P9,P9b,SW1,SW2,SW3,SW4,SW5)])).buffer(-.05).simplify(.3)
bare=[[[int(round(v*10)) for c in list(r.coords)[:-1] for v in c] for r in [p.exterior,*p.interiors]] for p in polys(BARE)]
out=dict(bare=bare,ground=ground,cut=cutr,palms=PALMS,streets=PATCH,gone=[[i,int(RG[i][0,0]*10+.5*np.sign(RG[i][0,0])),int(round(RG[i][0,1]*10))] for i in sorted(GONE)],inst={},solids=[],models={})
for i in out['gone']:i[1],i[2]=B[i[0]][4][0][:2]
for h,p in SOLID:
    for q in polys(p.simplify(.1)):
        if q.area>.15:out['solids'].append([round(h*10),[[int(round(v*10)) for c in list(r.coords)[:-1] for v in c] for r in [orient(q,1).exterior,*orient(q,1).interiors]]])
for k,l in I.items():
    if l:out['inst'][k]=dict(m=pack(IN[k],(0,0)),l=[v for q in l for v in q])
CEN=dict(semiramis=(-850,-680),mogamma=(-585,-680),hotel=(-835,-335),league=(-760,-485),mosque=(-672,-640),palace=(-720,-563),east=(-480,-440),island=(CX,CY),small=(-580,-480))
for k,(g,r,f) in MODEL.items():
    out['models'][k]=dict(near=pack(g,CEN[k]),far=pack(f,CEN[k]),**(dict(rail=pack(r,CEN[k])) if r.V else {}));print(k,'near',g.tris(),'rail',r.tris() if r.V else 0,'far',f.tris())
json.dump(out,open('site/tahrir.json','w'),separators=(',',':'));print('kB',len(open('site/tahrir.json').read())//1000,'inst',{k:(len(v['l'])//4,v['m']['nt']) for k,v in out['inst'].items()},'palms',len(PALMS)//3,'solids',len(out['solids']),'ground tris',len(ground['pave'][1])//3,len(ground['road'][1])//3)
