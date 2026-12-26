import json,shapely,numpy as np,re,os
def els(f):
    d=json.load(open(f))
    if 'rawHtml' in d:d=json.loads(d['rawHtml'][d['rawHtml'].index('{'):d['rawHtml'].rindex('}')+1])
    return d['elements'] if isinstance(d,dict) else d
W={}
for f in('raw/f/rn.json','raw/f/rs.json','raw/g/osm_r.json','roads.json'):
    try:e=els(f)
    except Exception as x:e=json.load(open(f));e=e if isinstance(e,list) else e['elements']
    for w in e:
        t=w.get('tags',{})
        if 'highway' in t and 'name' in t and w.get('geometry'):W[w.get('id',id(w))]=w
N={};L=[];RK=dict(motorway=0,trunk=0,primary=0,secondary=1,tertiary=1)
for w in W.values():
    t=w['tags'];ar=t.get('name:ar') or t['name'];en=t.get('name:en') or t.get('int_name') or ''
    if not re.search('[\u0600-\u06ff]',ar):ar=t['name'] if re.search('[\u0600-\u06ff]',t['name']) else ''
    if not en and not re.search('[\u0600-\u06ff]',t['name']):en=t['name']
    ar=ar.strip()[:46];en=en.strip()[:46]
    if not ar and not en:continue
    g=[((p['lon']-31.241)*96410,(p['lat']-30.049)*110850) for p in w['geometry'] if p]
    if len(g)<2:continue
    l=np.round(np.array(shapely.LineString(g).simplify(2.5).coords)).astype(int);k=N.setdefault((ar,en),len(N));d=np.diff(l,axis=0).ravel().tolist();L.append([k,RK.get(t['highway'].replace('_link',''),2),*l[0].tolist(),*d])
json.dump(dict(n=[list(k) for k in N],l=L),open('site/names.json','w'),ensure_ascii=False,separators=(',',':'));print(len(W),'ways',len(N),'names',len(L),os.path.getsize('site/names.json'),list(N)[:200:25],sum(1 for a,e in N if a and e))
