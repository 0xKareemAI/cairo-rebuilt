# Builds site/people.json and site/people.webp / people_s.webp from the Microsoft Rocketbox avatars (MIT).
# Needs _w/avatars.pkl and _w/anims.pkl (made in _w by crowd_load.py and crowd_anims.py from a clone of microsoft/Microsoft-Rocketbox).
from PIL import Image
import bpy,cv2,pickle,json,struct,base64,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W_='./work/c_people/_w/';BN,AV=pickle.load(open(W_+'avatars.pkl','rb'));AN=pickle.load(open(W_+'anims.pkl','rb'))
F,M,B,C='Female_Adult_','Male_Adult_','Business_Male_','Child_01'
# name: body, head, face texture, scarf donor, options
K=[('tunic',F+'06',F+'06',F+'06','A'),('khimar',F+'10',F+'10',F+'10',''),('jacketh',F+'05',F+'06',F+'05','B'),('cardih',F+'14',F+'06',F+'14','A'),('longcardi',F+'09',F+'06',F+'09','B'),
 ('jeansw',F+'07',F+'07',F+'07','c'),('skirt',F+'15',F+'15',F+'15','c'),('bob',F+'05',F+'05',F+'05','c'),('abaya',M+'21',F+'06',F+'01','Ar'),
 ('sweater',M+'02',M+'02',M+'02',''),('blazer',M+'03',M+'03',M+'03',''),('vest',M+'05',M+'05',M+'05',''),('shirt',M+'08',M+'08',M+'08',''),('track',M+'10',M+'07',M+'07',''),('short',M+'11',M+'11',M+'11',''),
 ('denim',M+'12',M+'12',M+'12',''),('khaki',M+'14',M+'14',M+'14',''),('suit',M+'17',M+'17',M+'17',''),('hoodie',M+'20',M+'20',M+'20',''),('white',B+'06',B+'06',B+'06',''),('office',B+'07',B+'07',B+'07',''),('plaid','Delivery_Male_01','Delivery_Male_01','Delivery_Male_01',''),
 ('gal1',M+'21',M+'15',M+'15','r'),('gal2',M+'21',B+'07',B+'07','r'),('gal3',M+'21',M+'05',M+'05','r'),
 ('girl','Female_Child_01','Female_Child_01','Female_Child_01',''),('girlh','Female_Child_02','Female_Child_02','Female_Child_02',''),('boy','Male_Child_01','Male_Child_01','Male_Child_01',''),('boy2','Male_Child_02','Male_Child_02','Male_Child_02','')]
ROBE={M+'19',M+'21',F+'10'}
NEAR,FAR=3000,600;SHORT={M+'11',M+'08',M+'20','Male_Child_02'}
ix={b:i for i,b in enumerate(BN)};PAR=[-1,0,1,2,3,4]+[3,6,7,8,9,9,11]+[3,13,14,15,16,16,18]+[0,20,21,22]+[0,24,25,26]
grp=np.zeros(len(BN),int)  # 0 trunk and upper arm, 1 legs, 2 feet, 3 hands
for b in BN:
    if 'Thigh' in b or 'Calf' in b:grp[ix[b]]=1
    if 'Foot' in b or 'Toe' in b:grp[ix[b]]=2
    if 'Hand' in b or 'Finger' in b:grp[ix[b]]=3
def islands(T,UV):
    par=np.arange(len(T));
    def f(i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    seen={}
    for t in range(len(T)):
        for c in range(3):
            k=(int(T[t,c]),round(float(UV[t,c,0]),4),round(float(UV[t,c,1]),4));o=seen.get(k)
            if o is None:seen[k]=t
            else:
                a,b=f(t),f(o)
                if a!=b:par[a]=b
    return np.array([f(i) for i in range(len(T))])
IM={}
def tex(a,m):
    p=AV[a]['tex'][m]
    if p not in IM:
        i=Image.open(p);i=np.asarray(i.resize((1024,1024),Image.BOX));IM[p]=np.ascontiguousarray(np.dstack([i[...,2::-1],i[...,3:]]))
    return IM[p]
lab=lambda im:cv2.cvtColor(im[...,:3].astype(np.float32)/255,cv2.COLOR_BGR2Lab)
def sam(im,uv):
    x=(uv[:,0]%1.00001*1023).astype(int);y=((1-uv[:,1]%1.00001)*1023).astype(int);return im[np.clip(y,0,1023),np.clip(x,0,1023)]
REG={}
def regions(a):
    """per triangle of an avatar: 0 plain (shoes, hands), 1 top, 2 trousers, 3 scarf, 4 head, 5 hair cards"""
    if a in REG:return REG[a]
    A=AV[a];R=np.zeros(len(A['T']),int);isl=islands(A['T'],A['UV']);e=A['V'][A['T']];ar=np.linalg.norm(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]),axis=1);tw=A['W'][A['T']].mean(1)
    for mi,m in enumerate(A['mats']):
        s=A['M']==mi
        if m=='opacity':R[s]=5;continue
        if m in('keffiyeh','helmet'):R[s]=9;continue
        L=lab(tex(a,m))
        for i in np.unique(isl[s]):
            q=isl==i;gw=np.array([(tw[q][:,grp==g].sum(1)*ar[q]).sum() for g in range(4)]);col=np.median(sam(L,A['UV'][q].mean(1)),0)
            if m=='body':R[q]={0:1,1:2,2:0,3:0}[int(gw.argmax())]
            else:
                R[q]=4
                if a in(F+'06','Female_Child_02'):
                    skin=col[1]>7 and col[2]>9 and col[0]>45 if a==F+'06' else not(col[1]>18 and col[2]<16)
                    cen=A['V'][A['T'][q]].reshape(-1,3).mean(0)
                    if not skin and ar[q].sum()>4e-4:R[q]=3
        if m=='body' and a in ROBE:R[s&(R==2)]=1
        if m=='body' and a in(F+'06','Female_Child_02'):  # the long dress reaches the thighs but is one garment
            for i in np.unique(isl[s&(R==2)]):
                if A['V'][A['T'][isl==i]][...,2].min()>.17:R[isl==i]=1
    c=A['UV'].mean(1);mouth=(R==4)&(c[:,0]<.345)&(c[:,1]<.41)&~((c[:,0]>.195)&(c[:,1]<.16));R[mouth]=8  # inside of the mouth is never seen
    if a==F+'06':  # inside of her mouth, her eyes, and the loose tail of cloth behind the shoulder that looked torn off
        for i in np.unique(isl[np.isin(R,(3,8))]):
            q=isl==i;p=A['V'][A['T'][q]].reshape(-1,3);lo,hi=p.min(0),p.max(0)
            if hi[2]<1.60 and lo[2]>1.52 and np.abs(p[:,0]).max()<.04:R[q]=8
            elif lo[2]>1.58 and hi[2]<1.65 and hi[0]-lo[0]<.05:R[q]=4
            elif lo[0]>.12 and hi[2]<1.40 and lo[1]>.10:R[q]=8
    REG[a]=R;return R
def move(a,V,W,to,sc=1.):
    A=AV[a];D=AV[to];o=np.zeros_like(V)
    for b in range(len(BN)):
        w=W[:,b:b+1]
        if w.max()<=0:continue
        o+=w*(((V-A['J'][b])@(D['R'][b]@A['R'][b].T).T)*sc+D['J'][b])
    return o
SK={0:F+'05',1:M+'08'}
def nrm(V,T):
    n=np.zeros_like(V);f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
    for c in range(3):np.add.at(n,T[:,c],f)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def close_back(a):
    """the thobe is open at the nape, where its head cloth used to hang: sew in a back yoke and a collar"""
    A=AV[a];s=A['M']==A['mats'].index('body');V=A['V'].astype(float);u,inv=np.unique(np.round(V,5),axis=0,return_inverse=True);inv=inv.reshape(-1);T=inv[A['T'][s]];e={}
    for t in T:
        for x,y in((0,1),(1,2),(2,0)):k=tuple(sorted((int(t[x]),int(t[y]))));e[k]=e.get(k,0)+1
    nb={}
    for (p,q),c in e.items():
        if c==1:nb.setdefault(p,[]).append(q);nb.setdefault(q,[]).append(p)
    st=min(nb,key=lambda i:u[i][1]);loop=[st];pv=None
    while True:
        n=[q for q in nb[loop[-1]] if q!=pv and q not in loop[1:]]
        if not n or n[0]==st:break
        pv=loop[-1];loop.append(n[0])
    P=u[loop];nk=A['J'][ix['Neck']];
    back=[i for i in range(len(loop)) if P[i][2]<1.50 and P[i][1]>nk[1]-.03 or P[i][1]>nk[1]+.02];i0,i1=min(back),max(back);fr=lambda i:P[i][2]<1.572 and np.hypot(P[i][0],P[i][1]-nk[1])>.062
    while i0>1 and fr(i0-1) and P[i0-1][2]>P[i0][2]-.002:i0-=1
    while i1<len(loop)-2 and fr(i1+1) and P[i1+1][2]>P[i1][2]-.002:i1+=1
    seq=list(range(max(0,i0-1),min(len(loop),i1+2)));B_=P[seq]
    pass
    A0,A1=B_[0],B_[-1];c=np.array([0,nk[1]-.005,0]);a0=np.arctan2(A0[0],A0[1]-c[1]);a1=np.arctan2(A1[0],A1[1]-c[1]);r0=np.hypot(A0[0],A0[1]-c[1]);r1=np.hypot(A1[0],A1[1]-c[1]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B_[:,:2],axis=0),axis=1))];d/=d[-1];n=len(seq);R_=5;grid=[];wt=[]
    for j in range(n):
        an=a0+(a1-a0)*d[j];r=(r0+(r1-r0)*d[j]);col=np.array([np.sin(an)*r,c[1]+np.cos(an)*r,A0[2]+(A1[2]-A0[2])*d[j]-.012*np.sin(d[j]*np.pi)]);w0=A['W'][np.nonzero(inv==loop[seq[j]])[0][0]];wc=np.zeros(len(BN));wc[ix['Neck']]=.45;wc[ix['Spine2']]=.55
        for q in range(R_+1):
            t=q/R_;p=B_[j]*(1-t)+col*t;o=np.array([p[0],p[1]-c[1],0]);o/=np.linalg.norm(o)+1e-9;p=p+(o*.010+np.array([0,0,.008]))*np.sin(t*np.pi)*np.sin(d[j]*np.pi)**.5;grid.append(p);wt.append(w0*(1-t)+wc*t)
    G=np.array(grid);o=len(V);nt=[];nu=[];uvo=lambda j,q:(.42+.16*d[j],.66+.06*q/R_)
    for j in range(n-1):
        for q in range(R_):
            f=lambda j,q:j*(R_+1)+q
            for tr in(((j,q),(j+1,q),(j+1,q+1)),((j,q),(j+1,q+1),(j,q+1))):
                p=[G[f(*x)] for x in tr];nn=np.cross(p[1]-p[0],p[2]-p[0])
                if np.linalg.norm(nn)<1e-9:continue
                if nn@(np.mean(p,0)-np.array([0,nk[1],1.42]))<0:tr=(tr[0],tr[2],tr[1])
                nt.append([o+f(*x) for x in tr]);nu.append([uvo(*x) for x in tr])
    # the first row reuses the robe's own vertices, so the seam stays shut
    m={o+j*(R_+1):int(np.nonzero(inv==loop[seq[j]])[0][0]) for j in range(n)};nt=[[m.get(x,x) for x in t] for t in nt]
    A['V']=np.r_[A['V'],G.astype(np.float32)];A['W']=np.r_[A['W'],np.array(wt,np.float32)];A['T']=np.r_[A['T'],np.array(nt)];A['UV']=np.r_[A['UV'],np.array(nu,np.float32)];A['M']=np.r_[A['M'],np.full(len(nt),A['mats'].index('body'))]
def compose(k):
    n,bo,he,fa,op=k;parts=[]  # V,W,T,UV,reg,cell
    sk=bo
    def take(a,sel,cell,to,sc=1.,reg=None):
        A=AV[a];T=A['T'][sel];u,inv=np.unique(T,return_inverse=True);V=A['V'][u].astype(np.float64);W=A['W'][u].astype(np.float64)
        if a!=to:V=move(a,V,W,to,sc)
        r=regions(a)[sel].copy()
        parts.append([V,W,inv.reshape(-1,3),A['UV'][sel],r,[cell]*len(T) if isinstance(cell,str) else cell])
    if 'r' in op and 'A' in op:sk=F+'06'
    rb=regions(bo);take(bo,np.isin(rb,(0,1,2)),'b:'+bo,sk,.94 if sk!=bo else 1.)
    rh=regions(he)
    if 'A' in op or 'B' in op:
        take(he,rh==4,'h:'+fa,sk)
        if 'A' in op:take(F+'06',rh==3,'h:'+F+'06',sk)
        else:take('Female_Child_02',regions('Female_Child_02')==3,'h:Female_Child_02',sk,1.10)
        # keep the scarf clear of whatever is worn below it
        P=parts[0];S=parts[-1];nb=nrm(P[0],P[2]);cv=BVHTree.FromPolygons([Vector(v) for v in S[0]],S[2].tolist())
        for i,v in enumerate(P[0]):  # what the scarf covers is pressed in a little, so it never shows through
            h=cv.ray_cast(Vector(v-nb[i]*.03),Vector(nb[i]),.12)
            if h[0] is not None and P[1][i,ix['Head']]<.5:P[0][i]=v-nb[i]*(.03 if 'r' in op else .018)
        for i,v in enumerate(P[0]):
            if abs(v[0])>.24 or v[2]<1.0 or P[1][i,ix['Head']]>.5:continue
            c=np.array([v[0]*.35,AV[sk]['J'][3][1]-.02,v[2]]);d=v-c;l=np.linalg.norm(d)
            if l<.02:continue
            d/=l;h=cv.ray_cast(Vector(c+d*(l+.05)),Vector(-d),.13)
            if h[0] is not None:
                rs=l+.05-h[3]
                if l>rs-.018:P[0][i]=c+d*max(.02,rs-.018)
        def under(v):  # well inside the scarf, away from its hem: never visible, so it is left out altogether
            for o in((0,0),(0,.05),(0,-.05),(.05,0),(-.05,0)):
                q=v+np.array([o[0],0,o[1]]);c=np.array([q[0]*.35,AV[sk]['J'][3][1]-.02,q[2]]);d=q-c;l=np.linalg.norm(d)+1e-6;d/=l
                h=cv.ray_cast(Vector(q-d*.01),Vector(d),.12)
                if h[0] is None:return False
            return True
        cu=np.array([v[2]>1.05 and P[1][i,ix['Head']]<.5 and under(v) for i,v in enumerate(P[0])]);kp=~cu[P[2]].all(1);P[2],P[3],P[4]=P[2][kp],P[3][kp],P[4][kp];P[5]=[c for c,q in zip(P[5],kp) if q]
        bv=BVHTree.FromPolygons([Vector(v) for v in P[0]],P[2].tolist());nb=nrm(P[0],P[2]);bw=P[1]
        for i,v in enumerate(S[0]):
            if S[1][i,ix['Head']]>.6:continue
            p,nn,t,d=bv.find_nearest(Vector(v),.2)
            if p is None:continue
            a=float(np.clip((.10-d)/.05,0,1))*(1-S[1][i,ix['Head']]);w=1/(np.linalg.norm(P[0][P[2][t]]-np.array(p),axis=1)+1e-4);S[1][i]=S[1][i]*(1-a)+a*(bw[P[2][t]]*w[:,None]).sum(0)/w.sum()
        for it in range(4):
            mv=np.zeros_like(S[0])
            for i,v in enumerate(S[0]):
                if S[1][i,ix['Head']]>.9:continue
                p,nn,t,d=bv.find_nearest(Vector(v),.09)
                if p is None:continue
                nv=nb[P[2][t]].mean(0);g=float((v-np.array(p))@nv);need=.010
                if g<need:mv[i]=nv*(need-g)
            S[0]=S[0]+mv
        if 'r' in op:  # the end of the scarf that runs into the robe behind the shoulder is cut off cleanly
            cn=S[0][S[2]].mean(1);ed=(cn[:,0]>.06)&(cn[:,1]>.03)&(cn[:,2]<1.36);S[2],S[3],S[4]=S[2][~ed],S[3][~ed],S[4][~ed];S[5]=[c for c,q in zip(S[5],ed) if not q]
    else:
        take(he,np.isin(rh,(3,4)),'h:'+fa,sk)
        if 'c' in op:take(he,rh==5,'c:'+he,sk)
    V=[];W=[];T=[];UV=[];R=[];CE=[];o=0
    for p in parts:V.append(p[0]);W.append(p[1]);T.append(p[2]+o);o+=len(p[0]);UV.append(p[3]);R.append(p[4]);CE+=list(p[5])
    V=np.concatenate(V);W=np.concatenate(W);T=np.concatenate(T);UV=np.concatenate(UV);R=np.concatenate(R)
    if 'r' in op and he!=bo and not 'A' in op:  # drop the donor's chest and neck where the robe covers it
        P=parts[0];bv=BVHTree.FromPolygons([Vector(v) for v in P[0]],P[2].tolist());nb=nrm(P[0],P[2]);hid=np.zeros(len(V),bool);o=len(P[0])
        for i in range(o,len(V)):
            if V[i,2]<AV[sk]['J'][ix['Head']][2]-.0:
                p,nn,t,d=bv.find_nearest(Vector(V[i]),.08)
                if p is not None and (V[i]-np.array(p))@nb[P[2][t]].mean(0)<-.004:hid[i]=True
        keep=~hid[T].all(1);T,UV,R=T[keep],UV[keep],R[keep];CE=[c for c,q in zip(CE,keep) if q]
    return dict(V=V,W=W,T=T,UV=UV,R=R,C=CE,sk=sk)
def decimate(D,n):
    cells=sorted(set(D['C']));mat=np.array([cells.index(c)*8+r for c,r in zip(D['C'],D['R'])]);um=np.unique(mat)
    me=bpy.data.meshes.new('m');me.from_pydata(D['V'].tolist(),[],D['T'].tolist());uv=me.uv_layers.new(name='u');uv.data.foreach_set('uv',D['UV'].reshape(-1,2).astype(np.float32).ravel())
    for x in um:me.materials.append(bpy.data.materials.new(str(x)))
    me.polygons.foreach_set('material_index',np.searchsorted(um,mat));ob=bpy.data.objects.new('o',me);bpy.context.collection.objects.link(ob)
    for b in BN:ob.vertex_groups.new(name=b)
    for b in range(len(BN)):
        for v in np.nonzero(D['W'][:,b]>.004)[0]:ob.vertex_groups[b].add([int(v)],float(D['W'][v,b]),'REPLACE')
    # detail goes to faces and hands first; the inside of the mouth hardly matters
    hd=D['W'][:,ix['Head']];hn=D['W'][:,[i for i,b in enumerate(BN) if 'Finger' in b or 'Hand' in b]].sum(1);y=D['V'][:,1];face=hd*(y<AV[D['sk']]['J'][ix['Head']][1]-.03)
    pr=ob.vertex_groups.new(name='keep');w=np.clip(.18+(.55*hn if n>1500 else .1*hn)+.75*face,0,1)
    for v in range(len(w)):pr.add([v],float(1-w[v]),'REPLACE')
    md=ob.modifiers.new('d','DECIMATE');md.ratio=min(1,n/len(D['T']));md.use_collapse_triangulate=True;md.vertex_group='keep';md.vertex_group_factor=.6 if n>1500 else .35
    dg=bpy.context.evaluated_depsgraph_get();e=ob.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();u=m.uv_layers[0].data
    N0=nrm(D['V'],D['T']);bv=BVHTree.FromPolygons([Vector(v) for v in D['V']],D['T'].tolist())
    key={};P=[];U=[];MI=[];src=[];idx=[]
    for t in m.loop_triangles:
        for l,v in zip(t.loops,t.vertices):
            q=u[l].uv;k=(v,round(q[0],3),round(q[1],3),t.material_index)
            if k not in key:key[k]=len(P);P.append(m.vertices[v].co[:]);U.append(q[:]);MI.append(um[t.material_index]);src.append(v)
            idx.append(key[k])
    P=np.array(P);W=np.zeros((len(P),len(BN)))
    for i,v in enumerate(src):
        for g in m.vertices[v].groups:
            if g.group<len(BN):W[i,g.group]=g.weight
    NN=np.zeros_like(P);own=nrm(np.array([v.co[:] for v in m.vertices]),np.array([t.vertices[:] for t in m.loop_triangles]))
    for i,p in enumerate(P):
        q,nn,t,d=bv.find_nearest(Vector(p));tr=D['T'][t];a=D['V'][tr];w=1/(np.linalg.norm(a-np.array(q),axis=1)+1e-4);nv=(N0[tr]*w[:,None]).sum(0);nv/=np.linalg.norm(nv)+1e-9
        o=own[src[i]];NN[i]=nv if nv@o>.2 else o
    bpy.data.objects.remove(ob)
    MI=np.array(MI);cloth=np.isin(MI%8,(1,2,3));NN[cloth,2]=np.maximum(NN[cloth,2],-.15);NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9
    return dict(P=P,N=NN,U=np.array(U),W=W,I=np.array(idx),R=MI%8,C=[cells[c] for c in MI//8])

# ---- animation: rotations of 28 bones per frame, made from the library's motion capture
CC=np.array([[1,0,0],[0,0,1],[0,-1,0]],float);ARM={s:[s+' '+b for b in('Clavicle','UpperArm','Forearm','Hand','Finger0','Finger2','Finger21')] for s in 'LR'}
RT=lambda m:(lambda q,r:q*np.sign(np.diagonal(r,axis1=-2,axis2=-1))[...,None,:])(*np.linalg.qr(m))
def clip(n):
    a=AN[n];k=[a['k'].index(b) for b in BN];M_=a['M'][:,k].astype(np.float64);return RT(M_[...,:3,:3]),M_[:,0,:3,3].copy(),a['fps']
def quat(m):
    from scipy.spatial.transform import Rotation as Ro
    return Ro.from_matrix(m.reshape(-1,3,3)).as_quat().reshape(m.shape[:-2]+(4,))
def slerp(R,P,t):
    from scipy.spatial.transform import Rotation as Ro,Slerp
    n=len(R);t=np.clip(t,0,n-1-1e-6);o=np.stack([Slerp(np.arange(n),Ro.from_matrix(R[:,b]))(t).as_matrix() for b in range(R.shape[1])],1);return o,np.stack([np.interp(t,np.arange(n),P[:,c]) for c in range(3)],1)
def blend(Ra,Pa,Rb,Pb,k):
    from scipy.spatial.transform import Rotation as Ro
    o=np.empty_like(Ra)
    for f in range(len(Ra)):
        d=Ro.from_matrix(np.einsum('bij,bik->bjk',Ra[f],Rb[f])).as_rotvec();o[f]=Ra[f]@Ro.from_rotvec(d*k[f]).as_matrix()
    return o,Pa*(1-k[:,None])+Pb*k[:,None]
def window(n,sec,at=None,nf=None):
    """a few seconds of a long clip, turned into a loop"""
    R,P,fps=clip(n);L=len(R);w=min(L-1,int(sec*fps));x=int(min(1.*fps,w*.2))
    if at is None:
        h=np.abs(np.diff(R[:,[ix['L Forearm'],ix['R Forearm'],ix['Head']]].reshape(L,-1),axis=0)).sum(1);c=np.r_[0,np.cumsum(h)];lo,hi=x+1,max(x+2,L-w-2);at=int(max(range(lo,hi),key=lambda i:c[min(L-1,i+w)]-c[i])) if hi>lo+1 else 0
    else:at=int(at*fps)
    nf=nf or round(sec*5);t=np.arange(nf)/nf*w;A=slerp(R,P,at+t)
    if at>=x:
        k=np.clip((t-(w-x))/x,0,1);k=k*k*(3-2*k);Bk=slerp(R,P,np.maximum(0,at+t-w));A=blend(*A,*Bk,k)
    return [A[0],A[1],w/fps]
def over(dst,src,bones,hold=None):
    """take some limbs from another clip, relative to the chest"""
    R=dst[0].copy();n=len(R);S=src[0];s2=ix['Spine2']
    for f in range(n):
        g=(f/n*len(S)) if hold is None else hold;g=int(g)%len(S);Q=R[f,s2]@S[g,s2].T
        for b in bones:R[f,ix[b]]=Q@S[g,ix[b]]
    return [R,dst[1],dst[2]]
def rx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def walk(n,nf=20):
    R,P,fps=clip(n);L=len(R)-1;t=np.arange(nf)/nf*L;o=slerp(R,P,t);v=P[-1,1]-P[0,1];p=o[1].copy();p[:,1]-=P[0,1]+v*np.arange(nf)/nf;return [o[0],p,L/fps,-v]
def clips(g):
    G=lambda a:g+'_'+a;mk={}
    w=mk['slow']=walk(G('walk_slow_01'));w1=mk['walk']=walk(G('walk_neutral_01'));mk['brisk']=walk(G('walk_neutral_02'))
    bag=window(G('hold_bag_idle'+('' if g=='m' else '_01')),4);tn=G('cell_phone_talk_01');tM=AN[tn]['M'];tk_=AN[tn]['k'];td=np.linalg.norm(tM[:,tk_.index('R Finger2'),:3,3]-tM[:,tk_.index('Head'),:3,3]-np.array([-.09,-.02,.07]),axis=1);n8=int(8*AN[tn]['fps']);tb=int(np.convolve(td,np.ones(n8),'valid').argmin());tel=window(tn,8,at=tb/AN[tn]['fps']);print(g,'tel',td.min().round(3),td[tb:tb+n8].mean().round(3));tx=window(G('cell_phone_textmessage'),7,at=6 if g=='m' else 4)
    hh=lambda n:AN[n]['M'][:,AN[n]['k'].index('R Hand'),2,3];bn_=G('hold_bag_idle'+('' if g=='m' else '_01'));bf=clip(bn_)[0];bq=int(len(bf)*.35)+int(hh(bn_)[int(len(bf)*.35):].argmin());mk['walkbag']=over(w1,[bf[bq:bq+1]],ARM['R'],hold=0)+[w1[3]];tq=int(td.argmin());mk['walktel']=over(w1,[clip(tn)[0][tq:tq+1]],ARM['R'],hold=0)+[w1[3]]
    mk['idle']=window(G('idle_neutral_03'),8);a=window(G('idle_look_around_01'),4.5,at=0);b=window(G('idle_look_around_02'),3.6,at=0);mk['look']=[np.concatenate([a[0],b[0]]),np.concatenate([a[1],b[1]]),a[2]+b[2]]
    mk['text']=tx;mk['tel']=tel;mk['talk1']=window(G('gestic_talk_neutral_02'),10);mk['talk2']=window(G('gestic_talk_relaxed_01'),10);mk['listen']=window(G('gestic_listen_relaxed_01'),9);mk['laugh']=window(G('gestic_laugh_low'),6);mk['bag']=window(G('hold_bag_idle'+('' if g=='m' else '_01')),7)
    S0=G('sit_chair_idle_neutral_02');mk['sit']=window(G('sit_chair_idle_relaxed_01'),10);s=window(S0,10);tk=window(G('gestic_talk_left_01' if g=='m' else 'gestic_talk_neutral_01'),10);o=over(s,tk,ARM['L']+ARM['R']);from_=s[0].copy()
    for sd in 'LR':  # hands rest on the lap until they are raised to talk
        up=tk[0][:,ix[sd+' Forearm']][:,2,1]*(1 if g else 1);kk=ss(-.8,-.35,up);kk=np.convolve(np.r_[kk[-3:],kk,kk[:3]],np.ones(7)/7,'valid')
        b_=[ix[x] for x in ARM[sd]];q=blend(s[0][:,b_],s[1],o[0][:,b_],s[1],kk)[0];from_[:,b_]=q
    mk['sittalk']=[from_,s[1],s[2]]
    dr=G('drink_drinking');R,P,fps=clip(dr);hz=np.einsum('i,ti->t',np.array([0,0,1.]),AN[dr]['M'][:,AN[dr]['k'].index('R Hand'),:3,3]);top=int(hz.argmax());d=window(dr,9,at=max(0,top/fps-4.5))
    s=window(G('sit_chair_idle_neutral_01'),9);mk['sitdrink']=over(s,d,ARM['R']);s=window(G('sit_chair_breathe_01'),6);tp=[R[top:top+1],P[:1],1.]
    mk['sitpipe']=over(over(s,tp,ARM['R'],hold=0),window(G('sit_chair_idle_neutral_02'),6),['Neck','Head']);mk['sittext']=over(window(G('sit_chair_idle_look_around'),7),tx,ARM['R']+['Neck','Head']);mk['sittable']=window(G('sit_table_idle_relaxed_01'),9)
    # leaning on a wall, one foot against it
    t=[x.copy() if isinstance(x,np.ndarray) else x for x in tx];q=rx(-.10);t[0]=np.einsum('ij,tbjk->tbik',q,t[0]);H=.91
    for b,an in(('R Thigh',-.62),('R Calf',.95),('R Foot',.75),('R Toe0',.75)):t[0][:,ix[b]]=np.einsum('ij,tjk->tik',rx(an),t[0][:,ix[b]])
    t[1]=t[1]@q.T;mk['lean']=t
    return mk
def tone(rgb):return np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
def gam(l):l=np.clip(l,0,1);return np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
SKIN=tone(np.array([198,148,116])/255.)
def fillmap(a,mat,val):
    A=AV[a];s=A['M']==A['mats'].index(mat);m=np.full((1024,1024),-1,np.int32);p=(np.dstack([A['UV'][s][...,0]%1.00001*1024,(1-A['UV'][s][...,1]%1.00001)*1024])*16).round().astype(np.int32)
    for q,v in zip(p,val[s]):cv2.fillConvexPoly(m,q,int(v),shift=4)
    return m
def grow(im,ok):
    d,l=cv2.distanceTransformWithLabels((~ok).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(ok);lut=np.zeros(l.max()+1,int);lut[l[ok]]=np.arange(len(ys));j=lut[l];return im[ys[j],xs[j]]
def paint(a,part):
    """linear rgb + coverage codes: 1 as it is, .8 skin, .58 cloth or hair that takes a colour, 0 hole"""
    im=tex(a,part);rgb=tone(im[...,2::-1].astype(np.float32)/255);L=lab(im);lum=rgb@np.array([.2126,.7152,.0722]);A=AV[a];r=regions(a);tw=A['W'][A['T']].mean(1);rm=fillmap(a,part,r);used=rm>=0;al=np.ones((1024,1024));out=rgb.copy()
    if part=='opacity':
        h=im[...,3]>90 if im.shape[2]>3 else np.ones(used.shape,bool);med=np.median(lum[h&used]);v=lum/med*.016;out=np.dstack([v*1.12,v*.96,v*.82]);out=grow(out,h);al=np.where(h,.58,0.);return out,al
    if part=='body':
        hand=fillmap(a,part,(tw[:,grp==3].sum(1)>.6).astype(int))==1;may=fillmap(a,part,(tw[:,[i for i,b in enumerate(BN) if any(q in b for q in(('Hand','Finger','Neck','Foot','Toe','Calf','Forearm','UpperArm') if a in SHORT else ('Hand','Finger','Neck','Foot','Toe','Calf')))]].sum(1)>.5).astype(int))==1
        ref=np.median(L[hand],0);dc=np.hypot(L[...,1]-ref[1],L[...,2]-ref[2]);sk=(1-ss(9,15,dc))*(1-ss(26,40,np.abs(L[...,0]-ref[0])))*may;sk=np.where(hand,np.maximum(sk,ss(ref[0]-60,ref[0]-40,L[...,0])*(1-ss(30,45,dc))),sk);sk=cv2.GaussianBlur(cv2.medianBlur((sk*255).astype(np.uint8),7).astype(np.float32)/255,(0,0),1.2)
        if a==M+'21':sk=sk*(rm!=1)
        cl=np.zeros_like(lum)
        for g in(1,2):
            q=(rm==g)&(sk<.2)
            if q.sum()<500:continue
            med=np.median(L[q],0);mY=max(.006,np.median(lum[q]));w=np.ones_like(lum) if a in('Delivery_Male_01',M+'21',F+'10',F+'06','Female_Child_02') or g==2 else 1-ss(*((26,40) if a==F+'05' else (15,27)),np.hypot(L[...,1]-med[1],L[...,2]-med[2]))
            w=w*(rm==g)*(1-sk);v=.18*np.clip(lum/mY,.02,5)**.9
            if a==M+'21':  # take out the shade that its original head cloth threw on the robe
                qf=(q&(L[...,0]>35)).astype(np.float32);bl=cv2.GaussianBlur(lum.astype(np.float32)*qf,(0,0),22)/(cv2.GaussianBlur(qf,(0,0),22)+1e-3);v=.18*np.clip(lum/np.maximum(bl,.02),.35,1.5)**.9
            out=out*(1-w[...,None])+v[...,None]*w[...,None];cl=np.maximum(cl,w)
    else:
        ref=np.median(L[300:400,440:590].reshape(-1,3),0);q=rm==4;dc=np.hypot(L[...,1]-ref[1],(L[...,2]-ref[2])*.8);sk=(1-ss(12,22,dc))*(1-ss(17,30,ref[0]-L[...,0]));sk[365:470,415:610]=1;
        if a in(F+'01','Female_Child_01',M+'12',M+'08'):yy,xx=np.mgrid[0:1024,0:1024];sk=sk*np.where((yy>490)&~((yy>670)&(xx>420)&(a[0]=='F')),1,1-ss(.92,1.08,np.hypot((xx-512)/(225 if a=='Female_Child_01' else 205),(yy-350)/215)));sk[(yy>300)&(yy<430)&(np.abs(xx-512)>280)&(np.abs(xx-512)<345)]=1
        sk=cv2.GaussianBlur(sk.astype(np.float32),(0,0),1.5)*q
        eye=np.zeros_like(q);eye[590:,:360]=1;eye&=(np.arange(1024)[:,None]>600);nk=(L[...,0]<ref[0]-14);cl=q*(1-sk)*~eye;sk=sk*~eye
        hq=(cl>.6)
        if hq.sum()>2000 and a not in(M+'03',M+'05',B+'07','Delivery_Male_01'):
            mY=np.median(lum[hq]);v=.014*np.clip(lum/mY,.05,8)**.95;hv=np.dstack([v*1.12,v*.96,v*.82]);w=cl[...,None];out=out*(1-w)+hv*w
        if a in(F+'06','Female_Child_02'):
            q3=rm==3;mY=np.median(lum[q3]);v=.18*np.clip(lum/mY,.02,4)**1.1;out=np.where(q3[...,None],v[...,None],out);cl=np.where(q3,1,cl);sk=sk*~q3
        # brown eyes
        e=tex(F+'06','head')[860:1024,200:350];out[860:1024,200:350]=tone(e[...,2::-1].astype(np.float32)/255);sk[860:,200:350]=0;cl[860:,200:350]=0
    sq=sk>.8
    if sq.sum()>300:
        med=np.median(out[sq&(hand if part=='body' else np.pad(np.ones((100,150),bool),((300,624),(440,434))))],0);gain=np.clip(SKIN/np.maximum(med,.004),.5,3.4);out=out*(1-sk[...,None])+out*gain*sk[...,None]
    al=1-.2*np.clip(sk,0,1)-.42*np.clip(cl,0,1);al=np.maximum(al,.56);ok=used
    return grow(np.clip(out,0,1),ok),grow(al,ok)
def build():
    D=pickle.load(open(W_+'models.pkl','rb'));cells=[]
    for k,sk,r in D:
        for c in r[0]['C']+r[1]['C']:
            if c not in cells:cells.append(c)
    S=4096;at={};b=0;h=0;card=[]
    for c in cells:
        if c[0]=='b':at[c]=(b%8*512,b//8*640,512,640);b+=1
        elif c[0]=='h':at[c]=(h%9*455,2560+h//9*512,455,512);h+=1
        else:card.append(c)
    for i,c in enumerate(card):
        n=b+i//2;at[c]=(n%8*512,n//8*640+(i%2)*320,512,320)
    b+=(len(card)+1)//2;print('cells',b,h);assert b<=30 and h<=27
    A=np.zeros((S,S,4),np.uint8);PT=dict(b='body',h='head',c='opacity')
    for c,(x,y,w,hh) in at.items():
        rgb,al=paint(c[2:],PT[c[0]]);q=np.dstack([rgb,al]).astype(np.float32);
        if c[0]=='c':q[...,3]=np.where(q[...,3]>.3,1,0)
        q=cv2.resize(q,(w,hh),interpolation=cv2.INTER_AREA)
        if c[0]=='c':q[...,3]*=.58
        A[y:y+hh,x:x+w,:3]=(gam(q[...,:3])*255).round();A[y:y+hh,x:x+w,3]=(q[...,3]*255).round();print(c,end=' ',flush=True)
    old=json.load(open(W_+'old_people.json'));ob=base64.b64decode(old['b64']);n=struct.unpack('<I',ob[:4])[0];OH=json.loads(ob[4:4+n]);cam=np.asarray(Image.open('./work/assets/out/atlas.png').convert('RGBA').crop((2048,3072,3072,4096)).resize((1024,640),Image.LANCZOS));A[1920:2560,3072:4096]=np.dstack([cam[...,:3],np.full(cam.shape[:2],255,np.uint8)])
    blob=b'';H=dict(frames=OH['frames'],kinds=[],bones=BN,parent=PAR,crowd=[],clips=[])
    def put(a):
        nonlocal blob
        o=len(blob);blob+=a.tobytes();blob+=b'\0'*(-len(blob)%4);return o
    L=[]
    for o,nv,ni in OH['kinds'][14]:
        q=ob[4+n+o:4+n+o+nv*(6*OH['frames']+4)+ni*2];p=q[:nv*6*OH['frames']];u=np.frombuffer(q[len(p):len(p)+nv*4],np.uint16).reshape(-1,2)/65535.;u=np.c_[(u[:,0]*4-2)*.25+.75,(u[:,1]*4-3)*.15625+.46875];oo=len(blob);blob+=p+np.round(u*65535).astype(np.uint16).tobytes()+q[len(p)+nv*4:];blob+=b'\0'*(-len(blob)%4);L.append([oo,nv,ni])
    H['kinds'].append(L)
    fatw=np.zeros(len(BN))
    for b_,v in dict(Pelvis=1,Spine=1,Spine1=.85,Spine2=.55,Neck=.25).items():fatw[ix[b_]]=v
    for s in 'LR':
        for b_,v in dict(Clavicle=.4,UpperArm=.4,Forearm=.2,Thigh=.6,Calf=.3).items():fatw[ix[s+' '+b_]]=v
    for k,sk,r in D:
        J=AV[sk]['J']@CC.T;Rq=quat(CC@AV[sk]['R']);lods=[]
        for m in r:
            P=m['P']@CC.T;N=m['N']@CC.T;o=np.argsort(-m['W'],1)[:,:4];w=np.take_along_axis(m['W'],o,1);w/=w.sum(1,keepdims=True);wb=np.floor(w*255);wb[:,0]+=255-wb.sum(1);U=np.empty((len(P),2))
            for i,c in enumerate(m['C']):
                x,y,cw,ch=at[c];u,v=m['U'][i]%1.00001;U[i]=((x+1.+u*(cw-2))/S,(y+1.+(1-v)*(ch-2))/S)
            fw=m['W']@fatw;fr=np.maximum(0,P[:,2]+.02)
            lods.append([len(P),len(m['I']),put(np.round(P*16000).astype(np.int16)),put(np.round(N*127).astype(np.int8)),put(np.round(U*65535).astype(np.uint16)),put(np.c_[o,wb].astype(np.uint8)),put(np.c_[m['R'],np.round(np.clip(fw,0,1)*255)].astype(np.uint8)),put(m['I'].astype(np.uint16))])
        hd=r[0]['W'][:,ix['Head']]>.8;hp=r[0]['P'][hd]@CC.T;ey=AV[k[2]]['eye']@CC.T;ey=ey-AV[k[2]]['J'][5]@CC.T+J[5]
        H['crowd'].append(dict(n=k[0],g='m' if sk[0]!='F' else 'f',kid=int('Child' in sk),J=np.round(J,4).tolist(),R=np.round(Rq,4).tolist(),head=np.round([hp.min(0),hp.max(0)],3).tolist(),eye=np.round(ey.mean(0),3).tolist(),lod=lods))
    AM={g:clips(g) for g in 'mf'};row=0
    for c in AM['m']:
        e=dict(n=c,row=row,f=len(AM['m'][c][0]));e['o']={}
        for g in 'mf':
            a=AM[g][c];hip=.895 if g=='m' else .919;n_=len(a[0]);assert n_==e['f'],(c,n_,e['f'])
            q=quat(CC@a[0]);q*=np.sign(q[...,3:]+1e-12);p=(a[1]@CC.T)/hip;e['o'][g]=dict(q=put(np.round(q*32000).astype(np.int16)),p=put(np.round(p*16000).astype(np.int16)),d=round(a[2],3),**({'s':round(a[3]/hip,4)} if len(a)>3 else {}))
        row+=e['f']+1;H['clips'].append(e)
    H['rows']=row;hb=json.dumps(H,separators=(',',':')).encode();hb+=b' '*(-len(hb)%4);raw=struct.pack('<I',len(hb))+hb+blob
    json.dump(dict(b64=base64.b64encode(raw).decode()),open('./work/c_people/site/people.json','w'))
    im=Image.fromarray(A);im.save(W_+'atlas.png');im.save('./work/c_people/site/people.webp',quality=80,method=5,alpha_quality=70,exact=True);im.resize((2048,2048),Image.BOX).save('./work/c_people/site/people_s.webp',quality=80,method=5,alpha_quality=70,exact=True)
    import os
    print('\nrows',row,'raw',len(raw)/1e6,{f:round(os.path.getsize('./work/c_people/site/'+f)/1e6,2) for f in('people.json','people.webp','people_s.webp')},[(c['n'],c['row'],c['f'],c['o']['m']['d'],c['o']['m'].get('s'),c['o']['f'].get('s')) for c in H['clips']])
close_back(M+'21')
if __name__=='__main__':
    what=sys.argv[1] if len(sys.argv)>1 else 'all'
    if what in('all','mesh'):
        bpy.ops.wm.read_factory_settings(use_empty=True);out=[]
        for k in K:
            D=compose(k);r=[decimate(D,NEAR),decimate(D,FAR)];print(k[0],len(D['T']),[(len(x['P']),len(x['I'])//3) for x in r],flush=True);out.append((k,D['sk'],r))
        pickle.dump(out,open(W_+'models.pkl','wb'))
    if what in('all','pack'):build()
