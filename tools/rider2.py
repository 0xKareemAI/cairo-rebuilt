# The rider: a Rocketbox person (MIT) sitting on the motorcycle, with an open-face helmet. Writes rider2.pkl; python3 rider2.py
import bpy,numpy as np,pickle,math,sys
W3=(1,1,1)
exec(open('sculpt.py').read().split('def RAM')[0])
import trimesh
RB='./work/assets/rb/Assets/Avatars/Adults/Male_Adult_07/'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=RB+'Export/Male_Adult_07.fbx')
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];ob=[o for o in bpy.data.objects if o.type=='MESH'][0]
C3=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)   # Blender to bike axes: x left, y up, z forward
me=ob.data;mw=np.array(ob.matrix_world);V=np.array([v.co for v in me.vertices]);V=(V@mw[:3,:3].T+mw[:3,3])@C3.T
BN=[b.name.replace('Bip01 ','') for b in arm.data.bones];ix={b:i for i,b in enumerate(BN)};aw=np.array(arm.matrix_world)
P0=np.array([(aw@np.array([*b.head_local,1]))[:3] for b in arm.data.bones])@C3.T
T0=np.array([(aw@np.array([*b.tail_local,1]))[:3] for b in arm.data.bones])@C3.T
PAR=[ix[b.parent.name.replace('Bip01 ','')] if b.parent else -1 for b in arm.data.bones]
g2=[ix.get(g.name.replace('Bip01 ',''),-1) for g in ob.vertex_groups];W=np.zeros((len(V),len(BN)),np.float32)
for v in me.vertices:
    for g in v.groups:
        if g2[g.group]>=0:W[v.index,g2[g.group]]+=g.weight
W/=np.maximum(W.sum(1,keepdims=True),1e-6)
me.calc_loop_triangles();uvl=me.uv_layers[0].data
TV=np.array([t.vertices for t in me.loop_triangles]);TU=np.array([[uvl[l].uv[:] for l in t.loops] for t in me.loop_triangles]);TM=np.array([t.material_index for t in me.loop_triangles])
S=.985;V*=S;P0*=S;T0*=S
nrm=lambda a:np.asarray(a,float)/np.linalg.norm(a)
def rot(ax,a):
    ax=nrm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def swing(a,b):
    a,b=nrm(a),nrm(b);c=np.cross(a,b);s=np.linalg.norm(c);return np.eye(3) if s<1e-8 else rot(c,math.atan2(s,a@b))
def frame(f,a):f=nrm(f);a=nrm(np.asarray(a)-f*(f@a));return np.stack([f,a,np.cross(f,a)],1)
R=[None]*len(BN);P=[None]*len(BN)
kids=lambda i:[j for j in range(len(BN)) if PAR[j]==i]
def setb(n,rr=None,pos=None):
    i=ix[n];p=PAR[i];R[i]=(R[p] if rr is None else rr);P[i]=pos if pos is not None else P[p]+R[p]@(P0[i]-P0[p])
D=math.radians
# ---- trunk: hips rolled back a little, a relaxed lean forward, back slightly rounded
HIP=np.array([0,.930,-.335]);thm=(P0[ix['L Thigh']]+P0[ix['R Thigh']])/2
rp=rot((1,0,0),D(-4));setb('Pelvis',rp,HIP+rp@(P0[ix['Pelvis']]-thm))
setb('Spine',rot((1,0,0),D(4)));setb('Spine1',rot((1,0,0),D(16)));setb('Spine2',rot((1,0,0),D(26)));setb('Neck',rot((1,0,0),D(20)));setb('Head',rot((1,0,0),D(1)))
def ik(a,b,l1,l2,pole):
    d=b-a;L=min(np.linalg.norm(d),(l1+l2)*.999);u=nrm(d);x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(l1*l1-x*x,0));q=nrm(np.asarray(pole)-u*(u@np.asarray(pole)));return a+u*x+q*h
GR=np.array(eval(sys.argv[1])) if len(sys.argv)>1 else np.array([.365,1.141,.262])
for s,k in(('L',1),('R',-1)):
    j=lambda n:ix[s+' '+n];M=np.array([k,1,1.])
    # legs: feet on the pegs, knees against the tank
    a=P[ix['Spine']]+R[ix['Pelvis']]@(P0[j('Thigh')]-P0[ix['Spine']]);a=HIP+rp@(P0[j('Thigh')]-thm);an=np.array([.178,.432,-.110])*M
    l1=np.linalg.norm(P0[j('Calf')]-P0[j('Thigh')]);l2=np.linalg.norm(P0[j('Foot')]-P0[j('Calf')]);kn=ik(a,an,l1,l2,np.array([.42*k,.55,1.]))
    turn=rot((0,1,0),D(8)*k)
    R[j('Thigh')]=swing(P0[j('Calf')]-P0[j('Thigh')],kn-a)@rot((0,1,0),D(6)*k);P[j('Thigh')]=a;R[j('Calf')]=swing(P0[j('Foot')]-P0[j('Calf')],an-kn);P[j('Calf')]=kn;R[j('Foot')]=rot((0,1,0),D(3)*k)@rot((1,0,0),D(3));P[j('Foot')]=an;R[j('Toe0')]=R[j('Foot')];P[j('Toe0')]=an+R[j('Foot')]@(P0[j('Toe0')]-P0[j('Foot')])
    # arms: shoulders come forward a touch, elbows out and down
    setb(s+' Clavicle',rot((0,1,0),D(-9)*k)@R[ix['Neck']]);sh=P[j('Clavicle')]+R[j('Clavicle')]@(P0[j('UpperArm')]-P0[j('Clavicle')])
    kb=np.mean([P0[j('Finger%d'%q)] for q in(1,2,3,4)],0);h0=P0[j('Hand')];f0=nrm(kb-h0);a0=P0[j('Finger1')]-P0[j('Finger4')];F0=frame(f0,a0)
    fd=nrm(np.array([.02*k,-.36,1.]));ad=np.array([-1.*k,.0,.10]);F1=frame(fd,ad)
    if np.linalg.det(F0)*np.linalg.det(F1)<0:F1[:,2]*=-1
    RH=F1@F0.T;up=nrm(np.cross(fd,ad)*(1 if np.cross(fd,ad)[1]>0 else -1))
    wr=GR*M-fd*(np.linalg.norm(kb-h0)*.80)+up*.034
    l1=np.linalg.norm(P0[j('Forearm')]-P0[j('UpperArm')]);l2=np.linalg.norm(h0-P0[j('Forearm')]);el=ik(sh,wr,l1,l2,np.array([.75*k,-1.,-.15]))
    R[j('UpperArm')]=swing(P0[j('Forearm')]-P0[j('UpperArm')],el-sh);P[j('UpperArm')]=sh
    sw=swing(h0-P0[j('Forearm')],wr-el);ax=nrm(wr-el);rel=RH@sw.T;tw=math.atan2((rel[2,1]-rel[1,2])*ax[0]+(rel[0,2]-rel[2,0])*ax[1]+(rel[1,0]-rel[0,1])*ax[2],np.trace(rel)-1)
    R[j('Forearm')]=rot(ax,tw*.5)@sw;P[j('Forearm')]=el;R[j('Hand')]=RH;P[j('Hand')]=wr
    # fingers close around the grip
    cur=nrm(-np.cross(fd,-up));cx=nrm(np.cross(fd,-up))
    for q in(1,2,3,4):
        p=j('Hand');A=0
        for n,ang in((f'Finger{q}',66),(f'Finger{q}1',88),(f'Finger{q}2',52)):
            i=ix.get(s+' '+n)
            if i is None:break
            A+=D(ang);P[i]=P[p]+R[p]@(P0[i]-P0[p]);R[i]=rot(cx,A)@RH;p=i
    p=j('Hand')
    for n,ang,tx in(('Finger0',-26,.35),('Finger01',14,.5),('Finger02',30,.5)):
        i=ix.get(s+' '+n)
        if i is None:break
        P[i]=P[p]+R[p]@(P0[i]-P0[p]);R[i]=rot(nrm(cx*1.+np.array([0,0,0])),D(ang))@R[p];p=i
for i in range(len(BN)):   # everything else follows its parent
    if R[i] is None:
        p=PAR[i]
        if p<0 or R[p] is None:R[i]=np.eye(3) if p<0 else R[p];P[i]=P0[i]
        else:R[i]=R[p];P[i]=P[p]+R[p]@(P0[i]-P0[p])
RR=np.array(R);PP=np.array(P)
Q=np.einsum('vb,bvk->vk',W,np.stack([(V-P0[b])@RR[b].T+PP[b] for b in range(len(BN))]))
hd=ix['Head'];inv=lambda p:(p-PP[hd])@RR[hd]+P0[hd]
print('shoulder',PP[ix['L UpperArm']].round(3),'elbow',PP[ix['L Forearm']].round(3),'wrist',PP[ix['L Hand']].round(3),'knee',PP[ix['L Calf']].round(3),'head',PP[hd].round(3))
pickle.dump(dict(V=Q,TV=TV,TU=TU,TM=TM,W=W,BN=BN,P=PP,R=RR,rest=V,P0=P0),open('rider2.pkl','wb'))
h=[ix[b] for b in BN if b=='Head' or PAR[ix[b]]==ix['Head'] or 'Jaw' in b or 'Lip' in b];w=W[:,h].sum(1)>.6;print('head box rest',V[w].min(0).round(3),V[w].max(0).round(3),'posed',Q[w].min(0).round(3),Q[w].max(0).round(3))

# ---- the helmet: an open-face shell sized to this head, with lining, edge trim, short peak and chin strap
hd=ix['Head'];CC=np.array([0,1.700,.028]);HV=[];HF=[];HM=[];cnt=0
def part(fn,lo,hi,st,m,tris):
    global cnt
    S_=Sd(lo,hi,st);fn(S_);v,f,_,_=measure.marching_cubes(S_.d,0,spacing=(st,)*3);v=v+np.array(lo);T_=trimesh.Trimesh(v,f);T_=trimesh.util.concatenate([c for c in T_.split(only_watertight=False) if len(c.faces)>60]);v,f=np.asarray(T_.vertices,np.float32),np.asarray(T_.faces)
    if tris<len(f):v,f=_fs.simplify(v,f,1-tris/len(f))
    if trimesh.Trimesh(v,f,process=False).volume<0:f=f[:,::-1]
    HV.append(v);HF.append(f+cnt);HM.append(np.full(len(f),m));cnt+=len(v)
def openings(S,g=0.):
    # the face opening: from the brow down, and forward of the ears; the lower edge rises to the nape
    top=S.Y-(CC[1]+.040-g)+(S.Z-CC[2])*.06;face=np.maximum(top,-(S.Z-(CC[2]+.030+g)-(S.Y-CC[1])*.12));low=S.Y-(CC[1]-.098+g)-np.clip(-(S.Z-CC[2]+.03),0,1)*.22
    return face,low
def sm(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def shell(o,i,g):
    def fn(S):
        r=lambda q:S.ell(tuple(CC+np.array([0,.012,-.004])),(.104+q,.122+q,.132+q));a=r(o);b=r(i);d=np.maximum(a,-b);fa,lo=openings(S,g);d=-sm(-d,fa,.006);d=-sm(-d,lo,.006);S.d=np.minimum(S.d,d)
    return fn
part(shell(.022,.010,0),(-.15,1.55,-.16),(.15,1.87,.20),.005,11,3000)
part(shell(.0125,-.004,-.004),(-.15,1.55,-.16),(.15,1.87,.20),.006,13,1100)
def trim(S):
    r=S.ell(tuple(CC+np.array([0,.012,-.004])),(.104+.021,.122+.021,.132+.021));fa,lo=openings(S);e=np.maximum(-fa,-lo);S.d=np.minimum(S.d,np.sqrt(np.square(np.abs(r+.004))+np.square(np.abs(np.minimum(np.abs(fa)+1*(lo<0)*np.abs(lo),np.abs(lo)+1*(fa<0)*np.abs(fa)))))-.0068)
part(trim,(-.15,1.55,-.16),(.15,1.87,.20),.004,2,1500)
def peak(S):
    a=S.ell((0,CC[1]+.030,CC[2]+.118),(.098,.030,.088));b=S.ell((0,CC[1]+.018,CC[2]+.112),(.100,.032,.092));d=np.maximum(a,-b);d=np.maximum(d,-(S.Z-(CC[2]+.112)));S.d=np.minimum(S.d,d)
part(peak,(-.12,1.68,.10),(.12,1.79,.26),.004,2,700)
def strap(S):
    pts=[(.093*np.sin(t),CC[1]-.085-.052*np.cos(t)**2*1.0,CC[2]+.030+.028*np.cos(t)) for t in np.linspace(-math.pi/2,math.pi/2,13)]
    for a,b in zip(pts[:-1],pts[1:]):S.put(S.cap(a,b,.0062,.0062),.002)
part(strap,(-.12,1.52,-.02),(.12,1.66,.14),.004,2,500)
v=np.vstack(HV);D_=dict(HR=v,HV=(v-P0[hd])@RR[hd].T+PP[hd],HF=np.vstack(HF),HM=np.concatenate(HM))
# hair and skull under the shell are never seen
q=(V-CC-np.array([0,.012,-.004]))/np.array([.104+.012,.122+.012,.132+.012]);ins=((q**2).sum(1)<1.0)|(V[:,1]>CC[1]+.05);seen=(V[:,2]>CC[2]+.026+(V[:,1]-CC[1])*.12)&(V[:,1]<CC[1]+.046);hid=ins&~seen&(V[:,1]>CC[1]-.085)
keep=~((TM>=1)&hid[TV].all(1))&(TM<2)
pickle.dump(dict(V=Q,TV=TV[keep],TU=TU[keep],TM=TM[keep],W=W,BN=BN,P=PP,R=RR,rest=V,P0=P0,**D_),open('rider2.pkl','wb'));print('tris',keep.sum(),'helmet',len(D_['HF']))
