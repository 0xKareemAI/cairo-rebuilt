exec(open("gcommon.py").read())
from scipy import ndimage as nd
big=np.zeros((512,512))
for i,tx in enumerate((4803,4804)):
    for j,ty in enumerate((3379,3380)):
        im=cv2.imread(f"raw/g/t_{tx}_{ty}.png")[368:624,392:648,::-1].astype(float);big[j*256:j*256+256,i*256:i*256+256]=im[:,:,0]*256+im[:,:,1]+im[:,:,2]/256-32768
print("dem range",big.min(),big.max())
n=8192*256;RES=25.
x0,y0,x1,y1=BOX[3].bounds;x0-=600;y0-=600;y1=bx(29.964,31.106,30.064,31.266).bounds[3]+300;x1=BOX[2].bounds[2]
W=int((x1-x0)/RES)+1;H=int((y1-y0)/RES)+1
gx=x0+np.arange(W)*RES;gy=y0+np.arange(H)*RES
lon=lo0+gx/MX;lat=la0+gy/MY
px=(lon+180)/360*n-4803*256-.5;py=(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-3379*256-.5
print("px",px[0],px[-1],"py",py[0],py[-1])
B=G("osm_b.json");pyr=[(shape(e),e["tags"]) for e in B if e["tags"].get("roof:shape")=="pyramidal" and float(e["tags"].get("height",0))>10 and e["tags"].get("historic")]
d=nd.median_filter(big,5);YY,XX=np.meshgrid(py,px,indexing="ij")
h=nd.map_coordinates(d,[YY,XX],order=1,mode="nearest")
# take the pyramids themselves out of the ground and fill from around them
pts=[(i,j) for i in range(H) for j in range(W)]
m=np.zeros((H,W),bool);big3=unary_union([q.buffer(35) for q,t in pyr]);pm=prep(big3)
bxs=big3.bounds
for i in range(H):
    if not bxs[1]<gy[i]<bxs[3]:continue
    for j in range(W):
        if bxs[0]<gx[j]<bxs[2] and pm.contains(Point(gx[j],gy[i])):m[i,j]=1
f=h.copy();f[m]=np.nan;idx=nd.distance_transform_edt(m,return_distances=False,return_indices=True);f=h[idx[0],idx[1]]
for _ in range(60):
    g=nd.gaussian_filter(f,1.2);f[m]=g[m]
f=nd.gaussian_filter(f,.9);wide=nd.gaussian_filter(f,3)
c=wide>31;lab,k=nd.label(c);pi=lambda la,lo:(int(((la-la0)*MY-y0)/RES),int(((lo-lo0)*MX-x0)/RES))
l0=lab[pi(29.9792,31.1342)];core=lab==l0;dist=nd.distance_transform_edt(~core)*RES
w=np.clip(1-dist/160,0,1);w=w*w*(3-2*w);t=np.clip(f-21,0,None)*w
_n=((bx(29.964,31.106,30.020,31.266).bounds[3]-y0)/RES);t*=np.clip(1-(np.arange(H)-_n)/45,0,1)[:,None];t[:, -1]=0;t[:, -2]*=.3
sx,sy=P(dict(lat=29.97528,lon=31.13765))
for i in range(H):
    for j in range(W):
        if -52<gx[j]-sx<70 and abs(gy[i]-sy)<34:t[i,j]=min(t[i,j],.9)
print("plateau share",core.mean(),"max",t.max())
for nme,la,lo in(("Khufu",29.9792,31.1342),("Khafre",29.9761,31.1308),("Menkaure",29.9725,31.1282),("Sphinx",29.97528,31.13765),("GEM",29.9945,31.119),("Hadayek",29.975,31.108),("village",29.9755,31.143),("mena",29.985,31.133)):
    i,j=pi(la,lo);print(nme,round(t[i,j],1),"dem",round(f[i,j],1))
np.savez("terr.npz",t=t,x0=x0,y0=y0,res=RES);print(W,H)
v=(np.clip(t/90,0,1)*255).astype(np.uint8)[::-1];im=cv2.applyColorMap(v,cv2.COLORMAP_VIRIDIS);im=cv2.resize(im,None,fx=4,fy=4)
for q,_ in pyr:
    p=np.array([[(a-x0)/RES*4,(H-1-(b-y0)/RES)*4] for a,b in q.exterior.coords]).astype(int);cv2.polylines(im,[p],1,(255,255,255),1)
for b in BOX[2:]:
    p=np.array([[(a-x0)/RES*4,(H-1-(q-y0)/RES)*4] for a,q in b.exterior.coords]).astype(int);cv2.polylines(im,[p],1,(0,0,255),2)
cv2.imwrite("terr.png",im)
