# The gates of Khan el-Khalili: Bab al-Ghuri and Bab al-Badistan (Sultan al-Ghuri, 1511) and a plain entrance arch towards the Hussein square.
# python3 khan_gates.py        writes site/lm_khan.json, its entry in site/lm_far.json, the solid parts in site/lm_solid.json, and makes room in site/buildings.json
import sys,json,math,pickle,io
for _f in('kit.py','export.py'):exec(open(_f).read())
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
_s=open('stores_text.py').read();exec(_s[_s.index("F='fonts"):_s.index("W={'tarek_ar'")])
V3=np.array;FRT=(V3([0.,0,0]),V3([1.,0,0]),V3([0,0,1.]),V3([0,-1.,0]))          # local: front faces -y, x to the right
fr_at=lambda y:(V3([0.,y,0]),FRT[1],FRT[2],FRT[3])
WHT=(1.62,1.60,1.55);DRK=(.42,.42,.46);RED=(.86,.62,.50);PAL=(1.10,1.02,.90);BUF=(1.0,.95,.87);SH=(.90,.84,.76)
ring=lambda a,b:a.difference(b)
def words(t,font,sub,w,xc,y,h,maxw):
    W,o=outline(t,font,sub,w);k=h/1000;k2=min(k,maxw/W);ps=[Polygon([(xc+p*k2,y+(h-1000*k2)/2+q*k2) for p,q in zip(r[0][::2],r[0][1::2])],[[(xc+p*k2,y+(h-1000*k2)/2+q*k2) for p,q in zip(i[::2],i[1::2])] for i in r[1:]]).buffer(0) for r in o];return [p.simplify(.004) for p in ps]
def voussoirs(m,xc,w,y0,h,band,d,n,ca,cb,kind='pointed',zig=False,y=0.):
    """ring of wedge stones round an arch, in two colours or with a carved zigzag"""
    a=arch(xc,w,y0,h,kind,14);b=arch(xc,w+2*band,y0-1,h+band*1.12+1,kind,14);R=ring(b,a);cy=y0+h-w*.62;f=fr_at(y)
    for i in range(n):
        t0,t1=[math.pi*(1.0-(i+e)/n)*1.12-.06*math.pi for e in(0,1)];q=Polygon([(xc,cy)]+[(xc+9*math.cos(t),cy+9*math.sin(t)) for t in np.linspace(t0,t1,4)]).intersection(R).intersection(rect(xc-9,y0+h-w*.80,xc+9,99))
        for p in polys(q):
            m.extr(p,f,0,d+(.018 if i%2 else 0),STONE,ca if i%2 else cb,back=False)
            if zig:
                tm=(t0+t1)/2
                for s in(-1,1):
                    e=tm+s*(t1-t0)*.25;r0=w*.62;L=af.rotate(rect(-.05,-band*.62,.05,band*.62),e-math.pi/2+s*.62,origin=(0,0),use_radians=True)
                    m.extr(af.translate(L,xc+(r0+band*.30)*math.cos(e),cy+(r0+band*.42)*math.sin(e)).intersection(p),f,d,d+.05,STONE,PAL,back=False)
def mould(m,line,w,d,col=PAL,y=0.):
    for q in polys(line.buffer(w/2,cap_style='flat',join_style='mitre')):m.extr(q,fr_at(y),0,d,STONE,col,back=False)
def ablaq_panel(m,R,xc,w,y0,h,off,roundel,y=0.):
    """white panel with black curved bands that follow the arch and a white disc in each corner"""
    A=lambda o:arch(xc,w+2*o,y0-3,h+o*1.12+3,'pointed',14);P=R.difference(A(off));f=fr_at(y);m.extr(P,f,0,.03,MARB,(.98,.95,.88),back=False)
    for a,b in((.16,.26),(.36,.50)):
        for q in polys(ring(A(off+b),A(off+a)).intersection(R)):m.flat(q,f,.034,MARB,(.10,.10,.12))
    x0,y0_,x1,y1=R.bounds
    for q in polys(ring(R,R.buffer(-.10))):m.flat(q,f,.036,MARB,(.12,.12,.14))
    for s in(-1,1):
        cx,cy=(x1-roundel*1.75 if s>0 else x0+roundel*1.75),y1-roundel*1.75
        m.flat(circ(cx,cy,roundel*1.35,20),f,.040,MARB,(.10,.10,.12));m.extr(circ(cx,cy,roundel,20),f,.03,.06,MARB,(1.08,1.05,.98),back=False)
def lattice(m,R,s,w,y=0.,cg=(.72,.78,.86),cw=(1.22,1.18,1.08)):
    f=fr_at(y);m.flat(R,f,.02,STONE,cg);x0,y0,x1,y1=R.bounds;L=[]
    for k in range(-30,31):
        for a in(0,1):L.append(shapely.LineString([(x0+k*s,y0),(x0+k*s+(y1-y0)*(1 if a else -1),y1)]))
        L.append(shapely.LineString([(x0+(k+.5)*s,y0),(x0+(k+.5)*s,y1)])) if k%2 else None
    for q in polys(shapely.union_all([l.buffer(w/2) for l in L if l]).intersection(R)):m.flat(q.simplify(.01),f,.032,STONE,cw)
    for q in polys(ring(R,R.buffer(-.09))):m.extr(q,f,0,.05,STONE,PAL,back=False)
def quarter(m,xc,yc,r,y,col,chev=0,stripes=0,nu=20,nv=9):
    """half dome of radius r let into the wall, open to the front"""
    bands=6
    for b in range(bands):
        for k in range(nu):
            a0,a1=math.pi*k/nu,math.pi*(k+1)/nu
            def P(a,t):return V3([xc+r*math.cos(a)*math.cos(t),y+r*math.sin(t)*.98,yc+r*math.sin(a)*math.cos(t)]) if 0 else V3([xc-r*math.cos(a)*math.cos(t),y+r*math.sin(a)*math.cos(t),yc+r*math.sin(t)*1.12])
            t0,t1=math.pi/2*b/bands,math.pi/2*(b+1)/bands;z=(abs((k*8/nu)%2-1)*.9 if chev else 0);c=col
            if chev:c=RED if int(b+z+.5)%2 else PAL
            if stripes:c=RED if k%2 else PAL
            v=[P(a0,t0),P(a1,t0),P(a1,t1),P(a0,t1)];cc=V3([xc,y,yc]);n=[(cc-q)/np.linalg.norm(cc-q) for q in v];m.add(v,V3(n),[[0,2,1],[0,3,2]] if np.cross(v[1]-v[0],v[2]-v[0])@n[0]<0 else [[0,1,2],[0,2,3]],STONE,c)
def stalact(m,x0,x1,z,y,tiers,cw,ch,step,col=PAL,taper=0.):
    """rows of small pointed cells, each row standing further out than the one below"""
    for t in range(tiers):
        a,b=x0+taper*t,x1-taper*t;n=max(1,round((b-a)/cw))
        for i in range(n):
            xc=a+(b-a)*(i+.5+(.0 if t%2 else 0))/n;w=(b-a)/n;f=fr_at(y);d=step*(t+1);o=rect(xc-w/2,z+t*ch,xc+w/2,z+(t+1)*ch).difference(arch(xc,w*.78,z+t*ch-.02,ch*.80,'pointed',4))
            m.extr(o,f,0,d,STONE,col if (i+t)%2 else SH,back=False);m.flat(arch(xc,w*.78,z+t*ch-.02,ch*.80,'pointed',4),f,d-step*.8,STONE,(.72,.66,.58))
trefoil=lambda xc,y0,w,ys,rs,wc,top:shapely.union_all([rect(xc-w/2,y0,xc+w/2,ys),circ(xc-w/2+rs,ys,rs,24),circ(xc+w/2-rs,ys,rs,24),rect(xc-w/2+rs,ys-.01,xc+w/2-rs,ys+rs*.9),arch(xc,wc,ys-1,top-ys+1,'pointed',12)]).buffer(.02).buffer(-.02).simplify(.01)
mash=lambda x,y,w,h:[(rect(x-w/2,y,x+w/2,y+h*.62),.16,GLASS,(1,1,1),[(rect(x-w/2+i*w/5-.018,y,x-w/2+i*w/5+.018,y+h*.62),-.10,WOOD,(1.5,1.3,1.1)) for i in range(1,5)]+[(rect(x-w/2,y+h*.62*j/7-.018,x+w/2,y+h*.62*j/7+.018),-.11,WOOD,(1.5,1.3,1.1)) for j in range(1,7)])]
def window(m,x,y,w,h,f):
    """bars above, a carved wooden panel below, in a wooden frame"""
    m.flat(rect(x-w/2,y,x+w/2,y+h),f,.01,WOOD,(.25,.2,.18));m.extr(ring(rect(x-w/2-.07,y-.07,x+w/2+.07,y+h+.07),rect(x-w/2,y,x+w/2,y+h)),f,0,.09,WOOD,(1.7,1.3,1.1),back=False);m.extr(rect(x-w/2,y,x+w/2,y+h*.34),f,.01,.05,WOOD,(1.6,1.25,1.05),back=False)
    for i in range(3):m.extr(arch(x-w/2+(i+.5)*w/3,w/3*.66,y+.06,h*.24,'pointed',3),f,.05,.07,WOOD,(1.1,.85,.7),back=False)
    b=[rect(x-w/2+i*w/6-.013,y+h*.34,x-w/2+i*w/6+.013,y+h) for i in range(1,6)]+[rect(x-w/2,y+h*.34+h*.66*j/8-.013,x+w/2,y+h*.34+h*.66*j/8+.013) for j in range(1,8)];m.extr(shapely.union_all(b),f,.02,.06,WOOD,(1.5,1.2,1.0),back=False)
def backside(m,w,h,T,W):
    q=M();voussoirs(q,0,w,0,h,.50,.05,19,PAL,SH)
    for z in(6.2,11.2):mould(q,shapely.LineString([(-W/2,z),(W/2,z)]),.14,.10)
    q.extr(ring(rect(-.5,7.15,.5,9.05),rect(-.35,7.3,.35,8.9)),FRT,0,.06,STONE,PAL,back=False)
    for z in(3.1,):q.extr(rect(-W/2,z,-w/2-.6,z+.12),FRT,0,.05,STONE,SH,back=False);q.extr(rect(w/2+.6,z,W/2,z+.12),FRT,0,.05,STONE,SH,back=False)
    m.join(q,V3([[-1.,0,0],[0,-1.,0],[0,0,1.]]),(0,T,0))
def badistan(lo):
    m=M();W,T=9.0,2.1;R=shapely.union_all([rect(-W/2,-.4,W/2,11.9),Polygon([(-W/2,11.8),(-3.55,11.8),(-3.6,12.5),(-3.95,12.7),(-W/2,12.35)]),Polygon([(3.2,11.8),(3.15,13.2),(3.6,13.45),(4.2,13.3),(4.3,12.4),(W/2,11.9),(W/2,11.7)])]);A=arch(0,3.5,-.4,5.4,'pointed',14);P=R.difference(A);TF=trefoil(0,6.9,5.5,8.95,1.35,2.6,11.35)
    m.face(P,FRT,STONE,BUF,[(TF,.95,STONE,(1.02,.96,.86),[])]);m.rim(P,FRT,-T,0,STONE,BUF);m.flat(R.difference(A).difference(rect(-.35,7.3,.35,8.6)),fr_at(T),0,STONE,(.93,.88,.80),True);m.flat(rect(-.35,7.3,.35,8.6),fr_at(T),-.01,WOOD,(1.6,1.0,.8),True)
    if lo:return m,W,T
    voussoirs(m,0,3.5,0,5.0,.72,.05,26,(.98,.90,.80),SH,zig=True);ablaq_panel(m,rect(-3.0,3.7,3.0,6.15),0,3.5,0,5.0,.80,.30)
    for s in(-1,1):mould(m,shapely.LineString([(s*3.1,0),(s*3.1,6.28)]),.12,.09)
    mould(m,shapely.LineString([(-3.2,6.28),(3.2,6.28)]),.14,.11);mould(m,shapely.LineString([(-4.5,6.75),(4.5,6.75)]),.16,.12)
    for i in range(18):m.extr(rect(-4.4+i*.5,6.42,-3.98+i*.5,6.66),FRT,0,.03,STONE,PAL if i%2 else SH,back=False)
    mould(m,shapely.LineString(TF.exterior.coords).difference(rect(-9,6,9,7.1)),.20,.12)
    for q,c in zip((.16,.34),(RED,PAL)):
        for g in polys(ring(TF.buffer(q+.16),TF.buffer(q)).intersection(rect(-3.6,7.1,3.6,99))):m.extr(g,FRT,0,.05+.02*(q<.2),STONE,c,back=False)
    lattice(m,rect(-3.75,9.0,3.75,11.72).difference(TF.buffer(.52)),.34,.055)
    for s in(-1,1):m.extr(circ(s*2.55,11.05,.34,20),FRT,.02,.07,MARB,(1.05,1.02,.95),back=False);m.extr(circ(s*2.55,11.05,.42,20).difference(circ(s*2.55,11.05,.34,20)),FRT,.02,.09,STONE,PAL,back=False)
    mould(m,shapely.LineString([(-3.95,11.85),(3.3,11.85)]),.14,.13);m.extr(circ(0,11.55,.30,16),FRT,.0,.14,STONE,PAL,back=False);m.extr(circ(0,11.55,.14,12),FRT,.14,.2,STONE,SH,back=False)
    f=fr_at(.95)
    for x in(-1.75,0,1.75):window(m,x,7.35,.72,1.75,f)
    # squinches and half dome
    quarter(m,0,9.98,1.12,.0,PAL,chev=1);stalact(m,-1.12,1.12,9.40,.95,3,.32,.20,.26)
    for s in(-1,1):stalact(m,*sorted((s*1.12,s*2.72)),9.12,.95,3,.40,.26,.24);
    for x in(-.88,.88):m.lathe(x,.55,9.05,[(.04,0),(.10,.16),(.20,.34)],8,STONE,SH,cap=False)
    backside(m,3.5,5.0,T,W)
    return m,W,T
def ghuri(lo):
    m=M();W,D,T=9.6,2.5,4.5;R=shapely.union_all([rect(-W/2,-.4,W/2,12.2),rect(2.9,12.1,W/2,12.9)]);O=trefoil(0,-.4,5.7,7.6,1.45,2.9,10.9);A=arch(0,3.4,-.4,5.3,'pointed',14)
    F=R.difference(O);m.flat(F,FRT,0,STONE,BUF);m.rim(F,FRT,-D,0,STONE,(.97,.91,.82));B=rect(-2.95,-.4,2.95,11.0).difference(A);fb=fr_at(D);T1=trefoil(0,6.75,4.3,8.1,1.05,2.0,10.0)
    m.face(B,fb,STONE,(1.0,.94,.85),[] if lo else [(T1,.75,STONE,(1.02,.95,.84),[(arch(0,.62,7.0,1.5,'pointed',6),.12,WOOD,(1.9,1.0,.9))])]);m.rim(A,fb,-(T-D),0,STONE,(.95,.89,.80),inward=True)
    G=R.difference(A);m.flat(G,fr_at(T),0,STONE,(.94,.89,.81),True);m.rim(R,FRT,-T,0,STONE,BUF)
    if lo:return m,W,T
    voussoirs(m,0,3.4,0,4.9,.62,.05,17,(1.02,.95,.84),(.95,.88,.78),y=D);mould(m,shapely.LineString(ring(arch(0,3.4+1.3,0,4.9+.74,'pointed',14),rect(-9,-9,9,.0)).exterior.coords).difference(rect(-9,-1,9,.2)),.09,.12,y=D)
    m.extr(circ(0,5.95,.26,16),fb,0,.16,STONE,PAL,back=False);m.extr(circ(0,5.95,.12,12),fb,.16,.24,STONE,SH,back=False)
    for s in(-1,1):mould(m,shapely.LineString([(s*2.42,0),(s*2.42,6.62)]),.10,.10,y=D)
    m.extr(rect(-2.5,6.0,2.5,6.66),fb,0,.04,STONE,(.70,.52,.42),back=False);mould(m,shapely.LineString([(-2.55,5.98),(2.55,5.98)]),.07,.10,y=D);mould(m,shapely.LineString([(-2.55,6.70),(2.55,6.70)]),.09,.12,y=D)
    for q in words('عز لمولانا السلطان الملك الأشرف قانصوه الغوري','aref-ruqaa','arabic',700,0,6.05,.55,4.7):m.extr(q,fb,.04,.065,STONE,(1.02,.86,.70),back=False)
    f=fr_at(D+.75);quarter(m,0,8.95,.98,D,PAL,stripes=1);stalact(m,-.98,.98,8.50,D+.75,2,.28,.20,.30)
    for s in(-1,1):stalact(m,*sorted((s*.98,s*2.13)),8.0,D+.75,3,.38,.24,.20)
    for g in polys(ring(T1.buffer(.30),T1).intersection(rect(-3,7.0,3,99))):m.extr(g,fb,0,.05,STONE,RED,back=False)
    # the outer arch: red and buff stones, a rope moulding, spandrels
    S=ring(O.buffer(.5),O).intersection(rect(-9,6.9,9,99));c0=(0,7.8)
    for i in range(30):
        t0,t1=[math.pi*(1.08-1.16*(i+e)/30) for e in(0,1)];q=Polygon([c0]+[(c0[0]+9*math.cos(t),c0[1]+9*math.sin(t)) for t in(t0,(t0+t1)/2,t1)])
        for p in polys(q.intersection(S)):m.extr(p,FRT,0,.05,STONE,RED if i%2 else PAL,back=False)
    mould(m,shapely.LineString(O.buffer(.58).exterior.coords).difference(rect(-9,-9,9,6.9)),.12,.11);lattice(m,rect(-4.0,9.3,4.0,11.65).difference(O.buffer(.72)),.40,.07,cg=(.95,.86,.74),cw=(1.2,1.1,.97))
    for z,h in((6.6,.16),(11.75,.18)):mould(m,shapely.LineString([(-4.75,z),(-3.05 if z<7 else 4.75,z)]),h,.12);z<7 and mould(m,shapely.LineString([(3.05,z),(4.75,z)]),h,.12)
    for s in(-1,1):
        for z in(2.2,4.6):mould(m,shapely.LineString([(s*3.0,z),(s*4.75,z)]),.10,.07)
        m.lathe(s*2.95,-.02,0,[(.18,0),(.18,.35),(.12,.45),(.12,5.8),(.2,6.05),(.2,6.3)],10,MARB,(.9,.86,.78),cap=False)
    # stalactites and ribs along the sides of the porch, folded vault above
    for s in(-1,1):
        q=M();stalact(q,0,D,7.05,0,4,.42,.26,.17);c,t=0,s;m.join(q,V3([[0,s,0],[-s,0,0],[0,0,1.]]) if 0 else V3([[0.,-s*1.,0],[s*1.,0.,0],[0,0,1.]]) ,(s*2.85,(0 if s>0 else D),0))
    for i in range(9):
        a0,a1=[math.pi*(.12+.76*(i+e)/9) for e in(0,1)]
        P=lambda a,y:V3([2.6*math.cos(a),y,8.1+2.55*math.sin(a)]);v=[P(a0,0),P(a1,0),P(a1,D),P(a0,D)];n=-V3([math.cos((a0+a1)/2),0,math.sin((a0+a1)/2)]);nn=np.cross(v[1]-v[0],v[2]-v[0]);m.add(v,n,[[0,1,2],[0,2,3]] if nn@n>0 else [[0,2,1],[0,3,2]],STONE,RED if i%2 else PAL)
    m.flat(rect(-.38,7.6,.38,8.9),fr_at(T),-.01,WOOD,(1.7,.9,.8),True)
    backside(m,3.4,4.9,T,W)
    # one big lantern under the vault
    m.lathe(0,1.3,8.2,[(.012,0),(.012,2.4)],4,BRNZ,cap=False);m.lathe(0,1.3,7.0,[(.02,0),(.20,.14),(.24,.3)],8,BRNZ,(2.6,2.,1.),smooth=False,cap=False);m.lathe(0,1.3,7.3,[(.22,0),(.26,.35),(.20,.62)],8,GLOW,(1.5,.95,.42),smooth=False,cap=False);m.lathe(0,1.3,7.92,[(.24,0),(.10,.2),(.03,.42)],8,BRNZ,(2.6,2.,1.),smooth=False,cap=False)
    return m,W,T
def hussein(lo):
    m=M();x0,x1,T,H=-6.6,2.7,1.3,7.4;R=rect(x0,-.4,x1,H);A=arch(0,4.2,-.4,5.6,'pointed',14);A2=arch(-4.35,1.9,-.4,3.6,'pointed',10);P=R.difference(A).difference(A2);m.flat(P,FRT,0,ABLQ);m.rim(P,FRT,-T,0,ABLQ);m.flat(P,fr_at(T),0,ABLQ,W3,True)
    if lo:return m,(x0,x1),T
    for y,s in((0,1),):
        voussoirs(m,0,4.2,0,5.2,.55,.06,21,RED,PAL);voussoirs(m,-4.35,1.9,0,3.2,.34,.05,13,RED,PAL)
        m.extr(rect(-3.2,5.98,2.35,6.92),FRT,0,.05,STONE,(.55,.40,.30),back=False);mould(m,shapely.box(-3.2,5.98,2.35,6.92).exterior,.09,.10)
        for q in words('خان الخليلي','aref-ruqaa','arabic',700,.9,6.08,.72,2.9):m.extr(q,FRT,.05,.10,GILT,(1.05,.95,.8),back=False)
        for q in words('KHAN EL-KHALILI','reem-kufi','latin',700,-1.75,6.28,.30,2.3):m.extr(q,FRT,.05,.10,GILT,(1.05,.95,.8),back=False)
    f2=fr_at(T)
    q=M();voussoirs(q,0,4.2,0,5.2,.55,.06,21,RED,PAL);m.join(q,V3([[-1.,0,0],[0,-1.,0],[0,0,1.]]),(0,T,0))
    mould(m,shapely.LineString([(x0,7.2),(x1,7.2)]),.18,.12)
    n=11
    for i in range(n):m.extr(af.translate(MER['fleur'](.72,.85),x0+(i+.5)*(x1-x0)/n,H),FRT,-.30,-.04,STONE,PAL)
    window(m,-4.35,4.5,.9,1.3,FRT);m.box(-4.35,-.18,4.36,1.2,.36,.1,0,WOOD,(1.5,1.2,1.))
    for x in(-2.35,2.4):
        m.box(x,-.22,3.55,.05,.44,.05,0,BRNZ);m.lathe(x,-.42,2.85,[(.02,0),(.12,.1),(.14,.16)],6,BRNZ,(2.4,1.9,1.),smooth=False,cap=False);m.lathe(x,-.42,3.0,[(.12,0),(.15,.2),(.11,.36)],6,GLOW,(1.5,.9,.4),smooth=False,cap=False);m.lathe(x,-.42,3.36,[(.14,0),(.02,.2)],6,BRNZ,(2.4,1.9,1.),smooth=False,cap=False)
    return m,(x0,x1),T
#      builder, centre of the front, direction one walks in
SITE=[(ghuri,(2039.3,-136.1),(-.903,.430)),(badistan,(1991.2,-107.4),(.990,-.137)),(hussein,(2088.3,-154.5),(-1.,.0))]
def place(lo):
    m=M();sol=[];foot=[]
    for fn,c,d in SITE:
        g,W,T=fn(lo);d=V3(d)/np.hypot(*d);R=V3([[d[1],d[0],0],[-d[0],d[1],0],[0,0,1.]]);m.join(g,R,(c[0],c[1],0.));xa,xb=W if isinstance(W,tuple) else (-W/2,W/2);tf=lambda p:af.affine_transform(p,[R[0,0],R[0,1],R[1,0],R[1,1],c[0],c[1]])
        op={'ghuri':[(-2.85,2.85,0,2.5),(-1.7,1.7,2.4,9)],'badistan':[(-1.75,1.75,-1,9)],'hussein':[(-2.1,2.1,-1,9),(-5.3,-3.4,-1,9)]}[fn.__name__];b=Bx(xa,0,xb,T)
        for o in op:b=b.difference(Bx(o[0],o[2]-(.1 if o[2]<=0 else 0),o[1],o[3]))
        H={'ghuri':12.2,'badistan':11.9,'hussein':7.4}[fn.__name__];sol+=[(tf(p),H) for p in get_parts(b)];foot.append((fn.__name__,tf(Bx(xa,0,xb,T)),tf))
    return m,sol,foot
if __name__=='__main__':
    hi_,sol,foot=place(False);lo_,_,_=place(True);c=(2040.,-130.);print('tris',hi_.tris(),lo_.tris())
    if '-t' in sys.argv:pickle.dump(hi_.get(),open('/tmp/gates.pkl','wb'));json.dump([[list(map(float,q)) for q in p.exterior.coords] for p,_ in sol],open('/tmp/gates_xy.json','w'));sys.exit()
    near=pack(hi_,c,0.,mx=5.,R=2.5);far=pack(lo_,c,0.,ao=True,mx=9.,R=6.);json.dump(near,open('site/lm_khan.json','w'),separators=(',',':'));print('near',near['nt'],'far',far['nt'])
    L=json.load(open('site/lm_far.json'))
    for q in L:
        if q['id']=='khan':q.update(r=near['r'],far=far)
    json.dump(L,open('site/lm_far.json','w'),separators=(',',':'))
    rg=lambda q:[int(round(v*10)) for p in list(shapely.geometry.polygon.orient(q,1).exterior.coords)[:-1] for v in p]
    S=json.load(open('khan_solid0.json')) if __import__('os').path.exists('khan_solid0.json') else json.load(open('site/lm_solid.json'))
    old=lambda r:1880<r[1][0][0]/10<2190 and -270<r[1][0][1]/10<60 and r[0]<=20
    n0=len(S);S=[r for r in S if not old(r)];print('old stall blocks gone',n0-len(S));S+=[[round(h*10),[rg(p)]] for p,h in sol];json.dump(S,open('site/lm_solid.json','w'),separators=(',',':'))
    # room for the gates: a forecourt in front of Bab al-Badistan, and the gates' own ground
    B=json.load(open('site/buildings.json'));cut=[f[1].buffer(.06,join_style='mitre') for f in foot];cut.append(Polygon([(1977.,-101.5),(1991.6,-102.7),(1991.9,-112.5),(1985.,-108.6),(1977.,-106.)]));cut.append(foot[0][2](Bx(-2.7,-2.2,2.7,.1)));cut.append(foot[2][2](Bx(-2.3,-1,2.3,4)));out=[];n=0;kill=0
    for r in B:
        q=np.array(r[4][0]).reshape(-1,2)/10
        if not(1960<q[:,0].mean()<2110 and -185<q[:,1].mean()<-80):out.append(r);continue
        p=Polygon(q,[np.array(h).reshape(-1,2)/10 for h in r[4][1:]]).buffer(0);u=shapely.union_all([c_ for c_ in cut if c_.intersects(p)]) if any(c_.intersects(p) for c_ in cut) else None
        if u is None or p.intersection(u).area<.15:out.append(r);continue
        d=sorted(polys(p.difference(u).buffer(-.35,join_style='mitre').buffer(.35,join_style='mitre')),key=lambda s:-s.area);n+=1
        if not d or d[0].area<max(14,.35*p.area):kill+=1;print('gone',round(q[:,0].mean()),round(q[:,1].mean()),round(p.area));continue
        r[4]=[rg(d[0].simplify(.12))]+[[int(round(v*10)) for w in list(h.coords)[:-1] for v in w] for h in d[0].interiors];out.append(r)
    print('buildings trimmed',n,'removed',kill,'of',len(B));open('site/buildings.json','w').write("[\n"+",\n".join(json.dumps(r,ensure_ascii=False,separators=(",",":")) for r in out)+"\n]")
    pickle.dump([(k,[list(map(float,q)) for q in p.exterior.coords]) for k,p,_ in foot],open('/tmp/khan_feet.pkl','wb'))
