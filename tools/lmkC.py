def sphinx(lo=False):
    x0,y0,x1,y1=-10009.9,-8181.5,-9934.7,-8162.4;cx,cy=(x0+x1)/2,(y0+y1)/2;z=gzg(cx,cy)-.1;m=M();s=SPHINX(lo);m.join(s,None,(cx,cy,z))
    # masonry skin on paws and flanks, stela between the paws
    m.box(cx+17.5,cy,z,.8,2.2,3.6,0,GRAN);m.prism(Bx(cx+14,cy-2.4,cx+30,cy+2.4),z-.2,z+.35,STONE,(.92,.85,.75))
    for y in(-1,1):m.prism(Bx(cx+16.7,cy+y*2.0-.35,cx+24,cy+y*2.0+.35),z,z+1.1,STONE,(.95,.88,.78))
    p=Polygon([(cx-33,cy-7),(cx-33,cy+7),(cx-15,cy+9.2),(cx+14,cy+6),(cx+36.5,cy+7.4),(cx+36.5,cy-7.4),(cx+14,cy-6),(cx-15,cy-9.2)]);return m,[(p,20)],(cx,cy),z,[p.buffer(1.5)]
PYRS=[('Khafre',-10633.7,-8093.4,215.2,143.5,49.5),('Khufu',-10298.5,-7740.9,230.3,146.6,39.3),('Menkaure',-10872.4,-8479.2,103.4,65.5,48.7)]
def blocks(lo=False):
    m=M();rg=np.random.default_rng(8);so=[]
    def rock(x,y,z,s,a,tilt):
        l,w,h=s;v=np.array([(sx*l/2*(1-rg.uniform(0,.16)),sy*w/2*(1-rg.uniform(0,.16)),sz*h*(1-rg.uniform(0,.12))) for sz in(0,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]);c,t=math.cos(a),math.sin(a);R=np.array([[c,-t,0],[t,c,0],[0,0,1]]);c2,s2=math.cos(tilt),math.sin(tilt);R=R@np.array([[1,0,0],[0,c2,-s2],[0,s2,c2]]);v=v@R.T+np.array([x,y,z-.25*h])
        cl=(.98*rg.uniform(.85,1.08),.93*rg.uniform(.85,1.05),.82)
        for q in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
            p=v[list(q)];n=np.cross(p[1]-p[0],p[2]-p[0]);n/=max(np.linalg.norm(n),1e-9);m.add(p,n,[[0,1,2],[0,2,3]],ROCK,cl)
    for nm,cx,cy,sd,H,b in PYRS:
        N=0 if lo else int(sd*2.6)
        for i in range(N):
            e=rg.integers(4);t=rg.uniform(-.5,.5)*sd;o=sd/2+abs(rg.normal(0,1))*5.5+.2;x,y=[(t,o),(t,-o),(o,t),(-o,t)][e];s=rg.uniform(.45,1.) if o<sd/2+9 else rg.uniform(.25,.7);x+=cx;y+=cy;z=gzg(x,y)
            rock(x,y,z,(1.7*s+.4,1.15*s+.3,.95*s+.15),rg.uniform(0,6.28),rg.uniform(-.3,.3))
        if nm=='Khufu':   # north entrance: gabled lintels, and the lower tunnel used today
            fy=lambda h:cy+sd/2-1.5-(sd/2-1.5)*h/H
            hz=17.;x=cx+7.3;y=fy(hz+1.2)+.35;fr=(np.array([x,y,b+hz]),np.array([-1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]));T1=(.80,.70,.56)
            for k,(q,d) in enumerate(((0,.0),(1.3,-1.1))):m.extr(Polygon([(-4.2,3.0+q),(0,6.2+q),(4.2,3.0+q),(4.2,4.4+q),(0,7.6+q),(-4.2,4.4+q)]),fr,-8.,d,ROCK,T1)
            m.extr(rect(-3.4,-1.,3.4,3.0).union(Polygon([(-3.4,3.),(3.4,3.),(3.4,3.6),(0,6.2),(-3.4,3.6)])).difference(rect(-1.05,0,1.05,2.3)),fr,-7.,-.7,ROCK,(.72,.62,.49));m.extr(rect(-1.05,0,1.05,2.3),fr,-7.,-2.,GLASS)
            hz=7.;y=fy(hz);x=cx+.5;fr=(np.array([x,y+.9,b+hz]),np.array([-1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]));m.extr(arch(0,2.6,0,3.0,'round',7),fr,-.4,.0,GLASS)
            n=2 if lo else 16
            for k in range(n):m.box(cx+.5+(1-k/n)*10,fy(hz*k/n)+1.6,b-1,11./n+.6,2.2,hz*k/n+1.,0,STONE,(.98,.9,.78))
    c=(-10580.,-8110.);return m,so,c,45.,[]
def khan(lo=False):
    m=M();so=[];rg=np.random.default_rng(12);nm=json.load(open('site/buildings.json'));P=[Polygon(np.array(r[4][0]).reshape(-1,2)/10).buffer(0) for r in nm if r[5]!=9];P=[p for p in P if 1880<p.centroid.x<2190 and -270<p.centroid.y<340];T_=shapely.STRtree(P);REGN=Bx(1925,-245,2125,45);out=0
    if lo:m.box(2040,-100,0,.1,.1,.1);return m,so,(2040.,-60.),0.,[]
    HUE=[(1.1,.25,.12),(.12,.45,.9),(.95,.62,.10),(.10,.62,.32),(.75,.12,.45),(.9,.85,.7),(.55,.16,.10),(.15,.18,.45)]
    def P3(fr,u,v,d):return fr[0]+fr[1]*u+fr[2]*v+fr[3]*d
    def lantern(x,y,z,s,k,h):
        g=HUE[k%6];g=(min(1.6,g[0]*1.3),min(1.5,g[1]*1.3),min(1.6,g[2]*1.3));m.lathe(x,y,z,[(.03*s,0),(.19*s,.12*s)],5,BRNZ,(2.6,2.,1.),smooth=False,cap=False);m.lathe(x,y,z+.12*s,[(.17*s,0),(.21*s,.16*s),(.15*s,.36*s)],5,GLOW,g,smooth=False,cap=False);m.lathe(x,y,z+.48*s,[(.19*s,0),(.05*s,.18*s),(.012,h)],4,BRNZ,(2.6,2.,1.),smooth=False,cap=False)
    def rugs(fr,u,w):
        for i in range(3):
            c=HUE[rg.integers(8)];x=u-w/2+(i+.5)*w/3;z=.55+rg.uniform(-.1,.2);m.extr(rect(x-w*.15,z,x+w*.15,z+1.9),fr,.03,.07,CLOTH,(c[0]*.55,c[1]*.45,c[2]*.45));m.extr(rect(x-w*.12,z+.1,x+w*.12,z+1.8).difference(rect(x-w*.09,z+.2,x+w*.09,z+1.7)),fr,.07,.075,CLOTH,(.8,.62,.35),back=False);m.extr(Polygon([(x,z+.5),(x+w*.06,z+.95),(x,z+1.4),(x-w*.06,z+.95)]),fr,.07,.078,CLOTH,HUE[rg.integers(8)],back=False)
    def brass(fr,u,w):
        for i in range(11):
            x=u+rg.uniform(-w/2+.2,w/2-.2);z=rg.uniform(1.0,2.7);r=rg.uniform(.12,.27);m.extr(circ(x,z,r,12),fr,.03,.07,GILT,(rg.uniform(.7,1.),rg.uniform(.5,.85),.55));m.extr(circ(x,z,r*.62,10),fr,.07,.085,BRNZ,(3.,2.1,.9),back=False)
        shelf(fr,u,w,.85,0)
    def shelf(fr,u,w,h,kind):
        d=.46;m.extr(rect(u-w/2,0,u+w/2,h),fr,.02,d,WOOD,(1.5,1.3,1.));n=int(w/.3);a=math.atan2(fr[1][1],fr[1][0])
        for i in range(n):
            x=u-w/2+(i+.5)*w/n;p=P3(fr,x,h,.25)
            if kind==0:
                s=rg.uniform(.7,1.25);m.lathe(p[0],p[1],p[2],[(.05*s,0),(.11*s,.12*s),(.04*s,.24*s),(.06*s,.38*s)],7,GILT if rg.random()<.6 else BRNZ,(1.,.8,.6),cap=False)
            else:
                c=HUE[rg.integers(8)];m.box(p[0],p[1],p[2],.2,.26,rg.uniform(.06,.22),a,CLOTH,(c[0]*.35+.25,c[1]*.35+.22,c[2]*.35+.16))
    def spice(fr,u,w):
        n=max(3,int(w/.5));SP=[(.85,.28,.05),(.95,.62,.08),(.45,.18,.08),(.75,.08,.05),(.40,.42,.14),(.9,.80,.55),(.25,.12,.07)]
        for i in range(n):
            p=P3(fr,u-w/2+(i+.5)*w/n,0,.28);m.lathe(p[0],p[1],p[2],[(.17,0),(.215,.12),(.205,.42),(.225,.50),(.21,.51)],9,CLOTH,(.78,.66,.46),cap=False);c=SP[rg.integers(7)];m.lathe(p[0],p[1],p[2]+.46,[(.205,0),(.10,.12),(.01,.20)],9,CLOTH,c,cap=False)
    def cloth(fr,u,w):
        m.extr(rect(u-w/2,2.25,u+w/2,2.31),fr,.02,.42,WOOD);n=int(w/.24)
        for i in range(n):
            x=u-w/2+(i+.5)*w/n;c=HUE[rg.integers(8)];l=rg.uniform(.9,1.6);m.extr(Polygon([(x-.11,2.25-l),(x+.11,2.25-l),(x+.05,2.25),(x-.05,2.25)]),fr,.10+.05*(i%3),.24+.05*(i%3),CLOTH,(c[0]*.8,c[1]*.75,c[2]*.75))
    def lamps(fr,u,w):
        for i in range(int(w/.42)):
            p=P3(fr,u-w/2+(i+.5)*.42,0,rg.uniform(.22,.42));s=rg.uniform(.6,1.1);zt=rg.uniform(1.95,2.45);lantern(p[0],p[1],zt,s,rg.integers(6),2.95-zt-.48*s)
        m.extr(rect(u-w/2,2.94,u+w/2,3.0),fr,.02,.5,WOOD);shelf(fr,u,w,.8,0)
    kinds=[rugs,brass,spice,cloth,lamps,lambda f,u,w:shelf(f,u,w,.9,1)]
    for e in json.load(open('site/streets.json')):
        if e[0]>1 or e[3]:continue
        l=shapely.LineString(np.array(e[4],float).reshape(-1,2)/10);W=e[1]/10
        if l.length<6 or not REGN.contains(l.centroid) or W>6.2:continue
        used={1:-9.,-1:-9.}
        for d in np.arange(2.2,l.length-2,2.9):
            p=V2(l.interpolate(d).coords[0]);q=V2(l.interpolate(d+.3).coords[0]);t=(q-p)/np.hypot(*(q-p));n=np.array([-t[1],t[0]]);hit={}
            for s in(1,-1):
                r=shapely.LineString([p,p+n*s*5.5]);j=T_.query(r,'intersects');best=None
                for k in j:
                    b=P[k].exterior;i=b.intersection(r)
                    if i.is_empty:continue
                    dd=i.distance(shapely.Point(p))
                    if best is None or dd<best[0]:best=(dd,k)
                if best:hit[s]=best
            for s,(dd,k) in hit.items():
                if dd+hit.get(-s,(5,0))[0]<2.5 or rg.random()>.62:continue
                hp=p+n*s*dd;b=P[k].exterior;sv=b.project(shapely.Point(hp));cs=np.array(b.coords);cum=np.r_[0,np.cumsum(np.hypot(*np.diff(cs,axis=0).T))];i=min(np.searchsorted(cum,sv)-1,len(cs)-2);i=max(i,0);a_,b_=cs[i],cs[i+1];L=cum[i+1]-cum[i];u=sv-cum[i];w=2.35
                if L<w+.4 or u<w/2+.15 or u>L-w/2-.15:continue
                if not shapely.geometry.polygon.LinearRing(cs).is_ccw:a_,b_=b_,a_;u=L-u
                fr,_=fr_edge(a_,b_,.0);
                if fr[3][:2]@(p-hp)<0:continue
                c0=P3(fr,u,0,.8)[:2]
                if any(shapely.Point(c0).distance(shapely.Point(z))<2.5 for z in placed):continue
                placed.append(c0);K=kinds[rg.integers(6)];K(fr,u,w);out+=1
                if K in(brass,spice,lamps,kinds[5]):so.append((af.affine_transform(Bx(u-w/2,.0,u+w/2,.48),[fr[1][0],fr[3][0],fr[1][1],fr[3][1],fr[0][0],fr[0][1]]),1))
            # strings of lanterns and cloth across the alley
            if len(hit)==2 and rg.random()<.9:
                w0=hit[1][0]+hit[-1][0]
                if 2.2<w0<7.5:
                    A=p+n*hit[1][0];B=p-n*hit[-1][0]
                    if rg.random()<.80:
                        nn=max(2,int(w0/.8));zz=4.3+rg.uniform(-.2,.5);pts=[(A+(B-A)*i/12,zz-.45*(1-(2*i/12-1)**2)) for i in range(13)]
                        for (a0,z0),(a1,z1) in zip(pts[:-1],pts[1:]):
                            f_=fr_edge(a0,a1,0)[0];L_=np.hypot(*(a1-a0));m.flat(Polygon([(0,z0),(L_,z1),(L_,z1+.02),(0,z0+.02)]),f_,0,BRNZ);m.flat(Polygon([(0,z0),(L_,z1),(L_,z1+.02),(0,z0+.02)]),f_,0,BRNZ,W3,True)
                        for i in range(nn):
                            f=(i+.5)/nn;z_=zz-.45*(1-(2*f-1)**2);q=A+(B-A)*f;s=rg.uniform(.75,1.25);lantern(q[0],q[1],z_-.72*s,s,rg.integers(6),.24*s)
                    else:
                        c=HUE[rg.integers(8)];z0=4.6+rg.uniform(0,.8);t2=t*1.05
                        for i in range(8):
                            f0,f1=i/8,(i+1)/8;za,zb=[z0-.5*(1-(2*f-1)**2) for f in(f0,f1)];a0,a1=A+(B-A)*f0,A+(B-A)*f1;v=[[*(a0-t2),za],[*(a1-t2),zb],[*(a1+t2),zb],[*(a0+t2),za]];nv=np.cross(np.array(v[1])-v[0],np.array(v[2])-v[0]);nv/=np.linalg.norm(nv);sgn=1 if nv[2]>0 else -1;cl=(c[0]*.6+.25,c[1]*.6+.22,c[2]*.6+.2);m.add(v,nv*sgn,[[0,1,2],[0,2,3]] if sgn>0 else [[0,2,1],[0,3,2]],CLOTH,cl);m.add(v,-nv*sgn,[[0,2,1],[0,3,2]] if sgn>0 else [[0,1,2],[0,2,3]],CLOTH,cl)
    print('stalls',out);json.dump([[float(v) for v in q] for q in placed],open('lm_out/stalls.json','w'));return m,so,(2040.,-60.),0.,[]
placed=[]
REGC=dict(sphinx=('The Great Sphinx',sphinx,dict(mx=0,R=9.)),blocks=('Pyramid stones',blocks,dict(mx=0,R=5.)),khan=('Khan el-Khalili',khan,dict(mx=0,R=2.5)))
