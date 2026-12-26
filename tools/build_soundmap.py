# Boils the city down to a 100 m sound map (how much road, foot street, building, green and water is around), plus mosques and cafes.
# Also cuts and packs the call to prayer. Run after sound_synth.py.   Output: site/soundmap.json, site/adhan.json
import json,base64,math,glob,subprocess,os,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
os.chdir(os.path.dirname(os.path.abspath(__file__)));J=lambda f:json.load(open('site/'+f))
X0,Y0,S,W,H=-12400,-10000,100,150,118;K=5  # K: finer cells while drawing
def tri(im,L,k):
    if k not in L or len(L[k])<2:return
    p,ix=L[k][0],L[k][1];d=ImageDraw.Draw(im);q=lambda i:((p[i*2]/10-X0)/S*K,(p[i*2+1]/10-Y0)/S*K)
    for i in range(0,len(ix),3):d.polygon([q(ix[i]),q(ix[i+1]),q(ix[i+2])],fill=1)
def down(a):return np.asarray(a,float).reshape(H,K,W,K).mean((1,3))
new=lambda:Image.new('L',(W*K,H*K));wat,grn=new(),new()
LS=[{r[0]:r[1:] for r in J(f+'.json')} for f in('layers','giza_layers','fill_layers')]
for L in LS:
    for k in('nile','pond'):tri(wat,L,k)
    for k in('green','field'):tri(grn,L,k)
road=np.zeros((3,H,W))
for f in('streets','giza_streets','fill_streets'):
    for e in J(f+'.json'):
        c,w,br,p=e[0],e[1]/10,e[3],e[4];n=3 if br else 2
        for i in range(n,len(p),n):
            a,b,x,y=p[i-n]/10,p[i-n+1]/10,p[i]/10,p[i+1]/10;l=math.hypot(x-a,y-b);m=int(l/12)+1
            for t in range(m):
                u=(t+.5)/m;gx=int((a+(x-a)*u-X0)/S);gy=int((b+(y-b)*u-Y0)/S)
                if 0<=gx<W and 0<=gy<H:road[min(2,c),gy,gx]+=l/m*(w if c else 4)
bim=np.zeros((H*K,W*K));bi=new();bd=ImageDraw.Draw(bi)
def poly(r):bd.polygon([((r[i]/10-X0)/S*K,(r[i+1]/10-Y0)/S*K) for i in range(0,len(r)-1,2)],fill=1)
for f in('buildings','giza_buildings'):
    for b in J(f+'.json'):poly(b[4][0])
for f in sorted(glob.glob('site/fill_b[0-9]*.json')):
    v=json.load(open(f))['v'];i=0
    while i<len(v):
        nr=v[i+4];i+=5
        for r in range(nr):
            n=v[i];i+=1;c=v[i:i+2*n];i+=2*n;q=[c[0],c[1]]
            for j in range(2,2*n,2):q+=[q[-2]+c[j],q[-1]+c[j+1]]
            if r==0:poly(q)
g=lambda a,s:gaussian_filter(a,s,mode='nearest');enc=lambda a,top:base64.b64encode(np.clip(np.rint(a/top*255),0,255).astype(np.uint8).tobytes()).decode()
w=down(wat);near=np.maximum(w,g(w,.8)*1.6)
CH=dict(big=(g(road[2],.55),1500),mid=(g(road[1],.55),3500),foot=(g(road[0],.55),900),wall=(g(down(bi),.5),1),green=(g(down(grn),.5),1),water=(np.minimum(1,near),1))
for k,(a,t) in CH.items():print(k,'p50',round(np.percentile(a,50),3),'p90',round(np.percentile(a,90),3),'max',round(a.max(),3),'top',t)
# mosques: every mapped minaret, named mosque and modelled landmark, one entry per 90 m
lm={q['id']:(q['far']['o'][0],-q['far']['o'][2]) for q in J('lm_far.json')}
M=[[*lm[k],h,1.5] for k,h in(('ali',82),('azhar',46),('hassan',70),('rifai',64),('hussein',40),('hakim',46),('tulun',40),('amr',34),('nasir',32),('zuweila',50),('muizz',48))]
import re
for L in LS[:2]:m=L['minarets'][0];M+=[[m[i]/10,m[i+1]/10,m[i+2]/10,1] for i in range(0,len(m),4)]
for f in('buildings','giza_buildings'):
    for b in J(f+'.json'):
        if re.search(r'mosque|masjid|مسجد',b[2] or '',re.I) and not re.search('مطبعة',b[2]):r=b[4][0];M.append([sum(r[::2])/len(r[::2])/10,sum(r[1::2])/len(r[1::2])/10,min(30,b[0]/10+12),.85])
o=[]
for m in M:
    if not any(math.hypot(m[0]-q[0],m[1]-q[1])<90 for q in o):o.append(m)
print('mosques',len(o))
C=[]
for L in LS[:2]:
    for s in L['signs'][0]:
        if s[6]in('cafe','restaurant','fast_food'):C.append([round(s[0]/10),round(s[1]/10),1 if s[6]=='cafe' else 2])
print('cafes',len(C))
json.dump(dict(x0=X0,y0=Y0,s=S,w=W,h=H,g={k:enc(*v) for k,v in CH.items()},mosques=[[round(a),round(b),round(c),d] for a,b,c,d in o],cafes=C),open('site/soundmap.json','w'),separators=(',',':'))
print('soundmap KB',os.path.getsize('site/soundmap.json')//1000)
# the call to prayer: the twelve phrases, cut before the words that follow, rumble taken out, nothing else changed
subprocess.run(['ffmpeg','-v','error','-y','-ss','1.9','-to','207.3','-i',os.environ.get('SND_SRC','/tmp/snd_src')+'/khalili.mp3','-af','afade=t=in:d=0.3,afade=t=out:st=203.9:d=1.5,highpass=f=110,volume=-1.5dB','-ac','1','-ar','24000','-c:a','libmp3lame','-b:a','48k','-map_metadata','-1','-write_xing','0','-id3v2_version','0','-f','mp3','site/adhan.json'],check=True)
print('adhan KB',os.path.getsize('site/adhan.json')//1000)
im=np.concatenate([np.clip(CH[k][0]/CH[k][1],0,1)[::-1] for k in CH],1);Image.fromarray((im*255).astype(np.uint8)).resize((W*6*2,H*2)).save('/tmp/snd_out/map.png')
