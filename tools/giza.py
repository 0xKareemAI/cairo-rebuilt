exec(open("gcommon.py").read())
random.seed(11);RP=prep(REG);x0,y0,x1,y1=REG.bounds
Z=np.load("terr.npz");TT=Z["t"];tx0,ty0,TR=float(Z["x0"]),float(Z["y0"]),float(Z["res"])
def gy(x,y):
    i=(y-ty0)/TR;j=(x-tx0)/TR
    if i<0 or j<0 or i>=TT.shape[0]-1 or j>=TT.shape[1]-1:return 0.
    a,b=int(i),int(j);u,v=i-a,j-b
    return float((TT[a,b]*(1-v)+TT[a,b+1]*v)*(1-u)+(TT[a+1,b]*(1-v)+TT[a+1,b+1]*v)*u)
# ---- outlines
un=[];seen=set()
for op in json.load(open("raw/g/un.json"))["ops"]:
    for f in json.loads(op["data"]["rawHtml"])["features"]:
        i=f["attributes"]["OBJECTID"]
        if i in seen:continue
        seen.add(i)
        r=[[P(dict(lon=a,lat=b)) for a,b in q] for q in f["geometry"]["rings"]]
        if len(r[0])>3:un+=polys(Polygon(r[0],r[1:]).buffer(0))
B=G("osm_b.json");REL=G("osm_rel.json");X=[e for e in G("osm_x.json") if e["type"]!="relation"]+[e for e in REL if e["type"]=="relation"];site=max((shape(e) for e in X if e["id"]==73227488),key=lambda g:g.area).buffer(0);SP=prep(site)
osm=[];pyr=[];sph=None;have=set()
gem=[e for e in X if e["type"]=="relation" and e["tags"].get("building")]
for e in B+gem+[e for e in X if e["type"]=="way" and e["tags"].get("historic") in("tomb","temple","ruins","castle") and "building" not in e["tags"]]:
    t=e["tags"];k=(e["type"],e["id"])
    if k in have or t.get("building") in("demolished","ship","houseboat"):continue
    have.add(k)
    if t.get("roof:shape")=="pyramidal" and t.get("historic")=="tomb" and "height" in t:pyr.append((shape(e),t));continue
    if t.get("building")=="sphinx":sph=(shape(e),t);continue
    for q in polys(shape(e)):
        if q.area>8 and RP.contains(q.centroid):osm.append((q,t,f"{e['type']}/{e['id']}"))
special=unary_union([p[0].buffer(6) for p in pyr]+[sph[0].buffer(8)])
osm=[o for o in osm if not special.intersects(o[0].centroid)]
# overlapping duplicates (temple drawn twice)
osm.sort(key=lambda o:-o[0].area);tr=STRtree([o[0] for o in osm]);kill=set()
for i,o in enumerate(osm):
    for j in tr.query(o[0]):
        if j>i and j not in kill and i not in kill and osm[j][0].intersection(o[0]).area>.8*osm[j][0].area:(kill.add(j),osm[j][0].area>.6*o[0].area and o[1].update({k:v for k,v in osm[j][1].items() if k not in o[1] or (k=='building' and o[1][k]=='yes')}))
osm=[o for i,o in enumerate(osm) if i not in kill]
tr=STRtree([o[0] for o in osm]);add=[]
for q in un:
    if q.area<12 or not RP.contains(q.centroid) or special.intersects(q.centroid):continue
    if sum(q.intersection(osm[k][0]).area for k in tr.query(q))<.25*q.area:add.append(q)
print("osm",len(osm),"added",len(add),"pyr",len(pyr),"un",len(un))
# ---- satellite heights
V=dict(h1=(30.0265,31.21),h2=(30.010715,31.21),h3=(30.011138,31.150535),h4=(29.996188,31.150535),h5=(29.99069,31.120881),h6=(29.976151,31.120881),h7=(29.984671,31.152691),h8=(29.995253,31.180108),h9=(30.009356,31.180108))
RES=1.5;W_=int((x1-x0)/RES)+1;H_=int((y1-y0)/RES)+1;hts=np.full((H_,W_),np.nan,np.float32);sn=np.zeros((H_,W_),bool)
im=cv2.imread("raw/g/h2.png")[:,:,::-1].astype(int);xs=np.arange(1286,1433);ramp=im[772,xs];rv=(xs-1284.5)/150*30;sc=im.shape[1]/1612;C=40075016.686/256/65536/sc
lutk=(ramp[:,0]//4*4096+ramp[:,1]//4*64+ramp[:,2]//4)
allc=np.stack(np.meshgrid(np.arange(64),np.arange(64),np.arange(64),indexing="ij"),-1).reshape(-1,3)*4+2
bd=np.full(len(allc),1e9);bv=np.full(len(allc),np.nan)
for c,v in zip(ramp[::2],rv[::2]):
    d=((allc-c)**2).sum(1);m=d<bd;bd[m]=d[m];bv[m]=v
bv[bd>900]=np.nan
foot=np.zeros((H_,W_),np.uint8);ring=lambda c:np.array([[(x-x0)/RES,(y1-y)/RES] for x,y in c.coords])
for q in [o[0] for o in osm]+add:cv2.fillPoly(foot,[np.round(ring(q.exterior)).astype(np.int32)],1)
for k,(la,lo) in V.items():
    im=cv2.imread(f"raw/g/{k}.png")[:,:,::-1].astype(int);h=bv[im[:,:,0]//4*4096+im[:,:,1]//4*64+im[:,:,2]//4].astype(np.float32);H,W0=h.shape
    vis=np.ones_like(h)
    for a,b,c,d in((0,0,40,120) if 0 else (55,0,120,40),(0,1165,75,W0),(765,474,H,985),(725,1265,H,W0),(805,0,H,65),(815,1135,H,W0)):h[a:c,b:d]=np.nan;vis[a:c,b:d]=0
    cx=math.radians(lo)*6378137;cy=6378137*math.log(math.tan(math.pi/4+math.radians(la)/2));X0,Y0=P(dict(lat=la,lon=lo))
    j0,j1=max(0,int((X0-1720-x0)/RES)),min(W_,int((X0+1720-x0)/RES));i0,i1=max(0,int((y1-Y0-990)/RES)),min(H_,int((y1-Y0+990)/RES))
    gxx=x0+np.arange(j0,j1)*RES;gyy=y1-np.arange(i0,i1)*RES;mx=(np.radians(lo0+gxx/MX)*6378137-cx)/C+1610.5/2*sc;my=(cy-6378137*np.log(np.tan(np.pi/4+np.radians(la0+gyy/MY)/2)))/C+916/2*sc
    def warp(a,dx,dy):return cv2.remap(a,np.broadcast_to((mx+dx).astype(np.float32),(len(gyy),len(gxx))).copy(),np.broadcast_to((my+dy).astype(np.float32)[:,None],(len(gyy),len(gxx))).copy(),cv2.INTER_NEAREST,borderValue=float("nan"))
    F=foot[i0:i1,j0:j1].astype(np.float32);bs=(-9,0,0);bl=np.where(np.isnan(h),0,1).astype(np.float32)
    for dx in range(-4,11,2):
        for dy in range(-4,9,2):
            w=warp(bl,dx,dy);ok=~np.isnan(w);r=np.corrcoef(w[ok],F[ok])[0,1]
            if r>bs[0]:bs=(r,dx,dy)
    if bs[0]<.3:bs=(bs[0],-2,2)
    print(k,"corr %.2f"%bs[0],bs[1:],end="; ");w=warp(h,*bs[1:]);s=hts[i0:i1,j0:j1];m=np.isnan(s)&~np.isnan(w);s[m]=w[m];sn[i0:i1,j0:j1]|=np.nan_to_num(warp(vis,*bs[1:]))>0
def sample(q):
    r=ring(q.exterior);a,b=np.floor(r.min(0)).astype(int)-1;c,d=np.ceil(r.max(0)).astype(int)+2;a,b=max(0,a),max(0,b);c,d=min(W_,c),min(H_,d)
    if c<=a or d<=b:return 0,0,None
    m=np.zeros((d-b,c-a),np.uint8);cv2.fillPoly(m,[np.round((r-[a,b])*16).astype(np.int32)],1,shift=4)
    for i in q.interiors:cv2.fillPoly(m,[np.round((ring(i)-[a,b])*16).astype(np.int32)],0,shift=4)
    m=m>0
    if not m.any():return 0,0,None
    v=hts[b:d,a:c][m];g=v[~np.isnan(v)];return sn[b:d,a:c][m].mean(),len(g)/len(v),(float(np.percentile(g,60)) if len(g) else None)
out=[];st=collections.Counter();val=[];num=lambda s:float(str(s).replace("m","").strip())
for q,t,i in osm+[(q,{},"") for q in add]:
    s,cov,g=sample(q);inside=SP.contains(q.centroid);anc=t.get("historic") in("tomb","temple","ruins") or t.get("building") in("ruins","temple","tomb")
    if not i and s>.6 and cov<.2:st["dropped"]+=1;continue
    h=k=None
    try:
        if "height" in t:h=num(t["height"]);k="m"
        elif "building:levels" in t and num(t["building:levels"])>0:h=num(t["building:levels"])*3.2+1;k="f"
    except:pass
    gg=g if g is not None and cov>=.2 else None
    if h and gg and not anc:val.append((h,gg))
    if anc and not h:h,k=(5. if "temple" in str(t).lower() else 3.2),"e"
    if h is None:h,k=(max(2.6,gg),"g" if gg<29.2 else "t") if gg else (None,"e")
    out.append([q,h,k,t.get("name:en") or t.get("name",""),t.get("building","yes"),t,anc])
kn=[o for o in out if o[2] in "gf" and o[1]];tt=STRtree([o[0].centroid for o in kn]);H0=np.array([o[1] for o in kn])
for o in out:
    if o[1] is None:
        kk=tt.query(o[0].centroid.buffer(90));o[1]=float(np.median(H0[kk])) if len(kk) else 7.
        if o[0].area<45:o[1]=min(o[1],5)
    st[o[2]]+=1
a=np.array(val);b=a[a[:,0]<=30];print("\n",len(out),dict(st),"| check n",len(b),"median err %.1f bias %.1f"%(np.median(abs(b[:,0]-b[:,1])),(b[:,1]-b[:,0]).mean()))
fm=np.zeros_like(foot)
for o in out:cv2.fillPoly(fm,[np.round(ring(o[0].exterior)).astype(np.int32)],1)
rm=np.zeros_like(foot)
for q in polys(REG):cv2.fillPoly(rm,[np.round(ring(q.exterior)).astype(np.int32)],1)
bm=~np.isnan(hts)&(rm>0);print("Google-built area covered",round(float((bm&(cv2.dilate(fm,np.ones((3,3)))>0)).sum()/bm.sum()),3))
print("GEM",[(o[3],round(o[1]),round(o[0].area)) for o in out if "Grand Egyptian" in o[3]],"GEM parts",[(e["tags"].get("height"),e["tags"].get("building:levels"),round(shape(e).area)) for e in X if "building:part" in e["tags"] and any(o[0].intersects(shape(e)) for o in out if "Grand Egyptian" in o[3])][:20])
pickle.dump(dict(out=out,pyr=pyr,sph=sph,site=site),open("giza.pkl","wb"))
