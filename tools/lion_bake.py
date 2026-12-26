# From the voxel lion to the game: thin it out, unwrap it, copy the fine surface into a picture (left: which way each point faces,
# right: hollows / shelter / rubbed spots), add the granite pedestal, and pack. Needs lion_sculpt.py .008 first.
# writes site/lions.json + lions.webp (desktop), site/lions_s.json + lions_s.webp (phones)
import numpy as np,math,gzip,sys,xatlas
from numba import njit
from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt
import fast_simplification as fs
from PIL import Image,ImageDraw,ImageFont
Z=np.load('/tmp/lion_hi.npz');D=np.clip(Z['D'].astype(np.float32),-.2,.2);LO=Z['LO'];ST=float(Z['ST']);TURN=float(Z['TURN']);HV,HF=Z['v'],Z['f'].astype(np.int32)
if (np.cross(HV[HF[:,1]]-HV[HF[:,0]],HV[HF[:,2]]-HV[HF[:,0]])*(HV[HF].mean(1)-HV.mean(0))).sum()<0:HF=HF[:,::-1]
PEDH=2.25;SC=1.05   # height of the granite; the bronze is drawn 5 % up on the sculpture
# only the outer skin: drop closed pockets between the locks
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
_n,_l=connected_components(coo_matrix((np.ones(len(HF)*2),(np.r_[HF[:,0],HF[:,1]],np.r_[HF[:,1],HF[:,2]])),shape=(len(HV),)*2),directed=False);_k=np.argmax(np.bincount(_l));_m=_l==_k;print('pieces',_n,'kept %.3f'%_m.mean());_r=np.cumsum(_m)-1;HF=_r[HF[_m[HF[:,0]]]].astype(np.int32);HV=HV[_m]
def twist(p,sg):
    h=np.clip((p[:,2]-2.05)/.95,0,1);h=h*h*(3-2*h)*TURN*sg;return np.cos(h),np.sin(h)
def unwarp(p):
    c,s=twist(p,-1);q=p.copy();x,y=p[:,0],p[:,1]-.70;q[:,0]=x*c+y*s;q[:,1]=-x*s+y*c+.70;return q
def rot(n,p,sg):c,s=twist(p,sg);m=n.copy();m[:,0]=n[:,0]*c+n[:,1]*s;m[:,1]=-n[:,0]*s+n[:,1]*c;return m
S=lambda F,q:map_coordinates(F,((q-LO)/ST).T,order=1,mode='nearest')
def G(F,q,h):
    g=np.stack([S(F,q+np.eye(3)[i]*h)-S(F,q-np.eye(3)[i]*h) for i in range(3)],1);return g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
print('masks');occ=(D<0).astype(np.float32);B1=gaussian_filter(occ,.020/ST);B2=gaussian_filter(occ[::2,::2,::2],.075/ST/2);B3=gaussian_filter(occ[::4,::4,::4],.24/ST/4);del occ
def Sk(F,q,k):return map_coordinates(F,((q-LO)/ST/k).T,order=1,mode='nearest')
def masks(q,n):
    a=S(B1,q)*2-1;b=Sk(B2,q,2)*2-1;c=Sk(B3,q,4)*2-1                       # >0 in hollows, <0 on ridges
    fl=np.clip(1-q[:,2]/.5,0,1)*.35*np.clip(1-n[:,2],0,1)                  # the plinth below shuts light out too
    ao=np.clip(1.06-np.clip(b,0,1)*.95-np.clip(c+.10,0,1)*.80-np.clip(a,0,1)*.35-fl,0.06,1);return np.clip(.5+a*1.1,0,1),ao
def low(n):
    v,f=fs.simplify(HV.astype(np.float32),HF.astype(np.int32),target_reduction=1-n/len(HF),agg=4);return v.astype(float),f
def vnorm(v,f):
    n=np.zeros_like(v);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for k in range(3):np.add.at(n,f[:,k],fn)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def unwrap(v,f,N):
    A=xatlas.Atlas();n=vnorm(v,f);A.add_mesh(v.astype(np.float32),f.astype(np.uint32),n.astype(np.float32));c=xatlas.ChartOptions();c.max_iterations=4;c.max_cost=7.;c.normal_deviation_weight=1.2;c.normal_seam_weight=1.;p=xatlas.PackOptions();ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1).sum()/2;p.resolution=0;p.texels_per_unit=float(math.sqrt(.70*N*N/ar));p.padding=3;p.bruteForce=True;p.create_image=False
    A.generate(c,p);m,F,uv=A[0];print('charts',A.chart_count,'filled %.2f'%A.utilization,A.width,A.height);return v[m],uv.astype(float),F.astype(np.int64),m
@njit(cache=True)
def raster(uv,f,N,Tt,Tw):
    for t in range(len(f)):
        a,b,c=uv[f[t,0]]*N-.5,uv[f[t,1]]*N-.5,uv[f[t,2]]*N-.5;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-12:continue
        for y in range(max(0,int(min(a[1],b[1],c[1]))),min(N-1,int(max(a[1],b[1],c[1]))+1)+1):
            for x in range(max(0,int(min(a[0],b[0],c[0]))),min(N-1,int(max(a[0],b[0],c[0]))+1)+1):
                w1=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/d;w2=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/d;w0=1-w1-w2
                if min(w0,w1,w2)>-.02 or (min(w0,w1,w2)>-.35 and Tt[y,x]<0 and False):
                    Tt[y,x]=t;Tw[y,x,0]=w0;Tw[y,x,1]=w1;Tw[y,x,2]=w2
def picture(v,uv,f,N,name,q):
    Tt=np.full((N,N),-1,np.int64);Tw=np.zeros((N,N,3));raster(uv,f,N,Tt,Tw);n=vnorm(v,f)
    # seams share a normal
    key=np.round(v*1e5).astype(int);_,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();m=np.zeros((inv.max()+1,3));np.add.at(m,inv,n);n=m[inv];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    yy,xx=np.nonzero(Tt>=0);t=Tt[yy,xx];w=Tw[yy,xx];P=(v[f[t]]*w[:,:,None]).sum(1);M=(n[f[t]]*w[:,:,None]).sum(1);M/=np.linalg.norm(M,axis=1,keepdims=True)+1e-9
    p0=unwarp(P);m0=rot(M,P,-1);best=np.full(len(P),9.);hit=p0.copy();R=np.linspace(-.05,.05,41);pv=S(D,p0+m0*R[0])
    for a,b in zip(R[:-1],R[1:]):
        c=S(D,p0+m0*b);cr=(pv<0)&(c>=0);u=a+(b-a)*np.where(cr,-pv/(c-pv+1e-9),0);k=cr&(abs(u)<best);best[k]=abs(u[k]);hit[k]=p0[k]+m0[k]*u[k,None];pv=c
    print(name,'texels',len(P),'unmatched %.3f'%(best>1).mean(),'mean offset mm %.1f'%(best[best<1].mean()*1000))
    g=G(D,hit,ST*1.1);bad=(g*m0).sum(1)<-.2;g[bad]=m0[bad];nn=rot(g,P,1);cav,ao=masks(hit,g)
    # spots that hands and bronze polish keep bright: paws, forelegs, nose
    x,y,z=hit.T;wr=np.exp(-((np.hypot(np.abs(x)-.26,y-1.02))/.42)**2)*np.clip(1.1-z/.75,0,1)+.6*np.exp(-((np.hypot(np.abs(x)-.27,y-.86))/.26)**2)*np.clip(1-abs(z-.7)/.5,0,1)+.5*np.exp(-((np.hypot(np.abs(x)-.56,y+.40))/.3)**2)*np.clip(1-z/.4,0,1)+.35*np.exp(-(((x/.12)**2+((y-1.72)/.12)**2+((z-3.10)/.1)**2)));wr=np.clip(wr,0,1)
    im=np.zeros((N+N//4,2*N,3),np.float32);im[yy,xx]=np.stack([nn[:,0],nn[:,2],-nn[:,1]],1)*.5+.5;im[yy,xx+N]=np.stack([cav,ao,wr],1)
    have=Tt>=0;ii=distance_transform_edt(~have,return_distances=False,return_indices=True)
    for k in(0,N):im[:N,k:k+N]=im[:N,k:k+N][ii[0],ii[1]]
    im[N:]=words(2*N,N//4)[:,:,None]
    Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8)).save(name,quality=q,method=6)
def words(w,h):
    # what is cut in the granite below each lion (1933), in our own lettering: Aref Ruqaa, OFL
    im=Image.new('L',(w*2,h*2),0);d=ImageDraw.Draw(im);F='fonts/node_modules/@fontsource/aref-ruqaa/files/aref-ruqaa-arabic-%d-normal.woff'
    for t,z,y,k in(('كوبري الخديو إسماعيل',.40,.26,700),('أنشئ في عهد حضرة صاحب الجلالة الملك فؤاد الأول',.205,.60,700),('وافتتحه جلالته يوم الثلاثاء ١٣ صفر سنة ١٣٥٢   ٦ يونيه سنة ١٩٣٣',.165,.85,700)):
        f=ImageFont.truetype(F%k,int(h*2*z));L=d.textlength(t,font=f,direction='rtl');W=h*2*2.42;f=ImageFont.truetype(F%k,int(h*2*z*min(1,W*.97/L)));d.text((W/2,h*2*y),t,fill=255,font=f,anchor='mm',direction='rtl')
    return np.asarray(im.resize((w,h),Image.LANCZOS),np.float32)/255
# ---- parts without a picture carry their own shade. Every corner: place, facing, picture spot, kind, shade. three.js axes: x, up, back
class P:
    def __init__(s):s.v=[];s.n=[];s.u=[];s.k=[];s.a=[];s.f=[];s.c=0
    def add(s,v,n,f,kind,ao=1.,uv=None):
        v=np.asarray(v,float);m=len(v);s.v.append(v);s.n.append(np.broadcast_to(np.asarray(n,float),(m,3)));s.f.append(np.asarray(f,int)+s.c);s.k.append(np.full(m,kind));s.a.append(np.broadcast_to(np.asarray(ao,float),(m,)));s.u.append(np.zeros((m,2)) if uv is None else uv);s.c+=m
    def quad(s,a,b,c,d,kind,ao=(1,1,1,1),uv=None):
        a,b,c,d=[np.array(q,float) for q in(a,b,c,d)];n=np.cross(b-a,d-a);n=n/(np.linalg.norm(n)+1e-12);s.add([a,b,c,d],n,[[0,1,2],[0,2,3]],kind,ao,uv)
    def get(s):return[np.concatenate(q) for q in(s.v,s.n,s.u,s.k,s.a,s.f)]
# pedestal box: the lion's own origin (between its feet, on the bronze plinth) is 0,0,0; the pedestal top is at -.22
TOP=-.22*SC;Y0,Y1=-3.45,2.0;HX=1.45
def ring(x,y0,y1,z):return[(-x,y0,z),(x,y0,z),(x,y1,z),(-x,y1,z)]
def pedestal(p,lo=False):
    g=TOP-PEDH;c1=TOP-.78;b1=c1-.085
    # (half width, back, front, height): cap edge, upper course, bevel, battered lower course, foot below ground
    R=[(HX-.02,Y0+.02,Y1-.02,TOP),(HX,Y0,Y1,TOP-.02),(HX,Y0,Y1,c1),(HX+.105,Y0-.105,Y1+.105,b1),(HX+.150,Y0-.150,Y1+.150,g),(HX+.152,Y0-.152,Y1+.152,g-1.2)]
    AO=[1,1,.80,.97,.62,.3]
    for i in range(len(R)-1):
        a=ring(*R[i]);b=ring(*R[i+1])
        for k in range(4):l=(k+1)%4;p.quad(b[k],b[l],a[l],a[k],1,(AO[i+1],AO[i+1],AO[i],AO[i]))
    p.quad(*ring(*R[0]),1,(1,1,1,1))
    # bronze plinth: upright rim, then a sloping shoulder up to the tread
    Q=[(.80,-2.36,1.62,TOP),(.80,-2.36,1.62,TOP+.085),(.775,-2.33,1.595,TOP+.105),(.70,-2.20,1.50,-.045),(.62,-1.45,1.40,.004)]
    Q=[(a*SC,b*SC,c*SC,d if d<=TOP else TOP+(d+.22)*SC) for a,b,c,d in Q]
    if lo:Q=[Q[0],Q[1],Q[4]]
    for i in range(len(Q)-1):
        def ch(x,y0,y1,z,c=.10):return[(-x+c,y0,z),(x-c,y0,z),(x,y0+c,z),(x,y1-c,z),(x-c,y1,z),(-x+c,y1,z),(-x,y1-c,z),(-x,y0+c,z)]
        a=np.array(ch(*Q[i+1]));b=np.array(ch(*Q[i]))
        for k in range(8):l=(k+1)%8;p.quad(b[k],b[l],a[l],a[k],2,(.62 if i==0 else 1,)*2+(1,1))
    p.add(ch(*Q[-1]),(0,0,1),[[0,i,i+1] for i in range(1,7)],2,.86)
    if lo:return
    # the torn sheet-metal strip that keeps climbers off, along the pedestal edge
    r=np.random.default_rng(4);c=ring(HX-.035,Y0+.035,Y1-.035,TOP)
    for k in range(4):
        a,b=np.array(c[k]),np.array(c[(k+1)%4]);L=np.linalg.norm(b-a);d=(b-a)/L;o=np.array((d[1],-d[0],0));t=0.
        p.quad(a,b,b+(0,0,.045),a+(0,0,.045),3)
        while t<L-.03:
            w=min(r.uniform(.045,.08),L-t);h=r.uniform(.035,.085)*(1 if r.random()>.08 else .4);q=a+d*t+(0,0,.045);e=q+d*w;m=(q+e)/2+(0,0,h)+o*r.uniform(-.01,.022)+d*r.uniform(-.015,.015);p.add([q,e,m],o,[[0,1,2]],3,1);t+=w
def pack(parts,out):
    hd=[];bl=[]
    for v,n,u,k,a,f in parts:
        q=np.stack([v[:,0],v[:,2],-v[:,1]],1);m=np.stack([n[:,0],n[:,2],-n[:,1]],1);_,fi=np.unique(f.ravel(),return_index=True);sq=f.ravel()[np.sort(fi)];nw=np.zeros(len(v),int);nw[sq]=np.arange(len(sq))
        q,m,u,k,a=q[sq],m[sq],u[sq],k[sq],a[sq];f=nw[f];q=np.round(q*4000).astype('<i2');u=np.round(np.clip(u,0,1)*65535).astype('<u2');m=np.round(m*127).astype('i1');e=np.c_[k,np.round(np.clip(a,0,1)*255)].astype('u1')
        dl=lambda x:np.diff(x,axis=0,prepend=np.zeros_like(x[:1]));pl=lambda x:np.ascontiguousarray(x).view('u1').reshape(len(x),-1).T.tobytes()
        i=f.ravel().astype('<u2');hd.append((len(q),len(f)));bl.append(b''.join([pl(dl(q)),pl(dl(u)),pl(dl(m)),pl(dl(e)),pl(dl(i[:,None]))]))
    h=np.array([x for y in hd for x in y],'<u4');b=gzip.compress(np.array([len(hd)],'<u4').tobytes()+h.tobytes()+b''.join(bl),9);open(out,'wb').write(b);print(out,hd,len(b)//1024,'KB')
def far(n):
    from skimage import measure
    F=gaussian_filter(D,1.6)[::3,::3,::3];v,f,_,_=measure.marching_cubes(np.pad(F,1,constant_values=.2),0);v=(v-1)*ST*3+LO;c,s=twist(v,1);x,y=v[:,0].copy(),v[:,1]-.70;v[:,0]=x*c+y*s;v[:,1]=-x*s+y*c+.70
    if (np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*(v[f].mean(1)-v.mean(0))).sum()<0:f=f[:,::-1]
    v,f=fs.simplify(v.astype(np.float32),np.ascontiguousarray(f).astype(np.int32),target_reduction=1-n/len(f),agg=5);v=v.astype(float);print('far tris',len(f));m=vnorm(v,f);q=unwarp(v);h=rot(G(D,q,.03),v,1);_,ao=masks(q,h);ao=np.clip(ao*.92,0,1);return v,m*.5+h*.5,np.zeros((len(v),2)),np.full(len(v),4),ao,f
def join(*a):
    o=0;F=[]
    for q in a:F.append(q[5]+o);o+=len(q[0])
    return[np.concatenate([q[i] for q in a]) for i in range(5)]+[np.concatenate(F)]
if __name__=='__main__':
    L1,L2=P(),P();pedestal(L1);pedestal(L2,True);PD,PL=L1.get(),L2.get();fr=list(far(1500));fr[0]=fr[0]*SC;fr[1][:]=fr[1]/np.linalg.norm(fr[1],axis=1,keepdims=True)
    for n,N,nm,q in((23000,1024,'lions',84),(9000,768,'lions_s',80)):
        v,f=low(n);V,uv,F,src=unwrap(v,f,N);print(nm,'verts',len(v),'->',len(V),'tris',len(F));picture(V,uv,F,N,f'site/{nm}.webp',q);nn=vnorm(v,f)[src]
        pack([join((V*SC,nn,uv,np.zeros(len(V)),np.ones(len(V)),F),PD),join(tuple(fr),PL)],f'site/{nm}.json')
