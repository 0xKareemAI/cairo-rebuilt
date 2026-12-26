# 27 invented outdoor adverts for site/ads.js, drawn as SVG with open-licence (OFL) fonts.
# Every brand, slogan and picture is made up. No phone numbers, people or real logos.   python3 ads_art.py -> site/ads.webp, site/ads_s.webp
import base64,os,sys,math,random
from playwright.sync_api import sync_playwright as P
from PIL import Image
F={'Aref Ruqaa':('aref-ruqaa',700),'Rakkas':('rakkas',400),'Reem Kufi':('reem-kufi',700),'Lalezar':('lalezar',400),'El Messiri':('el-messiri',700),'Changa':('changa',700),'Cairo':('cairo',700),'Lemonada':('lemonada',700),'Tajawal':('tajawal',700)}
css=''
for n,(s,w) in F.items():
    for sub,rng in(('arabic','U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF,U+200C-200E'),('latin','U+0000-00FF,U+2013-2026')):
        f=f'fonts/node_modules/@fontsource/{s}/files/{s}-{sub}-{w}-normal.woff2'
        if os.path.exists(f):css+=f"@font-face{{font-family:'{n}';font-weight:{w};unicode-range:{rng};src:url(data:font/woff2;base64,{base64.b64encode(open(f,'rb').read()).decode()})}}"
        else:print('missing',f)
R=random.Random(7)
def t(x,y,s,font,fill,txt,mw=0,a='middle',x_=''):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{F[font][1]}" font-size="{s}" fill="{fill}" text-anchor="{a}" direction="rtl" {f"data-w={mw}" if mw else ""} {x_}>{txt}</text>'
def en(x,y,s,font,fill,txt,mw=0,a='middle',sp=0,x_=''):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{F[font][1]}" font-size="{s}" fill="{fill}" text-anchor="{a}" letter-spacing="{sp}" {f"data-w={mw}" if mw else ""} {x_}>{txt}</text>'
def r(x,y,w,h,f,x_=''):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" {x_}/>'
def c(x,y,q,f,x_=''):return f'<circle cx="{x}" cy="{y}" r="{q}" fill="{f}" {x_}/>'
def e(x,y,a,b,f,x_=''):return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{f}" {x_}/>'
def p(d,f,x_=''):return f'<path d="{d}" fill="{f}" {x_}/>'
def g(x,y,s,b,rot=0):return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{b}</g>'
def lg(i,*st,v=1,x_=''):
    a='x1="0" y1="0" x2="0" y2="1"' if v==1 else 'x1="0" y1="0" x2="1" y2="0"' if v==0 else 'x1="0" y1="0" x2="1" y2="1"'
    return f'<linearGradient id="{i}" {a} {x_}>'+''.join(f'<stop offset="{o}" stop-color="{k[:7]}" stop-opacity="{int(k[7:9],16)/255 if len(k)>7 else 1}"/>' for o,k in st)+'</linearGradient>'
def rg(i,*st,at='cx=".5" cy=".5" r=".5"'):return f'<radialGradient id="{i}" {at}>'+''.join(f'<stop offset="{o}" stop-color="{k[:7]}" stop-opacity="{int(k[7:9],16)/255 if len(k)>7 else 1}"/>' for o,k in st)+'</radialGradient>'
def rays(x,y,n,l,f,x_=''):
    d=''
    for i in range(n):
        a=i/n*2*math.pi;b=a+math.pi/n;d+=f'M{x} {y}L{x+math.cos(a)*l:.0f} {y+math.sin(a)*l:.0f} {x+math.cos(b)*l:.0f} {y+math.sin(b)*l:.0f}z'
    return p(d,f,x_)
def palm(h,col,col2):
    s=p(f'M-6 0C-2 {-h*.4} -5 {-h*.7} 2 {-h}L10 {-h}C4 {-h*.7} 8 {-h*.4} 9 0z',col2)
    for k in range(9):
        a=-3.0+k*.36+(.15 if k%2 else 0);L=h*.46;x=math.cos(a)*L;y=math.sin(a)*L*.62;dr=h*.16
        s+=p(f'M5 {-h}Q{5+x*.55:.0f} {-h+y*1.2-6:.0f} {5+x:.0f} {-h+y+dr:.0f}Q{5+x*.45:.0f} {-h+y*.65+10:.0f} 5 {-h}z',col if k%2 else col2)
    return s
def leaf(x,y,s,rot,f='#3f9a35'):return g(x,y,s,p('M0 0C20 -26 62 -28 90 0C62 24 20 22 0 0z',f)+p('M4 0Q45 -5 86 0Q45 1 4 0z','#ffffff55'),rot)
def splash(x,y,s,f,seed=3,n=15):
    q=random.Random(seed);P_=[]
    for i in range(n*2):
        a=i/(n*2)*2*math.pi;l=(q.uniform(.95,1.45) if i%2 else q.uniform(.62,.76));P_.append((math.cos(a)*l*100,math.sin(a)*l*70))
    d=f'M{(P_[-1][0]+P_[0][0])/2:.0f} {(P_[-1][1]+P_[0][1])/2:.0f}'
    for i,(a,b) in enumerate(P_):n_=P_[(i+1)%len(P_)];d+=f'Q{a:.0f} {b:.0f} {(a+n_[0])/2:.0f} {(b+n_[1])/2:.0f}'
    s_=p(d+'z',f)
    for i in range(12):a=q.uniform(0,6.28);l=q.uniform(125,175);s_+=c(math.cos(a)*l,math.sin(a)*l*.7,q.uniform(3,9),f)
    return g(x,y,s,s_)
def villa(x,y,s,w='#f4ece0',gl='#2c4a5a'):
    return g(x,y,s,r(0,-60,150,60,w)+r(30,-104,110,46,'#e2d3bd')+r(20,-108,130,6,'#b98d5a')+r(-8,-64,96,6,'#b98d5a')+r(10,-50,60,42,gl)+r(82,-50,26,50,'#7a5634')+r(116,-46,24,30,gl)+r(42,-96,44,30,gl)+r(98,-96,30,30,gl)+''.join(r(10+i*15,-50,2,42,'#ffffff66') for i in range(1,4))+r(0,-14,70,14,'#e2d3bd'))
def stars(n,w,h,f,seed=1):
    q=random.Random(seed);return ''.join(c(round(q.uniform(0,w)),round(q.uniform(0,h)),round(q.uniform(.6,2.2),1),f) for _ in range(n))
def lantern(s,col,x=0,y=0):
    return g(x,y,s,p('M-3 -90h6v24h-6z','#c79a3c')+p('M0 -72C-20 -60 -24 -48 -26 -40H26C24 -48 20 -60 0 -72z','#d9ab48')+p('M-28 -40H28L22 26H-22z',col)+p('M-28 -40h56v6h-56zM-23 20h46v8h-46zM-30 28h60v9h-60z','#d9ab48')+p('M-2 -34h4v54h-4zM-16 -34l3 54h3l-3 -54zM16 -34l-3 54h-3l3 -54z','#d9ab48')+e(0,-6,9,17,'#fff4b8')+c(0,-6,40,col+'33' if len(col)==7 else col))
def mango(s):
    return g(0,0,s,p('M-78 20C-92 -40 -30 -92 34 -76C92 -62 104 4 66 48C28 88 -62 84 -78 20z','url(#mg)')+p('M-52 4C-52 -34 -20 -62 18 -62C-10 -48 -30 -22 -30 14C-38 26 -50 22 -52 4z','#fff6b055')+p('M26 -78q4 -14 16 -20l6 6q-10 6 -12 16z','#6b4a1e'))
def glass_tea(s):
    return g(0,0,s,e(0,152,120,20,'#00000040')+e(0,146,112,20,'#e9e2d2')+e(0,142,96,15,'#cfc6b2')+p('M-62 -110C-58 -40 -52 40 -44 126C-42 144 42 144 44 126C52 40 58 -40 62 -110z','#ffffff33')+p('M-58 -78C-54 -20 -48 60 -42 122C-40 138 40 138 42 122C48 60 54 -20 58 -78z','url(#tea)')+e(0,-78,58,10,'#e0792c')+e(0,-110,62,11,'none','stroke="#ffffffcc" stroke-width="4"')+p('M-50 -92C-46 -20 -40 60 -36 116L-26 122C-32 50 -38 -20 -40 -92z','#ffffff66')+p('M44 -92C42 -30 38 40 34 100L28 100C32 40 34 -30 36 -92z','#ffffff44')
      +leaf(-6,-92,.62,-38,'#4caf46')+leaf(0,-90,.55,-88,'#3a8f38')+leaf(-2,-92,.5,-140,'#5cbc52'))
def box_pack(s,front,side,top,body):
    return g(0,0,s,p('M-70 -120L50 -120 50 130 -70 130z',front)+p('M50 -120L92 -140 92 104 50 130z',side)+p('M-70 -120L-26 -142 92 -140 50 -120z',top)+body)
def tram(s,body='#e9c46a'):
    b=r(-190,-120,380,110,body,'rx="16"')+r(-198,-134,396,18,'#7a1f2a','rx="8"')+r(-190,-44,380,12,'#7a1f2a')
    for i in range(7):b+=r(-172+i*50,-104,40,48,'#ffe9a8','rx="4"')+r(-172+i*50,-104,40,48,'url(#wn)','rx="4"')
    b+=r(-150,-10,90,14,'#20202c')+r(60,-10,90,14,'#20202c')
    for x in(-130,-84,84,130):b+=c(x,6,15,'#14141c')+c(x,6,6,'#555')
    return g(0,0,s,b+p('M-40 -134L0 -186 40 -134','none','stroke="#20202c" stroke-width="6"')+r(-34,-190,68,5,'#20202c')+c(-186,-58,9,'#fff7c8')+p('M-186 -58L-420 -100V10z','url(#bm)'))
def sky(seed,w,base,f,mn=30,mx=130,win=None):
    q=random.Random(seed);x=0;s='';wi=''
    while x<w:
        bw=q.randint(24,58);h=q.randint(mn,mx);s+=r(x,base-h,bw+1,h+4,f)
        if q.random()<.35:s+=r(x+bw*.4,base-h-q.randint(8,22),3,24,f)
        if q.random()<.22:s+=e(x+bw/2,base-h,bw*.34,bw*.34,f)+r(x+bw/2-1,base-h-bw*.34-10,2,12,f)
        if win:
            for a in range(int(x)+5,int(x+bw)-6,9):
                for b in range(int(base-h)+7,int(base)-6,12):
                    if q.random()<.4:wi+=r(a,b,4,6,win)
        x+=bw
    return s+wi
D=[]   # (w,h,defs,body)
def ad(w,h,defs,body):
    i=len(D);import re
    ids=set(re.findall(r'id="(\w+)"',defs));s=defs+'\0'+body
    for k in ids:s=s.replace(f'id="{k}"',f'id="{k}_{i}"').replace(f'url(#{k})',f'url(#{k}_{i})')
    defs,body=s.split('\0');D.append((w,h,defs,body))
small=lambda x,y,f,s=11,txt='تطبق الشروط والأحكام',a='middle':t(x,y,s,'Tajawal',f,txt,a=a)
# ================= 2:1, eight of them
# 0 homes among gardens
ad(1024,512,lg('s',(0,'#f7b267'),(.55,'#fbe0b0'),(1,'#fff3dc'))+lg('h',(0,'#6f9a4a'),(1,'#365f2c'))+lg('h2',(0,'#94b660'),(1,'#5b8a3c')),
 r(0,0,1024,512,'url(#s)')+c(250,205,70,'#fff6d8')+c(250,205,110,'#fff6d855')+p('M0 330Q160 250 330 310T640 280T1024 320V512H0z','url(#h2)')+p('M0 390Q240 320 470 372T1024 350V512H0z','url(#h)')
 +villa(60,392,.95)+villa(238,408,1.18,'#fbf5ea')+villa(452,392,.9,'#f1e4cf')+g(40,430,1,palm(170,'#2f5a28','#4a3a22'))+g(225,440,1,palm(210,'#386b2e','#4a3a22'))+g(440,436,1,palm(150,'#2f5a28','#4a3a22'))
 +p('M0 440Q300 400 640 452T1024 446V512H0z','#2c4d26')+e(330,466,150,14,'#7fc3cf')+e(330,464,140,10,'#a6dbe2')
 +r(640,0,384,512,'#1d3b2f')+r(632,0,8,512,'#c79a4b')
 +g(832,74,.78,p('M0 -52A52 52 0 0 1 52 0V34H-52V0A52 52 0 0 1 0 -52z','none','stroke="#d8b06a" stroke-width="5"')+p('M0 -52V34M-52 0H52M-36 -37L36 34M36 -37L-36 34','none','stroke="#d8b06a" stroke-width="3"')+c(0,0,13,'#d8b06a'))
 +t(832,214,70,'Aref Ruqaa','#f3e3bf','تلال القمرية',340)+en(832,250,20,'El Messiri','#d8b06a','QAMARIYA HILLS',300,sp=6)
 +t(832,308,38,'El Messiri','#ffffff','بيتك وسط الخضرة',330)+r(682,334,300,2,'#d8b06a')+t(832,384,40,'Changa','#f6cf7a','مقدم ٥٪',320)+t(832,430,30,'Changa','#ffffff','وتقسيط على ٨ سنين',320)+small(832,484,'#b9c9bd',14))
# 1 mobile network
ad(1024,512,lg('b',(0,'#5b16c9'),(.6,'#8d2be2'),(1,'#d1248f'),v=2)+lg('ph',(0,'#19c6e6'),(1,'#5a28d8')),
 r(0,0,1024,512,'url(#b)')+''.join(p(f'M-20 {300+i*26}C200 {150+i*30} 320 {460-i*12} 560 {280+i*18}S900 {90+i*30} 1050 {210+i*22}','none',f'stroke="#ffffff" stroke-opacity="{.34-.05*i}" stroke-width="{16-2*i}"') for i in range(6))
 +g(230,262,1,r(-98,-188,196,376,'#120a2a','rx="30"')+r(-86,-176,172,352,'url(#ph)','rx="20"')+r(-26,-170,52,10,'#120a2a','rx="5"')+t(0,-60,76,'Changa','#fff','٥٠')+t(0,-10,34,'Changa','#fff','جيجا')+p('M-60 60H-34L-22 28 -4 96 12 44 22 60H60','none','stroke="#ffe600" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"')+r(-60,122,120,30,'#ffffff33','rx="15"'),-10)
 +''.join(g(x,y,s,r(-34,-26,68,46,k,'rx="14"')+p('M-14 18L-18 38 8 18z',k)+q) for x,y,s,k,q in((66,120,.9,'#ffe600',c(-12,-3,5,'#5b16c9')+c(4,-3,5,'#5b16c9')+c(20,-3,5,'#5b16c9')),(404,150,1,'#ffffff',p('M0 12C-22 -4 -14 -20 0 -10C14 -20 22 -4 0 12z','#e01f6a')),(70,412,.8,'#ffffff',p('M-10 -14L14 -3 -10 9z','#5b16c9'))))
 +t(720,176,74,'Lalezar','#ffffff','كلامك واصل',500)+t(720,262,74,'Lalezar','#ffe600','ونتك مش هيخلص',520)+t(720,322,30,'Tajawal','#ffffff','باقات السوشيال الجديدة لكل الخطوط',500)
 +r(560,372,320,92,'#ffffff','rx="46"')+t(690,440,64,'Lemonada','#5b16c9','نبضة',170)+p('M796 420h16l8 -22 14 44 12 -30 6 8h14','none','stroke="#d1248f" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"')+small(944,490,'#ffffffbb'))
# 2 bank, sober
coins=''.join(g(x,y,1,''.join(e(0,-k*13,46,14,'#b7852c')+e(0,-k*13-4,46,14,'#f0c65e')+e(0,-k*13-4,34,9,'#dba93e') for k in range(n))) for x,y,n in((120,420,4),(232,430,8),(344,420,13)))
ad(1024,512,lg('w',(0,'#ffffff'),(1,'#e6edf0')),
 r(0,0,1024,512,'url(#w)')+p('M0 0H470L340 512H0z','#0c4a5e')+p('M470 0h26L366 512h-26z','#e0a93b')+coins+g(390,250,1,p('M0 0C-4 -60 0 -100 16 -140','none','stroke="#3f8f52" stroke-width="9"')+leaf(4,-70,.8,-150,'#58ad62')+leaf(6,-90,.9,-28,'#3f8f52')+leaf(12,-128,.7,-100,'#74c47c'))
 +g(930,84,.9,p('M-40 24C-40 -20 -10 -36 0 -48C10 -36 40 -20 40 24z','#0c4a5e')+p('M-52 30H52v10H-52zM-30 -2h10v28h-10zM-6 -2h10v28h-10zM18 -2h10v28h-10z','#e0a93b'))+t(870,82,42,'Reem Kufi','#0c4a5e','بنك القافلة',250,'start')+en(870,112,17,'Reem Kufi','#5d7c88','AL QAFILA BANK',230,'end',2,)
 +t(972,244,62,'Cairo','#0c4a5e','فلوسك بتكبر معاك',530,'start')+t(972,306,36,'Cairo','#c98a1c','شهادة ادخار ٣ سنين بعائد شهري ثابت',540,'start')
 +r(690,358,284,62,'#0c4a5e','rx="6"')+t(832,400,30,'Cairo','#ffffff','اسأل في أقرب فرع',260)+small(972,470,'#6c838c',14,a='start'))
# 3 mango juice
ad(1024,512,rg('b',(0,'#ffe25a'),(.6,'#ffb01f'),(1,'#f07f0c'))+rg('mg',(0,'#ffe066'),(.55,'#ffb02e'),(1,'#e0561c'),at='cx=".38" cy=".3" r=".8"')+lg('jc',(0,'#ffc53a'),(1,'#f28a12'))+lg('can',(0,'#c33f0a'),(.18,'#ff8d1c'),(.45,'#ffc04a'),(.8,'#f0720c'),(1,'#a8330a'),v=0),
 r(0,0,1024,512,'url(#b)')+rays(290,270,18,900,'#fff3a0','opacity=".34"')+splash(290,300,2.0,'#ffcf3d',5)+splash(290,318,1.5,'#ff9d1a',9)
 +g(290,270,1,r(-68,-170,136,330,'url(#can)','rx="16"')+e(0,-170,60,13,'#d9d9d9')+e(0,-172,48,9,'#aeb4b8')+e(0,158,62,12,'#9a2e08')+t(0,-52,56,'Rakkas','#ffffff','فرفشة',128)+t(0,-14,24,'Lalezar','#7a2205','مانجو')+g(0,72,.52,mango(1))+leaf(20,26,.4,-60),-8)
 +g(108,404,.88,mango(1),-18)+g(478,420,.72,mango(1),20)+leaf(150,330,.9,-50)+leaf(470,350,.8,-120,'#58b043')
 +t(760,190,104,'Rakkas','#c2300a','مانجو بجد!',460,x_='stroke="#fff" stroke-width="12" paint-order="stroke" stroke-linejoin="round"')
 +t(760,270,46,'Lalezar','#7a2205','مش طعم مانجو.. دي مانجو',470)+g(760,392,1,r(-180,-62,360,112,'#c2300a','rx="56"')+t(0,22,82,'Rakkas','#ffe25a','عصير فرفشة',320)))
# 4 washing powder
shirt=p('M-60 -70L-22 -86C-14 -70 14 -70 22 -86L60 -70L92 -26L62 -4L52 -20V84H-52V-20L-62 -4L-92 -26z','#ffffff','stroke="#b9d9ef" stroke-width="4"')+p('M-30 -50V70M20 -30V74','none','stroke="#dcecf7" stroke-width="5"')
bub=''.join(c(x,y,q,'#ffffff44','stroke="#ffffffcc" stroke-width="2.5"')+c(x-q*.35,y-q*.35,q*.18,'#ffffff') for x,y,q in((60,90,30),(120,40,16),(490,70,24),(560,130,13),(40,330,18),(520,410,32),(590,350,14),(980,60,20),(930,120,10),(450,470,16)))
ad(1024,512,lg('b',(0,'#0a69c7'),(.55,'#23a5e8'),(1,'#a6e6fb'))+lg('pk',(0,'#0d4fae'),(1,'#1b86dc')),
 r(0,0,1024,512,'url(#b)')+bub+p('M0 470C120 400 200 450 300 430S480 400 600 450S880 420 1024 470V512H0z','#ffffff')+''.join(c(x,480-abs((x*37)%31),26+(x*13)%14,'#ffffff') for x in range(0,1040,44))
 +g(420,240,1.35,shirt,6)+g(196,280,1.18,box_pack(1,'url(#pk)','#0a3f8c','#4aa7ee',p('M-70 -30C-30 -70 20 -10 50 -40V60C10 90 -30 30 -70 70z','#ffffff')+t(-10,34,50,'Lalezar','#e0162b','ناصع',112)+t(-10,-66,30,'Lalezar','#ffe14a','مسحوق',100)+t(-10,104,17,'Changa','#ffffff','غسالات أوتوماتيك',108)))
 +t(790,172,92,'Lalezar','#ffffff','أبيض.. أبيض!',430,x_='stroke="#0a4f9c" stroke-width="10" paint-order="stroke"')+t(790,238,40,'Changa','#083d7c','البقع تطلع من أول غسلة',430)
 +g(792,336,1,p('M-190 -44H190L170 44H-190z','#e0162b')+t(0,20,54,'Lalezar','#ffffff','٣ كيلو + كيلو هدية',340)))
# 5 film
ad(1024,512,lg('n',(0,'#0c1030'),(.6,'#2a2050'),(1,'#a13f4e'))+lg('wn',(0,'#ffffff55'),(1,'#ffb34a55'))+lg('bm',(0,'#fff2b000'),(1,'#fff2b0aa'),v=0)+lg('dk',(0,'#0c103000'),(.35,'#0c1030dd'),(1,'#0c1030ee'),v=0)+rg('mo',(0,'#fff6d8'),(.6,'#ffe7ae'),(1,'#ffe7ae00')),
 r(0,0,1024,512,'url(#n)')+stars(110,1024,250,'#ffffffcc',4)+c(560,150,120,'url(#mo)')+c(560,150,62,'#fff3cf')+sky(11,1024,392,'#191638',60,200,'#ffc96a')+sky(5,1024,420,'#0b0a1e',30,120,'#ff9f4a55')
 +r(0,418,1024,94,'#07060f')+p('M0 452L1024 436M0 484L1024 462','none','stroke="#c98a4a" stroke-width="3"')+g(330,436,1.12,tram(1))+p('M0 226Q500 246 1024 214','none','stroke="#05050c" stroke-width="3"')
 +r(560,0,464,418,'url(#dk)')+t(790,262,112,'Aref Ruqaa','#ffd98a','ترام نص الليل',410,x_='stroke="#0b0a1e" stroke-width="10" paint-order="stroke"')+t(790,344,30,'El Messiri','#ffffff','كل محطة.. وليها حكاية',380)
 +r(650,366,280,46,'#a3182c')+t(790,398,27,'Changa','#ffffff','في جميع دور العرض',250)+en(800,482,14,'El Messiri','#a99bc0','MIDNIGHT TRAM  ·  A FILM FROM CAIRO',400,sp=2))
# 6 tea
ad(1024,512,lg('b',(0,'#6e1414'),(1,'#a51d1a'),v=0)+lg('tea',(0,'#e8842e'),(.5,'#b23c10'),(1,'#5c1406'))+lg('wd',(0,'#c98f4e'),(1,'#7a4a20')),
 r(0,0,1024,512,'url(#b)')+''.join(g(x,y,.6,p('M0 -40L10 -10 40 0 10 10 0 40 -10 10 -40 0 -10 -10z','#ffffff14')+c(0,0,56,'none','stroke="#ffffff10" stroke-width="4"')) for x in range(30,1024,74) for y in range(30,420,74))
 +r(0,404,1024,108,'url(#wd)')+''.join(r(0,404+k*27,1024,2,'#5c361655') for k in range(1,4))+g(250,272,1.18,glass_tea(1))+p('M206 122C176 84 236 64 206 22M262 118C236 82 292 62 262 16','none','stroke="#ffffff55" stroke-width="9" stroke-linecap="round"')
 +g(424,356,.62,box_pack(1,'#d9a23a','#8e6416','#f0c876',c(-10,-6,54,'#8e1418')+t(-10,14,48,'Rakkas','#ffe9b8','شاي',90)+t(-10,96,30,'Rakkas','#6e1414','الدكة',110)))+''.join(g(x,y,.3,p('M-30 -26L0 -40 30 -26V22L0 38 -30 22z','#fffaf0')+p('M0 -12V38L30 22V-26z','#e6dcc8')+p('M0 -12V38L-30 22V-26z','#f6eedd')) for x,y in((128,452),(156,460),(350,458)))
 +t(760,190,132,'Rakkas','#ffe2a0','شاي الدكة',430)+t(760,270,54,'Aref Ruqaa','#ffffff','مزاجك مظبوط',420)+r(610,300,300,3,'#e6b65a')+t(760,350,30,'El Messiri','#ffd9b0','أوراق مختارة · نكهة تقيلة',420)+t(760,470,26,'Lalezar','#3a1c08','ناعم · خشن · بالنعناع',400))
# 7 Ramadan series
ad(1024,512,lg('n',(0,'#04283c'),(.65,'#0b5a66'),(1,'#e8a24c')),
 r(0,0,1024,512,'url(#n)')+stars(80,1024,220,'#fff',9)+p('M150 60A74 74 0 1 0 214 172A58 58 0 1 1 150 60z','#ffe8ad')+sky(21,1024,360,'#083a48',50,150,'#ffd36a')
 +r(0,356,1024,156,'#1b1420')+''.join(r(x,338-(x*7)%30,70+(x%3)*20,180,'#33222c') for x in range(0,1024,128))+''.join(r(x+14,366-(x*7)%30,16,20,'#ffcf6a')+r(x+42,366-(x*7)%30,16,20,'#ff9d4a') for x in range(0,520,128))
 +p('M0 34Q260 128 520 40Q780 -20 1024 46','none','stroke="#2a1a14" stroke-width="4"')+''.join(lantern(s,k,x,y) for x,y,s,k in((90,146,.62,'#e0373c'),(258,176,.86,'#1f9e8a'),(420,150,.66,'#f09a24'),(960,150,.55,'#e0373c')))
 +p('M36 336V262M196 336V250M36 268Q116 292 196 256','none','stroke="#4a3540" stroke-width="4"')+''.join(r(54+i*30,278-i*3,22,34,k) for i,k in enumerate(('#e0373c','#e8e2d4','#1f9e8a','#f09a24')))+g(330,330,1,r(-30,-62,60,52,'#a9b4b4','rx="8"')+r(-26,-10,6,12,'#4a3540')+r(20,-10,6,12,'#4a3540')+e(0,-62,30,7,'#c6cfcf'))+g(452,336,1,r(-3,-40,6,40,'#4a3540')+p('M-36 -66A40 40 0 0 0 26 -26z','#c6cfcf')+r(-16,-62,4,22,'#4a3540','transform="rotate(45 -14 -50)"'))+''.join(r(x-1,y,2.5,h_,'#d9ab48') for x,y,h_ in((90,56,34),(258,82,18),(420,58,34),(960,38,64)))
 +t(730,232,122,'Aref Ruqaa','#ffe8ad','حكاوي السطوح',520,x_='stroke="#04283c" stroke-width="12" paint-order="stroke"')+r(620,284,222,46,'#04283c','rx="8"')+t(731,318,34,'El Messiri','#ffffff','مسلسل رمضان',210)
 +r(540,400,430,66,'#e8a24c','rx="8"')+t(755,446,36,'Lalezar','#1b1420','كل يوم.. بعد الفطار على طول',400))
# ================= 3:1, three
def tile(x,y,s,a,b,k):
    q=r(0,0,100,100,b)+p('M50 4C66 30 70 34 96 50C70 66 66 70 50 96C34 70 30 66 4 50C30 34 34 30 50 4z',a)+c(50,50,14,k)+''.join(p(f'M{u} {v}m-24 0a24 24 0 0 1 48 0a24 24 0 0 1 -48 0',k,'opacity=".9"')+c(u,v,12,b) for u,v in((0,0),(100,0),(0,100),(100,100)))+r(0,0,100,100,'none','stroke="#ffffff" stroke-width="3"')
    return f'<svg x="{x}" y="{y}" width="{s}" height="{s}" viewBox="0 0 100 100">{q}</svg>'
ad(1024,341,lg('f',(0,'#f5efe400'),(.35,'#f5efe4'),v=0),
 r(0,0,1024,341,'#f5efe4')+''.join(tile(i*86-10,j*86-2,86,'#1d5c8c' if (i+j)%2 else '#c2562c','#f7f2e6' if (i+j)%2 else '#f0d9a8','#e0a030' if (i+j)%2 else '#1d5c8c') for i in range(6) for j in range(4))+r(380,0,160,341,'url(#f)')
 +t(764,134,80,'El Messiri','#1d3f5c','نقوشي',300)+t(764,48,30,'El Messiri','#c2562c','سيراميكا',240)+t(764,222,38,'Reem Kufi','#333333','بلاط له أصل وفصل',420)+r(664,240,200,3,'#c2562c')+t(764,278,24,'Tajawal','#555555','حمامات · مطابخ · أرضيات',380)+t(764,314,20,'Tajawal','#1d5c8c','خصم ٢٠٪ على المجموعة الجديدة',400))
# 9 kitchens
kit=r(0,0,600,341,'#dfe6e2')+r(0,250,600,91,'#b98f63')+''.join(r(20+i*96,60,92,84,'#2f4f4a','rx="3"')+r(56+i*96,130,20,4,'#d8b06a') for i in range(3))+r(420,40,130,110,'#9aa3a3')+p('M400 150H570L540 110H430z','#7f8989')+''.join(r(20+i*96,196,92,92,'#2f4f4a','rx="3"')+r(56+i*96,208,20,4,'#d8b06a') for i in range(4))+r(404,196,150,92,'#3a3f40')+r(416,222,126,54,'#15181a')+''.join(c(424+i*22,208,5,'#d0d4d4') for i in range(6))+r(10,184,560,14,'#f3f1ec')+''.join(r(10+i*24,146,23,38,'#f4f6f4' if i%2 else '#e9eeea') for i in range(23))+e(480,180,30,6,'#444')+p('M452 178C452 150 508 150 508 178z','#d2452c')+c(480,152,5,'#222')+r(130,148,16,36,'#6aa84f','rx="4"')+c(138,140,16,'#4e8f3a')+r(206,160,40,24,'#fff','rx="5"')
ad(1024,341,'',kit+p('M560 0H1024V341H500z','#e8b23a')+t(782,118,72,'Changa','#23302e','ركن الشيف',380)+t(782,168,32,'Tajawal','#23302e','مطابخ ودواليب على مقاسك',400)+g(782,238,1,r(-170,-36,340,72,'#23302e')+t(0,14,36,'Changa','#e8b23a','المعاينة مجاناً',310))+t(782,312,20,'Tajawal','#4a3a10','ضمان ٥ سنين · تركيب في أسبوع',380))
# 10 sea resort, English first
ad(1024,342,lg('s',(0,'#8fd3f0'),(1,'#e9f7f4'))+lg('se',(0,'#0fa3b1'),(.6,'#2fc4c4'),(1,'#b8ecdf')),
 r(0,0,1024,341,'url(#s)')+c(180,70,34,'#fff7d6')+p('M0 130H1024V230H0z','url(#se)')+''.join(p(f'M{x} {140+(x*7)%60}q14 -6 28 0t28 0','none','stroke="#ffffff88" stroke-width="3"') for x in range(10,1000,66))+p('M0 214C160 196 320 234 520 212S880 226 1024 206V342H0z','#f6e3b8')+p('M0 214C160 196 320 234 520 212S880 226 1024 206','none','stroke="#fff" stroke-width="8"')
 +''.join(g(x,y,s,p('M-4 0L4 0 3 -84 -3 -84z','#8a6a44')+p('M0 -104C-50 -96 -66 -70 -70 -58C-46 -66 -30 -66 -18 -58C-8 -66 8 -66 18 -58C30 -66 46 -66 70 -58C66 -70 50 -96 0 -104z',k)+p('M0 -104C-14 -92 -18 -72 -18 -58C-8 -66 8 -66 18 -58C18 -72 14 -92 0 -104z','#ffffff')+p('M16 -8L74 -22 78 -14 22 0z','#ffffff')+r(26,-4,4,14,'#8a6a44')+r(66,-10,4,18,'#8a6a44')) for x,y,s,k in((110,302,1,'#e8574a'),(270,286,.8,'#f0a93a'),(400,310,1.05,'#e8574a')))
 +g(452,148,.7,p('M0 0C30 14 90 14 124 0L112 24H14z','#ffffff')+p('M56 -4V-96L112 -8zM50 -4V-84L10 -8z','#ffffff'))
 +en(790,112,62,'Reem Kufi','#0b5563','MARSA LULWA',420,sp=2)+t(790,166,40,'Aref Ruqaa','#0b5563','مرسى لولوة · الساحل الشمالي',420)+r(612,246,356,54,'#0b5563','rx="27"')+t(790,284,30,'Tajawal','#ffffff','شاليهات على أول صف بحر',320)+small(790,328,'#7a6a48',13))
# ================= 4:1, four
past=''.join(g(x,y,s,p('M-60 -12C-40 -24 40 -24 60 -12L50 12C34 22 -34 22 -50 12z','#f3c65a')+''.join(p(f'M{-44+i*18} -18L{-52+i*18} 16','none','stroke="#cf962c" stroke-width="4"') for i in range(6))+e(56,0,8,13,'#b87a1c'),a) for x,y,s,a in((70,60,.9,20),(170,40,.7,-30),(90,150,1.05,-14),(200,120,.95,34),(300,56,.8,8),(58,222,.8,40),(180,206,1,-6),(290,168,.9,-40),(300,232,.75,16),(390,120,.6,50)))
ad(1024,256,'',r(0,0,1024,256,'#c71f2d')+r(0,0,440,256,'#f7e3b0')+p('M400 0C470 80 380 170 450 256H1024V0z','#c71f2d')+past+g(490,128,.88,p('M-74 -118H74V104C40 124 -40 124 -74 104z','#1c7a3e')+r(-74,-118,148,22,'#e8b83a')+e(0,-4,60,48,'#ffffff')+t(0,12,40,'Rakkas','#c71f2d','لفلوفة',108)+t(0,82,24,'Lalezar','#ffe9a8','مكرونة'),-6)
 +t(790,112,92,'Rakkas','#ffffff','لفلوفة',300)+t(790,172,40,'Lalezar','#ffd95a','مكرونة بتلمّ العيلة',400)+t(790,224,24,'Changa','#ffffff','مش بتعجّن.. جربيها',360))
moto=p('M-90 20a26 26 0 1 0 1 0zM80 20a26 26 0 1 0 1 0z','#1a1a1a')+c(-90,46,11,'#ccc')+c(80,46,11,'#ccc')+p('M-104 26C-96 -10 -60 -16 -30 -10L-6 22H30L52 -46H78L70 -30L92 40H74L58 6L40 40H-60C-60 20 -90 10 -104 26z','#ff5a1f')+r(-112,-78,70,62,'#ffffff','rx="6"')+t(-77,-38,24,'Lemonada','#ff5a1f','فُريرة',64)+p('M44 -52h30','none','stroke="#1a1a1a" stroke-width="8" stroke-linecap="round"')
ad(1024,256,'',r(0,0,1024,256,'#ffcf1a')+''.join(p(f'M0 {y}H{l}l14 8H0z','#ffffff','opacity=".8"') for y,l in((60,150),(104,90),(150,120),(196,70)))+g(290,126,1.25,moto)+r(0,206,1024,50,'#2b2b2b')+''.join(r(x,228,60,6,'#ffcf1a') for x in range(20,1024,120))
 +t(745,98,56,'Lemonada','#1a1a1a','فُريرة.. بيجيلك طيران',500)+t(760,162,42,'Changa','#d33a08','أول ٣ طلبات التوصيل علينا',480))
ad(1024,256,lg('dr',(0,'#ff6b6b'),(1,'#b5121f')),r(0,0,1024,256,'#f4fbfa')+r(0,0,1024,14,'#0aa59a')+r(0,242,1024,14,'#0aa59a')+g(130,150,.98,p('M0 -110C30 -56 60 -30 60 12A60 60 0 0 1 -60 12C-60 -30 -30 -56 0 -110z','url(#dr)')+p('M-34 14A34 34 0 0 0 -6 46','none','stroke="#ffffffaa" stroke-width="9" stroke-linecap="round"'))
 +''.join(g(250+i*62,134,.86,r(-20,-84,40,150,'#ffffff','rx="18" stroke="#8fc9c5" stroke-width="4"')+p(f'M-18 {-6+i*12}H18V46A18 18 0 0 1 -18 46z',k)+r(-26,-94,52,16,'#0aa59a','rx="5"')) for i,k in enumerate(('#d23a45','#e8b23a','#4aa7de')))
 +t(720,98,66,'Cairo','#0a6b66','اطمن على نفسك',480)+t(720,150,32,'Tajawal','#333333','باقات تحاليل شاملة بأسعار تناسبك',500)+g(720,204,1,r(-190,-30,380,58,'#0aa59a','rx="29"')+t(0,12,36,'Cairo','#ffffff','معامل قطرة',320)))
ad(1024,256,'',''.join(p(f'M{i*130-90} 256L{i*130} 0H{i*130+132}L{i*130+42} 256z',k) for i,k in enumerate(('#e63946','#f4803c','#f7c948','#4caf6d','#2a9dc9','#3f51b5','#8e3fa8','#e0559a','#e63946')))+r(320,34,650,188,'#ffffff')+g(170,128,1.05,r(-14,-6,28,110,'#8a5a2c','rx="12"')+r(-52,-30,104,30,'#c9ccd0')+p('M-52 -30V-86C-40 -98 -30 -80 -20 -94C-8 -106 6 -84 18 -96C30 -104 42 -84 52 -92V-30z','#e63946'),24)
 +t(790,122,80,'Lalezar','#222222','دهانات فُرشة',330)+t(790,184,32,'Changa','#e63946','لوّن حيطانك.. لوّن يومك',340)+g(430,128,.78,p('M-70 -50H70L60 70C30 84 -30 84 -60 70z','#d7dade')+e(0,-50,70,16,'#2a9dc9')+p('M20 -40C24 0 40 0 36 30C34 40 24 40 24 28C22 10 10 0 8 -38z','#2a9dc9')+p('M-70 -50C-70 -120 70 -120 70 -50','none','stroke="#8d9296" stroke-width="6"')+t(-14,56,28,'Lalezar','#444','فُرشة')))
# ================= squares, four
ad(512,512,'',r(0,0,512,512,'#e9e4d6')+''.join(r(0,y,512,3,'#cfc8b6') for y in range(0,512,64))+r(30,30,452,452,'none','stroke="#7a2a22" stroke-width="10"')+t(256,180,74,'Lalezar','#7a2a22','هذه المساحة',400)+t(256,290,104,'Lalezar','#1f3f66','للإعلان',400)+t(256,370,36,'Changa','#444444','المكان متاح الآن',360)+t(256,440,26,'Tajawal','#7a2a22','الاستعلام لدى إدارة المبنى',380))
ad(512,512,rg('b',(0,'#eaff6a'),(.7,'#7ed321'),(1,'#2f9e2a'))+lg('bt',(0,'#0c7a3a'),(.3,'#4fd06a'),(.7,'#1fa04a'),(1,'#075a28'),v=0),
 r(0,0,512,512,'url(#b)')+''.join(c((i*83)%512,(i*131)%512,5+(i*7)%11,'#ffffff55','stroke="#ffffff99" stroke-width="2"') for i in range(26))
 +g(140,280,1,p('M-26 -190H26V-120C26 -90 58 -80 58 -40V170C58 186 -58 186 -58 170V-40C-58 -80 -26 -90 -26 -120z','url(#bt)')+r(-30,-206,60,26,'#ffe14a','rx="5"')+r(-58,-20,116,110,'#ffe14a')+t(0,46,33,'Lemonada','#0c7a3a','زقزق',104)+p('M-40 -36C-40 -70 -14 -84 -14 -120V-170','none','stroke="#ffffff88" stroke-width="9" stroke-linecap="round"'),-7)
 +''.join(g(x,y,s,c(0,0,60,'#f2d21c')+c(0,0,50,'#fff7c0')+''.join(p('M0 -5L16 -42A44 44 0 0 1 40 -18z','#f7e04a','transform="rotate(%d)"'%(k*45)) for k in range(8))) for x,y,s in((396,410,1.1),(270,452,.7)))+leaf(300,380,.9,-60)+leaf(330,370,.8,-110,'#58b043')
 +t(362,150,96,'Lemonada','#ffffff','زقزق',270,x_='stroke="#0c7a3a" stroke-width="12" paint-order="stroke"')+t(362,214,38,'Lalezar','#0c5a28','ليمون بالنعناع',260)+t(362,268,28,'Changa','#ffffff','ساقع ومفوّق',250))
cup=p('M-70 -60H70L54 90C50 104 -50 104 -54 90z','#ffffff')+p('M-66 -20H66L58 54H-58z','#2c6fbb')+e(0,-60,72,16,'#f3f6fb')+e(0,-62,60,11,'#ffffff')
ad(512,512,lg('b',(0,'#bfe3f7'),(1,'#f8fcff'))+lg('gr',(0,'#8cc152'),(1,'#4e8f2f')),
 r(0,0,512,512,'url(#b)')+e(110,90,60,18,'#fff')+e(150,78,44,18,'#fff')+e(420,120,54,16,'#fff')+p('M0 360C120 310 260 350 512 320V512H0z','url(#gr)')+g(256,372,1.4,cup+t(0,32,44,'Aref Ruqaa','#ffffff','هنادي',104))
 +''.join(g(x,y,s,p('M0 -30C26 -40 40 -14 30 10C22 30 8 40 0 44C-8 40 -22 30 -30 10C-40 -14 -26 -40 0 -30z','#d92638')+''.join(c(a,b,2.2,'#ffe08a') for a,b in((-14,-10),(0,-14),(14,-8),(-10,6),(6,4),(0,22)))+p('M-22 -32C-8 -26 8 -26 22 -32C10 -44 -10 -44 -22 -32z','#3f9a35')) for x,y,s in((92,426,1.05),(420,436,1.15),(150,470,.7)))
 +t(256,130,88,'Aref Ruqaa','#1d4f8f','زبادي هنادي',440)+t(256,196,34,'El Messiri','#c2264a','بالفراولة الطازة',360)+t(256,236,24,'Tajawal','#1d4f8f','من المزرعة.. للتلاجة',300))
ad(512,512,lg('h',(0,'#ff7a1a'),(1,'#e02f12'))+lg('cl',(0,'#0d3b8c'),(1,'#1fa8e0')),
 r(0,0,512,512,'url(#h)')+rays(80,70,14,300,'#ffd24a','opacity=".55"')+c(80,70,44,'#ffe27a')+p('M0 300L512 210V512H0z','url(#cl)')+t(330,100,64,'Changa','#ffffff','حر برّه',300)+g(256,250,1,r(-150,-46,300,92,'#ffffff','rx="14"')+r(-134,24,268,12,'#c9d6de','rx="6"')+c(126,-24,5,'#2fd36a')+t(-70,2,26,'Reem Kufi','#0d3b8c','نسايم'))
 +''.join(p(f'M{140+i*78} 310c-20 26 20 40 0 66','none','stroke="#bff0ff" stroke-width="9" stroke-linecap="round"') for i in range(4))+t(256,426,56,'Changa','#ffffff','نسايم جوّه',380)+t(256,478,28,'Tajawal','#d6f4ff','تكييف موفر للكهربا · ضمان ٥ سنين',440))
# ================= tall 1:2, eight (lamp-post boxes, street panels)
ad(256,512,'',r(0,0,256,512,'#fdf6e3')+r(0,0,256,150,'#26547c')+t(128,64,36,'Reem Kufi','#ffffff','مدارس',200)+t(128,118,38,'Reem Kufi','#ffd166','شجرة المعرفة',226)+g(128,384,.86,p('M-12 90C-8 40 -10 10 -14 -20L14 -20C10 10 8 40 12 90z','#8a5a2c')+c(-50,-50,42,'#4caf6d')+c(50,-50,42,'#2f8f58')+c(0,-88,50,'#5cc47e')+c(0,-40,46,'#3f9f62')+''.join(r(x,y,26,18,k,f'transform="rotate({a} {x} {y})" rx="2"') for x,y,k,a in((-70,-66,'#ef476f',-14),(34,-70,'#ffd166',12),(-16,-110,'#118ab2',-6),(-14,-46,'#f78c6b',10))))+t(128,206,30,'Changa','#ef476f','التقديم مفتوح',216)+t(128,244,24,'Tajawal','#26547c','من الحضانة للثانوي',216)+r(0,478,256,34,'#ef476f')+t(128,503,22,'Tajawal','#ffffff','أتوبيس لكل المناطق',226))
ad(256,512,lg('b',(0,'#5b16c9'),(1,'#d1248f'),v=2),r(0,0,256,512,'url(#b)')+t(128,84,44,'Lalezar','#ffffff','ادفع',200)+t(128,134,44,'Lalezar','#ffe600','بموبايلك',220)+g(128,284,1,r(-58,-110,116,220,'#120a2a','rx="18"')+r(-50,-102,100,204,'#ffffff','rx="12"')+c(0,-24,36,'#1fb87a')+p('M-16 -24L-4 -10 18 -38','none','stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"')+t(0,46,21,'Changa','#120a2a','تم الدفع')+r(-34,66,68,16,'#e4dcf5','rx="8"'),7)+r(34,428,188,60,'#ffffff','rx="30"')+t(128,472,42,'Lemonada','#5b16c9','نبضة',130))
ad(256,512,rg('b',(0,'#ffe25a'),(1,'#f58a10'))+rg('mg',(0,'#ffe066'),(.55,'#ffb02e'),(1,'#e0561c'),at='cx=".38" cy=".3" r=".8"')+lg('can',(0,'#c33f0a'),(.18,'#ff8d1c'),(.45,'#ffc04a'),(.8,'#f0720c'),(1,'#a8330a'),v=0),
 r(0,0,256,512,'url(#b)')+rays(128,300,16,480,'#fff3a0','opacity=".35"')+splash(128,330,.86,'#ff9d1a',4)+g(128,310,.88,r(-68,-150,136,300,'url(#can)','rx="16"')+e(0,-150,60,13,'#d9d9d9')+e(0,149,62,12,'#9a2e08')+t(0,-40,56,'Rakkas','#ffffff','فرفشة',128)+g(0,54,.55,mango(1)))+g(56,440,.42,mango(1),-20)+g(206,446,.36,mango(1),20)+t(128,92,64,'Rakkas','#c2300a','مانجو بجد!',226,x_='stroke="#fff" stroke-width="8" paint-order="stroke"')+t(128,500,26,'Lalezar','#7a2205','عصير فرفشة',200))
ad(256,512,lg('n',(0,'#0c1030'),(.6,'#2a2050'),(1,'#a13f4e'))+lg('wn',(0,'#ffffff55'),(1,'#ffb34a55'))+lg('bm',(0,'#fff2b000'),(1,'#fff2b0aa'),v=0),
 r(0,0,256,512,'url(#n)')+stars(60,256,260,'#fff',2)+c(180,92,36,'#fff3cf')+sky(31,256,350,'#191638',50,150,'#ffc96a')+r(0,348,256,164,'#07060f')+g(136,372,.56,tram(1))+t(128,230,58,'Aref Ruqaa','#ffd98a','ترام',200,x_='stroke="#0b0a1e" stroke-width="8" paint-order="stroke"')+t(128,284,46,'Aref Ruqaa','#ffd98a','نص الليل',210,x_='stroke="#0b0a1e" stroke-width="8" paint-order="stroke"')+r(28,412,200,36,'#a3182c')+t(128,438,22,'Changa','#ffffff','في دور العرض',180)+t(128,484,20,'El Messiri','#c9b9d8','كل محطة.. وليها حكاية',220))
ad(256,512,lg('s',(0,'#f7b267'),(1,'#fff3dc')),r(0,0,256,512,'#1d3b2f')+f'<svg x="0" y="150" width="256" height="186" viewBox="0 0 256 186">'+r(0,0,256,186,'url(#s)')+p('M0 120Q100 90 256 116V186H0z','#5b8a3c')+villa(24,140,.86)+villa(136,150,.8,'#fbf5ea')+g(20,170,.7,palm(150,'#2f5a28','#4a3a22'))+g(222,176,.7,palm(180,'#386b2e','#4a3a22'))+p('M0 160Q100 146 256 164V186H0z','#2c4d26')+'</svg>'+t(128,80,50,'Aref Ruqaa','#f3e3bf','تلال القمرية',226)+en(128,112,13,'El Messiri','#d8b06a','QAMARIYA HILLS',200,sp=3)+t(128,386,40,'Changa','#f6cf7a','مقدم ٥٪',200)+t(128,428,24,'Changa','#ffffff','تقسيط على ٨ سنين',216)+r(40,452,176,36,'none','stroke="#d8b06a" stroke-width="2"')+t(128,477,19,'Tajawal','#ffffff','القاهرة الجديدة',160))
reb=p('M-46 20L46 20 40 100 -40 100z','#c98a4a')+p('M-46 20L46 20 44 32 -44 32z','#8a4f20')+r(-5,-170,10,196,'#5a2c10')+c(0,-176,11,'#5a2c10')+r(-22,-158,44,7,'#3a1a08')+r(-4,100,8,44,'#3a3a3a')+p('M-2 -160V94M4 -160V94','none','stroke="#f6e8c8" stroke-width="1.6"')+p('M70 -120C104 -40 104 40 60 110','none','stroke="#5a2c10" stroke-width="7"')+p('M70 -120L60 110','none','stroke="#fff2d0" stroke-width="3"')
ad(256,512,'',r(0,0,256,512,'#e76f3c')+rays(128,300,20,500,'#f08a4c')+c(128,300,104,'#f6d9a0')+g(118,312,.86,reb,8)+t(128,74,54,'Aref Ruqaa','#3a120a','ليالي',200)+t(128,134,62,'Aref Ruqaa','#ffffff','الربابة',220)+r(0,436,256,76,'#3a120a')+t(128,468,24,'El Messiri','#f6d9a0','موسيقى شعبية ومواويل',230)+t(128,498,20,'El Messiri','#ffffff','كل خميس ٨ مساءً',210))
shoe=p('M-100 20C-104 -30 -92 -52 -80 -58C-60 -40 -34 -40 -16 -60C10 -30 50 -8 92 2C108 8 108 26 100 34H-96C-100 32 -100 26 -100 20z','#1f6fd6')+p('M-102 32H104V46C104 54 96 54 90 54H-92C-100 54 -102 48 -102 32z','#ffffff')+p('M-20 -46L14 -24M-34 -34L4 -10M-48 -30L-12 2','none','stroke="#fff" stroke-width="7" stroke-linecap="round"')+p('M20 26C44 6 70 4 100 14V32H20z','#ffd21f')+p('M-100 0C-84 -10 -66 -8 -58 32H-98z','#134a96')
ad(256,512,'',r(0,0,256,512,'#ffd21f')+p('M0 330L256 250V512H0z','#e01f2d')+t(128,84,56,'Lalezar','#1b1b1b','أوكازيون',226)+t(128,188,104,'Changa','#e01f2d','٥٠٪',220)+t(128,228,24,'Changa','#1b1b1b','على كل الموديلات',214)+g(128,330,1.08,shoe,-12)+t(128,450,52,'Lalezar','#ffffff','خطوة',180)+t(128,488,20,'Tajawal','#ffe9a8','أحذية لكل المشاوير',210))
ad(256,512,'',r(0,0,256,512,'#f2f0ec')+r(0,340,256,172,'#18a999')+t(128,72,38,'Reem Kufi','#222222','شوف الدنيا',216)+t(128,118,38,'Reem Kufi','#18a999','بوضوح',200)+g(128,226,.98,p('M-112 -30H-14C-10 26 -36 44 -62 44C-92 44 -112 18 -112 -30z','#bfe9f0','stroke="#1a1a1a" stroke-width="11"')+p('M112 -30H14C10 26 36 44 62 44C92 44 112 18 112 -30z','#bfe9f0','stroke="#1a1a1a" stroke-width="11"')+p('M-14 -24Q0 -36 14 -24','none','stroke="#1a1a1a" stroke-width="10"')+p('M-94 -14L-60 26M-74 -16L-46 16','none','stroke="#ffffffcc" stroke-width="7"'))+t(128,410,64,'Reem Kufi','#ffffff','لمحة',180)+t(128,446,24,'Tajawal','#ffffff','نضارات وعدسات',210)+t(128,486,20,'Tajawal','#d6fff9','كشف النظر مجاناً',200))
assert len(D)==27,len(D)
POS=[(i%4*1024,i//4*512) for i in range(8)]+[(0,1024+i*341) for i in range(3)]+[(1024,1024+i*256) for i in range(4)]+[(2048+i*512,1024) for i in range(4)]+[(2048+i*256,1536) for i in range(8)]
h=''.join(f'<svg class=ad style="left:{x}px;top:{y}px" width="{w}" height="{q}" viewBox="0 0 {w} {q}"><defs>{d}</defs>{b}</svg>' for (w,q,d,b),(x,y) in zip(D,POS))
page=f'<!doctype html><meta charset=utf8><style>{css}*{{margin:0}}body{{width:4096px;height:2048px;background:#222;position:relative}}.ad{{position:absolute;overflow:hidden}}</style>{h}'
JS='''async()=>{for(const f of document.fonts)await f.load();await document.fonts.ready;const bad=[];document.querySelectorAll('svg.ad').forEach((s,i)=>{const W=s.viewBox.baseVal.width,H=s.viewBox.baseVal.height,R=s.getBoundingClientRect(),k=W/R.width;for(const e of s.querySelectorAll('text')){const m=+e.dataset.w;let z=+e.getAttribute('font-size'),z0=z;while(m&&e.getComputedTextLength()>m&&z>6)e.setAttribute('font-size',z-=1);const b=e.getBoundingClientRect(),x0=(b.left-R.left)*k,x1=(b.right-R.left)*k;const y=(b.top+b.bottom)/2-R.top;if(x0<W*.012||x1>W*.988||y<0||y>H)bad.push([i,e.textContent,Math.round(x0),Math.round(x1),Math.round(y)]);if(z<z0*.7)bad.push([i,e.textContent,'shrunk',z0,z])}});return JSON.stringify([bad,[...document.fonts].filter(f=>f.status!=='loaded').map(f=>f.family)])}'''
if __name__=='__main__':
    with P() as q:
        b=q.chromium.launch();v=b.new_page(viewport=dict(width=4096,height=2048));v.set_content(page);print(v.evaluate(JS));v.screenshot(path='/tmp/ads.png')
    im=Image.open('/tmp/ads.png').convert('RGB');im.save('site/ads.webp',quality=82,method=6);im.resize((2048,1024),3).save('site/ads_s.webp',quality=80,method=6)
    print(os.path.getsize('site/ads.webp'),os.path.getsize('site/ads_s.webp'))
    im.crop((0,0,2048,1024)).save('/tmp/a1.png');im.crop((2048,0,4096,1024)).save('/tmp/a2.png');im.crop((0,1024,2048,2048)).save('/tmp/a3.png');im.crop((2048,1024,4096,2048)).save('/tmp/a4.png')
