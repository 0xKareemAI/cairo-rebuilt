# 64 invented shop signs (generic trades, no real businesses), drawn with open-license Arabic fonts
import json,base64,glob
from playwright.sync_api import sync_playwright as P
from PIL import Image
D=[ # downtown: painted glass, brass letters, neat lightboxes : text, small line, bg, fg, font
('مكتبة النهضة','كتب ومجلات','#1d2a24','#d9b56a','Aref Ruqaa'),('جواهرجي الأمانة','ذهب وفضة','#1a1a1c','#e0bd72','Aref Ruqaa'),('حلواني الأوبرا','منذ زمان','#4a1420','#f0dcae','Rakkas'),('صيدلية الشفاء','PHARMACY','#0b5a3c','#ffffff','Reem Kufi'),
('بصريات النور','OPTICS','#20242b','#f2f2ee','Reem Kufi'),('قهوة وسط البلد','CAFÉ','#3a2214','#efd9b0','Rakkas'),('أحذية السندباد','SHOES','#5a1a1a','#f6ead0','Lalezar'),('ملابس الأناقة','للرجال','#1c2338','#e9e4d6','El Messiri'),
('أقمشة الموسكي','حرير وصوف','#2c3f36','#ead9a8','Aref Ruqaa'),('ساعات الدقة','WATCHES','#101318','#d8c08a','Reem Kufi'),('استوديو تصوير','PHOTO','#a87514','#1a120a','Lalezar'),('سفريات النيل','TRAVEL','#0f4468','#ffffff','Changa'),
('مطعم الكرنك','RESTAURANT','#6a1a14','#f4dfb4','Rakkas'),('خياط الأفندي','تفصيل بدل','#26221e','#dcc48e','Aref Ruqaa'),('عطور الياسمين','PERFUMES','#3a2440','#ecd8e6','El Messiri'),('أدوات كتابية','وهدايا','#e8dfc6','#6a1f1a','Lalezar'),
('شنط وجلود','LEATHER','#38261a','#e6cc98','Reem Kufi'),('كهرباء وإنارة','نجف','#e6e0d0','#1d3c66','Changa'),('سجاد وموكيت','CARPETS','#5e1822','#f0dcb4','Rakkas'),('صرافة','EXCHANGE','#14472f','#f0e4b8','Changa'),
('مقهى الحرية القديم','','#2b3a33','#e8d9b0','Aref Ruqaa'),('قبعات وكرافتات','','#ded4bb','#2a2118','El Messiri'),('زهور الربيع','FLOWERS','#e9e4d4','#23573a','Rakkas'),('آلات موسيقية','عود وقانون','#23170f','#e3c27e','Aref Ruqaa'),
# everyday streets: bright printed banners
('كشري السلطان','أصل الكشري','#c21a16','#ffe14a','Lalezar'),('فول وطعمية','البركة','#0e7a3c','#fff25a','Lalezar'),('سوبر ماركت الخير','خصم خاص','#f0c114','#b01212','Lalezar'),('عصير قصب','فريش','#23933a','#ffffff','Rakkas'),
('جزارة الأصيل','لحوم بلدي','#a80f12','#ffffff','Rakkas'),('فرن بلدي','عيش وفينو','#d68a1c','#3a1205','Lalezar'),('حلاق الشباب','','#151a52','#ffffff','Changa'),('موبايلات','صيانة وشحن','#d62a10','#ffffff','Changa'),
('خضروات وفاكهة','طازة كل يوم','#2f8f2a','#fff6c0','Lalezar'),('مكوجي بخار','غسيل ومكواة','#1767a8','#ffffff','Lalezar'),('عطارة الحاج','أعشاب وتوابل','#4b3212','#f5d680','Rakkas'),('ألبان المزرعة','جبن وقشطة','#eef2f4','#0f57a0','Lalezar'),
('أسماك البحر','مشوي ومقلي','#0c6a94','#ffe978','Rakkas'),('فطير مشلتت','','#e4a72a','#7a1408','Rakkas'),('حدايد وبويات','DECOR','#d9d3c4','#c01818','Changa'),('سباكة','وأدوات صحية','#0c4f8c','#ffdf4a','Changa'),
('قطع غيار','سيارات وموتوسيكلات','#1a1a1a','#ff6a1c','Changa'),('كاوتش وبطاريات','','#f2c200','#111111','Lalezar'),('ألومنيوم وزجاج','','#c8ced2','#143a62','Changa'),('ورشة نجارة','موبيليا','#7a4a1e','#ffeec8','Lalezar'),
('قهوة المعلم','شاي وشيشة','#5a2410','#ffd98a','Rakkas'),('ملابس أطفال','','#e2508c','#ffffff','Lemonada'),('كوافير حريمي','','#8a2a7a','#ffe6f4','Lemonada'),('مفروشات البيت','ستائر','#14606a','#ffffff','El Messiri'),
('صيدلية الحياة','صيدلية','#0a8a4a','#ffffff','Changa'),('معمل تحاليل','LAB','#eef4f6','#a01428','Changa'),('عيادة أسنان','الدور الثاني','#e8eef0','#126a8a','Changa'),('سنترال','اتصالات','#0f3f86','#ffffff','Lalezar'),
('تسالي ولب','محمصة','#b8420e','#fff0b0','Rakkas'),('مشويات وكباب','على الفحم','#7e0d0a','#ffcc40','Rakkas'),('حلويات شرقية','كنافة وبسبوسة','#f3e6c0','#9a1a30','Rakkas'),('بقالة الأمانة','','#f6f0dc','#0e6a3a','Lalezar'),
('أدوات منزلية','كل شيء','#ffd21c','#c01010','Lalezar'),('تحف وهدايا','نحاس وفضة','#1c2e78','#ffe14a','Changa'),('ترزي','تقصير وتضييق','#39454a','#ffffff','El Messiri'),('طيور ودواجن','','#e8a010','#1a3a10','Lalezar'),
('مخبز النور','','#fff4d8','#b04a0c','Lalezar'),('إكسسوارات','','#222a30','#4ae0d0','Changa'),('أحذية وشنط','تخفيضات','#d01818','#ffffff','Lalezar'),('كبدة وسجق','إسكندراني','#f2b80c','#a81010','Rakkas')]
assert len(D)==64,len(D)
W={'Aref Ruqaa':('aref-ruqaa',700),'Rakkas':('rakkas',400),'Reem Kufi':('reem-kufi',700),'Lalezar':('lalezar',400),'El Messiri':('el-messiri',700),'Changa':('changa',700),'Lemonada':('lemonada',700)}
css=''
for n,(s,w) in W.items():
    for sub in('arabic','latin'):
        try:d=base64.b64encode(open(f'fonts/node_modules/@fontsource/{s}/files/{s}-{sub}-{w}-normal.woff2','rb').read()).decode()
        except FileNotFoundError:continue
        css+=f"@font-face{{font-family:'{n}{'L' if sub=='latin' else ''}';font-weight:{w};src:url(data:font/woff2;base64,{d})}}"
import random
random.seed(5);h=''
for i,(a,b,bg,fg,f) in enumerate(D):
    dn=i<24;lat=b.isascii()
    fr=('border:5px solid '+fg+'99;' if i%3==0 else 'border-bottom:7px solid '+fg+'88;' if i%3==1 else '') if dn else ('border:8px solid '+fg+';' if i%4==0 else 'border-bottom:16px solid '+fg+';' if i%4==1 else '')
    grd=bg if dn else (f'linear-gradient(90deg,{bg},{bg} 62%,color-mix(in srgb,{bg} 62%,{"#fff" if i%2 else "#000"}))')
    orn='' if dn else (f'<i style="position:absolute;{"left" if i%2 else "right"}:16px;top:22px;width:84px;height:84px;border-radius:50%;background:radial-gradient(circle at 38% 34%,#fff8,transparent 34%),radial-gradient(circle,{fg} 0 40%,{bg} 41% 52%,{fg} 53%)"></i>' if i%3==0 else '')
    h+=f'<div style="background:{grd};color:{fg};{fr}">{orn}<b style="font-family:\'{f}\'" class=t>{a}</b>'+(f'<u style="font-family:\'{f}{"L" if lat else ""}\',\'{f}\',sans-serif" dir="{"ltr" if lat else "rtl"}">{b}</u>' if b else '')+'</div>'
page=f'''<!doctype html><meta charset=utf8><style>{css}*{{box-sizing:border-box;margin:0}}body{{width:2048px;height:2048px;display:grid;grid-template-columns:repeat(4,512px);grid-auto-rows:128px;direction:ltr}}div{{position:relative;overflow:hidden;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1}}b{{direction:rtl;white-space:nowrap;font-size:74px;font-weight:inherit;line-height:1.02;display:block}}u{{text-decoration:none;font-size:25px;margin-top:1px;opacity:.92;white-space:nowrap}}</style>{h}'''
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=2048,height=2048));g.set_content(page);g.evaluate("document.fonts.ready")
    print(g.evaluate("""async()=>{for(const f of document.fonts)await f.load();for(const d of document.querySelectorAll('div')){const t=d.querySelector('b'),u=d.querySelector('u'),i=d.querySelector('i');const ca=/Rakkas|Aref/.test(t.style.fontFamily);t.style.lineHeight=ca?1.42:1.12;if(ca&&u)u.style.marginTop='-9px';let s=88;const mw=i?370:470,mh=u?(ca?98:84):118;if(i)d.style[i.style.left?'paddingLeft':'paddingRight']='92px';do{t.style.fontSize=(s-=2)+'px'}while((t.offsetWidth>mw||t.offsetHeight>mh)&&s>24)}return [...document.fonts].map(f=>f.family+f.status).join()}"""))
    g.screenshot(path='signs.png')
im=Image.open('signs.png').convert('RGB');im.save('site/signs.webp',quality=80,method=6);im.resize((1024,1024),3).save('site/signs_s.webp',quality=82,method=6)
c=[tuple(x/255 for x in im.crop((i%4*512,i//4*128,i%4*512+512,i//4*128+128)).resize((1,1),4).getpixel((0,0))) for i in range(64)]
im.resize((1400,1400)).save('x.jpg')
