# Shelves, racks and counters for Cairo's shops, modelled and lit in Blender, seen straight on. Everything invented: no real brands.
# python3 stores_cells.py <outdir> [names...]
import bpy,sys,random,math
OUT=sys.argv[1];ONLY=sys.argv[2:]
from mathutils import Vector
D=bpy.data
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2
    s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG'
    w=D.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.42
    global MT,PR;MT={};PR={}
def mat(rough=.6,metal=0.,noise=0.,em=0.):
    k=(rough,metal,noise,em)
    if k in MT:return MT[k]
    m=D.materials.new('m');m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];o=n.nodes.new('ShaderNodeObjectInfo');src=o.outputs['Color']
    if noise:
        t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=14;t.inputs['Detail'].default_value=6;c=n.nodes.new('ShaderNodeTexCoord');n.links.new(c.outputs['Object'],t.inputs['Vector'])
        r=n.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=1-noise;r.inputs[4].default_value=1+noise*.6;n.links.new(t.outputs['Fac'],r.inputs[0])
        x=n.nodes.new('ShaderNodeVectorMath');x.operation='SCALE';n.links.new(src,x.inputs[0]);n.links.new(r.outputs[0],x.inputs['Scale']);src=x.outputs[0]
        bu=n.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.35;n.links.new(t.outputs['Fac'],bu.inputs['Height']);n.links.new(bu.outputs[0],b.inputs['Normal'])
    n.links.new(src,b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if em:n.links.new(src,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=em
    MT[k]=m;return m
def prim(k):
    if k in PR:return PR[k]
    if k[0]=='box':
        v=[(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];me=D.meshes.new('b');me.from_pydata(v,[],f)
        if len(k)>1:
            o=D.objects.new('t',me);bpy.context.scene.collection.objects.link(o);bv=o.modifiers.new('b','BEVEL');bv.width=k[1];bv.segments=3;dg=bpy.context.evaluated_depsgraph_get();me2=D.meshes.new_from_object(o.evaluated_get(dg));D.objects.remove(o);me=me2;[setattr(p,'use_smooth',True) for p in me.polygons]
    elif k[0]=='lat':
        P=k[1];N=20;v=[];f=[]
        for r,z in P:
            for i in range(N):a=i*2*math.pi/N;v.append((r*math.cos(a),r*math.sin(a),z))
        for j in range(len(P)-1):
            for i in range(N):f.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
        f.append(tuple(range(N-1,-1,-1)));f.append(tuple((len(P)-1)*N+i for i in range(N)));me=D.meshes.new('l');me.from_pydata(v,[],f);[setattr(p,'use_smooth',True) for p in me.polygons[:-2]]
    elif k[0]=='grid':
        nx,nz,fn=k[1:];v=[];f=[]
        for j in range(nz+1):
            for i in range(nx+1):v.append(fn(i/nx,j/nz))
        for j in range(nz):
            for i in range(nx):a=j*(nx+1)+i;f.append((a,a+1,a+nx+2,a+nx+1))
        me=D.meshes.new('g');me.from_pydata(v,[],f);[setattr(p,'use_smooth',True) for p in me.polygons]
    PR[k]=me;return me
def put(k,loc,sc,col,rot=(0,0,0),m=None):
    o=D.objects.new('o',prim(k));bpy.context.scene.collection.objects.link(o);o.location=loc;o.scale=sc if hasattr(sc,'__len__') else (sc,)*3;o.rotation_euler=rot;o.color=(*col,1)
    mm=m or mat()
    if not o.data.materials:o.data.materials.append(None)
    o.material_slots[0].link='OBJECT';o.material_slots[0].material=mm;return o
R=random.Random(7);U=R.uniform
def box(x,y,z,w,d,h,c,m=None,rot=(0,0,0),bev=None):return put(('box',bev) if bev else ('box',),(x,y,z),(w,d,h),c,rot,m)
def hsv(h,s,v):import colorsys;return colorsys.hsv_to_rgb(h%1,s,v)
PAL=[(.55,.03,.03),(.75,.42,.03),(.04,.16,.42),(.05,.30,.10),(.72,.68,.60),(.50,.10,.28),(.80,.60,.08),(.10,.35,.45),(.30,.08,.05),(.85,.25,.04),(.18,.10,.30),(.70,.72,.74),(.02,.02,.03),(.45,.55,.10)]
BOT=(.030,0),(.031,.13),(.026,.165),(.011,.20),(.011,.235),(.013,.236),(.013,.252);CAN=(.030,0),(.032,.006),(.032,.108),(.028,.115);JAR=(.038,0),(.040,.01),(.040,.10),(.034,.115),(.036,.117),(.036,.135);BIG=(.045,0),(.047,.02),(.043,.13),(.047,.17),(.044,.23),(.016,.29),(.016,.315);SPH=tuple((max(.001,.5*math.cos(a)),.5*math.sin(a)) for a in [(-90+i*18)*math.pi/180 for i in range(11)])
def lat(p,x,y,z,c,s=1,m=None,rot=(0,0,0)):return put(('lat',tuple(p)),(x,y,z),s,c,rot,m)
def product(x,z,room,y=.17):
    "one product, repeated side by side"
    t=R.random();c=R.choice(PAL);c2=R.choice(PAL+[(.8,.78,.7)]*5);g=mat(.28)
    if t<.40:
        w,h,d=U(.05,.13),min(room-.02,U(.10,.26)),U(.05,.12);n=R.randint(2,5)
        for i in range(n):
            q=x+w/2+i*(w+.004);j=U(-.012,.012);box(q,y+j,z+h/2,w,d,h,c,g);box(q,y+j-d/2-.0006,z+h*U(.55,.60),w*.86,.001,h*.32,c2,g);box(q,y+j-d/2-.0010,z+h*.26,w*.5,.001,h*.12,c2,g)
        return n*(w+.004)+.008
    p,rr,hh=(BOT,.032,.252) if t<.60 else (CAN,.032,.115) if t<.76 else (JAR,.041,.135) if t<.90 else (BIG,.047,.315)
    k=min(1.15,(room-.015)/hh);n=R.randint(3,6);st=2 if p in(CAN,JAR) and room>hh*2+.02 else 1
    for i in range(n):
        for s in range(st):
            q=x+rr*k+i*rr*2.06*k;zz=z+s*hh*k;gl=mat(.12);lat(p,q,y+U(-.008,.008),zz,c if p!=BIG else (.55,.62,.66),k,gl);lat([(rr*1.012,0),(rr*1.012,hh*(.30 if p in(BOT,BIG) else .55))],q,y-.0,zz+hh*k*.16,c2,k,g)
            if p in(BOT,BIG):lat([(.015,0),(.015,.018)],q,y,zz+hh*k*.945,R.choice(PAL) if i==0 else PAL[0],k,g)
    return n*rr*2.06*k+.01
def light(x,y,z,w,d,e,c=(1,.96,.9),rot=(0,0,0)):
    l=D.lights.new('l','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=d;l.energy=e;l.color=c;o=D.objects.new('l',l);o.location=(x,y,z);o.rotation_euler=rot;bpy.context.scene.collection.objects.link(o)
def lights(W,H,e=1.):light(0,-.9,H+.5,W*1.2,.5,38*e*W/2.7,rot=(math.radians(28),0,0));light(0,-2.6,H*.5,W,H,20*e*W/2.7,rot=(math.radians(90),0,0))
def shelves(W,zs,c,m=None,y=.24,d=.40,t=.022,ups=3,h=2.7,side=True):
    for z in zs:box(0,y,z-t/2,W,d,t,c,m)
    if side:
        for i in range(ups+1):box(-W/2+W*i/ups,y+.02,h/2,.028,d,h,c,m)
def wall(W,H,c,m=None,y=.46):box(0,y,H/2,W+.4,.02,H+.4,c,m)
def tiles(W,z0,z1,c,s=.15,y=.449,c2=None):
    box(0,y+.004,(z0+z1)/2,W,.01,z1-z0,(.42,.40,.36));n=int(W/s)+1
    for i in range(n):
        for j in range(int(round((z1-z0)/s))):
            k=U(.90,1.05);q=c2 if c2 and (i+j)%2 else c;box(-W/2+s*(i+.5),y-.002,z0+s*(j+.5),s-.006,.008,s-.006,tuple(v*k for v in q),mat(.16),bev=None)
def shirt(x,z,c,y=.2,w=.40,h=.66,fold=0):
    ph=U(0,6);def_=lambda u,v:((u-.5)*w*(1.0 if v>.62 or 1 else 1)*(1+.30*(v>.70)*(1-abs(u-.5)*0)) ,.018*math.sin(u*19+ph)*(1.1-v)+.02*math.sin(u*3.14),(v-1)*h+(-abs(u-.5)*.16 if v>.95 else 0))
    put(('grid',22,8,def_),(x,y,z),1,c,(0,0,U(-.12,.12)),mat(.85));box(x,y+.0,z+.02,.012,.012,.07,(.5,.5,.5),mat(.3,1))
def fruit(x,y,z,r,c,sq=1.):return lat(SPH,x,y,z,tuple(v*U(.82,1.12) for v in c),(2*r,2*r,2*r*sq),mat(.38,0,.18),(U(0,3),U(0,3),0))
# ---- the cells
def grocery(W,H):
    wall(W,H,(.30,.26,.20));zs=[.08,.50,.88,1.24,1.58,1.92,2.28];shelves(W,zs,(.62,.60,.55),ups=2)
    for a,b in zip(zs,zs[1:]+[2.68]):
        x=-W/2+.03
        while x<W/2-.05:x+=product(x,a,b-a-.05)
def pharmacy(W,H):
    wall(W,H,(.75,.78,.76));zs=[.62+.206*i for i in range(10)];shelves(W,zs,(.80,.82,.81),mat(.3),ups=3,t=.016)
    for i in range(3):
        for j in range(2):box(-W/2+W*(i+.5)/3,.05,.15+j*.29,W/3-.05,.02,.27,(.78,.80,.79),mat(.3));box(-W/2+W*(i+.5)/3,.035,.24+j*.29,.12,.012,.012,(.4,.4,.4),mat(.3,1))
    for z in zs:
        x=-W/2+.03
        while x<W/2-.06:
            w,h=U(.035,.085),U(.07,.155);n=R.randint(2,6);c=R.choice([(.82,.84,.84)]*5+[(.70,.80,.86),(.86,.80,.66),(.62,.78,.70)]);s=R.choice([(.05,.25,.55),(.02,.40,.30),(.70,.10,.10),(.80,.42,.05),(.35,.10,.45),(.05,.45,.65)])
            for i in range(n):
                q=x+w/2+i*(w+.002);box(q,.15,z+h/2,w,.09,h,c,mat(.4));box(q,.1045,z+h*.30,w*.96,.001,h*.22,s,mat(.4));box(q,.1042,z+h*.68,w*.6,.001,h*.08,s,mat(.4))
            x+=n*(w+.002)+.006
def loaf(x,y,z,l,c,rot=0):lat([(.004,-.5),(.045,-.44),(.062,-.25),(.066,0),(.062,.25),(.045,.44),(.004,.5)],x,y,z,c,(l*3.2,l*2.6,l*4.4),mat(.55,0,.25),(0,math.pi/2,rot))
def bakery(W,H):
    wall(W,H,(.62,.50,.34),mat(.8,0,.12));zs=[.35,.74,1.10,1.46,1.82,2.2];shelves(W,zs,(.36,.24,.13),mat(.7,0,.2),ups=2,t=.03)
    B=[(.62,.34,.11),(.52,.25,.07),(.70,.45,.20)]
    for k,z in enumerate(zs):
        for s in range(2):
            x0=-W/2+W*s/2+.04;w=W/2-.08;t=(k+s)%4
            if t==0:
                for i in range(int(w/.115)):
                    for j in range(3-(i%2)):lat([(.001,-.012),(.085,-.008),(.098,.0),(.085,.012),(.001,.018)],x0+.06+i*.115,.12+j*.02,z+.018+j*.033,tuple(v*U(.85,1.1) for v in (.60,.42,.22)),1.05,mat(.8,0,.35),(U(-.1,.1),U(-.1,.1),0))
                    lat([(.001,-.012),(.085,-.008),(.098,.0),(.085,.012),(.001,.018)],x0+.06+i*.115,.17,z+.11,(.62,.43,.22),1.05,mat(.8,0,.35),(1.25,0,U(-.3,.3)))
            elif t==1:
                box(x0+w/2,.16,z+.02,w,.30,.03,(.05,.045,.04),mat(.5,.4))
                for j in range(3):
                    for i in range(int(w/.30)):loaf(x0+.15+i*.30,.10+j*.05,z+.065+j*.055,.066,R.choice(B),U(-.05,.05))
            elif t==2:
                box(x0+w/2,.16,z+.02,w,.30,.03,(.05,.045,.04),mat(.5,.4))
                for j in range(3):
                    for i in range(int(w/.105)):fruit(x0+.055+i*.105,.05+j*.10,z+.06+j*.03,.052,R.choice(B),.72)
            else:
                for i in range(int(w/.052)):box(x0+.026+i*.052,.16,z+.10,.03,.18,.16+U(0,.03),(.56,.33,.12),mat(.7,0,.3),(U(-.05,.05),U(-.08,.08),0),bev=.2)
def beef(x,z,l,y=.2,k=1.):
    c=(.42,.055,.04);prof=[(.004,0),(.03,-.02),(.05,-.10),(.10,-.26),(.135,-.42),(.115,-.56),(.125,-.72),(.10,-.88),(.05,-1.0),(.005,-1.04)]
    lat(prof,x,y,z,c,(k,k*.6,l),mat(.42,0,.5),(0,0,U(0,3)));o=lat([(r*.72,zz) for r,zz in prof],x+.035*k,y-.028,z-.02,(.78,.66,.55),(k,k*.6,l*.96),mat(.5,0,.35));box(x,y,z+.05,.012,.012,.12,(.55,.55,.55),mat(.25,1))
def butcher(W,H):
    tiles(W,0,H,(.74,.76,.75));box(0,.18,2.30,W,.03,.03,(.6,.6,.6),mat(.25,1));box(0,.30,.44,W,.28,.88,(.50,.52,.54),mat(.3,.9));box(0,.26,.90,W,.36,.03,(.7,.7,.7),mat(.25,.6))
    x=-W/2+.2;i=0
    while x<W/2-.1:
        beef(x,2.24,U(1.0,1.18) if i%3 else U(.62,.8),k=U(.95,1.2) if i%3 else .72);x+=.31 if i%3 else .26;i+=1
    for i in range(9):fruit(-1.2+i*.29,.12,.97,.085,(.45,.07,.05),.6)
def sweets(W,H):
    wall(W,H,(.72,.60,.42));zs=[.10,.50,.88,1.24,1.60,1.96];shelves(W,zs,(.66,.62,.54),mat(.2),ups=2,t=.018);S=[(.70,.38,.08),(.55,.25,.06),(.80,.62,.30),(.22,.08,.04),(.85,.78,.66),(.75,.30,.33),(.45,.50,.12)]
    for k,z in enumerate(zs[:5]):
        for s in range(4):
            x0=-W/2+W*(s+.5)/4;w=W/4-.04;box(x0,.17,z+.012,w,.32,.018,(.72,.70,.66),mat(.18,.9));c=S[(k*3+s*2)%7];t=(k+s)%3
            for j in range(4):
                n=6 if t else 5
                for i in range(n):
                    q=x0-w/2+w*(i+.5)/n;y=.05+j*.075;zz=z+.045+j*.028
                    if t==0:box(q,y,zz,w/n*.86,.062,.05,tuple(v*U(.85,1.1) for v in c),mat(.35,0,.25),bev=.12);box(q,y,zz+.03,.018,.018,.012,(.75,.62,.35))
                    elif t==1:fruit(q,y,zz,w/n*.48,c,.8)
                    else:lat([(.030,0),(.036,.03),(.036,.052),(.010,.07)],q,y,zz-.03,c,1,mat(.4,0,.2))
    for i in range(7):
        c=R.choice([(.60,.10,.22),(.75,.62,.36),(.08,.22,.30),(.80,.76,.68)]);n=R.randint(3,6)
        for j in range(n):box(-W/2+.19+i*.385,.18,1.99+j*.085,.34,.28,.078,c,mat(.35));box(-W/2+.19+i*.385,.0395,1.99+j*.085,.10,.002,.05,(.85,.72,.35),mat(.3,.6))
def books(W,H):
    wall(W,H,(.16,.09,.05));zs=[.10,.46,.80,1.14,1.48,1.82,2.16,2.48];shelves(W,zs,(.22,.12,.06),mat(.5,0,.15),ups=3,d=.32)
    for k,z in enumerate(zs):
        x=-W/2+.03;rm=.30
        while x<W/2-.05:
            c=R.choice(PAL)
            if R.random()<.16:
                box(x+.09,.10,z+.13,.165,.02,.24,c,mat(.35),(-.1,0,0));box(x+.09,.087,z+.17,.12,.004,.07,R.choice(PAL),mat(.35),(-.1,0,0));box(x+.09,.087,z+.08,.10,.004,.02,(.8,.75,.6),mat(.35),(-.1,0,0));x+=.19;continue
            for i in range(R.randint(2,8)):
                w,h=U(.014,.045),U(.18,.265);box(x+w/2,.18+U(-.012,.012),z+h/2,w-.002,.17,h,tuple(min(.9,v*U(.7,1.2)) for v in c),mat(.45));box(x+w/2,.085,z+h*.72,w*.7,.012,h*.10,(.75,.62,.30),mat(.4));x+=w
                if x>W/2-.05:break
                if R.random()<.5:c=R.choice(PAL)
CL=[(.70,.69,.66),(.06,.09,.20),(.40,.05,.06),(.03,.03,.035),(.20,.32,.44),(.55,.42,.24),(.10,.22,.14),(.60,.20,.25),(.30,.30,.32),(.72,.52,.14)]
def clothes(W,H):
    wall(W,H,(.66,.62,.55));shelves(W,[2.05,2.40],(.45,.33,.20),mat(.5),ups=1)
    for z in(1.92,.98):box(0,.2,z,W,.022,.022,(.6,.6,.6),mat(.2,1))
    for z,h in((1.88,.72),(.94,.80)):
        x=-W/2+.12
        while x<W/2-.1:
            c=R.choice(CL)
            for i in range(R.randint(2,4)):shirt(x,z,tuple(v*U(.9,1.1) for v in c),y=.20+U(-.02,.02),w=U(.15,.21) if R.random()<.75 else .36,h=h*U(.86,1));x+=U(.060,.085)
            x+=.03
            if R.random()<.35:x+=.12;shirt(x,z,c,y=.10,w=.40,h=h);x+=.24
    for z in(2.06,2.41):
        x=-W/2+.2
        while x<W/2-.1:
            c=R.choice(CL)
            for j in range(R.randint(4,8)):box(x,.2,z+.02+j*.032,.27,.3,.029,tuple(v*U(.8,1.1) for v in (c if R.random()<.7 else R.choice(CL))),mat(.9),bev=.3)
            x+=.31
def shoe(x,y,z,c,k=1.,m=None,r=0):
    box(x,y,z+.012*k,.075*k,.24*k,.022*k,(.05,.045,.04) if R.random()<.7 else (.7,.68,.62),mat(.7),(0,0,r),bev=.4)
    put(('lat',SPH),(x+.05*k*math.sin(r),y-.06*k*math.cos(r),z+.035*k),(.078*k,.135*k,.066*k),c,(0,0,r),m or mat(.3));put(('lat',SPH),(x-.05*k*math.sin(r),y+.055*k*math.cos(r),z+.055*k),(.074*k,.13*k,.105*k),c,(0,0,r),m or mat(.3));put(('lat',SPH),(x-.05*k*math.sin(r),y+.045*k*math.cos(r),z+.098*k),(.052*k,.085*k,.03*k),(.03,.025,.02),(0,0,r),mat(.9))
def shoes(W,H):
    wall(W,H,(.68,.62,.54));zs=[.62,.92,1.20,1.48,1.76,2.04,2.34];shelves(W,zs,(.74,.70,.62),mat(.25),ups=2,t=.016)
    for z in zs:
        x=-W/2+.12
        while x<W/2-.08:
            c=R.choice([(.03,.025,.02),(.18,.08,.03),(.35,.17,.06),(.72,.70,.66),(.40,.04,.05),(.05,.08,.18),(.55,.42,.25)])
            for s in(-.05,.05):shoe(x+s,.13,z,c,.98,r=U(.45,.6))
            x+=U(.21,.25)
    for i in range(8):
        for j in range(5):box(-W/2+.17+i*.34,.2,.06+j*.115,.325,.30,.108,R.choice([(.72,.66,.54),(.60,.10,.08),(.08,.10,.12),(.40,.27,.14)]),mat(.6))
def fabric(W,H):
    wall(W,H,(.34,.24,.15));shelves(W,[1.32,1.76,2.20],(.30,.18,.09),mat(.6),ups=2);x=-W/2+.06
    while x<W/2-.03:
        c=hsv(U(0,1),U(.25,.85),U(.12,.7));r=U(.045,.075);h=U(1.0,1.24);lat([(r,0),(r,h)],x+r*.4,.14+U(0,.1),0,c,1,mat(.8,0,.1),(U(-.03,.03),U(-.04,.04),0));lat([(r*.35,h),(r*.35,h+.03)],x+r*.4,.14,0,(.5,.38,.22));x+=r*1.55
    for z in(1.33,1.77,2.21):
        x=-W/2+.17
        while x<W/2-.1:
            n=R.randint(5,8);w=U(.26,.31)
            for j in range(n):c=hsv(U(0,1),U(.3,.8),U(.15,.75));box(x,.2,z+.024+j*.046,w,.34,.042,c,mat(.85),bev=.35)
            x+=w+.02
def perfume(W,H):
    wall(W,H,(.13,.065,.035));zs=[.72,1.02,1.32,1.62,1.92,2.22];shelves(W,zs,(.70,.74,.72),mat(.08),ups=3,t=.010,d=.26);box(0,.2,.34,W,.44,.68,(.15,.075,.04),mat(.4,0,.2))
    for i in range(4):box(-W/2+W*(i+.5)/4,-.03,.34,W/4-.1,.02,.50,(.19,.10,.05),mat(.4))
    for z in zs:
        x=-W/2+.05
        while x<W/2-.04:
            t=R.random();c=R.choice([(.75,.50,.14),(.68,.26,.10),(.55,.62,.60),(.60,.20,.30),(.15,.25,.40),(.80,.72,.50)])
            if t<.6:w=U(.04,.07);h=U(.06,.14);box(x+w/2,.16,z+h/2,w,.03,h,c,mat(.06),bev=.1);lat([(.010,0),(.010,.02),(.014,.021),(.014,.045)],x+w/2,.16,z+h,(.78,.60,.25),1,mat(.15,1))
            else:w=.075;lat([(.004,0),(.034,.02),(.036,.05),(.014,.085),(.009,.12),(.012,.125),(.002,.16)],x+w/2,.16,z,c,U(.8,1.15),mat(.06))
            x+=w+U(.012,.03)
    for z in zs:light(0,.10,z+.285,W,.03,2.2,(1,.82,.55))
def mobiles(W,H):
    wall(W,H,(.80,.81,.83))
    for i in range(18):box(0,.445,i*.15+.07,W,.004,.012,(.45,.46,.48))
    for j,z in enumerate([2.42,2.14,1.86,1.58,1.30]):
        x=-W/2+.08
        while x<W/2-.05:
            c=R.choice(PAL);t=(j%2==0);n=R.randint(2,5)
            for i in range(n):
                w,h=(.105,.20) if t else (.085,.165);box(x,.36,z,w,.012,h,c if t else (.83,.83,.83),mat(.25));box(x,.352,z-.02,w*.62,.02,h*.62,R.choice([(.02,.02,.025),(.7,.7,.72),(.05,.12,.30),(.55,.10,.20)]),mat(.12),bev=.1);x+=w+.012
    box(0,.18,.95,W,.42,.05,(.70,.72,.74),mat(.1))
    for i in range(16):box(-W/2+.09+i*.168,.05,1.03,.075,.01,.15,(.012,.013,.016),mat(.06),(-.35,0,0),bev=.1);box(-W/2+.09+i*.168,.043,1.032,.066,.004,.13,R.choice([(.05,.25,.55),(.55,.20,.40),(.10,.45,.40),(.7,.4,.1)]),mat(.1,0,0,1.2),(-.35,0,0))
    for z in(.18,.50):
        box(0,.24,z-.02,W,.4,.02,(.7,.7,.7));x=-W/2+.03
        while x<W/2-.1:w=U(.09,.16);h=U(.10,.24);c=R.choice([(.82,.82,.82),(.04,.05,.06),(.75,.35,.05),(.05,.25,.50)]);[box(x+w/2+i*(w+.004),.16,z+h/2,w,.1,h,c,mat(.35)) for i in range(2)];x+=2*w+.02
def hardware(W,H):
    wall(W,H,(.40,.33,.24));zs=[.62,1.0,1.36];shelves(W,zs,(.33,.36,.38),mat(.5,.4),ups=2)
    for z in zs:
        x=-W/2+.12
        while x<W/2-.1:
            c=R.choice(PAL)
            for i in range(R.randint(1,3)):lat([(.085,0),(.088,.01),(.088,.17),(.092,.175),(.092,.185),(.08,.186)],x,.18,z,(.68,.68,.66),1,mat(.3,.7));lat([(.0895,.02),(.0895,.155)],x,.18,z,c,1,mat(.35));lat([(.0901,.06),(.0901,.10)],x,.18,z,(.8,.78,.7),1,mat(.35));x+=.195
    for i in range(6):
        q=-W/2+.24+i*.45;lat([(.10,-.09),(.205,-.10),(.225,-.05),(.225,.05),(.205,.10),(.10,.09)],q,.2+.0*i,.27,(.02,.02,.021),1.1,mat(.85),(math.pi/2,0,0));lat([(.11,-.095),(.12,-.095),(.12,-.05)],q,.12,.27,(.5,.5,.5),1.1,mat(.3,1),(math.pi/2,0,0))
    for i in range(20):
        q=-W/2+.08+i*.135;t=i%4;z=2.40-(i%3)*.05
        if t==0:box(q,.40,z-.12,.035,.02,.34,(.45,.20,.05));box(q,.40,z+.07,.13,.035,.045,(.35,.36,.37),mat(.3,1))
        elif t==1:lat([(.045,-.008),(.075,-.008),(.075,.008),(.045,.008)],q,.40,z-.08,(.8,.42,.03),1.2,mat(.4),(math.pi/2,0,0))
        elif t==2:box(q,.40,z-.12,.022,.012,.40,(.55,.55,.56),mat(.25,1),(0,.12,0))
        else:box(q,.40,z-.10,.085,.03,.22,R.choice(PAL),mat(.3))
    for i in range(5):lat([(.022,0),(.022,2.4)],-W/2+.05+i*.05,.38,0,(.70,.70,.68) if i%2 else (.36,.18,.08),1,mat(.4))
def shisha(x,y,z,c,k=1.):
    lat([(.05,0),(.095,.02),(.10,.08),(.07,.16),(.03,.22),(.028,.25)],x,y,z,c,k,mat(.05));lat([(.026,.25),(.034,.27),(.014,.30),(.022,.34),(.012,.40),(.026,.46),(.012,.52),(.020,.58),(.010,.64),(.055,.66),(.060,.67),(.012,.68),(.030,.72),(.032,.75)],x,y,z,(.72,.58,.26) if R.random()<.5 else (.7,.7,.7),k,mat(.18,1))
def cafe(W,H):
    wall(W,H,(.58,.44,.26),mat(.8,0,.15));tiles(W,0,1.05,(.10,.26,.20),.15,c2=(.72,.68,.56));box(0,.42,1.075,W,.06,.05,(.17,.09,.04),mat(.4))
    for x,w in((-.62,.95),(.72,.82)):
        box(x,.43,1.92,w,.04,1.10,(.19,.095,.04),mat(.35,0,.2));box(x,.405,1.92,w-.13,.01,.97,(.42,.42,.40),mat(.03,.85))
    box(0,.28,1.12,W,.30,.03,(.30,.16,.07),mat(.4))
    for i in range(9):shisha(-W/2+.17+i*.30,.24,1.14,R.choice([(.03,.22,.12),(.35,.04,.04),(.04,.08,.30),(.45,.30,.06)]),.95)
    box(0,.14,.45,W,.36,.90,(.56,.55,.52),mat(.35,.5));box(0,.12,.91,W,.44,.03,(.66,.66,.64),mat(.2,.8))
    for i in range(22):lat([(.022,0),(.028,.08),(.026,.082),(.02,.01)],-W/2+.10+i*.075,.02,.925,(.62,.70,.70),1,mat(.05))
    lat([(.10,0),(.12,.10),(.12,.20),(.05,.27),(.03,.32),(.035,.34)],.85,.10,.92,(.55,.24,.09),1,mat(.2,1));lat([(.09,0),(.10,.12),(.04,.20),(.03,.24)],1.14,.10,.92,(.70,.70,.70),1,mat(.15,1))
def resto(W,H):
    tiles(W,0,H,(.78,.76,.70),.15);box(0,.25,2.30,W,.42,.34,(.55,.56,.57),mat(.28,.95));box(0,.2,.44,W,.44,.88,(.52,.53,.55),mat(.28,.95));box(0,.18,.90,W,.5,.03,(.7,.7,.7),mat(.2,.9))
    for i in range(3):
        x=-W/2+.34+i*.62;lat([(.20,0),(.24,.05),(.24,.30),(.25,.31),(.225,.32),(.222,.26),(.001,.27)],x,.18,.915,(.70,.70,.70),1.05,mat(.2,.95));lat([(.001,.265),(.21,.262)],x,.18,.915,[(.75,.60,.36),(.35,.10,.03),(.55,.35,.12)][i],1.05,mat(.6,0,.5))
    for i in range(5):
        for j in range(9):lat([(.05,0),(.095,.02),(.10,.028),(.06,.01)],-W/2+1.95+(i%4)*.21 if i<4 else 0,.12+.1*(i//4),.92+j*.021,(.72,.72,.70),1,mat(.15,.7))
    for i in range(4):
        x=-W/2+.36+i*.66;box(x,.44,1.62,.60,.012,.62,[(.62,.05,.04),(.75,.45,.04),(.05,.28,.13),(.62,.05,.04)][i],mat(.3));lat([(.001,.01),(.12,.012),(.16,.03),(.17,.032),(.13,0)],x,.43,1.68,(.82,.80,.76),1.1,mat(.2),(math.pi/2,0,0));fruit(x,.415,1.68,.11,[(.55,.28,.06),(.40,.10,.03),(.30,.40,.08),(.65,.42,.14)][i],.9);box(x,.43,1.42,.40,.004,.05,(.88,.85,.70))
def juice(W,H):
    tiles(W,0,H,(.80,.72,.30),.15,c2=(.78,.78,.72));zs=[1.30,1.72,2.14];shelves(W,zs,(.72,.72,.70),mat(.2,.8),ups=2,t=.02);box(0,.2,.45,W,.42,.90,(.60,.61,.62),mat(.25,.9));box(0,.18,.92,W,.5,.035,(.72,.72,.70),mat(.2,.6))
    F=[((.80,.32,.02),.043),((.70,.52,.05),.05),((.55,.03,.03),.028),((.50,.05,.07),.045),((.25,.38,.05),.045),((.80,.62,.06),.04)]
    for k,z in enumerate(zs):
        for s in range(4):
            c,r=F[(k*2+s+k)%6];x0=-W/2+W*(s+.5)/4;w=W/4-.06;n=int(w/(2.05*r))
            for j in range(4 if r>.03 else 6):
                for i in range(n-j%2):fruit(x0-w/2+r+(i+.5*(j%2))*2.05*r,.10+j*.045,z+r+j*r*1.5,r,c)
    for i in range(5):lat([(.05,0),(.065,.02),(.075,.24),(.072,.26),(.03,.27),(.03,.30)],-W/2+.2+i*.19,.06,.94,R.choice([(.75,.33,.03),(.60,.05,.08),(.72,.62,.40),(.40,.52,.10)]),1,mat(.06))
    for i in range(22):lat([(.016,0),(.018,.3),(.016,.31),(.018,.62),(.016,.63),(.017,1.2)],.35+i*.042,.15+U(-.05,.05),.94,R.choice([(.42,.46,.12),(.34,.16,.10),(.50,.50,.18)]),1,mat(.5),(U(-.05,.05),U(-.06,.06),0))
def salon(W,H):
    wall(W,H,(.72,.72,.68),mat(.7,0,.05))
    for i in range(3):
        x=-W/2+.45+i*.9;box(x,.44,1.62,.70,.03,1.05,(.10,.06,.04),mat(.3));box(x,.42,1.62,.62,.01,.97,(.46,.48,.49),mat(.03,.9));box(x,.40,2.22,.6,.05,.05,(1,1,.95),mat(.4,0,0,5.));box(x,.30,.98,.80,.30,.04,(.20,.12,.07),mat(.3))
        for j in range(7):c=R.choice(PAL);lat(BOT if j%2 else JAR,x-.30+j*.095,.28,1.0,c,.8,mat(.2))
        box(x,.05,.62,.52,.12,.56,(.035,.03,.03),mat(.35),bev=.2);box(x,.05,1.0,.28,.08,.18,(.035,.03,.03),mat(.35),bev=.3);lat([(.04,0),(.04,.36)],x,.05,0,(.6,.6,.6),1,mat(.2,1));lat([(.22,0),(.22,.03),(.04,.05)],x,.05,0,(.6,.6,.6),1,mat(.2,1))
# ---- counters 2.0 x 1.0
def v_sweets(W,H):
    wall(W,H,(.55,.48,.40));box(0,.0,.14,W,.4,.28,(.62,.60,.56),mat(.25,.8));box(0,.0,.985,W,.42,.03,(.7,.7,.68),mat(.2,.9));S=[(.70,.38,.08),(.52,.22,.05),(.80,.62,.30),(.22,.08,.04),(.85,.78,.66),(.75,.28,.30)]
    for k,z in enumerate((.30,.52,.74)):
        box(0,.15,z,W,.36,.012,(.7,.74,.74),mat(.1))
        for s in range(5):
            x0=-W/2+W*(s+.5)/5;w=W/5-.03;box(x0,.14,z+.014,w,.30,.014,(.75,.72,.66),mat(.15,.9));c=S[(k*2+s)%6];t=(k+s)%3
            for j in range(4):
                for i in range(6):
                    q=x0-w/2+w*(i+.5)/6;y=.03+j*.07;zz=z+.045+j*.016
                    (box(q,y,zz,w/6*.86,.058,.042,tuple(v*U(.85,1.1) for v in c),mat(.35,0,.25),bev=.15) if t else fruit(q,y,zz,w/6*.46,c,.8))
        light(0,.0,z+.20,W,.02,2.5,(1,.86,.62))
def v_wood(W,H):
    wall(W,H,(.2,.12,.07));box(0,.1,.5,W,.3,1.0,(.24,.125,.055),mat(.4,0,.25));box(0,.05,.98,W+.1,.44,.04,(.30,.165,.08),mat(.3,0,.2));box(0,.05,.05,W,.36,.1,(.10,.05,.03),mat(.5))
    for i in range(4):x=-W/2+W*(i+.5)/4;box(x,-.055,.50,W/4-.05,.02,.74,(.28,.15,.07),mat(.4,0,.2));box(x,-.068,.50,W/4-.15,.02,.60,(.20,.10,.045),mat(.4,0,.2))
def v_steel(W,H):
    wall(W,H,(.5,.5,.5));box(0,.1,.40,W,.3,.80,(.58,.59,.60),mat(.32,.9));box(0,.04,.80,W+.1,.44,.03,(.72,.72,.72),mat(.2,.95));box(0,.0,.05,W,.3,.1,(.2,.2,.2))
    for i in range(3):box(-W/2+W*(i+.5)/3,-.055,.44,W/3-.02,.012,.62,(.60,.61,.62),mat(.28,.92))
    for i in range(6):x=-W/2+W*(i+.5)/6;lat([(.12,0),(.145,.02),(.145,.13),(.155,.135),(.135,.14)],x,.08,.815,(.7,.7,.7),1,mat(.2,.95));[fruit(x+U(-.09,.09),.08+U(-.09,.09),.95+U(0,.02),.025,[(.72,.56,.28),(.35,.16,.06),(.60,.10,.03),(.70,.45,.10),(.30,.38,.10),(.72,.62,.44)][i]) for _ in range(40)]
def v_goods(W,H):
    wall(W,H,(.25,.25,.24));box(0,.1,.06,W,.36,.12,(.45,.46,.47),mat(.4,.5));box(0,.05,.985,W+.1,.42,.03,(.62,.62,.60),mat(.25,.7));zs=[.13,.42,.70];shelves(W,zs,(.7,.72,.72),mat(.15),ups=2,h=1.,y=.18,d=.30,t=.012)
    for a in zs:
        x=-W/2+.03
        while x<W/2-.05:x+=product(x,a,.25,.10)
def f_drinks(W,H,kind=0):
    wall(W,H,(.78,.82,.86),mat(.4,0,0,.35));n=5;zs=[.03+i*(H-.03)/n for i in range(n)]
    for z in zs:box(0,.2,z-.006,W,.4,.012,(.8,.8,.8),mat(.3,.4));box(0,-.0,z+.0,W,.006,.03,(.75,.76,.78))
    for k,z in enumerate(zs):
        x=-W/2+.012
        while x<W/2-.045:
            if kind==0:
                p,rr,hh=[(BOT,.032,.252),(CAN,.032,.115),(BOT,.032,.252),(BIG,.047,.315),(BIG,.047,.315)][4-k];kk=min(.96,((H-.03)/n-.03)/hh);c=R.choice([(.30,.03,.02),(.75,.35,.03),(.03,.30,.10),(.78,.65,.05),(.06,.20,.50),(.65,.70,.72),(.02,.015,.01)])
                for i in range(R.randint(2,3)):
                    for st in range(2 if p==CAN else 1):
                        lat(p,x+rr*kk,.09,z+.002+st*.115,c if p!=BIG else (.55,.72,.85),kk,mat(.10));lat([(rr*1.01,hh*.22),(rr*1.01,hh*.52)],x+rr*kk,.09,z+st*.115,R.choice([(.8,.8,.8),(.6,.05,.05),(.05,.2,.5)]) if i==0 else (.8,.8,.78),kk,mat(.3))
                        if p!=CAN:lat([(.0145,0),(.0145,.02)],x+rr*kk,.09,z+hh*kk*.935,(.65,.05,.04),kk,mat(.3))
                    x+=rr*2.07*kk
            else:
                w,h=U(.055,.10),U(.10,.20);c=R.choice([(.82,.82,.80),(.55,.72,.85),(.85,.70,.35),(.70,.20,.25),(.40,.62,.30)]);[(box(x+w/2+i*(w+.003),.1,z+h/2,w,.08,h,c,mat(.3)),box(x+w/2+i*(w+.003),.0592,z+h*.55,w*.8,.001,h*.3,(.05,.22,.50),mat(.3))) for i in range(2)];x+=2*w+.012
def f_dairy(W,H):f_drinks(W,H,1)
def f_chips(W,H):
    wall(W,H,(.10,.10,.11))
    pil=lambda u,v:((u-.5),-.30*(1-(2*u-1)**2)**.5*(1-(2*v-1)**4)**.5+.02*math.sin(u*31)*(abs(v-.5)>.4),(v-.5))
    n=6
    for k in range(n):
        z=H*(k+.5)/n;box(0,.12,H*k/n+.01,W,.02,.012,(.6,.6,.6),mat(.3,1));x=-W/2+.075;c=None
        while x<W/2-.04:
            c=R.choice([(.70,.03,.02),(.82,.42,.02),(.03,.32,.10),(.04,.12,.50),(.75,.62,.04),(.40,.05,.30),(.85,.20,.03)]);m=mat(.22,.15)
            for i in range(R.randint(1,2)):put(('grid',14,14,pil),(x,.08,z),(.135,.13,H/n*.93),c,(0,U(-.06,.06),0),m);fruit(x+.0,.035,z-.03,.03,(.85,.68,.25),.7);box(x,.037,z+.045,.085,.006,.03,(.88,.86,.78),mat(.3));x+=.128
def f_news(W,H):
    wall(W,H,(.20,.13,.08));n=5
    for k in range(n):
        z=H*(k+.5)/n;box(0,.38,z+H/n*.42,W,.01,.008,(.6,.6,.6))
        for i in range(3):
            x=-W/2+W*(i+.5)/3+U(-.01,.01);news=(k+i)%2;w,h=W/3*.92,H/n*.92;r=(0,U(-.04,.04),0);c=(.70,.67,.58) if news else R.choice([(.65,.10,.08),(.10,.25,.45),(.78,.60,.10),(.60,.62,.60),(.45,.12,.35)])
            box(x,.36,z,w,.006,h,c,mat(.6),r);box(x,.355,z+h*.40,w*.86,.003,h*.12,(.50,.03,.03) if news else (.85,.82,.70),mat(.6),r)
            if news:
                box(x+w*.18,.355,z+h*.10,w*.50,.003,h*.30,(.22,.22,.22),mat(.6),r)
                for j in range(9):box(x-w*.27,.355,z+h*.24-j*h*.075,w*.30,.003,h*.028,(.16,.16,.15),mat(.6),r)
                for j in range(5):box(x+w*.18,.355,z-h*.12-j*h*.07,w*.50,.003,h*.028,(.16,.16,.15),mat(.6),r)
            else:fruit(x,.35,z-h*.06,w*.26,(.45,.26,.16),1.2);box(x,.34,z-h*.36,w*.7,.003,h*.10,(.85,.80,.2),mat(.6),r)
CELL=[(f.__name__,f,2.7,2.7,512,512) for f in (grocery,pharmacy,bakery,butcher,sweets,books,clothes,shoes,fabric,perfume,mobiles,hardware,cafe,resto,juice,salon)]+[(f.__name__,f,2.,1.,512,256) for f in (v_sweets,v_wood,v_steel,v_goods)]+[(f.__name__,f,.62,1.24,256,512) for f in (f_drinks,f_dairy,f_chips,f_news)]
if __name__=='__main__':
    for i,(n,f,W,H,pw,ph) in enumerate(CELL):
        if ONLY and n not in ONLY:continue
        reset();R.seed(100+i);f(W,H);lights(W,H,.9 if W>1 else 1.)
        s=bpy.context.scene;c=D.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(W,H);o=D.objects.new('c',c);o.location=(0,-6,H/2);o.rotation_euler=(math.pi/2,0,0);s.collection.objects.link(o);s.camera=o
        s.render.resolution_x=pw;s.render.resolution_y=ph;s.render.filepath=f'{OUT}/{n}.png';bpy.ops.render.render(write_still=True);print('CELL',n,flush=True)
