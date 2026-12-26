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
# --- buildings (real outlines, satellite heights)
import pickle,random
from shapely.affinity import rotate
from shapely.prepared import prep
from shapely.strtree import STRtree
random.seed(7);cnt=collections.Counter();BO=[];FP=[];GARD=M();DOM=[];MIN=[]
ALL=pickle.load(open("merged.pkl","rb"))
exj=json.loads(json.load(open("raw/extra.json"))["rawHtml"])["elements"]
parts=[(shape(e),e["tags"]) for e in exj if "building:part" in e["tags"]]
tree=STRtree([o[0] for o in ALL]);own=collections.defaultdict(list);loose=[]
def ph(t):
    try:
        if "height" in t:return float(t["height"].split()[0]),"m"
        if "building:levels" in t and float(t["building:levels"])>0:return float(t["building:levels"])*3.2+1,"f"
    except:pass
    return None,None
for q,t in parts:
    if q.is_empty or q.area<1:continue
    k=[j for j in tree.query(q) if ALL[j][0].intersection(q).area>.6*q.area]
    (own[k[0]] if k else loose).append((q,t))
hts=np.load("hts.npy")
def gh(q):
    c=q.representative_point();i=int((BB.bounds[3]-c.y)/1.5);j=int((c.x-BB.bounds[0])/1.5);w=hts[max(0,i-6):i+7,max(0,j-6):j+7];w=w[~np.isnan(w)]
    return float(np.median(w)) if len(w)>8 else 9.
worship=[(P(e),e["tags"]) for e in exj if e["type"]=="node" and e["tags"].get("amenity")=="place_of_worship"]
mus=set()
for (x,y),t in worship:
    if t.get("religion")!="muslim":continue
    for j in tree.query(Point(x,y).buffer(4)):
        if ALL[j][0].distance(Point(x,y))<4:mus.add(j);break
def emit(q,h,src,nm,style,ex,named):
    m=M();gd=(zlib.crc32(b"g%d"%round(q.centroid.x*7+q.centroid.y))%100<52) and q.area>110 and style!=3 and h<60
    for z in polys(q.simplify(.05)):
        m.wall("Facade",z,0,h);inn=z.buffer(-.3,join_style="mitre")
        try:
            if h>6 and inn.geom_type=="Polygon" and inn.area>10:
                for r in polys(z.difference(inn)):m.cap("Roof",r,h)
                m.wall("Facade",inn,h-1,h,True);m.cap("Roof",inn,h-1)
            else:m.cap("Roof",z,h)
        except Exception:m.cap("Roof",z,h)
        FP.append(z);BO.append((h,src,nm,int(gd),z,style))
        if gd:
            for r in polys(z.buffer(-1.6,join_style="mitre")):GARD.cap("Roof_garden",r,h-.85 if h>6 else h+.1)
    m.node((nm[:40]+"_" if nm else "Building_")+str(ex["id"]),"Buildings_named" if nm else "Buildings",ex)
SN=dict(m="mapped height",f="mapped floor count",w="published height (Wikipedia list of tallest buildings in Egypt)",g="satellite height (Google Open Buildings 2.5D, 2023)",t="satellite height, 30 m or more",e="estimated from neighbours")
for j,(q,h,src,nm,kind,oid,t) in enumerate(ALL):
    ce=q.centroid;lon=lo0+ce.x/MX;la=la0+ce.y/MY;r=(zlib.crc32(b"%d,%d"%(round(ce.x*10),round(ce.y*10)))%1000)/1000
    low=(nm+kind).lower();mosque=j in mus or kind=="mosque" or "mosque" in low or "مسجد" in low or t.get("religion")=="muslim"
    mosque=mosque and not any(w in low for w in("station","journal"))
    holy=mosque or any(w in low for w in("church","cathedral","madrasa","khanqa","sabil","bab ","mausoleum","museum","synagogue","wekal","wikala","palace"))
    old=lon>31.2478 or (la>30.0532 and 31.2283<lon<31.2425)
    st=3 if holy else 1 if h>42 else 2 if old and r<.5 else 1 if r>.9 else 0
    cnt[src]+=1;ex=dict(id=oid or j,name=nm,height_m=round(h,1),height_source=SN[src],outline_source="OpenStreetMap" if oid else "Satellite outline (Microsoft, via UN Egypt Buildings layer)")
    if nm=="Cairo Tower":
        prof=[(0,9.5),(20,8.2),(60,7),(110,6.4),(140,6.8),(150,8.5),(158,9),(160,6),(166,5),(167,1),(187,.4)];n=24;m=M()
        for (y,r0),(Y,r1) in zip(prof,prof[1:]):
            for i in range(n):
                a,b=2*math.pi*i/n,2*math.pi*(i+1)/n;f=lambda r,a,y:(ce.x+r*math.cos(a),y,-(ce.y+r*math.sin(a)))
                m.quad("Landmark",f(r0,a,y),f(r0,b,y),f(r1,b,Y),f(r1,a,Y),[(a*8,y),(b*8,y),(b*8,Y),(a*8,Y)])
        m.node("LANDMARK_Cairo_Tower","Landmarks",ex);z=Point(ce.x,ce.y).buffer(9.5,quad_segs=4);BO.append((187,"m",nm,0,z,3));FP.append(z);continue
    own_=own.get(j,[]);tp=[(p,*ph(pt),pt) for p,pt in own_];hi=max([x[1] or 0 for x in tp],default=0)
    if hi>=.7*h and hi>25:                      # mapped tower(s) on a lower base
        own_h=ph(t)[0];h=own_h if own_h and own_h<hi*.6 else min(gh(q),30.);src="f" if own_h==h else "g"
    if nm.startswith("Maspiro"):
        h,src=33.,"f";mr=q.minimum_rotated_rectangle;cs=list(mr.exterior.coords);a,b=max(zip(cs,cs[1:]),key=lambda e:math.dist(*e));an=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
        emit(rotate(box(ce.x-38,ce.y-11,ce.x+38,ce.y+11),an),100.,"w",nm,1,dict(ex,note="tower shape simplified"),1)
    emit(q,h,src,nm,st,ex,bool(nm))
    dn=0
    for p,hh,sr,pt in tp:
        rs=pt.get("roof:shape");c=p.centroid;R=math.sqrt(p.area/math.pi)
        if hh and hh>h+1.5:
            if p.area<40 and mosque:MIN.append((c.x,c.y,hh,max(.9,min(R,2.4))))
            elif p.area>=12:emit(p,hh,sr,nm,1 if hh>42 else st,dict(ex,height_m=hh),1)
        if rs in("dome","onion") and 1<R<24:DOM.append((c.x,c.y,R,(hh or h)));dn+=1
    if mosque and q.area>90:                    # illustrative dome and minaret where none is mapped
        mr=q.minimum_rotated_rectangle;cs=list(mr.exterior.coords)[:4] if mr.geom_type=="Polygon" else [ce.coords[0]]
        if not dn:R=min(6.5,max(2,math.sqrt(q.area)*.17));rp=q.representative_point();DOM.append((rp.x,rp.y,R,h))
        if not any(abs(m_[0]-ce.x)+abs(m_[1]-ce.y)<60 for m_ in MIN):
            v=min(cs,key=lambda k:k[0]-k[1]);x=ce.x+(v[0]-ce.x)*.8;y=ce.y+(v[1]-ce.y)*.8;MIN.append((x,y,max(h*1.9,24),1.5 if q.area<900 else 2.1))
for q,t in loose:
    hh,sr=ph(t)
    if hh and hh>6 and q.area>30:emit(q,hh,sr,"",1 if hh>42 else 0,dict(id="part"),0)
m=M()
for x,y,R,b in DOM:
    pr=[(R*math.cos(k*math.pi/16),b+R*.35+R*1.05*math.sin(k*math.pi/16)) for k in range(9)];pr=[(R,b-.8)]+pr
    for (r0,y0),(r1,y1) in zip(pr,pr[1:]):
        for i in range(16):
            a,c=i*math.pi/8,(i+1)*math.pi/8;f=lambda r,a,yy:(x+r*math.cos(a),yy,-(y+r*math.sin(a)));m.quad("Landmark",f(r0,a,y0),f(r0,c,y0),f(max(r1,.02),c,y1),f(max(r1,.02),a,y1),[(0,0)]*4)
m.node("Domes","Landmarks")
# --- shared masks
allroad=unary_union([g for k in lay for g in lay[k]])
brz=unary_union([LineString(g).buffer(w/2+3) for e,g,w,h in br])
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
for e in exj:
    if e["tags"].get("natural")=="tree":x,y=P(e);T0.append((x,y,random.uniform(6,11)))
    elif e["tags"].get("natural")=="tree_row":
        l=LineString([P(q) for q in e["geometry"] if q])
        for d in np.arange(2,l.length,8):T0.append((l.interpolate(d).x,l.interpolate(d).y,random.uniform(6,10)))
T0=[t for t in T0 if BB.contains(Point(t[:2]))]
trees("Park_trees",T0,"Vegetation_today")
RE="REIMAGINED_layer_hide_for_today"
GARD.node("Roof_gardens",RE)
m=M();[m.cap("Pedestrian",g,.22) for g in polys(wk)];m.node("Car_free_streets",RE)
m=M();[m.cap("Pedestrian",g,.24) for g in polys(prom)];m.node("Nile_promenade",RE)
trees("New_trees",T1,RE)
print("trees",len(T0),len(T1),"garden prom m2",round(prom.area))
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
side=allroad.buffer(2.4).intersection(land).difference(unary_union([lay["Rail"][i] for i in range(len(lay["Rail"]))]))
LY["side"]=side
rows=[[k,*flat(g.simplify(.4))] for k,g in LY.items()]
rows.append(["domes",[round(v*10) for d in DOM for v in d]]);rows.append(["minarets",[round(v*10) for d in MIN for v in d]])
# street network, split where streets meet
kk=lambda p:(round(p[0]*2),round(p[1]*2))
WAY=[]
for e in json.load(open("roads.json"))+[e for e in exj if e["tags"].get("highway") in("footway","living_street","service","steps","path","pedestrian")]:
    t=e["tags"];h=t.get("highway")
    if not h or t.get("tunnel","no")!="no" or t.get("area")=="yes":continue
    g=[P(q) for q in e["geometry"] if q]
    if len(g)<2:continue
    WAY.append((e["id"],t,h,g))
seen=set();WAY=[w for w in WAY if not(w[0] in seen or seen.add(w[0]))]
uses=collections.Counter()
for _,t,h,g in WAY:
    for p in {kk(p) for p in g}:uses[p]+=1
EDG=[]
for i_,t,h,g in WAY:
    bridge=t.get("bridge","no")!="no";foot=h in("footway","steps","path","pedestrian");big=h in("motorway","trunk","primary","secondary","motorway_link","trunk_link","primary_link")
    cl=0 if foot else 2 if big else 1
    if h in("motorway","motorway_link") or(bridge and h in("trunk","trunk_link","motorway")):cl=3
    try:w=max(4,float(t["lanes"])*3.2)
    except:w=WD.get(h,2.5 if foot else 4.5)
    top=6.5
    try:top=max(1,int(t.get("layer",1)))*6.5
    except:pass
    ow=1 if t.get("oneway") in("yes","1","true") or h.startswith("motorway") else -1 if t.get("oneway")=="-1" else 0
    if bridge:
        n=[]
        for a,b in zip(g,g[1:]):
            c=max(1,int(math.dist(a,b)//15));n+=[(a[0]+(b[0]-a[0])*i/c,a[1]+(b[1]-a[1])*i/c) for i in range(c)]
        g=n+[g[-1]]
    cur=[g[0]]
    for p in g[1:]:
        cur.append(p)
        if uses[kk(p)]>1 or p is g[-1]:
            l=LineString(cur)
            if l.length>3 and BB.contains(Point(cur[0])) and BB.contains(Point(cur[-1])):
                fl=[]
                for x,y in (cur if bridge else list(l.simplify(.3).coords)):fl+=[round(x*10),round(y*10)]+([round(10*(.25+min(top,D.get((round(x,1),round(y,1)),200)*.06)))] if bridge else [])
                mx,my=cur[len(cur)//2];lo,la=lo0+mx/MX,la0+my/MY;wk=int(not bridge and ((31.2345<lo<31.2475 and 30.0425<la<30.0560 and h not in("primary","trunk","motorway","primary_link","trunk_link","motorway_link")) or (31.2575<lo and 30.043<la<30.0560 and cl==1)))
                EDG.append([cl,round(w*10),ow,int(bridge),fl]+([1] if wk else []))
            cur=[p]
print("street pieces",len(EDG))
open("site/streets.json","w").write("[\n"+",\n".join(json.dumps(r,separators=(",",":")) for r in EDG)+"\n]")
# real shop and place names, hung on the nearest wall
ft=STRtree(FP);SG=[]
for e in exj:
    t=e["tags"]
    if e["type"]!="node" or not(t.get("shop") or t.get("amenity") in("cafe","restaurant","fast_food","bank","pharmacy","theatre","cinema","bar","library","clinic") or t.get("tourism") in("hotel","hostel","museum")):continue
    ar=t.get("name:ar") or t.get("name");en=t.get("name:en") or t.get("name")
    if not ar:continue
    p=Point(P(e));k=ft.nearest(p);q=FP[k];ex_=q.exterior;d=ex_.distance(p)
    if d>18:continue
    s0=ex_.project(p);a=ex_.interpolate(max(0,s0-.4));b=ex_.interpolate(min(ex_.length,s0+.4));m0=ex_.interpolate(s0);dx,dy=b.x-a.x,b.y-a.y;L0=math.hypot(dx,dy)
    if L0<.1:continue
    nx,ny=dy/L0,-dx/L0
    if q.contains(Point(m0.x+nx,m0.y+ny)):nx,ny=-nx,-ny
    SG.append([round(m0.x*10),round(m0.y*10),round(nx*100),round(ny*100),ar[:28],en[:28] if en!=ar else "",t.get("shop") or t.get("amenity") or t.get("tourism")])
rows.append(["signs",SG]);print("signs",len(SG))
# felucca routes in open water
wet=nile.buffer(-28).difference(unary_union([LineString(g).buffer(w/2+14) for e,g,w,h in br]));RT=[]
x0,y0,x1,y1=wet.bounds
for _ in range(9000):
    a=(random.uniform(x0,x1),random.uniform(y0,y1));an=random.uniform(1.1,2.0);l=random.uniform(180,420);b=(a[0]+math.cos(an)*l,a[1]+math.sin(an)*l)
    if wet.contains(LineString([a,b])) and all(math.hypot(a[0]-r[0]/10,a[1]-r[1]/10)>90 for r in RT):RT.append([round(v*10) for v in(*a,*b)])
    if len(RT)>=26:break
rows.append(["boats",RT]);print("boats",len(RT))
rows.append(["bank",[[round(c*10) for p in r.coords for c in p] for g in polys(land.simplify(.4)) for r in [g.exterior,*g.interiors]]])
rows+=[["bridges",BRX],["trees0",[round(v*10) for t in T0 for v in t]],["trees1",[round(v*10) for t in T1 for v in t]]]
import os;os.makedirs("site",exist_ok=True)
open("site/layers.json","w").write("[\n"+",\n".join(json.dumps(r,separators=(",",":")) for r in rows)+"\n]")
out=[]
for h,s_,nm,g,q,st in BO:
    q=orient(q.simplify(.4),1);r=[[round(c*10) for p in ring.coords[:-1] for c in p] for ring in [q.exterior,*q.interiors]]
    if len(r[0])>=6:out.append([round(h*10),s_,nm,g,r,st])
open("site/buildings.json","w").write("[\n"+",\n".join(json.dumps(r,ensure_ascii=False,separators=(",",":")) for r in out)+"\n]")
print("web",[ (f,os.path.getsize("site/"+f)//1000) for f in os.listdir("site")])
roots=[]
for k,v in parents.items():nodes.append(dict(name=k,children=v));roots.append(len(nodes)-1)
js=dict(asset=dict(version="2.0",generator="cairo-3d",copyright="Map data (c) OpenStreetMap contributors (ODbL); outlines Microsoft via UN Geo-Insights (ODbL); heights Google Open Buildings 2.5D (CC BY 4.0)"),scene=0,scenes=[dict(name="Cairo",nodes=roots,extras=dict(origin_lat=la0,origin_lon=lo0,units="metres",axes="+X east, -Z north, +Y up"))],nodes=nodes,meshes=meshes,accessors=acc,bufferViews=views,
 materials=[dict(name=n,doubleSided=False,pbrMetallicRoughness=dict(baseColorFactor=[*c,1],metallicFactor=0,roughnessFactor=r)) for n,c,r in mats])
while len(buf)%4:buf.append(0)
js["buffers"]=[dict(byteLength=len(buf))];j=json.dumps(js,ensure_ascii=False,separators=(",",":")).encode();j+=b" "*(-len(j)%4)
open("Cairo_central_3D_model_v2.glb","wb").write(struct.pack("<4sII",b"glTF",2,28+len(j)+len(buf))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(buf),b"BIN\0")+buf)
tri=sum(acc[p_["indices"]]["count"]//3 for x in meshes for p_ in x["primitives"])
print(cnt,"tris",tri,"MB",round((len(buf)+len(j))/1e6,1),"size m",[round(v) for v in BB.bounds],"bridges",len(br))
