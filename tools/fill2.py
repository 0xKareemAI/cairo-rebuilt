import glob
exec(open("fill1.py").read().split("# ---- outlines")[0])
D_=pickle.load(open("fill.pkl","rb"));out,pyr,sph,site=D_["out"],D_["pyr"],D_["sph"],D_["site"]
ALLX=J(*G("osm_x.json"),*F_("x1.json"),*F_("x2.json"));OX=[e for e in ALLX if e["type"]!="relation"];REL=[e for e in G("osm_rel.json") if e["type"]=="relation"];R=J(*G("osm_r.json"),*F_("rn.json"),*F_("rs.json"))
SP=prep(site.buffer(5))
# ---- water
L=[LineString([P(q) for q in e["geometry"] if q]) for e in J(*G("shore.json"),*F_("w.json")) if e["type"]=="way" and len([q for q in e.get("geometry",[]) if q])>1]
ub=REG.buffer(0);cells=[c for c in polygonize(unary_union([l.intersection(REG) for l in L]+[REG.boundary]))]
Q_=np.load("water.npz");wt=Q_["w"]
def wet_(c):
    if c.area<400:return False
    a,b_,c_,d=c.bounds;pc=prep(c);n=k=0
    for _ in range(900):
        p=Point(random.uniform(a,c_),random.uniform(b_,d))
        if pc.contains(p):
            n+=1;i,j=int((float(Q_["y1"])-p.y)/2),int((p.x-float(Q_["x0"]))/2);k+=wt[min(max(i,0),wt.shape[0]-1),min(max(j,0),wt.shape[1]-1)]
        if n>=60:break
    return n>3 and k/n>.5
nile=unary_union([c for c in cells if wet_(c)]);print("cells",len(cells),"nile km2",round(nile.area/1e6,2))
land=REG.difference(nile).buffer(0)
pond=unary_union([shape(e) for e in OX+REL if e["tags"].get("natural")=="water"]).intersection(land).difference(nile.buffer(1))
grn=unary_union([shape(e).buffer(0) for e in OX+REL if e["tags"].get("leisure") in("park","garden","pitch","golf_course","sports_centre") or e["tags"].get("landuse") in("grass","farmland")]).intersection(land).difference(site).difference(pond)
print("green km2",round(grn.area/1e6,2),"pond",round(pond.area))
RP=prep(REG);LP=prep(land);RR=prep(RECT);PC=prep(CITY);PO=prep(OLD);NB=prep(REG.buffer(16))
# ---- streets
WD=dict(motorway=14,trunk=13,primary=12,secondary=10,tertiary=8,residential=6,unclassified=6,pedestrian=6,living_street=5,footway=2.5,path=2,track=3.5,rail=3.2)
wid=lambda t,h:max(4,float(t["lanes"])*3.2) if re.fullmatch(r"\d+",t.get("lanes","")) and h not in("footway","path") else WD.get(h,6)
WAY=[];ground=set();br=[];rail=[]
for e in R:
    t=e["tags"];h=t.get("highway","rail");g=[P(q) for q in e["geometry"] if q]
    if len(g)<2 or t.get("tunnel","no")!="no" or t.get("area")=="yes" or not(any(RP.contains(Point(p)) for p in g) or (any(PC.contains(Point(p)) for p in g) and any(PO.contains(Point(p)) for p in g))):continue
    b=t.get("bridge","no")!="no"
    if h=="rail":
        if not b:rail.append(LineString(g).buffer(1.8))
        continue
    WAY.append((t,h,g,b));(br.append((e,g,wid(t,h),t)) if b else ground.update((round(x,1),round(y,1)) for x,y in g))
def dens(g):
    n=[]
    for a,b in zip(g,g[1:]):
        c=max(1,int(math.dist(a,b)//15));n+=[(a[0]+(b[0]-a[0])*i/c,a[1]+(b[1]-a[1])*i/c) for i in range(c)]
    return n+[g[-1]]
adj=collections.defaultdict(list);rk=lambda p:(round(p[0],1),round(p[1],1))
for e,g,w,t in br:
    n=dens(g)
    for a,b in zip(n,n[1:]):d=math.dist(a,b);adj[rk(a)].append((rk(b),d));adj[rk(b)].append((rk(a),d))
DD={k:0 for k in adj if k in ground};H=[(0,k) for k in DD];heapq.heapify(H)
while H:
    d,k=heapq.heappop(H)
    if d>DD[k]:continue
    for b,l in adj[k]:
        if d+l<DD.get(b,1e9):DD[b]=d+l;heapq.heappush(H,(d+l,b))
def topz(t):
    try:return max(1,int(t.get("layer",1)))*6.5
    except:return 6.5
bz=lambda p,t:.25+min(topz(t),DD.get(rk(p),200)*.06)+gy(*p)
BRX=[];BRP=[]
for e,g,w,t in br:
    runs=[[]]
    for p in dens(g):
        if NB.contains(Point(p)) and RR.contains(Point(p)):runs[-1].append(p)
        elif runs[-1]:runs.append([])
    for n in [r for r in runs if len(r)>1]:BRX.append([round(w*10),[round(v*10) for p in n for v in(*p,bz(p,t))]]);BRP.append(LineString(n).buffer(w/2+3))
brz=unary_union(BRP);kk=lambda p:(round(p[0]*2),round(p[1]*2));uses=collections.Counter()
for t,h,g,b in WAY:
    for p in {kk(p) for p in g}:uses[p]+=1
EDG=[];blvd=[];wkl=[]
for t,h,g,b in WAY:
    foot=h in("footway","path","pedestrian","track");big=h in("motorway","trunk","primary","secondary","motorway_link","trunk_link","primary_link","secondary_link");cl=0 if foot else 2 if big else 1
    if h.startswith("motorway") or(b and h.startswith("trunk")):cl=3
    w=wid(t,h);ow=1 if t.get("oneway") in("yes","1","true") or h.startswith("motorway") else -1 if t.get("oneway")=="-1" else 0
    if b:g=dens(g)
    cur=[g[0]]
    for i,p in enumerate(g[1:],1):
        cur.append(p)
        if uses[kk(p)]>1 or i==len(g)-1:
            l=LineString(cur)
            A_,Z_=Point(cur[0]),Point(cur[-1])
            if l.length>3 and RR.contains(A_) and RR.contains(Z_) and not(PC.contains(A_) and PC.contains(Z_)) and not(PO.contains(A_) and PO.contains(Z_)):
                wk=int(not b and cl<3 and SP.contains(l.centroid) or(not b and cl==1 and w<=6 and zlib.crc32(b"%d,%d"%(int(l.centroid.x//420),int(l.centroid.y//420)))%100<38))
                fl=[]
                for x,y in(cur if b else list(l.simplify(.3).coords)):fl+=[round(x*10),round(y*10)]+([round(10*bz((x,y),t))] if b else [])
                EDG.append([cl,round(w*10),ow,int(b),fl]+([1] if wk else []))
                if not b and h in("primary","trunk","secondary","tertiary"):blvd.append((l,w))
                elif wk and cl==1:wkl.append((l,w))
            cur=[p]
print("street pieces",len(EDG),"bridges",len(BRX))
# ---- buildings
def poi(e):return P(e)
wor=[(P(e),e["tags"]) for e in OX if e["type"]=="node" and e["tags"].get("amenity")=="place_of_worship" and e["tags"].get("religion")=="muslim"]
tree=STRtree([o[0] for o in out]);mus=set()
for (x,y),t in wor:
    for j in tree.query(Point(x,y).buffer(4)):
        if out[j][0].distance(Point(x,y))<4:mus.add(j);break
BO=[];DOM=[];MIN=[];FP=[]
own=collections.defaultdict(list)
for e in OX:
    if "building:part" in e["tags"]:
        q=shape(e)
        if q.is_empty:continue
        for j in tree.query(q):
            if out[j][0].intersection(q).area>.6*q.area:own[j].append((q,e["tags"]));break
for j,(q,h,src,nm,kind,t,anc) in enumerate(out):
    c=q.centroid;r=(zlib.crc32(b"%d,%d"%(round(c.x*10),round(c.y*10)))%1000)/1000;low=(nm+kind).lower()
    mosque=j in mus or kind=="mosque" or "mosque" in low or "مسجد" in low
    st=4 if anc or (SP.contains(c) and q.area<900 and not nm) else 3 if mosque or "church" in low else 1 if h>42 or "Grand Egyptian" in nm else 2 if (r<.55 and q.area<420 and not nm) else 1 if r>.93 else 0
    gd=int(zlib.crc32(b"g%d"%round(c.x*7+c.y))%100<45 and q.area>110 and st<3 and h<60);BO.append((h,src,nm,gd,q,st));FP.append(q)
    for p,pt in own.get(j,[]):
        try:hh=float(pt["height"].split()[0]) if "height" in pt else float(pt["building:levels"])*3.2+1
        except:hh=None
        if hh and hh>h+1.5 and p.area>12:
            for z in polys(p):BO.append((hh,"m" if "height" in pt else "f",nm,0,z,1 if hh>42 else st))
        if pt.get("roof:shape") in("dome","onion"):
            Rr=math.sqrt(p.area/math.pi)
            if 1<Rr<30:DOM.append((p.centroid.x,p.centroid.y,Rr,hh or h))
    if mosque and q.area>90:
        rp=q.representative_point();DOM.append((rp.x,rp.y,min(6.5,max(2,math.sqrt(q.area)*.17)),h));cs=list(q.minimum_rotated_rectangle.exterior.coords)[:4];v=min(cs,key=lambda k:k[0]-k[1]);MIN.append((c.x+(v[0]-c.x)*.8,c.y+(v[1]-c.y)*.8,max(h*1.9,24),1.5 if q.area<900 else 2.1))
bins=collections.defaultdict(list)
for h,s_,nm,g,q,st in BO:
    q=q.simplify(.4)
    for q in polys(q):
        q=orient(q,1);r=[[(round(c[0]*10),round(c[1]*10)) for c in ring.coords[:-1]] for ring in [q.exterior,*q.interiors]]
        if len(r[0])>=3:bins[(int((q.centroid.x+16000)//2600),int((q.centroid.y+16000)//2600))].append((round(h*10),s_,nm,g,r,st))
for f in glob.glob("site/fill_b*.json"):os.remove(f)
IDX=[];nb=0
for k,(key,l) in enumerate(sorted(bins.items())):
    N={"":0};v=[]
    for h,s_,nm,g,r,st in l:
        v+=[h,"mfwgtex".index(s_),N.setdefault(nm,len(N)),g|st<<1,len(r)]
        for c in r:
            v.append(len(c));X_=Y_=0
            for x,y in c:v+=[x-X_,y-Y_];X_,Y_=x,y
    nb+=len(l);open(f"site/fill_b{k}.json","w").write(json.dumps({"n":list(N),"v":v},ensure_ascii=False,separators=(",",":")));IDX.append([f"fill_b{k}.json",round(key[0]*2600-14700),round(key[1]*2600-14700)])
print("buildings",nb,"files",len(IDX))
W=lambda f,a:open("site/"+f,"w").write("[\n"+",\n".join(json.dumps(r,ensure_ascii=False,separators=(",",":")) for r in a)+"\n]")
W("fill_streets.json",EDG);W("fill_index.json",IDX)
# ---- trees
allb=prep(unary_union([q.buffer(.8) for q in FP]));rd=unary_union([LineString([(f[i]/10,f[i+1]/10) for i in range(0,len(f),3 if e[3] else 2)]).buffer(e[1]/20) for e in EDG for f in [e[4]]]);rp=prep(rd);bp=prep(brz)
T0=[];T1=[]
for e in OX:
    if e["tags"].get("natural")=="tree" and e["type"]=="node":
        x,y=P(e)
        if RP.contains(Point(x,y)):T0.append((x,y,random.uniform(6,11)))
farm=unary_union([shape(e).buffer(0) for e in OX if e["tags"].get("landuse")=="farmland"])
for g in polys(grn.difference(farm)):
    a,b,c,d=g.bounds;pg=prep(g)
    for _ in range(min(900,int((c-a)*(d-b)/260))):
        t=Point(random.uniform(a,c),random.uniform(b,d))
        if pg.contains(t) and not allb.contains(t) and not rp.contains(t):T0.append((t.x,t.y,random.uniform(5,11)))
def along(l,off,sp,hh,chk):
    for sg in("left","right"):
        try:o=l.parallel_offset(off,sg)
        except Exception:continue
        for d in np.arange(sp/2,o.length,sp) if not o.is_empty else []:
            t=o.interpolate(d)
            if LP.contains(t) and not allb.contains(t) and not bp.contains(t) and not(chk and rp.contains(t)) and gy(t.x,t.y)<60:T1.append((t.x,t.y,random.uniform(*hh)))
for l,w in blvd:along(l,w/2+2.2,17,(6,10),True)
for l,w in wkl:along(l,max(.8,w/2-1.2),16,(4,7),False)
prom=land.intersection(nile.buffer(15)).difference(unary_union([q.buffer(.8) for q in FP if q.distance(nile)<30])).difference(brz).difference(rd).simplify(.2)
for g in polys(prom):
    for d in np.arange(5,g.exterior.length,14):
        t=g.exterior.interpolate(d);t=Point(t.x+random.uniform(-5,5),t.y+random.uniform(-5,5))
        if g.contains(t):T1.append((t.x,t.y,random.uniform(5,9)))
random.shuffle(T1);T1=T1[:46000]
print("trees",len(T0),len(T1),"domes",len(DOM))
# ---- signs, boats
ft=STRtree(FP);SG=[]
for e in OX:
    t=e["tags"]
    if e["type"]!="node" or not(t.get("shop") or t.get("amenity") in("cafe","restaurant","fast_food","bank","pharmacy","theatre","cinema","library","clinic") or t.get("tourism") in("hotel","hostel","museum")):continue
    ar=t.get("name:ar") or t.get("name");en=t.get("name:en") or t.get("name")
    if not ar:continue
    p=Point(P(e))
    if not RP.contains(p):continue
    q=FP[ft.nearest(p)];x_=q.exterior
    if x_.distance(p)>18:continue
    s0=x_.project(p);a=x_.interpolate(max(0,s0-.4));b=x_.interpolate(min(x_.length,s0+.4));m0=x_.interpolate(s0);dx,dy=b.x-a.x,b.y-a.y;l0=math.hypot(dx,dy)
    if l0<.1:continue
    nx,ny=dy/l0,-dx/l0
    if q.contains(Point(m0.x+nx,m0.y+ny)):nx,ny=-nx,-ny
    SG.append([round(m0.x*10),round(m0.y*10),round(nx*100),round(ny*100),ar[:28],en[:28] if en and en!=ar else "",t.get("shop") or t.get("amenity") or t.get("tourism")])
wet=nile.buffer(-28).difference(brz.buffer(14));RT=[];a,b,c,d=wet.bounds if not wet.is_empty else(0,0,1,1)
for _ in range(5000):
    p=(random.uniform(a,c),random.uniform(b,d));an=random.uniform(1.2,1.9);l=random.uniform(180,420);q=(p[0]+math.cos(an)*l,p[1]+math.sin(an)*l)
    if wet.contains(LineString([p,q])) and all(math.hypot(p[0]-r[0]/10,p[1]-r[1]/10)>110 for r in RT):RT.append([round(v*10) for v in(*p,*q)])
    if len(RT)>=14:break
# ---- ground pieces
def flat(g):
    v={};idx=[]
    import mapbox_earcut as ec
    for q in polys(g):
        rs=[list(r.coords)[:-1] for r in [q.exterior,*q.interiors]];f=np.array(sum(rs,[]),float);t=ec.triangulate_float64(f,np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1,3)
        for a,b,c in t:
            A,B,C=f[a],f[b],f[c]
            if (B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0])<0:b,c=c,b
            for i in(a,b,c):k=(round(f[i][0]*10),round(f[i][1]*10));idx.append(v.setdefault(k,len(v)))
    return [[c for k in v for c in k],idx]
LY=[["land",*flat(land.simplify(.3))],["nile",*flat(nile.simplify(.3))],["green",*flat(grn.simplify(.5))],["pond",*flat(pond.simplify(.3))],["prom",*flat(prom)],["rail",*flat(unary_union(rail).intersection(land).simplify(.3))],
 ["bank",[[round(c*10) for p in r.coords for c in p] for g in polys(land.simplify(.4)) for r in [g.exterior,*g.interiors]]],
 ["bridges",BRX],["trees0",[round(v*10) for t in T0 for v in t]],["trees1",[round(v*10) for t in T1 for v in t]],["domes",[round(v*10) for d in DOM for v in d]],["minarets",[round(v*10) for d in MIN for v in d]],["signs",SG],["boats",RT]]
W("fill_layers.json",LY)
