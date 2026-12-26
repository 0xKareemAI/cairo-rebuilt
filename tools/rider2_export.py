# writes site/rider.json and rider(.webp,_s.webp,_n.webp,_ns.webp), and takes the old rider out of site/bike.json
import pickle,json,base64,gzip,struct,math,numpy as np
from PIL import Image
D=pickle.load(open('rider2.pkl','rb'));BN=D['BN'];ix={b:i for i,b in enumerate(BN)};W=D['W'];V=D['V'];R0=D['rest'];TV,TU,TM=D['TV'],D['TU'],D['TM']
def smooth(v,f):
    p=np.round(v,4);_,w=np.unique(p,axis=0,return_inverse=True);w=w.ravel();n=np.zeros((w.max()+1,3));c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for j in range(3):np.add.at(n,w[f[:,j]],c)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);return n[w]
Nv=smooth(V,TV)
arm=[i for i,b in enumerate(BN) if any(k in b for k in('UpperArm','Forearm','Hand','Finger'))];head=[i for i,b in enumerate(BN) if b=='Head' or any(k in b for k in('Eye','Jaw','Lip','Tongue','Mouth','Masseter','Caninus','Cheek','brow','Nose','lip'))]
legs=[i for i,b in enumerate(BN) if any(k in b for k in('Thigh','Calf','Foot','Toe'))]
A=W[:,arm].sum(1);sh=D['P'][ix['L UpperArm']];wr=D['P'][ix['L Hand']];q=V.copy();q[:,0]=abs(q[:,0]);t=np.clip(((q-sh)@(wr-sh))/((wr-sh)@(wr-sh)),0,1);st=A*np.where(t>=1,1,t*t*(3-2*t))
hw=np.clip(W[:,head].sum(1)+.45*W[:,ix['Neck']],0,1)
rest=R0;jk=(1-np.clip(W[:,legs].sum(1)*1.4,0,1))*(1-hw);fl=jk*np.clip((1.16-rest[:,1])/.30,0,1)+A*np.clip(np.sin(np.pi*np.clip(t,0,1)),0,1)*.45
# corners: one per vertex and texture place; body on the left half of the picture, head on the right
uv=TU.reshape(-1,2).copy();mt=np.repeat(TM,3);uv=np.clip(uv%1.0000001,0,1);uv[:,0]=uv[:,0]*.5+np.where(mt==1,.5,0);key=np.c_[TV.reshape(-1),np.round(uv*8192).astype(int)];_,fi,iv=np.unique(key,axis=0,return_index=True,return_inverse=True);iv=iv.ravel()
vi=TV.reshape(-1)[fi];F=iv.reshape(-1,3);PV=V[vi];PN=Nv[vi];U=uv[fi];print('rider',len(PV),len(F))
HV,HF,HM=D['HV'],D['HF'],D['HM']
import bike as BK
g=BK.G();c=0
for m in np.unique(HM):
    f=HF[HM==m];u,i=np.unique(f,return_inverse=True);g.add(HV[u],i.reshape(-1,3),int(m))
hv,hn,hm,hf=BK.finish(g,50)
exec(open('export.py').read().split('def split')[0])
B0=pickle.load(open('bike.pkl','rb'))[0];Vs=[PV,hv];Ns=[PN,hn];Fs=[F,hf+len(PV)];n=len(PV)+len(hv)
for k in('body','steer'):v,nn,m,f=B0[k];Vs.append(v);Ns.append(nn);Fs.append(f+n);n+=len(v)
ao=bake(np.vstack(Vs)*20,np.vstack(Ns),np.vstack(Fs),rays=90,R=9.);a1=ao[:len(PV)];a2=ao[len(PV):len(PV)+len(hv)]
sc=2.1/32000;pad=lambda x:x+b'\0'*(-len(x)%4)
def pack(P,N,c4,F,uv=None):
    q=np.zeros((len(P),4),'<i2');q[:,:3]=np.round(P/sc);b=np.zeros((len(P),4),np.int8);b[:,:3]=np.round(N*127);x=q.tobytes()+b.tobytes()+c4.astype(np.uint8).tobytes()
    if uv is not None:x+=np.round(uv*65535).astype('<u2').tobytes()
    return pad(x+F.astype('<u2').tobytes())
c1=np.c_[st[vi]*255,a1*255,hw[vi]*255,np.clip(fl[vi],0,1)*255].round();c2=np.c_[hm,a2*255,np.zeros(len(hv)),np.full(len(hv),255)].round()
x1=pack(PV,PN,c1,F,U);x2=pack(hv,hn,c2,hf);H=dict(scale=sc,neck=D['P'][ix['Neck']].tolist(),rider=[0,len(PV),F.size],helm=[len(x1),len(hv),hf.size]);h=json.dumps(H).encode();h+=b' '*(-len(h)%4)
json.dump(dict(b64=base64.b64encode(gzip.compress(struct.pack('<I',len(h))+h+x1+x2,9)).decode()),open('site/rider.json','w'))
# the bike without its old rider
r=json.load(open('site/bike.json'));b=gzip.decompress(base64.b64decode(r['b64']));n=struct.unpack('<I',b[:4])[0];Hb=json.loads(b[4:4+n]);X=b[4+n:]
if 'rider' in Hb['parts']:
    P={};O=b''
    for k,(o,nv,ni) in Hb['parts'].items():
        if k=='rider':continue
        L=nv*16+ni*2;P[k]=[len(O),nv,ni];O+=pad(X[o:o+L])
    Hb['parts']=P;h=json.dumps(Hb).encode();h+=b' '*(-len(h)%4);json.dump(dict(b64=base64.b64encode(gzip.compress(struct.pack('<I',len(h))+h+O,9)).decode()),open('site/bike.json','w'))
# pictures
T='./work/assets/rb/Assets/Avatars/Adults/Male_Adult_07/Textures/';L_=lambda p:np.asarray(Image.open(p).convert('RGB').resize((1024,1024),Image.LANCZOS)).astype(np.float32)/255
bc,hc=L_(T+'m013_body_color.tga'),L_(T+'m013_head_color.tga');tan=np.array([.90,.88,.88]);hc*=np.where((hc.max(2,keepdims=True)>.35),tan,1)
yy,xx=np.mgrid[0:1024,0:1024]/1024;skin=((yy>.83)&((xx<.24)|(xx>.75)))[...,None];bc=np.where(skin,bc*tan,bc)
col=np.concatenate([bc,hc],1);nb,nh=L_('/tmp/m013_body_normal.tga'),L_('/tmp/m013_head_normal.tga');sp=L_('/tmp/m013_body_specular.tga').mean(2);nn=np.concatenate([nb,nh],1);nn[...,2]=np.concatenate([1-.55*np.clip(sp*1.6,0,1),np.full((1024,1024),.55,np.float32)],1)
im=lambda a:Image.fromarray((np.clip(a,0,1)*255).round().astype(np.uint8))
im(col).save('site/rider.webp',quality=86,method=6);im(col).resize((1024,512),Image.LANCZOS).save('site/rider_s.webp',quality=82,method=6);im(nn).save('site/rider_n.webp',quality=88,method=6);im(nn).resize((1024,512),Image.LANCZOS).save('site/rider_ns.webp',quality=84,method=6)
import os
for f in('rider.json','bike.json','rider.webp','rider_s.webp','rider_n.webp','rider_ns.webp'):print(f,os.path.getsize('site/'+f)>>10,'KB')
