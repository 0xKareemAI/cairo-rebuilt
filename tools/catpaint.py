# Coats, painted point by point over the resting body so they run on across every seam. All patterns are drawn by rule; no photograph is used.
import numpy as np,pickle
from PIL import Image
from scipy.ndimage import distance_transform_edt as EDT
from catshape import *
W_='./work/catwork/'
def h3(i,j,k,s=0):
    n=(i*374761393+j*668265263+k*2147483647+s*1274126177)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;n=((n^(n>>16))*2246822519)&0xffffffff;return((n^(n>>15))&0xffff)/65535.
def vn(p,s=0):
    p=p+1000.;i=np.floor(p).astype(np.int64);f=p-i;f=f*f*(3-2*f);r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):r=r+h3(i[:,0]+a,i[:,1]+b,i[:,2]+c,s)*np.where(a,f[:,0],1-f[:,0])*np.where(b,f[:,1],1-f[:,1])*np.where(c,f[:,2],1-f[:,2])
    return r
def fb(p,s=0,o=3):return sum(vn(p*2**k,s+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mix=lambda a,b,t:a*(1-t[:,None])+b*t[:,None]
C=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def raster(uv,f,N):
    # for every pixel of the sheet: which triangle, and where in it
    I=np.full((N,N),-1);Bc=np.zeros((N,N,3))
    for t,(a,b,c) in enumerate(f):
        p=uv[[a,b,c]]*N-.5;lo=np.maximum(np.floor(p.min(0)-.6).astype(int),0);hi=np.minimum(np.ceil(p.max(0)+.6).astype(int),N-1);X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1));d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
        if abs(d)<1e-9:continue
        u=((p[1,1]-p[2,1])*(X-p[2,0])+(p[2,0]-p[1,0])*(Y-p[2,1]))/d;v=((p[2,1]-p[0,1])*(X-p[2,0])+(p[0,0]-p[2,0])*(Y-p[2,1]))/d;w=1-u-v;m=(u>-.02)&(v>-.02)&(w>-.02);I[Y[m],X[m]]=t;Bc[Y[m],X[m]]=np.stack([u,v,w],-1)[m]
    return I,Bc
class Pts:
    # everything the painter wants to know about a point of the coat
    def __init__(s,P,N,Ng):
        s.P=P;s.N=N;x,y,z=P.T;s.x,s.y,s.z=x,y,z;s.ax=np.abs(x);A=np.c_[s.ax,y,z]
        T=np.array(TAIL);best=np.full(len(P),9.);s.tl=np.zeros(len(P));acc=0
        fl=np.zeros_like(P)
        for i in range(len(T)-1):
            d=T[i+1]-T[i];l=np.linalg.norm(d);t=np.clip((P-T[i])@d/l/l,0,1);r=np.linalg.norm(P-T[i]-t[:,None]*d,axis=1);m=r<best;best[m]=r[m];s.tl[m]=(acc+t*l)[m];fl[m]=d/l;acc+=l
        s.tlen=acc;s.tail=ss(.021,.0165,best)*ss(-.196,-.206,z)
        q=(P-HO)@rx(np.radians(3));s.q=q;s.head=ss(.196,.212,z+.35*(y-.27))*ss(.232,.242,y+.4*(z-.2))
        e=(A-EB)@ER;s.et=e[:,1]/EH;s.ear=ss(.02,.10,s.et)*(np.abs(e[:,0])<.024)*(np.abs(e[:,2])<.022);NA=np.c_[N[:,0]*np.sign(x+1e-9),N[:,1:]];NG=np.c_[Ng[:,0]*np.sign(x+1e-9),Ng[:,1:]];s.inner=s.ear*ss(.0,.25,NG@ER[:,2])*ss(.12,.24,s.et);s.ex=e[:,0]
        s.fore=ss(.155,.135,y)*(z>.0);s.hind=ss(.150,.125,y)*(z<0)*(1-s.tail);s.leg=np.maximum(s.fore,s.hind)
        g=(A-EYE)@GAZE;s.er=np.linalg.norm(g,axis=1)/EYR;s.eg=g;s.ea=np.arctan2(g[:,0],g[:,2]);s.eb=np.arctan2(g[:,1],np.hypot(g[:,0],g[:,2]))
        t=np.tile([0,-.12,-1.],(len(P),1));t=mix(t,np.tile([0,-1,-.1],(len(P),1)),s.leg);t=mix(t,fl,s.tail);hd=np.c_[np.sign(x)*.55,.25+0*x,-1+0*x];t=mix(t,hd,s.head);t=mix(t,np.c_[0*x,0*x+1,0*x],s.ear);t-=N*(t*N).sum(1)[:,None];t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;b=np.cross(N,t);s.t=t
        w=(fb(P*160,9,2)-.5)[:,None];u=(P*b).sum(1)+.0011*w[:,0];l=(P*t).sum(1)
        # hair: long thin streaks lying along the coat, in three sizes
        s.hair=.40*vn(np.c_[u/.0009,l/.0085,(P*N).sum(1)/.004],31)+.36*vn(np.c_[u/.0019,l/.014,(P*N).sum(1)/.006],32)+.24*vn(np.c_[u/.0042,l/.024,(P*N).sum(1)/.01],33);s.hair=np.clip(.5+(s.hair-.5)*1.7,0,1)
        s.n1=fb(P*22,1);s.n2=fb(P*60,2);s.n3=fb(P*9,3);s.belly=ss(-.15,-.75,N[:,1])*ss(.215,.165,y)*(1-s.leg)*(1-s.tail)
        s.under=np.clip(s.belly+ss(.05,-.55,N[:,1])*ss(.19,.15,y)*.5*(1-s.tail)+s.leg*ss(-.2,-.8,NA[:,0])*.8,0,1)*(1-s.head)
def spots(q,rad):
    # one blot per cell, shifted a little by chance
    i=np.floor(q).astype(np.int64);d=np.full(len(q),9.)
    for a in(-1,0,1):
        for b in(-1,0,1):
            c=i.copy();c[:,0]+=a;c[:,1]+=b;ox=.5+.8*(h3(c[:,0]+900,c[:,1]+900,c[:,2]+900,5)-.5);oy=.5+.8*(h3(c[:,0]+900,c[:,1]+900,c[:,2]+900,6)-.5);d=np.minimum(d,np.hypot((c[:,0]+ox-q[:,0])*1.15,(c[:,1]+oy-q[:,1])*.85))
    rad=rad*(.72+.5*vn(q*.9+31.,44));return ss(rad+.09,rad-.09,d)
def stripes(p,spot=0.):
    # mackerel tabby: narrow bars down the flanks, line along the back, ringed legs and tail, an M on the brow
    x,y,z=p.x,p.y,p.z;w=(p.n1-.5)*.036+(p.n2-.5)*.016;f=(z+w+.25*np.maximum(0,.262-y)*np.sin(z*9))/.0195;fr=np.abs((f%1)-.5)*2;cut=fb(np.c_[z*40,y*70,x*30],5,2)
    bar=ss(.58,.90,fr+.42*(p.n2-.5)+.10*(p.hair-.5))*ss(.38,.56,cut+.17*ss(.17,.25,y));dots=spots(np.c_[(z+.012*(p.n2-.5))/.0205,(y+.010*(p.n1-.5))/.0175,np.sign(x)*3.+0*x],.33+.10*p.n2)*ss(.10,.22,p.n2+.3)
    bar*=.62+.38*ss(.3,.7,p.n3+.3*(cut-.5));b=bar*(1-spot)+dots*spot;b*=ss(.150,.180,y+.03*p.n1)*(1-p.head)*(1-p.leg)*(1-.75*ss(.10,.17,z))
    ln=ss(.0095,.0045,p.ax+.004*(p.n2-.5))*ss(.215,.25,y)*(p.N[:,1]>0)*(1-p.head)*ss(.15,.09,z)
    lb=ss(.45,.85,np.abs(((y+.006*np.sin(z*60)+w*.35)/.0215)%1-.5)*2)*ss(.045,.075,y)*np.maximum(p.leg,ss(.19,.15,y)*(p.ax>.022))*ss(.9,.1,-np.sign(x)*p.N[:,0])
    tr=ss(.35,.75,np.abs((p.tl/.031)%1-.5)*2+.25*(p.n2-.5));tr=np.maximum(tr,ss(p.tlen-.045,p.tlen-.030,p.tl))
    h=p.q;hx=np.abs(h[:,0]);up=ss(.004,.014,h[:,1])*ss(.058,.050,h[:,2]);m=ss(.55,.85,np.abs(((hx-.0025*np.sin(h[:,2]*170))/.0088+.5)%1-.5)*2)*up*(hx<.022)
    ck=(p.ea>.55)*ss(.0032,.0014,np.abs(p.eg[:,1]-.0022+.12*(p.eg[:,0]-.008)));ck2=(p.eg[:,0]>.006)*(h[:,2]<.050)*ss(.0032,.0015,np.abs(p.eg[:,1]+.0125+.10*(p.eg[:,0]-.008)))
    hd=np.maximum(np.maximum(m,ck*(h[:,2]>.005)),ck2*(h[:,2]>.005))*(1-p.ear);nk=ss(.60,.9,np.abs(((z+.5*y)/.024)%1-.5)*2)*ss(.12,.16,z)*(1-p.head)*(y>.17)*.55
    return np.clip(np.maximum.reduce([b,ln*.9,lb*.92*(1-p.tail),nk])*(1-p.tail)+tr*p.tail,0,1)*(1-p.head)+hd*p.head
def tabby(p,base,dark,pale,spot=0.,k=1.):
    st=stripes(p,spot)*k;tick=1.02+.50*(p.hair-.5)+.12*(p.n3-.5);c=mix(np.tile(base,(len(p.x),1))*tick[:,None],np.tile(pale,(len(p.x),1))*(1.04+.26*(p.hair-.5))[:,None],np.clip(p.under*.85,0,1))
    c=c*(1-.14*ss(.24,.28,p.y)*(1-p.head))[:,None]
    # light rings round the eyes, pale muzzle and chin
    h=p.q;lt=np.clip(ss(2.1,1.25,p.er)*.75*(p.eb*1.<.9)+ss(.052,.062,h[:,2])*ss(.004,-.006,h[:,1])+ss(-.012,-.018,h[:,1])*(h[:,2]>.02)*.8,0,1)*p.head*(1-p.ear);c=mix(c,np.tile(pale,(len(p.x),1))*(1.08+.16*(p.hair-.5))[:,None],lt*.85)
    d=np.tile(dark,(len(p.x),1))*(.75+.55*p.hair)[:,None];return mix(c,d,np.clip(st*(.42+.72*p.hair),0,1)*(1-lt*.7))
def white(p):return np.tile(C('d2cabb'),(len(p.x),1))*(1.0+.16*(p.hair-.5)+.05*(p.n3-.5))[:,None]
def black(p):return np.tile(C('171412'),(len(p.x),1))*(.55+.80*p.hair)[:,None]+(.018*ss(.5,.8,p.n1))[:,None]*np.array([1.2,.7,.4])
def edge(v,p,w=.030):return ss(-w,w,v+.05*(p.hair-.5)+.06*(p.n2-.5))
def coat(k,p):
    n=len(p.x);z,y,x=p.z,p.y,p.x;h=p.q;nose=C('b0665c');rim=C('1b1512');inn=C('a5786b');lid=1.
    BT=(C('8d785d'),C('231b15'),C('c3ab8a'));GT=(C('c98a4c'),C('97531f'),C('e6cba4'))
    bib=.5*ss(.09,.17,z)*ss(.26,.21,y)+ss(.215,.155,y)*.55-.30+.75*(p.n3-.5)+.30*(p.n1-.5);paws=ss(.055,.035,y+.02*(p.n1-.5)+.012*np.sign(x)*np.sign(z))
    blaze=ss(.0075,.0035,np.abs(h[:,0]+.0015)+.25*np.maximum(0,h[:,1]-.004))*p.head*(h[:,2]>.02);muz=ss(.050,.060,h[:,2]-.5*np.maximum(h[:,1]-.0,0))*p.head
    if k==0:c=tabby(p,*BT);nose=C('9c5a4c')
    elif k==1:
        c=tabby(p,*BT);w=np.maximum.reduce([edge(bib+.18*(p.n1-.5),p),paws*1.,muz*ss(.012,.004,h[:,1]),edge(p.belly-.5,p)*1.,ss(.004,-.004,h[:,1]+.4*(h[:,2]-.055))*p.head*(h[:,2]>.02)]);c=mix(c,white(p),np.clip(w,0,1)*(1-p.tail))
    elif k==2:c=tabby(p,*GT,0.,.62);rim=C('6d3a2a');nose=C('c37a68')
    elif k==3:c=tabby(p,C('a08b6c'),C('2a211a'),C('cdb898'),1.);nose=C('8a4b40')
    elif k==4:c=black(p);nose=C('231c1a');inn=C('5a4640');rim=C('0d0b0a')
    elif k==5:
        w=np.maximum.reduce([edge(bib+.28*(p.n3-.5),p),paws,edge(p.belly-.35,p),blaze,muz*ss(.006,.0,h[:,1]),ss(.004,-.004,h[:,1]+.4*(h[:,2]-.055))*p.head*(h[:,2]>.02),ss(p.tlen-.03,p.tlen-.02,p.tl)*p.tail]);c=mix(black(p),white(p),np.clip(w,0,1)*(1-p.tail*(p.tl<p.tlen-.035)))
    elif k==6:
        # tortoiseshell and white: large patches, white below
        f1=fb(p.P*13+7.3,71,2);f2=fb(p.P*19+2.1,72,2);c=mix(tabby(p,*GT,0.,.5),mix(black(p),tabby(p,C('75624c'),C('1c1612'),C('a08a6c')),np.full(n,.45)),edge(f1-.50,p,.035));w=np.maximum.reduce([edge(bib+.9*(f2-.47),p),paws,edge(p.belly-.3,p),blaze,muz*ss(.004,-.002,h[:,1]),edge(.42-f2-.35*p.tail,p,.03)*(1-p.head)]);c=mix(c,white(p),np.clip(w,0,1)*(1-p.tail*.8));nose=C('b86c62')
    else:
        # white with ginger cap and tail
        cap=ss(.004,.010,h[:,1]-.0002/np.maximum(.004,np.abs(h[:,0]))*0+.0)*p.head*ss(.062,.050,h[:,2])*(1-ss(.0055,.0025,np.abs(h[:,0])+.10*np.maximum(0,.02-h[:,1])));sp=edge(fb(p.P*11+3.3,81,2)-.66,p,.03)*(y>.19)*(1-p.head);c=mix(white(p),tabby(p,*GT,0.,1.),np.clip(np.maximum.reduce([cap,p.tail,sp,p.ear]),0,1));rim=C('8a5a4a');nose=C('cf8a7c')
    # bare skin and dark lines
    c=mix(c,np.tile(inn,(n,1))*(.55+.30*p.hair+.30*np.clip(p.et,0,1))[:,None],p.inner*.90);fuzz=p.inner*ss(.45,.7,p.hair)*ss(.60,.1,p.et)*ss(-.016,-.004,-p.ex*0-np.abs(p.ex+.004));c=mix(c,np.tile(C('d8cdbd') if k!=4 else C('6d625a'),(n,1)),fuzz*.65)
    b=p.eb;hole=ss(1.24,1.06,p.er)*(p.eg[:,2]>0);c=mix(c,np.tile(rim,(n,1)),np.clip(hole*1.1,0,1)*p.head);tear=ss(.0030,.0012,np.hypot(p.eg[:,0]+.0090,p.eg[:,1]+.0040))*p.head;c=mix(c,np.tile(rim,(n,1)),tear*.8)
    ns_=ss(.0062,.0048,np.hypot(np.hypot(h[:,0]*1.02,(h[:,1]+.0008)*1.35),(h[:,2]-.0752)*1.0))*p.head;ns_=np.maximum(ns_,ss(.0046,.0036,np.hypot(h[:,0],(h[:,1]+.0010)*1.25))*(h[:,2]>.0705)*p.head);c=mix(c,np.tile(nose,(n,1))*(.92+.12*p.n2)[:,None],ns_)
    nst=ss(.0015,.0009,np.hypot((np.abs(h[:,0])-.0027)*.8,h[:,1]+.0016))*(h[:,2]>.068)*p.head;mo=ss(.0011,.0004,np.abs(h[:,1]+.0128+.16*np.abs(h[:,0])))*ss(.046,.054,h[:,2])*(np.abs(h[:,0])<.0150)*p.head;ph=ss(.0008,.0003,np.abs(h[:,0]))*ss(-.0125,-.010,h[:,1])*ss(-.002,-.0045,h[:,1])*(h[:,2]>.064)*p.head
    c=mix(c,np.tile(C('1a100e'),(n,1)),np.clip(np.maximum.reduce([nst*.95,mo*.75,ph*.6]),0,1))
    wd=np.abs(((h[:,2]-.058)/.0034)%1-.5)*2;wr=np.abs(((h[:,1]+.0040)/.0030)%1-.5)*2;pad=ss(.45,.15,np.hypot(wd,wr))*(np.hypot((np.abs(h[:,0])-.0125)*0,h[:,1]+.0085)<.0050)*(h[:,2]>.054)*(h[:,2]<.070)*(np.abs(h[:,0])>.006)*p.head;c=c*(1-.38*pad)[:,None]
    # grooves between toes, shade in folds, street dust on feet, flanks and back
    toe=ss(.024,.012,y);c=c*(1-.62*toe*ss(.42,.90,p.ao))[:,None];c=c*(1-.34*np.clip(p.ao-.12,0,1)*(1-toe))[:,None]
    du=np.clip(.10+.34*ss(.075,.0,y)*(.5+p.n2)+.16*ss(.45,.75,p.n1)+.05*(p.hair-.5),0,.55)*(1-.8*p.head)*(1-ns_);lum=c@np.array([.3,.59,.11]);c=mix(c,np.tile(C('9c8a72'),(n,1))*(.62+.55*lum)[:,None],du*.75)
    return np.clip(c,0,1)
def occl(P,N):
    a=0
    for d,w in((.004,.35),(.009,.35),(.018,.30)):
        Q=P+N*d;Q[:,0]=np.abs(Q[:,0]);a=a+w*np.clip(1-body(Q)/d,0,1)
    return a
def sheet(r,N,coats):
    I,Bc=raster(r['uv'],r['f'],N);m=I>=0;t=r['f'][I[m]];b=Bc[m][...,None];P=(r['v'][t]*b).sum(1);Nn=(r['n'][t]*b).sum(1);Nn/=np.linalg.norm(Nn,axis=1)[:,None]
    tv=r['v'][t];Ng=np.cross(tv[:,1]-tv[:,0],tv[:,2]-tv[:,0]);Ng/=np.linalg.norm(Ng,axis=1)[:,None]+1e-15;p=Pts(P,Nn,Ng);p.ao=np.concatenate([occl(a,b_) for a,b_ in zip(np.array_split(P,20),np.array_split(Nn,20))]);D=EDT(~m,return_distances=False,return_indices=True);out=[]
    for k in coats:
        im=np.zeros((N,N,3));im[m]=coat(k,p);out.append(im[D[0],D[1]])
    return out
def atlas(R,q=80,cell=512,out='site/cats.webp'):
    # 4 x 2 large sheets for close cats, a strip of small ones below for far cats
    fc=cell//4;A=np.zeros((cell*2+fc,cell*4,3));a=sheet(R['near'],cell,range(8));b=sheet(R['far'],fc,range(8))
    for k in range(8):A[(k//4)*cell:(k//4+1)*cell,(k%4)*cell:(k%4+1)*cell]=a[k];A[cell*2:,k*fc:(k+1)*fc]=b[k]
    im=Image.fromarray((A*255+.5).astype(np.uint8));im.save(W_+'atlas.png');im.save(out,quality=q,method=6);return A,im.size
if __name__=='__main__':
    R=pickle.load(open(W_+'mesh.pkl','rb'));A,s=atlas(R);import os;print(s,os.path.getsize('site/cats.webp'))
