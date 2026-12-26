# the Citadel hill and the Muqattam slopes behind it, from the elevation tiles
exec(open('./lm.py').read())
import math,cv2
from scipy import ndimage as nd
D=nd.gaussian_filter(nd.median_filter(np.load('raw/m/dem.npy'),3),1.1);n=8192
def dem(x,y):
    lo=31.241+x/MX;la=30.049+y/MY;i=((lo+180)/360*n-4807)*256-.5;j=((1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*n-3378)*256-.5;return nd.map_coordinates(D,[np.atleast_1d(j),np.atleast_1d(i)],order=1,mode='nearest')
G={e['id']:e for e in L};wall=shapely.Polygon([PT(p) for p in G[1475401194]['geometry']]).buffer(0)
R=json.loads(json.load(open('raw/m/rel.json'))['rawHtml'])['elements'];RD={e['id']:e for e in R}
x0,y0,S,W,H=1400,-2760,20,52,56;xs=x0+np.arange(W)*S;ys=y0+np.arange(H)*S;XX,YY=np.meshgrid(xs,ys);h=dem(XX.ravel(),YY.ravel()).reshape(H,W)-47
pts=shapely.points(XX.ravel(),YY.ravel());d=shapely.distance(wall,pts).reshape(H,W);w=np.clip(1-(d-30)/170,0,1);w=w*w*(3-2*w);h=np.clip(h,0,None)*w
edge=np.minimum.reduce([XX-x0,x0+(W-1)*S-XX,YY-y0,y0+(H-1)*S-YY]);h*=np.clip(edge/60,0,1)
for i in(446128,446129):   # level terraces under the two mosques
    q=shapely.convex_hull(shp(RD[i])).buffer(10);dd=shapely.distance(q,pts).reshape(H,W);lv=np.median(h[dd<5]);k=np.clip(1-dd/45,0,1);k=k*k*(3-2*k);h=h*(1-k)+lv*k;print(i,'level',round(lv,1))
h[h<.3]=0;print('hill max',h.max().round(1),'square',h[int((-1930-y0)/S),int((1640-x0)/S)].round(1))
# hills beyond the map edge, only to be seen
bx=np.arange(2411,6411,100);by=np.arange(-6200,2400,100);BX,BY=np.meshgrid(bx,by);b=np.clip(dem(np.clip(BX,None,4560).ravel(),np.clip(BY,-5300,2200).ravel()).reshape(BX.shape)-55,0,None);b*=np.clip((BX-2411)/500,0,1)**.8;b*=np.clip((6300-BX)/1500,0,1)*np.clip((BY+6150)/900,0,1)*np.clip((2300-BY)/900,0,1);b=nd.gaussian_filter(b,.7);b[:,0]=0
json.dump([[x0,y0,S,W,H],np.round(h*10).astype(int).ravel().tolist(),[2411,-6200,100,len(bx),len(by)],np.round(b*10).astype(int).ravel().tolist()],open('site/east_terrain.json','w'),separators=(',',':'));np.savez('east.npz',h=h,x0=x0,y0=y0,S=S);print('hills max',b.max())
def gz(x,y):
    a=(x-x0)/S;b_=(y-y0)/S
    if a<0 or b_<0 or a>=W-1 or b_>=H-1:return 0.
    i,j=int(a),int(b_);u,v=a-i,b_-j;A,E_=h[j,i],h[j+1,i+1];return float(A+(h[j,i+1]-A)*u+(E_-h[j,i+1])*v if u>v else A+(h[j+1,i]-A)*v+(E_-h[j+1,i])*u)
