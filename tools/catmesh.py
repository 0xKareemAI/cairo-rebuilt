# From the sculpted surface to game meshes: near and far, unwrapped, with bone weights. Runs inside Blender's python module.
import bpy,bmesh,numpy as np,sys,math
from scipy.spatial import cKDTree
from catshape import NAME,PAR,REST,IX,TAIL,FTIP,HTIP,EYE,EYR,GAZE,EB,ER,EH,sph,S1,H1
W='./work/catwork/';NT=int(sys.argv[1]) if len(sys.argv)>1 else 12000;FT=int(sys.argv[2]) if len(sys.argv)>2 else 1000
D=np.load(W+'raw.npz');v,f=D['v'].astype(float),D['f']
if np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()<0:f=f[:,::-1].copy()   # faces must look outwards
# lose the little steps of the sculpting grid
def nb(f,n):
    from scipy.sparse import coo_matrix as C
    a=np.r_[f[:,0],f[:,1],f[:,2],f[:,1],f[:,2],f[:,0]];b=np.r_[f[:,1],f[:,2],f[:,0],f[:,0],f[:,1],f[:,2]];m=C((np.ones(len(a)),(a,b)),(n,n)).tocsr();m.data[:]=1;d=np.asarray(m.sum(1)).ravel();from scipy.sparse import diags;return diags(1/d)@m
A=nb(f,len(v))
for i in range(6):v=v+.55*(A@v-v);v=v-.57*(A@v-v)
def norm(v,f):
    n=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for k in range(3):np.add.at(n,f[:,k],c)
    return n/np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]
hn=norm(v,f);ht=cKDTree(v)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def obj(n,v,f):me=bpy.data.meshes.new(n);me.from_pydata(v.tolist(),[],f.tolist());me.update();o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);return o
def keepw(p):
    # how much detail a place deserves: 1 face and toes, 0 flank
    q=p-np.array([0,.274,.250]);h=np.exp(-(np.linalg.norm(q/np.array([1,1.1,1]),axis=1)/.046)**4);e=np.exp(-(np.linalg.norm(np.c_[np.abs(p[:,0]),p[:,1:]]-EYE,axis=1)/.0125)**4);t=np.clip((.026-p[:,1])/.010,0,1);l=np.clip((.12-p[:,1])/.05,0,1)*(p[:,2]>-.21);return np.maximum.reduce([h*.90,e,t*.78,l*.46,np.full(len(p),.30)])
def dec(v,f,n,g=True):
    o=obj('d',v,f);bpy.context.view_layer.objects.active=o;o.select_set(True);m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(f)
    if g:
        vg=o.vertex_groups.new(name='k');w=keepw(v)
        for lv in np.unique((w*20).round()):vg.add(np.nonzero((w*20).round()==lv)[0].tolist(),float(1-lv/20),'REPLACE')
        m.vertex_group='k';m.vertex_group_factor=1.0
    bpy.ops.object.modifier_apply(modifier='d');me=o.data;V=np.array([x.co[:] for x in me.vertices]);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(me);bm.free();F=np.array([p.vertices[:] for p in me.polygons]);bpy.data.objects.remove(o);return V,F
def uvmap(v,f,ang=62,margin=.006):
    o=obj('u',v,f);bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(ang),island_margin=margin,area_weight=.2,correct_aspect=True,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();
    try:bpy.ops.uv.pack_islands(margin=margin,rotate=True,scale=True,shape_method='CONCAVE')
    except Exception as e:print('pack',e)
    bpy.ops.object.mode_set(mode='OBJECT');u=np.array([l.uv[:] for l in o.data.uv_layers.active.data]).reshape(-1,3,2);bpy.data.objects.remove(o);u=u-u.min((0,1));u=u/u.max()*.994+.003;a=np.abs(np.cross(np.c_[u[:,1]-u[:,0],np.zeros(len(u))],np.c_[u[:,2]-u[:,0],np.zeros(len(u))])[:,2]).sum()/2;print('sheet used',round(a,2),u.max((0,1)));return u
def rig(v,f):
    # each point follows the piece of flesh it lies on; where two pieces meet the share changes over a few millimetres
    from catshape import cone,ell,loft,tube,paw,head,wid,top,bot,rx
    N=len(v);D=np.full((N,len(NAME)),.2);x,y,z=v.T
    S={k:np.array(p) for k,p in{**S1,**H1}.items()};tk=np.minimum(loft(z,y,x,0,wid,top,bot,2.15),ell(v,(0,.1930,.1340),(.0300,.0370,.0400)));tk=np.maximum(tk,np.maximum(z-.165,-.226-z))
    sp=[IX[k] for k in('pelvis','spine1','spine2','chest')];q=np.stack([np.interp(z,[-.150,-.078,-.008,.062],np.eye(4)[i]) for i in range(4)],1)
    D[:,IX['neck1']]=cone(v,(0,.218,.130),(0,.250,.170),.040,.033,.9);D[:,IX['neck2']]=cone(v,(0,.250,.172),(0,.264,.192),.033,.029,.9);D[:,IX['head']]=head(np.c_[np.abs(x),y,z])
    for sd,s in(('L',1),('R',-1)):
        p=np.c_[x*s,y,z];g=lambda n,d:D.__setitem__((slice(None),IX[n+sd]),d)
        g('scap',cone(p,(.0265,.2540,.0930),(.0320,.2150,.1290),.0110,.0170,.60)+.001);g('hum',np.minimum(ell(p,(.0325,.1780,.1120),(.0145,.0300,.0380),rx(np.radians(38))),cone(p,S['hum']+(0,-.004,-.006),S['rad']+(0,.008,.008),.0185,.0180,.86)))
        g('rad',tube(p,[S['rad']+(0,-.006,.003),(.0332,.1160,.0855),(.0325,.080,.0885),S['mc']+(0,.006,0)],[.0180,.0166,.0133,.0115],.86));g('mc',cone(p,S['mc']+(0,-.004,.002),S['toe']+(0,.008,-.003),.0110,.0106));g('toe',paw(p,S['toe'],FTIP,1.))
        g('fem',np.minimum(np.minimum(ell(p,(.0275,.1880,-.1520),(.0165,.0440,.0420),rx(np.radians(-28))),cone(p,(.0275,.2000,-.1560),(.0350,.1500,-.1080),.0300,.0205,.60)),cone(p,(.0250,.1950,-.1900),(.0325,.1450,-.1430),.0175,.0165,.62)))
        g('tib',tube(p,[S['tib']+(-.002,-.006,-.007),(.0345,.108,-.1300),(.0322,.084,-.1600),S['mt']+(0,.008,.008)],[.0182,.0168,.0132,.0115],.80));g('mt',np.minimum(cone(p,S['mt']+(0,-.002,0),S['toh']+(0,.010,-.003),.0108,.0103),ell(p,S['mt']+np.array((0,.0085,-.0068)),(.0058,.0090,.0062))));g('toh',paw(p,S['toh'],HTIP,.94))
    r=[.0150,.0124,.0112,.0106,.0102,.0097,.0088,.0064]
    for i in range(7):D[:,IX[f'tail{i+1}']]=cone(v,TAIL[i],TAIL[i+1],r[i],r[i+1])
    A=np.c_[D,tk];A=np.maximum(A,0);A-=A.min(1,keepdims=True);w=np.exp(-A/.0032);t=w[:,-1:];M=w[:,:-1].copy();M[:,sp]+=q*t;M/=M.sum(1,keepdims=True);return M
def tidy(M,v,f):
    # head and ears stay rigid, left leg never pulls the right one, then a light blur so folds stay round
    x=v[:,0]
    for i,n in enumerate(NAME):
        if n[-1] in'LR' and n[:-1] in('scap','hum','rad','mc','toe','fem','tib','mt','toh','ear'):
            s=1 if n[-1]=='L' else -1;M[:,i]*=np.clip(.5+s*x/.012,0,1)
    A=nb(f,len(v));bad=M.sum(1)<1e-4
    if bad.any():
        t=cKDTree(v[~bad]);M[bad]=M[~bad][t.query(v[bad])[1]]
    M/=M.sum(1,keepdims=True)
    for i in range(7):M=.5*M+.5*(A@M)
    h=IX['head'];zh=np.clip(((v[:,2]-.203)+(v[:,1]-.262)*.45)/.020,0,1)*(v[:,1]>.245);fr=[k for k in range(len(NAME)) if k!=h]
    S=zh*zh*(3-2*zh);M*=(1-S)[:,None];M[:,h]+=S
    for n,s in(('earL',1),('earR',-1)):
        p=np.c_[x*s,v[:,1:]];q=(p-EB)@ER;t=np.clip((q[:,1]/EH-.02)/.34,0,1)*(np.abs(q[:,0])<.022)*(np.abs(q[:,2])<.022);t=t*t*(3-2*t);M*=(1-t)[:,None];M[:,IX[n]]+=t
    return M/M.sum(1,keepdims=True)
def top4(M):
    i=np.argsort(-M,1)[:,:4];w=np.take_along_axis(M,i,1);w/=w.sum(1,keepdims=True);b=np.round(w*255).astype(int);b[:,0]+=255-b.sum(1);return i.astype(np.uint8),b.astype(np.uint8)
def split(v,f,u,n,M):
    # one vertex per corner that differs in the unwrap
    k={};V=[];U=[];F=[]
    for t,(a,b) in enumerate(zip(f,u)):
        r=[]
        for i in range(3):
            q=(int(a[i]),round(float(b[i,0]),5),round(float(b[i,1]),5))
            if q not in k:k[q]=len(V);V.append(a[i]);U.append(b[i])
            r.append(k[q])
        F.append(r)
    V=np.array(V);return dict(v=v[V],n=n[V],uv=np.array(U),m=M[V],f=np.array(F))
R={}
nv,nf=dec(v,f,NT);print('near',len(nv),len(nf));M=tidy(rig(nv,nf),nv,nf);nn=hn[ht.query(nv)[1]];R['near']=split(nv,nf,uvmap(nv,nf,55,.004),nn,M)
fv,ff=dec(v,f,FT);print('far',len(fv),len(ff));t=cKDTree(nv);d,i=t.query(fv,k=6);w=1/(d+1e-4);w/=w.sum(1,keepdims=True);FM=(M[i]*w[...,None]).sum(1);R['far']=split(fv,ff,uvmap(fv,ff,80,.012),hn[ht.query(fv)[1]],FM)
for k,r in R.items():print(k,'verts',len(r['v']),'tris',len(r['f']))
import pickle;pickle.dump(R,open(W+'mesh.pkl','wb'))
