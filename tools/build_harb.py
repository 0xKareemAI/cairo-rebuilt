# Talaat Harb Square: the statue, its pedestal and island, and what makes each corner of the square its own.
# python3 build_harb.py  ->  site/harb.json (light, always there) and site/harb_near.json (the full statue)
# Frame: origin at the mapped statue (OSM node 474800560), x east, y north, z up, metres.
import json,math,sys,io,shapely,numpy as np
exec(open('kit.py').read());exec(open('export.py').read())
import harb_body as HB
polys=lambda g:[p for p in get_parts(g) if p.geom_type=='Polygon' and p.area>2e-6]
from shapely.geometry.polygon import orient
X0,Y0=-241.6,-154.1;FACE=math.radians(21.4)                     # he looks straight up Qasr el-Nil Street
WALL_,BRZ,WHITE,GREEN,GOLDP,PAINT,MOSA,DARK,SHUT,IRON,TILES,LEAF,INK,STRIP,LAMPG,CLAD,MORT,EARTH=0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17
rg=np.random.default_rng(12)
# ---------------------------------------------------------------- the figure
FS=3.2/1.80;PED=4.86;PL=.15;RF=np.array([[math.cos(FACE-math.pi/2),-math.sin(FACE-math.pi/2),0],[math.sin(FACE-math.pi/2),math.cos(FACE-math.pi/2),0],[0,0,1.]])
def figure(k,hk):
    m=M()
    for nm,v,n,f in HB.parts(k,hk):
        if k<.1:
            for ag in(5,7,9,12):
                w=dict(body=620,head=260,hat=60,hand=50,plan=60)[nm]
                if len(f)>w*1.25:v,f=HB._fs.simplify(v.astype(np.float32),f.astype(np.int32),target_reduction=1-w/len(f),agg=ag)
            v=np.asarray(v,float);n=np.zeros_like(v);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
            for q in range(3):np.add.at(n,f[:,q],fn)
            n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        v=(v+np.array([0,-.09,0]))*FS@RF.T+np.array([0,0,.18+PED+PL]);m.add(v,n@RF.T,f,BRZ)
    return m
# ---------------------------------------------------------------- lettering
def letters(txt,font='aref-ruqaa',w=700,size=1.):
    """outline of a line of Arabic, shaped properly, as polygons; height of the em = size, right edge at 0"""
    import uharfbuzz as hb;from fontTools.ttLib import TTFont;from fontTools.pens.recordingPen import DecomposingRecordingPen
    t=TTFont(f'fonts/node_modules/@fontsource/{font}/files/{font}-arabic-{w}-normal.woff');t.flavor=None;b=io.BytesIO();t.save(b);F=hb.Font(hb.Face(b.getvalue()));B=hb.Buffer();B.add_str(txt);B.guess_segment_properties();B.direction='ltr' if txt[0] in '١٢٣٤٥٦٧٨٩٠' else B.direction;hb.shape(F,B);gs=t.getGlyphSet();nm=t.getGlyphOrder();u=t['head'].unitsPerEm;x=0;R=[]
    for i,p in zip(B.glyph_infos,B.glyph_positions):
        if i.codepoint==0:
            assert txt[i.cluster] in' -',txt[i.cluster]
            if txt[i.cluster]=='-':R.append([(x/u*size+a*size,b*size) for a,b in((.02,.22),(.22,.22),(.22,.29),(.02,.29))])
            x+=u*(.24 if txt[i.cluster]=='-' else .20);continue
        pen=DecomposingRecordingPen(gs);gs[nm[i.codepoint]].draw(pen);c=None;cur=[]
        T=lambda q:((x+p.x_offset+q[0])/u*size,(p.y_offset+q[1])/u*size)
        for op,a in pen.value:
            if op=='moveTo':c=a[0];cur=[c]
            elif op=='lineTo':c=a[0];cur.append(c)
            elif op=='qCurveTo':
                P=list(a);pts=[]
                for j in range(len(P)-1):e=P[j+1] if j==len(P)-2 else ((P[j][0]+P[j+1][0])/2,(P[j][1]+P[j+1][1])/2);pts.append((P[j],e))
                for q,e in pts:
                    for s in(.34,.67,1):cur.append(((1-s)**2*c[0]+2*s*(1-s)*q[0]+s*s*e[0],(1-s)**2*c[1]+2*s*(1-s)*q[1]+s*s*e[1]))
                    c=e
            elif op=='curveTo':
                q1,q2,e=a
                for s in(.25,.5,.75,1):cur.append(tuple((1-s)**3*c[k]+3*s*(1-s)**2*q1[k]+3*s*s*(1-s)*q2[k]+s**3*e[k] for k in(0,1)))
                c=e
            elif op in('closePath','endPath') and len(cur)>2:R.append([T(q) for q in cur]);cur=[]
        x+=p.x_advance
    # overlapping strokes add up, counters cut out
    P=[Polygon(r).buffer(0) for r in R];s=[1 if shapely.LinearRing(r).is_ccw else -1 for r in R];big=max(range(len(R)),key=lambda i:P[i].area);sg=s[big];g=shapely.union_all([p for p,q in zip(P,s) if q==sg]);h=[p for p,q in zip(P,s) if q!=sg];g=g.difference(shapely.union_all(h)) if h else g
    return af.translate(g,-g.bounds[2],0).simplify(size*.004)
# ---------------------------------------------------------------- pedestal and island
def loc(a,b,z):p=RF@np.array([a,b,z]);return p
def quad_prof(m,prof,mat,col=W3):
    """square stone mouldings: rows of half width, height"""
    for (h0,z0),(h1,z1) in zip(prof[:-1],prof[1:]):
        for k in range(4):
            c,s=[(1,0),(0,1),(-1,0),(0,-1)][k];n=np.array([c,s,0.])*(z1-z0)+np.array([0,0,1.])*(h0-h1);l=np.linalg.norm(n)
            if l<1e-6:continue
            P=lambda h,t,z:np.array([c*h-s*t*h,s*h+c*t*h,z]);m.add(np.array([P(h0,-1,z0),P(h0,1,z0),P(h1,1,z1),P(h1,-1,z1)])@RF.T,(n/l)@RF.T,[[0,1,2],[0,2,3]],mat,col)
SHW=lambda z:.760-(z-1.02)*.112/2.98                               # half width of the shaft at height z
def face_fr(k,z):
    """frame on side k of the shaft (0 front, 1 his left, 2 back, 3 his right), u to the reader's right, leaning with the stone"""
    a=[math.pi/2,math.pi,-math.pi/2,0][k];n=np.array([math.cos(a),math.sin(a),0]);u=np.array([-n[1],n[0],0]);v=np.array([0,0,1.])-n*.0376;v/=np.linalg.norm(v);return (RF@(n*SHW(z)+np.array([0,0,z+.18])),RF@u,RF@v,RF@np.cross(u,v))
def monument(lo=False,mid=False):
    m=M();z=.18
    # kerb of black and yellow blocks, sawn joints, then paving
    n=20 if lo else 40;R=4.8;a=np.arange(n+1)/n*2*math.pi
    for i in range(n):
        c=(.62,.44,.07) if i%2 else (.075,.072,.068);a0,a1=a[i],a[i+1];g=0 if lo else .004
        ns=1 if lo else 3;b=np.linspace(a0+g,a1-g,ns+1);co,si=np.cos(b),np.sin(b)
        for r0,z0,r1,z1,nr,nz in((R,-.25,R,z-.03,1,0),(R,z-.03,R-.03,z,.7,.7),(R-.03,z,R-.30,z,0,1)):
            v=np.concatenate([np.c_[co*r0,si*r0,np.full(ns+1,z0)],np.c_[co*r1,si*r1,np.full(ns+1,z1)]]);nn=np.tile(np.c_[co*nr,si*nr,np.full(ns+1,nz)],(2,1));j=np.arange(ns);m.add(v,nn,np.concatenate([np.c_[j,j+1,j+ns+2],np.c_[j,j+ns+2,j+ns+1]]),PAINT,c)
    rr=[1.0,2.2,3.4,R-.30] if not lo else [.9,R-.3];n2=24 if lo else 40;b=np.arange(n2+1)/n2*2*math.pi
    for r0,r1 in zip(rr[:-1],rr[1:]):
        v=np.concatenate([np.c_[np.cos(b)*r0,np.sin(b)*r0,np.full(n2+1,z-.012)],np.c_[np.cos(b)*r1,np.sin(b)*r1,np.full(n2+1,z-.012)]]);j=np.arange(n2);m.add(v,[0,0,1.],np.concatenate([np.c_[j,j+n2+1,j+n2+2],np.c_[j,j+n2+2,j+1]]),MOSA)
    P=[(1.38,-.02),(1.38,.17),(1.24,.17),(1.24,.60),(1.21,.63),(1.10,.70),(1.02,.72),(.955,.77),(.900,.84),(.858,.92),(.835,1.0),(.765,1.0),(.760,1.02),(SHW(4.0),4.0),(.632,4.0),(.632,4.03),(.640,4.03),(.640,4.30),(.655,4.33),(.700,4.37),(.765,4.40),(.780,4.41),(.780,4.43),(.875,4.43),(.875,4.55),(.890,4.56),(.905,4.60),(.930,4.64),(.930,4.665),(.690,4.69),(.690,4.78),(.660,4.79),(.610,4.81),(.575,4.84),(.565,PED)]
    if lo:P=[(1.38,-.02),(1.38,.17),(1.24,.17),(1.24,.62),(1.02,.72),(.835,1.0),(.760,1.02),(SHW(4.0),4.0),(.640,4.30),(.780,4.42),(.875,4.43),(.93,4.665),(.69,4.69),(.69,4.78),(.565,PED)]
    quad_prof(m,[(h,q+z) for h,q in P],WHITE);T=z+PED;B=(np.array([0,0,T]),RF@np.array([1.,0,0]),RF@np.array([0,1.,0]),np.array([0,0,1.]));m.extr(rect(-.52,-.52,.52,.52),B,-.02,PL,BRZ,(.92,.92,.95),back=False)
    if lo:return m
    G=(.36,.33,.29)
    for k in range(4):                                             # joints between the blocks
        for z0,z1 in((1.02,2.02),(2.02,3.0),(3.0,3.99)):
            f=face_fr(k,z0);h=(z1-z0)*1.0006
            for x in(-.33,.33):m.flat(rect(x-.004,0,x+.004,h),f,.0025,INK,G)
        for q in(2.02,3.0):f=face_fr(k,q);w=SHW(q);m.flat(rect(-w,-.004,w,.004),f,.0025,INK,G)
        for w,q0,q1,xs in((.640,4.03,4.30,(-.22,.30)),(1.24,.17,.60,(-.62,.05,.70)),(.690,4.69,4.78,(-.3,.25))):
            a=[math.pi/2,math.pi,-math.pi/2,0][k];nn=np.array([math.cos(a),math.sin(a),0]);f=(RF@(nn*w+np.array([0,0,z])),RF@np.array([-nn[1],nn[0],0]),np.array([0,0,1.]),RF@nn)
            for x in xs:m.flat(rect(x-.004,q0,x+.004,q1),f,.0025,INK,G)
    # front: his name over the years, exactly as cut in the stone
    f=face_fr(0,2.02);ink=(.20,.16,.12);q=[letters(t,size=z_) for t,z_ in(('محمد',.205),('طلعت',.222),('حرب',.232))];w=[-t.bounds[0] for t in q];g=[af.translate(q[0],.40,1.260),af.translate(q[1],.40-w[0]+.010,1.225),af.translate(q[2],.40-w[0]-w[1]*.62,1.330)];print('name widths',[round(t,2) for t in w])
    L=lambda q,fr:m.extr(q,fr,-.004,.0045,INK,ink,back=False) if not mid else m.flat(q,fr,.0045,INK,ink)
    L(shapely.union_all(g),f)
    for a_,b_,y in(('١٢٩٣','١٣٦٠',.800),('١٨٧٦','١٩٤١',.655)):
        x=.27                                                       # first year on the right, then the last, then the small word for the calendar
        for t,ft,h in((a_,'tajawal',.130),('-','aref-ruqaa',.12),(b_,'tajawal',.130),('هجرية' if y>.7 else 'ميلادية','aref-ruqaa',.062)):q=letters(t,ft,size=h);L(af.translate(q,x,y),f);x+=q.bounds[0]-.022
    # his left side: the opening and the close can still be read; the two lines between are too worn in every photograph
    f=face_fr(1,2.02)
    for t,y in(('ان الاستقلال السياسى',1.30),('والاستقلال الاقتصادى',1.08),('والسلطان',.42)):q=letters(t,size=.125);w=q.bounds;L(af.translate(q,(w[2]-w[0])/2,y),f)
    # patch of mortar on the lower front block
    t=np.linspace(0,2*math.pi,26)[:-1];r=1+.16*np.sin(t*3+1)+.10*np.sin(t*7)+.06*np.sin(t*11+2);m.flat(Polygon(np.c_[-.02+.185*r*np.cos(t),.62+.27*r*np.sin(t)]),face_fr(0,1.02),.003,MORT)
    # bollards with gilt caps, and chains
    nb=10;p=[(4.22*math.cos(q),4.22*math.sin(q)) for q in (np.arange(nb)+.35)/nb*2*math.pi]
    for x,y in p:bollard(m,x,y,z-.01,mid)
    for i in range(nb):
        a_,b_=np.array(p[i]),np.array(p[(i+1)%nb]);d=b_-a_;l=np.hypot(*d);d/=l;a_=a_+d*.15;b_=b_-d*.15;N=5 if mid else 17;t=np.linspace(0,1,N+1);P=np.c_[a_+(b_-a_)*t[:,None],z+.70-.30*4*t*(1-t)]
        for j in range(N):link(m,P[j],P[j+1],j%2 if not mid else 0,.016 if mid else .021)
    # floodlights: black steel boxes propped at his feet
    for q in(.55,2.15,3.70,5.25):
        x,y=3.05*math.cos(q),3.05*math.sin(q);n=np.array([-math.cos(q),-math.sin(q),0]);u=np.array([-n[1],n[0],0]);t=1.0;w=n*math.cos(t)+np.array([0,0,1.])*math.sin(t);v=np.cross(w,u)
        if v[2]<0:v=-v
        o=np.array([x,y,z+.36]);uu=np.cross(v,w);fr=(o,uu,v,w);m.extr(rect(-.27,-.22,.27,.22),fr,-.20,0,IRON,(.05,.05,.055));m.extr(rect(-.27,-.22,.27,.22).difference(rect(-.235,-.185,.235,.185)),fr,0,.03,IRON,(.05,.05,.055),back=False);m.flat(rect(-.235,-.185,.235,.185),fr,.004,LAMPG,(.42,.44,.40))
        for s in(-1,1):e=o+uu*s*.30-w*.08;m.box(e[0],e[1],z-.01,.03,.05,.37,q,IRON,(.05,.05,.055))
    # clay pots at the foot of the chains
    if 1:
        for q,s in((4.95,1.),(5.12,.8),(1.42,.9)):pot(m,3.75*math.cos(q),3.75*math.sin(q),z-.012,s,mid)
    return m
def bollard(m,x,y,z,lo=False):
    if lo==3:m.lathe(x,y,z,[(.18,0),(.14,.90)],5,GREEN,(.022,.150,.075),cap=False);m.lathe(x,y,z+.90,[(.15,0),(.01,.12)],5,GOLDP,(.44,.31,.10),cap=False);return
    if lo==2:g=(.022,.150,.075);m.lathe(x,y,z,[(.18,0),(.13,.74),(.15,.76),(.15,.90)],7,GREEN,g,cap=False);m.lathe(x,y,z+.90,[(.156,0),(.13,.085),(.012,.125)],7,GOLDP,(.44,.31,.10),cap=False);return
    n=8 if lo else 16;g=(.022,.150,.075);m.lathe(x,y,z,[(.185,0),(.185,.05),(.160,.09),(.130,.74),(.150,.76),(.150,.90)],n,GREEN,g,cap=False);m.lathe(x,y,z+.90,[(.156,0),(.156,.045),(.135,.085),(.08,.115),(.012,.125)],n,GOLDP,(.44,.31,.10),cap=False)
    if not lo:
        for i in range(12):
            a=i/12*2*math.pi;c,s=math.cos(a),math.sin(a)
            for h in(.795,.855):m.flat(circ(0,0,.013,6),(np.array([x+c*.1515,y+s*.1515,z+h]),np.array([-s,c,0]),np.array([0,0,1.]),np.array([c,s,0])),0,INK,(.01,.03,.02))
def link(m,a,b,k,r):
    d=b-a;l=np.linalg.norm(d);d/=l;s=np.cross(d,[0,0,1.]);s/=np.linalg.norm(s);t=np.cross(s,d);w,h=(s*r*1.35,t*r*.50) if k else (s*r*.50,t*r*1.35);a=a-d*l*.10;b=b+d*l*.10
    for u,n in((w,h),(-w,-h),(h,-w),(-h,w)):N=n/np.linalg.norm(n);v=np.array([a+n-u,a+n+u,b+n+u,b+n-u]);f=[[0,1,2],[0,2,3]] if np.dot(np.cross(v[1]-v[0],v[2]-v[0]),N)>0 else [[0,2,1],[0,3,2]];m.add(v,N,f,GOLDP,(.30,.21,.085))
def pot(m,x,y,z,s,lo=False):
    m.lathe(x,y,z,[(.13*s,0),(.17*s,.26*s),(.19*s,.27*s),(.19*s,.32*s),(.15*s,.32*s)],8 if lo else 14,PAINT,(.16,.085,.055),cap=False);m.lathe(x,y,z+.29*s,[(.16*s,0),(.0,.01)],8,EARTH,(.10,.075,.05),cap=False)
    for i in range(16 if lo else 46):
        a=rg.uniform(0,6.28);e=rg.uniform(.35,1.25);l=rg.uniform(.28,.52)*s;d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]);u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);n=np.cross(u,d);o=np.array([x,y,z+.30*s]);w=.035*s*(1.7 if lo else 1);v=np.array([o,o+d*l*.55+u*w,o+d*l-np.array([0,0,.05*s]),o+d*l*.55-u*w]);m.add(v,(n+d*.4)/np.linalg.norm(n+d*.4),[[0,1,2],[0,2,3]],LEAF,(.10+rg.uniform(0,.05),.17+rg.uniform(0,.08),.045))
# ---------------------------------------------------------------- street lamps: fluted green iron, a crook and a hanging lantern
def lamp(m,x,y,yaw,lo=False,two=False):
    g=(.020,.115,.070);n=6 if lo else 12;m.lathe(x,y,0,[(.30,-.05),(.30,.10),(.22,.18),(.19,.52),(.13,.60),(.115,.9),(.10,1.0),(.075,3.9),(.105,3.95),(.105,4.10),(.07,4.16),(.065,4.75),(.12,4.80),(.12,4.92),(.05,5.02),(.085,5.12),(.05,5.24),(.01,5.32)],n,GREEN,g,cap=False)
    for s in((0,math.pi) if two else (0,)):
        c,q=math.cos(yaw+s),math.sin(yaw+s);t=np.linspace(0,1,5 if lo else 10);P=[np.array([x+c*(.06+.50*(1-math.cos(a*3.05))*.5),y+q*(.06+.50*(1-math.cos(a*3.05))*.5),4.45+.95*math.sin(a*3.05)*1.0+.10*a]) for a in t]
        for a,b in zip(P[:-1],P[1:]):tubeseg(m,a,b,.022,4 if lo else 6,GREEN,g)
        e=P[-1];X,Y,Z=e;m.lathe(X,Y,Z-.62,[(.0,.0),(.055,.03),(.075,.06)],6,GREEN,g,cap=False);m.lathe(X,Y,Z-.56,[(.072,0),(.118,.34)],6,LAMPG,(.42,.36,.24),smooth=False,cap=False);m.lathe(X,Y,Z-.22,[(.15,0),(.15,.02),(.07,.13),(.03,.17),(.015,.24)],6,GREEN,g,smooth=False,cap=False)
def tubeseg(m,a,b,r,n,mat,col):
    d=b-a;d=d/np.linalg.norm(d);s=np.cross(d,[.3,.2,1.]);s/=np.linalg.norm(s);t=np.cross(d,s);q=np.arange(n+1)/n*2*math.pi;N=np.cos(q)[:,None]*s+np.sin(q)[:,None]*t;j=np.arange(n);m.add(np.concatenate([a+N*r,b+N*r]),np.concatenate([N,N]),np.concatenate([np.c_[j,j+1,j+n+2],np.c_[j,j+n+2,j+n+1]]),mat,col)
# ---------------------------------------------------------------- corners of the square. tint slot k picks up the wall colour of that very building
SLOT=lambda k,s=1.:(k*.1,s*.5,0.)
def arcp(cx,cy,R,a0,a1,n):a=np.radians(np.linspace(a0,a1,n+1));return np.c_[cx+R*np.cos(a),cy+R*np.sin(a)]
def sweep(m,P,z,prof,mat,col,smooth=True):
    """moulding carried along an open line whose outside is on the right"""
    P=np.array(P,float);d=np.diff(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];N=np.c_[d[:,1],-d[:,0]];q=np.r_[N[:1],(N[:-1]+N[1:]),N[-1:]];q/=np.linalg.norm(q,axis=1)[:,None];k=np.r_[1,1/np.maximum(.5,(q[1:-1]*N[1:]).sum(1)),1];n=len(P)
    for (o0,z0),(o1,z1) in zip(prof[:-1],prof[1:]):
        e=np.array([z1-z0,-(o1-o0)]);l=np.hypot(*e)
        if l<1e-6:continue
        e/=l
        if smooth:
            v=np.concatenate([np.c_[P+q*(k*o)[:,None],np.full(n,z+h)] for o,h in((o0,z0),(o1,z1))]);nn=np.tile(np.c_[q*e[0],np.full(n,e[1])],(2,1));j=np.arange(n-1);m.add(v,nn,np.concatenate([np.c_[j,j+1,j+n+1],np.c_[j,j+n+1,j+n]]),mat,col)
        else:
            for i in range(n-1):
                A=lambda i,o,h:[*(P[i]+q[i]*k[i]*o),z+h];m.add([A(i,o0,z0),A(i+1,o0,z0),A(i+1,o1,z1),A(i,o1,z1)],[*(N[i]*e[0]),e[1]],[[0,1,2],[0,2,3]],mat,col)
CORN=((0,0),(.10,.02),(.10,.16),(.22,.26),(.46,.34),(.46,.50),(.54,.52),(.60,.66),(0,.72));BAND=((0,0),(.10,.04),(.10,.20),(.05,.26),(0,.27))
def balus(m,P,z,h,mat,col,out=0.,lo=False,post=2.0):
    """stone balustrade along a line"""
    P=np.array(P,float);d=np.diff(P,axis=0);l=np.hypot(*d.T);N=np.c_[d[:,1],-d[:,0]]/l[:,None]
    sweep(m,P,z,((out+.09,0),(out+.09,.12),(out-.09,.12)),mat,col);sweep(m,P,z,((out+.07,h-.15),(out+.11,h-.12),(out+.11,h),(out-.11,h)),mat,col);sweep(m,P[::-1],z,((-out+.11,h-.15),(-out+.11,h)),mat,col)
    if lo:sweep(m,P,z,((out+.02,.1),(out+.02,h-.1)),mat,(col[0],col[1]*.62,0) if mat==WALL_ else tuple(c*.6 for c in col));return
    s=np.r_[0,np.cumsum(l)];n=int(s[-1]/.27)
    for i in range(n+1):
        t=s[-1]*(i+.5)/(n+1);j=min(len(l)-1,np.searchsorted(s,t)-1);p=P[j]+d[j]/l[j]*(t-s[j])+N[j]*out;a=math.atan2(d[j][1],d[j][0])
        if i%9==4:m.box(p[0],p[1],z+.1,.34,.20,h-.22,a,mat,col)
        else:m.lathe(p[0],p[1],z+.12,[(.050,0),(.035,.06),(.078,.24),(.040,.52),(.055,h-.27)],5,mat,col,cap=False)
def rail(m,P,z,h,col,lo=False):
    P=np.array(P,float);d=np.diff(P,axis=0);l=np.hypot(*d.T)
    for q in(.08,h-.04):sweep(m,P,z,((.018,q),(.018,q+.035),(-.018,q+.035),(-.018,q)),IRON,col)
    if lo:return
    for i in range(len(l)):
        n=max(2,int(l[i]/.13))
        for j in range(n):p=P[i]+d[i]*(j+.5)/n;m.box(p[0],p[1],z+.1,.016,.016,h-.14,math.atan2(d[i][1],d[i][0]),IRON,col)
def bow(m,cx,cy,R,a0,a1,nf,z0,fl,wins,col,lo=False,hood=True,shut=True,log=(),frame=None,ww=.62):
    """round-fronted bay: nf narrow facets shaded as one curve; fl floor heights; wins facets that hold a window; log floors with open loggias"""
    P=arcp(cx,cy,R,a0,a1,nf);z=z0;fc=frame or (col[0],col[1]*1.06,0)
    for fi,h in enumerate(fl):
        for i in range(nf):
            fr,L=fr_edge(P[i],P[i+1],z);o=M();W=rect(0,0,L,h)
            if i in wins:
                w=L*ww if fi not in log else L*.80;y0=.95 if fi else .55;y1=h-.75;sh=rect(L/2-w/2,y0,L/2+w/2,y1) if not(fi==0 and hood=='arch') else arch(L/2,w,.5,h-.95,'round',6);dp=.30 if fi not in log else .75
                if lo:o.face(W,fr,WALL_,col,[(sh,.12,DARK,(.5,.5,.5))])
                else:
                    kids=[]
                    if fi not in log:
                        kids=[(rect(L/2-.035,y0,L/2+.035,y1),-.05,SHUT,(.60,.56,.46)),(rect(L/2-w/2,y1-.62,L/2+w/2,y1-.56),-.05,SHUT,(.60,.56,.46))]
                        if shut and hi_(fi,i)<.62:hh=(y1-y0)*(.35+.65*hi_(i,fi+7));kids=[(rect(L/2-w/2,y1-hh,L/2+w/2,y1),-.08,SHUT,shut)]
                    o.face(W,fr,WALL_,col,[(sh.intersection(W),dp,DARK,(.5,.5,.5),kids)])
                    q=.12;ring_=rect(L/2-w/2-q,y0-.02,L/2+w/2+q,y1+q).difference(sh);o.extr(ring_,fr,0,.05,WALL_,fc,back=False);o.extr(rect(L/2-w/2-.2,y0-.16,L/2+w/2+.2,y0-.02),fr,0,.13,WALL_,fc,back=False)
                    if hood and fi:o.extr(Polygon([(L/2-.16,y1+.04),(L/2+.16,y1+.04),(L/2+.22,y1+.46),(L/2-.22,y1+.46)]),fr,0,.14,WALL_,fc,back=False)
            else:o.flat(W,fr,0,WALL_,col)
            n=fr[3]
            for k in range(len(o.V)):      # shade the wall itself as a true curve
                b=(np.broadcast_to(o.N[k],o.V[k].shape)@n)>.985;v=o.V[k];r=np.c_[v[:,0]-cx,v[:,1]-cy,np.zeros(len(v))];r/=np.linalg.norm(r,axis=1)[:,None];N=np.array(np.broadcast_to(o.N[k],v.shape));N[b]=r[b];o.N[k]=N
            m.join(o)
        z+=h
    return P,z
hi_=lambda a,b:(math.sin(a*12.9898+b*78.233+4.1)*43758.5453)%1
def corners(lo=False):
    m=M();nl=2 if lo else 1
    # west: the famous café block. A deep round bow over the shop, balcony on consoles, two floors of loggias, pillared attic
    c=SLOT(0);cl=SLOT(0,1.10);cx,cy,R=-45.7,-.3,8.3;A0,A1=-112,108;P=arcp(cx,cy,R,A0,A1,17 if not lo else 17)
    m.prism(Polygon([*arcp(cx,cy,R+.95,A0,A1,20),*arcp(cx,cy,3,A1,A0,6)]),4.95,5.22,WALL_,cl,bottom=True)
    sweep(m,arcp(cx,cy,R+.95,A0,A1,20),4.95,((0,.0),(.05,.05),(.05,.2),(0,.27)),WALL_,cl)
    if not lo:
        for i in range(18):a=math.radians(A0+(A1-A0)*(i+.5)/18);k=[(0,0),(.86,0),(.86,-.14),(.62,-.22),(.40,-.42),(.22,-.66),(0,-.74)];o=np.array([cx+(R-.02)*math.cos(a),cy+(R-.02)*math.sin(a),4.95]);u=np.array([math.cos(a),math.sin(a),0]);n=np.array([-math.sin(a),math.cos(a),0]);m.extr(Polygon(k),(o,u,np.array([0,0,1.]),-n),-.13,.13,WALL_,cl)
        sweep(m,arcp(cx,cy,R-.45,A0,A1,20),4.15,((0,0),(0,.8)),WALL_,c)
    balus(m,arcp(cx,cy,R+.82,A0,A1,20),5.22,.95,WALL_,cl,lo=lo)
    FL=(4.35,4.25,4.25,4.25,.95);W=(4,6,8,10,12);bow(m,cx,cy,R,A0,A1,17,5.22,FL,W,c,lo,log=(2,3),shut=(.045,.115,.075))
    for z in(9.45,18.0):sweep(m,P,z,BAND,WALL_,cl)
    if not lo:
        for i in range(17):
            if i%2 and 3<=i<=13:                                  # tall pillars across the loggia floors
                a=math.radians(A0+(A1-A0)*(i+.5)/17);m.box(cx+(R+.05)*math.cos(a),cy+(R+.05)*math.sin(a),13.75,.30,.62,8.45,a,WALL_,cl)
        for z in(13.82,18.07):
            for i in W:Q=P[i:i+2];Q=Q[0]+(Q[1]-Q[0])*np.array([[.12],[.88]]);balus(m,Q,z,.92,WALL_,cl,out=-.12)
    zt=5.22+sum(FL);sweep(m,P,zt-.55,CORN,WALL_,cl);m.prism(Polygon([*P,*arcp(cx,cy,2,A1,A0,5)]),zt-.05,zt+.1,WALL_,c)
    balus(m,arcp(cx,cy,R-.25,A0,A1,20),zt+.1,.85,WALL_,cl,lo=lo);a=0;m.box(cx+(R-.2)*math.cos(a),cy+(R-.2)*math.sin(a),zt+.1,.5,2.2,1.55,a,WALL_,cl);m.box(cx+(R-.2),cy,zt+1.65,.62,2.5,.18,0,WALL_,cl)
    # north-east: the sharp block with the red mansard
    c=SLOT(1);cl=SLOT(1,1.10);A,B=np.array(RINGS['ne'][0]),np.array(RINGS['ne'][1]);u1,u2=np.array([.4804,.8770]),np.array([.9194,.3934]);bis=(u1+u2)/np.linalg.norm(u1+u2);H=23.4
    A2,B2=A+u1*8.5,B+u2*8.5;iA,iB=np.array([-u1[1],u1[0]]),np.array([u2[1],-u2[0]]);foot=[A2,A,B,B2];sweep(m,foot,H-.55,CORN,WALL_,cl,False);ins=lambda d,b=0.:[A2-iA*d+u1*(-b),A-iA*d+bis*d*1.2,B-iB*d+bis*d*1.2,B2-iB*d+u2*(-b)]
    Q=ins(.35);z=H+.15;m.prism(Polygon(Q),z,z+3.6,WALL_,c)
    fr,L=fr_edge(Q[1],Q[2],z);w=1.9;m.extr(arch(L/2,w+.5,.55,2.75,'round',8).difference(arch(L/2,w,.3,2.75,'round',8)),fr,0,.12,WALL_,cl,back=False);m.flat(arch(L/2,w,.55,2.5,'round',8),fr,.02,DARK,(.5,.5,.5))
    if not lo:[m.extr(rect(L/2+x-.04,.55,L/2+x+.04,3.0),fr,.02,.07,SHUT,(.10,.20,.18),back=False) for x in(-.42,.42)]
    balus(m,[np.array(Q[0])*.4+np.array(Q[1])*.6,Q[1],Q[2],np.array(Q[2])*.6+np.array(Q[3])*.4],z-.02,.85,WALL_,cl,out=.42,lo=lo);sweep(m,Q,z+3.35,CORN,WALL_,cl,False)
    m.extr(Polygon([(.3,3.6),(L-.3,3.6),(L-.5,4.2),(L*.72,4.45),(L/2,5.05),(L*.28,4.45),(.5,4.2)]),fr,-.35,.05,WALL_,cl)
    Q0,Q1=ins(.55),ins(1.75,1.6);z+=4.05;Pq=[np.array([*p,z]) for p in Q0];Pt=[np.array([*(np.array(p)*.92+np.mean(Q1,0)*.08),z+5.1]) for p in Q1]
    for i in range(4):
        j=(i+1)%4;v=np.array([Pq[i],Pq[j],Pt[j],Pt[i]]);n=np.cross(v[1]-v[0],v[2]-v[0]);n/=np.linalg.norm(n);f=[[0,1,2],[0,2,3]];cen=np.mean(Pq,0)
        if n@(v[0]-cen)<0:n=-n;f=[[0,2,1],[0,3,2]]
        m.add(v,n,f,TILES,(.36,.105,.065));(None if lo else tubeseg(m,Pq[i],Pt[i],.07,5,IRON,(.24,.22,.19)))
    T=Polygon([p[:2] for p in Pt]);m.prism(orient(T,1).buffer(.18,join_style='mitre'),z+5.05,z+5.35,IRON,(.17,.21,.18),bottom=True)
    if not lo:rail(m,[p[:2] for p in Pt],z+5.35,.45,(.10,.13,.11),True)
    # east: eight storeys, corner cut in facets with ornamental strips; a steel frame for a sign on the roof, long empty
    c=SLOT(2);cl=SLOT(2,1.12);E=np.array(RINGS['e']);H=26.6;r=E.mean(0);
    for i,p in enumerate(E):
        n=p-np.array([47.5,.2]);n/=np.linalg.norm(n);a=math.atan2(n[1],n[0]);m.box(*(p+n*.02),5.3,.42,.62,H-6.3,a,WALL_,cl)
        if not lo:
            for k in range(26):z=5.7+k*.78;m.box(*(p+n*.25),z,.10,.34,.42,a,WALL_,c)
            m.box(*(p+n*.12),H-1.0,.55,.85,.35,a,WALL_,cl);m.lathe(*(p+n*.05),H+.9,[(.22,0),(.28,.15),(.12,.3),(.26,.6),(.05,.95)],7,WALL_,cl,cap=False)
    EP=[E[0]+(E[0]-E[1])*.9,*E,E[-1]+(E[-1]-E[-2])*.9];sweep(m,E,H-.60,CORN,WALL_,cl,False);sweep(m,E,H,((-.05,0),(-.05,1.05),(.06,1.05),(.06,1.25),(-.35,1.25)),WALL_,cl,False);sweep(m,E,5.0,BAND,WALL_,cl,False)
    F=(np.array([41.0,.3,H+1.2]),np.array([.03,-1.,0]),np.array([0,0,1.]),np.array([-1.,-.03,0]))
    for x in np.linspace(-4,4,5 if lo else 9):
        o=F[0]+F[1]*x;m.box(o[0],o[1],H,.09,.09,4.6,0,IRON,(.15,.135,.12))
        if not lo:tubeseg(m,np.array([o[0]+2.0,o[1],H]),o+np.array([0,0,2.6]),.03,4,IRON,(.17,.13,.10))
    for y in(.3,1.5,2.6,3.35):m.extr(rect(-4.1,y,4.1,y+.07),F,-.04,.04,IRON,(.16,.14,.12))
    if not lo:
        for x in np.arange(-4,4,1.):tubeseg(m,F[0]+F[1]*x+np.array([0,0,.3]),F[0]+F[1]*(x+1)+np.array([0,0,1.5]),.02,4,IRON,(.17,.13,.10))
    # south: rounded ends of the long block, a raised parapet on each
    c=SLOT(3);cl=SLOT(3,1.10);H=20.2
    for k in('sa','sb'):
        Q=np.array(RINGS[k]);sweep(m,Q,H-.55,CORN,WALL_,cl,False);sweep(m,Q,H,((.02,.1),(.02,1.5),(.14,1.55),(.14,1.75),(-.4,1.75),(-.4,0)),WALL_,cl,False);sweep(m,Q,5.0,BAND,WALL_,cl,False)
        if not lo:
            for i in range(len(Q)-1):
                fr,L=fr_edge(Q[i],Q[i+1],H);m.extr(rect(L*.18,.35,L*.82,1.3),fr,.02,.07,WALL_,c,back=False);m.lathe(*Q[i],H+1.75,[(.16,0),(.22,.12),(.10,.25),(.2,.48),(.03,.75)],7,WALL_,cl,cap=False)
    # north: the sweeping crescent; a round drum crowns each end
    c=SLOT(4);cl=SLOT(4,1.10);H=17.
    for cx,cy,R,a0,a1 in((7.5,39.5,7.35,-148,2),(-27.0,24.9,6.45,-122,8)):
        Q=arcp(cx,cy,R,a0,a1,16);sweep(m,Q,H-1.5,((0,0),(0,1.5)),WALL_,c);sweep(m,Q,H-1.5,BAND,WALL_,cl);sweep(m,Q,H-.35,CORN,WALL_,cl);sweep(m,Q,H+.36,((-.02,0),(-.02,1.25),(.10,1.3),(.10,1.5),(-.35,1.5),(-.35,0)),WALL_,cl)
        m.prism(Polygon([*Q,*arcp(cx,cy,2,a1,a0,5)]),H+.2,H+.38,WALL_,c);m.prism(Polygon([*Q,*arcp(cx,cy,R-1.35,a1,a0,16)]),H-1.52,H-1.5,WALL_,c,top=False,bottom=True)
        if not lo:
            n=int(math.radians(a1-a0)*R/.42)
            for i in range(n):a=math.radians(a0+(a1-a0)*(i+.5)/n);m.box(cx+(R+.09)*math.cos(a),cy+(R+.09)*math.sin(a),H-.72,.20,.20,.34,a,WALL_,cl)
            for i in range(7):
                a=math.radians(a0+(a1-a0)*(i+.5)/7);m.box(cx+(R+.03)*math.cos(a),cy+(R+.03)*math.sin(a),H+.55,.10,1.1,.75,a,WALL_,c)
            for a in(a0+14,a1-14):a=math.radians(a);x,y=cx+R*math.cos(a),cy+R*math.sin(a);m.box(x,y,H+.3,.75,.95,2.1,a,WALL_,cl);m.box(x,y,H+2.4,.95,1.15,.2,a,WALL_,cl);m.lathe(x,y,H+2.6,[(.30,0),(.42,.25),(.30,.5),(.05,.62)],8,WALL_,cl,cap=False)
    # south-west: the 1930s block. A low drum faced in marble slabs, above it a curved bay between two bands of carved leaves
    c=SLOT(5);cl=SLOT(5,1.12);cx,cy,R=-43.2,-35.6,9.95;Q=arcp(cx,cy,R,-4,94,20)
    k=[]
    for i in range(20):
        fr,L=fr_edge(Q[i],Q[i+1],0);o=M()
        if 1<i<18 and i%4!=1:o.face(rect(0,-.1,L,4.1),fr,WALL_,cl,[(rect(.0,.42,L,3.0),.22,DARK,(.8,.8,.8),[] if lo else [(rect(-.03,.42,.03,3.0),-.05,SHUT,(.30,.29,.27)),(rect(0,2.3,L,2.36),-.05,SHUT,(.30,.29,.27))]),(rect(.0,3.1,L,3.75),-.10,PAINT,(.055,.12,.085))])
        else:o.flat(rect(0,-.1,L,4.1),fr,0,WALL_,cl)
        if i in(1,2,3,16,17,18):o.face(rect(0,4.1,L,8.7),fr,CLAD,W3,[(rect(.1,5.3,L-.1,7.4),.25,DARK,(.5,.5,.5))])
        else:o.flat(rect(0,4.1,L,8.7),fr,0,CLAD)
        for j in range(len(o.V)):
            v=o.V[j];b=(np.broadcast_to(o.N[j],v.shape)@fr[3])>.985;r=np.c_[v[:,0]-cx,v[:,1]-cy,np.zeros(len(v))];r/=np.linalg.norm(r,axis=1)[:,None];N=np.array(np.broadcast_to(o.N[j],v.shape));N[b]=r[b];o.N[j]=N
        m.join(o)
    sweep(m,Q,4.0,((0,0),(.75,.05),(.80,.10),(.80,.22),(0,.26)),WALL_,cl);sweep(m,Q,8.55,((0,0),(.22,.04),(.22,.30),(0,.32),(0,1.0),(-.25,1.0)),WALL_,cl);m.prism(Polygon([*Q,(-43,-34)]),8.6,8.75,WALL_,c);sweep(m,Q[2:19],8.88,((.04,0),(.10,.02),(.10,.62),(.04,.64)),PAINT,(.035,.11,.075))
    cx,cy,R=-41.5,-34.2,6.65;a0,a1=-36,114;P,z=bow(m,cx,cy,R,a0,a1,11,8.7,(4.1,4.1,4.1,4.1,4.4),(4,5,6),c,lo,hood=False,shut=(.12,.115,.10),ww=.74);Pp=arcp(cx,cy,R,a0,a1,11)
    sweep(m,Pp,z,((.06,-.1),(.16,0),(.16,.35),(-.4,.35)),WALL_,cl);m.prism(Polygon([*Pp,(-43,-36)]),z-.1,z+.1,WALL_,c)
    for i in(2,3,7,8):
        fr,L=fr_edge(Pp[i],Pp[i+1],8.75);m.extr(rect(.10,.3,L-.10,z-9.2),fr,0,.10,WALL_,cl,back=False)
        if not lo:
            for j in range(24):                                   # carved leaves, one bent stem to a panel
                y=.65+j*.82;s=1 if (i+j)%2 else -1
                for t in(-.42,.05,.45):
                    x=L/2+s*t*.55;m.extr(af.rotate(af.scale(circ(x,y+.1+.3*t,.17,7),.55,1.35),s*(40+50*t),origin=(x,y+.1+.3*t)),fr,.10,.145,WALL_,(cl[0],cl[1]*1.08,0),back=False)
    for h in(12.8,16.9,21.0,25.1):
        G=arcp(cx,cy,R+1.0,a0+150*3.75/11,a0+150*7.25/11,8);g0=arcp(cx,cy,R-.1,a0+150*3.75/11,a0+150*7.25/11,8);m.prism(Polygon([*G,*g0[::-1]]),h-.02,h+.14,WALL_,cl,bottom=True)
        rail(m,[g0[0],*G,g0[-1]],h+.14,.95,(.05,.05,.052),lo)
    return m
def street(lo=False):
    m=M()
    for x,y,a,t in LAMPS:lamp(m,x,y,a,lo,t)
    for x,y in BOLL:bollard(m,x,y,-.01,3 if lo else 2)
    return m
# ---------------------------------------------------------------- plan of the square, from the map
def rnd3(a,b,c,d,n):
    """round off corner b of a-b-c: start and end d away, n facets"""
    a,b,c=map(np.array,(a,b,c));p=b+(a-b)/np.linalg.norm(a-b)*d;q=b+(c-b)/np.linalg.norm(c-b)*d;t=np.linspace(0,1,n+1)[:,None];return ((1-t)**2*p+2*t*(1-t)*b+t*t*q).round(1).tolist()
E_=lambda cx,cy,R,a0,a1,n:arcp(cx,cy,R,a0,a1,n).round(1).tolist()
RINGS=dict(ne=[[35.4,31.5],[39.0,27.6]],e=[[44.0,8.2],[40.6,6.3],[38.6,3.0],[38.0,-.6],[38.9,-4.1],[41.2,-7.2]],sa=rnd3((57.1,-35.8),(28.8,-21.3),(23.9,-27.1),4.6,3),sb=rnd3((6.0,-33.5),(-4.1,-31.5),(-17.4,-55.4),5.2,3))
B=json.load(open('site/buildings.json'));ID=dict(w=2160,ne=23399,e=23377,s=78,n=126,sw=23379)
old={k:[[v[i]/10,v[i+1]/10] for i in range(0,len(v),2)] for k,v in((k,B[i][4][0]) for k,i in ID.items())}
def put(ring,at,new):
    """swap the corner nearest to `at` for the points in new"""
    r=[[round(x-X0,1),round(y-Y0,1)] for x,y in ring];i=[j for j,p in enumerate(r) if any(math.hypot(p[0]-a[0],p[1]-a[1])<.15 for a in at)];assert len(i)==len(at),(i,at)
    j=i[0];cw=shapely.LinearRing(r).is_ccw;k=[p for q,p in enumerate(r) if q not in i];pr,nx=np.array(r[j-1]),np.array(new[0]);new=new if np.linalg.norm(pr-np.array(new[0]))<np.linalg.norm(pr-np.array(new[-1])) else new[::-1];return k[:j]+[list(p) for p in new]+k[j:]
newr=dict(ne=put(old['ne'],[(31.6,24.5)],RINGS['ne']),e=put(old['e'],[(39.7,6.7),(38.1,-5.7)],RINGS['e']),s=put(put(old['s'] ,[(28.8,-21.3)],RINGS['sa']) and [[x+X0,y+Y0] for x,y in put(old['s'],[(28.8,-21.3)],RINGS['sa'])],[(-4.1,-31.5)],RINGS['sb']))
E=[(r[1]/10,shapely.LineString([(r[4][i]/10-X0,r[4][i+1]/10-Y0) for i in range(0,len(r[4])-1,2)])) for r in json.load(open('site/streets.json')) if not r[3] and r[0]>0]
E=[(w,l) for w,l in E if l.distance(shapely.Point(0,0))<60];road=shapely.union_all([l.buffer(w/2,cap_style='flat',join_style='round') for w,l in E]);near=[]
for i,b in enumerate(B):
    r=b[4][0]
    if math.hypot(r[0]/10-X0,r[1]/10-Y0)<140 and i not in ID.values():near.append(Polygon([(r[j]/10-X0,r[j+1]/10-Y0) for j in range(0,len(r),2)]).buffer(0))
drum=Polygon([*arcp(-43.2,-35.6,9.95,-4,94,14),(-43,-34)]).buffer(0);near+=[Polygon([(x-X0,y-Y0) for x,y in old[k]]).buffer(0) if k not in newr else Polygon(newr[k]).buffer(0) for k in ID]+[drum];houses=shapely.union_all(near)
assert all(Polygon(r).is_valid for r in newr.values()),'ring';isl=shapely.Point(0,0).buffer(4.82,16);print('island to the nearest road edge',round(isl.distance(road),2),'m; to a traffic line',round(min(l.distance(isl) for w,l in E),2))
free=shapely.Point(0,0).buffer(36).difference(road.buffer(.95)).difference(houses.buffer(2.2)).difference(isl.buffer(3));BOLL=[];LAMPS=[];TREES=[];rb=road.buffer(.95)
for g in sorted(polys(free),key=lambda g:-g.area):
    if g.area<25:continue
    c=np.array(orient(g,1).exterior.coords)[:-1];ln=shapely.LineString([*c,c[0]]);s=0;run=[]
    while s<ln.length:
        p=ln.interpolate(s)
        if p.distance(rb)<.08 and 13<math.hypot(p.x,p.y)<27.5 and houses.distance(p)>2.6:run.append((p.x,p.y))
        s+=3.3
    BOLL+=[q for q in run if all(math.hypot(q[0]-b[0],q[1]-b[1])>2.2 for b in BOLL)]
    fr_=min(run,key=lambda q:abs(math.hypot(*q)-19)) if run else None
    if not fr_:continue
    a=math.atan2(fr_[1],fr_[0]);o=np.array([math.cos(a),math.sin(a)]);t=np.array([-o[1],o[0]]);f0=np.array(fr_)
    LAMPS.append((*(f0+o*1.0+t*.3).round(2),round(a+math.pi,2),False))
    k=0
    for d,e,pm in((2.2,3.6,0),(2.2,-3.6,1),(3.4,6.6,1),(3.4,-6.6,0),(5.6,0,0),(6,9.2,0),(6,-9.4,1)):
        q=f0+o*d+t*e;P_=shapely.Point(*q)
        if P_.distance(houses)>3.4 and P_.distance(road)>1.6 and all(math.hypot(q[0]-x,q[1]-y)>2.6 for x,y,*_ in TREES) and k<5:TREES.append((*q,pm));k+=1
TR=[]
for x,y,pm in TREES:       # the tree code tells palms from broad trees by where they stand: nudge each onto a spot that gives the right kind
    X,Y=round((x+X0)*10),round((y+Y0)*10);b=min(((i*i+j*j,X+i,Y+j) for i in range(-7,8) for j in range(-7,8) if (abs(math.sin((X+i)*.37+(Y+j)*.71))<.30)==bool(pm)));TR+=[b[1],b[2],int(rg.integers(36,44)) if pm else int(rg.integers(27,33))]
BOLL=[(round(x,2),round(y,2)) for x,y in BOLL if all(math.hypot(x-a,y-b)>1.0 for a,b,*_ in LAMPS)];print('bollards',len(BOLL),'lamps',len(LAMPS),'trees',len(TREES))
def packs(m,ao=.6,eps=.03,split_=None,c=(0,0),z=0.):
    """same byte layout as the landmarks; contact shade reaches ao metres"""
    global bake;o=bake
    def b2(v,n,f,rays=40,R=0,floor=None,o=o):
        from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
        sc=rs.EmbreeScene();TriangleMesh(sc,v[f].astype(np.float32));out=np.zeros(len(v));K=48;big=np.linalg.norm(v[:,:2],axis=1)*0+ao;fig=(v[:,2]>5.0)&(np.hypot(v[:,0],v[:,1])<1.1);e=np.where(fig,.006,eps)[:,None];Rr=np.where(fig,.30,big)
        for s in range(K):
            u1,u2=(s+.5)/K,(s*.618034)%1;r=math.sqrt(u1);ph=2*math.pi*u2;d=np.array([r*math.cos(ph),r*math.sin(ph),math.sqrt(1-u1)]);t=np.where(np.abs(n[:,:1])<.9,[[1.,0,0]],[[0,1.,0]]);a=np.cross(n,t);a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9);b=np.cross(n,a);D=a*d[0]+b*d[1]+n*d[2];h=np.asarray(sc.run((v+n*e).astype(np.float32),D.astype(np.float32),query='DISTANCE'));out+=np.where((h>0)&(h<Rr),1-(h/Rr)**.7,0)
        return 1-out/K
    bake=b2;r=pack(m,c,z,ao=bool(split_),mx=split_) if split_ else pack(m,c,z,ao=True,mx=None);bake=o;return r
if __name__=='__main__':
    out={};m=monument(mid=True);m.join(figure(.20,.32));out['mid']=packs(m)
    m=monument(True);m.join(figure(.028,.035));out['far']=packs(m)
    m=corners();m.join(street());out['cnear']=packs(m,1.6,.04,4.);m=corners(True);m.join(street(True));out['cfar']=packs(m,1.6,.04)
    m=monument();m.join(figure(1.,1.));near_=packs(m)
    rd=lambda P:[int(round((q[k]+(X0,Y0)[k])*10)) for q in P for k in(0,1)]
    J=dict(at=[X0,Y0],rings=[[ID[k],old[k][0][0],len(old[k]),rd(newr[k])] for k in newr],tint=[ID[k] for k in('w','ne','e','s','n','sw')],solid=[[2,[rd(list(isl.exterior.coords)[:-1])]],[87,[rd(list(orient(drum,1).exterior.coords)[:-1])]]],trees=TR,posts=[v for x,y in [*BOLL,*[l[:2] for l in LAMPS]] for v in(round((x+X0)*10),round((y+Y0)*10),0)],**out)
    json.dump(J,open('site/harb.json','w'),separators=(',',':'));json.dump(near_,open('site/harb_near.json','w'),separators=(',',':'))
    for k,v in [*out.items(),('near',near_)]:print(k,v['nt'],'triangles',v['nv'],'corners',len(v['d'])//1000,'kB')
