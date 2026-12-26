# Southern Gezira: the buildings round the Cairo Tower, modelled on their mapped footprints (OpenStreetMap, ODbL) with the kit used for the landmarks.
# python3 gz_models.py [names]  ->  work/gz/<name>.pkl ; build_gezira.py packs them into site/gz_*.json
import os,sys,time
exec(open('./lmkA.py').read());exec(open('./export.py').read())
HERE=os.path.dirname(os.path.abspath(__file__));BLD=json.load(open(HERE+'/site/buildings.json'))
orient_=lambda p:shapely.geometry.polygon.orient(p,1)
LATT,PAINT,CURT,RIB,SEAT=20,21,22,23,24;Q=32           # new surface numbers; +Q = ordinary building, no floodlight at night
# colours: multipliers for the stone kinds, true colours for PAINT
CR=(1.14,1.08,.96);WHT=(1.36,1.5,1.85);BEI=(1.12,1.12,1.12);OCH=(1.18,1.08,.86);WARM=(1.25,1.25,1.25)
def poly_at(x,y,named=None):
    """the mapped building whose middle is nearest to x,y"""
    b=min((r for r in BLD if abs(r[4][0][0]/10-x)<150 and abs(r[4][0][1]/10-y)<150),key=lambda r:(lambda c:math.hypot(c[0]-x,c[1]-y))(Polygon(np.array(r[4][0]).reshape(-1,2)/10).centroid.coords[0]));p=Polygon(np.array(b[4][0]).reshape(-1,2)/10).buffer(0);return max(polys(p),key=lambda q:q.area),b[0]/10
def rot_rect(p):
    r=p.minimum_rotated_rectangle;c=np.array(r.exterior.coords);a,b=c[1]-c[0],c[2]-c[1];la,lb=np.hypot(*a),np.hypot(*b);d=a/la if la>=lb else b/lb;o=np.array(r.centroid.coords[0]);return Fr(o,d),max(la,lb)/2,min(la,lb)/2
HS=lambda *a:(lambda v:v-math.floor(v))(math.sin(sum(x*k for x,k in zip(a,(127.1,311.7,74.7))))*43758.5453)
def gwall(m,a,b,z0,z1,mat,col):
    fr,L=fr_edge(a,b,z0);m.flat(rect(0,0,L,z1-z0),fr,0,mat,col)
def roofkit(m,p,z,seed,n=None,lo=False):
    """tanks, stair head and air conditioners on a flat roof"""
    if lo or p.area<120:return
    q=p.buffer(-2.2)
    if q.is_empty:return
    x0,y0,x1,y1=q.bounds;k=n or min(9,2+int(p.area/260));fr,hl,hw=rot_rect(p)
    for i in range(k):
        for t in range(6):
            x,y=x0+(x1-x0)*HS(i,seed,t),y0+(y1-y0)*HS(i+31,seed,t)
            s=(3.6,2.8,2.5) if i==0 else (1.5,1.0,1.1) if i%3 else (1.9,1.9,1.5)
            if q.buffer(-max(s[:2])/2).contains(shapely.Point(x,y)):m.box(x,y,z,*s,fr.a,(PLAS if i==0 else CONC)+Q,(1.3,1.3,1.3));break
def pav(m,so,p,h,lo=False,col=WHT,mat=PLAS,bay=3.5,fh=None,ww=.52,wh=.52,base=None,style='win',seed=1,trim=None,roof=(.95,.9,.82),lit=False,skip=(),solid=True,fw=False):
    """flat-roofed club, office or villa: windows set back in the wall, a string course and a parapet"""
    qf=0 if lit else Q;p=orient_(Polygon(p.exterior).simplify(.35));n=max(1,round(h/(fh or 3.7)));f=(h-.7)/n;trim=trim or tuple(c*.86 for c in col)
    for i,(a,b) in enumerate(edges(p)):
        fr,L=fr_edge(a,b,0.)
        if lo:
            m.flat(rect(0,0,L,h),fr,0,mat+qf,col)
            if L>5:
                for k in range(n):m.flat(rect(.9,k*f+f*(1-wh)*.62,L-.9,k*f+f*(1-wh)*.62+f*wh*.86),fr,.04,GLASS+qf,(.9,.9,.9))
            continue
        K=[];c=max(1,int((L-.8)/bay));s=L/c
        if L>2.6:
            for k in range(n):
                for j in range(c):
                    x=(j+.5)*s;r=HS(j,k,seed+i)
                    if style=='arc' and k==0:K.append((arch(x,s*.68,.05,f*.84,'seg',5),.55,GLASS+qf,(.9,.9,.9)))
                    elif style=='strip':K.append((rect(x-s*.46,k*f+f*.34,x+s*.46,k*f+f*.80),.16,GLASS+qf,(1,1,1)))
                    elif style=='glass' and k==0:K.append((rect(x-s*.44,.12,x+s*.44,f*.82),.3,CURT+qf,(1,1,1)))
                    elif k==0 and j==c//2 and i%2==0:K.append((rect(x-.75,.05,x+.75,2.45),.35,WOOD+qf,(1.5,1.4,1.3)))
                    else:K.append((rect(x-s*ww/2,k*f+f*.30,x+s*ww/2,k*f+f*(.30+wh)),.17,GLASS+qf,(1,1,1)))
        if fw:  # shallow windows: a pale frame and a pane, without cutting the wall
            m.flat(rect(0,0,L,h),fr,0,mat+qf,col)
            for w_ in K:
                x0,y0,x1,y1=w_[0].bounds
                if w_[2]==GLASS+qf:m.flat(rect(x0-.10,y0-.10,x1+.10,y1+.08),fr,.03,mat+qf,trim)
                m.flat(w_[0],fr,.05,w_[2],w_[3])
        else:m.face(rect(0,0,L,h),fr,mat+qf,col,K)
        if n>1:
            for k in range(1,n):(m.flat(rect(0,k*f-.10,L,k*f+.12),fr,.04,mat+qf,trim) if fw else m.extr(rect(0,k*f-.10,L,k*f+.12),fr,0,.07,mat+qf,trim,back=False))
        m.extr(rect(-.08,h-.34,L+.08,h),fr,0,.12,mat+qf,trim,back=False)
    if lo:m.flat(p,UP,h,CONC+qf,roof);
    else:
        q=p.buffer(-.28,join_style='mitre');m.flat(p.difference(q),UP,h,mat+qf,trim)
        for g in polys(q):
            m.flat(g,UP,h-.62,CONC+qf,roof)
            for a,b in edges(g):fr,L=fr_edge(b,a,h-.62);m.flat(rect(0,0,L,.62),fr,0,mat+qf,col)
        roofkit(m,p,h-.62,seed)
    if solid:so.append((p,h))
def hall(m,so,p,h,lo=False,rise=2.6,wall=(.60,.60,.58),strip=True,roof=(.63,.61,.56),n=None,wmat=RIB):
    """sports hall: ribbed walls, a strip of high windows, a gently curved metal roof"""
    fr,hl,hw=rot_rect(p);n=n or (6 if lo else 12);P=[(-hw+2*hw*i/n,h+rise*(1-(2*i/n-1)**2)) for i in range(n+1)];r=fr.poly(Bx(-hl,-hw,hl,hw));o=lambda u,v,z:np.array([*fr(u,v),z])
    for (a,b) in edges(r):
        f,L=fr_edge(a,b,0.);m.flat(rect(0,0,L,h),f,0,wmat+Q,wall)
        if strip:m.flat(rect(1.2,h-2.3,L-1.2,h-.9),f,.05,GLASS+Q,(1,1,1))
        if not lo:
            for j in range(int(L/6.5)+1):x=min(L-.3,max(.3,j*L/max(1,int(L/6.5))));m.extr(rect(x-.22,0,x+.22,h+.1),f,0,.26,CONC+Q,(1.2,1.2,1.2),back=False)
            c=L/2;m.extr(rect(c-1.8,0,c+1.8,3.),f,0,.06,PAINT+Q,(.16,.20,.24),back=False)
    e=.7
    for (v0,z0),(v1,z1) in zip(P[:-1],P[1:]):
        nn=np.array([*(fr.v*-(z1-z0)),v1-v0]);nn/=np.linalg.norm(nn);m.add([o(-hl-e,v0,z0),o(hl+e,v0,z0),o(hl+e,v1,z1),o(-hl-e,v1,z1)],nn,[[0,1,2],[0,2,3]],RIB+Q,roof)
    g=Polygon([(-hw,h-.01),(hw,h-.01)]+[(v,z) for v,z in P[::-1]])
    for s in(1,-1):
        f=(np.array([*fr(s*hl,0),0.]),np.array([*(fr.v*s),0.]),np.array([0,0,1.]),np.array([*(fr.u*s),0.]));m.flat(g,f,0,wmat+Q,wall);m.extr(Polygon([(v,z) for v,z in P]+[(v,z-.45) for v,z in P[::-1]]),f,0,e,PAINT+Q,roof,back=False)
    so.append((r,h+rise*.5))
def shed(m,so,p,h,lo=False,col=(.74,.72,.66)):
    """open shade roof on posts"""
    fr,hl,hw=rot_rect(p);r=fr.poly(Bx(-hl,-hw,hl,hw));m.prism(r,h-.14,h,PAINT+Q,col,bottom=True)
    if lo:return
    for i in range(max(2,int(hl*2/5)+1)):
        for s in(-1,1):u=-hl+.3+i*(2*hl-.6)/max(1,int(hl*2/5));x,y=fr(u,s*(hw-.3));m.box(x,y,0,.14,.14,h-.12,fr.a,PAINT+Q,(.45,.45,.43))
# ---- lettering traced from an open-licence font
def text(s,h):  # Tajawal, SIL Open Font License
    import cv2
    from PIL import Image,ImageDraw,ImageFont
    ar=any('\u0600'<c<'\u06ff' for c in s);kw=dict(direction='rtl',language='ar') if ar else {};F=ImageFont.truetype(f"./fonts/node_modules/@fontsource/tajawal/files/tajawal-{'arabic' if ar else 'latin'}-800-normal.woff",160);b=F.getbbox(s,**kw);im=Image.new('L',(b[2]-b[0]+20,b[3]-b[1]+20),0);ImageDraw.Draw(im).text((10-b[0],10-b[1]),s,fill=255,font=F,**kw);a=np.array(im);cs,hi=cv2.findContours((a>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);k=h/a.shape[0];g=[]
    for i,c in enumerate(cs):
        if hi[0][i][3]>=0 or len(c)<8:continue
        T=lambda c:[((q[0][0]-a.shape[1]/2)*k,(a.shape[0]-q[0][1])*k) for q in c];hs=[];j=hi[0][i][2]
        while j>=0:
            if len(cs[j])>8:hs.append(T(cs[j]))
            j=hi[0][j][0]
        g.append(Polygon(T(c),hs).buffer(0).simplify(.012*h))
    return shapely.union_all(g)
def dome2(m,x,y,z,r,rise,mat,col,n,k=8,prof=None):
    m.surf(lambda U,T:np.stack([x+r*np.cos(T*math.pi/2*.998)*np.cos(U*2*math.pi),y+r*np.cos(T*math.pi/2*.998)*np.sin(U*2*math.pi),z+rise*np.sin(T*math.pi/2*.998)],-1),n,k,mat,col)
# ================================================================== the tower and its entrance block
TC=WAYG['Cairo Tower'][0].centroid.coords[0]
def tower(lo=False):
    m=M();so=[];x,y=TC;z=0.;Rz=lambda h:np.interp(h,[0,8,30,70,105,122,134,140],[8.4,7.9,6.8,6.0,5.8,6.2,7.3,7.7]);C=(1.12,1.05,.96);H=138.
    m.lathe(x,y,z,[(Rz(0)-1.6,0),(Rz(30)-1.7,30),(Rz(105)-1.7,105),(Rz(134)-1.9,134),(Rz(138)-1.9,H)],14 if lo else 28,CONC,(.62,.58,.54),cap=False)
    n=12 if lo else 16;ns=22 if lo else 64;tw=math.pi*2*(H/(2*math.pi*6.2/n*1.7)/n);w,d=(.80,.4) if lo else (.62,.55)
    for k in range(n):
        for sg in(1,-1):
            hs=np.linspace(0,H,ns+1);a=k/n*2*math.pi+sg*hs/H*tw/2;R=Rz(hs);ca,sa=np.cos(a),np.sin(a);dw=w/2/R;p=lambda off,dr:np.c_[x+(R+dr)*np.cos(a+off),y+(R+dr)*np.sin(a+off),z+hs];A,B_,C_,D=p(-dw,0),p(dw,0),p(dw,-d),p(-dw,-d);i=np.arange(ns);nr=np.c_[ca,sa,0*ca];nt=np.c_[-sa,ca,0*ca]
            for P,Q_,nn in((A,B_,nr),(B_,C_,nt),(D,A,-nt)):N=ns+1;m.add(np.vstack([P,Q_]),np.vstack([nn,nn]),np.concatenate([np.c_[i,i+N,i+N+1],np.c_[i,i+N+1,i+1]]),LATT,C)
    for h in([20,60,100] if lo else np.arange(8.9,132,8.9)):r=float(Rz(h));m.lathe(x,y,z+h,[(r-.6,0),(r-.02,0),(r-.02,.32),(r-.6,.32)],14 if lo else 28,LATT,C,cap=False)
    # two rows of pointed open petals, then the saw-tooth drum
    pet=lambda W,L,t:Polygon([(-W/2,0),(W/2,0),(0,L)]).difference(Polygon([(-W/2+t,t*.7),(W/2-t,t*.7),(0,L-t*3.1)]))
    for row,(z0,r0,ln,tilt) in enumerate(((126.5,Rz(126.5)+.1,10.6,.36),(131.5,Rz(131.5)+.1,10.4,.27))):
        q=16;W=2*math.pi*r0/q*1.02
        for i in range(q):
            a=(i+.5*row)/q*2*math.pi;ca,sa=math.cos(a),math.sin(a);f=(np.array([x+r0*ca,y+r0*sa,z+z0]),np.array([-sa,ca,0]),np.array([ca*math.sin(tilt),sa*math.sin(tilt),math.cos(tilt)]),np.array([ca*math.cos(tilt),sa*math.cos(tilt),-math.sin(tilt)]))
            if lo:m.flat(pet(W,ln,.5),f,0,LATT,(1.25,1.18,1.08));m.flat(pet(W,ln,.5),f,-.05,LATT,(1.,.95,.88),True)
            else:m.extr(pet(W,ln,.42),f,-.34,0,LATT,(1.25,1.18,1.08))
    m.lathe(x,y,z+H,[(6.6,0),(6.9,5.2)],16 if lo else 32,CONC,(.72,.70,.68),cap=False)
    if not lo:
        for i in range(20):
            a=i/20*2*math.pi;ca,sa=math.cos(a),math.sin(a);m.extr(Polygon([(-1.05,0),(1.05,0),(0,4.7)]),(np.array([x+6.75*ca,y+6.75*sa,z+H]),np.array([-sa,ca,0]),np.array([0,0,1.]),np.array([ca,sa,0])),-.1,.28,CONC,(1.5,1.45,1.4),back=False)
    zg=143.4;N=16 if lo else 40
    m.lathe(x,y,z+zg-.4,[(6.6,0),(8.3,.25),(8.3,.75),(6.4,.8)],N,CONC,C,cap=False);m.lathe(x,y,z+zg+.4,[(6.1,0),(6.1,6.4)],N,CURT,cap=False)
    if not lo:
        for i in range(32):a=i/32*2*math.pi;m.lathe(x+8.05*math.cos(a),y+8.05*math.sin(a),z+zg+.3,[(.06,0),(.06,5.9)],4,CONC,(1.4,1.35,1.3),cap=False)
    for h,r in((1.5,8.1),(3.2,8.1),(4.6,8.1),(6.1,8.15)):m.lathe(x,y,z+zg+h,[(r-.14,0),(r,0),(r,.18),(r-.14,.18)],N,CONC,(1.4,1.35,1.3),cap=False)
    m.lathe(x,y,z+zg+6.4,[(8.2,0),(8.3,.5),(6.6,1.),(6.4,3.2),(5.2,4.2),(3.0,5.0),(1.6,5.4),(1.3,7.)],N,CONC,(1.2,1.14,1.05),cap=False)
    m.lathe(x,y,z+zg+13.2,[(1.05,0),(.95,16.5),(.95,22.)],8 if lo else 14,CONC,(1.5,1.46,1.4),cap=False);m.lathe(x,y,z+178.4,[(.9,0),(2.0,.5),(2.0,1.6),(.9,2.1)],8 if lo else 16,PAINT,(.10,.09,.09),cap=False);m.lathe(x,y,z+180.5,[(.35,0),(.2,4.6),(.06,6.5)],6,PAINT,(.75,.73,.70),cap=False)
    # ---- the red granite block at the foot: a frame in a frame round dark blue glass, facing north
    GR=(1.55,1.42,1.28);W,HB=24.,13.8;yb,yf=y-12.,y+12.;f=(np.array([x+W/2,yf,0]),np.array([-1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]));body=Bx(x-W/2,yb,x+W/2,yf)
    face=rect(0,0,W,HB);g1=rect(1.25,0,W-1.25,HB-1.25);g2=rect(3.9,0,W-3.9,HB-3.5);g3=rect(5.,0,W-5.,HB-4.5);pan=rect(6.6,0,W-6.6,HB-4.5);door=rect(8.0,0,W-8.0,4.1)
    if lo:m.flat(face.difference(g1),f,0,GRAN,GR);m.flat(g1.difference(g2),f,-.9,CURT);m.flat(g2.difference(door),f,-.2,GRAN,GR);m.flat(door,f,-.6,CURT);m.rim(g1,f,-.9,0,GRAN,GR,inward=True)
    else:
        m.flat(face.difference(g1),f,0,GRAN,GR);m.rim(g1,f,-1.3,0,GRAN,GR,inward=True);m.flat(g1.difference(g2),f,-1.3,CURT);m.extr(g2.difference(g3),f,-1.3,-.25,GRAN,GR,back=False);m.flat(g3.difference(pan),f,-1.0,CURT);m.face(pan,f,GRAN,GR,[(door,1.6,CURT)],d=-.6)
        for sx in(5.75,W-5.75):m.extr(rect(sx-.18,0,sx+.18,HB-4.5),f,-1.,-.5,GRAN,GR,back=False)
        m.extr(rect(7.4,4.1,W-7.4,4.45),f,-.6,.9,GRAN,GR);m.extr(rect(-.15,HB-.4,W+.15,HB),f,-.1,.2,GRAN,GR,back=False)
        for k in range(1,4):xx=8.+k*(W-16.)/4;m.extr(rect(xx-.06,0,xx+.06,4.1),f,-2.2,-2.05,BRNZ,back=False)
        eagle(m,f,W/2,4.95,5.2,-.6)
    for a,b in edges(body):
        fr,L=fr_edge(a,b,0.)
        if abs(a[1]-yf)<.01 and abs(b[1]-yf)<.01:continue
        ks=[] if lo else [(rect(j*L/5+.9,1.2,(j+1)*L/5-.9,HB-2.2),.5,CURT) for j in range(5)]
        if lo:m.flat(rect(0,0,L,HB),fr,0,GRAN,GR);m.flat(rect(1.2,1.2,L-1.2,HB-2.2),fr,.04,CURT)
        else:m.face(rect(0,0,L,HB),fr,GRAN,GR,ks)
    m.flat(body.difference(shapely.Point(x,y).buffer(7.6)),UP,HB-.05,CONC,(.9,.86,.8))
    for i in range(7):r=.17*(7-i);dd=.42*(i+1);m.prism(Bx(x-W/2+.2,yf,x+W/2-.2,yf+dd),r-.17,r,GRAN,tuple(c*(1.02 if i%2 else .95) for c in GR))
    so.append((Bx(x-W/2,yb,x+W/2,yf+2.9),HB))
    # low curved wings, the round-ended restaurant, ticket gate and kiosks
    for (px,py,h,st) in((-1637,-333,5.4,'glass'),(-1610,-370,5.4,'glass'),(-1586,-316,5.0,'glass'),(-1583,-281,3.6,'arc'),(-1609,-346,7.2,'strip')):
        p,_=poly_at(px,py)
        p=p.difference(shapely.box(x-W/2-.1,yb-.1,x+W/2+.1,yf+.1));
        for q in polys(p):
            if q.area>20:pav(m,so,q,h,lo,col=WHT,bay=4.2,style=st,seed=int(px)%97)
    gy_=-272.;gx=-1609.  # the way in from the street: granite piers and two low booths that carry the name
    for sx in(-1,1):
        m.box(gx+sx*7.2,gy_,0,1.1,1.1,3.9,0,GRAN,GR);m.box(gx+sx*7.2,gy_,3.9,1.4,1.4,.25,0,GRAN,GR);so.append((Bx(gx+sx*7.2-.55,gy_-.55,gx+sx*7.2+.55,gy_+.55),4.2))
        bx=gx-12.4 if sx<0 else gx+19.4;bl=9.2 if sx<0 else 5.6  # the service road runs in between pier and booth on the east
        m.box(bx,gy_,0,bl,3.2,3.2,0,GRAN,GR);m.box(bx,gy_,3.2,bl+.6,3.8,.24,0,PAINT,(.42,.37,.32));so.append((Bx(bx-bl/2,gy_-1.6,bx+bl/2,gy_+1.6),3.4))
        if not lo:
            for k in range(3):m.box(bx+(k-1)*bl*.28,gy_+1.61,.95,bl*.18,.06,1.15,0,CURT)
            fs=(np.array([bx,gy_+1.61,2.3]),np.array([-1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]));m.extr(text('برج القاهرة' if sx>0 else 'CAIRO TOWER',.62 if sx<0 else .7),fs,0,.06,GILT,back=False)
    # the obelisk of the garden across the road
    ox,oy=-1288.5,-212.
    for i,(w,h) in enumerate(((11.,.3),(9.6,.6),(8.2,.9),(3.6,2.1),(2.9,2.5))):m.box(ox,oy,0,w,w,h,0,GRAN,(1.25,1.12,1.02))
    loft(m,ox,oy,ring_pts(4,16,1.02,0),2.5,ring_pts(4,16,.72,0),14.4,GRAN,(1.5,1.25,1.12));loft(m,ox,oy,ring_pts(4,16,.72,0),14.4,ring_pts(4,16,.02,0),15.6,GRAN,(1.6,1.35,1.2));so.append((Bx(ox-4.8,oy-4.8,ox+4.8,oy+4.8),12.))
    return m,so,TC,0.
def eagle(m,f,cx,y0,w,d):
    """the copper eagle over the door: a plain stylised relief"""
    k=w/5.2;S=lambda pts:af.translate(af.scale(Polygon(pts),k,k,origin=(0,0)),cx,y0);cp=(.34,.165,.075)
    for s in(-1,1):
        X=lambda P:S([(s*a,b) for a,b in P]);m.extr(X([(.35,4.4),(1.0,5.1),(1.9,5.35),(2.55,4.9),(2.6,2.2),(2.1,.9),(1.25,1.3),(.75,2.4)]),f,d,d+.22,PAINT,cp,back=False)
        for i in range(6):a=1.02+i*.27;m.extr(X([(a,4.75-abs(i-3)*.05),(a+.2,4.72),(a+.18,1.35+i*.05),(a+.02,1.3+i*.1)]),f,d+.22,d+.34,PAINT,tuple(c*1.12 for c in cp),back=False)
        m.extr(X([(.1,1.7),(.9,1.5),(.75,.75),(.15,.8)]),f,d,d+.3,PAINT,cp,back=False)
    m.extr(S([(-.85,4.5),(.85,4.5),(.8,2.7),(0,1.5),(-.8,2.7)]),f,d,d+.42,PAINT,cp,back=False);m.extr(S([(-.62,4.25),(.62,4.25),(.58,2.8),(0,1.95),(-.58,2.8)]),f,d+.42,d+.5,PAINT,tuple(c*1.25 for c in cp),back=False)
    m.extr(S([(-.42,4.4),(.42,4.4),(.40,5.4),(.30,5.95),(-.1,6.1),(-.62,5.75),(-.40,5.55),(-.36,5.2)]),f,d,d+.5,PAINT,cp,back=False)
    m.extr(S([(-1.75,.95),(1.75,.95),(1.55,.1),(-1.55,.1)]),f,d,d+.36,PAINT,cp,back=False);m.extr(af.translate(text('برج القاهرة',.62*k),cx,y0+.22*k),f,d+.36,d+.42,GILT,back=False)
# ================================================================== the Opera House and the buildings of its park
exec(open(HERE+'/gz_opera.py').read())
REG=dict(tower=(tower,dict(mx=6.,fmx=14.)),opera=(opera,dict(mx=7.,fmx=16.)),arts=(arts,dict(mx=8.,fmx=20.)),artsw=(artsw,dict(mx=14.,fmx=22.)),zagh=(zagh,dict(mx=6.,fmx=20.)),shawqi=(shawqi,dict(mx=6.,fmx=20.)))
exec(open(HERE+'/gz_models2.py').read()) if os.path.exists(HERE+'/work/plan.pkl') else print('no plan file: club models skipped')
if __name__=='__main__':
    for k in sys.argv[1:] or REG:
        t=time.time();fn,op=REG[k];m,so,c,z=fn(False);lo=fn(True)[0];ph=None
        if 'LITE' in globals() and k in('opera','arts','artsw','zagh','shawqi'):LITE[0]=True;ph=pack(fn(False)[0],c,z,mx=26.);LITE[0]=False;print(k,'phone',ph['nt'])
        r=dict(id='gz_'+k,phone=ph,near=pack(m,c,z,mx=op['mx']),far=pack(lo,c,z,mx=op['fmx'],R=9.));pickle.dump((r,so),open(f'{HERE}/work/gz/{k}.pkl','wb'));print(k,'near',r['near']['nt'],len(r['near']['d'])//1000,'kB far',r['far']['nt'],len(r['far']['d'])//1000,'kB solids',len(so),f'{time.time()-t:.0f}s',flush=True)
