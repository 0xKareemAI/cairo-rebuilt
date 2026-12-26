# Step 1 of fix_junctions.py: new heights for the main bridges. One linear programme for all of them: stay near the usual deck height, be equal where decks join,
# keep 5.9 m between decks that pass over each other and 5.6 m over streets, 6.5 % at most (more only where a ramp is too short, and then as little as possible).
from jn_data import *
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
import sys
def ground(S):
    gt,et=json.load(open(S+'giza_terrain.json')),json.load(open(S+'east_terrain.json'));(tx,ty,TR,TW,TH),HT=gt[0],gt[1];(ex,ey,ER,EW,EH),ET=et[0],et[1]
    def cell(H,W,i,j,u,v):
        k=j*W+i;A=H[k];D=H[k+W+1];return (A+(H[k+1]-A)*u+(D-H[k+1])*v if u>v else A+(H[k+W]-A)*v+(D-H[k+W])*u)/10
    def gy(x,y):
        if x>ex and y<ey+ER*(EH-1):
            a=(x-ex)/ER;b=(y-ey)/ER;return cell(ET,EW,int(a),int(b),a%1,b%1) if a>=0 and b>=0 and a<EW-1 and b<EH-1 else 0.
        a=(x-tx)/TR;b=(y-ty)/TR;return 0. if a<0 or b<0 or a>=TW-1 or b>=TH-1 else cell(HT,TW,int(a),int(b),a%1,b%1)
    return gy
NEED=6.05;STREET=5.65;DUP={('streets',9327)}         # the same carriageway of the 15 May bridge was there twice
FREE=[(1361,-124),(1361,-118),(-1488,-30),(-1486,-27),(-3230,1323)]     # nodes that the map keeps on the deck, not on the street
# two ramps stopped in the air where the street data was cut off; the map carries them on like this
MORE=[((-2424,1525),[(-2424,1525),(-2420,1534),(-2419,1544),(-2421,1560),(-2453,1679),(-2454,1695)],75,'fill_streets',4.),((-3297,1492),[(-3296.8,1491.7),(-3510,1661)],100,'fill_streets',4.)]
EXT={(-1381,64):60,(-2099,-19):75,(-2095,-78):80,(-2556,1505):75,(-2402,1464):45,(-2540,1420):45,(-1477,935):25,(-1359,-186):25}   # ramps too short to climb: they start further back along their own street
near=lambda q,l,r=1.6:next((k for k in l if math.dist(q,k)<r),None)
def dens(p,s):
    o=[p[0]]
    for a,b in zip(p,p[1:]):
        n=max(1,math.ceil(np.hypot(*(b-a))/s));o+=[a+(b-a)*i/n for i in range(1,n+1)]
    return np.array(o)
def levels(S):
    E,G,J,rows=load(S);gy=ground(S);E=[e for e in E if (e.f,e.i) not in DUP]
    for e in E:
        # west of Sphinx square the axis is a road of its own, not one of the Nile bridges
        e.sel=bool(e.main) and e.main!='Qasr el-Nil'
    gn=collections.defaultdict(list)
    for g in G:
        for w in(0,1):gn[nk(g.p[-w])].append((g,w))
    new=[];gone=[];cut={}
    # the 3 m stub between two decks at the Gezira club ramp is deck too
    for g in G:
        if g.c==1 and near(g.p[0],FREE) and near(g.p[-1],FREE):
            e=Ed();e.__dict__.update(g.__dict__);e.br=1;e.z=np.full(len(g.p),6.);e.nm='';e.lay=1;e.main='6 October';e.sel=True;e.ext=1;e.gi=g;E.append(e);gone.append(g)
    for (x,y),need in EXT.items():
        if not need:continue
        k=next((k for k in gn if math.dist((k[0]/2,k[1]/2),(x,y))<1.6),None)
        if k is None:print('no street for',x,y);continue
        g,w=next(((g,w) for g,w in gn[k] if g.c>0),(None,0));q=g.p[::-1] if w else g.p;c=Ln(q);t=min(need,c[-1]-12)
        if t<15:print('street too short',x,y,c[-1]);continue
        P=np.array([np.interp(t,c,q[:,0]),np.interp(t,c,q[:,1])]).round(1);a=np.array([v for v,s in zip(q,c) if s<t-1.5]+[P]);b=np.array([P]+[v for v,s in zip(q,c) if s>t+1.5])
        r=next(e for e in E if nk(e.p[0])==k or nk(e.p[-1])==k);e=Ed();e.f=g.f;e.i=-1;e.c=g.c;e.w=r.w;e.ow=g.ow;e.br=1;e.p=a[::-1] if w else a;e.z=np.zeros(len(a))+.06;e.nm='';e.lay=1;e.main=r.main;e.sel=True;e.ext=1;E.append(e)
        cut[g.f,g.i]=b[::-1] if w else b;g.p=cut[g.f,g.i]
    add=[]
    for q0,q,t,f,wd in MORE:
        r,w=next((e,w) for e in E for w in(0,1) if math.dist(e.p[-w],q0)<1.6);q=np.array(q,float);q[0]=r.p[-w];c=Ln(q);P=np.array([np.interp(t,c,q[:,0]),np.interp(t,c,q[:,1])]).round(1)
        a=np.array([v for v,s in zip(q,c) if s<t-1.5]+[P]);b=np.array([P]+[v for v,s in zip(q,c) if s>t+1.5]);fw=r.ow if w else -r.ow
        e=Ed();e.f=f;e.i=-1;e.c=3;e.w=r.w;e.ow=fw;e.br=1;e.p=a;e.z=np.zeros(len(a))+.06;e.nm='';e.lay=1;e.main=r.main;e.sel=True;e.ext=1;E.append(e)
        g=Ed();g.f=f;g.i=-1;g.c=3;g.w=wd;g.ow=fw;g.br=0;g.p=b;g.z=None;G.append(g);add.append(g)
    # on Abbas bridge an earlier pass had pushed the two carriageways apart in zigzags; they go back to the mapped lines
    raw={}
    for f in SF:
        for r in json.load(open(RAW+f+'.json')):
            if r[3] and r[0]>0:
                q=np.array(r[4],float).reshape(-1,3)[:,:2]/10;raw[f,nk(q[0]),nk(q[-1])]=q
    for e in E:
        if e.main=='Abbas' and (e.f,nk(e.p[0]),nk(e.p[-1])) in raw:
            q=raw[e.f,nk(e.p[0]),nk(e.p[-1])].copy();c0,c1=Ln(e.p),Ln(q);e.po,e.zo_=e.p,e.z;e.z=np.interp(c1/c1[-1],c0/c0[-1],e.z);e.p=q
    for e in E:       # a line that doubles back on itself is straightened
        k=1
        while e.sel and k<len(e.p)-1:
            a,b=e.p[k]-e.p[k-1],e.p[k+1]-e.p[k]
            if a@b<-.3*np.hypot(*a)*np.hypot(*b):e.po,e.zo_=getattr(e,'po',e.p),getattr(e,'zo_',e.z);e.p=np.delete(e.p,k,0);e.z=np.delete(e.z,k);print('  straightened',e.f[0],e.i);k=max(1,k-1)
            else:k+=1
    for k,e in enumerate(E):e.k=k
    J=collections.defaultdict(list)
    for e in E:
        for w in(0,1):J[nk(e.p[-w])].append((e,w))
    gn=collections.defaultdict(list)
    for g in G:
        if g in gone:continue
        for w in(0,1):gn[nk(g.p[-w])].append(g)
    sel=[e for e in E if e.sel]
    # streets that touch a node which is up on the deck pass below it instead: their common end moves aside a little
    moved={}
    for k in list(gn):
        if J.get(k) and near((k[0]/2,k[1]/2),FREE):
            for g in gn[k]:
                w=0 if nk(g.p[0])==k else 1;d=g.p[1]-g.p[0] if not w else g.p[-2]-g.p[-1]
                if k not in moved:moved[k]=g.p[-w]+np.array([1.3,0.])
                g.p=g.p.copy();g.p[-w]=moved[k];cut[g.f,g.i]=g.p
    # ---- samples and joints
    ids={};xy=[];tgt=[];fix={}
    def node(k,q):
        if k not in ids:ids[k]=len(xy);xy.append(q)
        return ids[k]
    for e in sel:
        e.d=dens(e.p,4.);n=len(e.d);e.K=[node(nk(e.d[0]),e.d[0])]+[node((e.k,j),e.d[j]) for j in range(1,n-1)]+[node(nk(e.d[-1]),e.d[-1])]
        e.zo=np.interp(Ln(e.d),Ln(e.p),e.z)
    n=len(xy);g=np.array([gy(*q) for q in xy]);own=[None]*n;tgt=np.full(n,6.75);wt=np.full(n,.02)
    wide=lambda e:e.w>=8.5 or any(s in e.nm for s in('أكتوبر','مايو'))
    for e in sel:
        for i,k in enumerate(e.K):
            big=wide(e);tgt[k]=6.75 if not big else max(6.75,min(8.3,e.zo[i]) if e.lay>1 and e.main!='Azhar' else 6.75);wt[k]=max(wt[k],.10 if big else .02)
    for e in sel:       # bridges that are low on purpose keep their heights as they are
        if e.main in('Al-Galaa','University','Abbas'):
            for k,z in zip(e.K,e.zo):tgt[k]=z;wt[k]=.6
    A=set()
    for k,l in J.items():
        if k not in ids:continue
        q=xy[ids[k]]
        if (gn.get(k) and not near(q,FREE)):fix[ids[k]]=g[ids[k]]+.06;A.add(k)
        for e,w in l:
            if not e.sel:fix[ids[k]]=e.z[-w]
    for e in sel:
        for w in(0,1):
            if len(J[nk(e.p[-w])])==1 and ids[nk(e.p[-w])] not in fix:fix[ids[nk(e.p[-w])]]=e.zo[-w]
    LSn=[LineString(e.p) for e in E];T=STRtree(LSn)
    # ---- which pairs are one surface, which pass over each other
    eq=[];over=[];pairs=[]
    for e in sel:
        L=LSn[e.k]
        for j in T.query(L,'dwithin',distance=(e.w+14)/2):
            o=E[j]
            if o is e or not o.sel:continue
            X=L.buffer(e.w/2+.2,cap_style='flat').intersection(LSn[j].buffer(o.w/2+.2,cap_style='flat'))
            if X.area<2:continue
            ce,co=Ln(e.d),Ln(o.d);share=[(0. if w==0 else ce[-1]) for w in(0,1) for v in(0,1) if nk(e.p[-w])==nk(o.p[-v])]
            pt=shapely.points(e.d);D=(e.w+o.w)/2-shapely.distance(pt,LSn[j]);t=shapely.line_locate_point(LSn[j],pt);dz=e.zo-np.interp(t,Ln(o.p),o.z)
            az={e.i,o.i}&{3223,3224,3218,13087};ab={e.i,o.i}&{143,3051,3749,9977,6213,6214};azh=bool(az and ab and e.f==o.f=='streets')
            small=(e.w,LSn[e.k].length,-e.k)<(o.w,LSn[j].length,-o.k)
            for g_ in getattr(X,'geoms',[X]):
                if g_.area<1:continue
                I=[i for i in range(len(e.d)) if g_.distance(pt[i])<max(3.,D[i]*0+(e.w/2+.5))]
                if not I:continue
                ss=[s0 for s0 in share if min(abs(ce[I]-s0))<5]
                m=I[int(np.argmax(D[I]))];u=e.d[min(m+1,len(e.d)-1)]-e.d[max(m-1,0)];mo=int(np.argmin(np.hypot(*(o.d-e.d[m]).T)));v=o.d[min(mo+1,len(o.d)-1)]-o.d[max(mo-1,0)];cosa=abs(u@v)/np.hypot(*u)/np.hypot(*v);deep=D[I].max()
                if ss:kind='join'
                elif azh or cosa<.88 or (abs(dz[I]).min()>=4 and deep>=1.5):kind='over'
                elif deep>=1.5 and abs(dz[I]).min()<1.5:kind='join'
                else:kind='side'
                if small:pairs.append((e,o,kind,g_))
                if kind=='over':
                    up=(e.i in(143,3051,3749,9977,6213,6214)) if azh else dz[m]>0
                    if up:
                        for i in I:
                            mm=int(np.argmin(np.hypot(*(o.d-e.d[i]).T)))
                            if np.hypot(*(o.d[mm]-e.d[i]))<(e.w+o.w)/2+2:over.append((e.K[i],o.K[mm]))
                elif kind=='join' and small:
                    if ss:
                        ok=set()
                        for s0 in ss:
                            for i in sorted(range(len(e.d)),key=lambda i:abs(ce[i]-s0)):
                                if D[i]<-.35 or abs(ce[i]-s0)>45 and D[i]<1.5:break
                                ok.add(i)
                    else:ok={i for i in I if D[i]>1.}
                    for i in ok:
                        if e.K[i] in o.K or not(.05<t[i]<co[-1]-.05):continue
                        tt=float(LineString(o.d).project(pt[i]));mm=min(len(co)-2,max(0,int(np.searchsorted(co,tt,side='right')-1)));f=(tt-co[mm])/max(1e-6,co[mm+1]-co[mm]);eq.append((e.K[i],o.K[mm],o.K[mm+1],min(1,max(0,f))))
    GL=[LineString(q.p) for q in G if q not in gone];Gk=[q for q in G if q not in gone];GT=STRtree(GL);low=[]
    for e in sel:
        L=LSn[e.k]
        for j in GT.query(L,'intersects'):
            for q in shapely.get_coordinates(L.intersection(GL[j])):
                if min(np.hypot(*(e.p[0]-q)),np.hypot(*(e.p[-1]-q)))<2 and (nk(e.p[0]) in A or nk(e.p[-1]) in A):continue
                ce=Ln(e.d);foot=[0. if w==0 else ce[-1] for w in(0,1) if nk(e.p[-w]) in A]
                for i,p in enumerate(e.d):
                    if np.hypot(*(p-q))<Gk[j].w/2+1.5:low.append((e.K[i],g[e.K[i]]+min([STREET]+[.066*abs(ce[i]-f) for f in foot])))
    # ---- the programme: z, |z-t|, slope excess per piece, curvature, shortfall of each clearance
    seg=[(e,i) for e in sel for i in range(len(e.K)-1)];cur=[]
    for e in sel:cur+=[(e.K[i-1],e.K[i],e.K[i+1]) for i in range(1,len(e.K)-1)]
    for k,l in J.items():      # no kink where one deck runs on into the next
        if k in ids and k not in A:
            for a in range(len(l)):
                for b in range(a+1,len(l)):
                    (e,w),(o,v)=l[a],l[b]
                    if e.sel and o.sel and len(e.d)>1 and len(o.d)>1:
                        p=e.d[-1-w] if w else e.d[1];q=o.d[-1-v] if v else o.d[1];c=xy[ids[k]]
                        if (p-c)@(q-c)<-.8*np.hypot(*(p-c))*np.hypot(*(q-c)):cur.append((e.K[-2] if w else e.K[1],ids[k],o.K[-2] if v else o.K[1]))
    nS,nC,nO,nW=len(seg),len(cur),len(over),len(low);iT=n;iS=iT+n;iC=iS+nS;iO=iC+nC;iW=iO+nO;iX=iW+nW;iQ=iX+nS;N=iQ+len(eq)
    c=np.zeros(N);c[iT:iS]=wt;c[iS:iC]=16.;c[iX:iQ]=90.;c[iC:iO]=1.2;c[iO:iW]=300.;c[iW:iX]=2.;c[iQ:]=400.
    R,Cc,Vv,B=[],[],[],[];r=0
    def le(items,b):
        nonlocal r
        for k,v in items:R.append(r);Cc.append(k);Vv.append(v)
        B.append(b);r+=1
    for k in range(n):le([(k,1),(iT+k,-1)],tgt[k]);le([(k,-1),(iT+k,-1)],-tgt[k])
    xy_=np.array(xy)
    for m,(e,i) in enumerate(seg):
        l=max(.3,float(np.hypot(*(e.d[i+1]-e.d[i]))));a,b=e.K[i],e.K[i+1];mx=.05 if wide(e) else .065
        le([(a,1),(b,-1),(iS+m,-l),(iX+m,-l)],mx*l);le([(a,-1),(b,1),(iS+m,-l),(iX+m,-l)],mx*l)
    for m,(a,b,d) in enumerate(cur):
        l1=max(.5,np.hypot(*(xy_[b]-xy_[a])));l2=max(.5,np.hypot(*(xy_[d]-xy_[b])));it=[(a,1/l1),(b,-1/l1-1/l2),(d,1/l2)]
        le(it+[(iC+m,-1)],0);le([(k,-v) for k,v in it]+[(iC+m,-1)],0)
    for m,(a,b) in enumerate(over):le([(b,1),(a,-1),(iO+m,-1)],-NEED)
    for m,(a,z) in enumerate(low):le([(a,-1),(iW+m,-1)],-z)
    for m,(a,b,d,f) in enumerate(eq):le([(a,1),(b,-(1-f)),(d,-f),(iQ+m,-1)],0);le([(a,-1),(b,(1-f)),(d,f),(iQ+m,-1)],0)
    bd=[(fix[k],fix[k]) if k in fix else (g[k]+.0,None) for k in range(n)]+[(0,None)]*n+[(0,.022)]*nS+[(0,None)]*(N-iC)
    s=linprog(c,A_ub=coo_matrix((Vv,(R,Cc)),shape=(r,N)).tocsr(),b_ub=B,bounds=bd,method='highs');assert s.status==0,s.message
    z=s.x[:n]
    for e in sel:e.dz=z[e.K];e.g=g[e.K]
    print('points',n,'joined',len(eq),'over',len(over),'streets',len(low),'| short of deck clearance',int((s.x[iO:iW]>.05).sum()),'of street clearance',int((s.x[iW:iX]>.3).sum()),'unequal joints',int((s.x[iQ:]>.02).sum()))
    for m,(a,b) in enumerate(over):
        if s.x[iO+m]>.05:print('  deck clearance short',xy_[a].round(),round(s.x[iO+m],2))
    for m,(a,b,d,f) in enumerate(eq):
        if s.x[iQ+m]>.02:print('  unequal',xy_[a].round(),round(s.x[iQ+m],2))
    for m,(a,_) in enumerate(low):
        if s.x[iW+m]>.3:print('  low over street',xy_[a].round(),round(z[a]-g[a],1))
    for e in sel:
        l=np.maximum(.3,np.hypot(*np.diff(e.d,axis=0).T));sl=abs(np.diff(e.dz))/l
        if sl.max()>.068:print('  steep',e.main,e.f[0],e.i,f'{sl.max()*100:.1f} % at',e.d[int(sl.argmax())].round(),'length',round(l.sum()),'z',e.dz[0].round(1),e.dz[-1].round(1),'was',e.zo[0],e.zo[-1])
    return E,sel,G,J,gn,rows,cut,gone,pairs,gy,A,add
if __name__=='__main__':
    E,sel,*_=levels('/tmp/j/orig/')
    for e,o,k,X in _[6]:
        if k!='side' and not {nk(e.p[0]),nk(e.p[-1])}&{nk(o.p[0]),nk(o.p[-1])}:print(k,e.f[0],e.i,o.f[0],o.i,round(X.area),[round(v) for v in X.centroid.coords[0]])
    for e in sel:
        d=abs(e.dz-e.zo).max()
        if d>.6 and len(sys.argv)>1:print(e.f[0],e.i,e.main,'moved',round(d,1),'z',e.dz.min().round(1),e.dz.max().round(1))
