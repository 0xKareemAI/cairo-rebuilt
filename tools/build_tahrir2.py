# ------------------------------------------------------------------ streets: real widths and lines, so traffic, walkers, lamps and road paint follow the new layout
AREA=U([AREA,P([(-631,-226),(-619,-226),(-616.5,-258.2),(-632.5,-258.2)]),P([(-610.6,-226),(-601.5,-224),(-584,-258.2),(-600.5,-258.2)])]);ASPH=U([AREA.difference(PAVE),RAMP1,RAMP3]).buffer(0)
mv={};row={}
def ring(x,y,r):a=math.atan2(y-CY,x-CX);return(CX+r*math.cos(a),CY+r*math.sin(a))
RR={13:(39.6,115),14:(39.6,115),20:(39.8,120),15:(39.6,115),16:(40.2,125),17:(41.3,140),18:(41.8,145),19:(43.4,175)}
def rad(x,y):
    a=math.degrees(math.atan2(y-CY,x-CX))%360
    return float(np.interp(a,[0,60,100,140,180,215,235,270,300,325,360],[39.6,39.6,39.6,40.,41.2,41.8,42.6,43.6,42.6,40.6,39.6]))
pts=lambda i:np.array(ST[i][4],float).reshape(-1,2)/10
for i in RR:
    q=pts(i)
    # finer points, so the kerb line reads as a circle
    l=LineString(q);n=max(2,int(l.length/4)+1);new=[]
    for k,d in enumerate(np.linspace(0,l.length,n)):
        x,y=l.interpolate(d).coords[0];new.append(ring(x,y,rad(x,y)))
    for a,b in((q[0],new[0]),(q[-1],new[-1])):mv[tuple(np.round(a,1))]=b
    row[i]=[RR[i][1],new]
def setp(i,w,p=None):row[i]=[w,None if p is None else [tuple(map(float,x)) for x in p]]
M_=lambda a,b:mv.__setitem__(tuple(np.round(np.array(a,float),1)),tuple(map(float,b)))
key=lambda p:tuple(np.round(np.array(p,float),1))
end=lambda i,k:key(pts(i)[k])
# El Tahrir street, both ways
M_(end(3316,-1),(-567,-499.5));M_(end(3317,-1),(-585,-505.6));M_(end(3318,-1),(-679.3,-518.6));M_(end(3319,-1),(-693,-521.2));M_(end(3320,-1),(-707.3,-523.6))
setp(3316,120);setp(3317,120);setp(3318,125,[(-585,-505.6),(-600,-508.4),(-640,-513.2),(-679.3,-518.6)]);setp(3319,125);setp(3320,115);setp(3321,85)
M_(end(2845,0),(-671,-531.6));M_(end(2845,-1),(-664,-530.4));M_(end(2846,-1),(-595,-525.2))
setp(2844,70);setp(2845,72);setp(2846,74,[(-664,-530.8),(-640,-528.1),(-610,-525.4),(-595,-525.2)]);setp(2847,105,[(-595,-525.2),(-572,-526),(0,0)])
# Meret Basha, both ways
for i in(1378,1379,1380,1381,1382,1383,1384,1385,1386,1387,1388):setp(i,155)
setp(1378,120);setp(1387,140);row[1388]=[132,[tuple(pts(1387)[-1]),(-549.6,-453),(-547.5,-476),(0,0)]];setp(1377,130);setp(65,115);setp(64,150);setp(63,155)
for i in(25,26,27,28,29,30,31):setp(i,155)
setp(28,155);M_(end(27,-1),(-526,-401));M_(end(3575,-1),(-490.8,-450.8));M_(end(3576,-1),(-496.2,-440.6));M_(end(829,-1),(-436,-497.6))
setp(26,125,[(-490.8,-450.8),(-496.2,-440.6)]);setp(25,125);row[25]=[125,[(0,0),(-484.6,-464),(-490.8,-450.8)]];setp(27,128,[(-496.2,-440.6),(-510.5,-421),(-526,-401)]);setp(28,150,[(-526,-401),(-541,-378)]);M_(end(28,-1),(-541,-378))
setp(3575,70,[tuple(pts(3575)[0]),(-446,-491.4),(-467,-471.6),(-490.8,-450.8)]);setp(3576,75,[(-490.8,-450.8),(-496.2,-440.6)])
M_(end(9753,0),(-554.5,-413));M_(end(9753,-1),(-535.5,-433))
setp(9753,70,[(-554.5,-413),(-551,-422),(-544,-430.5),(-535.5,-433)]);setp(9754,70,[(-535.5,-433),(-527.5,-429),(-523.4,-420),(-523,-410),(-526,-401)])
# south side
setp(5054,185);setp(5053,150);M_(end(5054,0),(-467.5,-592.5));setp(3199,86,[(-467.5,-592.5),(-485,-590.4),(-502,-585.2),(-524,-581.1),(-535,-579.9),(-546,-579.4),(-556,-582.3),(-567,-590)])
setp(3577,170);setp(3578,170);setp(3579,85);setp(3200,85);setp(1194,95);setp(829,72,[(0,0),(-460,-511.6),(-450.5,-505.4),(-443,-499.6),(-436,-497.6)]);setp(40,80);setp(830,75)
M_(end(3577,-1),(-563.5,-563.5));M_(end(3578,-1),(-575.5,-583))
# service road between the garage and the hotel: one real street instead of the tunnel ramps the map has underneath
setp(10441,165,[(-706.5,-312),(-706,-372)]);setp(10442,165,[(-706,-372),(-706,-396.4)]);setp(12254,165);setp(12253,165,[(-706.6,-502),(-706.6,-425.3)]);setp(12202,165);setp(10444,165);setp(10024,165,[(-711,-252.6),(-706.5,-308)]);setp(10440,165)
M_(end(10440,0),(-706.5,-308));M_(end(10440,-1),(-706.5,-312));M_(end(10441,-1),(-706,-372));M_(end(10442,-1),(-706,-396.4));M_(end(10444,0),(-706.6,-502));M_(end(10444,-1),(-706.8,-507));M_(end(12253,-1),(-706.6,-425.3));M_(end(12254,-1),(-706.,-396.4));M_(end(12202,-1),(-707.3,-523.6))
# ways that are ramps and tunnels under the square become garden paths for people
WALKS={10386:[(-692,-321),(-645,-321)],10387:[(-662.5,-271),(-662.5,-310)],10388:[(-645,-321),(-645,-376)],10443:[(-690,-376),(-645,-376)],12203:[(-645,-376),(-600,-379)],12204:[(-690,-376),(-687.5,-460)],12205:[(-639,-376),(-639,-452)],12206:[(-690,-496),(-640,-492)],12207:[(-640,-492),(-600,-487)],12228:[(-600,-487),(-575,-483)],12229:[(-600,-487),(-566,-436)],12230:[(-687.5,-460),(-690,-496)],12231:[(-615,-395),(-607,-425),(-627,-452)],12232:[(-650.5,-424),(-650.5,-446)],12233:[(-671,-345),(-657,-345)],12234:[(-653,-374),(-653,-398)],12235:[(-690,-345),(-690,-376)],12236:[(-690,-321),(-690,-345)],10426:[(-660,-541),(-650,-551),(-641,-572)],10427:[(-660,-566),(-634,-594),(-606,-571)],10382:[(-622,-350),(-608,-377)],10383:[(-575,-425),(-567,-470)],10384:[(-606,-546),(-582,-547)],10385:[(-634,-594),(-628.5,-600.5)],12208:[(-606,-571),(-590,-575)],12287:[(-548,-569),(-512,-575.6),(-498,-576.6),(-482,-581.5)],12242:[(-560,-596),(-545,-606),(-535,-632),(-530,-662)],12243:[(-572,-611),(-556,-640)]}
for i,p in WALKS.items():row[i]=['w',p]
PATCH=[]
for i,e in enumerate(ST):
    if e[3]:continue
    q=np.array(e[4],float).reshape(-1,2)/10
    if not((q[:,0]>-780).any() and (q[:,0]<-400).any() and (q[:,1]>-760).any() and (q[:,1]<-200).any()):continue
    n=[tuple(x) for x in q];ch=False;c,w=e[0],e[1]
    if i in row:
        w0,p=row[i];ch=True
        if w0=='w':c,w=0,26
        else:w=w0
        if p:n=[x if x!=(0,0) else None for x in p]
        if n[-1] is None:n[-1]=mv[key(q[-1])]
        if n[0] is None:n[0]=mv[key(q[0])]
    if i not in WALKS:
        for k in(0,-1):
            if key(q[k]) in mv:n[k]=mv[key(q[k])];ch=True
    if ch:PATCH.append([i,int(e[4][0]),int(e[4][1]),c,int(w),[int(round(v*10)) for x in n for v in x]])
print('streets changed',len(PATCH))
STN={r[0]:r for r in PATCH}
# nothing stands on a carriageway or in the middle of a path
CAR=U([LineString(np.array(r[5],float).reshape(-1,2)/10).buffer(r[4]/20+.15,cap_style='flat') for r in PATCH if r[3]>0]);WLK=U([LineString(np.array(r[5],float).reshape(-1,2)/10).buffer(.55) for r in PATCH if r[3]==0])
HEDGE=HEDGE.difference(WLK.buffer(.55))
RAD=dict(tub=1.,flower=1.1,bench=1.,olive=.4,shrub=.6)
for k in I:I[k]=[v for v in I[k] if CAR.distance(Point(v[:2]))>RAD.get(k,.1) and WLK.distance(Point(v[:2]))>RAD.get(k,.1)-.1]
PALMS=[v for j in range(0,len(PALMS),3) for v in PALMS[j:j+3] if CAR.distance(Point(PALMS[j]/10,PALMS[j+1]/10))>.35 and WLK.distance(Point(PALMS[j]/10,PALMS[j+1]/10))>.2]
for k in('tub',):SOLID+=[[1.6,af.rotate(RECT(x-.85*s,y-.85*s,x+.85*s,y+.85*s),0,origin=(x,y))] for x,y,a,s in I[k]]
SOLID+=[[.6,af.rotate(RECT(x-1.3,y-.65,x+1.3,y+.65),a,origin=(x,y),use_radians=True)] for x,y,a,s in I['flower']]+[[.5,af.rotate(RECT(x-1.2,y-.3,x+1.2,y+.3),a,origin=(x,y),use_radians=True)] for x,y,a,s in I['bench']]
SOLID+=[[1.,q.simplify(.15)] for q in polys(HEDGE.buffer(-.1))]+[[.9,q.simplify(.1)] for q in polys(HED2)]
# ------------------------------------------------------------------ buildings
RG=[np.array(b[4][0],float).reshape(-1,2)/10 for b in B]
near=[i for i in range(len(B)) if -900<RG[i][:,0].mean()<-350 and -800<RG[i][:,1].mean()<-200];PB={i:P(RG[i]).buffer(0) for i in near}
def at(x,y,h=None):
    c=[i for i in near if PB[i].contains(Point(x,y)) and (h is None or abs(B[i][0]/10-h)<.6)];return c[0] if c else None
def ring_of(i):return orient(PB[i],1)
OWN=set()
def blind(a,b,own):
    d=b-a;l=np.hypot(*d);n=np.array([d[1],-d[0]])/l;m=0
    for t in(.2,.5,.8):
        q=Point(a+d*t+n*1.4)
        if any(j not in own and PB[j].contains(q) for j in near):m+=1
    return m>1
# patterns: bay, floor -- must match PT in site/tahrir.js
BAY={1:3.7,2:3.7,3:4.,4:5.2,5:7.6,6:3.1,7:3.6,8:3.2,9:3.7,10:4.2,11:3.2,12:3.3,13:3.2,14:3.,15:3.6};
SL=(1.02,1.0,.96);RAILS={}
def facade(g,r,ring,z0,H,s,own=(),bl=True):
    """walls with drawn windows; balconies, fins and cornices are real"""
    ring=orient(ring,1);c=np.array(ring.exterior.coords)[:,:2];gh=s.get('gh',0);fl=s['fl'];n=max(1,round((H-gh)/fl));f=(H-gh)/n;col=s.get('col',W3);z1=z0+gh+n*f;wash=s.get('wash',0);lp=s.get('lamp',0)
    for a,b in zip(c[:-1],c[1:]):
        d=b-a;l=np.hypot(*d)
        if l<.05:continue
        t=d/l;o=np.array([t[1],-t[0]]);bd=bl and blind(a,b,own)
        if bd or l<s.get('minl',1.9):
            g.wall(a,b,z0,z1,PLAIN,col,wash=0 if bd else wash,lamp=z0+gh+lp,ao=(.85,1.))
        else:
            m=max(1,round(l/BAY[s['pat']]))
            if gh:g.wall(a,b,z0,z0+gh,SHOP if s.get('gpat',9)==9 else WALL,s.get('gcol',col),s.get('gpat',9),(0,max(1,round(l/BAY[s.get('gpat',9)])),0,1),ao=(.9,1))
            g.wall(a,b,z0+gh,z1,WALL,col,s['pat'],(0,m,0,n),wash,z0+gh+lp)
            bw=l/m
            A=math.atan2(t[1],t[0])
            for k in range(m+1):
                if s.get('fin') and (k%s.get('finstep',1)==0):
                    q=a+t*k*bw+o*s['fin'][1]/2
                    if .2<k*bw<l-.2 or s.get('finends'):g.box(*q,z0+gh+s.get('fz',0),s['fin'][0],s['fin'][1],z1-z0-gh-s.get('fz',0)-s.get('ft',0),A,PLAIN,s.get('fcol',col),bottom=False,wash=wash*1.3,lamp=z0+gh+lp)
            bk=s.get('balc')
            for fi in range(n):
                run=None
                for k in range(m+1):
                    on=k<m and bk is not None and bk(k,m,fi,n,l)
                    if on and run is None:run=k
                    if not on and run is not None:
                        u0,u1=run*bw+.18,k*bw-.18;u0,u1=(0.,l) if s.get('wrap') and run==0 and k==m else (u0,u1);D=s.get('bd',1.05);z=z0+gh+fi*f;mid=a+t*(u0+u1)/2+o*D/2;w=u1-u0;run=None
                        g.box(*mid,z-.16,w,D,.2,A,PLAIN,SL if s.get('rail','iron')=='iron' else col,bottom=True,ao=(.7,1.))
                        e=a+t*u0+o*(D-.04);h=a+t*u1+o*(D-.04)
                        if s.get('rail','iron')=='iron':
                            r.wall(e,h,z+.04,z+1.02,RAIL,s.get('rcol',(.16,.15,.14)),0,(0,w,0,1));
                            if not(s.get('wrap')):r.wall(a+t*u0,e,z+.04,z+1.02,RAIL,s.get('rcol',(.16,.15,.14)),0,(0,D,0,1));r.wall(h,a+t*u1,z+.04,z+1.02,RAIL,s.get('rcol',(.16,.15,.14)),0,(0,D,0,1))
                        else:g.box(*(a+t*(u0+u1)/2+o*(D-.06)),z+.04,w,.12,.95,A,PLAIN,s.get('pcol',col),wash=wash*.8,lamp=z);
            for z,out,h in s.get('corn',()):
                zc=z if z>0 else z1+z;g.box(*(a+d/2+o*out/2),zc,l+out*1.6,out,h,A,PLAIN,s.get('ccol',col),bottom=True,ao=(.8,1.))
                if s.get('led'):g.box(*(a+d/2+o*(out+.05)),zc-.10,l+out,.08,.09,A,GLOW,s.get('ledc',(1.,.74,.40)),bottom=True)
    g.flat(ring.buffer(-.02),z1,s.get('roof',PLAIN),(.74,.70,.64));pp=s.get('par',.9)
    if pp:
        q=ring.difference(ring.buffer(-.3,join_style='mitre'));g.prism(q,z1,z1+pp,PLAIN,col)
    return z1+pp
MODEL={}
def model(k):MODEL[k]=(G(),G(),G());return MODEL[k]    # near, near railings (see-through), far
def both(k,fn):
    g,r,f=MODEL[k];fn(g,r,False);d=G();fn(f,d,True)
low=lambda s:{**s,'balc':None,'fin':None,'corn':()}
def fac(g,r,lo,ring,z0,H,s,own=(),bl=True):
    return facade(g,r,ring,z0,H,low(s) if lo else s,own,bl)
TOP=PLAIN
# ---- the Mogamma
model('mogamma');MF=P([(-609.9,-632.2),(-656.6,-675.4),(-654.1,-687.4),(-632.8,-692.8),(-533.6,-716.5),(-519.5,-712.),(-521.5,-673),(-536,-673),(-536,-686.5),(-544,-686.4),(-552,-685.),(-560.5,-682.4),(-569,-679.),(-577,-675.4),(-584.5,-671.6),(-592,-667.2),(-600.5,-661),(-606.8,-650.2),(-600.3,-643.1)])
def mogamma(g,r,lo):
    C=(1.16,1.08,.93);S=dict(pat=1,gpat=2,gh=5.2,fl=3.5,col=C,gcol=(1.02,.95,.82),wash=1.,lamp=6.5,fin=(.62,.26),fz=0,ft=.3,par=1.0,corn=((-.35,.35,.35),),roof=PLAIN)
    tipE=RECT(-540,-682,-515,-660);tipW=P([(-612,-628),(-625,-642),(-611,-656),(-596,-642)])
    b1=MF.difference(U([tipE,tipW])).buffer(-.02);b1=max(polys(b1),key=lambda p:p.area);b2=MF.difference(U([RECT(-540,-696,-515,-660),P([(-606,-622),(-640,-655),(-622,-670),(-590,-640)]),RECT(-660,-680,-641,-690)]));b2=max(polys(b2),key=lambda p:p.area)
    fac(g,r,lo,MF,0,30.,S,bl=False);S2={**S,'gh':0,'wash':.8,'lamp':0,'par':.8,'fin':(.62,.2)}
    fac(g,r,lo,b1.buffer(-.3,join_style='mitre'),30.6,7.1,{**S2,'fl':3.55},bl=False);fac(g,r,lo,b2.buffer(-.6,join_style='mitre'),37.4,3.7,S2,bl=False)
    t=b2.buffer(-3.6,join_style='mitre');z=fac(g,r,lo,t,40.8,4.1,{**S2,'fin':None,'wash':0,'corn':((-.3,.5,.4),),'led':True,'ledc':(1.,.86,.6)},bl=False)
    if lo:return
    for x,y,h in((-560,-697,9),(-575,-693,14),(-600,-684,11),(-618,-679,15),(-548,-700,12),(-588,-689,7)):g.lathe(x,y,44,[(.09,0),(.06,h)],5,METAL,(.6,.6,.6))
    g.box(-590,-688,44.6,9,5,3.2,.26,PLAIN,C);g.box(-556,-698,44.6,7,5,3.,.26,PLAIN,C)
    # the framed middle of the curved front, its hood and the arches below
    a,b=np.array((-586,-670.9)),np.array((-568,-679.4));d=b-a;l=np.hypot(*d);t=d/l;
    a,b=b,a;d=b-a;t=d/l;o=np.array([t[1],-t[0]]);A=math.atan2(t[1],t[0]);
    if o[1]<0:o=-o
    for k in range(6):g.box(*(a+d*k/5+o*.7),0,.9,1.2,36.6,A,PLAIN,C,wash=1.1,lamp=7)
    g.box(*(a+d/2+o*.8),36.2,l+2.6,1.9,1.1,A,PLAIN,C,bottom=True);g.box(*(a+d/2+o*.75),6.0,l+1.4,1.5,1.0,A,PLAIN,C,bottom=True)
    for k in range(5):
        q=a+d*(k+.5)/5+o*1.36;m=KM();aw=l/5-1.0;pl=_k['arch'](0,aw,0,5.2,'round',10);fr=(np.array([*q,0.02]),np.array([*(-t if np.cross(np.r_[-t,0],[0,0,1])@np.r_[o,0]>0 else t),0.]),np.array([0,0,1.]),np.array([*o,0.]));m.flat(pl,fr,.0,0);g.kit(m,GLASS,(.35,.33,.3))
    g.box(*(a+d/2+o*.95),0,l+1.2,.8,6.,A,PLAIN,C)
both('mogamma',mogamma);SOLID.append([44,MF])
# ---- the hotel by the museum: long gently bent slab, turquoise box on its roof, painted relief along its foot
model('hotel');i5,i6,i7=at(-812,-300,10.6),at(-843,-290,42.6),at(-832,-340,52.2);WH=(1.5,1.52,1.6)
def ritz(g,r,lo):
    pod=PB[i5].simplify(.6);fac(g,r,lo,pod,0,9.6,dict(pat=15,fl=4.8,col=WH,par=.8,minl=6.,corn=((-.4,.5,.5),)),(i5,i6,i7),False)
    c=orient(PB[i6].simplify(.2),1);q=np.array(c.exterior.coords);z0=14.4;n=10;f=3.22;z1=z0+n*f
    for a,b in zip(q[:-1],q[1:]):
        d=b-a;l=np.hypot(*d);t=d/l;o=np.array([t[1],-t[0]]);A=math.atan2(t[1],t[0])
        if l>30:
            m=round(l/4.)
            g.wall(a,b,9.6,z0,MURAL if o[0]>.5 else PLAIN,W3 if o[0]>.5 else WH,0,(0,l/4,0,1),wash=.8,lamp=9.6)
            g.wall(a,b,z0,z1,WALL,WH,3,(0,m,0,n))
            if lo:continue
            for k in range(n+1):g.box(*(a+d/2+o*.55),z0+k*f-.16,l,1.1,.22,A,WHITE,WH,bottom=True,ao=(.75,1))
            for k in range(m+1):g.box(*(a+t*min(max(k*l/m,.1),l-.1)+o*.5),z0,.16,1.0,n*f,A,WHITE,WH,bottom=False)
            r.wall(a+o*1.02,b+o*1.02,z0,z0+.001,RAIL)
            for k in range(n):g.wall(a+o*1.04,b+o*1.04,z0+k*f+.1,z0+k*f+.95,GLASS,(1.3,1.6,1.6))
        else:
            g.wall(a,b,9.6,z1+1.,WHITE,WH);a2,b2=a+d*.62+o*.03,a+d*.93+o*.03;g.wall(a2,b2,z0,z1,WALL,(.62,1.05,1.05),13,(0,2,0,n))
            if not lo:
                for k in range(n+1):g.box(*((a2+b2)/2+o*.7),z0+k*f-.16,np.hypot(*(b2-a2))+.5,1.4,.24,A,WHITE,WH,bottom=True)
    g.flat(c,z1+1.,PLAIN,(.8,.78,.74));top=PB[i7].buffer(-.6,join_style='mitre');n0=len(g.A);g.prism(top.buffer(.5,join_style='mitre'),z1+1.,z1+4.2,WALL,WH,False);
    for w in g.A[n0:]:
        if len(w)==4 and w[0,0]==WALL and w[0,4]==0:w[:,4]=14;w[:,5]/=3.;w[:,6]=[0,0,1,1]
    g.prism(top,z1+4.2,z1+11.2,TEAL,W3,wash=.55,lamp=z1+4.2)
    e=np.array(orient(top,1).exterior.coords)
    for a,b in zip(e[:-1],e[1:]):
        d=b-a;l=np.hypot(*d);o=np.array([d[1],-d[0]])/l
        if l>26 and b[1]>-337.5 and a[1]>-337.5:c_=a+d/2;t=d/l;g.wall(c_-t*13+o*.12,c_+t*13+o*.12,z1+6.1,z1+9.4,TEXT,W3,1,(0,1,0,1))
    if not lo:
        for y in(-312,-316,-322,-352):g.lathe(-834,y,z1+11.2,[(.12,0),(.07,5.5)],5,METAL,(.8,.8,.8))
    return z1
both('hotel',ritz);SOLID+=[[10,PB[i5]],[50,PB[i6]]]
# ---- the Arab League: white slab, colonnade on the long sides, a clock over the bare end wall
model('league');j2,j3=at(-805,-500,7.4),at(-750,-470,29.8);WA=(1.42,1.38,1.28)
def league(g,r,lo):
    fac(g,r,lo,PB[j2].difference(PB[j3].buffer(.05)).buffer(0) if 0 else PB[j2],0,9.4,dict(pat=5,fl=4.7,col=WA,par=.9,minl=5.,corn=((-.25,.3,.3),),wash=.7,lamp=.3),(j2,j3),False)
    c=orient(PB[j3],1);q=np.array(c.exterior.coords);H=36.
    for a,b in zip(q[:-1],q[1:]):
        d=b-a;l=np.hypot(*d);t=d/l;o=np.array([t[1],-t[0]]);A=math.atan2(t[1],t[0])
        if l>40:
            m=13;bw=l/m;g.wall(a,b,8.,30.8,WALL,WA,4,(0,m,0,6),.6,8.);g.wall(a,b,30.8,H,WALL,WA,4,(0,m,0,1))
            if not lo:
                for k in range(1,m):g.box(*(a+t*k*bw+o*.45),10.2,.7,.9,20.4,A,PLAIN,WA,wash=1.2,lamp=10)
                g.box(*(a+d/2+o*.45),30.4,l-2*bw+.7,.9,.7,A,PLAIN,WA,bottom=True);g.box(*(a+d/2+o*.5),33.9,l+1.,1.,.5,A,TEAL,(.5,.62,.5),bottom=True)
        else:
            w=[0,.24,.31,.44,.56,.69,.76,1.];sp=[0,13,0,4,0,13,0]
            for k in range(7):
                a1,b1=a+d*w[k],a+d*w[k+1];g.wall(a1,b1,8.,30.8,WALL if sp[k] else PLAIN,WA,sp[k],(0,1,0,6) if sp[k] else None,1.,8.)
            g.wall(a,b,30.8,H,PLAIN,WA,wash=.8,lamp=8.)
            if o[0]>.5 and not lo:
                m_=a+d*.5;g.box(*(m_+o*.5),33.2,3.6,1.5,4.2,A,PLAIN,WA,bottom=True);g.box(*(m_+o*.8),29.4,3.6,1.6,.2,A,PLAIN,WA,bottom=True)
                km=KM();fr=(np.array([*(m_+o*1.28),35.3]),np.array([*t,0.]),np.array([0,0,1.]),np.array([*o,0.]));km.extr(_k['circ'](0,0,1.35,24),fr,0,.05,0);g.kit(km,WHITE,(1.3,1.25,1.1));km=KM()
                for h in range(12):
                    an=h*math.pi/6;km.extr(af.rotate(RECT(-.05,.98,.05,1.24),-math.degrees(an),origin=(0,0)),fr,.05,.09,0)
                km.extr(af.rotate(RECT(-.06,-.1,.06,.75),-50,origin=(0,0)),fr,.05,.10,0);km.extr(af.rotate(RECT(-.04,-.1,.04,1.0),60,origin=(0,0)),fr,.05,.10,0);g.kit(km,METAL,(.2,.2,.2))
    g.flat(c,H,PLAIN,(.8,.76,.7));g.prism(c.difference(c.buffer(-.35,join_style='mitre')),H,H+1.,PLAIN,WA)
    if not lo:
        g.lathe(-752,-470,H,[(.12,0),(.07,9.)],6,METAL,(1.4,1.4,1.4));g.add([[-752,-470,H+5.6],[-748.2,-469.5,H+5.8],[-748.2,-469.5,H+8.2],[-752,-470,H+8.6]],(0,1,0),[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],CLOTH,(.05,.50,.22),0,[[0,0],[1,0],[1,1],[0,1]])
both('league',league);SOLID+=[[9.4,PB[j2]],[36,PB[j3]]]
# ---- Omar Makram mosque
model('mosque');k1,k2,k3=at(-690,-655,12),at(-655.6,-639,15),at(-670,-642,18);MS=(1.12,1.02,.84)
def mosque(g,r,lo):
    z=fac(g,r,lo,PB[k1].simplify(.5),0,11.,dict(pat=12,fl=5.5,col=MS,par=.7,minl=4.,corn=((-.35,.4,.35),),wash=.5,lamp=.3),(k1,k2,k3),False)
    g.prism(PB[k3],11,15.4,PLAIN,MS);g.box(-670,-642,15.4,11.6,11.6,.4,.79,PLAIN,(1.0,.6,.42))
    x,y=-656.1,-639.1;g.box(x,y,0,6.2,6.2,14.2,.80,PLAIN,MS,wash=1.1,lamp=.3)
    ro=.80+math.pi/4
    pr=[(4.3,14.2),(3.0,17.4),(3.0,30.2),(3.25,30.6),(3.5,31.6),(4.0,32.6),(4.0,33.0),(2.3,33.05),(2.3,34.6)] if not lo else [(4.3,14.2),(3.0,17.4),(3.0,31.),(4.0,32.6),(4.,33.8),(2.2,33.9),(1.9,44.5)]
    g.lathe(x,y,0,pr,4 if False else 8,PLAIN,MS,False,wash=1.2,lamp=15.)
    if lo:g.lathe(x,y,0,[(1.9,44.5),(1.5,45.4),(1.75,48.),(.2,50.4),(.05,53.)],8,PLAIN,MS);return
    for k in range(8):   # tall latticed niches, the balcony's pierced wall, two tiers of open columns
        a=(k+.5)*math.pi/4;c_,s_=math.cos(a),math.sin(a);rr=3.0*math.cos(math.pi/8)+.02;t=np.array([-s_,c_]);p0=np.array([x+rr*c_,y+rr*s_]);g.wall(p0-t*.55,p0+t*.55,18.6,28.6,WALL,(.8,.72,.6),12,(0,1,0,2),.6,18.)
        for z0,z1,R in((34.6,39.2,2.0),(39.6,43.2,1.45)):
            b=k*math.pi/4;g.lathe(x+R*math.cos(b),y+R*math.sin(b),z0,[(.2,0),(.17,.3),(.17,z1-z0-.5),(.3,z1-z0)],6,PLAIN,MS,wash=1.,lamp=z0)
        rr=4.0*math.cos(math.pi/8);p0=np.array([x+rr*c_,y+rr*s_]);w=4.0*math.sin(math.pi/8);r.wall(p0-t*w,p0+t*w,33.,34.2,RAIL,(1.0,.92,.76),1,(0,2*w,0,1),.8,32.);r.wall(p0+t*w,p0-t*w,33.,34.2,RAIL,(1.0,.92,.76),1,(0,2*w,0,1),.8,32.)
    g.lathe(x,y,0,[(1.1,34.6),(1.1,39.2),(2.35,39.2),(2.35,39.6),(.8,39.6),(.8,43.2),(1.75,43.2),(1.75,43.6),(1.3,44.),(1.2,45.6),(1.65,46.6),(1.7,47.8),(1.2,49.6),(.25,50.6),(.12,51.6),(.3,52.),(.1,52.4),(.05,54.)],8,PLAIN,MS,wash=1.1,lamp=34.6)
    for a,b in zip(*(lambda c:(c[:-1],c[1:]))(np.array(orient(PB[k1].simplify(.5),1).exterior.coords))):
        d=b-a;l=np.hypot(*d)
        if l<4:continue
        n=int(l/1.15);t=d/l
        for k in range(n):
            q=a+d*(k+.5)/n;g.box(*q,11.7,.62,.34,.95,math.atan2(t[1],t[0]),PLAIN,MS);g.box(*q,12.65,.3,.3,.4,math.atan2(t[1],t[0]),PLAIN,MS)
both('mosque',mosque);SOLID+=[[11,PB[k1]],[30,PB[k2].buffer(1.)]]
# ---- Tahrir Palace: old foreign ministry, white and ornate, lit along its mouldings
model('palace');p1=at(-745,-565,15)
def palace(g,r,lo):
    c=PB[p1].buffer(-1.2,join_style='mitre').buffer(1.2,join_style='mitre').simplify(.7);c=max(polys(c),key=lambda p:p.area);PC=(1.42,1.33,1.12)
    fac(g,r,lo,c,0,15.6,dict(pat=10,gpat=10,gh=0,fl=7.8,col=PC,wash=1.1,lamp=.4,par=1.1,minl=3.,fin=(.5,.35),corn=((7.4,.45,.5),(-.7,.8,.7)),led=True,balc=lambda k,m,f,n,l:f==1 and m>3 and k%4==1,bd=1.1,rail='wall'),(p1,),False)
    if not lo:g.box(-720,-563,16.6,18,14,2.4,-.1,PLAIN,PC,wash=.6,lamp=16)
both('palace',palace);SOLID.append([16,PB[p1]])
# ---- the east side: cream fronts, repainted alike, with brown shutters and lines of warm light
model('east');CR=(1.50,1.33,1.02);CR2=(1.55,1.40,1.12)
E1=dict(pat=6,gpat=9,gh=5.,fl=3.8,col=CR,wash=.62,lamp=.3,fin=(.42,.16),finstep=2,corn=((-.45,.9,.5),(4.75,.55,.35),(-4.1,.4,.25)),led=True,par=1.1,balc=lambda k,m,f,n,l:m>1 and (k%4 in(1,2) if m>4 else k%2==1) and f<n-1,bd=1.05)
def smooth(p,r_=5.,seg=3):return p.buffer(-r_,join_style='mitre').buffer(r_,quad_segs=seg).simplify(.02)
def east(g,r,lo):
    own=lambda i:(i,)
    for x,y,h,k in((-493,-392,24.6,0),(-516,-366,25.4,1),(-468,-410,25.,2),(-535,-335,24.6,3)):
        i=at(x,y);OWN.add(i);H=h;fac(g,r,lo,PB[i],0,H,{**E1,'col':[CR,CR2,(1.45,1.3,1.02),(1.42,1.30,1.08)][k],'balc':[E1['balc'],lambda k,m,f,n,l:m>1 and k%3==1,lambda k,m,f,n,l:(k in(0,m-1) or m<4) and m>1,lambda k,m,f,n,l:k%2==0 and f%2==0][k]},own(i))
        if not lo:c=PB[i].centroid;g.box(c.x,c.y,H,7,6,3.4,.7,PLAIN,CR2);g.lathe(c.x+5,c.y+3,H,[(.9,0),(.9,1.7),(.1,1.9)],8,WHITE,(1.,1.,1.))
    i=at(-462,-435);OWN.add(i);fac(g,r,lo,smooth(PB[i],3.5,4),0,25.,{**E1,'wrap':True,'balc':lambda k,m,f,n,l:l<4.5 and f<n-1,'minl':1.2},own(i))
    # the curved front, all bands
    i=at(-440,-436);OWN.add(i);arc=np.array([(-453.2,-451.5),(-447.5,-452.6),(-441,-452.2),(-434.6,-450.6),(-428.6,-448.),(-423.2,-444.7),(-418.6,-441.)]);c=P([*(tuple(v) for v in arc),(-448.6,-402.5)])
    fac(g,r,lo,c,0,26.2,dict(pat=8,gpat=9,gh=5.,fl=3.5,col=CR,wash=.6,lamp=.2,wrap=True,corn=((-.3,.7,.35),(4.7,.7,.35)),led=True,par=1.,balc=lambda k,m,f,n,l:l<9 and f<n,bd=.5,rail='wall'),own(i))
    # two tall blocks with rounded corners
    for x,y,H,R in((-435,-565,34.5,4.5),(-400,-465,33.,4.)):
        i=at(x,y);OWN.add(i);p=smooth(PB[i],R,3);z=fac(g,r,lo,p,0,H,dict(pat=7,gpat=9,gh=5.,fl=3.3,col=CR2,wash=.5,lamp=.2,minl=1.4,wrap=True,par=1.1,rail='wall',balc=lambda k,m,f,n,l:(l<6 or k in(0,m-1) or (k%5==2)) and f<n-1,bd=1.15,corn=((-.35,.8,.35),(4.7,.7,.35)),led=True),own(i))
        if not lo:c=p.centroid;g.box(c.x,c.y,H,9,8,3.6,-.2,PLAIN,CR2);g.box(c.x+7,c.y-6,H,3,3,2.,-.2,WHITE,(.9,.9,.9))
    i=at(-420,-520);OWN.add(i);fac(g,r,lo,PB[i],0,19.6,{**E1,'gh':4.8,'fl':3.7,'col':(1.40,1.24,.96)},own(i))
    i=at(-388,-520);OWN.add(i);fac(g,r,lo,PB[i],0,20.5,{**E1,'gh':4.8,'fl':3.9,'col':CR},own(i))
    i=at(-540,-290,45);OWN.add(i);ext=PB[i];fac(g,r,lo,ext,0,40.,dict(pat=11,gpat=9,gh=6.,fl=3.4,col=(1.36,1.28,1.1),wash=.9,lamp=28.,fin=(.34,.7),finends=True,par=1.4,corn=((-.5,.9,.5),)),own(i));g.prism(af.scale(ext.envelope,.34,.36).intersection(ext),41,53,PLAIN,(1.3,1.24,1.08),wash=.7,lamp=41)
both('east',east)
# ---- the pink hotel tower by the river, seen from everywhere on the square
model('semiramis');SM_=[at(-835,-689,107),at(-844,-720,81),at(-857,-645,55.4),at(-869,-637,29.8)]
def semiramis(g,r,lo):
    PK_=(1.42,1.10,1.02)
    for i,H in zip(SM_,(104.,81.,55.,30.)):
        fac(g,r,lo,PB[i].simplify(.3),0,H,dict(pat=8,gh=0,fl=3.25,col=PK_,wash=.22,lamp=13.,par=1.2,minl=6.,corn=((-.3,.5,.4),)),tuple(SM_)+(at(-890,-700,13.8),),False)
        c=np.array(orient(PB[i].simplify(.3),1).exterior.coords)
        for a,b in zip(c[:-1],c[1:]):
            d=b-a;l=np.hypot(*d);t=d/l;o=np.array([t[1],-t[0]])
            if i==SM_[0]:
                if not lo:g.box(*(a+t*.0),14,2.6,2.6,H-10,math.atan2(t[1],t[0]),PLAIN,PK_)
                if l>14:m_=a+d*.5;g.wall(m_-t*7+o*.75,m_+t*7+o*.75,H-3.4,H+.2,TEXT,W3,5,(0,1,0,1))
both('semiramis',semiramis);SOLID+=[[B[i][0]/10,PB[i]] for i in SM_]
for i in OWN:SOLID.append([B[i][0]/10,PB[i]])
# what the map had here that is not there any more, or is modelled above
GONE=set(OWN)|set(SM_)|{i5,i6,i7,j2,j3,k1,k2,k3,p1,at(-560,-690,45.8),at(-629.4,-658.3,33),at(-600,-655,29.5)}
for i in near:
    c=PB[i].centroid
    if (AREA.contains(c) or P4.contains(c) or MF.buffer(3).contains(c)) and i not in GONE and B[i][0]<=300:GONE.add(i)
GONE.discard(None);print('buildings replaced',sorted(GONE),[ (i,B[i][0]/10,round(PB[i].area)) for i in sorted(GONE) if i not in OWN])
# ------------------------------------------------------------------ the island: terraces, wet stone cone, plinths with rams, pedestal and obelisk
exec(open('build_tahrir3.py').read())
