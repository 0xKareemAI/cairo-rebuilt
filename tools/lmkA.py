exec(open('./kit.py').read())
import pickle,json,re,sys
HAND=pickle.load(open('./hand.pkl','rb'));RELG={r[0]:r[1] for r in HAND['rel'] if r[1].area>100};WAYG={}
for n,p,h in HAND['way']:WAYG.setdefault(n,[]).append(p)
_g={'__name__':'x'};exec(open('./east.py').read().replace("open('site/east_terrain.json','w')","open('/dev/null','w')").replace("np.savez('east.npz'","np.savez('/tmp/east.npz'"),_g);gz=_g['gz'];CWALL=_g['wall'];OSML=_g['G'];oshp=_g['shp']
V2=lambda p:np.array(p[:2],float)
def unit(a,b):d=V2(b)-V2(a);return d/np.hypot(*d)
class Fr:
    """plan frame: origin, direction of +u; v is 90 degrees left"""
    def __init__(s,o,d):s.o=V2(o);d=np.array(d,float);s.u=d/np.hypot(*d);s.v=np.array([-s.u[1],s.u[0]]);s.a=math.atan2(s.u[1],s.u[0])
    def __call__(s,u,v):p=s.o+s.u*u+s.v*v;return (float(p[0]),float(p[1]))
    def poly(s,g):return af.affine_transform(g,[s.u[0],s.v[0],s.u[1],s.v[1],s.o[0],s.o[1]])
    def inv(s,p):d=V2(p)-s.o;return float(d@s.u),float(d@s.v)
def mamluk_kids(L,H,bay=5.2,levels=2,door=None,dark=(.90,.88,.84),band=True,y0=1.3,tall=.80,small=False):
    """tall shallow recesses with paired windows and a stalactite top"""
    n=max(1,int((L-1.2)/bay));s=L/n;K=[]
    for i in range(n):
        x=(i+.5)*s
        if door and abs(x-door[0])<door[1]/2+s*.42:continue
        w=s*.62;h=H*tall-y0;kk=[win('rect',x,y0+.5,min(1.5,w*.5),min(2.5,h*.24),.30)]
        lv=max(1,levels-1);ys=y0+h*.36
        for k in range(lv):
            yy=ys+k*(h*.62/lv);hh=min(2.7,h*.44/lv)
            if small:kk.append(win('rect',x,yy,.95,hh*.8,.28))
            else:
                kk.append(win('pointed',x-w*.17,yy,w*.24,hh,.28));kk.append(win('pointed',x+w*.17,yy,w*.24,hh,.28))
                if k==lv-1:kk.append(win('oc',x,yy+hh+.12,0,min(.9,h*.09),.28,grid=False))
        kk=[k for k in kk if stal(x,w,y0,h).contains(k[0])];K.append((stal(x,w,y0,h),.42,STONE,dark,kk))
    if band:
        yb=H*.90;K.append((rect(.3,yb-.55,L-.3,yb),.10,STONE,(.78,.72,.62)))
    return K
def portal(m,fr,L,x,w,h,z0=0,style='stal',mat=STONE,col=W3,proj=1.2,dw=2.4,dh=4.2,topw=None,back=True):
    """projecting gate block with a deep hooded recess and bronze doors"""
    o,u,v,n=fr;R=rect(x-w/2,0,x+w/2,h);rw=w*.52;rh=h*.80
    if style=='stal':hood=stal(x,rw,.3,rh,4)
    elif style=='arch':hood=arch(x,rw,.3,rh,'round',12)
    else:hood=arch(x,rw,.3,rh,'keel',10)
    in_=[(arch(x,dw,.3,dh,'flat'),.35,BRNZ,(1.1,.95,.7),[(rect(x-.05,.3,x+.05,.3+dh),-.05,BRNZ)]+[(circ(x+sx*dw*.25,.3+dh*f,dw*.13,10),-.06,GILT) for sx in(-1,1) for f in(.3,.62)]),(rect(x-rw*.42,.3+dh+.5,x+rw*.42,.3+dh+1.6),.12,ABLQ),win('pointed',x,.3+dh+2.2,rw*.28,min(rh*.24,3.2),.3)]
    in_=[k for k in in_ if hood.buffer(.05).contains(k[0])]
    k=[(hood,min(2.6,rw*.55),mat,(.96,.93,.88),in_,mat),(rect(x-w*.44,h*.86,x+w*.44,h*.93),.10,ABLQ)]
    for sx in(-1,1):k.append((stal(x+sx*w*.38,w*.15,1.,h*.62),.18,mat,(.88,.84,.78),[(circ(x+sx*w*.38,h*.40,w*.05,12),.08,ABLQ)]))
    fr2=(o+n*proj,u,v,n);m.face(R,fr2,mat,col,k);S=Bx(x-w/2,-1.5,x+w/2,proj);T=af.affine_transform(S,[u[0],n[0],u[1],n[1],o[0],o[1]]);z=o[2]
    m.rim(R,fr2,-proj-1.5,0,mat,col);m.flat(T,UP,z+h,mat,(.9,.86,.8))
    # stalactite tiers under the hood
    if style=='stal':
        for t in range(4):
            y=.3+rh-(4-t)*rw*.13+rw*.02;ww=rw*(1-.2*t);c=max(4,int(ww/.5))
            for i in range(c):
                xx=x-ww/2+(i+.5)*ww/c;m.extr(arch(xx,ww/c*.86,y-.02,rw*.12,'pointed',3),fr2,-min(2.6,rw*.55),-min(2.6,rw*.55)+.35+.32*t,mat,(.97,.94,.9),back=False)
    for sx in(-1,1):
        q=o+u*(x+sx*(rw/2+.12))+n*(proj+.02);m.lathe(q[0],q[1],z,[(.17,0),(.17,.3),(.11,.4),(.11,rh*.62),(.18,rh*.62+.3)],8,MARB)
    return T
# ------------------------------------------------------------------ Muhammad Ali Mosque
def muhammad_ali(lo=False):
    m=M();so=[];g=RELG[446128];z=gz(1806,-2219);F=Fr((1815.5,-2228.3),(0.7236,-0.6902));FL=(.86,.80,.70);WH=(.96,.94,.90)
    m.prism(shapely.convex_hull(g).buffer(3.2,join_style='mitre'),z-9,z+.12,PAVE,(.92,.88,.80))
    zz=z+.12;hs=22.;H1=11.
    hall=F.poly(Bx(-hs,-hs,hs,hs));E=edges(hall)
    for a,b in E:
        fr,L=fr_edge(a,b,zz);n=7;K=[]
        if not lo:
            for i in range(n):
                x=(i+.5)*L/n
                K.append((arch(x,3.5,.6,6.4,'round',9),.35,ALAB,(.96,.93,.88),[win('round',x,1.5,2.0,4.4,.35)]));K.append((arch(x,3.0,8.6,5.2,'round',9),.35,ALAB,WH,[win('round',x,9.1,1.9,4.0,.35)]));K.append(win('oc',x,15.2,0,1.7,.3))
        m.face(rect(0,0,L,H1-3.),fr,ALAB,W3,[k for k in K if k[0].bounds[3]<8.]);m.face(rect(0,8.,L,18.6),fr,STONE,WH,[k for k in K if k[0].bounds[1]>=8.])
        if not lo:
            for y in(7.7,14.4,18.0):cornice(m,[(a,b)],zz+y,mat=STONE,col=WH)
    m.flat(hall,UP,zz+18.6,LEAD,(1.05,1.05,1.05))
    if not lo:
        for a,b in E:merlons(m,[(a,b)],zz+18.7,'fleur',.9,1.0,.22,STONE,WH)
    # central cube, half domes, corner domes, great dome
    q=11.6;cube=F.poly(Bx(-q,-q,q,q));m.prism(cube,zz+18.6,zz+34.2,STONE,WH,tmat=LEAD)
    if not lo:
        for a,b in edges(cube):cornice(m,[(a,b)],zz+33.2,mat=STONE,col=WH)
    def half(ox,oy,ang):
        R=10.6;cx,cy=F(ox,oy);nn=20 if lo else 44
        # drum with windows, then quarter sphere
        def f(U,T):
            a=F.a+ang+(U-.5)*math.pi;b=T*math.pi/2;k=R*np.cos(b);return np.stack([cx+k*np.cos(a),cy+k*np.sin(a),zz+22.8+R*.94*np.sin(b)],2)
        m.surf(f,nn,6 if lo else 14,LEAD);dr=lambda U,T:np.stack([cx+(R+.25)*np.cos(F.a+ang+(U-.5)*math.pi),cy+(R+.25)*np.sin(F.a+ang+(U-.5)*math.pi),zz+18.6+4.4*T],2);m.surf(dr,nn,1,STONE,WH)
        if not lo:
            for i in range(9):
                a=F.a+ang+((i+.5)/9-.5)*math.pi;c,s=math.cos(a),math.sin(a);fr=(np.array([cx+(R+.18)*c,cy+(R+.18)*s,zz+19.4]),np.array([-s,c,0]),np.array([0,0,1.]),np.array([c,s,0]));o1=arch(0,2.0,0,2.9,'round',7);o2=arch(0,1.35,.2,2.4,'round',7);m.extr(o1.difference(o2),fr,0,.32,STONE,WH,back=False);m.flat(o2,fr,.14,GLASS)
            for i in range(13):
                U0=i/12
                def rb(U,T,U0=U0):
                    a=F.a+ang+(U0-.5)*math.pi+(U-.5)*.035;b=T*math.pi/2;k=(R+.16)*np.cos(b)+.02;return np.stack([cx+k*np.cos(a),cy+k*np.sin(a),zz+22.8+(R*.94+.16)*np.sin(b)],2)
                m.surf(rb,1,10,LEAD,(.85,.85,.85))
    for ox,oy,an in((q-1.2,0,0),(-(q-1.2),0,math.pi),(0,q-1.2,math.pi/2),(0,-(q-1.2),-math.pi/2)):half(ox,oy,an)
    dome(m,*F(0,0),zz+34.2,11.0,'ottoman',LEAD,drum=.42,nw=24,ribs=32,dmat=STONE,col=W3,hk=.98,lo=lo);
    for a in(1,-1):
        for b in(1,-1):
            c=F(a*16.6,b*16.6);m.lathe(*c,zz+18.6,[(5.2,0),(5.2,3.2)],8,STONE,WH,smooth=False,rot=F.a+math.pi/8);dome(m,*c,zz+21.8,4.5,'ottoman',LEAD,drum=.5,nw=10,ribs=16,dmat=STONE,lo=lo)
            if a>0:
                t=F(a*21.6,b*21.6);m.lathe(*t,zz,[(1.9,0),(1.9,25)],8,STONE,WH,smooth=False,rot=F.a+math.pi/8);dome(m,*t,zz+25,1.7,'ottoman',LEAD,drum=.7,nw=6,ribs=8,dmat=STONE,lo=lo)
            else:minaret(m,*F(a*21.9,b*21.9),zz,82.,4.2,'ottoman',F.a,STONE,WH,lo=lo)
    ap=F.poly(Bx(hs,-7.5,hs+5.5,7.5));m.prism(ap,zz,zz+13.5,STONE,WH,tmat=LEAD)
    if not lo:
        for a,b in edges(ap):cornice(m,[(a,b)],zz+12.7,mat=STONE,col=WH)
    cx,cy=F(hs-.5,0);m.surf(lambda U,T:np.stack([cx+7.2*np.cos(T*math.pi/2)*np.cos(F.a+(U-.5)*math.pi),cy+7.2*np.cos(T*math.pi/2)*np.sin(F.a+(U-.5)*math.pi),zz+13.5+6*np.sin(T*math.pi/2)],2),12 if lo else 28,8,LEAD)
    # flank porticoes: columns, arches, small domes
    for sg in(1,-1):
        a=F(-hs,sg*(hs+8.6));b=F(hs,sg*(hs+8.6))
        if sg>0:a,b=b,a
        arcade(m,a,b,zz,8.6,4.4,pier=.7,rise=.80,kind='round',th=.7,mat=STONE,col=WH,colm=.30,lo=lo)
        rf=F.poly(Bx(-hs,hs,hs,hs+8.6) if sg>0 else Bx(-hs,-hs-8.6,hs,-hs));m.prism(rf,zz+8.3,zz+8.9,STONE,WH,tmat=LEAD,bottom=True)
        if not lo:cornice(m,rf,zz+8.4,mat=STONE,col=WH)
        for i in range(5):
            c=F(-hs+(i+.5)*2*hs/5,sg*(hs+4.3));dome(m,*c,zz+8.9,2.9,'ottoman',LEAD,drum=.12,nw=0,dmat=STONE,lo=lo,fin=not lo)
    # courtyard ring
    hole=Polygon(g.interiors[0] if g.geom_type=='Polygon' else polys(g)[0].interiors[0]);C=Fr(hole.centroid.coords[0],(0.7236,-0.6902));us=[C.inv(p) for p in hole.minimum_rotated_rectangle.exterior.coords[:4]];U1=max(u for u,_ in us);V1=max(v for _,v in us);Wd=7.4;U1-=.6
    out_=C.poly(Bx(-U1-Wd,-V1-Wd,U1,V1+Wd));inn=C.poly(Bx(-U1,-V1,U1,V1));ring_=out_.difference(inn);m.prism(ring_,zz+8.7,zz+9.3,STONE,WH,tmat=LEAD,bottom=True)
    for i,(a,b) in enumerate(edges(out_)):
        fr,L=fr_edge(a,b,zz);mid=(V2(a)+V2(b))/2;u,v=C.inv(mid)
        if u>U1-1:continue
        dr=abs(v)>1;K=[] if lo else [(arch((i+.5)*L/9,2.6,1.2,5.6,'round',8),.3,ALAB,W3,[win('round',(i+.5)*L/9,1.7,1.5,4.3,.3)]) for i in range(9) if not(dr and i==4)]
        if dr:
            o=arch(L/2,3.2,0,6.0,'round',9);K.append((o,-.0001,STONE));
        S=rect(0,0,L,8.8);K=[k for k in K if k[1]>0]
        if dr:S=S.difference(o);m.rim(o,fr,-1.0,0,ALAB,inward=True)
        m.face(S,fr,ALAB,(.97,.95,.92),K);m.flat(rect(0,0,L,8.8).difference(o) if dr else rect(0,0,L,8.8),fr,-1.0,STONE,WH,True)
        if not lo:cornice(m,[(a,b)],zz+8.5,mat=STONE,col=WH)
        sl=shapely.LineString([a,b]).buffer(.6,cap_style='flat');so.append((sl.difference(shapely.Point(mid).buffer(1.6)) if dr else sl,9))
    for a,b in edges(inn):
        arcade(m,b,a,zz,8.8,4.55,pier=.75,rise=.80,kind='round',th=.75,mat=ALAB,col=WH,colm=.31,lo=lo)
        if not lo:cornice(m,[(b,a)],zz+8.5,mat=STONE,col=WH)
        L=np.hypot(*(V2(b)-V2(a)));n=max(1,round(L/4.55));d=unit(b,a);nn=np.array([-d[1],d[0]])
        for i in range(-1,n):
            p=V2(b)+d*(i+.5)*L/n+nn*3.9 if False else V2(b)+d*(i+.5)*L/n-np.array([d[1],-d[0]])*3.7
            if ring_.contains(shapely.Point(p)):dome(m,*p,zz+9.3,1.9,'ottoman',LEAD,drum=.10,nw=0,dmat=STONE,lo=lo,fin=False,seg=20)
    m.flat(inn,UP,zz+.10,PAVE,(1.05,1.04,1.02));m.flat(ring_,UP,zz+.12,PAVE,(.9,.86,.8))
    # fountain
    c=C(0,0);m.lathe(*c,zz+.1,[(5.6,0),(5.6,.35),(5.0,.35),(5.0,.6),(3.4,.6)],8,MARB,smooth=False)
    for i in range(8):
        a=i/8*2*math.pi+math.pi/8+F.a;m.lathe(c[0]+4.4*math.cos(a),c[1]+4.4*math.sin(a),zz+.6,[(.34,0),(.34,.3),(.2,.45),(.18,4.2),(.36,4.7)],6 if lo else 12,MARB,cap=False)
    m.lathe(*c,zz+.6,[(1.9,0),(1.9,1.3),(2.1,1.5),(1.8,3.6),(1.9,3.9)],8,MARB,(.98,.95,.9),smooth=False);m.lathe(*c,zz+5.2,[(3.6,.1),(6.4,0),(6.5,.25),(4.5,1.1),(3.6,1.4),(3.6,2.0)],8 if lo else 24,LEAD,(.8,.86,.84));dome(m,*c,zz+7.2,3.5,'ottoman',LEAD,drum=0,nw=0,ribs=16,lo=lo);m.lathe(*c,zz+5.05,[(5.9,0),(6.3,.12)],24,GILT,cap=False)
    # clock tower
    t=C(-U1-Wd/2,0);w=3.0;zt=zz+9.3
    for k,(ww,hh) in enumerate(((3.4,3.4),(2.8,5.2),(2.2,3.2))):
        m.box(*t,zt,ww*.78,ww*.78,hh,F.a,PLAS,(.42,.30,.18));m.box(*t,zt+hh-.3,ww*1.08,ww*1.08,.3,F.a,PLAS,(.80,.60,.36))
        if not lo:
            for sx in(-1,1):
                for sy in(-1,1):m.box(*Fr(t,F.u)(sx*ww*.44,sy*ww*.44),zt,.26,.26,hh,F.a,PLAS,(.80,.60,.36))
            for a,b in edges(Fr(t,F.u).poly(Bx(-ww*.44,-ww*.44,ww*.44,ww*.44))):
                fr,L=fr_edge(a,b,zt);lat=rect(0,0,L,hh-.3).difference(shapely.union_all([circ((i+.5)*L/4,(j+.5)*(hh-.3)/max(3,round(hh/.62)),.24,6) for i in range(4) for j in range(max(3,round(hh/.62)))]))
                if k==1:lat=lat.difference(circ(L/2,hh*.52,.85,20));m.extr(circ(L/2,hh*.52,.95,24).difference(circ(L/2,hh*.52,.8,24)),fr,-.05,.1,GILT);m.flat(circ(L/2,hh*.52,.82,24),fr,.0,MARB);[m.extr(q,fr,.01,.04,BRNZ) for q in(rect(L/2-.04,hh*.52,L/2+.04,hh*.52+.6),rect(L/2,hh*.52-.03,L/2+.42,hh*.52+.03))]
                m.extr(lat,fr,-.08,0,PLAS,(.80,.60,.36))
        zt+=hh
    dome(m,*t,zt,1.1,'bulb',LEAD,drum=.3,nw=0,dmat=PLAS,lo=lo)
    so+=[(hall.union(ap),30)]+[(shapely.Point(F(-21.9,b*21.9)).buffer(2.6,4),60) for b in(1,-1)]+[(shapely.Point(c).buffer(5.7,3),6)]
    return m,so,g.centroid.coords[0],z,[shapely.convex_hull(g).buffer(4)]
# ------------------------------------------------------------------ open-court mosques
def hypo(m,so,outer,court,z,H,spec,lo=False):
    """outer wall with real doors, flat roof on rows of arches, open court you can walk into"""
    th=spec.get('th',1.2);mat=spec.get('mat',STONE);col=spec.get('col',W3);doors=spec.get('doors',[]);E=edges(outer);W_=0
    for a,b in E:
        fr,L=fr_edge(a,b,z);D=[]
        for (p,w,h) in doors:
            ln=shapely.LineString([a,b]);q=shapely.Point(p)
            if ln.distance(q)<3:
                x=ln.project(q)
                if w/2<x<L-w/2:D.append((x,w,h))
        S=rect(0,0,L,H);ops=[arch(x,w,0,h,spec.get('arch','pointed'),8) for x,w,h in D];S2=S.difference(shapely.union_all(ops)) if ops else S
        K=[] if lo else spec['kids'](L,H,D)
        K=[k for k in K if not any(k[0].distance(o)<.35 for o in ops)]
        m.face(S2,fr,mat,col,K);m.flat(S2,fr,-th,PLAS,(1.05,1.02,.96),True)
        for o in ops:m.rim(o,fr,-th,0,mat,col,inward=True)
        s=shapely.LineString([a,b]).buffer(th/2,cap_style='square');s=af.translate(s,-fr[3][0]*th/2,-fr[3][1]*th/2)
        for x,w,h in D:
            p=fr[0]+fr[1]*x;s=s.difference(shapely.Point(p[0],p[1]).buffer(w/2+.1+th*.6) if False else af.affine_transform(Bx(x-w/2,-th-1,x+w/2,2),[fr[1][0],fr[3][0],fr[1][1],fr[3][1],fr[0][0],fr[0][1]]))
        so+=[(q,H) for q in polys(s)]
    roof=outer.difference(court);m.flat(roof,UP,z+H-.6,PLAS,(.86,.82,.75));m.flat(roof,UP,z+H-1.1,WOOD,(1.5,1.35,1.2),True)
    for a,b in edges(outer):m.flat(rect(0,H-.62,fr_edge(a,b)[1],H),fr_edge(a,b,z)[0],-th,mat,col,True)
    m.flat(court,UP,z+.10,PAVE,spec.get('floor',(1,.98,.94)));m.flat(roof,UP,z+.12,CLOTH,spec.get('carpet',(.34,.07,.06)))
    bay=spec.get('bay',4.6);cm=spec.get('colm');rows=spec.get('rows',2);sp=spec.get('sp',6.);R=[]
    C=shapely.geometry.polygon.orient(court,1);cc=np.array(C.exterior.coords)[:-1,:2]
    inner=outer.buffer(-th-.2,join_style='mitre')
    for i in range(len(cc)):
        a,b=cc[i],cc[(i+1)%len(cc)];d=unit(a,b);n=np.array([d[1],-d[0]])
        q=spec.get('qibla');dp=rows if q is None or (n@np.array(q))<.8 else spec.get('qrows',rows)
        for k in range(dp if not lo else 1):
            ln=shapely.LineString([a-d*400+n*sp*k,b+d*400+n*sp*k]) if k else shapely.LineString([a,b])
            s=ln.intersection(inner) if k else ln
            if k:   # keep only the strip in front of this side
                t=V2(a)+(V2(b)-V2(a))/2;s=s.intersection(Polygon([a,b,b+(b-a)*0+n*200+d*60*(1 if (q is not None and (n@np.array(q))>.8) else .15)*k/2,a+n*200-d*60*(1 if (q is not None and (n@np.array(q))>.8) else .15)*k/2]))
            for g in get_parts(s):
                if g.geom_type!='LineString' or g.length<bay:continue
                e0,e1=g.coords[0],g.coords[-1];arcade(m,e1,e0,z+.1,H-1.2,bay,pier=spec.get('pier',.9),rise=spec.get('rise',.74),kind=spec.get('kind','pointed'),th=spec.get('ath',.9),mat=spec.get('amat',PLAS),col=spec.get('acol',(1.08,1.05,1.0)),colm=cm,lo=lo or k>1)
                L=g.length;nb=max(1,round(L/bay))
                for j in range(nb+1):
                    p=np.array(g.interpolate(min(max(j*L/nb,.2),L-.2)).coords[0])
                    so.append((shapely.Point(p).buffer(.55 if cm else spec.get('pier',.9)*.7,2),3))
    if not lo:
        for a,b in zip(cc,np.roll(cc,-1,0)):
            merlons(m,[(b,a)],z+H-.6,spec.get('mer','step'),spec.get('mw',1.),spec.get('mh',1.2),.3,mat,col)
        merlons(m,outer,z+H,spec.get('mer','step'),spec.get('mw',1.),spec.get('mh',1.2),.36,mat,col)
    else:
        for a,b in zip(cc,np.roll(cc,-1,0)):m.extr(rect(0,0,np.hypot(*(b-a)),1.0),fr_edge(b,a,z+H-.6)[0],-.3,0,mat,col)
def plain_kids(bay=7.,y=.55,w=1.1,h=1.9,kind='pointed',d=.4,mat=STONE):
    def f(L,H,D):
        n=max(1,int(L/bay));return [win(kind,(i+.5)*L/n,H*y,w,h,d) for i in range(n)]
    return f
def ibn_tulun(lo=False):
    m=M();so=[];g=RELG[74081];z=.1;p=polys(g)[0];o=Polygon(p.exterior).simplify(1);c=Polygon(p.interiors[0]).simplify(1);A=np.array(o.exterior.coords)[:-1];Q=np.array([.6247,-.7809])
    F=Fr(o.centroid.coords[0],Q);us=[F.inv(q) for q in A];U0,U1=min(u for u,_ in us),max(u for u,_ in us);V0,V1=min(v for _,v in us),max(v for _,v in us);o=F.poly(Bx(U0,V0,U1,V1));cs=[F.inv(q) for q in list(c.minimum_rotated_rectangle.exterior.coords)[:4]];c=F.poly(Bx(min(u for u,_ in cs),min(v for _,v in cs),max(u for u,_ in cs),max(v for _,v in cs)));T=(1.02,.95,.84)
    def kids(L,H,D):
        n=int(L/4.35);K=[]
        for i in range(n):
            x=(i+.5)*L/n;K.append((arch(x,1.35,5.9,2.5,'pointed',7),.45,PLAS,T,[win('pointed',x,6.1,1.0,2.1,.25)]))
            if i<n-1:K.append((arch((i+1)*L/n,.7,6.5,1.5,'pointed',5),.22,PLAS,(.93,.86,.76)))
        return K
    dz=[(F(U0,v),3.0,4.6) for v in(-32,-10,12,34)]+[(F(u,V1),2.8,4.4) for u in(-40,-8,24)]+[(F(u,V0),2.8,4.4) for u in(-40,-8,24)]
    hypo(m,so,o,c,z,10.4,dict(mat=PLAS,col=T,kids=kids,doors=dz,bay=7.05,pier=2.5,ath=1.35,rise=.80,rows=2,qrows=5,qibla=Q,sp=5.9,mer='tulun',mw=1.35,mh=2.3,amat=PLAS,acol=(1.12,1.05,.95),floor=(1.0,.92,.78),carpet=(.42,.36,.27)),lo)
    # ziyada: the outer enclosure on three sides
    w=19.;zo=F.poly(Bx(U0-w,V0-w,U1,V1+w));
    for a,b in edges(zo):
        fr,L=fr_edge(a,b,z);u=F.inv((V2(a)+V2(b))/2)[0]
        if u>U1-1:continue
        ds=[L*.3,L*.7] if abs(u-(U0-w))<1 else [L*.55];ops=[arch(x,2.8,0,4.2,'pointed',7) for x in ds];S=rect(0,0,L,8.2).difference(shapely.union_all(ops));K=[] if lo else [(arch((i+.5)*L/int(L/6),1.3,4.6,2.0,'pointed',6),.3,PLAS,(.92,.85,.75)) for i in range(int(L/6)) if all(abs((i+.5)*L/int(L/6)-x)>2.6 for x in ds)]
        m.face(S,fr,PLAS,T,K);m.flat(S,fr,-1.1,PLAS,T,True);[m.rim(q,fr,-1.1,0,PLAS,T,inward=True) for q in ops];m.flat(Bx(0,0,L,1.1),(fr[0]+np.array([0,0,8.2])-fr[3]*1.1,fr[1],fr[3],np.array([0,0,1.])),0,PLAS,T) if False else m.flat(af.affine_transform(Bx(0,-1.1,L,0),[fr[1][0],fr[3][0],fr[1][1],fr[3][1],fr[0][0],fr[0][1]]),UP,z+8.2,PLAS,T)
        if not lo:merlons(m,[(a,b)],z+8.2,'tulun',1.35,2.1,.36,PLAS,T)
        s=af.affine_transform(Bx(0,-1.1,L,0),[fr[1][0],fr[3][0],fr[1][1],fr[3][1],fr[0][0],fr[0][1]])
        for x in ds:s=s.difference(af.affine_transform(Bx(x-1.4,-3,x+1.4,2),[fr[1][0],fr[3][0],fr[1][1],fr[3][1],fr[0][0],fr[0][1]]))
        so+=[(q,8) for q in polys(s)]
    m.flat(zo.difference(o),UP,z+.06,PAVE,(.92,.82,.66))
    # fountain house
    k=c.centroid.coords[0];b=F.poly(af.translate(Bx(-6.4,-6.4,6.4,6.4),*F.inv(k)))
    for a,e in edges(b):
        fr,L=fr_edge(a,e,z);m.face(rect(0,0,L,10.5),fr,STONE,W3,[] if lo else [(arch(L/2,5.6,.2,7.6,'pointed',9),1.2,GLASS,(1,1,1))])
    m.flat(b,UP,z+10.5,STONE)
    if not lo:merlons(m,b,z+10.5,'step',1.,1.1)
    A=ring_pts(4,16,5.4,0);R_=np.array([F.u,F.v]).T;loft(m,*k,A@R_.T,z+10.5,ring_pts(8,16,5.2)@R_.T,z+14,STONE);dome(m,*k,z+14,5.0,'mamluk',STONE,drum=.55,nw=8,hk=1.2,lo=lo);so.append((b,14))
    # spiral minaret
    t=F(U0-w*.52,-6.);R=6.6;b=Fr(t,F.u).poly(Bx(-R,-R*.94,R,R*.94));h1=21.
    for i,(a,e) in enumerate(edges(b)):
        fr,L=fr_edge(a,e,z);K=[] if lo else [(arch(L*.32,2.6,13.2,4.6,'horse',9),.4,STONE,(.88,.84,.78)),(arch(L*.68,2.6,13.2,4.6,'horse',9),.4,STONE,(.88,.84,.78))];m.face(rect(0,0,L,h1),fr,STONE,W3,K)
    m.flat(b,UP,z+h1,STONE)
    # stair climbing round the outside
    n=1 if lo else 1;per=edges(Fr(t,F.u).poly(Bx(-R-1.5,-R*.94-1.5,R+1.5,R*.94+1.5)));zc=0.
    for (a,e) in per:
        fr,L=fr_edge(a,e,z);dzr=h1/4;ns=4 if lo else 26
        for i in range(ns):
            y1=zc+dzr*(i+1)/ns;m.extr(rect(i*L/ns,0,(i+1)*L/ns,y1),fr,-1.5,0,STONE,(1,.97,.92))
        if not lo:
            sh=Polygon([(0,zc),(L,zc+dzr),(L,zc+dzr+1.),(0,zc+1.)]);m.extr(sh,fr,-.25,0,STONE)
        zc+=dzr
    r=4.3;m.lathe(*t,z+h1,[(r,0),(r,8.6)],12 if lo else 32,STONE)
    for i in range(6 if lo else 34):
        k_=6 if lo else 34;a0=i/k_*1.55*math.pi;a1=(i+1)/k_*1.55*math.pi;pg=Polygon([(t[0]+r*math.cos(a0),t[1]+r*math.sin(a0)),(t[0]+(r+1.3)*math.cos(a0),t[1]+(r+1.3)*math.sin(a0)),(t[0]+(r+1.3)*math.cos(a1),t[1]+(r+1.3)*math.sin(a1)),(t[0]+r*math.cos(a1),t[1]+r*math.sin(a1))]);m.prism(pg,z+h1,z+h1+8.6*(i+1)/k_,STONE,(1,.97,.92))
    zt=z+h1+8.6;m.lathe(*t,zt,[(r+.4,0),(r+.4,.4)],24,STONE);niche8(m,*t,zt+.4,2.4,4.6,8,STONE,lo=lo,kind='pointed');m.lathe(*t,zt+5,[(2.5,0),(3.1,.5),(3.1,.8)],16,STONE);niche8(m,*t,zt+5.8,1.75,2.6,8,STONE,lo=lo,kind='pointed');dome(m,*t,zt+8.4,1.7,'mamluk',STONE,drum=.15,nw=0,ribs=16,hk=1.15,lo=lo);so.append((b.buffer(1.5,join_style='mitre'),30))
    return m,so,o.centroid.coords[0],0.,[zo.buffer(1.5)]
def nasir(lo=False):
    m=M();so=[];g=polys(RELG[446129])[0];z=gz(1902,-2184)+.1;o=Polygon(g.exterior).minimum_rotated_rectangle;c=Polygon(g.interiors[0]).simplify(1);Q=np.array([.81,-.586])
    A=np.array(shapely.geometry.polygon.orient(o,1).exterior.coords)[:-1];m.prism(o.buffer(1.5,join_style='mitre'),z-7,z+.05,STONE,(.9,.85,.78))
    def kids(L,H,D):
        n=int(L/3.4);return [win('pointed',(i+.5)*L/n,7.6,1.0,1.7,.4) for i in range(n)]
    c=c.minimum_rotated_rectangle.buffer(-.5,join_style='mitre');E=edges(o);mid=[(V2(a)+V2(b))/2 for a,b in E];ne=min(range(4),key=lambda i:(unit(*E[i])[1]*Q[0]-unit(*E[i])[0]*Q[1]));dr=[(tuple(mid[ne]),3.,5.2)]+[(tuple(mid[(ne+1)%4]),2.8,5.)]
    hypo(m,so,o,c,z,11.4,dict(kids=kids,doors=dr,bay=3.7,pier=.62,ath=.7,rise=.84,rows=2,qrows=4,qibla=Q,sp=5.,colm=.29,kind='horse',mer='step',mw=1.05,mh=1.35,amat=ABLQ,acol=(1,1,1),floor=(1,.97,.9)),lo)
    # green-tiled dome before the niche, two faience-topped minarets
    F=Fr(c.centroid.coords[0],Q);d=F(21,0);m.lathe(*d,z+11,[(6.6,0),(6.6,3.2)],8,STONE,smooth=False,rot=F.a+math.pi/8);dome(m,*d,z+14.2,5.6,'mamluk',FAI,drum=.5,nw=16,dmat=STONE,hk=1.12,lo=lo)
    i=ne;minaret(m,*(mid[i]-unit(*E[i])*7),z,38.,4.4,'mamluk',F.a,lo=lo,faience=True);q=E[(ne+1)%4][0] if True else 0;q=min((V2(p) for p in A),key=lambda p:-(F.inv(p)[1])-(F.inv(p)[0]));q=q+(V2(o.centroid.coords[0])-q)*.07;minaret(m,*q,z,32.,4.6,'mamluk',F.a,lo=lo,faience=True);so+=[(shapely.Point(q).buffer(2.6,2),30)]
    return m,so,o.centroid.coords[0],z-.1,[o.buffer(2)]
# ------------------------------------------------------------------ Sultan Hassan and Al-Rifa'i
def solid_body(m,p,z,H,kidf,mat=STONE,col=W3,mer=('fleur',1.6,2.0),lo=False,skip=(),roofc=(.80,.75,.67),court=None,corn=True):
    r=p.difference(court) if court is not None else p;m.flat(r,UP,z+H-.8,PLAS,roofc)
    for i,(a,b) in enumerate(edges(p)):
        fr,L=fr_edge(a,b,z);m.face(rect(0,0,L,H),fr,mat,col,[] if lo else kidf(i,L,H,a,b));m.flat(rect(0,H-.8,L,H),fr,-.5,mat,col,True)
        if lo:continue
        if corn:cornice(m,[(a,b)],z+H-1.9,((0,0),(.25,.25),(.25,.5),(.55,.8),(.55,1.2),(.8,1.5),(.8,1.9),(0,1.9)),mat,col)
        if mer:merlons(m,[(a,b)],z+H,mer[0],mer[1],mer[2],.4,mat,col,inset=-.35 if corn else .05)
def sultan_hassan(lo=False):
    m=M();p=shapely.geometry.polygon.orient(WAYG['Sultan Hassan Mosque'][0].simplify(.6),1);z=.1;H=36.;so=[(p,36)];E=edges(p);C=(1.0,.96,.90)
    mau=lambda a,b:shapely.LineString([a,b]).distance(shapely.Point(1530,-1899))<14
    Q=np.array([.72,-.694]);F=Fr((1470,-1853),Q);court=F.poly(Bx(-17.3,-16,17.3,16))
    por=min(range(len(E)),key=lambda i:shapely.LineString(E[i]).distance(shapely.Point(1475,-1794.5)))
    def kids(i,L,H,a,b):
        if i==por:return []
        if L>60:
            n=int(L/4.6);K=[]
            for k in range(n):
                x=(k+.5)*L/n;w=2.7;K.append((stal(x,w,3.,H*.74),.55,STONE,(.90,.86,.80),[win('rect',x,4.+j*(H*.70/8),1.05,1.9,.35) for j in range(7)]))
            return K+[(rect(.5,H*.86,L-.5,H*.895),.14,STONE,(.72,.66,.56))]
        return mamluk_kids(L,H,6.4,3,tall=.80)
    solid_body(m,p,z,H,kids,STONE,C,('fleur',1.9,2.4),lo,court=court)
    # inner court with the four great iwans
    for a,b in edges(court):
        fr,L=fr_edge(b,a,z);u=F.inv((V2(a)+V2(b))/2)[0];q=u>5;w=19.2 if q else 14.;h=27. if q else 24.;ar=arch(L/2,w,.3,h,'pointed',14);dep=(20. if u<40 else 4) if q else 9.;m.face(rect(0,0,L,H-.8),fr,STONE,C,[(ar,dep,STONE,(.80,.76,.70),[] if lo else [(rect(L/2-w*.5,5.2,L/2+w*.5,6.6),.05,ABLQ)]+([(arch(L/2,3.2,.4,6.,'pointed'),.8,ABLQ)] if q else []),ABLQ if False else STONE)]+([] if lo else [k for sx in(-1,1) for k in[(arch(L/2+sx*(L/2-3.2),2.6,.3,5.2,'flat'),.5,ABLQ,W3,[(arch(L/2+sx*(L/2-3.2),1.7,.35,3.6,'flat'),.3,WOOD)])]+[win('pointed',L/2+sx*(L/2-3.2),9+j*5.5,1.5,3.4,.4) for j in range(3)]] if L/2-3.2>w/2+1.4 else []))
        if not lo:merlons(m,[(b,a)],z+H-.8,'fleur',1.4,1.8,.35,STONE,C)
    m.flat(court,UP,z+.2,PAVE,(1.05,1.0,.95));c=F(0,0)
    m.lathe(*c,z+.2,[(4.6,0),(4.6,.5),(4.2,.5)],8,MARB,smooth=False)
    for i in range(8):a=i/8*2*math.pi+.39;m.lathe(c[0]+3.8*math.cos(a),c[1]+3.8*math.sin(a),z+.7,[(.24,0),(.15,.3),(.15,3.8),(.26,4.2)],8,MARB,cap=False)
    m.lathe(*c,z+4.9,[(3.6,0),(5.4,.1),(5.4,.35),(3.9,.7)],8 if lo else 16,WOOD,(1.6,1.4,1.2));dome(m,*c,z+5.6,3.7,'bulb',WOOD,(1.5,1.35,1.2),drum=.12,nw=0,lo=lo)
    # mausoleum: projecting block, dome, two minarets
    s0,s1=max(((a,b) for a,b in E),key=lambda e:(unit(*e)[1]*Q[0]-unit(*e)[0]*Q[1])*1.0);mc=(V2(s0)+V2(s1))/2;d=unit(s0,s1);n=np.array([d[1],-d[0]]);G=Fr(mc-n*14.5,n);b=G.poly(Bx(-14.4,-14.4,17.2,14.4));front=G.poly(Bx(14.2,-13.6,17.6,13.6))
    for a,e in edges(front):
        fr,L=fr_edge(a,e,z);m.face(rect(0,0,L,H+2),fr,STONE,C,[] if lo else (mamluk_kids(L,H+2,7.,3) if L>10 else []))
        if not lo:merlons(m,[(a,e)],z+H+2,'fleur',1.9,2.4,.4,STONE,C)
    m.flat(front,UP,z+H+2,STONE);m.prism(G.poly(Bx(-12.6,-12.6,12.6,12.6)),z+H-1,z+H+5.2,STONE,C)
    A=ring_pts(4,16,12.4,0);R_=np.array([G.u,G.v]).T;loft(m,*G(0,0),A@R_.T,z+H+5.2,ring_pts(8,16,11.6)@R_.T,z+H+8.2,STONE,C);dome(m,*G(0,0),z+H+8.2,10.6,'mamluk',STONE,(.99,.95,.88),drum=.42,nw=16,hk=1.02,lo=lo);so.append((front,38))
    for v,HH,w in((-19.5,81.6,7.6),(19.2,55.,5.6)):
        # tall one on the south corner
        pass
    cs=sorted([s0,s1],key=lambda q:q[1]);cen=V2(p.centroid.coords[0])
    for q,HH,w in((cs[0],81.6,8.0),(cs[1],56.,6.0)):
        q=V2(q)+(cen-V2(q))/np.hypot(*(cen-V2(q)))*w*.62;minaret(m,*q,z,HH,w,'mamluk',G.a,STONE,C,lo=lo)
    # the angled portal, 38 m high
    a,b_=E[por];fr,L=fr_edge(a,b_,z);portal(m,fr,L,L*.5,min(L*.74,22.),38.,style='stal',proj=1.6,dw=3.2,dh=5.6,col=C)
    if not lo:
        o=fr[0]+fr[1]*(L*.5-6)+fr[3]*1.6;steps(m,(o,fr[1],fr[2],fr[3]),12,12,.17,.34)
    return m,so,p.centroid.coords[0],0.,[p.buffer(3)]
def rifai(lo=False):
    m=M();p=shapely.geometry.polygon.orient(WAYG["Al-Rifa'i Mosque"][0].minimum_rotated_rectangle,1);z=.1;H=28.;so=[(p,28)];C=(1.02,.96,.86);E=edges(p)
    def kids(i,L,H,a,b):return mamluk_kids(L,H,7.2,3,door=(L/2,17.),tall=.80)
    solid_body(m,p,z,H,kids,STONE,C,('fleur',1.7,2.2),lo)
    for i,(a,b) in enumerate(E):
        fr,L=fr_edge(a,b,z);portal(m,fr,L,L/2,16.,31.,style='stal' if i%2 else 'arch',proj=2.2,col=C,dw=3.,dh=5.)
        if not lo:
            for sx in(-1,1):
                for k in(0,1):
                    q=fr[0]+fr[1]*(L/2+sx*(9.6+k*2.2))+fr[3]*1.0;m.lathe(q[0],q[1],z,[(.75,0),(.75,.8),(.5,1.),(.46,12.),(.8,13.),(.8,13.4)],14,MARB,(.93,.88,.80));m.box(q[0],q[1],z+13.4,1.7,1.7,5.,math.atan2(fr[1][1],fr[1][0]),STONE,C)
    F=Fr(p.centroid.coords[0],unit(*E[0]));w=[F.inv(a) for a,_ in E];U=max(u for u,_ in w);V=max(v for _,v in w);sg=1 if F.u@np.array([.75,-.66])>0 else -1
    for (u,v,r,k) in((0,0,9.2,1.05),(U*.56,V*.42,6.0,1.18),(U*.56,-V*.42,6.0,1.18),(-U*.56,V*.42,5.2,1.18),(-U*.56,-V*.42,5.2,1.18)):
        c=F(u,v);m.lathe(*c,z+H-1,[(r*1.12,0),(r*1.12,3.2)],8,STONE,C,smooth=False,rot=F.a+math.pi/8);dome(m,*c,z+H+2.2,r,'mamluk',STONE,C,drum=.5,nw=16,chev=0,ribs=24 if r<7 else 0,hk=k,lo=lo)
    # twin minarets towards the square
    far=max(range(4),key=lambda i:((V2(E[i][0])+V2(E[i][1]))/2)@np.array([.60,-.80]));a,b=E[far];d=unit(a,b);n=np.array([d[1],-d[0]])
    for q in(V2(a)+d*5-n*5,V2(b)-d*5-n*5):minaret(m,*q,z,64.,6.0,'mamluk',F.a,STONE,C,lo=lo)
    return m,so,p.centroid.coords[0],0.,[p.buffer(3)]
# ------------------------------------------------------------------ Citadel walls, following the ground
def citadel(lo=False):
    m=M();so=[];ring=shapely.geometry.polygon.orient(CWALL.simplify(1.2),1);c=np.array(ring.exterior.coords)[:,:2];ST=_g.get('STR',[]);road=ROADS
    L=ring.exterior.length;n=int(L/(24 if lo else 8));P=[];
    for a,b in zip(c[:-1],c[1:]):
        k=max(1,int(np.hypot(*(b-a))/(30 if lo else 9)));P+=[a+(b-a)*i/k for i in range(k)]
    P=np.array(P);G=np.array([gz(*p) for p in P]);T=np.array([max(G[(i+np.arange(-3,4))%len(P)].max(),0)*.6+G[i]*.4 for i in range(len(P))])+10.5;N=len(P)
    for i in range(N):
        a,b=P[i],P[(i+1)%N];za,zb=G[i],G[(i+1)%N];ta,tb=T[i],T[(i+1)%N];sg=shapely.LineString([a,b]);gate=road is not None and road.intersects(sg.buffer(1.6))
        zl=min(za,zb)-4;fr,Ls=fr_edge(a,b,0);y0=zl
        S=Polygon([(0,zl),(Ls,zl),(Ls,tb),(0,ta)]);ops=None
        if gate:
            gx=road.intersection(sg.buffer(1.6));cx=sg.project(gx.centroid);w=min(Ls-1.4,6.);yy=min(za,zb);ops=arch(min(max(cx,w/2+.5),Ls-w/2-.5),w,yy-1,7.4,'round',9) if w>2.4 else None
            if ops is None:continue
        S2=S.difference(ops) if ops is not None else S;K=[] if lo or ops is not None else [(rect(Ls*.5-.12,min(ta,tb)-4.4,Ls*.5+.12,min(ta,tb)-2.8),.5,GLASS)]
        m.face(S2,fr,STONE,(.96,.91,.83),K);m.flat(S2,fr,-2.6,STONE,(.92,.87,.80),True)
        if ops is not None:m.rim(ops,fr,-2.6,0,STONE,inward=True)
        o,u,v,nn=fr;q=[o+u*0+v*ta,o+u*Ls+v*tb,o+u*Ls+v*tb-nn*2.6,o+v*ta-nn*2.6];m.add(q,(0,0,1),[[0,1,2],[0,2,3]],STONE,(.85,.80,.72))
        if not lo:
            k=max(1,int(Ls/1.55))
            for j in range(k):
                x=(j+.5)*Ls/k;t=ta+(tb-ta)*x/Ls;m.extr(af.translate(MER['round'](1.15,1.5),x,t-.12),fr,-.6,0,STONE,(.95,.90,.82))
        s=sg.buffer(1.3,cap_style='flat');s=af.translate(s,-nn[0]*1.3,-nn[1]*1.3)
        if ops is not None:
            cx=ops.centroid.x;w=ops.bounds[2]-ops.bounds[0];s=s.difference(af.affine_transform(Bx(cx-w/2,-4,cx+w/2,2),[u[0],nn[0],u[1],nn[1],o[0],o[1]]))
        so+=[(q,10) for q in polys(s)]
    # towers: mapped outlines where there are any, half-round bastions between
    done=[]
    def tower(p,h):
        ze=[gz(*q) for q in list(p.exterior.coords)];z0=min(ze)-4;z1=max(ze)+h
        for a,b in edges(p.simplify(.4)):
            fr,Ls=fr_edge(a,b,z0);m.face(rect(0,0,Ls,z1-z0),fr,STONE,(.98,.92,.84),[] if lo or Ls<3 else [(rect(Ls/2-.14,(z1-z0)*f,Ls/2+.14,(z1-z0)*f+1.7),.5,GLASS) for f in(.55,.8)])
        m.flat(p,UP,z1,STONE,(.85,.80,.72))
        if not lo:cornice(m,p.simplify(.4),z1-1.2,((0,0),(.3,.3),(.3,.9),(0,1.2)),STONE);merlons(m,p.simplify(.4),z1,'round',1.15,1.5,.5,STONE,(.95,.9,.82),inset=0)
        so.append((p,h));done.append(p.centroid)
    for i in(1176776810,1230328825,1238606986,1238606987,1238606988,1238606991,1238606992,1238606995,1238606996,1238794740,1241959487):
        e=OSML.get(i)
        if e:tower(oshp(e),17.)
    Lr=ring.exterior.length
    for d in np.arange(40,Lr,85):
        p=ring.exterior.interpolate(d)
        if any(p.distance(q)<38 for q in done) or (road is not None and road.distance(p)<12):continue
        tower(p.buffer(5.4,5),14.)
    return m,so,ring.centroid.coords[0],0.,[ring.exterior.buffer(4)]
