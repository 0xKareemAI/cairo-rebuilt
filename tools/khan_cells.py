# The insides of Khan el-Khalili's shops, modelled and lit in Blender, seen straight on (for the rooms behind the fronts in site/khan.js). Own work, no brands.
# python3 khan_cells.py <outdir> [names...]
import sys
exec(open('stores_cells.py').read().split("CELL=[")[0])
BR=[(.80,.52,.16),(.72,.42,.12),(.62,.30,.12),(.74,.70,.62),(.42,.24,.10)]
GLS=[(1.,.42,.06),(.95,.10,.05),(.10,.45,.85),(.08,.62,.32),(1.,.72,.25),(.75,.12,.45),(.95,.80,.55)]
brass=lambda r=.22:mat(r,1.,.0)
EWER=((.05,0),(.055,.01),(.03,.03),(.05,.06),(.095,.12),(.10,.16),(.07,.21),(.03,.26),(.024,.32),(.04,.37),(.012,.39),(.012,.41),(.022,.42),(.004,.45))
POT=((.10,0),(.17,.05),(.20,.13),(.17,.20),(.12,.23),(.15,.26),(.14,.27))
GLOBE=((.012,.24),(.05,.20),(.105,.12),(.12,.04),(.105,-.05),(.05,-.12),(.02,-.15),(.02,-.18),(.002,-.21))
def tray(x,y,z,r,c,tilt=.0):
    lat([(.9,-.03),(1.,.0),(1.,.03),(.90,.02),(.84,-.02),(.62,-.02),(.58,.02),(.52,.0),(.30,-.01),(.26,.02),(.001,.03)],x,y,z,c,r,mat(.26,1.,.14),(math.pi/2-tilt,0,0))
    for q,k in((.42,14),(.16,7)):
        for i in range(k):a=i*2*math.pi/k;put(('lat',SPH),(x+math.cos(a)*r*q,y-.02*r,z+math.sin(a)*r*q),(r*.09,r*.05,r*.09),tuple(v*.45 for v in c),(0,0,0),mat(.35,1.))
    for i in range(16):a=i*math.pi/8;put(('lat',SPH),(x+math.cos(a)*r*.73,y-.025*r,z+math.sin(a)*r*.73),(r*.12,r*.03,r*.12),tuple(v*.6 for v in c),(0,0,0),mat(.35,1.))
def lantern(x,y,z,c,s=1.,e=1.7):
    m=mat(.3,1.);n=6
    lat([(.09,0),(.10,.02),(.085,.03)],x,y,z,BR[1],s,m);put(('lat',((.078,.03),(.092,.13),(.078,.24))),(x,y,z),s,c,(0,0,0),mat(.2,0,0,e))
    for i in range(n):a=i*2*math.pi/n+.3;box(x+math.cos(a)*.088*s,y+math.sin(a)*.088*s,z+.135*s,.010*s,.010*s,.22*s,BR[4],m)
    lat([(.095,.24),(.10,.25),(.06,.32),(.02,.36),(.02,.39),(.002,.42)],x,y,z,BR[1],s,m)
def lamps(W,H):
    wall(W,H,(.10,.055,.03));zs=[.45,.85];shelves(W,zs,(.20,.11,.05),mat(.5,0,.2),ups=2,d=.36)
    for z in(.0,.45,.85):
        x=-W/2+.13
        while x<W/2-.08:
            t=R.random();s=U(.75,1.05)
            if t<.75:lantern(x,U(.08,.22),z+.01,R.choice(GLS),s*.86)
            else:lat(EWER,x,.14,z,R.choice(BR),s*.8,brass())
            x+=U(.14,.18)
    for i in range(64):
        x=U(-W/2+.08,W/2-.08);y=U(-.1,.38);z=U(1.42,2.5);s=U(.6,1.25);t=R.random();box(x,y,(z+H)/2+.1,.006,.006,H-z,(.35,.25,.1),mat(.4,1))
        if t<.42:lat(GLOBE,x,y,z,R.choice(BR[:4]),s,brass(.2))
        elif t<.75:lantern(x,y,z-.2,R.choice(GLS),s*.95,2.)
        else:lat(GLOBE,x,y,z,R.choice(GLS),s*.8,mat(.15,0,.5,1.5))
def brassy(W,H):
    wall(W,H,(.16,.085,.045));zs=[.62,1.05,1.42];shelves(W,zs,(.24,.13,.06),mat(.45,0,.2),ups=2,d=.34)
    x=-W/2+.16
    while x<W/2-.1:
        n=R.randint(2,4)
        for j in range(n):lat(POT,x,.16,j*.165,R.choice(BR[:3]),.72-.03*j,mat(.2,1.,.12))
        x+=.31
    for z in zs:
        x=-W/2+.09
        while x<W/2-.07:
            t=R.random();c=R.choice(BR)
            if t<.5:lat(EWER,x,.15,z,c,U(.62,.85),brass());box(x+.06,.15,z+.15,.012,.012,.16,c,brass(),(0,.35,0))
            elif t<.75:tray(x+.05,.27,z+.17,.15,c,.12);x+=.12
            else:lat(POT,x+.03,.15,z,c,.5,brass());x+=.05
            x+=U(.13,.17)
    for i in range(6):
        for j in range(2):tray(-W/2+.24+i*.45+U(-.03,.03)+.1*(j%2),.40,2.03+j*.36,U(.17,.21),R.choice(BR),.03)
def jewel(W,H):
    wall(W,H,(.02,.02,.05),mat(.9));box(0,.2,.36,W,.42,.72,(.18,.09,.045),mat(.35,0,.2));[(box(-W/2+W*(i+.5)/6,-.02,.36,W/6-.05,.03,.60,(.24,.12,.055),mat(.35,0,.2)),box(-W/2+W*(i+.5)/6,-.045,.36,W/6-.17,.02,.44,(.14,.065,.03),mat(.35,0,.2))) for i in range(6)];AU=(.92,.62,.18);AG=(.80,.80,.82)
    for k in range(4):
        x0=-W/2+W*(k+.5)/4;c=AU if k%2 else AG;box(x0,.40,1.70,W/4-.05,.03,1.8,(.03,.03,.10) if k%2==0 else (.32,.02,.04),mat(.9));m=mat(.16,1.)
        for r in range(17):
            z=2.52-r*.107;n=9 if r%3 else 5
            for i in range(n):
                x=x0-W/8+.06+(i+.5)*(W/4-.12)/n
                if r%3==0:
                    lat([(.030,-.004),(.036,0),(.030,.004)],x,.375,z,c,1.0,m,(math.pi/2,0,0));put(('lat',SPH),(x,.37,z-.045),(.022,.012,.022),R.choice([(.05,.35,.40),(.5,.03,.05),c]),(0,0,0),mat(.12))
                elif r%3==1:
                    for q in range(3):put(('lat',SPH),(x,.372,z-q*.022),(.016-.003*q,.012,.018),c,(0,0,0),m)
                else:box(x,.375,z,.008,.008,.085,c,m)
        box(x0-W/8,.33,1.7,.045,.10,1.9,(.24,.12,.05),mat(.35,0,.2))
    for i in range(26):put(('lat',SPH),(-W/2+.07+i*.10,.06+.12*(i%2),.75),(.05,.05,.035),R.choice([AU,AG]),(0,0,0),mat(.15,1.))
    light(0,.0,2.62,W,.10,24,(1,.88,.62),(math.radians(15),0,0))
def perfumes(W,H):
    wall(W,H,(.42,.36,.24));zs=[.30,.66,.98,1.28,1.58,1.86,2.14,2.40];shelves(W,zs,(.72,.78,.76),mat(.06),ups=3,t=.012,d=.28)
    for z in zs:
        x=-W/2+.06
        while x<W/2-.05:
            c=R.choice([(.85,.52,.10),(.10,.28,.62),(.12,.48,.30),(.55,.12,.45),(.70,.12,.12),(.80,.74,.55),(.20,.55,.60)]);k=U(.7,1.15);t=R.random();g=mat(.05,0,0,.16)
            lat([(.006,0),(.040,.008),(.046,.05),(.030,.085),(.012,.105),(.012,.13),(.02,.135)] if t<.5 else [(.02,0),(.024,.01),(.01,.025),(.034,.06),(.036,.09),(.012,.12),(.010,.15),(.016,.155)],x,.15,z,c,k,g);lat([(.008,.13),(.017,.15),(.012,.18),(.002,.23)],x,.15,z,(.88,.66,.24),k,mat(.15,1));x+=U(.085,.115)
        light(0,.05,z+.27,W,.03,2.6,(1,.93,.78))
def spices(W,H):
    wall(W,H,(.24,.15,.08));zs=[1.28,1.62,1.96,2.30];shelves(W,zs,(.30,.18,.09),mat(.6,0,.2),ups=2,d=.30);SP=[(.75,.22,.03),(.80,.52,.05),(.36,.14,.05),(.55,.05,.05),(.32,.34,.10),(.80,.68,.44),(.14,.07,.04),(.42,.05,.20)]
    for z in zs:
        x=-W/2+.08
        while x<W/2-.06:
            c=R.choice(SP);lat([(.055,0),(.060,.01),(.060,.20),(.050,.225)],x,.16,z,c,1,mat(.12,0,.12));lat([(.054,.225),(.056,.23),(.056,.265),(.0,.27)],x,.16,z,R.choice([(.20,.10,.45),(.60,.06,.05),(.75,.6,.2)]),1,mat(.4));box(x,.098,z+.11,.06,.002,.07,(.85,.82,.72));x+=.135
    for j in range(2):
        for i in range(8-j):
            x=-W/2+.19+i*.335+j*.16;y=.0+j*.24;h=.42+j*.32;c=R.choice([(.62,.54,.42),(.55,.45,.32)]);st=R.choice([(.45,.05,.07),(.08,.12,.28),(.10,.30,.18)])
            lat([(.13,0),(.155,.08),(.15,h-.05),(.165,h),(.15,h+.01),(.14,h-.02)],x,y,0,c,1,mat(.95,0,.2))
            for q in range(4):lat([(.158,h*.2+q*h*.18),(.158,h*.2+q*h*.18+.025)],x,y,0,st,1,mat(.95))
            lat([(.145,h-.02),(.08,h+.05),(.003,h+.12)],x,y,0,R.choice(SP),1,mat(.95,0,.5))
def souvenirs(W,H):
    wall(W,H,(.18,.12,.10));zs=[.10,.44,.76,1.08,1.40,1.74,2.10,2.42];shelves(W,zs,(.74,.80,.80),mat(.08),ups=3,t=.012,d=.30)
    ST=[(.80,.56,.18),(.03,.03,.035),(.72,.66,.52),(.10,.30,.45),(.55,.36,.16),(.78,.76,.72)]
    for k,z in enumerate(zs):
        x=-W/2+.08
        while x<W/2-.07:
            t=R.random();c=R.choice(ST);m=mat(.3,.7 if c==ST[0] else 0.)
            n=R.randint(2,4)
            if t<.22:
                for i in range(n):put(('lat',((.1,0),(.001,.12))),(x+i*.105,.14,z),(U(.5,.75),U(.5,.75),U(.8,1.1)),c,(0,0,.4),m)
                x+=n*.105+.02
            elif t<.48:   # seated cat
                for i in range(n):
                    q=x+i*.085;put(('lat',SPH),(q,.14,z+.045),(.06,.08,.10),c,(0,0,0),m);put(('lat',SPH),(q,.12,z+.09),(.045,.05,.11),c,(.1,0,0),m);put(('lat',SPH),(q,.10,z+.155),(.045,.055,.045),c,(0,0,0),m);[box(q+e*.014,.105,z+.185,.012,.008,.026,c,m) for e in(-1,1)]
                x+=n*.085+.02
            elif t<.72:   # bust with a tall crown
                q=x+.03;put(('lat',SPH),(q,.14,z+.03),(.10,.06,.06),c,(0,0,0),m);lat([(.016,.03),(.014,.075)],q,.14,z,(.62,.36,.20),1,m);put(('lat',SPH),(q,.13,z+.10),(.05,.06,.065),(.62,.36,.20),(0,0,0),m);lat([(.028,.11),(.046,.19),(.044,.195),(.001,.19)],q,.15,z,(.05,.14,.42),1,m);lat([(.041,.155),(.044,.17)],q,.15,z,(.80,.56,.18),1,m);x+=.13
            else:tray(x+.09,.26,z+.13,U(.10,.13),R.choice([ST[0],ST[3],ST[2]]),.12);x+=.23
        light(0,.05,z+.29,W,.03,2.2,(1,.95,.86))
TX=[(.42,.03,.05),(.55,.10,.03),(.05,.10,.30),(.03,.22,.22),(.62,.55,.42),(.03,.03,.035),(.30,.05,.22),(.55,.36,.06),(.10,.20,.08),(.50,.22,.26),(.25,.13,.07),(.60,.58,.56)]
def textiles(W,H):
    wall(W,H,(.30,.20,.12));zs=[.06,.42,.78,1.14,1.50];shelves(W,zs,(.34,.21,.11),mat(.6,0,.2),ups=4,d=.38)
    for z in zs:
        for s in range(8):
            x=-W/2+W*(s+.5)/8;w=W/8-.035;h=0;n=R.randint(6,9);base=U(0,1)
            for j in range(n):c=tuple(v*U(.7,1.15) for v in R.choice(TX));box(x+U(-.006,.006),.2,z+.018+j*.034,w,.32,.030,c,mat(.85),bev=.4);box(x,.039,z+.018+j*.034,w*.9,.002,.007,(.75,.62,.35),mat(.6))
    x=-W/2+.05
    while x<W/2-.03:shirt(x,2.62,R.choice(TX),y=.16+U(-.05,.05),w=U(.12,.17),h=U(.70,.84));x+=U(.055,.075)
    box(0,.17,2.63,W,.025,.025,(.7,.6,.4),mat(.25,1))
def inlay(W,H):
    wall(W,H,(.13,.07,.04));zs=[.08,.46,.80,1.10,1.40,1.70];shelves(W,zs,(.22,.12,.06),mat(.45,0,.2),ups=2,d=.36);MP=[(.86,.84,.78),(.80,.78,.84),(.05,.03,.025),(.50,.22,.08),(.70,.50,.24)]
    def star(x,y,z,s):
        for i in range(8):a=i*math.pi/4;box(x+math.cos(a)*s*.27,y,z+math.sin(a)*s*.27,s*.20,.002,s*.20,MP[i%2],mat(.12),(0,-a+math.pi/4,0))
        box(x,y-.001,z,s*.2,.003,s*.2,MP[2],mat(.2),(0,math.pi/4,0))
    for z in zs:
        x=-W/2+.03
        while x<W/2-.12:
            w=U(.14,.30);h=U(.09,.20);w=min(w,W/2-.02-x);c=R.choice([(.20,.08,.035),(.28,.12,.05)]);box(x+w/2,.18,z+h/2,w,.22,h,c,mat(.2),bev=.04)
            for i in range(int(w/.028)):
                for e in(.012,h-.012):box(x+.014+i*.028,.068,z+e,.020,.002,.014,MP[i%3],mat(.12))
            for i in range(max(1,round(w/h))):star(x+w*(i+.5)/max(1,round(w/h)),.068,z+h/2,h*.72)
            x+=w+.02
    for i in range(4):
        x=-W/2+.36+i*.66;box(x,.36,2.28,.56,.03,.56,(.20,.08,.035),mat(.2))
        for a in range(8):
            for b in range(8):box(x-.21+a*.06,.342,2.07+b*.06,.056,.004,.056,MP[0] if (a+b)%2 else (.16,.06,.03),mat(.15))
        for a in range(18):
            for e in(-.26,.26):box(x-.255+a*.03,.342,2.28+e,.022,.003,.016,MP[a%3],mat(.12));box(x+e,.342,2.025+a*.03,.016,.003,.022,MP[a%3],mat(.12))
CELL=[lamps,brassy,jewel,perfumes,spices,souvenirs,textiles,inlay]
if __name__=='__main__':
    for i,f in enumerate(CELL):
        n=f.__name__
        if ONLY and n not in ONLY:continue
        reset();R.seed(300+i);W=H=2.7;f(W,H);lights(W,H,.22 if n in('lamps','perfumes','souvenirs','jewel') else .5)
        s=bpy.context.scene;s.cycles.samples=40;s.view_settings.look='Medium High Contrast' if 0 else 'None';c=D.cameras.new('c');c.type='ORTHO';c.ortho_scale=2.7;o=D.objects.new('c',c);o.location=(0,-6,H/2);o.rotation_euler=(math.pi/2,0,0);s.collection.objects.link(o);s.camera=o
        s.render.resolution_x=s.render.resolution_y=512;s.render.filepath=f'{OUT}/{n}.png';bpy.ops.render.render(write_still=True);print('CELL',n,flush=True)
