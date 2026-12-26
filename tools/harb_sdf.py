# Solid sculpting on a grid: every shape is only worked out inside its own small box, so the grid can be very fine.
import numpy as np,math
from skimage import measure
import fast_simplification as _fs
V=lambda *a:np.array(a,float)
def rot(rx=0,ry=0,rz=0):
    a,b,c=rx,ry,rz;X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1.]]);return Z@Y@X
def crom(P,n=8):
    """smooth curve through points (any number of columns)"""
    P=np.array(P,float);Q=np.r_[P[:1]*2-P[1:2],P,P[-1:]*2-P[-2:-1]];o=[]
    for i in range(1,len(Q)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None];a,b,c,d=Q[i-1:i+3];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
    return np.concatenate([*o,P[-1:]])
class Sd:
    def __init__(s,lo,hi,st):
        s.lo=V(*lo);s.st=st;s.n=[int(math.ceil((b-a)/st))+1 for a,b in zip(lo,hi)];s.ax=[np.float32(a)+np.arange(k,dtype=np.float32)*np.float32(st) for a,k in zip(lo,s.n)];s.d=np.full(s.n,.5,np.float32)
    def win(s,a,b,m=0):
        """the part of the grid between corners a and b, grown by m"""
        k=[slice(max(0,int((x-m-l)/s.st)),max(0,min(n,int((y+m-l)/s.st)+2))) for x,y,l,n in zip(a,b,s.lo,s.n)];return tuple(k),(s.ax[0][k[0]][:,None,None],s.ax[1][k[1]][None,:,None],s.ax[2][k[2]][None,None,:])
    def put(s,k,d,sm=.01):
        a=s.d[k];d=np.broadcast_to(d,a.shape).astype(np.float32)
        if sm<=0:s.d[k]=np.minimum(a,d);return
        h=np.clip(.5+.5*(a-d)/sm,0,1);s.d[k]=a*(1-h)+d*h-sm*h*(1-h)
    def cut(s,k,d,sm=.01):
        a=-s.d[k];d=np.broadcast_to(d,a.shape).astype(np.float32)
        if sm<=0:s.d[k]=-np.minimum(a,d);return
        h=np.clip(.5+.5*(a-d)/sm,0,1);s.d[k]=-(a*(1-h)+d*h-sm*h*(1-h))
    def ell(s,c,r,k=.01,R=None,op='put'):
        c=V(*c);r=V(*r);m=max(r) if R is not None else r;K,(X,Y,Z)=s.win(c-m,c+m,k*1.2+.004);x,y,z=X-c[0],Y-c[1],Z-c[2]
        if R is not None:x,y,z=(R[0,i]*x+R[1,i]*y+R[2,i]*z for i in range(3))
        a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2);b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2);getattr(s,op)(K,a*(a-1)/np.maximum(b,1e-6),k)
    def cap(s,a,b,ra,rb=None,k=.01,op='put',fl=None):
        rb=ra if rb is None else rb;a,b=V(*a),V(*b);m=max(ra,rb);K,(X,Y,Z)=s.win(np.minimum(a,b)-m,np.maximum(a,b)+m,k*1.2+.004);e=b-a;t=np.clip(((X-a[0])*e[0]+(Y-a[1])*e[1]+(Z-a[2])*e[2])/max(e@e,1e-12),0,1);getattr(s,op)(K,np.sqrt((X-a[0]-e[0]*t)**2+(Y-a[1]-e[1]*t)**2+(Z-a[2]-e[2]*t)**2)-(ra+(rb-ra)*t),k)
    def tube(s,P,k=.01,op='put',n=6):
        """smooth rope through (x,y,z,r) points, laid down as one shape"""
        C=crom(P,n) if n>1 else np.array(P,float);m=C[:,3].max();K,(X,Y,Z)=s.win(C[:,:3].min(0)-m,C[:,:3].max(0)+m,k*1.2+.004);d=None
        for p,q in zip(C[:-1],C[1:]):
            e=q[:3]-p[:3];t=np.clip(((X-p[0])*e[0]+(Y-p[1])*e[1]+(Z-p[2])*e[2])/max(e@e,1e-12),0,1);f=np.sqrt((X-p[0]-e[0]*t)**2+(Y-p[1]-e[1]*t)**2+(Z-p[2]-e[2]*t)**2)-(p[3]+(q[3]-p[3])*t);d=f if d is None else np.minimum(d,f)
        getattr(s,op)(K,d,k)
    def box(s,c,h,r=.004,k=.004,R=None,op='put'):
        c=V(*c);h=V(*h);m=np.full(3,np.linalg.norm(h)) if R is not None else h;K,(X,Y,Z)=s.win(c-m,c+m,k*1.2+.004);x,y,z=X-c[0],Y-c[1],Z-c[2]
        if R is not None:x,y,z=(R[0,i]*x+R[1,i]*y+R[2,i]*z for i in range(3))
        a,b,e=abs(x)-h[0]+r,abs(y)-h[1]+r,abs(z)-h[2]+r;getattr(s,op)(K,np.sqrt(np.maximum(a,0)**2+np.maximum(b,0)**2+np.maximum(e,0)**2)+np.minimum(np.maximum(a,np.maximum(b,e)),0)-r,k)
    def loft(s,S,k=.01,op='put',p=2.3,only=False):
        """body of stacked rounded sections: rows z, cx, cy, half width, half depth in front, half depth behind"""
        S=np.array(S,float);z0,z1=S[0,0],S[-1,0];C=crom(S,10);m=S[:,3].max();my=S[:,4:].max();K,(X,Y,Z)=s.win((S[:,1].min()-m,S[:,2].min()-my,z0),(S[:,1].max()+m,S[:,2].max()+my,z1),k*1.2+.02);q=[np.interp(Z,C[:,0],C[:,i]) for i in range(1,6)];x=abs(X-q[0]);y=Y-q[1];ry=np.where(y>0,q[3],q[4]);a=((x/q[2])**p+(abs(y)/ry)**p)**(1/p);g=np.sqrt((x/q[2]**2)**2+(y/ry**2)**2);r=np.sqrt(x*x+y*y);d=np.where(a>.3,(a-1)*np.maximum(r,1e-4)/np.maximum(a,.3)*.92,-.7*np.minimum(q[2],ry));d=np.maximum(d,np.maximum(z0-Z,Z-z1))
        if only:return K,d
        getattr(s,op)(K,d,k);return K,d
    def poly(s,P,y0,y1,front=True):
        """grid part and flat distance of polygon P drawn in the x,z plane"""
        P=np.array(P,float);K,(X,Y,Z)=s.win((P[:,0].min(),y0,P[:,1].min()),(P[:,0].max(),y1,P[:,1].max()),.012);x=X[:,0,:]+0*Z[0];z=Z[0]+0*X[:,0,:];x,z=np.broadcast_arrays(x,z);d=np.full(x.shape,9.);sg=np.ones(x.shape);n=len(P)
        for i in range(n):
            a,b=P[i],P[(i+1)%n];e=b-a;wx,wz=x-a[0],z-a[1];t=np.clip((wx*e[0]+wz*e[1])/(e@e),0,1);d=np.minimum(d,(wx-e[0]*t)**2+(wz-e[1]*t)**2);c1=z>=a[1];c2=z<b[1];c3=e[0]*wz>e[1]*wx;sg=np.where((c1&c2&c3)|(~c1&~c2&~c3),-sg,sg)
        return K,(sg*np.sqrt(d))[:,None,:],(X,Y,Z)
    def patch(s,P,base,t,k=.003,y0=0.,y1=.4,rnd=.004):
        """a thin layer of cloth cut to outline P, lying t above the surface base (a full grid)"""
        K,d,_=s.poly(P,y0,y1);b=base[K]-t;a=np.maximum(d,0)*0;q=np.maximum(d+rnd,0)**2+np.maximum(b+rnd,0)**2;d=np.sqrt(q)+np.minimum(np.maximum(d+rnd,b+rnd),0)-rnd;d=np.maximum(d,-(base[K]+.02));s.put(K,d,k)
    def ys(s,x,z):
        """how far forward the surface reaches at x,z"""
        i,k=int(round((x-s.lo[0])/s.st)),int(round((z-s.lo[2])/s.st));c=s.d[i,:,k];j=np.where(c<0)[0];j=j[-1];return float(s.lo[1]+s.st*(j+c[j]/(c[j]-c[j+1])))
    def mesh(s,target,floor=None,keep=None):
        d=s.d
        if floor is not None:d=np.maximum(d,floor-s.ax[2][None,None,:])
        v,f,_,_=measure.marching_cubes(np.pad(d,1,constant_values=.5),0);v=(v-1)*s.st+s.lo
        if keep is None and len(f)>target or keep and len(f)>target:v,f=_fs.simplify(v.astype(np.float32),f.astype(np.int32),target_reduction=1-target/len(f),agg=3)
        v=np.asarray(v,float);f=np.asarray(f,int);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        if (np.einsum('ij,ij->i',fn,v[f[:,0]])).sum()<0:f=f[:,::-1]
        return v,f
    def nor(s,v):
        """smooth normals straight from the solid, so a light mesh still shades like the fine one"""
        from scipy.ndimage import map_coordinates as mc
        e=.8;q=(v-s.lo)/s.st;g=np.stack([mc(s.d,(q+np.eye(3)[i]*e).T,order=1,mode='nearest')-mc(s.d,(q-np.eye(3)[i]*e).T,order=1,mode='nearest') for i in range(3)],1);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def noise(shape,seed,sg):
    from scipy.ndimage import gaussian_filter as gf
    n=gf(np.random.default_rng(seed).normal(size=shape).astype(np.float32),sg);return n/n.std()
def view(parts,out,cams,size=(520,760),sun=(.5,.8,.9),bg=.82):
    """quick look: rays against the mesh, one lamp, sky and contact shade. cams: (eye, target, field of view in degrees)"""
    from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh;from PIL import Image
    v=np.concatenate([p[0] for p in parts]);n=np.concatenate([p[1] for p in parts]);o=0;F=[];C=[]
    for p in parts:F.append(p[2]+o);o+=len(p[0]);C.append(np.broadcast_to(np.array(p[3],float),(len(p[0]),3)))
    f=np.concatenate(F);c=np.concatenate(C);sc=rs.EmbreeScene();TriangleMesh(sc,v[f].astype(np.float32));W,H=size;ims=[];su=V(*sun);su/=np.linalg.norm(su);rng=np.random.default_rng(1)
    for eye,tg,fv in cams:
        e=V(*eye);w=V(*tg)-e;w/=np.linalg.norm(w);u=np.cross(w,[0,0,1]);u/=np.linalg.norm(u);t=np.cross(u,w);k=math.tan(math.radians(fv/2));x,y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2);D=(w+x[...,None]*k*W/H*u+y[...,None]*k*t).reshape(-1,3);D/=np.linalg.norm(D,axis=1,keepdims=True);E=np.broadcast_to(e,D.shape).astype(np.float32);r=sc.run(E,D.astype(np.float32),output=1);p=r['primID'];hit=p>=0;im=np.full((W*H,3),bg);i=np.where(hit)[0];q=f[p[i]];b,g=r['u'][i][:,None],r['v'][i][:,None];N=n[q[:,0]]*(1-b-g)+n[q[:,1]]*b+n[q[:,2]]*g;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);Pp=e+D[i]*r['tfar'][i][:,None];Cc=c[q[:,0]];sd=np.clip(N@su,0,1);sh=sc.run((Pp+N*.004).astype(np.float32),np.broadcast_to(su,Pp.shape).astype(np.float32),query='DISTANCE');sd*=~((sh>0)&(sh<50));ao=np.zeros(len(i))
        for _ in range(12):
            z=rng.normal(size=(len(i),3));z/=np.linalg.norm(z,axis=1,keepdims=True);z=N+z*.98;z/=np.linalg.norm(z,axis=1,keepdims=True);h=sc.run((Pp+N*.004).astype(np.float32),z.astype(np.float32),query='DISTANCE');ao+=~((h>0)&(h<.6))
        hv=su-D[i];hv/=np.linalg.norm(hv,axis=1,keepdims=True);im[i]=Cc*(ao/12*(.42+.25*N[:,2]))[:,None]+Cc*sd[:,None]*.75+(np.clip((N*hv).sum(1),0,1)**22*.22*(sd>0))[:,None];ims.append((np.clip(im,0,1)**.4545*255).astype(np.uint8).reshape(H,W,3))
    Image.fromarray(np.concatenate(ims,1)).save(out,quality=90)
