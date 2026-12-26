import json,math,struct,zlib,heapq,collections,numpy as np,mapbox_earcut as ec
from shapely.geometry import Polygon,MultiPolygon,LineString,Point,box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union,polygonize
S,W,N,E=30.034,31.216,30.064,31.266
la0,lo0=(S+N)/2,(W+E)/2;p=math.radians(la0)
MY=111132.92-559.82*math.cos(2*p)+1.175*math.cos(4*p);MX=111412.84*math.cos(p)-93.5*math.cos(3*p)
P=lambda q:((q["lon"]-lo0)*MX,(q["lat"]-la0)*MY)
BB=box(*P(dict(lon=W,lat=S)),*P(dict(lon=E,lat=N)))
def polys(g):
    if g.is_empty:return []
    return [x for x in getattr(g,"geoms",[g]) if x.geom_type=="Polygon" and x.area>.5]
def shape(e):
    if e["type"]=="way":
        g=[P(q) for q in e.get("geometry",[]) if q]
        return Polygon(g).buffer(0) if len(g)>3 else Polygon()
    r={"outer":[],"inner":[]}
    for m in e.get("members",[]):
        g=[P(q) for q in m.get("geometry",[]) if q]
        if len(g)>1:r["inner" if m.get("role")=="inner" else "outer"].append(LineString(g))
    a,b=[unary_union(list(polygonize(unary_union(r[k])))) if r[k] else Polygon() for k in("outer","inner")]
    return a.difference(b).buffer(0)
# --- glb writer
buf=bytearray();acc=[];views=[];meshes=[];nodes=[]
mats=[("Facade",(.76,.68,.56),.9),("Roof",(.60,.55,.47),.95),("Ground",(.63,.57,.48),1),("Water_Nile",(.13,.27,.28),.12),("Asphalt",(.16,.16,.17),.9),("Pedestrian",(.66,.60,.52),.9),("Green",(.25,.36,.17),1),("Bridge_Concrete",(.55,.53,.5),.85),("Rail",(.32,.28,.25),.9),("Landmark",(.85,.80,.70),.8),("Roof_garden",(.30,.45,.18),1),("Tree_leaf",(.22,.36,.14),1),("Tree_trunk",(.33,.25,.17),1),("Infill_facade",(.72,.64,.53),.9)]
MI={m[0]:i for i,m in enumerate(mats)}
def add(a,ct,typ,target,mm=False):
    while len(buf)%4:buf.append(0)
    views.append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,target=target));buf.extend(a.tobytes())
    d=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=typ)
    if mm:d["min"]=a.min(0).tolist();d["max"]=a.max(0).tolist()
    acc.append(d);return len(acc)-1
class M:
    def __init__(s):s.g=collections.defaultdict(lambda:[[],[],[],[]])
    def quad(s,m,a,b,c,d,uv):  # points x,y(up),z
        n=np.cross(np.subtract(b,a),np.subtract(d,a));l=np.linalg.norm(n)
        if l<1e-6:return
        v,no,u,i=s.g[m];k=len(v);v+= [a,b,c,d];no+=[n/l]*4;u+=uv;i+=[k,k+1,k+2,k,k+2,k+3]
    def cap(s,m,pg,y):
        rs=[list(r.coords)[:-1] for r in [pg.exterior,*pg.interiors]];f=np.array(sum(rs,[]),float)
        t=ec.triangulate_float64(f,np.cumsum([len(r) for r in rs]).astype(np.uint32))
        v,no,u,i=s.g[m];k=len(v);v+=[(x,y,-z) for x,z in f];no+=[(0,1,0)]*len(f);u+=[(x,z) for x,z in f]
        for a,b,c in np.array(t).reshape(-1,3):
            A,B,C=f[a],f[b],f[c]
            if (B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0])<0:b,c=c,b
            i+=[k+int(a),k+int(b),k+int(c)]
    def wall(s,m,pg,y0,y1,inward=False):
        pg=orient(pg,1)
        for r in [pg.exterior,*pg.interiors]:
            c=list(r.coords);c=c[::-1] if inward else c;t=0
            for (x,z),(X,Z) in zip(c,c[1:]):
                l=math.hypot(X-x,Z-z);s.quad(m,(x,y0,-z),(X,y0,-Z),(X,y1,-Z),(x,y1,-z),[(t,y0),(t+l,y0),(t+l,y1),(t,y1)]);t+=l
    def node(s,name,parent,ex=None):
        pr=[]
        for m,(v,n,u,i) in s.g.items():
            pr.append(dict(attributes=dict(POSITION=add(np.array(v,"<f4"),5126,"VEC3",34962,True),NORMAL=add(np.array(n,"<f4"),5126,"VEC3",34962),TEXCOORD_0=add(np.array(u,"<f4"),5126,"VEC2",34962)),indices=add(np.array(i,"<u4"),5125,"SCALAR",34963),material=MI[m]))
        if not pr:return
        meshes.append(dict(name=name,primitives=pr));d=dict(name=name,mesh=len(meshes)-1)
        if ex:d["extras"]=ex
        nodes.append(d);parents[parent].append(len(nodes)-1)
parents=collections.defaultdict(list)
# --- Nile
G=json.load(open("green_water.json"));L=[];water=[]
for e in G:
    if e["tags"].get("natural")!="water":continue
    if e["type"]=="relation":
        for m in e.get("members",[]):
            run=[]
            for q in (m.get("geometry") or [])+[None]:
                if q:run.append(P(q))
                else:
                    if len(run)>1:L.append(LineString(run))
                    run=[]
    else:water.append(shape(e))
L+=[LineString([P(q) for q in e["geometry"] if q]) for e in json.load(open("shore.json"))]
cells=list(polygonize(unary_union([l.intersection(BB) for l in L]+[BB.exterior])))
pt=lambda la,lo:Point(P(dict(lat=la,lon=lo)))
seeds=[pt(30.0437,31.2293),pt(30.0560,31.2275),pt(30.0480,31.2180),pt(30.0370,31.2275)]
nile=unary_union([c for c in cells if any(c.contains(s) for s in seeds)])
print("cells",[(round(c.area),tuple(round(v) for v in c.representative_point().coords[0]),any(c.contains(s) for s in seeds)) for c in cells if c.area>3000],"nile km2",nile.area/1e6)
land=BB.difference(nile)
m=M();[ (m.cap("Ground",g,0),m.wall("Ground",g,-5,0)) for g in polys(land)];m.node("Ground","Terrain")
m=M();[m.cap("Water_Nile",g,-3.5) for g in polys(nile)];m.node("Nile","Terrain")
m=M();[m.cap("Water_Nile",g,.12) for g in polys(unary_union(water).intersection(BB))];m.node("Ponds","Terrain")
gr=unary_union([shape(e) for e in G if e["tags"].get("natural")!="water"]).intersection(land)
m=M();[m.cap("Green",g,.05) for g in polys(gr)];m.node("Parks_and_gardens","Terrain")
# --- roads
WD=dict(motorway=14,trunk=13,primary=12,secondary=10,tertiary=8,residential=6,unclassified=6,pedestrian=6,motorway_link=6,trunk_link=6,primary_link=6)
R=json.load(open("roads.json"));lay=collections.defaultdict(list);br=[];walk=[];walkl=[];blvd=[]
ground=set()
for e in R:
    t=e["tags"];g=[P(q) for q in e["geometry"] if q]
    if len(g)<2:continue
    h=t.get("highway","rail");w=WD.get(h,3.2)
    try:w=max(4,float(t["lanes"])*3.2) if "lanes" in t else w
    except:pass
    if t.get("tunnel","no")!="no":continue
    if t.get("bridge","no")!="no":br.append((e,g,w,h));continue
    ground.update((round(x,1),round(y,1)) for x,y in g)
    k="Rail" if h=="rail" else "Pedestrian" if h=="pedestrian" else "Roads_major" if w>=10 else "Roads_minor"
    mx,my=g[len(g)//2];lo,la=lo0+mx/MX,la0+my/MY
    if (k in("Roads_minor","Pedestrian") or (h in("secondary","tertiary","residential") and lo<31.2475)) and ((31.2345<lo<31.2475 and 30.0425<la<30.0560) or (31.2575<lo and 30.043<la<30.0560)):walk.append(LineString(g).buffer(w/2,quad_segs=3));walkl.append((LineString(g),w))
    elif k=="Roads_major":blvd.append((LineString(g),w))
    lay[k].append(LineString(g).buffer(w/2,quad_segs=3,cap_style="round"))
for k,y in(("Roads_minor",.10),("Pedestrian",.12),("Roads_major",.14),("Rail",.16)):
    m=M();[m.cap("Asphalt" if "Roads" in k else k,g,y) for g in polys(unary_union(lay[k]).intersection(land).simplify(.1))];m.node(k,"Streets")
# bridge ramps: height grows with distance from where the bridge meets the street
adj=collections.defaultdict(list);dens=[]
for e,g,w,h in br:
    l=LineString(g);n=[]
    for a,b in zip(g,g[1:]):
        c=max(1,int(math.dist(a,b)//15));n+=[(a[0]+(b[0]-a[0])*i/c,a[1]+(b[1]-a[1])*i/c) for i in range(c)]
    n.append(g[-1]);dens.append(n);K=[(round(x,1),round(y,1)) for x,y in n]
    for a,b in zip(K,K[1:]):d=math.dist(a,b);adj[a].append((b,d));adj[b].append((a,d))
D={k:0 for k in adj if k in ground};H=[(0,k) for k in D];heapq.heapify(H)
while H:
    d,k=heapq.heappop(H)
    if d>D[k]:continue
    for b,l in adj[k]:
        if d+l<D.get(b,1e9):D[b]=d+l;heapq.heappush(H,(d+l,b))
BRX=[]
for (e,g,w,h),n in zip(br,dens):
    t=e["tags"];
    try:top=max(1,int(t.get("layer",1)))*6.5
    except:top=6.5
    pts=[];
    for i,(x,y) in enumerate(n):
        a,b=n[max(0,i-1)],n[min(len(n)-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1
        pts.append((x,y,-dy/l*w/2,dx/l*w/2,.2+min(top,D.get((round(x,1),round(y,1)),200)*.06)))
    BRX.append([round(w*10),[round(v*10) for q in pts if BB.contains(Point(q[:2])) for v in(q[0],q[1],q[4])]])
    m=M();s=0
    for a,b in zip(pts,pts[1:]):
        if not BB.contains(Point(a[:2])) or not BB.contains(Point(b[:2])):continue
        l=math.dist(a[:2],b[:2]);f=lambda q,sg,o:(q[0]+sg*q[2],q[4]+o,-(q[1]+sg*q[3]))
        uv=[(0,s),(w,s),(w,s+l),(0,s+l)];s+=l
        m.quad("Asphalt",f(a,-1,0),f(b,-1,0),f(b,1,0),f(a,1,0),uv)
        m.quad("Bridge_Concrete",f(a,1,-1.2),f(b,1,-1.2),f(b,-1,-1.2),f(a,-1,-1.2),uv)
        for sg in(1,-1):
            A,B=(a,b) if sg<0 else (b,a);m.quad("Bridge_Concrete",f(A,sg,-1.2),f(B,sg,-1.2),f(B,sg,.9),f(A,sg,.9),uv)
            m.quad("Bridge_Concrete",f(B,sg,0),f(A,sg,0),f(A,sg,.9),f(B,sg,.9),uv)
    m.node(f"Bridge_{e['id']}","Bridges",{"name":t.get("name:en") or t.get("name",""),"height_source":"estimated"})
# --- buildings
B={(e["type"],e["id"]):e for f in("b_west","b_east") for e in json.load(open(f+".json"))};cnt=collections.Counter();BO=[];FP=[];BR=[];GARD=M()
num=lambda s:float(str(s).replace("m","").strip())
for (ty,i),e in B.items():
    t=e["tags"];k=t["building"]
    if k in("demolished","ship","houseboat"):continue
    ps=polys(shape(e));
    if not ps:continue
    A=sum(q.area for q in ps);c=ps[0].centroid
    if A<8 or not BB.contains(c):cnt["skipped"]+=1;continue
    nm=t.get("name:en") or t.get("name","");src=None;h=0
    try:
        if "height" in t:h=num(t["height"]);src="mapped height"
        elif "building:levels" in t:h=num(t["building:levels"])*3.3+1;src="mapped floor count"
    except:pass
    if not h:
        src="estimated";r=(zlib.crc32(str(i).encode())%1000)/1000;lon=lo0+c.x/MX
        f=(4 if lon>31.2495 else 7)+(r-.5)*4
        if A<60:f=min(f,2)
        elif A<150:f-=1.5
        low=nm.lower()+k
        if any(s in low for s in("mosque","مسجد","church","cathedral","madrasa","khanqa","sabil","bab ","mausoleum","museum")):f=4
        if k in("garage","roof","toilets","greenhouse","stadium"):f=1
        h=max(1,round(f))*3.3+1
    cnt[src]+=1;ex=dict(osm_id=f"{ty}/{i}",name=nm,type=k,height_m=round(h,1),height_source=src);m=M()
    if nm=="Cairo Tower":
        prof=[(0,9.5),(20,8.2),(60,7),(110,6.4),(140,6.8),(150,8.5),(158,9),(160,6),(166,5),(167,1),(187,.4)];q=24
        for (y,r0),(Y,r1) in zip(prof,prof[1:]):
            for j in range(q):
                a,b=2*math.pi*j/q,2*math.pi*(j+1)/q;f=lambda r,a,y:(c.x+r*math.cos(a),y,-(c.y+r*math.sin(a)))
                m.quad("Landmark",f(r0,a,y),f(r0,b,y),f(r1,b,Y),f(r1,a,Y),[(a*8,y),(b*8,y),(b*8,Y),(a*8,Y)])
        ex["note"]="simplified shape";z=Point(c.x,c.y).buffer(9.5,quad_segs=4);BO.append((187,"m",nm,0,z));FP.append(z);m.node("LANDMARK_Cairo_Tower","Landmarks",ex);continue
    rel=any(s in (nm.lower()+k) for s in("mosque","مسجد","church","cathedral","madrasa","khanqa","sabil","bab ","mausoleum","museum","palace","stadium","station"))
    gd=(zlib.crc32(b"g"+str(i).encode())%100<58) and A>110 and not rel
    for q in ps:
        FP.append(q);BO.append((h,"mfe"[["mapped height","mapped floor count","estimated"].index(src)],nm,int(gd),q))
        if gd:
            for z in polys(q.buffer(-1.6,join_style="mitre")):GARD.cap("Roof_garden",z,h-.85 if h>6 else h+.1)
        q=q.simplify(.05);inn=q.buffer(-.3,join_style="mitre")
        m.wall("Facade",q,0,h)
        if h>6 and inn.geom_type=="Polygon" and not inn.is_empty and inn.area>10:
            try:rim=q.difference(inn);[m.cap("Roof",z,h) for z in polys(rim)];m.wall("Facade",inn,h-1,h,True);m.cap("Roof",inn,h-1);continue
            except Exception:pass
        m.cap("Roof",q,h)
    m.node((nm[:40]+"_" if nm else "Building_")+str(i),"Buildings_named" if nm else "Buildings",ex)
# --- infill where the map has no buildings (invented, kept in its own group)
import random
from shapely.affinity import rotate
from shapely.prepared import prep
random.seed(7);built=unary_union([q.buffer(2) for q in FP])
allroad=unary_union([g for k in lay for g in lay[k]]);railz=unary_union(lay["Rail"]).buffer(22)
brz=unary_union([LineString(g).buffer(w/2+3) for e,g,w,h in br])
q0=lambda a,b,c,d:box((b-lo0)*MX,(a-la0)*MY,(d-lo0)*MX,(c-la0)*MY)
zone=unary_union([q0(30.034,31.2425,30.064,31.266),q0(30.0578,31.2325,30.064,31.2425)]).intersection(land)
cov=unary_union([q.buffer(45) for q in FP if q.area<3000]).buffer(-30)
blocks=polys(zone.difference(unary_union([built,allroad.buffer(1.5),railz,brz,gr.buffer(2),cov])))
inf=M();ni=0
for bl in blocks:
    if bl.area<150 or bl.area>150000:continue
    r=bl.minimum_rotated_rectangle
    if r.geom_type!="Polygon":continue
    c=list(r.exterior.coords);a,b=max(zip(c,c[1:]),key=lambda t:math.dist(*t));an=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]));ce=r.centroid
    rb=rotate(bl.buffer(-.6),-an,origin=ce);x0,y0,x1,y1=rb.bounds;pb=prep(rb);x=x0;ci=0
    while x<x1:
        w=random.uniform(10,18);y=y0;ri=0
        while y<y1:
            d=random.uniform(11,17);cell=box(x,y,min(x+w,x1),min(y+d,y1))
            if pb.intersects(cell) and random.random()<.93:
                for z in polys(cell.intersection(rb)):
                    if z.area<45:continue
                    z=rotate(z,an,origin=ce).simplify(.2);h=random.choice([2,3,3,4,4,5,5,6])*3.2+1;ni+=1
                    if z.geom_type!="Polygon" or not z.is_valid:continue
                    inf.wall("Infill_facade",z,0,h);inf.cap("Roof",z,h);g=int(random.random()<.5 and z.area>100);BO.append((h,"i","",g,z));FP.append(z)
                    if g:
                        for zz in polys(z.buffer(-1.6)):GARD.cap("Roof_garden",zz,h+.1)
            y+=d+(2.8 if ri%2 else 0);ri+=1
        x+=w+(2.8 if ci%2 else 0);ci+=1
inf.node("Infill_invented_buildings","Infill_NOT_REAL_unmapped_areas",{"note":"placeholder buildings where OpenStreetMap has none"})
# --- reimagined layer
allb=unary_union([q.buffer(.8) for q in FP]);pbz=prep(allb);pr=prep(unary_union([allroad,brz]));prb=prep(brz)
wk=unary_union(walk).intersection(land).simplify(.1)
prom=land.intersection(nile.buffer(15)).difference(allb).difference(brz).difference(unary_union(lay["Roads_major"])).simplify(.2)
T0=[];T1=[]
for g in polys(gr):
    x0,y0,x1,y1=g.bounds;pg=prep(g)
    for _ in range(min(700,int((x1-x0)*(y1-y0)/170))):
        t=Point(random.uniform(x0,x1),random.uniform(y0,y1))
        if pg.contains(t) and not pbz.contains(t) and not pr.contains(t):T0.append((t.x,t.y,random.uniform(5,10)))
def along(l,off,st,out,hh,chk):
    for sg in(1,-1):
        try:o=l.parallel_offset(off,"left" if sg>0 else "right")
        except Exception:continue
        for d in np.arange(st/2,o.length,st) if not o.is_empty else []:
            t=o.interpolate(d)
            if land.contains(t) and not pbz.contains(t) and not prb.contains(t) and not(chk and pr.contains(t)):out.append((t.x,t.y,random.uniform(*hh)))
for l,w in walkl:along(l,max(.8,w/2-1.2),11,T1,(4,7),False)
for l,w in blvd:along(l,w/2+2.2,15,T1,(6,10),True)
for g in polys(prom):
    e=g.exterior
    for d in np.arange(5,e.length,14):
        t=e.interpolate(d);t=Point(t.x+random.uniform(-5,5),t.y+random.uniform(-5,5))
        if g.contains(t):T1.append((t.x,t.y,random.uniform(5,9)))
def trees(name,T,parent):
    # one shared tree mesh, placed many times (keeps the file small and easy to swap)
    global TM
    if TM is None:
        m=M();ring=lambda r,y:[(r*math.cos(j*.7854),y,-r*math.sin(j*.7854)) for j in range(8)]
        S_=[ring(r,y) for r,y in((.12,.3),(.30,.45),(.36,.62),(.27,.82),(.02,.97))]
        for a,b in zip(S_,S_[1:]):
            for j in range(8):m.quad("Tree_leaf",a[j-1],a[j],b[j],b[j-1],[(0,0)]*4)
        a,b=ring(.03,0),ring(.022,.4)
        for j in range(8):m.quad("Tree_trunk",a[j-1],a[j],b[j],b[j-1],[(0,0)]*4)
        m.node("Tree","_t");TM=nodes[parents.pop("_t")[0]].pop("mesh");nodes[-1]["name"]="unused_tree_source"
    kids=[]
    for x,y,h in T:nodes.append(dict(name="Tree",mesh=TM,translation=[round(x,1),0,round(-y,1)],scale=[round(h,1)]*3));kids.append(len(nodes)-1)
    nodes.append(dict(name=name,children=kids));parents[parent].append(len(nodes)-1)
TM=None
trees("Park_trees",T0,"Vegetation_today")
RE="REIMAGINED_layer_hide_for_today"
GARD.node("Roof_gardens",RE)
m=M();[m.cap("Pedestrian",g,.22) for g in polys(wk)];m.node("Car_free_streets",RE)
m=M();[m.cap("Pedestrian",g,.24) for g in polys(prom)];m.node("Nile_promenade",RE)
trees("New_trees",T1,RE)
print("infill",ni,"trees",len(T0),len(T1),"garden prom m2",round(prom.area))
# --- light data for the web viewer (decimetres)
def flat(g):
    v,i=[],[];m=M()
    for q in polys(g):m.cap("Green",q,0)
    a=m.g["Green"];pts=[];ix={};idx=[]
    for (x,_,z) in a[0]:
        k=(round(x*10),round(-z*10));ix.setdefault(k,len(ix));idx.append(ix[k])
    return [[c for k in ix for c in k],[idx[j] for j in a[3]]]
minor=unary_union(lay["Roads_minor"]+lay["Pedestrian"]).intersection(land)
LY=dict(land=land,nile=nile,green=gr,minor=minor,major=unary_union(lay["Roads_major"]).intersection(land),rail=unary_union(lay["Rail"]).intersection(land),walk=wk,prom=prom)
rows=[[k,*flat(g.simplify(.4))] for k,g in LY.items()]
rows.append(["bank",[[round(c*10) for p in r.coords for c in p] for g in polys(land.simplify(.4)) for r in [g.exterior,*g.interiors]]])
rows+= [["bridges",BRX],["trees0",[round(v*10) for t in T0 for v in t]],["trees1",[round(v*10) for t in T1 for v in t]]]
import os;os.makedirs("site",exist_ok=True)
open("site/layers.json","w").write("[\n"+",\n".join(json.dumps(r,separators=(",",":")) for r in rows)+"\n]")
out=[]
for h,s_,nm,g,q in BO:
    q=orient(q.simplify(.35),1);r=[[round(c*10) for p in ring.coords[:-1] for c in p] for ring in [q.exterior,*q.interiors]]
    if len(r[0])>=6:out.append([round(h*10),s_,nm,g,r])
open("site/buildings.json","w").write("[\n"+",\n".join(json.dumps(r,ensure_ascii=False,separators=(",",":")) for r in out)+"\n]")
print("web",[ (f,os.path.getsize("site/"+f)//1000) for f in os.listdir("site")])
roots=[]
for k,v in parents.items():nodes.append(dict(name=k,children=v));roots.append(len(nodes)-1)
js=dict(asset=dict(version="2.0",generator="cairo-3d",copyright="Map data (c) OpenStreetMap contributors, ODbL"),scene=0,scenes=[dict(name="Cairo",nodes=roots,extras=dict(origin_lat=la0,origin_lon=lo0,units="metres",axes="+X east, -Z north, +Y up"))],nodes=nodes,meshes=meshes,accessors=acc,bufferViews=views,
 materials=[dict(name=n,doubleSided=False,pbrMetallicRoughness=dict(baseColorFactor=[*c,1],metallicFactor=0,roughnessFactor=r)) for n,c,r in mats])
while len(buf)%4:buf.append(0)
js["buffers"]=[dict(byteLength=len(buf))];j=json.dumps(js,ensure_ascii=False,separators=(",",":")).encode();j+=b" "*(-len(j)%4)
open("Cairo_central_3D_model.glb","wb").write(struct.pack("<4sII",b"glTF",2,28+len(j)+len(buf))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(buf),b"BIN\0")+buf)
tri=sum(acc[p_["indices"]]["count"]//3 for x in meshes for p_ in x["primitives"])
print(cnt,"tris",tri,"MB",round((len(buf)+len(j))/1e6,1),"size m",[round(v) for v in BB.bounds],"bridges",len(br))
