# 16 invented street posters and leaflets for site/clutter.js, drawn with open-licence (OFL) Arabic fonts.
# Generic trades only: no phone numbers, people, parties or brands.   python3 posters.py -> site/posters.webp, site/posters_s.webp
import base64,os
from playwright.sync_api import sync_playwright as P
from PIL import Image
W={'Aref Ruqaa':('aref-ruqaa',700),'Rakkas':('rakkas',400),'Reem Kufi':('reem-kufi',700),'Lalezar':('lalezar',400),'El Messiri':('el-messiri',700),'Changa':('changa',700),'Cairo':('cairo',700)}
css=''
for n,(s,w) in W.items():
    f=f'fonts/node_modules/@fontsource/{s}/files/{s}-arabic-{w}-normal.woff2'
    if os.path.exists(f):css+=f"@font-face{{font-family:'{n}';font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(f,'rb').read()).decode()})}}"
t=lambda s,size,font,col='inherit',x='':f'<b style="font:{size}px \'{font}\';color:{col};{x}">{s}</b>'
strips='<i class=st>'+'<s></s>'*7+'</i>'
note=''.join(f'<svg viewBox="0 0 24 24" width=54 style="position:absolute;left:{x}px;top:{y}px;transform:rotate({r}deg)"><path d="M9 3l11-2v14a3.4 3 0 1 1-2-2.7V5L11 6.300v11.700a3.400 3 0 1 1-2-2.700z" fill="{c}"/></svg>' for x,y,r,c in((14,190,-12,'#f7c548'),(188,170,14,'#ff7f6b')))
oud='<svg viewBox="0 0 100 150" width=92 style="margin:4px"><path d="M50 60c30 0 40 30 40 48S72 146 50 146 10 128 10 108 20 60 50 60z" fill="#c9843a"/><circle cx=50 cy=104 r=11 fill="#2a1408"/><path d="M46 62V20l-14-14 6-4 16 14v46z" fill="#5a2c10"/><path d="M34 132h32" stroke="#2a1408" stroke-width=4 /></svg>'
house='<svg viewBox="0 0 100 80" width=110><path d="M8 40L50 8l42 32v36H8z" fill="#fff"/><path d="M20 44h16v14H20zM64 44h16v14H64zM42 48h16v28H42z" fill="#0d5a9c"/></svg>'
wrench='<svg viewBox="0 0 100 60" width=130><path d="M6 42h50a12 12 0 0 1 12 12v4h14v-4a26 26 0 0 0-26-26H40V16h14V8H18v8h14v12H6z" fill="#f4f1e4"/><path d="M75 60q6 0 0-1z" fill="#8fd0ff"/></svg>'
D=[
('#f6d51c','#b5110f',t('شقة للإيجار',62,'Lalezar')+t('٣ غرف وصالة',34,'Changa','#111')+t('الدور الرابع · بلكونة',24,'Changa','#111')+t('بدون وسيط',40,'Lalezar','#fff','background:#b5110f;padding:0 18px')+strips),
('#f3f1e8','#14327e',t('دروس خصوصية',50,'Lalezar')+t('رياضيات · فيزياء',30,'Changa','#c11')+t('لغة عربية · كيمياء',28,'Changa','#c11')+t('إعدادي وثانوي',34,'El Messiri')+t('مجموعات صغيرة',24,'Changa','#333')+strips),
('#0c4f8c','#ffe14a',t('سباك',92,'Lalezar')+wrench+t('تسليك وصيانة',36,'Changa','#fff')+t('خدمة ٢٤ ساعة',34,'Lalezar')),
('#1a1236','#f7c548',note+t('ليلة طرب',62,'Aref Ruqaa')+oud+t('عود وقانون وناي',26,'El Messiri','#ffd9c8')+t('الخميس · ٨ مساءً',26,'Changa','#fff')+t('الدعوة عامة',28,'Lalezar','#ff7f6b')),
('#c81d17','#ffffff',t('تخفيضات',72,'Lalezar')+t('٥٠٪',120,'Changa','#ffe14a','line-height:1')+t('على كل المعروض',32,'Changa')+t('لفترة محدودة',28,'Lalezar')),
('#0d5a9c','#ffffff',t('شقق للتمليك',52,'Lalezar')+house+t('بالتقسيط المريح',36,'Changa','#ffe14a')+t('استلام فوري',34,'Lalezar')+t('تشطيب كامل',26,'Changa')),
('#efe6cf','#5c1a1a',t('خط عربي',64,'Aref Ruqaa')+t('ورشة للمبتدئين',32,'El Messiri','#222')+'<i class=ring></i>'+t('كل يوم سبت',30,'Aref Ruqaa','#222')),
('#118044','#ffffff',t('نقل أثاث',66,'Lalezar')+t('فك وتركيب وتغليف',28,'Changa','#fff25a')+'<i class=van></i>'+t('جميع المحافظات',32,'Lalezar')),
('#ffffff','#111111',t('مطلوب',84,'Lalezar','#c11')+t('عامل وبائعة',42,'Changa')+t('للعمل بمحل ملابس',26,'Changa')+t('المقابلة بالداخل',30,'El Messiri')+strips),
('#e9721a','#1c1208',t('كهربائي منازل',50,'Lalezar')+'<i class=bolt></i>'+t('تأسيس وتشطيب',32,'Changa')+t('أمانة وسرعة',32,'Lalezar','#fff')),
('#7b1450','#ffe6f4',t('معرض الكتاب',52,'Rakkas')+'<i class=books></i>'+t('كتب قديمة وجديدة',27,'El Messiri')+t('الدخول مجاناً',34,'Lalezar','#ffd34a')),
('#d8ecf2','#0b4a6a',t('كورسات',66,'Lalezar')+t('كمبيوتر · لغات',32,'Changa','#b5110f')+t('محاسبة · خياطة',30,'Changa','#b5110f')+t('شهادة معتمدة',30,'El Messiri')+t('خصم للطلبة',36,'Lalezar','#fff','background:#0b4a6a;padding:0 16px')),
('#20302a','#e8d9a8',t('مسرحية',34,'El Messiri')+t('المدينة لا تنام',46,'Aref Ruqaa')+'<i class=moon></i>'+t('كل ليلة ٩ مساءً',26,'Changa')),
('#fff27a','#1b1b1b',t('محل للإيجار',58,'Lalezar')+t('على الشارع',40,'Changa','#c11')+t('٤٠ متر',62,'Lalezar')+t('يصلح لكل الأغراض',24,'Changa')),
('#f4f4f0','#b5110f',t('مكافحة حشرات',46,'Lalezar')+'<i class=bug></i>'+t('صراصير · نمل · فئران',25,'Changa','#111')+t('ضمان سنة',42,'Lalezar')),
('#2b56a8','#ffffff',t('حضانة العصافير',46,'Lalezar','#ffe14a')+'<i class=bal></i>'+t('من سنتين إلى ٥ سنوات',25,'Changa')+t('باب التقديم مفتوح',28,'Lalezar')),
]
h=''.join(f'<div style="background:{bg};color:{fg}">{x}</div>' for bg,fg,x in D)
page=f'''<!doctype html><meta charset=utf8><style>{css}*{{box-sizing:border-box;margin:0}}body{{width:1024px;height:1448px;display:grid;grid-template-columns:repeat(4,256px);grid-auto-rows:362px}}
div{{position:relative;overflow:hidden;display:flex;flex-direction:column;align-items:center;justify-content:space-evenly;padding:12px 8px;box-shadow:inset 0 0 0 5px #0001;direction:rtl}}b{{line-height:1.15;white-space:nowrap;z-index:1}}i{{display:block}}
.st{{display:flex;width:240px;height:56px;border-top:2px dashed #777;direction:ltr}}.st s{{flex:1;border-left:1px dashed #888;background:repeating-linear-gradient(90deg,#444 0 2px,transparent 2px 9px) 50% 50%/16px 34px no-repeat}}.st s:nth-child(3n+2){{background:#8a7f6a}}
.ring{{width:110px;height:110px;border:12px double #5c1a1a;border-radius:50%;background:conic-gradient(#d9b56a 0 25%,#efe6cf 0 50%,#d9b56a 0 75%,#efe6cf 0)}}
.van{{width:170px;height:70px;background:linear-gradient(90deg,#fff 0 68%,transparent 68% 71%,#fff25a 71%) 0 0/100% 52px no-repeat,radial-gradient(circle at 40px 56px,#111 13px,transparent 14px),radial-gradient(circle at 134px 56px,#111 13px,transparent 14px)}}
.bolt{{width:80px;height:110px;background:#fff25a;clip-path:polygon(60% 0,10% 55%,45% 55%,30% 100%,90% 40%,55% 40%,80% 0)}}
.books{{width:170px;height:100px;background:linear-gradient(90deg,#f2c14e 0 18%,#e85d4a 0 34%,#5fb0a5 0 55%,#efe6cf 0 70%,#3b6ea8 0 88%,#e85d4a 0)}}
.moon{{width:130px;height:130px;border-radius:50%;box-shadow:inset 26px -12px 0 #e8d9a8}}
.bug{{width:100px;height:100px;border-radius:50%;border:12px solid #b5110f;background:linear-gradient(45deg,transparent 45%,#b5110f 45% 55%,transparent 55%),radial-gradient(ellipse 14px 26px,#222 96%,transparent)}}
.bal{{width:180px;height:100px;background:radial-gradient(circle at 34px 40px,#ff5a4a 26px,transparent 27px),radial-gradient(circle at 90px 32px,#ffe14a 28px,transparent 29px),radial-gradient(circle at 146px 42px,#58d07a 26px,transparent 27px),repeating-linear-gradient(90deg,transparent 0 33px,#fff 33px 35px,transparent 35px 56px) 0 60px no-repeat}}
</style>{h}'''
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1024,height=1448));g.set_content(page)
    print(g.evaluate("""async()=>{for(const f of document.fonts)await f.load();for(const e of document.querySelectorAll('b')){let s=parseFloat(e.style.fontSize);while(e.offsetWidth>238)e.style.fontSize=(s-=1)+'px'}return [...document.fonts].map(f=>f.family+' '+f.status).join()}"""))
    g.screenshot(path='posters.png')
im=Image.open('posters.png').convert('RGB');im.resize((1024,1024),3).save('site/posters.webp',quality=80,method=6);im.resize((512,512),3).save('site/posters_s.webp',quality=82,method=6);print(os.path.getsize('site/posters.webp'),os.path.getsize('site/posters_s.webp'));os.remove('posters.png');im.resize((900,1272)).save('/tmp/post_c.jpg')
