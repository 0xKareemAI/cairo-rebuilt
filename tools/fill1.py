exec(open("fcommon.py").read())
random.seed(11);RP=prep(REG);x0,y0,x1,y1=REG.bounds
Z=np.load("terr.npz");TT=Z["t"];tx0,ty0,TR=float(Z["x0"]),float(Z["y0"]),float(Z["res"])
def gy(x,y):
    i=(y-ty0)/TR;j=(x-tx0)/TR
    if i<0 or j<0 or i>=TT.shape[0]-1 or j>=TT.shape[1]-1:return 0.
    a,b=int(i),int(j);u,v=i-a,j-b
    return float((TT[a,b]*(1-v)+TT[a,b+1]*v)*(1-u)+(TT[a+1,b]*(1-v)+TT[a+1,b+1]*v)*u)
# ---- outlines
un=[];seen=set()
for pg in json.load(open("raw/f/un_all.json")):
    for f in pg:
        i=f["attributes"]["OBJECTID"]
        if i in seen:continue
        seen.add(i)
        r=[[P(dict(lon=a,lat=b)) for a,b in q] for q in f["geometry"]["rings"]]
        if len(r[0])>3:un+=polys(Polygon(r[0],r[1:]).buffer(0))
B=J(*G("osm_b.json"),*F_("b1.json"),*F_("b2.json"),*F_("b3.json"));REL=G("osm_rel.json");X=[e for e in J(*G("osm_x.json"),*F_("x1.json"),*F_("x2.json")) if e["type"]!="relation"]+[e for e in REL if e["type"]=="relation"];site=max((shape(e) for e in X if e["id"]==73227488),key=lambda g:g.area).buffer(0);SP=prep(site)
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
import shapely
done=[Polygon([(r[4][0][i]/10,r[4][0][i+1]/10) for i in range(0,len(r[4][0]),2)]) for f in("site/buildings.json","site/giza_buildings.json") for r in json.load(open(f))]
la_={9:29.957947,0:29.983655,1:30.009356,2:30.03505,3:30.060738};lo_=dict(W=31.127966,C=31.180108,E=31.23225);V={c+str(r):(la_[r],lo_[c]) for r in la_ for c in lo_ if c+str(r)!='E3'}
RES=2.;W_=int((x1-x0)/RES)+1;H_=int((y1-y0)/RES)+1;hts=np.full((H_,W_),np.nan,np.float32);sn=np.zeros((H_,W_),bool)
im=cv2.imread("raw/f/C1.png")[:,:,::-1].astype(int);xs=np.arange(1135,1268);ramp=im[737,xs];rv=(xs-1134.4)/133.4*30;sc=.8;C=40075016.686/256/32768/sc
lutk=(ramp[:,0]//4*4096+ramp[:,1]//4*64+ramp[:,2]//4)
allc=np.stack(np.meshgrid(np.arange(64),np.arange(64),np.arange(64),indexing="ij"),-1).reshape(-1,3)*4+2
bd=np.full(len(allc),1e9);bv=np.full(len(allc),np.nan)
for c,v in zip(ramp[::2],rv[::2]):
    d=((allc-c)**2).sum(1);m=d<bd;bd[m]=d[m];bv[m]=v
bv[bd>900]=np.nan
foot=np.zeros((H_,W_),np.uint8);pres=np.zeros((H_,W_),np.float32);wat=np.zeros((H_,W_),np.uint8);got=np.zeros((H_,W_),bool);ring=lambda c:np.array([[(x-x0)/RES,(y1-y)/RES] for x,y in c.coords])
for q in done+[o[0] for o in osm]+add:cv2.fillPoly(foot,[np.round(ring(q.exterior)).astype(np.int32)],1)
for k,(la,lo) in V.items():
    im=cv2.imread(f"raw/f/{k}.png")[:,:,::-1].astype(int);h=bv[im[:,:,0]//4*4096+im[:,:,1]//4*64+im[:,:,2]//4].astype(np.float32);H,W0=h.shape
    vis=np.ones_like(h);navy=((abs(im-np.array([23,38,60]))).sum(2)<16).astype(np.float32)
    for a,b,c,d in((0,0,58,1527),(0,1286,789,1527),(0,0,789,3),(786,0,789,1527),(60,1030,92,1288),(92,1256,124,1288),(106,4,161,34),(731,417,785,870),(695,1117,775,1285),(764,0,789,60),(774,1003,789,1288)):h[a:c,b:d]=np.nan;vis[a:c,b:d]=0
    cx=math.radians(lo)*6378137;cy=6378137*math.log(math.tan(math.pi/4+math.radians(la)/2));X0,Y0=P(dict(lat=la,lon=lo))
    j0,j1=max(0,int((X0-3440-x0)/RES)),min(W_,int((X0+3440-x0)/RES));i0,i1=max(0,int((y1-Y0-1900)/RES)),min(H_,int((y1-Y0+1900)/RES))
    gxx=x0+np.arange(j0,j1)*RES;gyy=y1-np.arange(i0,i1)*RES;mx=(np.radians(lo0+gxx/MX)*6378137-cx)/C+1610.5/2*sc;my=(cy-6378137*np.log(np.tan(np.pi/4+np.radians(la0+gyy/MY)/2)))/C+55.3+916/2*sc
    def warp(a,dx,dy):return cv2.remap(a,np.broadcast_to((mx+dx).astype(np.float32),(len(gyy),len(gxx))).copy(),np.broadcast_to((my+dy).astype(np.float32)[:,None],(len(gyy),len(gxx))).copy(),cv2.INTER_NEAREST,borderValue=float("nan"))
    F=foot[i0:i1,j0:j1].astype(np.float32);bs=(-9,0,0);bl=np.where(np.isnan(h),0,1).astype(np.float32)
    for dx in range(-3,4):
        for dy in range(-3,4):
            w=warp(bl,dx,dy);ok=~np.isnan(w);r=np.corrcoef(w[ok],F[ok])[0,1]
            if r>bs[0]:bs=(r,dx,dy)
    if bs[0]<.3:bs=(bs[0],0,0)
    print(k,"corr %.2f"%bs[0],bs[1:],end="; ");w=warp(h,*bs[1:]);s=hts[i0:i1,j0:j1];m=np.isnan(s)&~np.isnan(w);s[m]=w[m];V_=np.nan_to_num(warp(vis,*bs[1:]))>0;sn[i0:i1,j0:j1]|=V_;pv=cv2.GaussianBlur((h>1.2).astype(np.float32),(0,0),.55)
    lin=lambda z:cv2.remap(z,np.broadcast_to((mx+bs[1]).astype(np.float32),(len(gyy),len(gxx))).copy(),np.broadcast_to((my+bs[2]).astype(np.float32)[:,None],(len(gyy),len(gxx))).copy(),cv2.INTER_LINEAR,borderValue=0)
    n_=V_&~got[i0:i1,j0:j1];pres[i0:i1,j0:j1][n_]=lin(pv)[n_];wat[i0:i1,j0:j1][n_]=(lin(navy)>.5)[n_];got[i0:i1,j0:j1]|=V_
def sample(q):
    r=ring(q.exterior);a,b=np.floor(r.min(0)).astype(int)-1;c,d=np.ceil(r.max(0)).astype(int)+2;a,b=max(0,a),max(0,b);c,d=min(W_,c),min(H_,d)
    if c<=a or d<=b:return 0,0,None
    m=np.zeros((d-b,c-a),np.uint8);cv2.fillPoly(m,[np.round((r-[a,b])*16).astype(np.int32)],1,shift=4)
    for i in q.interiors:cv2.fillPoly(m,[np.round((ring(i)-[a,b])*16).astype(np.int32)],0,shift=4)
    m=m>0
    if not m.any():return 0,0,None
    v=hts[b:d,a:c][m];g=v[~np.isnan(v)];return sn[b:d,a:c][m].mean(),len(g)/len(v),(float(np.percentile(g,65)) if len(g) else None)
out=[];st=collections.Counter();val=[];num=lambda s:float(str(s).replace("m","").strip())
for q,t,i in osm+[(q,{},"") for q in add]:
    s,cov,g=sample(q);inside=SP.contains(q.centroid);anc=t.get("historic") in("tomb","temple","ruins") or t.get("building") in("ruins","temple","tomb")
    if not i and s>.6 and cov<.12:st["dropped"]+=1;continue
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

odd,ev=b[::2],b[1::2];KH=float(np.clip(np.median(odd[:,0]/odd[:,1]),1,1.35));e2=np.minimum(ev[:,1]*KH,30);print("calibration x%.2f"%KH,"held-out median err %.1f bias %.1f"%(np.median(abs(ev[:,0]-e2)),(e2-ev[:,0]).mean()))
for o in out:
    if o[2]=="g":o[1]=min(o[1]*KH,30)
# ---- the rest: real built-up areas from the satellite layer, cut by real streets, then into lots
np.savez_compressed("water.npz",w=wat,x0=x0,y1=y1,res=RES);print("covered",got.mean())
WD=dict(motorway=15,trunk=14,primary=13,secondary=11,tertiary=9,residential=7,unclassified=7,pedestrian=6,living_street=6,footway=3,path=2,track=4,rail=9)
rd=[]
for e in J(*G("osm_r.json"),*F_("rn.json"),*F_("rs.json")):
    t=e["tags"];g=[P(p) for p in e["geometry"] if p]
    if len(g)>1 and t.get("tunnel","no")=="no":
        w=WD.get(t.get("highway","rail"),7);w=max(w,float(t["lanes"])*3.2+2) if re.fullmatch(r"\d+",t.get("lanes","")) else w;rd.append(LineString(g).buffer(w/2+.6,cap_style="flat",join_style="mitre",mitre_limit=2))
rt=STRtree(rd);M=(pres>.46).astype(np.uint8);rm=np.zeros((H_,W_),np.uint8)
for q in polys(REG):cv2.fillPoly(rm,[np.round(ring(q.exterior)).astype(np.int32)],1)
own_=np.zeros_like(rm)
for o in out:cv2.fillPoly(own_,[np.round(ring(o[0].exterior)).astype(np.int32)],1)
own_=cv2.dilate(own_,np.ones((3,3)));M[(rm==0)|(own_>0)|(wat>0)]=0;M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
cs,hi=cv2.findContours(M,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);blk=[];xy=lambda c:[(x0+p[0][0]*RES,y1-p[0][1]*RES) for p in c]
for i,c in enumerate(cs):
    if hi[0][i][3]>=0 or len(c)<4:continue
    hs=[];k=hi[0][i][2]
    while k>=0:
        if len(cs[k])>11:hs.append(xy(cs[k]))
        k=hi[0][k][0]
    q=Polygon(xy(c),hs).buffer(1.0,join_style="mitre")
    if not q.is_valid:q=q.buffer(0)
    q=q.simplify(2.4)
    nr=rt.query(q)
    if len(nr):q=q.difference(unary_union([rd[j] for j in nr]))
    blk+=[p for p in polys(q) if p.area>26]
print("blocks",len(blk),"km2",sum(b.area for b in blk)/1e6)
rng=random.Random(4);lots=[]
def hs_(q):
    a,b,c,d=q.bounds;v=hts[max(0,int((y1-d)/RES)):int((y1-b)/RES)+1,max(0,int((a-x0)/RES)):int((c-x0)/RES)+1];v=v[~np.isnan(v)];return v
def cut(q,ang,tg,dep=0):
    a=q.area
    if a<22:return
    r=shapely.affinity.rotate(q,-ang,origin=(0,0),use_radians=True);X0,Y0,X1,Y1=r.bounds;w,h=X1-X0,Y1-Y0
    if dep>16 or (a<tg and max(w,h)<34):lots.append(q);return
    f=rng.uniform(.42,.58);L=max(w,h)
    if L>70:f=.5
    A,Bq=(box(X0-1,Y0-1,X0+w*f,Y1+1),box(X0+w*f,Y0-1,X1+1,Y1+1)) if w>=h*.92 else (box(X0-1,Y0-1,X1+1,Y0+h*f),box(X0-1,Y0+h*f,X1+1,Y1+1))
    for z in(A,Bq):
        for p in polys(r.intersection(z)):cut(shapely.affinity.rotate(p,ang,origin=(0,0),use_radians=True),ang,rng.uniform(190,430) if a<1600 else 430,dep+1)
import shapely.affinity
for q in blk:
    mr=q.minimum_rotated_rectangle;c=list(mr.exterior.coords);e1=(c[1][0]-c[0][0],c[1][1]-c[0][1]);e2=(c[2][0]-c[1][0],c[2][1]-c[1][1]);u=e1 if math.hypot(*e1)>math.hypot(*e2) else e2
    if q.area>1500:
        cc=list(q.exterior.simplify(4).coords);u=max(((b[0]-a[0],b[1]-a[1]) for a,b in zip(cc,cc[1:])),key=lambda v:math.hypot(*v))
    ang=math.atan2(u[1],u[0]);v=hs_(q)
    if q.area/max(mr.area,1)>.8 and q.area<9000 and q.area>650 and len(v) and v.std()<1.7:lots.append(q);continue
    cut(q,ang,rng.uniform(190,430))
for q in lots:
    s,cov,g=sample(q)
    if g is None:continue
    out.append([q,max(2.8,min(30,g*KH)),"x","","yes",{},False]);st["x"]+=1
print("lots",len(lots),dict(st),"median lot",np.median([q.area for q in lots]),"median UN outline",np.median([q.area for q in add]))
pickle.dump(dict(out=out,pyr=pyr,sph=sph,site=site),open("fill.pkl","wb"))
