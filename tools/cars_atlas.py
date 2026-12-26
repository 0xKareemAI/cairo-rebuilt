# Draws the shut lines (distance field), panel numbers, liveries and lettering used by the vehicle shader -> site/cars.webp
# red: distance to the nearest gap (0..4 cm)   green: panel number x32   blue: livery mask on the sides, lettering (distance field) lower down
import json,numpy as np,base64
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt as edt
W,H,SR,RR=1024,2368,256,128;R=np.full((H,W),255,np.uint8);G=np.zeros((H,W),np.uint8);B=np.zeros((H,W),np.uint8)
def segd(px,py,lines):
    d=np.full(px.shape,9.,np.float32)
    for l in lines:
        l=np.asarray(l,float)
        for (x0,y0),(x1,y1) in zip(l[:-1],l[1:]):
            dx,dy=x1-x0,y1-y0;q=dx*dx+dy*dy
            if q<1e-12:continue
            t=np.clip(((px-x0)*dx+(py-y0)*dy)/q,0,1);d=np.minimum(d,np.hypot(px-x0-t*dx,py-y0-t*dy))
    return d
for c in json.load(open('cars_atlas.json')):
    r=c['row'];z=(np.arange(W)+.5)/W*2*c['Lz']-c['Lz'];y=((np.arange(SR)+.5)-2)/(SR-4)*c['sh'];Z,Y=np.meshgrid(z,y);R[r*SR:r*SR+SR]=np.clip(segd(Z,Y,c['seams'])/.04,0,1)*255
    im=Image.new('L',(W,SR));dr=ImageDraw.Draw(im);k=lambda p:((p[0]+c['Lz'])/(2*c['Lz'])*W,p[1]/c['sh']*(SR-4)+2)
    for i,p in sorted(c['ids'],key=lambda a:-a[0]):dr.polygon([k(q) for q in p],fill=i*32)
    G[r*SR:r*SR+SR]=np.array(im);b=B[r*SR:r*SR+SR]
    if c['band']:
        y0,y1,z0,z1=c['band'];m=(Y>y0)&(Y<y1)&(Z>z0)&(Z<z1);q=(y1-y0)/2;b[m&((np.floor((Y-y0)/q)+np.floor(Z/q))%2==0)]=255
    if c['name']=='micro':b[(Y>.60)&(Y<.70)]=255;b[(Y>.725)&(Y<.745)]=255
    if c['name']=='bus':b[Y<1.16]=255;b[(Y>1.185)&(Y<1.215)]=255
    if c['name']=='pickup':b[(Y>.72)&(Y<.76)]=255;b[(Y>.775)&(Y<.79)]=255
    S,V=c['rmeta'];o=1536+r*RR;s=(np.arange(W)+.5)/W*S;v=((np.arange(RR)+.5)-1)/(RR-2)*V;SS,VV=np.meshgrid(s,v);R[o:o+RR]=np.clip(segd(SS,VV,[l[1:] if abs(l[0][1])<1e-9 and len(l)==4 and 0 else l for l in c['rse']])/.04,0,1)*255
    im=Image.new('L',(W,RR));dr=ImageDraw.Draw(im);[dr.polygon([(a/S*W,b_/V*(RR-2)+1) for a,b_ in p],fill=i*32) for i,p in c['rid']];G[o:o+RR]=np.array(im)
from playwright.sync_api import sync_playwright as P
f=lambda n,s,w:f"@font-face{{font-family:{n};font-weight:{w};unicode-range:{'U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC' if s=='arabic' else 'U+0000-00FF'};src:url(data:font/woff2;base64,{base64.b64encode(open(f'fonts/node_modules/@fontsource/{n}/files/{n}-{s}-{w}-normal.woff2','rb').read()).decode()})}}"
JS='''async()=>{for(const n of['700 80px cairo','400 80px lalezar'])await document.fonts.load(n,'مصر EGYPT ٣');const K=4,c=document.createElement('canvas');c.width=1024*K;c.height=768*K;const g=c.getContext('2d');g.scale(K,K);g.fillStyle='#000';g.fillRect(0,0,1024,768);g.fillStyle='#fff';g.textAlign='center';g.textBaseline='middle';
const T=(t,x,y,w,h,s,f)=>{do g.font=`${f} ${s}px ${f=='700'?'cairo':'lalezar'}`;while(g.measureText(t).width>w-14&&--s);g.save();g.beginPath();g.rect(x+1,y+1,w-2,h-2);g.clip();const m=g.measureText(t);g.textBaseline='alphabetic';g.fillText(t,x+w/2,y+h/2+(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2);g.restore()};
[...'٠١٢٣٤٥٦٧٨٩أبجدرس'].forEach((t,i)=>T(t,i*64,0,64,96,62,'700'));['ص','ط','ع','ف','ق','ل','م','ن','هـ','و','ى'].forEach((t,i)=>T(t,i*64,96,64,96,56,'700'));
T('مصر',256,192,256,64,50,'700');T('EGYPT',0,192,256,64,46,'700');T('تاكسى',768,192,256,64,56,'400');T('TAXI',512,192,256,64,50,'700');
['ما شاء الله','توكلت على الله','يا رب سترك','صلى على النبى'].forEach((t,i)=>T(t,(i%2)*512,256+(i>>1)*64,512,64,54,'400'));
['التحرير - الجيزة','العتبة - إمبابة','رمسيس - المعادى','السيدة عائشة - شبرا'].forEach((t,i)=>T(t,(i%2)*512,384+(i>>1)*64,512,64,50,'700'));
const O=(i,fn)=>{g.save();g.translate(i*128+64,576);fn();g.restore()};
O(0,()=>{for(const a of[0,Math.PI/4]){g.save();g.rotate(a);g.fillRect(-36,-36,72,72);g.restore()}g.fillStyle='#000';g.beginPath();g.arc(0,0,22,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(0,0,12,0,7);g.fill()});
O(1,()=>{g.beginPath();g.moveTo(0,46);g.bezierCurveTo(-90,-14,-34,-66,0,-22);g.bezierCurveTo(34,-66,90,-14,0,46);g.fill()});
O(2,()=>{g.beginPath();g.arc(0,0,48,0,7);g.fill();g.fillStyle='#000';g.beginPath();g.arc(18,-6,40,0,7);g.fill();g.fillStyle='#fff'});
O(3,()=>{for(let i=0;i<8;i++){g.save();g.rotate(i*Math.PI/4);g.beginPath();g.ellipse(0,-32,11,22,0,0,7);g.fill();g.restore()}g.beginPath();g.arc(0,0,9,0,7);g.fill()});
O(4,()=>{g.beginPath();g.moveTo(-54,0);g.quadraticCurveTo(0,-52,54,0);g.quadraticCurveTo(0,52,-54,0);g.fill();g.fillStyle='#000';g.beginPath();g.arc(0,0,22,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(0,0,10,0,7);g.fill()});
O(5,()=>{g.beginPath();for(let i=0;i<10;i++){const r=i%2?21:52,a=i*Math.PI/5-Math.PI/2;g.lineTo(Math.cos(a)*r,Math.sin(a)*r)}g.fill()});
return c.toDataURL('image/png').split(',')[1]}'''
with P() as p:
    b=p.chromium.launch();g=b.new_page();g.set_content('<style>'+f('cairo','arabic',700)+f('cairo','latin',700)+f('lalezar','arabic',400)+'</style>');d=g.evaluate(JS);b.close()
import io
a=np.array(Image.open(io.BytesIO(base64.b64decode(d))).convert('L'))>127;q=np.clip(.5+(edt(a)-edt(~a))/4/12,0,1);q=np.array(Image.fromarray((q*255).astype(np.uint8)).resize((1024,768),Image.BOX));B[1536:2304]=q
Image.fromarray(np.dstack([R,G,B])).save('site/cars.webp',lossless=True,quality=90,method=6);import os;print(os.path.getsize('site/cars.webp')//1024,'KB')
Image.fromarray(np.dstack([R,G,B])).save('/tmp/atlas.png')
