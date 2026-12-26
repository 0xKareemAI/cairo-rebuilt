import json,shapely,numpy as np
from shapely.ops import polygonize,unary_union
MX,MY=96410,110850
PT=lambda p:((p['lon']-31.241)*MX,(p['lat']-30.049)*MY)
def shp(e):
    if e['type']=='node':return shapely.Point(PT(e))
    if e['type']=='way':
        g=[PT(p) for p in e['geometry'] if p];return shapely.Polygon(g).buffer(0) if len(g)>3 and g[0]==g[-1] else shapely.LineString(g)
    o,i=[],[]
    for m in e['members']:
        if m.get('geometry') and len([p for p in m['geometry'] if p])>1:(i if m.get('role')=='inner' else o).append(shapely.LineString([PT(p) for p in m['geometry'] if p]))
    a=unary_union(list(polygonize(unary_union(o)))) if o else shapely.Polygon();b=unary_union(list(polygonize(unary_union(i)))) if i else shapely.Polygon();return a.difference(b)
R=json.loads(json.load(open('raw/m/rel.json'))['rawHtml'])['elements'];L=json.loads(json.load(open('raw/m/lm.json'))['rawHtml'])['elements']
