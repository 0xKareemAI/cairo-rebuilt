# Lettering for the shops: outlines for the 3D letters (site/stores.json) and the small painted signs, then packs the picture atlas (site/stores.webp).
# python3 stores_text.py <cells dir>
import json,sys,base64,io,math
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from PIL import Image,ImageEnhance
C=sys.argv[1];F='fonts/node_modules/@fontsource/%s/files/%s-%s-%s-normal.woff2'
def font(s,sub,w):
    f=TTFont(F%(s,s,sub,w));f.flavor=None;b=io.BytesIO();f.save(b);return f,hb.Font(hb.Face(b.getvalue()))
def outline(text,s,sub,w):
    f,h=font(s,sub,w);b=hb.Buffer();b.add_str(text);b.guess_segment_properties();hb.shape(h,b);gs=f.getGlyphSet();o=f.getGlyphOrder();x=0;cs=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        assert i.codepoint,(text,s);pen=DecomposingRecordingPen(gs);gs[o[i.codepoint]].draw(pen);ox,oy=x+p.x_offset,p.y_offset;c=[]
        for op,a in pen.value:
            if op=='moveTo':c=[a[0]]
            elif op=='lineTo':c.append(a[0])
            elif op=='qCurveTo':
                q=list(a);p0=c[-1];pts=[]
                for j in range(len(q)-1):
                    e=q[-1] if j==len(q)-2 else ((q[j][0]+q[j+1][0])/2,(q[j][1]+q[j+1][1])/2);pts.append((q[j],e))
                for ct,e in pts:
                    for t in(.34,.67,1):c.append(((1-t)**2*p0[0]+2*t*(1-t)*ct[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*ct[1]+t*t*e[1]))
                    p0=e
            elif op=='curveTo':
                p0=c[-1];c1,c2,e=a
                for t in(.25,.5,.75,1):c.append(tuple((1-t)**3*p0[k]+3*t*(1-t)**2*c1[k]+3*t*t*(1-t)*c2[k]+t**3*e[k] for k in(0,1)))
            elif op in('closePath','endPath'):
                q=[(u+ox,v+oy) for u,v in c]
                if len(q)>1 and q[0]==q[-1]:q.pop()
                if len(q)>2:cs.append(q)
        x+=p.x_advance
    ar=lambda q:sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q)))/2
    big=max(cs,key=lambda q:abs(ar(q)));sg=1 if ar(big)>0 else -1;out=[[q] for q in cs if ar(q)*sg>0]
    ins=lambda p,q:sum(((q[i][1]>p[1])!=(q[i-1][1]>p[1])) and p[0]<(q[i-1][0]-q[i][0])*(p[1]-q[i][1])/(q[i-1][1]-q[i][1])+q[i][0] for i in range(len(q)))%2
    for q in cs:
        if ar(q)*sg<0:
            c=[o for o in out if ins(q[0],o[0])]
            if c:min(c,key=lambda o:abs(ar(o[0]))).append(q)
    X=[p[0] for o in out for p in o[0]];Y=[p[1] for o in out for p in o[0]];x0,x1,y0,y1=min(X),max(X),min(Y),max(Y);k=1000/(y1-y0)
    r=[[[round((v-m)*k) for p in q for v,m in((p[0],(x0+x1)/2),(p[1],y0))] for q in o] for o in out];return [round((x1-x0)*k),r]
W={'tarek_ar':('ابو طارق','lalezar','arabic',400),'tarek':('ABOU TAREK','changa','latin',700),'kosh_ar':('كشري','rakkas','arabic',400),'kosh':('KOSHARY','changa','latin',700),'sweets_ar':('حلواني','rakkas','arabic',400),'sweets':('SWEETS','changa','latin',700),
 'groppi_ar':('جروبي','aref-ruqaa','arabic',700),'groppi':('GROPPI','reem-kufi','latin',700),'abd_ar':('العبد','lalezar','arabic',400),'abd':('EL ABD','changa','latin',700),'horreya_ar':('الحرية','reem-kufi','arabic',700),'horreya':('EL HORREYA','reem-kufi','latin',700),'felfela_ar':('فلفلة','rakkas','arabic',400),'felfela':('FELFELA','changa','latin',700),'qahwa':('قهوة','aref-ruqaa','arabic',700)}
J={k:outline(*v) for k,v in W.items()};json.dump(J,open('site/stores.json','w'),separators=(',',':'));print({k:(v[0],sum(len(q)//2 for o in v[1] for q in o)) for k,v in J.items()})
# painted signs: big line, small line, ground, letter, font
S=[('كشك الأمل','سجاير · حلويات · مثلجات','#b3161a','#ffffff','Lalezar'),('كشك أم حسن','شحن رصيد','#0f4f9c','#ffe45a','Lalezar'),('سناكس','مثلجات وعصاير','#e6b012','#8e1010','Rakkas'),('فول بالزيت الحار','عربية البركة','#a31512','#ffe25a','Rakkas'),
 ('كبدة إسكندراني','سجق · مخ · بانيه','#c4170f','#ffd93a','Lalezar'),('درة مشوي','على الفحم','#1e6b32','#ffe97a','Rakkas'),('بطاطا سخنة','بالفرن','#7a3512','#ffdf9a','Rakkas'),('تمر هندي وسوبيا','عرقسوس · خروب','#1560a8','#ffffff','Lalezar'),
 ('كافيه ريش','CAFÉ RICHE','#a9a18c','#6a1210','Aref Ruqaa'),('ما شاء الله','','#eef6ee','#0d6b34','Aref Ruqaa'),('كشري','KOSHARY','#173a8c','#ffffff','Lalezar'),('فلفلة','FELFELA','#3a2010','#e8c27a','Rakkas'),
 ('مقهى الحرية','EL HORREYA','#d9c79a','#3a2410','Reem Kufi'),('قهوة الفيشاوي','EL FISHAWI','#23140b','#e2b45e','Aref Ruqaa'),('أهلا وسهلا','مفتوح','#120606','#ff4a2a','Changa'),('شحن رصيد','كروت · فواتير','#f3f3ef','#c4161a','Lalezar')]
FW={'Aref Ruqaa':('aref-ruqaa',700),'Rakkas':('rakkas',400),'Reem Kufi':('reem-kufi',700),'Lalezar':('lalezar',400),'Changa':('changa',700)}
css=''
for n,(s,w) in FW.items():
    for sub in('arabic','latin'):css+=f"@font-face{{font-family:'{n}{'L' if sub=='latin' else ''}';font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(F%(s,s,sub,w),'rb').read()).decode()})}}"
h=''.join(f'<div style="background:linear-gradient(90deg,{bg},{bg} 60%,color-mix(in srgb,{bg} 80%,#000));color:{fg};border:{5 if i%2 else 0}px solid {fg}"><b style="font-family:\'{f}\'">{a}</b>'+(f'<u style="font-family:\'{f}L\',\'{f}\'" dir="{"ltr" if b[0]<"z" else "rtl"}">{b}</u>' if b else '')+'</div>' for i,(a,b,bg,fg,f) in enumerate(S))
from playwright.sync_api import sync_playwright as P
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=2048,height=512));g.set_content(f'''<!doctype html><meta charset=utf8><style>{css}*{{box-sizing:border-box;margin:0}}body{{width:2048px;height:512px;display:grid;grid-template-columns:repeat(4,512px);grid-auto-rows:128px}}div{{overflow:hidden;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1}}b{{direction:rtl;white-space:nowrap;font-weight:inherit}}u{{text-decoration:none;font-size:25px;white-space:nowrap}}</style>{h}''')
    print(g.evaluate("""async()=>{for(const f of document.fonts)await f.load();for(const d of document.querySelectorAll('div')){const t=d.querySelector('b'),u=d.querySelector('u'),ca=/Rakkas|Aref/.test(t.style.fontFamily);t.style.lineHeight=ca?1.42:1.12;if(ca&&u)u.style.marginTop='-9px';let s=88;do t.style.fontSize=(s-=2)+'px';while((t.offsetWidth>460||t.offsetHeight>(u?92:120))&&s>24)}return [...document.fonts].map(f=>f.status).join()}"""));g.screenshot(path=C+'/signs.png')
dim=lambda im,k:ImageEnhance.Brightness(im).enhance(k)
A=Image.new('RGB',(2048,3072),(90,85,75))
N=['grocery','pharmacy','bakery','butcher','sweets','books','clothes','shoes','fabric','perfume','mobiles','hardware','cafe','resto','juice','salon'];o=lambda n:ImageEnhance.Color(Image.open(f'{C}/{n}.png').convert('RGB')).enhance(1. if n=='signs' else .74)
for i,n in enumerate(N):A.paste(o(n),(i%4*512,i//4*512))
for n,q in(('v_sweets',(0,2048)),('v_wood',(512,2048)),('v_steel',(0,2304)),('v_goods',(512,2304)),('f_drinks',(1024,2048)),('f_dairy',(1280,2048)),('f_chips',(1536,2048)),('f_news',(1792,2048))):A.paste(dim(o(n),{'v_steel':.66,'v_sweets':.85}.get(n,1)),q)
A.paste(o('signs'),(0,2560));A.save('site/stores.webp',quality=82,method=6);A.resize((1024,1536),3).save('site/stores_s.webp',quality=82,method=6);A.resize((1024,1536)).save(C+'/atlas.jpg')
# where the modelled bazaar already has its own stalls and carpets (1 m squares), so no second shop is put there
import gzip,numpy as np
c=set()
for n in('khan','muizz'):
    q=json.load(open(f'site/lm_{n}.json'));b=np.frombuffer(gzip.decompress(base64.b64decode(q['d'])),np.uint8);N=q['nv'];o=0;P=[]
    for k in range(3):d=b[o:o+N].astype(np.int32)|b[o+N:o+2*N].astype(np.int32)<<8;v=np.cumsum(d)&0xffff;P.append(np.where(v>32767,v-65536,v)*q['s']+q['o'][k]);o+=2*N
    m=(P[1]>.25)&(P[1]<2.8);c|=set(zip(np.floor(P[0][m]).astype(int).tolist(),np.floor(-P[2][m]).astype(int).tolist()))
print('near Fishawi',[p for p in sorted(c) if abs(p[0]-2045)<6 and abs(p[1]+188)<6]);J['busy']=[v for x,y in sorted(c) for v in(x-1860,y+270)];json.dump(J,open('site/stores.json','w'),separators=(',',':'))
