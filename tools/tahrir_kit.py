# small modelling kit for the square: every vertex carries material, tint, wall pattern (with bay/floor position) and the light of the lamp below it
import numpy as np,math,shapely,json,gzip,base64
from shapely import Polygon,affinity as af
from shapely.geometry.polygon import orient
_k={};exec(open('./kit.py').read(),_k);KM,UP,fr_edge,ec=_k['M'],_k['UP'],_k['fr_edge'],_k['ec']
W3=(1.,1.,1.)
polys=lambda g:[p for p in shapely.get_parts(g) if p.geom_type=='Polygon' and p.area>1e-3]
PLAIN,WALL,BLOCK,CASC,GLASS,RAIL,GLOW,GRAN,SAND,METAL,WOOD,LEAF,WHITE,WATER,TEAL,SHOP,SLAB,MURAL,TEXT,CLOTH=range(20)
class G:
    def __init__(s):s.V=[];s.N=[];s.F=[];s.A=[];s.n=0
    def add(s,v,n,f,mat,col=W3,pat=0,uv=None,wash=0.,wh=0.,ao=1.):
        v=np.asarray(v,float).reshape(-1,3);k=len(v);n=np.broadcast_to(np.asarray(n,float),v.shape);A=np.zeros((k,10));A[:,0]=mat;A[:,1:4]=col;A[:,4]=pat;A[:,5:7]=0 if uv is None else uv;A[:,7]=wash;A[:,8]=wh;A[:,9]=ao
        s.V.append(v);s.N.append(n);s.F.append(np.asarray(f,int).reshape(-1,3)+s.n);s.A.append(A);s.n+=k
    def get(s):return np.concatenate(s.V),np.concatenate(s.N),np.concatenate(s.F),np.concatenate(s.A)
    def tris(s):return sum(len(f) for f in s.F)
    def join(s,o,R=None,t=(0,0,0),k=1.):
        v,n,f,a=o.get()
        if R is not None:v=v@R.T;n=n@R.T
        s.V.append(v*k+np.array(t));s.N.append(n);s.F.append(f+s.n);s.A.append(a);s.n+=len(v)
    def kit(s,m,mat,col=W3,R=None,t=(0,0,0),k=1.,wash=0.,z0=0.):
        """take a mesh made with the landmark kit, as one material"""
        v,n,f,a=m.get()
        if R is not None:v=v@R.T;n=n@R.T
        v=v*k+np.array(t);A=np.zeros((len(v),10));A[:,0]=mat;A[:,1:4]=a[:,1:4]*np.array(col);A[:,7]=wash;A[:,8]=np.clip(v[:,2]-z0,0,60);A[:,9]=1
        s.V.append(v);s.N.append(n);s.F.append(f+s.n);s.A.append(A);s.n+=len(v)
    # upright quad from plan point a to b (outside on the right), z0..z1
    def wall(s,a,b,z0,z1,mat,col=W3,pat=0,uv=None,wash=0.,lamp=None,ao=(1.,1.)):
        a=np.array(a,float);b=np.array(b,float);d=b-a;l=np.hypot(*d)
        if l<1e-4 or z1-z0<1e-4:return
        n=(d[1]/l,-d[0]/l,0);u0,u1,v0,v1=uv or (0,l,z0,z1);L=z0 if lamp is None else lamp
        k=s.n;s.add([[*a,z0],[*b,z0],[*b,z1],[*a,z1]],n,[[0,1,2],[0,2,3]],mat,col,pat,[[u0,v0],[u1,v0],[u1,v1],[u0,v1]],wash);A=s.A[-1];A[:,8]=[max(0,z0-L)]*2+[max(0,z1-L)]*2;A[:,9]=[ao[0]]*2+[ao[1]]*2
    def flat(s,p,z,mat,col=W3,down=False,ao=1.):
        for q in polys(p):
            q=orient(q,1);rs=[np.array(r.coords)[:-1,:2] for r in [q.exterior,*q.interiors]];v=np.concatenate(rs);t=ec.triangulate_float64(v,np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1,3).astype(int)
            a=v[t[:,1]]-v[t[:,0]];b=v[t[:,2]]-v[t[:,0]];k=a[:,0]*b[:,1]-a[:,1]*b[:,0]<0;t[k]=t[k][:,::-1]
            s.add(np.c_[v,np.full(len(v),z)],(0,0,-1 if down else 1),t[:,::-1] if down else t,mat,col,uv=v%64,ao=ao)
    def prism(s,p,z0,z1,mat,col=W3,top=True,bottom=False,tmat=None,wash=0.,lamp=None,ao=(1.,1.)):
        for q in polys(p):
            q=orient(q,1)
            for r in [q.exterior,*q.interiors]:
                c=np.array(r.coords)[:,:2];[s.wall(a,b,z0,z1,mat,col,wash=wash,lamp=lamp,ao=ao) for a,b in zip(c[:-1],c[1:])]
        if top:s.flat(p,z1,mat if tmat is None else tmat,col)
        if bottom:s.flat(p,z0,mat,col,True,ao=.6)
    def box(s,x,y,z,lx,ly,h,a=0.,mat=PLAIN,col=W3,top=True,bottom=False,tmat=None,**k):
        c,q=math.cos(a),math.sin(a);p=Polygon([(x+c*u-q*v,y+q*u+c*v) for u,v in((-lx/2,-ly/2),(lx/2,-ly/2),(lx/2,ly/2),(-lx/2,ly/2))]);s.prism(p,z,z+h,mat,col,top,bottom,tmat,**k)
    def lathe(s,x,y,z,prof,n,mat,col=W3,smooth=True,wash=0.,lamp=None):
        m=KM();m.lathe(x,y,z,prof,n,0,W3,smooth=smooth);v,nn,f,a=m.get();s.add(v,nn,f,mat,col,wash=wash);s.A[-1][:,8]=np.clip(v[:,2]-(z if lamp is None else lamp),0,60)
RECT=lambda x0,y0,x1,y1:shapely.box(x0,y0,x1,y1)
def pack(m,o,R=0.):
    v,n,f,a=m.get();ok=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>1e-6;f=f[ok]
    p=v-np.array([*o,0]);p=np.c_[p[:,0],p[:,2],-p[:,1]];sc=float(abs(p).max()/32000);P=np.round(p/sc).astype(np.int64);NN=np.round(np.c_[n[:,0],n[:,2],-n[:,1]]*127).astype(np.int64)
    A=np.c_[a[:,0],a[:,4],np.clip(np.round(a[:,1:4]*100),0,255),np.round(np.clip(a[:,9],0,1)*255),np.clip(np.round(a[:,7]*100),0,255),np.clip(np.round(a[:,8]*4),0,255)].astype(np.int64);U=np.clip(np.round(a[:,5:7]*64),-32767,32767).astype(np.int64)
    K=np.c_[P,NN,A,U];u,inv=np.unique(K,axis=0,return_inverse=True);ff=inv.ravel()[f];od=ff.ravel();_,fi=np.unique(od,return_index=True);seq=od[np.sort(fi)];new=-np.ones(len(u),int);new[seq]=np.arange(len(seq));u=u[seq];ff=new[ff]
    dl=lambda x:np.diff(x,axis=0,prepend=np.zeros_like(x[:1]));pl=lambda x:np.ascontiguousarray(x).view(np.uint8).reshape(-1,x.dtype.itemsize).T.tobytes()
    b=b''.join(pl(dl(u[:,k]).astype('<i2')) for k in(0,1,2,14,15))+b''.join((dl(u[:,k])&255).astype(np.uint8).tobytes() for k in range(3,14))+pl(dl(ff.ravel()).astype('<i4'))
    return dict(nv=len(u),nt=len(ff),s=sc,r=round(float(np.linalg.norm(p,axis=1).max()),1),o=[round(o[0],2),round(o[1],2)],d=base64.b64encode(gzip.compress(b,9)).decode())
