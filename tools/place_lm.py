# make room for the landmarks: buildings, streets, trees, old domes and signs on their sites
import pickle,glob,sys
exec(open('prov.py').read().split("MX=96410")[0].replace("sys.argv[1] if len(sys.argv)>1 else 'site'","'site'"))
from shapely import get_parts
from shapely.geometry.polygon import orient
clr=[];sol=[]
for f in sorted(glob.glob('lm_out/*.pkl')):
    r,so,c=pickle.load(open(f,'rb'));clr+=c;sol+=[(q,h) for q,h in so]
SO=np.array([p for q,_ in sol for p in get_parts(q) if p.geom_type=='Polygon' and p.area>.05],dtype=object);SH=[h for q,h in sol for p in get_parts(q) if p.geom_type=='Polygon' and p.area>.05];TS=STRtree(SO);CL=shapely.union_all([shapely.buffer(c,0) for c in clr]);polys=lambda g:[p for p in get_parts(g) if p.geom_type=='Polygon']
ring=lambda q:[[int(v) for c in list(r.coords)[:-1] for v in (round(c[0]*10),round(c[1]*10))] for r in [q.exterior,*q.interiors]]
kill=set();geo={};st9=0;fix4=0
HN={'El Azhar Mosque','Hussein Mosque','Sultan Hassan Mosque',"Al-Rifa'i Mosque",'Cairo Tower','Egyptian Museum','Grand Egyptian Museum','Mosque of Ahmed Ibn Tulun','Mosque of Muhammad Ali'}
keep4={'The Middel Tower','Bab al Qala','Bab al-Azab'}
hit=set(STRtree(P).query(CL,'intersects').tolist())|set(TS.query(P,'intersects')[0].tolist())
for i in range(len(B)):
    if B[i][4]==9 and B[i][1]!='w' and (CL.distance(shapely.centroid(P[i]))<60 or B[i][2] in HN):kill.add(i);st9+=1
for i in hit:
    if i in kill or B[i][4]==9:continue
    j=TS.query(P[i],'intersects');U=shapely.union_all([CL,*SO[j]]);a=shapely.area(shapely.intersection(P[i],U))
    if a<.3:continue
    if a>.5*A[i]:kill.add(i);continue
    pp=sorted(polys(P[i].difference(U.buffer(.1)).buffer(-.4,join_style='mitre').buffer(.4,join_style='mitre')),key=lambda p:-p.area)
    if not pp or pp[0].area<max(12,.4*A[i]):kill.add(i)
    else:geo[i]=pp[0]
_h=[shapely.box(0,0,0,0)]
_s=[shapely.union_all([q for q,_ in pickle.load(open(f'lm_out/{k}.pkl','rb'))[1]]) for k in('hassan','rifai')];gap=shapely.convex_hull(shapely.union_all(_s)).buffer(3)
for i in range(len(B)):
    if B[i][1]=='x' and gap.contains(shapely.centroid(P[i])):kill.add(i);geo.pop(i,None)
print('removed',len(kill),'of them old landmark blocks',st9,'trimmed',len(geo),'landmark solids',len(SO))
TW=('Tower','Burg','Bab ','Gate','Wall')
fr={}
for fn,_,_ in J('fill_index.json'):
    v=J(fn)['v'];i=0;l=[]
    while i<len(v):
        l.append(v[i+3]);R_=v[i+4];i+=5
        for _ in range(R_):i+=1+2*v[i]
    fr[fn]=l
src={'city':J('buildings.json'),'giza':J('giza_buildings.json')};out={'city':[],'giza':[],**{f:[] for f in fr}}
for i,b in enumerate(B):
    if i in kill:continue
    z=ring(orient(geo[i].simplify(.15),1)) if i in geo else None;c=P[i].centroid;cit=1600<c.x<2430 and -2560<c.y<-1860;old=cit and any(t in b[2] for t in TW)
    if b[5] in src:
        r=src[b[5]][b[6]]
        if z:r[4]=z
        out[b[5]].append(r)
    else:out[b[5]].append((min(180,round(b[0]*10)) if old else min(150,round(b[0]*10)) if cit and not b[2] else round(b[0]*10),b[1],b[2],(fr[b[5]][b[6]]&1)|8 if old else fr[b[5]][b[6]],z or b[3]))
WR=lambda f,a:open("site/"+f,"w").write("[\n"+",\n".join(json.dumps(r,ensure_ascii=False,separators=(",",":")) for r in a)+"\n]")
WR('buildings.json',out['city']);WR('giza_buildings.json',out['giza'])
for fn in fr:
    N={"":0};v=[]
    for h,s_,nm,fg,r in out[fn]:
        v+=[h,"mfwgtex".index(s_),N.setdefault(nm,len(N)),fg,len(r)]
        for c in r:
            v.append(len(c)//2);X_=Y_=0
            for x,y in zip(c[::2],c[1::2]):v+=[x-X_,y-Y_];X_,Y_=x,y
    open(f"site/{fn}","w").write(json.dumps({"n":list(N),"v":v},ensure_ascii=False,separators=(",",":")))
json.dump([[round(h*10),ring(orient(p.simplify(.05),1))] for p,h in zip(SO,SH) if p.area>.15],open('site/lm_solid.json','w'),separators=(',',':'))
# streets: nothing runs through a landmark or a courtyard building
exec(open('prov.py').read().split("MX=96410")[0].replace("sys.argv[1] if len(sys.argv)>1 else 'site'","'site'"));G2=np.concatenate([P,SO]);T2=STRtree(G2);n=0
for f in('streets.json','giza_streets.json','fill_streets.json'):
    o=[]
    for e in J(f):
        if e[3] or len(e[4])<4:o.append(e);continue
        l=shapely.LineString(np.array(e[4],float).reshape(-1,2)/10);j=T2.query(l,'intersects');j=[k for k in j if shapely.length(shapely.intersection(l,G2[k]))>.4]
        if not len(j):o.append(e);continue
        n+=1;r=l.difference(shapely.union_all(G2[j]).buffer(.5))
        for p in get_parts(r):
            if p.geom_type=='LineString' and p.length>4:o.append([e[0],e[1],e[2],0,[int(v) for v in np.round(np.array(p.coords)*10).ravel()],*e[5:]])
    WR(f,o)
print('streets cut at walls',n)
crt=shapely.union_all([shapely.convex_hull(shapely.union_all([q for q,_ in pickle.load(open(f'lm_out/{k}.pkl','rb'))[1]])).buffer(1.) for k in('ali','nasir')]);hd=0
rows=J('fill_streets.json');o=[]
for e in rows:
    if e[3] or not(17000<e[4][0]<19500 and -23500<e[4][1]<-21000):o.append(e);continue
    l=shapely.LineString(np.array(e[4],float).reshape(-1,2)/10)
    if not crt.intersects(l):o.append(e);continue
    for part,flag in((l.intersection(crt),1),(l.difference(crt),0)):
        for q in get_parts(part):
            if q.geom_type=='LineString' and q.length>.8:o.append([*e[:4],[int(v) for v in np.round(np.array(q.coords)*10).ravel()],e[5] if len(e)>5 else 0,flag]);hd+=flag
WR('fill_streets.json',o);print('court paths kept for people, not painted',hd)
TB=STRtree(G2);C2=[c for c in clr if 1];n=collections.Counter();site_=shapely.union_all([shapely.buffer(c,1.) for c in clr if c.area<60000])
for f in('layers.json','giza_layers.json','fill_layers.json'):
    L=J(f)
    for r in L:
        if r[0] in('trees0','trees1') and r[1]:
            a=np.array(r[1]).reshape(-1,3);p=shapely.points(a[:,0]/10,a[:,1]/10);bad=shapely.intersects(site_,p);x,_=TB.query(p,'dwithin',distance=.7);bad[x]=True;n[r[0]]+=int(bad.sum());r[1]=a[~bad].ravel().tolist()
        if r[0] in('domes','minarets') and r[1]:
            a=np.array(r[1]).reshape(-1,4);p=shapely.points(a[:,0]/10,a[:,1]/10);bad=shapely.intersects(site_,p);n[r[0]]+=int(bad.sum());r[1]=a[~bad].ravel().tolist()
        if r[0]=='signs':
            k=[s for s in r[1] if not site_.intersects(shapely.Point(s[0]/10,s[1]/10))];n['signs']+=len(r[1])-len(k);r[1]=k
    WR(f,L)
print(dict(n))
