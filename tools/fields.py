exec(open("fcommon.py").read())
import shapely
exec(open("giza2.py").read().split("# ---- ground pieces\n")[1].split("RECT=")[0].split("cityland")[0])
x0,y0,x1,y1=RECT.bounds;S=4.;W=int((x1-x0)/S)+1;H=int((y1-y0)/S)+1;m=np.zeros((H,W),np.uint8)
px=lambda f:np.array([[(f[i]/10-x0)/S,(y1-f[i+1]/10)/S] for i in range(0,len(f),2)]).round().astype(np.int32)
for fn in("site/buildings.json","site/giza_buildings.json"):
    for r in json.load(open(fn)):cv2.fillPoly(m,[px(r[4][0])],1)
for fn,_,_ in json.load(open("site/fill_index.json")):
    v=json.load(open("site/"+fn))["v"];i=0
    while i<len(v):
        R=v[i+4];i+=5
        for k in range(R):
            c=v[i];d=np.cumsum(np.array(v[i+1:i+1+2*c]).reshape(-1,2),0).ravel();i+=1+2*c
            if k==0:cv2.fillPoly(m,[px(d)],1)
near=cv2.dilate(m,cv2.getStructuringElement(2,(9,9)))
rd=np.zeros_like(m)
for fn in("site/fill_streets.json","site/giza_streets.json"):
    for e in json.load(open(fn)):
        f=e[4];f=[f[i] for i in range(len(f)) if i%3<2] if e[3] else f;cv2.polylines(rd,[px(f)],False,1,max(1,round(e[1]/10/S+.6)))
L={r[0]:r[1:] for r in json.load(open("site/fill_layers.json"))}
wat=np.load("water.npz");
Zt=np.load("terr.npz")
o=((near==0)&(rd==0)).astype(np.uint8)
# only the flat farm belt west of the ring road and the southern fields, never the desert
belt=unary_union([Polygon([P(dict(lat=a,lon=b)) for a,b in c]) for c in([(30.064,31.113),(30.064,31.186),(30.045,31.174),(30.030,31.170),(30.015,31.158),(30.004,31.147),(30.0,31.126),(30.012,31.122),(30.03,31.115)],[(29.964,31.158),(29.978,31.160),(29.9785,31.19),(29.974,31.207),(29.964,31.2065)])])
bm=np.zeros_like(m)
for q in polys(belt):cv2.fillPoly(bm,[np.array([[(x-x0)/S,(y1-y)/S] for x,y in q.exterior.coords]).round().astype(np.int32)],1)
o&=bm
nl=[]
xy,ix=L["nile"];g=np.array(xy).reshape(-1,2)
for t in range(0,len(ix),3):cv2.fillPoly(o,[px(g[ix[t:t+3]].ravel())],0)
o=cv2.morphologyEx(o,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(7,7)));cs,hi=cv2.findContours(o,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);F=[]
for i,c in enumerate(cs):
    if hi[0][i][3]>=0 or len(c)<8:continue
    hs=[];k=hi[0][i][2];T=lambda c:[(x0+p[0][0]*S,y1-p[0][1]*S) for p in c]
    while k>=0:
        if len(cs[k])>9:hs.append(T(cs[k]))
        k=hi[0][k][0]
    q=Polygon(T(c),hs).buffer(1.5).simplify(3)
    F+=[p for p in polys(q) if p.area>2500]
F=[q for p in F for q in polys(p.intersection(REG))]
print("fields",len(F),round(sum(q.area for q in F)/1e6,2),"km2")
rows=json.load(open("site/fill_layers.json"));rows=[r for r in rows if r[0]!="field"]+[["field",*flat(MultiPolygon(F))]]
open("site/fill_layers.json","w").write("[\n"+",\n".join(json.dumps(r,ensure_ascii=False,separators=(",",":")) for r in rows)+"\n]")
