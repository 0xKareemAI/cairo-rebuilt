import json,math,re,numpy as np,cv2,collections,pickle,random,zlib,heapq,os
from shapely.geometry import Polygon,MultiPolygon,LineString,Point,box
from shapely.strtree import STRtree
from shapely.ops import unary_union,polygonize
from shapely.prepared import prep
_s=open("build.py").read().split("# --- glb writer")[0]
exec(_s)
CITY=BB
bx=lambda s,w,n,e:box(*P(dict(lon=w,lat=s)),*P(dict(lon=e,lat=n)))
BOX=[bx(30.004,31.194,30.034,31.226),bx(29.990,31.165,30.016,31.194),bx(29.980,31.140,30.006,31.165),bx(29.964,31.106,29.998,31.140)]
REG=unary_union(BOX).difference(CITY).buffer(0)
G=lambda f:json.loads(json.load(open("raw/g/"+f))["rawHtml"])["elements"]
