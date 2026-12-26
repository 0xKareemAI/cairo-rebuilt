# removes the short pieces of parapet and median that run across a ramp's own carriageway: python3 cut_rails.py
import json,numpy as np,math,collections
S='site/';F={'layers':'streets','giza_layers':'giza_streets','fill_layers':'fill_streets'}
G=collections.defaultdict(list)
for f in F.values():
    for r in json.load(open(S+f+'.json')):
        if not r[3] or r[0]<1 or r[1]<45:continue
        p=np.array(r[4],float).reshape(-1,3)/10
        for a,b in zip(p[:-1],p[1:]):
            l=math.hypot(*(b-a)[:2]);n=max(1,int(l/.5))
            for i in range(n):q=a+(b-a)*i/n;u=(b-a)[:2]/max(l,1e-6);G[int(q[0]//3),int(q[1]//3)].append((q[0],q[1],q[2],u[0],u[1]))
def on(x,y,z,tx,ty,R):
    for i in(-1,0,1):
        for j in(-1,0,1):
            for a,b,c,ux,uy in G.get((int(x//3)+i,int(y//3)+j),()):
                if abs(c-z)<1.35 and math.hypot(a-x,b-y)<R:return True
    return False
tot=0
for lf in F:
    J=json.load(open(S+lf+'.json'));rows=J if isinstance(J,list) else None
    D=next(r[1] for r in J if r[0]=='bridges')
    for key,o,n,zc in(('r',1,5,2),('m',2,4,2)):
        out=[];cutn=0
        for r in D[key]:
            P=np.cumsum(np.array(r[o:],float).reshape(-1,n),0);Q=[];s=[]   # resample finely only to look
            keep=[];cur=[P[0]];any_=False
            for a,b in zip(P[:-1],P[1:]):
                l=math.hypot(*(b-a)[:2])/100;m=max(1,int(math.ceil(l/.4)));t=(b-a)[:2]/max(l*100,1e-6)
                bad=[on(*( (a+(b-a)*(i+.5)/m)[:2]/100),(a+(b-a)*(i+.5)/m)[zc]/100,t[0],t[1],1.7) for i in range(m)]
                if not any(bad):cur.append(b);continue
                any_=True
                for i in range(m):
                    e=a+(b-a)*(i+1)/m
                    if bad[i]:
                        if len(cur)>1:keep.append(cur)
                        cur=[e]
                    else:
                        if len(cur)>1 and i and not bad[i-1] and cur[-1] is not a and len(cur)>2 and False:pass
                        cur.append(e)
            if len(cur)>1:keep.append(cur)
            if not any_:out.append(r);continue
            cutn+=1
            for c in keep:
                c=np.round(np.array(c)).astype(int)
                if np.hypot(*np.diff(c[:,:2],axis=0).T).sum()<60:continue
                d=np.vstack([c[:1],np.diff(c,axis=0)]);out.append(list(r[:o])+d.ravel().tolist())
        print(lf,key,len(D[key]),'touched',cutn,'->',len(out));D[key]=out
    json.dump(J,open(S+lf+'.json','w'),separators=(',',':'),ensure_ascii=False)
