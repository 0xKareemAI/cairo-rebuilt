# second half of build_bridges.py: from solved centre lines to decks, railings, piers, lamps, stairs, gantries
# ---- footbridges: along a road deck they are its pavement; on their own they get stairs and steel sides
RT_=STRtree([LineString(e.d) for e in road]);RL=[LineString(e.d) for e in road];RC=[Ln(e.d) for e in road]
PAV=dict(Q=2.7,A=.95,B=1.6,R=.5,T=.45,F=.12)
def deckz(q,dist=1.5,zmin=-9):
    b=None
    for j in RT_.query(Point(q),'dwithin',distance=20):
        d=RL[j].distance(Point(q))
        if d<road[j].w/2+dist:
            z=float(np.interp(RL[j].project(Point(q)),RC[j],road[j].dz))
            if z>zmin and(b is None or z>b):b=z
    return b
bfn=collections.defaultdict(list)
for e in foot:
    e.d=dens(e.p,2.);e.at=[deckz(q,2.8) for q in e.d];e.g=np.array([gy(*q) for q in e.d]);e.own=sum(a is None or a-g<1. for a,g in zip(e.at,e.g))>.5*len(e.d)
    for q in(e.p[0],e.p[-1]):bfn[nk(q)].append(e)
Fz={};H=[];ad=collections.defaultdict(list);pos={}
for e in foot:      # a pavement drawn beyond the parapet comes back onto the deck
    if e.own:continue
    n=len(e.d)
    for i in range(1,n-1):
        b=None
        for j in RT_.query(Point(e.d[i]),'dwithin',distance=22):
            d=RL[j].distance(Point(e.d[i]))-road[j].w/2
            if b is None or d<b[0]:b=(d,j)
        if b is None:continue
        r=road[b[1]];pr=RL[b[1]].project(Point(e.d[i]));q=np.array(RL[b[1]].interpolate(pr).coords[0]);v=e.d[i]-q;l=np.hypot(*v)
        if l<.3 or pr<.5 or pr>RL[b[1]].length-.5:continue
        e.d[i]=q+v/l*(r.w/2+PAV[r.st]*.45)
for i,e in enumerate(foot):
    n=len(e.d);e.K=[nk(e.d[0])]+[('f',i,j) for j in range(1,n-1)]+[nk(e.d[-1])]
    for k,q in zip(e.K,e.d):pos[k]=q
    for a,b,p,q in zip(e.K,e.K[1:],e.d,e.d[1:]):
        l=float(np.hypot(*(p-q)));ad[a].append((b,l));ad[b].append((a,l))
    # how high must it be: over streets, over decks
    L=LineString(e.d);e.need=0
    for j in GT.query(L,'intersects'):
        if Gc[j].ext!=2 and Gc[j].w>3.6:e.need=max(e.need,5.6)
    if e.own:
        for a,g in zip(e.at,e.g):
            if a is not None and a-g<9:e.need=max(e.need,a-g+5.4 if a-g>.5 else 5.6)
    if e.need==0 and len(e.d)>60:e.need=5.6 if max(e.z-np.array([gy(*q) for q in e.p]))>5 else 1.
for e in foot:
    for k,a,g in zip(e.K,e.at,e.g):
        if not e.own and a is not None:Fz[k]=max(Fz.get(k,-9),a+.15)
for k in list(ad):
    if k in Fz:continue
    if len(k)==2 and gn.get(k):Fz[k]=gy(*pos[k])+.04
    elif len(k)==2 and bn.get(k):
        z=deckz(pos[k])
        if z is not None:Fz[k]=z+.15
comp=collections.defaultdict(float)
par={}
def fd(a):
    while par.setdefault(a,a)!=a:a=par[a]
    return a
for e in foot:
    if e.own:
        for a,b in zip(e.K,e.K[1:]):par[fd(a)]=fd(b)
for e in foot:
    if e.own:comp[fd(e.K[0])]=max(comp[fd(e.K[0])],e.need)
H=[(z,str(k),k) for k,z in Fz.items()];heapq.heapify(H);Z={}
top={k:gy(*pos[k])+max(1.2,comp.get(fd(k),0)) for k in pos}
while H:
    z,_,k=heapq.heappop(H)
    if k in Z:continue
    Z[k]=z
    for b,l in ad[k]:
        if b in Z or b in Fz:continue
        s=.56 if comp.get(fd(b),0)>2 else .09;t=top[b];heapq.heappush(H,(z+min(max(t-z,-s*l),s*l),str(b),b))
for e in foot:
    e.dz=np.array([Z.get(k,gy(*pos[k])+5.6) for k in e.K])
    # a deck cannot sink into a road deck it crosses
for e in foot:      # the cross path at the Tahrir end lies level with the street
    if all(QBOX[0]<q[0]<QBOX[2] and QBOX[1]<q[1]<QBOX[3] for q in e.p):e.own=False;e.dz=np.array([qz(q[0]) for q in e.d])
own=[e for e in foot if e.own];print('footbridges',len(own),'pavement pieces',len(foot)-len(own))
# ---- samples every 2 m along every deck
ST=2.;S=[];off=[]
for i,e in enumerate(road):
    c=RC[i];n=max(2,int(round(c[-1]/ST))+1);s=np.linspace(0,c[-1],n);x=np.interp(s,c,e.d[:,0]);y=np.interp(s,c,e.d[:,1]);z=np.interp(s,c,e.dz);g=np.array([gy(a,b) for a,b in zip(x,y)])
    ea=mates(e,0);eb=mates(e,1);P=np.c_[x,y];A=np.r_[[P[0]-tang(ea-P[0])*0+tang(ea-P[0])*2 if ea is not None else P[0]],P,[P[-1]+tang(eb-P[-1])*2 if eb is not None else P[-1]]]
    t=A[2:]-A[:-2];t/=np.maximum(1e-9,np.hypot(*t.T))[:,None];e.s=s;e.P=P;e.Z=z;e.gr=g;e.t=t;e.n=np.c_[-t[:,1],t[:,0]];e.N=n   # n points to the left
allP=np.concatenate([e.P for e in road]);allT=np.concatenate([e.t for e in road]);allN=np.concatenate([e.n for e in road]);allZ=np.concatenate([e.Z for e in road]);own_=np.concatenate([np.full(e.N,i) for i,e in enumerate(road)]);W_=np.array([e.w for e in road]);LEN=np.array([c[-1] for c in RC])
def look(Q,dist):
    a,b=RT_.query(shapely.points(Q),'dwithin',distance=dist);m=own_[a]!=b;a,b=a[m],b[m];pt=shapely.points(Q[a]);ln=np.array(RL,dtype=object)[b];d=shapely.distance(pt,ln);pr=shapely.line_locate_point(ln,pt);z=np.empty(len(a))
    for j in np.unique(b):
        k=b==j;z[k]=np.interp(pr[k],RC[j],road[j].dz)
    return a,b,d,pr,z
wat=[]
for f in LF:
    L={r[0]:r[1:] for r in J(f)}
    for k in('nile','pond'):
        if k in L and len(L[k])>1:
            xy=np.array(L[k][0],float).reshape(-1,2)/10;ix=np.array(L[k][1]).reshape(-1,3);wat+=[Polygon(t) for t in xy[ix]]
WT=STRtree(wat);inw=np.zeros(len(allP),bool);inw[WT.query(shapely.points(allP),'intersects')[0]]=True
state={}   # per side: 0 edge, 1 open (runs into another deck), 2 median, 3 nothing (level with the street)
reach={};mate={}
for sd in(1,-1):
    off=allP+allN*sd*(W_[own_]/2+.12)[:,None];a,b,d,pr,z=look(off,9.);op=(d<W_[b]/2+.05)&(abs(z-allZ[a])<.8);st=np.zeros(len(allP),int);st[a[op]]=1
    a,b,d,pr,z=look(allP,18.);ln=np.array(RL,dtype=object)[b];q0=shapely.get_coordinates(shapely.line_interpolate_point(ln,np.maximum(pr-.6,0)));q1=shapely.get_coordinates(shapely.line_interpolate_point(ln,np.minimum(pr+.6,LEN[b])));u=q1-q0;u/=np.maximum(1e-9,np.hypot(*u.T))[:,None];cp=shapely.get_coordinates(shapely.line_interpolate_point(ln,pr))
    lat=((cp-allP[a])*allN[a]).sum(1)*sd;gap=d-W_[own_[a]]/2-W_[b]/2;ok=(abs((u*allT[a]).sum(1))>.96)&(lat>.9*d)&(gap<3.4)&(gap>-.6)&(abs(z-allZ[a])<.9);r=W_[own_]/2+0;mt=np.full(len(allP),-1);best=np.full(len(allP),1e9)
    for i in np.where(ok)[0]:
        k=a[i]
        if st[k]!=1 and d[i]<best[k]:best[k]=d[i];st[k]=2;mt[k]=b[i];r[k]=W_[own_[k]]/2+gap[i]/2
    state[sd]=st;reach[sd]=r;mate[sd]=mt
off=0
def runs(a):
    o=[];i=0
    while i<len(a):
        j=i
        while j+1<len(a) and a[j+1]==a[i]:j+=1
        o.append((i,j,a[i]));i=j+1
    return o
for e in road:
    e.S={};e.R={};e.M={};e.wet=inw[off:off+e.N]
    for sd in(1,-1):
        s=state[sd][off:off+e.N].copy();r=reach[sd][off:off+e.N].copy();m=mate[sd][off:off+e.N].copy()
        for i,j,v in runs(s):     # flicker shorter than 5 m follows its neighbours
            if (j-i)<2 and e.N>4:
                nb=s[i-1] if i>0 else s[j+1] if j+1<e.N else v
                if j+1<e.N and i>0 and s[j+1]!=s[i-1]:continue
                s[i:j+1]=nb
                if nb==2:src_=i-1 if i>0 else j+1;r[i:j+1]=r[src_];m[i:j+1]=m[src_]
        k=e.st;hg=e.Z-e.gr
        small=k=='T' and hg.max()<1.4
        for i in range(e.N):
            if s[i]==0:
                if k=='Q':
                    if not(QW<=e.P[i][0]<=QE):s[i]=3
                elif small:
                    if e.s[i]<1.4 or e.s[-1]-e.s[i]<1.4:s[i]=3
                elif hg[i]<.35 and not e.wet[i]:s[i]=3
            if s[i]==3 and k=='Q' and 0:pass
        if k!='Q' and not small:
            for i,j,v in runs(s):
                if v==0 and j-i<2:s[i:j+1]=3
        e.S[sd]=s;e.M[sd]=m;pv=PAV[k];r=np.where(s==0,e.w/2+pv,np.where(s==2,r,e.w/2));e.R[sd]=r
    off+=e.N
# buildings that lean on a viaduct: the kerb gets narrower there
def blds():
    for f in('buildings','giza_buildings'):
        for b in json.load(open(OUT+f+'.json')):yield b[0]/10,b[4][0]
    import glob
    for f in sorted(glob.glob(OUT+'fill_b*.json')):
        d=json.load(open(f));v=d['v'];i=0
        while i<len(v):
            h=v[i]/10;R=v[i+4];i+=5
            for r in range(R):
                k=v[i];i+=1;a=np.cumsum(np.array(v[i:i+2*k]).reshape(-1,2),axis=0);i+=2*k
                if r==0:yield h,a.ravel()
DB=STRtree(RL);hit=0;BP=[];BH=[]
bb=shapely.STRtree([l.buffer(9).envelope for l in RL])
for h,r in blds():
    a=np.array(r,float).reshape(-1,2)/10
    if len(bb.query(shapely.box(*a.min(0),*a.max(0)))):
        p=Polygon(a);p=p if p.is_valid else p.buffer(0)
        if not p.is_empty:BP.append(p);BH.append(h)
BTr=STRtree(BP);BH=np.array(BH);print('buildings near decks',len(BP));cut=0;inside=0
for e in road:
    for sd in(1,-1):
        a,b,=BTr.query(shapely.points(e.P+e.n*sd*(e.w/2)[...,None] if 0 else e.P+e.n*sd*e.w/2),'dwithin',distance=PAV[e.st]+.15)
        for i,j in zip(a,b):
            if e.S[sd][i]==0 and BH[j]+e.gr[i]>e.Z[i]-1.:
                d=BP[j].distance(Point(e.P[i]+e.n[i]*sd*e.w/2));e.R[sd][i]=min(e.R[sd][i],e.w/2+max(.18,d-.12));cut+=1;inside+=d==0
print('kerb narrowed beside a wall, samples',cut,'deck touching a building',inside)
# ---- thickness and whether the ramp is solid ground
Q_PIER=[QW+6+ (QE-QW-12)*k/8 for k in range(1,8)]
for e in road:
    hg=e.Z-e.gr;e.T=np.full(e.N,dict(Q=1.0,A=1.25,B=1.1,R=1.3,T=.6)[e.st])
    if e.w<7.5 and e.st in'AR':e.T[:]=1.05
    if e.st=='Q':
        x=e.P[:,0];d=np.min([abs(x-q) for q in Q_PIER+[QW,QE]],axis=0);e.T=.95+1.15*np.maximum(0,1-d/20)**2
    e.sol=(e.Z-e.T-e.gr<2.3)&~e.wet if e.st!='Q' else ~((e.P[:,0]>QW)&(e.P[:,0]<QE))
    if e.st=='T' and hg.max()<1.4:e.sol[:]=False
    for i,j,v in runs(e.sol):
        if j-i<2 and 0<i and j+1<e.N:e.sol[i:j+1]=not v
cm=lambda v:int(round(v*100))
def keepers(cols,tols,mx=24.,s=None):
    n=len(s);k=[0];i=0
    while i<n-1:
        j=min(n-1,i+1);b=j
        while j<n and s[j]-s[i]<=mx:
            t=(s[i:j+1]-s[i])/(s[j]-s[i]);ok=True
            for c,tl in zip(cols,tols):
                if np.max(np.abs(c[i:j+1]-(c[i]+(c[j]-c[i])*t)))>tl:ok=False;break
            if not ok:break
            b=j;j+=1
        k.append(b);i=b
    return k
delta=lambda rows:np.diff(np.array(rows,int),axis=0,prepend=np.zeros((1,len(rows[0])),int)).ravel().tolist()
SI='QABRTF';DATA={f:dict(s=[],r=[],m=[],p=[],l=[],x=[],g=[],t=[]) for f in SF}
edgeRuns=[];med=0
for ei,e in enumerate(road):
    D=DATA[e.f];hd=np.unwrap(np.arctan2(e.t[:,1],e.t[:,0]));cut=[0]+[j+1 for i,j,v in runs(e.sol) if j+1<e.N]+[e.N-1]
    # a strip lying completely inside a wider deck is not drawn
    cov=(e.S[1]==1)&(e.S[-1]==1)
    if cov.any():
        a,b,d,pr,z=(lambda q:q)(look_one(e,ei)) if 0 else (None,)*5
    for i0,i1 in zip(cut,cut[1:]):
        if i1<=i0:continue
        a=slice(i0,i1+1);solid=bool(e.sol[min(i0,e.N-1)]);K=keepers([e.P[a,0],e.P[a,1],e.Z[a],e.R[1][a],e.R[-1][a],e.T[a],hd[a]],[.05,.05,.035,.12,.12,.12,.03],s=e.s[a]);row=[(cm(e.P[i0+k,0]),cm(e.P[i0+k,1]),cm(e.Z[i0+k]),cm(e.R[1][i0+k]),cm(e.R[-1][i0+k]),cm(e.gr[i0+k]-.5) if solid else cm(e.Z[i0+k]-e.T[i0+k]),int(round(hd[i0+k]*1000))) for k in K]
        inn=int((e.S[1][a]==1).mean()>.5 or (e.S[-1][a]==1).mean()>.5);wet=int(e.wet[a].mean()>.5)
        D['s'].append([SI.index(e.st),cm(e.w),int(solid),(e.ow!=0)*1+inn*2+wet*4,cm(e.s[i0])]+delta(row))
        # end faces of solid ground
        for k,o in((i0,i0-1),(i1,i1)):
            pass
    for i,j,v in runs(e.sol):
        for k in((i,) if i>0 else ())+((j,) if j+1<e.N else ()):
            if v:
                L_=e.P[k]+e.n[k]*e.R[1][k];R_=e.P[k]-e.n[k]*e.R[-1][k];D['x'].append([cm(q) for q in(*L_,*R_,e.Z[k]-.05,e.gr[k]-.4)]+[int(i==k)])
    for sd in(1,-1):
        for i,j,v in runs(e.S[sd]):
            if v not in(0,2) or j-i<1:continue
            if v==2:
                m=int(collections.Counter(e.M[sd][i:j+1]).most_common(1)[0][0])
                if m<ei and road[m].st==e.st and m>=0:
                    continue
            a=slice(i,j+1);X=e.P[a]+e.n[a]*sd*e.R[sd][a][:,None];z=e.Z[a]
            if v==0:
                b=np.where(e.sol[a],e.gr[a]-.3,e.Z[a]-(.5 if e.st!='Q' else e.T[a]));pv=e.R[sd][a]-e.w/2
                K=keepers([X[:,0],X[:,1],z,b,pv],[.03,.03,.03,.25,.08],s=e.s[a]);row=[(cm(X[k,0]),cm(X[k,1]),cm(z[k]),cm(b[k]),cm(pv[k])) for k in K]
                if sd==1:row=row[::-1]       # the deck is always on the left hand
                nose=lambda k,q:int(e.st in'ABRT' and (0<=k<e.N and e.S[sd][k]==3 or not(0<=k<e.N) and e.Z[q]-e.gr[q]<.6));f0,f1=nose(i-1,i),nose(j+1,j);fl_=(f1+2*f0) if sd==1 else (f0+2*f1);D['r'].append([SI.index(e.st)+10*fl_]+delta(row));edgeRuns.append((ei,sd,i,j))
            else:
                K=keepers([X[:,0],X[:,1],z],[.03,.03,.03],s=e.s[a]);gg=2*(e.R[sd][a]-e.w/2);g=np.median(gg);K=keepers([X[:,0],X[:,1],z,gg],[.03,.03,.03,.15],s=e.s[a]);row=[(cm(X[k,0]),cm(X[k,1]),cm(z[k]),cm(max(.36,gg[k]))) for k in K];D['m'].append([SI.index(e.st),cm(max(.36,g))]+delta(row));med+=1;edgeRuns.append((ei,sd,i,j,'m',g))
# ---- piers
NL=json.load(open(OUT+'nile.json'))['loops'];LANE=shapely.union_all([LineString(np.array(l[0]).reshape(-1,2)/10) for l in NL]);shapely.prepare(LANE)
npier=0;miss=0;SP=dict(A=30.,R=32.,B=26.,T=14.);PIER=[]
def okp(c,t,n,hl,ht,z,wet,ei):
    r=Polygon([c+n*hl+t*ht,c-n*hl+t*ht,c-n*hl-t*ht,c+n*hl-t*ht])
    if wet:return LANE.distance(r)>4.5
    for j in GT.query(r,'dwithin',distance=9):
        if Gc[j].ext!=2 and GTL[j].distance(r)<Gc[j].w/2+.25:return False
    for j in RT_.query(r,'dwithin',distance=11):
        if j!=ei and RL[j].distance(r)<road[j].w/2+PAV[road[j].st]+.3:
            q=RL[j].project(Point(c))
            if np.interp(q,RC[j],road[j].dz)<z-.4:return False
    for j in BTr.query(r,'intersects'):return False
    return True
for ei,e in enumerate(road):
    if e.st=='Q' or e.st=='T' and LEN[ei]<16:continue
    s=-99.;need=SP[e.st]
    pl=0
    for i in range(1,e.N-1):
        if e.sol[i]:s=e.s[i]-need+9;continue
        if e.s[i]-s<(need if not e.wet[i] else 46) or e.Z[i]-e.gr[i]<3.2 and not e.wet[i]:continue
        done_=False
        for o in(0,2,-2,4,-4,6,-6,8,10,12):
            k=i+o//2*1 if 0 else i+o//1//2
            if k<1 or k>e.N-2 or e.sol[k]:continue
            sm=None
            for sd in(1,-1):
                if e.S[sd][k]==2:sm=sd
            lo,hi=-e.R[-1][k],e.R[1][k]
            if e.S[1][k]==1 or e.S[-1][k]==1:
                # beside a wider deck: that one carries it
                wd=max((road[j].w for j in RT_.query(Point(e.P[k]),'dwithin',distance=9) if j!=ei),default=0)
                if wd>=e.w:done_=True;break
            if sm is not None:
                m=int(e.M[sm][k])
                if m>=0:
                    if m<ei:done_=True;break
                    ext=e.R[sm][k]*2-e.w/2+road[m].w+PAV[e.st] if 0 else (2*(e.R[sm][k]-e.w/2)+e.w/2+road[m].w+PAV[e.st])
                    if sm==1:hi=ext
                    else:lo=-ext
            c=e.P[k]+e.n[k]*(lo+hi)/2;hl=(hi-lo)/2;wet=bool(WT.query(Point(c),'intersects').size);z=e.Z[k]-e.T[k]
            stem=min(hl*.5,3.4) if e.st in'AR' else hl*.72
            if wet:stem=hl*.8
            typ=1 if wet else 0 if e.st=='A' else 2
            if okp(c,e.t[k],e.n[k],stem,.7,z,wet,ei):
                g=gy(*c)
                if wet:g=-3.5
                DATA[e.f]['p'].append([typ,cm(c[0]),cm(c[1]),int(round(math.atan2(e.t[k][1],e.t[k][0])*1000)),cm(z),cm(g),cm(hl-.25),cm(stem)]);PIER.append((c,stem));npier+=1;s=e.s[k];done_=True;break
        if not done_:miss+=1;s=e.s[i]-need+12
        elif s<e.s[i]-40:s=e.s[i]
# Qasr el-Nil: seven long stone piers under both carriageways
qa=[e for e in road if e.st=='Q' and LEN[road.index(e)]>200]
ax=[];qc=np.array([[QW,0],[QE,0]],float)
for x in Q_PIER+[QW,QE]:
    ys=[];zs=[];tt=None
    for e in road:
        if e.st=='Q' and e.P[:,0].min()<=x<=e.P[:,0].max() and abs(e.t[len(e.t)//2][0])>.9:
            o=np.argsort(e.P[:,0]);ys.append(np.interp(x,e.P[o,0],e.P[o,1]));zs.append(np.interp(x,e.P[o,0],e.Z[o]));tt=e.t[np.argmin(abs(e.P[:,0]-x))]
    tt=tt if tt[0]>0 else -tt;y=(min(ys)+max(ys))/2;hl=(max(ys)-min(ys))*abs(tt[0])/2+3.2+2.7;ax.append((x,y,tt,hl,np.mean(zs)))
    if x in Q_PIER:DATA['streets']['p'].append([3,cm(x),cm(y),int(round(math.atan2(tt[1],tt[0])*1000)),cm(np.mean(zs)-2.1),-350,cm(hl-.3),cm(hl-.5)]);npier+=1
print('piers',npier,'no room for',miss,'Q spans',[round(a[0]) for a in ax],'half width',round(ax[0][3],2))
# ---- lamps on the parapet, never outside
LS=dict(Q=29.,A=34.,B=28.,R=38.,T=0,F=0);lamps=0;grid=collections.defaultdict(list)
def nearl(x,y,r,z):return any(math.hypot(a-x,b-y)<r and abs(c-z)<3 for i in(-1,0,1) for j in(-1,0,1) for a,b,c in grid[(int(x//30)+i,int(y//30)+j)])
for er in edgeRuns:
    ei,sd,i,j=er[:4];e=road[ei];sp=LS[e.st]
    if not sp:continue
    m=len(er)>4
    if m and(e.st!='R' or er[5]<.35):continue
    if not m and e.st=='R' and any(e.S[-sd][k]==2 and e.R[-sd][k]-e.w/2>.17 for k in(i,(i+j)//2,j)):continue
    if e.w<4 and not m:continue
    L=e.s[j]-e.s[i];s=e.s[i]+(6 if e.st=='Q' else min(L/2,10 if sd==1 else 10+sp/2))
    if e.w<7.4 and sd==-1 and e.ow and e.st!='Q':continue     # narrow ramps: one row
    while s<e.s[j]-3:
        k=int(np.argmin(abs(e.s-s)));z=e.Z[k]
        inl=.0 if m else (.32 if e.st=='Q' else .16)
        q=e.P[k]+e.n[k]*sd*(e.R[sd][k]-inl)
        if (e.Z[k]-e.gr[k]>.5 or e.st=='Q') and e.R[sd][k]-e.w/2>.33-m*.3 and not nearl(*q,sp*.45,z):
            a=math.atan2(-e.n[k][1]*sd,-e.n[k][0]*sd);DATA[e.f]['l'].append([SI.index(e.st) if not m else 6,cm(q[0]),cm(q[1]),cm(z),int(round(a*1000))]);grid[(int(q[0]//30),int(q[1]//30))].append((*q,z));lamps+=1
        s+=sp
print('lamps',lamps,'medians',med)
# ---- height gantries with the bridge's name at the foot of each way up
TX={};ga=0;gp=[]
def label(e):
    a=e.nm[0]
    if a:return a
    b=(400,'')
    m=Point(e.P[-1])
    for o in road:
        if o.nm[0] and('كوب' in o.nm[0] or 'محور' in o.nm[0] or 'الدائري' in o.nm[0]):
            d=RL[road.index(o)].distance(m) if 0 else math.dist(o.P[0],e.P[-1])
            if d<b[0]:b=(d,o.nm[0])
    return b[1]
FIXT={'كوبرى 15 مايو':'كوبري ١٥ مايو','كوبري 6 أكتوبر':'كوبري ٦ أكتوبر','كوبرى 6 أكتوبر':'كوبري ٦ أكتوبر','محور 26 يوليو':'محور ٢٦ يوليو','كوبري الازهر':'كوبري الأزهر','محور احمد عرابى':'محور أحمد عرابي','كوبرى الجامعه':'كوبري الجامعة','كوبري العاشر من رمضان':'كوبري ١٠ رمضان','كوبرى الدقى':'كوبري الدقي','كوبرى بولاق الدكرور':'كوبري بولاق الدكرور','كوبرى فيصل':'كوبري فيصل','كوبري الملك فيصل':'كوبري الملك فيصل','كوبرى الملك الصالح':'كوبري الملك الصالح','كوبرى عين الصيره':'كوبري عين الصيرة','بداية محور عمرو بن عاص -طريق الدائري-':'محور عمرو بن العاص','كوبري العمرانيه':'كوبري العمرانية','كوبرى متحف الحضاره':'كوبري متحف الحضارة','كوبري طريق الاوتوستراد':'كوبري الأوتوستراد','طريق الابيض':'الطريق الأبيض'}
for ei,e in enumerate(road):
    if e.st not in'ARB' or not e.ow or e.c<2:continue
    up=e.ow>0;Zf=e.Z if up else e.Z[::-1];hg=Zf-(e.gr if up else e.gr[::-1])
    if hg[0]>.5 or hg.max()<2.2 or LEN[ei]<30:continue
    k=int(np.argmax(hg>.55));k=max(4,k) 
    if k>e.N//2:continue
    kk=k if up else e.N-1-k;q=e.P[kk]
    if any(math.dist(q,o)<9 for o in gp):continue
    # no portal across a neighbour's lanes
    if e.S[1][kk]==1 or e.S[-1][kk]==1:continue
    n=label(e);n=FIXT.get(n,n)
    if not n:continue
    t=e.t[kk]*(1 if up else -1);l=e.R[1][kk] if up else e.R[-1][kk];r=e.R[-1][kk] if up else e.R[1][kk];l=min(l,e.w/2+.5);r=min(r,e.w/2+.5);ln=np.array([-t[1],t[0]]);c=q+ln*(l-r)/2
    TX.setdefault(n,len(TX));gp.append(q);DATA[e.f]['g'].append([cm(c[0]),cm(c[1]),cm(e.Z[kk]),int(round(math.atan2(t[1],t[0])*1000)),cm((l+r)/2-.12),n]);ga+=1
print('gantries',ga,list(TX))
# ---- footbridges
for e in own:
    c=Ln(e.d);n=max(2,int(round(c[-1]/1.))+1);s=np.linspace(0,c[-1],n);x=np.interp(s,c,e.d[:,0]);y=np.interp(s,c,e.d[:,1]);z=np.interp(s,c,e.dz);P=np.c_[x,y];t=np.gradient(P,axis=0);t/=np.maximum(1e-9,np.hypot(*t.T))[:,None];hd=np.unwrap(np.arctan2(t[:,1],t[:,0]));w=max(1.8,min(e.w,3.));K=keepers([x,y,z,hd],[.04,.04,.05,.05],s=s)
    row=[(cm(x[k]),cm(y[k]),cm(z[k]),cm(w/2),cm(w/2),cm(z[k]-.42),int(round(hd[k]*1000))) for k in K];D=DATA[e.f];D['s'].append([5,cm(w),0,0,0]+delta(row));N_=np.c_[-t[:,1],t[:,0]];g=np.array([gy(*q) for q in P])
    for sd in(1,-1):
        X=P+N_*sd*w/2;a=[(cm(X[k,0]),cm(X[k,1]),cm(z[k]),cm(z[k]-.42),12) for k in K];D['r'].append([5]+delta(a[::-1] if sd==1 else a))
    last=-99
    for k in range(2,n-2):
        if s[k]-last>16 and z[k]-g[k]>2.8 and okp(P[k],t[k],N_[k],w/2,.2,z[k],False,-1):D['p'].append([4,cm(x[k]),cm(y[k]),int(round(hd[k]*1000)),cm(z[k]-.42),cm(g[k]),cm(w/2),16]);last=s[k]
# ---- write the streets back
r1=lambda v:round(float(v)*10,1)
def simp3(p,z):
    s=Ln(p);K=keepers([p[:,0],p[:,1],z],[.05,.05,.03],s=s,mx=40.);o=[]
    for k in K:o+=[int(round(p[k,0]*10)) if k in(0,len(p)-1) else r1(p[k,0]),int(round(p[k,1]*10)) if k in(0,len(p)-1) else r1(p[k,1]),r1(z[k])]
    return o
def pav(e):
    if PAV[e.st]<1.5:return 1
    l=(e.S[1]==0).mean()>.6;r=(e.S[-1]==0).mean()>.6;return 2 if l and r else 3 if l else 4 if r else 1
new={f:[] for f in SF};walk=0
for e in road:
    if e.i==-2:continue
    b=pav(e);walk+=b>1;row=[e.c,int(round(e.w*10)),e.ow,b,simp3(e.d,e.dz)]
    if e.i>=0:rows[e.f][e.i]=row
    else:new[e.f].append(row)
for e in foot:
    if e.i>=0:rows[e.f][e.i]=[0,int(round(e.w*10)),e.ow,1,simp3(e.d,e.dz)]
for e in G:
    if e.ext==2:rows[e.f][e.i]=None
    elif e.ext==3:rows[e.f][e.i][4]=[int(round(v*10)) for q in e.p for v in q]
wr=lambda f,a:open(OUT+f+'.json','w').write("[\n"+",\n".join(json.dumps(r,ensure_ascii=False,separators=(",",":")) for r in a)+"\n]")
for f in SF:wr(f,[r for r in rows[f] if r]+new[f])
for f,lf in zip(SF,LF):
    L=J(lf)
    for r in L:
        if r[0]=='bridges':r[1]=DATA[f];del r[2:]
    wr(lf,L);d=DATA[f];print(f,{k:len(v) for k,v in d.items()},'kB',{k:len(json.dumps(v,separators=(',',':')))//1000 for k,v in d.items()})
# ---- the two ends of Qasr el-Nil: where lions, pylons and their plinths stand
ends=[]
for x,y,tt,hl,z in ax[-2:]:
    s=-1 if x==QW else 1
    for k in(-1,1):
        nn=np.array([-tt[1],tt[0]]);o=tt*s;c=np.array([x,y]);L=c+nn*k*(hl+1.75)+o*4.6;P_=c+nn*k*(hl+1.75)-o*.4;ends.append([round(float(v),2) for v in(*L,*o,*P_)]+[('west','east')[s>0],('south','north')[k>0]])
# the river wall and its railing stop where the bridge comes ashore
gapq=[]
for ci,c in enumerate(json.load(open(OUT+'nile.json'))['shore']):
    p=np.cumsum(np.array(c[1]).reshape(-1,2),axis=0)/10;L=Ln(p)
    for x,y,tt,hl,z in ax[-2:]:
        q=p-np.array([x,y]);lat=abs(q@np.array([-tt[1],tt[0]]));m=(np.hypot(*q.T)<hl+8)
        if m.any():
            k=np.where(m)[0];u=np.linspace(L[k[0]],L[k[-1]],200);w=np.interp(u,L[k],(q@np.array([-tt[1],tt[0]]))[k]);v=u[abs(w)<hl+.6]
            if len(v)>1:gapq.append([ci,int(round(v[0]*10)),int(round(v[-1]*10))])
print('river wall opened',gapq);print(json.dumps(ends));json.dump(ends,open('/tmp/ends.json','w'));L=json.load(open(OUT+'layers.json'));[r[1].update(e=ends,q=gapq) for r in L if r[0]=='bridges'];wr('layers',L);print('pavement edges',walk)
