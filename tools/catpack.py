# Packs meshes, bone weights, folded shapes and baked movement into site/cats.json (binary data under a .json name).
import numpy as np,pickle,json,struct
from catshape import *;import catrig as G
W_='./work/catwork/';PS=80000.
def octn(n):
    n=n/np.maximum(np.abs(n).sum(1),1e-9)[:,None];x,y=n[:,0].copy(),n[:,1].copy();m=n[:,2]<0;x2=(1-np.abs(y))*np.where(x>=0,1,-1);y2=(1-np.abs(x))*np.where(y>=0,1,-1);x=np.where(m,x2,x);y=np.where(m,y2,y);return(np.round((x*.5+.5)*255).astype(np.uint32)*256+np.round((y*.5+.5)*255).astype(np.uint32)).astype(np.uint16)
def whiskers():
    # fine curved hairs from the lip pads and over the eyes; each a thin tapering strip
    V=[];Nn=[];U=[];F=[];rs=np.random.RandomState(4);Rh=rx(np.radians(3))
    for s in(1,-1):
        L=[(.0135,-.0050-.0032*r,.0660-.0036*c,.047+.012*rs.rand()-.004*c,8-13*r+rs.rand()*6,28+13*c) for r in range(3) for c in range(3)]+[(.0135,.0165,.0520,.026,48,50),(.0150,.0160,.0490,.022,40,65)]
        for x,y,z,l,el,back in L:
            e=np.radians(el);b=np.radians(back);d=np.array([np.cos(e)*np.cos(b),np.sin(e),-np.cos(e)*np.sin(b)]);k=len(V);n=5
            for i in range(n):
                t=i/(n-1);p=np.array([x-.002,y,z])+d*l*t+np.array([0,-.010,-.006])*t*t*(l/.05);w=.00034*(1-t*.8)
                for g in(-1,1):q=p+np.array([0,w*g,0]);q=(q@Rh.T)*[s,1,1]+HO;V.append(q);Nn.append([s*.5,.8,.2]);U.append([-1.,t])
            for i in range(n-1):a=k+i*2;F+=[(a,a+1,a+3),(a,a+3,a+2)] if s>0 else [(a,a+3,a+1),(a,a+2,a+3)]
    return np.array(V),np.array(Nn,float),np.array(U),np.array(F)
def lodpack(r,near):
    n=len(r['v']);T=[r[k] for k in('sit','loaf','lie','bow')];v=[r['v']];nn=[r['n']];uv=[r['uv']];f=[r['f']];M=[r['m']];H=np.zeros(len(NAME));H[IX['head']]=1;off=n
    ev,eu,ef=sph(EYE,EYR-.0002,18 if near else 8,7 if near else 3,GAZE)
    for s in(1,-1):
        e=ev*[s,1,1];v.append(e);nn.append((e-EYE*[s,1,1])/EYR);uv.append(np.c_[3+eu[:,0]*.9,eu[:,1]*.9]);f.append((ef if s>0 else ef[:,::-1])+off);M.append(np.tile(H,(len(e),1)));off+=len(e)
    if near:a,b,c,d=whiskers();v.append(a);nn.append(b/np.linalg.norm(b,axis=1)[:,None]);uv.append(c);f.append(d+off);M.append(np.tile(H,(len(a),1)));off+=len(a)
    v=np.concatenate(v);nn=np.concatenate(nn);uv=np.concatenate(uv);f=np.concatenate(f);cr=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);b=np.einsum('ij,ij->i',cr,nn[f].mean(1))<0;b[:len(r['f'])]=False;f[b]=f[b][:,::-1];M=np.concatenate(M);i=np.argsort(-M,1,kind='stable')[:,:4];w=np.take_along_axis(M,i,1);w/=w.sum(1,keepdims=True);q=np.round(w*1000).astype(int);q[:,0]+=1000-q.sum(1);sk=(i*1024+q).astype(np.uint16)
    fo=np.zeros(len(v));fo[:n]=np.clip(r['foao'],0,1)*127
    b=np.round(v*PS).astype(np.int16).tobytes()+np.c_[np.round(nn*127),np.round(fo)].astype(np.int8).tobytes()+np.round(uv*8192).astype(np.int16).tobytes()+sk.tobytes()
    for d,nr in T:
        bad=~np.isfinite(nr).all(1);nr=np.where(bad[:,None],nn[:n],nr);d=np.nan_to_num(d)
        z=len(v)-n;D=np.r_[d,np.zeros((z,3))];Nr=np.r_[nr,nn[n:]];b+=np.c_[np.round(D*PS).astype(np.int16).view(np.uint16),octn(Nr)].tobytes()
    if len(b)%4:b+=b'\0'*(4-len(b)%4)
    ix=f.astype(np.uint16).tobytes();ix+=b'\0'*(-len(ix)%4);print('near' if near else 'far','verts',len(v),'tris',len(f));return b+ix,len(v),len(f)*3
def main():
    R=pickle.load(open(W_+'mesh.pkl','rb'));C=G.bake();blob=b'';L=[]
    for k in('near','far'):b,nv,ni=lodpack(R[k],k=='near');L.append([len(blob),nv,ni]);blob+=b
    cl=[]
    for n,F,fps,lp,Q,T in C:
        d=np.round(Q.reshape(F,-1)*32767).astype(np.int16);t=np.round(T.reshape(F,-1)*PS).astype(np.int16);b=np.c_[d,t].tobytes();b+=b'\0'*(-len(b)%4);cl.append([n,F,fps,lp,len(blob)]);blob+=b
    # the lid takes the colour of the fur just above the eye
    r=R['near'];p=EYE*1+GAZE@np.array([.001,.0115,.004]);j=((r['v']-p)**2).sum(1).argmin();r2=R['far'];j2=((r2['v']-p)**2).sum(1).argmin()
    H=dict(names=NAME,par=PAR.tolist(),rest=np.round(REST,5).ravel().tolist(),lods=L,clips=cl,scale=PS,lid=np.round(np.r_[r['uv'][j],r2['uv'][j2]],4).tolist());h=json.dumps(H,separators=(',',':')).encode();h+=b' '*(-(len(h))%4);import os,gzip,base64;raw=struct.pack('<I',len(h))+h+blob;open('site/cats.json','w').write(json.dumps({'b64':base64.b64encode(gzip.compress(raw,9)).decode()}));print('cats.json',os.path.getsize('site/cats.json'),'open',len(raw))
main()
