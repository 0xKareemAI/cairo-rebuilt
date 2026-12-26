# raises the last stretch of ramps that reach the main deck too low (list from q4.js): python3 lift_ramps.py /tmp/steps.json
import json,sys,numpy as np
S='site/';C=[]
for r in json.load(open(sys.argv[1])):
    P=np.array(r['p']);L=min(r['s'],max(32,r['d']*30));n=len(P);s=np.arange(n)*.5;t=np.clip((s-(r['s']-L))/L,0,1);f=t*t*(3-2*t)*(r['d']-.04)
    R=np.array(r['rest'][:30]);sl=(P[-1,2]-P[-9,2])/4;Rz=P[-1,2]+sl*.5*np.arange(1,len(R)+1)
    C.append((np.vstack([P[:,:2],R]),np.r_[P[:,2],Rz],np.r_[f,np.full(len(R),r['d']-.04)],P[:,:2].min(0)-12,P[:,:2].max(0)+12,r['d']))
def lift(x,y,z,th=5.6):
    b=0
    for XY,Z,F,lo,hi,d in C:
        if x<lo[0]-6 or y<lo[1]-6 or x>hi[0]+6 or y>hi[1]+6:continue
        q=np.hypot(XY[:,0]-x,XY[:,1]-y);i=int(q.argmin())
        if q[i]<th and abs(Z[i]-z)<min(.45,d*.55):b=max(b,F[i])
    return b
for lf in('layers','giza_layers','fill_layers'):
    J=json.load(open(S+lf+'.json'));D=next(r[1] for r in J if r[0]=='bridges');c=0
    for key,o,n,zs,th in(('s',5,7,(2,5),1.2),('r',1,5,(2,3),5.2),('m',2,4,(2,),3)):
        for k,r in enumerate(D[key]):
            P=np.cumsum(np.array(r[o:],float).reshape(-1,n),0);ch=False
            for p in P:
                b=lift(p[0]/100,p[1]/100,p[2]/100,th)
                if b>.01:
                    ch=True;solid=key!='s' and p[3]<0 or key=='s' and p[5]<0
                    p[2]+=round(b*100)
                    if len(zs)>1 and not solid:p[zs[1]]+=round(b*100)
            if ch:c+=1;q=np.round(P).astype(int);D[key][k]=list(r[:o])+np.vstack([q[:1],np.diff(q,axis=0)]).ravel().tolist()
    for key,zi in(('l',(3,)),):
        for r in D[key]:
            b=lift(r[1]/100,r[2]/100,r[3]/100,5)
            if b>.01:r[3]+=round(b*100)
    print(lf,'records',c);json.dump(J,open(S+lf+'.json','w'),separators=(',',':'),ensure_ascii=False)
for f in('streets','giza_streets','fill_streets'):
    J=json.load(open(S+f+'.json'));c=0
    for r in J:
        if not r[3] or r[0]<1:continue
        p=r[4]
        for i in range(0,len(p)-2,3):
            b=lift(p[i]/10,p[i+1]/10,p[i+2]/10,1.0)
            if b>.03:p[i+2]=round(p[i+2]+b*10,1) if isinstance(p[i+2],float) else round(p[i+2]+b*10);c+=1
    print(f,c);json.dump(J,open(S+f+'.json','w'),separators=(',',':'),ensure_ascii=False)
