# Draws the leaf, frond, flower and bark pictures for site/trees.js from nothing (no photos used), then lets a headless
# page draw every tree model into the far-away cells. Writes site/trees.webp and site/trees_s.webp.
#   python3 build_trees_tex.py draw   -> tree_out/base.png        python3 build_trees_tex.py bake   -> the two webp files
import sys,math,random,numpy as np
from scipy.ndimage import uniform_filter
from PIL import Image,ImageDraw,ImageFilter
SS=2;C=512;W,H=2048,3072
R={'ficA':(0,0,512,512),'ficB':(512,0,512,512),'big':(1024,0,512,512),'dense':(1536,0,512,512),
'fea':(0,512,512,512),'flame':(512,512,512,512),'jac':(1024,512,512,512),'wisp':(1536,512,512,512),
'euc':(0,1024,512,512),'date':(512,1024,512,256),'royal':(512,1280,512,256),'fan':(1024,1024,512,512),'boug':(1536,1024,512,512),
'shrub':(0,1536,512,512),'grass':(512,1536,512,256),'reed':(512,1792,512,256),'root':(1024,1536,512,256),'fruit':(1024,1792,256,256),'bed':(1280,1792,256,256),
'bFic':(1536,1536,256,256),'bRough':(1792,1536,256,256),'bDate':(1536,1792,256,256),'bPale':(1792,1792,128,128),'kerb':(1920,1792,128,128),'soil':(1792,1920,128,128),'cut':(1920,1920,128,128)}
rnd=random.Random(11)
def mixc(a,b,t):return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def rot(px,py,a):c,s=math.cos(a),math.sin(a);return px*c-py*s,px*s+py*c
class Lay:
    """one cell, painted back to front in layers; each new layer throws a soft shadow on what lies below"""
    def __init__(s,w,h):
        s.w,s.h=w*SS,h*SS;s.rgb=np.zeros((s.h,s.w,3),np.float32);s.a=np.zeros((s.h,s.w),np.float32);s.new()
    def new(s):s.im=Image.new('RGBA',(s.w,s.h),(0,0,0,0));s.d=ImageDraw.Draw(s.im)
    def flush(s,sh=.5,r=5,off=(3,5)):
        q=np.asarray(s.im,np.float32);a=q[...,3]/255
        if sh>0:
            b=Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r*SS));b=np.roll(np.asarray(b,np.float32)/255,(off[1]*SS,off[0]*SS),(0,1));s.rgb*=(1-sh*b)[...,None]
        s.rgb=s.rgb*(1-a[...,None])+q[...,:3]*a[...,None];s.a=np.maximum(s.a,a);s.new()
    def out(s):
        im=Image.fromarray(np.dstack([np.clip(s.rgb,0,255),s.a*255]).astype(np.uint8),'RGBA');w,h=s.w//SS,s.h//SS
        # colour averaged only over painted pixels, so edges stay clean
        a=s.a;pm=np.dstack([s.rgb*a[...,None],a[...,None]*255]).reshape(h,SS,w,SS,4).mean((1,3));al=pm[...,3:4]/255;rgb=np.where(al>.004,pm[...,:3]/np.maximum(al,.004),0)
        return np.dstack([rgb,al[...,0]*255])
    def poly(s,p,c,a=255):s.d.polygon([(x*SS,y*SS) for x,y in p],fill=tuple(int(max(0,min(255,v))) for v in c)+(a,))
    def line(s,p,c,w):s.d.line([(x*SS,y*SS) for x,y in p],fill=tuple(int(max(0,min(255,v))) for v in c)+(255,),width=max(1,int(round(w*SS))),joint='curve')
def leaf(L,x,y,a,ln,wd,col,shade=1.,tip=.55,rib=1.25,fold=.22,curl=0.):
    """a leaf from its stalk at x,y: two halves catch the light differently, a pale rib between"""
    n=7;up=[];lo=[];mid=[]
    for i in range(n+1):
        t=i/n;w=wd*.5*math.sin(math.pi*t**tip)**.85 if 0<t<1 else 0;b=curl*ln*t*t;mid.append((t*ln,b));up.append((t*ln,b-w));lo.append((t*ln,b+w))
    f=lambda q:[(x+rot(u,v,a)[0],y+rot(u,v,a)[1]) for u,v in q];j=.88+.24*rnd.random();c=tuple(v*shade*j for v in col);lit=math.sin(a)<0
    L.poly(f(up+mid[::-1]),tuple(v*(1+fold*(1 if math.cos(a)>0 else -1)) for v in c));L.poly(f(lo+mid[::-1]),tuple(v*(1-fold*(1 if math.cos(a)>0 else -1)) for v in c))
    if rib and wd>4:L.line(f(mid),tuple(v*rib+8 for v in c),max(.5,wd*.055))
def tint(cols):
    a=rnd.choice(cols);b=rnd.choice(cols);return mixc(a,b,rnd.random())
hole=.42
def blob(rng,k=.94):
    while 1:
        a=rng.random()*6.283;r=math.sqrt(rng.random())
        lim=.84+.09*math.sin(a*3+1.3)+.08*math.sin(a*5+.4)+.07*math.sin(a*9)
        # open pockets, so sky and branches show through
        g=math.sin(r*math.cos(a)*9+1.1)*math.sin(r*math.sin(a)*8+.6)+.55*math.sin(r*math.cos(a)*19)*math.sin(r*math.sin(a)*17+2)
        if r<lim*k and(g<hole or rng.random()<.10):return a,r
def cluster(cols,ln,wd,twigs,per,tipk,layers=6,wood=(70,55,38),seedc=(0,0),droop=0.,flow=None,size=.50):
    L=Lay(C,C);cx=cy=C/2
    for k in range(layers):
        sh=.42+.58*(k/(layers-1))**.8
        for _ in range(twigs//layers):
            a,r=blob(rnd);r*=1-.25*k/layers;x0,y0=cx+math.cos(a)*r*C*size,cy+math.sin(a)*r*C*size;d=a+(rnd.random()-.5)*1.5;tl=ln*(1.3+1.6*rnd.random());bx,by=x0-math.cos(d)*tl,y0-math.sin(d)*tl
            L.line([(bx,by),(x0,y0)],tuple(v*sh for v in wood),1.4)
            for i in range(per):
                t=(i+.5)/per;px,py=bx+(x0-bx)*t,by+(y0-by)*t;s=1 if i%2 else -1;an=d+s*(1.0-.5*t)+(rnd.random()-.5)*.6+droop*math.cos(d)
                q=ln*(.75+.45*rnd.random());fs=.55+.45*rnd.random();e=(px+math.cos(an)*q,py+math.sin(an)*q)
                if not(5<e[0]<C-5 and 5<e[1]<C-5):continue
                leaf(L,px,py,an,q*(.7+.3*rnd.random()),wd*fs,tint(cols),sh*(.85+.3*rnd.random()),tipk)
            leaf(L,x0,y0,d,min(ln,max(4,min(C-6-x0 if math.cos(d)>0 else x0-6,1e9)/max(.2,abs(math.cos(d))),)),wd*.8,tint(cols),sh*1.12,tipk)
            if flow and k>=layers//2:flow(L,x0,y0,sh)
        L.flush(.42)
    return L.out()
def feather(L,x,y,a,ln,cols,sh,pairs=9,sub=.36,bip=True,wood=(95,110,60)):
    """a twice-divided leaf (flame tree, jacaranda, lebbek)"""
    pts=[];b=(rnd.random()-.5)*.5
    for i in range(pairs+2):
        t=i/(pairs+1);an=a+b*t;pts.append((x+math.cos(an)*ln*t,y+math.sin(an)*ln*t))
    L.line(pts,tuple(v*sh for v in wood),1.1)
    for i in range(1,pairs+2):
        t=i/(pairs+1);pl=ln*sub*math.sin(math.pi*min(1,.18+.78*t))**.7;px,py=pts[i]
        for s in(-1,1):
            an=a+b*t+s*1.15;ex,ey=px+math.cos(an)*pl,py+math.sin(an)*pl
            if not(4<ex<C-4 and 4<ey<C-4):continue
            c=tint(cols);c=tuple(v*sh*(.85+.3*rnd.random()) for v in c)
            if bip:
                m=int(pl/3.6)
                for j in range(1,m+1):
                    u=j/(m+.3);qx,qy=px+(ex-px)*u,py+(ey-py)*u
                    for z in(-1,1):
                        l2=6.2*(1-.45*u);aa=an+z*1.15;L.line([(qx,qy),(qx+math.cos(aa)*l2,qy+math.sin(aa)*l2)],tuple(v*(1.08 if z>0 else .9) for v in c),2.0)
            else:leaf(L,px,py,an,pl,pl*.4,c,1)
def bipin(cols,n,ln,layers=5,flow=None,twig=(120,96,72)):
    L=Lay(C,C)
    for k in range(layers):
        sh=.5+.5*k/(layers-1)
        for _ in range(n//layers):
            a,r=blob(rnd);r=r*.96 if _%5 else r*.4;x,y=C/2+math.cos(a)*r*C*.38,C/2+math.sin(a)*r*C*.38;d=a+(rnd.random()-.5)*1.8
            L.line([(x-math.cos(d)*26,y-math.sin(d)*26),(x,y)],tuple(v*sh for v in twig),2.2)
            for q in range(3):feather(L,x,y,d+(q-1)*.8+(rnd.random()-.5)*.4,ln*(.7+.5*rnd.random()),cols,sh)
            if flow and rnd.random()<flow[1]:flow[0](L,x,y,sh)
        L.flush(.32)
    return L.out()
def flame(L,x,y,sh):
    for _ in range(9):
        X,Y=x+rnd.gauss(0,15),y+rnd.gauss(0,13);c=mixc((214,38,14),(240,86,24),rnd.random())
        for i in range(5):leaf(L,X,Y,i*1.256+rnd.random(),11+4*rnd.random(),8,c,.75+.35*sh,.8,1.1,.12)
def violet(L,x,y,sh):
    for _ in range(13):
        X,Y=x+rnd.gauss(0,18),y+rnd.gauss(0,16);c=mixc((112,92,178),(164,142,214),rnd.random());leaf(L,X,Y,1.57+rnd.gauss(0,.5),13,8,c,.75+.3*sh,.9,1.05,.15)
def bougf(L,x,y,sh):
    for _ in range(7):
        X,Y=x+rnd.gauss(0,15),y+rnd.gauss(0,15);c=mixc((176,14,78),(226,48,122),rnd.random());a=rnd.random()*6.28
        for i in range(3):leaf(L,X,Y,a+i*2.09,13+4*rnd.random(),11,c,.72+.36*sh,.6,1.12,.16)
def hanging(kind):
    """sprays that hang from the top edge: casuarina needles, eucalyptus leaves"""
    L=Lay(C,C);ly=6
    for k in range(ly):
        sh=.5+.5*k/(ly-1)
        for _ in range(26 if kind=='wisp' else 13):
            x=C*(.5+(rnd.random()-.5)*.72);y=C*(.03+.42*rnd.random()**1.3);dx=(x-C/2)/C*.55+(rnd.random()-.5)*.3;ln=C*(.30+.28*rnd.random());env=1-abs(x-C/2)/(C*.5)
            ln*=.55+.6*env;n=10;pts=[]
            for i in range(n+1):
                t=i/n;pts.append((x+dx*ln*(t-.45*t*t),y+ln*t*(.75+.25*t)))
            L.line(pts,tuple(v*sh for v in((112,96,76) if kind=='wisp' else (150,128,96))),1.3)
            for i in range(1,n+1):
                px,py=pts[i]
                if kind=='wisp':
                    for _q in range(7):
                        a=1.57+rnd.gauss(0,.42);l=26+26*rnd.random();e=(px+math.cos(a)*l,py+math.sin(a)*l)
                        if e[1]<C-3 and 3<e[0]<C-3:c=mixc((66,84,48),(116,128,84),rnd.random());L.line([(px,py),e],tuple(v*sh for v in c),1.25)
                else:
                    for s in(-1,1):
                        a=1.57+s*(.05+.75*rnd.random()**1.5)+rnd.gauss(0,.12);l=38+34*rnd.random()
                        if rnd.random()<.42:continue
                        if py+l<C-4 and 4<px+math.cos(a)*l<C-4:leaf(L,px,py,a,l,9+4*rnd.random(),tint([(92,112,74),(120,136,92),(134,142,104),(104,118,86),(150,132,88)]),sh,.6,1.12,.14,curl=.12*s)
        L.flush(.3)
    return L.out()
def frond(cols,up=True,ragged=0.,pl=.40,n=74,wood=(150,146,88),ang=.62,fw=1.):
    """one palm leaf lying from left (stalk) to right (tip)"""
    w,h=512,256;L=Lay(w,h);cy=h/2
    for s in(-1,1):
        for i in range(n):
            t=(i+.5)/n;x=22+t*(w-52);ln=h*pl*(math.sin(math.pi*min(1,.10+t*.86))**.55)*(.86+.2*rnd.random());a=ang+(1-t)*.42+rnd.gauss(0,.07+ragged*.25)
            if rnd.random()<ragged*.35:continue
            if t<.08:ln*=.35
            ex=min(w-3,x+math.cos(a)*ln);ey=cy+s*min(h/2-4,math.sin(a)*ln);c=tint(cols);sh=.8+.35*rnd.random();wd=3.0*fw
            L.poly([(x,cy-1.3*s),(x+(ex-x)*.4-wd*.4,cy+(ey-cy)*.4),(ex,ey),(x+(ex-x)*.4+wd,cy+(ey-cy)*.4-1.2*s)],tuple(v*sh*(1.06 if s<0 else .88) for v in c))
        L.flush(.12,2)
    L.poly([(2,cy-4.5),(w*.6,cy-1.8),(w-30,cy-.6),(w-30,cy+.6),(w*.6,cy+1.8),(2,cy+4.5)],wood);L.flush(.2,2);return L.out()
def fan(cols):
    """washingtonia leaf: stalk from the bottom edge, folded fingers with split drooping ends and pale threads"""
    L=Lay(C,C);cx,cy=C/2,C*.54;n=44
    L.poly([(cx-5,C-2),(cx+5,C-2),(cx+3.5,cy),(cx-3.5,cy)],(150,152,86));L.flush(0)
    for i in range(n):
        t=(i+.5)/n;a=-1.5708+(t-.5)*4.55;ln=C*.47*(.80+.2*math.cos((t-.5)*3.0))*(.93+.1*rnd.random());w=ln*.052;c=tint(cols);sd=1 if t>.5 else -1;pts=[]
        for j in range(9):
            u=j/8;b=max(0,u-.55)**2*1.1*sd;pts.append((cx+math.cos(a+b)*ln*u,cy+math.sin(a+b)*ln*u+max(0,u-.6)**2*ln*.75))
        pts=[(min(C-4,max(4,x)),min(C-4,max(4,y))) for x,y in pts];nx,ny=-math.sin(a),math.cos(a);prof=[.12,.55,.9,1.,1.,.85,.6,.32,.05]
        A=[(p[0]+nx*w*q,p[1]+ny*w*q) for p,q in zip(pts,prof)];B=[(p[0]-nx*w*q,p[1]-ny*w*q) for p,q in zip(pts,prof)]
        L.poly(A+pts[::-1],tuple(v*1.12 for v in c));L.poly(B+pts[::-1],tuple(v*.80 for v in c));L.line(pts[:7],tuple(v*1.25 for v in c),.8)
        if rnd.random()<.45:p=pts[5];L.line([p,(p[0]+rnd.gauss(0,9),min(C-4,p[1]+26))],(196,186,140),.8)
    L.flush(.1,2);return L.out()
def strip(kind):
    w,h=512,256;L=Lay(w,h)
    if kind=='root':
        for k in range(4):
            sh=.5+.5*k/3
            for _ in range(40):
                x=8+rnd.random()*(w-16);ln=h*(.45+.55*rnd.random()**.6);wd=.8+2.2*rnd.random()**2;p=[(x+math.sin(i*.9+x)*2.2+rnd.gauss(0,.8),i/12*ln) for i in range(13)];L.line(p,tuple(v*sh for v in mixc((112,86,58),(168,134,96),rnd.random())),wd)
            L.flush(.25,2)
    else:
        G=[(96,118,46),(124,136,58),(150,146,78),(82,106,40)] if kind=='grass' else [(112,128,62),(140,146,84),(168,156,98),(96,116,56)]
        for k in range(5):
            sh=.5+.5*k/4
            for _ in range(95 if kind=='grass' else 34):
                x=w*(.04+.92*rnd.random());cl=.62+.38*math.sin(x*.045+1)*math.cos(x*.021);ln=h*(.30+.62*rnd.random())*(cl if kind=='grass' else .55+.45*rnd.random());b=rnd.gauss(0,.35);wd=2.6 if kind=='grass' else 5;c=tuple(v*sh for v in tint(G));A=[];B=[]
                for j in range(8):
                    t=j/7;X=x+b*ln*t*t*.9;Y=h-1-ln*(t-.16*abs(b)*t*t*t);q=wd*.5*(1-t)**.6;A.append((min(w-3,max(3,X-q)),Y));B.append((min(w-3,max(3,X+q)),Y))
                L.poly(A+B[::-1],c)
                if kind=='reed' and rnd.random()<.22:
                    X,Y=A[-1]
                    for _q in range(26):L.line([(X,Y),(X+rnd.gauss(0,7),max(3,Y+rnd.random()*34-12))],mixc((176,156,116),(206,190,152),rnd.random()),1.2)
            L.flush(.25,3)
    return L.out()
def fruit():
    L=Lay(256,256)
    for k in range(5):
        for _ in range(12):
            x0=128+rnd.gauss(0,8);b=rnd.gauss(0,.42);ln=150+80*rnd.random();P=[(x0+b*ln*t*.55,4+ln*t) for t in[i/12 for i in range(13)]];L.line(P,(178,132,48),1.8)
            for i in range(4,13):
                for s in(-1,1):
                    X,Y=P[i];c=mixc((150,62,22),(206,128,40),rnd.random());sh=.55+.45*k/4;X+=s*5;L.d.ellipse([(X-4.5)*SS,(Y-6)*SS,(X+4.5)*SS,(Y+6)*SS],fill=tuple(int(v*sh) for v in c)+(255,))
        L.flush(.3,3)
    return L.out()
def bed():
    L=Lay(256,256);FC=[(222,60,40),(236,172,36),(226,92,140),(238,232,222),(150,70,170)]
    for k in range(6):
        sh=.5+.5*k/5
        for _ in range(38):
            a,r=blob(rnd);x,y=128+math.cos(a)*r*118,128+math.sin(a)*r*118
            for i in range(5):leaf(L,x,y,rnd.random()*6.28,17,8,tint([(70,104,40),(96,126,50),(58,88,36)]),sh)
            if k>2 and rnd.random()<.42:
                c=FC[int((a+3)*1.7+r*2)%5]
                for i in range(6):leaf(L,x,y,i*1.05,8.5,6.5,c,.9,.8,1,.06)
                L.d.ellipse([(x-2.2)*SS,(y-2.2)*SS,(x+2.2)*SS,(y+2.2)*SS],fill=(214,164,40,255))
        L.flush(.4,3)
    q=L.out();return q
# ---- barks, tiling up and down (and around where they can)
rs=np.random.RandomState(5)
def tnoise(h,w,sy,sx,o=4):
    """noise that repeats at every edge; sy, sx are the feature counts"""
    r=np.zeros((h,w));amp=1;tot=0
    for k in range(o):
        gy,gx=int(sy*2**k),int(sx*2**k);g=rs.rand(gy,gx);y=np.arange(h)/h*gy;x=np.arange(w)/w*gx;y0=y.astype(int);x0=x.astype(int);fy=y-y0;fx=x-x0;fy=(fy*fy*(3-2*fy))[:,None];fx=fx*fx*(3-2*fx);a=g[y0%gy][:,x0%gx];b=g[y0%gy][:,(x0+1)%gx];c=g[(y0+1)%gy][:,x0%gx];d=g[(y0+1)%gy][:,(x0+1)%gx];r+=amp*((a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy);tot+=amp;amp*=.55
    return r/tot
def tone(h,lo,hi,shade=None):
    c=np.array(lo)[None,None]*(1-h[...,None])+np.array(hi)[None,None]*h[...,None]
    if shade is not None:c=c*shade[...,None]
    return np.dstack([np.clip(c,0,255),np.full(h.shape,255.)])
def relief(h,k):d=np.roll(h,1,0)-np.roll(h,-1,0)+.6*(np.roll(h,1,1)-np.roll(h,-1,1));return np.clip(1+d*k,.5,1.5)
def barks():
    o={};n=256
    v=tnoise(n,n,3,9);f=tnoise(n,n,10,22,3);l=np.clip((tnoise(n,n,5,4,3)-.55)*5,0,1);h=np.clip(.25+.6*v+.35*(f-.5),0,1);o['bFic']=tone(h,(104,92,78),(172,160,142),relief(v*.7+f*.3,2.2)*(1-.18*l))
    x=np.arange(n)/n;r=np.abs(((x[None]*7+.9*(tnoise(n,n,4,3)-.5)*3)%1)-.5)*2;f=tnoise(n,n,14,20,3);h=np.clip(r*.8+.4*(f-.5),0,1);o['bRough']=tone(h,(58,46,34),(142,118,90),relief(h,1.3))
    # date palm: rows of cut leaf bases, each a wide scale with a pale cut edge and dark gap
    h=np.zeros((n,n));e=np.zeros((n,n));Y,X=np.mgrid[0:n,0:n]/n
    for row in(0,1):
        for ix in range(5):
            for oy in(-1,0,1):
                u=((X*5-ix-.5*row+.5)%5)-.5;w=(Y*3-row*.5-oy*1.0);
                for m in range(3):
                    q=w-m;s=np.clip(1-np.abs(u)*2.05,0,1);b=(q>0)&(q<s*.62+.38)&(np.abs(u)<.49);h=np.where(b,np.maximum(h,.35+.55*q),h);e=np.where(b&(q>s*.62+.24),1,e)
    f=tnoise(n,n,24,18,3);h=np.clip(h+.35*(f-.5),0,1);c=tone(h,(52,40,28),(150,124,92),relief(h,.8));c[...,:3]=c[...,:3]*(1-.30*e[...,None])+np.array([176,152,118])*.30*e[...,None];o['bDate']=c[::-1]
    n=128;f=tnoise(n,n,3,4);g=tnoise(n,n,3,16,3);ring=np.exp(-((np.arange(n)/n*3%1-.5)/.05)**2)[:,None];h=np.clip(.45+.5*f+.25*(g-.5),0,1);o['bPale']=tone(h,(108,102,90),(160,153,139),1-.20*ring*(.6+.8*tnoise(n,n,2,5)))
    f=tnoise(n,n,6,6,5);o['kerb']=tone(f,(120,114,104),(182,174,160),relief(f,1.4));f=tnoise(n,n,9,9,5);o['soil']=tone(f,(58,44,30),(128,102,72),relief(f,2.0))
    Y,X=np.mgrid[0:n,0:n]/n-.5;d=np.hypot(X,Y);o['cut']=tone(np.clip(.6+.25*np.sin(d*70)+.3*(tnoise(n,n,6,6)-.5),0,1),(150,116,74),(208,176,126));return o
def draw():
    A=np.zeros((H,W,4),np.float32);F=[(52,78,30),(70,98,38),(88,116,48),(60,84,40)]
    P={'ficA':lambda:cluster(F,27,13,560,9,.62),'ficB':lambda:cluster([(74,104,38),(94,124,48),(112,138,62),(62,88,36)],30,12,480,8,.5,droop=.35),
     'big':lambda:cluster([(84,104,70),(100,118,84),(70,92,56),(118,130,98)],62,33,170,7,.72,layers=6,size=.48),
     'fea':lambda:bipin([(92,122,46),(110,138,58),(78,108,40),(128,146,72)],80,72),'flame':lambda:bipin([(92,122,46),(110,138,58),(78,108,40)],64,66,flow=(flame,.80)),
     'jac':lambda:bipin([(96,122,60),(112,134,76)],38,58,flow=(violet,.92)),'wisp':lambda:hanging('wisp'),'euc':lambda:hanging('euc'),
     'date':lambda:frond([(88,104,66),(106,120,80),(120,130,92),(78,94,58)],n=88,fw=1.55,pl=.43),'royal':lambda:frond([(54,86,34),(72,104,42),(88,116,52),(46,74,32)],pl=.46,n=100,fw=1.3,wood=(120,140,66),ang=.86),
     'fan':lambda:fan([(98,122,50),(118,138,60),(134,150,76),(86,110,46)]),'boug':lambda:cluster([(74,102,42),(94,122,54),(62,88,38)],24,15,300,6,.6,flow=bougf),
     'shrub':lambda:cluster([(80,110,46),(100,130,58),(66,94,40),(116,140,74)],38,15,300,8,.55),'grass':lambda:strip('grass'),'reed':lambda:strip('reed'),'root':lambda:strip('root'),'fruit':fruit,'bed':bed}
    # clipped face: leaves right across the cell, repeating at the edges
    def dense():
        L=Lay(C,C)
        for k in range(8):
            sh=.40+.60*(k/7)**.9
            for _ in range(560):
                x,y=rnd.random()*C,rnd.random()*C;a=rnd.random()*6.28;l=24+10*rnd.random();w=11+5*rnd.random();c=tint(F+[(104,132,58)]);s2=sh*(.85+.3*rnd.random());st=rnd.getstate()
                for ox in(-C,0,C):
                    for oy in(-C,0,C):
                        if -40<x+ox<C+40 and -40<y+oy<C+40:rnd.setstate(st);leaf(L,x+ox,y+oy,a,l,w,c,s2,.62)
            L.flush(.30,4)
        q=L.out();return q
    P['dense']=dense
    for k,f in P.items():
        x,y,w,h=R[k];q=f();A[y:y+h,x:x+w]=q;print(k,'cover %.2f'%(q[...,3]>107).mean(),'mean',[int(v) for v in q[q[...,3]>107][:,:3].mean(0)])
    for k,q in barks().items():x,y,w,h=R[k];A[y:y+h,x:x+w]=q
    A[:2048]=bleed(A[:2048]);Image.fromarray(A.clip(0,255).astype(np.uint8),'RGBA').save('tree_out/base.png');v=Image.new('RGB',(W,2048),(150,165,190));b=Image.fromarray(A[:2048].clip(0,255).astype(np.uint8),'RGBA');v.paste(b,mask=b.split()[3]);v.resize((1400,1400),Image.LANCZOS).save('tree_out/base_view.jpg',quality=88)
def bleed(A,it=5):
    """carry leaf colour out under the clear pixels, so distance never brings in a dark or white rim"""
    a=(A[...,3:4]/255).astype(np.float32);rgb=A[...,:3]*a;w=a.copy();out=A.copy();k=1;done=(a[...,0]>.02);res=np.where(done[...,None],A[...,:3],0)
    for _ in range(it):
        k*=2;im=[uniform_filter(c.astype(np.float32),2*k+1) for c in(rgb[...,0],rgb[...,1],rgb[...,2],w[...,0])];q=np.dstack(im);m=(~done)&(q[...,3]>.003);res[m]=(q[...,:3]/np.maximum(q[...,3:4],1e-6))[m];done|=m
    res[~done]=(84,98,52);out[...,:3]=res;return out
if __name__=='__main__' and sys.argv[1]=='draw':draw()
# ---- second step: let the models draw themselves
PAGE='''<!DOCTYPE html><canvas id=c></canvas><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js"}}</script><script type="module">
import * as T from 'three';import * as X from '/site/trees.js';
const R=new T.WebGLRenderer({canvas:document.getElementById('c'),antialias:false,alpha:true,preserveDrawingBuffer:true,premultipliedAlpha:false});R.setPixelRatio(1);R.outputColorSpace=T.LinearSRGBColorSpace;
const tx=await new T.TextureLoader().loadAsync('/tree_out/base.png');Object.assign(tx,{flipY:false,premultiplyAlpha:false,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,anisotropy:8});
const mk=ph=>{const K=X.kit(ph);return{K,t:X.pack(K)}},A=mk(false),B=mk(true);window.info=[A,B].map(o=>({near:o.K.near.map(m=>m.n),mid:o.K.mid.map(m=>m.n),low:o.K.low.map(m=>m.n),size:o.K.size.map(s=>s.map(v=>+v.toFixed(3)))}));
const S=new T.Scene(),U={uTr:{value:A.t},uLeaf:{value:tx},tRow:{value:0},lit:{value:0},sun:{value:new T.Vector3(.5,.65,.55).normalize()},fl:{value:1}};
const g=new T.BufferGeometry(),n=384;g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*12),3));const ix=[];for(let i=0;i<n;i++)ix.push(...[0,1,2,0,2,3].map(v=>v+i*4));g.setIndex(ix);
const m=new T.ShaderMaterial({glslVersion:T.GLSL3,side:T.DoubleSide,uniforms:U,vertexShader:'precision highp int;uniform highp sampler2D uTr;uniform int tRow;out vec2 u;out vec4 k;out vec3 n,p;void main(){'+X.FETCH+'u=tB.xy;k=vec4(tWd,tW/63.,tDe/7.,0.);n=tN;p=(modelMatrix*vec4(tA.xyz,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}',
 fragmentShader:'precision highp float;uniform sampler2D uLeaf;uniform float lit;uniform vec3 sun;in vec2 u;in vec4 k;in vec3 n,p;out vec4 o;void main(){vec4 t=texture(uLeaf,u);if(k.x<.5&&t.a<.42)discard;vec3 c=t.rgb*k.y;float l=dot(c,vec3(.3,.6,.1));c=mix(c,l*vec3(k.x>.5?1.35:1.30,k.x>.5?1.02:1.06,k.x>.5?.72:.72),k.z);if(lit>.5){vec3 q=normalize(n);float d=max(0.,dot(q,sun)),b=max(0.,.35-dot(q,sun))*.4+.1;c=pow(c,vec3(2.2));c*=vec3(1.,.95,.85)*2.6*d+vec3(1.,1.1,.6)*b*(k.x<.5?1.5:0.)+vec3(.50,.62,.80)*(.55+.45*q.y);c=pow(c/(1.+c*.35),vec3(1./2.2));}o=vec4(c,1.);}'});
const me=new T.Mesh(g,m);me.frustumCulled=false;S.add(me);
window.bake=(i,view)=>{const [r,top]=A.K.size[i],w=X.CW,h=X.CH,s=4;U.uTr.value=A.t;U.tRow.value=i;U.lit.value=0;R.setSize(w*s,h*s,false);R.setClearColor(0,0);const hw=r*1.05,hh=view?(r*.77+top*.35)*1.03:top*.52,e=view?.87:.16,cy=view?top*.5:top*.52-.02;const c=new T.OrthographicCamera(-hw,hw,hh,-hh,-9,9);c.position.set(0,cy+Math.sin(e),Math.cos(e));c.lookAt(0,cy,0);R.render(S,c);return R.domElement.toDataURL()};
// a row of models as the eye sees them
window.show=(ph,row0,list,w,h,wide,o={})=>{const q=ph?B:A;U.uTr.value=q.t;U.lit.value=1;R.setSize(w,h,false);R.setClearColor(o.bg??0xa9bdd6,1);R.autoClear=false;R.clear();const cols=o.cols||list.length,rows=Math.ceil(list.length/cols),cw=w/cols,ch=h/rows;R.setScissorTest(true);list.forEach((i,j)=>{const x=j%cols*cw,y=h-(Math.floor(j/cols)+1)*ch;R.setViewport(x,y,cw,ch);R.setScissor(x,y,cw,ch);U.tRow.value=row0+i;const c=new T.PerspectiveCamera(28,cw/ch,.05,50),D=wide*2.35;c.position.set(D*.25,o.ey??(wide*.5),D);c.lookAt(0,o.ty??(wide*.47),0);me.rotation.y=o.rot||0;R.render(S,c)});R.setScissorTest(false);R.autoClear=true;me.rotation.y=0;return R.domElement.toDataURL()};
window.ok=1;</script>'''
def page():
    import threading,http.server
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
        def do_GET(s):
            if s.path=='/bake.html':
                b=PAGE.encode();s.send_response(200);s.send_header('content-type','text/html');s.send_header('content-length',str(len(b)));s.end_headers();s.wfile.write(b)
            else:super().do_GET()
    h=http.server.ThreadingHTTPServer(('127.0.0.1',8241),Q);threading.Thread(target=h.serve_forever,daemon=True).start()
    p=sync_playwright().start();b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page();g.on('console',lambda m:print('LOG',m.text[:600]));g.on('pageerror',lambda e:print('ERR',e));g.goto('http://127.0.0.1:8241/bake.html');g.wait_for_function('window.ok',timeout=60000);return p,b,g
def dec(u):
    import base64,io
    return Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA')
def bake():
    p,b,g=page();A=np.asarray(Image.open('tree_out/base.png').convert('RGBA'),np.float32).copy();n=g.evaluate('info[0].near.length')
    for i in range(n):
        for v in(0,1):
            q=np.asarray(dec(g.evaluate('([i,v])=>bake(i,v)',[i,v])),np.float32);a=q[...,3]/255;pm=np.dstack([q[...,:3]*a[...,None],a[...,None]*255]).reshape(204,4,256,4,4).mean((1,3));al=pm[...,3:4]/255;rgb=np.where(al>.004,pm[...,:3]/np.maximum(al,.004),0)
            al=np.clip(al*1.25,0,1);c=np.dstack([rgb,al[...,0]*255]);c[[0,-1]]*=[1,1,1,0];c[:,[0,-1]]*=[1,1,1,0];k=i*2+v;x,y=k%8*256,2048+k//8*204;A[y:y+204,x:x+256]=c
    A[2048:]=bleed(A[2048:]);p_=Image.fromarray(A.clip(0,255).astype(np.uint8),'RGBA');b.close();p.stop()
    p_.save('site/trees.webp',quality=86,alpha_quality=90,method=6,exact=True)
    # half size for phones: colour weighted by cover, cover kept as strong as it was
    q=A.reshape(H//2,2,W//2,2,4);w=q[...,3:4]/255;al=w.mean((1,3));rgb=(q[...,:3]*(w+.004)).sum((1,3))/(w+.004).sum((1,3));al=np.clip(al*1.12,0,1);Image.fromarray(np.dstack([rgb,al[...,0]*255]).clip(0,255).astype(np.uint8),'RGBA').save('site/trees_s.webp',quality=84,alpha_quality=88,method=6,exact=True)
    import os;print({f:os.path.getsize(f)//1024 for f in('site/trees.webp','site/trees_s.webp')})
    v=Image.new('RGB',(W,1024),(150,165,190));t=p_.crop((0,2048,W,H));v.paste(t,mask=t.split()[3]);v.save('tree_out/far_view.jpg',quality=88)
def show():
    p,b,g=page();i=g.evaluate('info');print(i[0]);print({k:v for k,v in i[1].items() if k!='size'});n=len(i[0]['near'])
    a=[dec(g.evaluate('([a,b,c,d,e,f,o])=>show(a,b,c,d,e,f,o)',x)) for x in([False,0,list(range(n)),1980,1100,1.62,{'cols':9}],)];a[0].convert('RGB').save('tree_out/near.jpg',quality=90)
    dec(g.evaluate('([a,b,c,d,e,f,o])=>show(a,b,c,d,e,f,o)',[False,n,list(range(n)),1980,1100,1.62,{'cols':9}])).convert('RGB').save('tree_out/mid.jpg',quality=90)
    dec(g.evaluate('([a,b,c,d,e,f,o])=>show(a,b,c,d,e,f,o)',[True,0,list(range(n)),1980,1100,1.62,{'cols':9}])).convert('RGB').save('tree_out/nearp.jpg',quality=90)
    dec(g.evaluate('([a,b,c,d,e,f,o])=>show(a,b,c,d,e,f,o)',[False,2*n,list(range(10)),1800,800,2.4,{'cols':5,'ey':1.5,'ty':.7,'bg':0x8a8070}])).convert('RGB').save('tree_out/low.jpg',quality=90);b.close();p.stop()
if __name__=='__main__' and sys.argv[1]=='bake':bake()
if __name__=='__main__' and sys.argv[1]=='show':show()
