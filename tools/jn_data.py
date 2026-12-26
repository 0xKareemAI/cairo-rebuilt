# Main bridges and their ramps, read from the site's data: which deck belongs to which bridge, how high the map says it is, how the decks join.
import json,math,collections,numpy as np,shapely
from shapely import STRtree,LineString,Point,Polygon
SF=['streets','giza_streets','fill_streets'];LF=['layers','giza_layers','fill_layers']
RAW='./work/brsrc/'
nk=lambda q:(math.floor(q[0]*2+.5),math.floor(q[1]*2+.5))
Ln=lambda p:np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]
MAIN={'6 أكتوبر':'6 October','15 مايو':'15 May','26 يوليو':'26 July axis','قصر النيل':'Qasr el-Nil','كوبري الجلاء':'Al-Galaa','الجامعه':'University','عباس':'Abbas','الازهر':'Azhar','باب الخلق':'Azhar','مهمشه':'6 October','الاهرام':'Abbas'}
STOP=('كمال','صفط','فيصل','ثروت','بولاق','الدقى','الزمر','السودان','الصالح')
class Ed:pass
def load(S='site/'):
    N=json.load(open(S+'names.json'));NS=[];NK=[]
    for r in N['l']:
        p=[[r[2],r[3]]]
        for i in range(4,len(r),2):p.append([p[-1][0]+r[i],p[-1][1]+r[i+1]])
        NS.append(LineString(p));NK.append(N['n'][r[0]][0])
    NT=STRtree(NS);E=[];G=[];rows={}
    for f in SF:
        rows[f]=json.load(open(S+f+'.json'))
        for i,r in enumerate(rows[f]):
            e=Ed();e.f=f;e.i=i;e.c=r[0];e.w=r[1]/10;e.ow=r[2];e.br=r[3];e.row=r;q=np.array(r[4],float).reshape(-1,3 if r[3] else 2)/10
            if len(q)<2 or e.c<1:continue
            e.p=q[:,:2];e.z=q[:,2] if e.br else None;(E if e.br else G).append(e)
    # level tags: the untouched copy of the map data keeps 6.5 m per level
    src=collections.defaultdict(list)
    for f in SF:
        for r in json.load(open(RAW+f+'.json')):
            if r[3] and r[0]>0:
                q=np.array(r[4],float).reshape(-1,3)/10;src[nk(q[0])].append(q);src[nk(q[-1])].append(q)
    for k,e in enumerate(E):
        e.k=k;L=LineString(e.p);b=(9,'');m=L.interpolate(.5,normalized=True)
        for j in NT.query(L,'dwithin',distance=6):
            if L.intersection(NS[j].buffer(5)).length>.6*L.length:
                d=NS[j].distance(m)
                if d<b[0]:b=(d,NK[j])
        e.nm=b[1];e.lay=1
        for q in src.get(nk(e.p[0]),[]):
            if nk(q[-1])==nk(e.p[-1]) or nk(q[0])==nk(e.p[-1]):e.lay=max(1,round((q[:,2].max()-.3)/6.5))
    J=collections.defaultdict(list)
    for e in E:
        for w in(0,1):J[nk(e.p[-w])].append((e,w))
    for e in E:e.main=None
    todo=[]
    for e in E:
        for a,b in MAIN.items():
            if a in e.nm and not(b=='Azhar' and e.p[0][1]<-900) and max(abs(e.p[:,0]))<4000:e.main=b;todo.append(e);break
    while todo:
        e=todo.pop(0)
        for w in(0,1):
            for o,_ in J[nk(e.p[-w])]:
                if o.main is None and o.p[:,0].min()>-4000 and not any(s in o.nm for s in STOP):
                    if o.nm and 'ترعه' in o.nm:continue
                    o.main=e.main;todo.append(o)
    return E,G,J,rows
if __name__=='__main__':
    E,G,J,_=load();c=collections.Counter()
    for e in E:
        if e.main:c[e.main]+=1
    print(c)
    for e in E:
        if e.main and (not e.nm or e.lay>1):print(e.main,e.f[0],e.i,'L',e.lay,e.nm,[int(v) for v in(*e.p[0],*e.p[-1])])
