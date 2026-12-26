// People who sell in the open: goods spread on a cloth, low tables, racks, braziers, tea, bread, balloons. Drawn by clutter.js's
// instanced pools; placed in rows and small clusters wherever open.js finds free ground, more of them round markets, big mosques,
// metro stations and along the river, next to none in the swept places.
import {rg,ri} from './lod.js';
import {initOpenGround,trashAt} from './open.js';
const PI=Math.PI;
// kind: [half length, half depth, [seller across, seller ahead, how: 0 stands, 1 sits on the ground, 2 on a stool], [customers: across, ahead], [price cards: across, up, ahead, turn, lean]]
// x runs along the row, z towards the customers
export const KIND={
 shoes:[1.08,.72,[.25,-1.02,2],[[-.5,1.12],[.45,1.22]],[[-.62,.14,.10,.1,-.35],[.38,.14,.34,-.12,-.35]]],
 rolls:[1.06,.66,[-.35,-1.02,0],[[-.6,1.04],[.1,1.10],[.7,1.02]],[[.15,.86,-.52,0,-.12]]],
 books:[1.14,.80,[.5,-1.12,2],[[-.6,1.22],[.35,1.28]],[[-.35,.30,-.05,.15,-.3],[.72,.16,.60,-.2,-.5]]],
 veg:[1.02,.66,[0,-.96,1],[[-.45,1.04],[.5,1.12]],[[-.66,.52,.02,.1,-.2],[.66,.50,.04,-.1,-.2]]],
 stand:[.72,.44,[.55,-.80,0],[[-.35,.92],[.4,.98]],[[-.46,1.36,-.23,0,-.42]]],
 rail:[1.0,.62,[-1.3,-.35,0],[[-.4,1.02],[.45,1.05]],[[.1,1.80,-.18,0,0]]],
 toys:[1.02,.68,[.1,-.98,1],[[-.55,1.08],[.3,1.10]],[[.62,.18,.42,-.2,-.35]]],
 balloon:[.24,.24,[.42,-.42,0],[[.1,.95]],[]],
 tea:[.62,.36,[.05,-.74,0],[[-.35,.86],[.35,.92]],[[-.42,.95,.345,0,0]]],
 corn:[.60,.40,[.1,-.78,0],[[-.45,.88],[.3,.95]],[[.40,.95,.33,.05,-.25]]],
 fig:[.86,.50,[-.25,-.88,0],[[-.4,.96],[.4,1.0]],[[.1,1.30,-.02,0,-.1]]],
 bread:[1.02,.52,[.1,-.90,0],[[-.5,.98],[.4,1.04]],[]],
 scarf:[1.02,.42,[-1.25,.1,0],[[-.35,.94],[.4,.98]],[[.72,.78,.36,0,-.3]]],
 souv:[.98,.60,[.35,-.92,2],[[-.4,1.02],[.4,1.06]],[[-.70,.13,.48,.15,-.4]]]};
// ---- models, made with clutter.js's kit: surface kind 12 is goods whose hue changes from seller to seller, 7 a bulb
export function vendorModels(O,{T,kit,at,box,ball,cyl,rod,tube,lathe,R,sack,carton,phone}){
 const pick=a=>a[Math.min(a.length-1,R()*a.length|0)],DYE=[0xa8305c,0x2f6ca6,0xc8702e,0x6a4480,0x2f8a80,0xc9a23a,0x9a2830,0x20242c,0xcf98aa,0x4c8450,0xe2dccf,0x31447c,0x20242c,0x7a6a58,0x9fb4c4],lo=phone?1:0;
 // a cloth or tarpaulin lying on the ground, creased, with a wandering edge
 const cloth=(k,w,d,hex,kd=10,t=0,y=.018,x=0,z=0,ry=0)=>{const g=new T.PlaneGeometry(w,d,8,6).rotateX(-PI/2),p=g.attributes.position;for(let i=0;i<p.count;i++){const X=p.getX(i),Z=p.getZ(i),e=Math.abs(X)>w*.49||Math.abs(Z)>d*.49;p.setXYZ(i,X+(e?R(-.035,.035):0),(e?R(-.008,.012):R(0,.012)),Z+(e?R(-.035,.035):0))}g.computeVertexNormals();k.add(at(g,x,y,z,0,ry),hex,kd,.92,0,t)};
 const blob=(r,x,y,z,sx,sy,sz,ry=0,a=6,b=4)=>at(new T.SphereGeometry(r,a,b),x,y,z,0,ry,0,sx,sy,sz);
 const crate=(k,x,y,z,w,h,d,a=0)=>{const f=k.n,n=lo?4:6;for(const s of[1,-1]){for(let i=0;i<3;i++)k.add(box(w,.028,.014,0,.03+i*(h-.05)/2,s*d/2),0xb79561,2,.85).add(box(.014,.028,d,s*w/2,.03+i*(h-.05)/2,0),0xb79561,2,.85);for(let i=0;i<n;i++)k.add(box(.02,h,.02,-w/2+.02+i*(w-.04)/(n-1),h/2,s*(d/2-.012)),0xa9854f,2,.85)}k.move(f,x,y,z,0,a,0)};
 const seat=(k,x,z,hex=0x8a5a2c)=>{const f=k.n;k.add(cyl(.17,.15,.03,9,0,.30,0),hex,0,.6);for(let i=0;i<4;i++){const a=i*PI/2+.6;k.add(rod([Math.cos(a)*.12,.29,Math.sin(a)*.12],[Math.cos(a)*.16,0,Math.sin(a)*.16],.013,4),hex,0,.6)}k.move(f,x,0,z)};
 // heap of round things: a smooth mound with whole ones over it
 const heap=(k,x,z,y,a,b,h,r,hex,t=0,kd=4,sq=1)=>{k.add(blob(1,x,y,z,a*.96,h,b*.96,0,10,6),hex,kd,.6,0,t);const n=Math.round(a*b*3.1/(r*r*3.6)*(lo?.5:.85));for(let i=0;i<n;i++){const u=Math.sqrt((i+.5)/n),f=i*2.39996,X=Math.cos(f)*u,Z=Math.sin(f)*u,H=h*Math.sqrt(Math.max(0,1-u*u*.94)),c=new T.Color(hex).multiplyScalar(R(.72,1.12)).getHex();k.add(blob(r*R(.9,1.08),x+X*a,y+H+r*.12,z+Z*b,sq,.9,1,R(0,6),lo?5:6,lo?3:4),c,kd,.5,0,t)}};
 const bulb=(k,x,z,h)=>k.add(rod([x,0,z],[x,h,z],.010,4),0x8a8a86,1,.5,.5).add(ball(.036,7,5,x,h-.03,z+.045),0xfff2d8,7,.4);
 const LEATH=[0x1c1614,0x5a3018,0x8a5630,0x2a2622,0xd9d3c6,0x20304c,0x7a1f22,0x3a3a3c];
 // ---- shoes and packets of socks on a cloth
 {const k=kit();cloth(k,2.12,1.40,0xffffff,10,1);
  const shoe=(x,z,hex,s)=>{k.add(blob(.05,x+s*.042,.045,z,.86,.62,2.4,0,lo?5:7,lo?3:4),hex,0,.45);if(!lo)k.add(box(.076,.018,.235,x+s*.042,.022,z),0x15120f,8,.85);k.add(at(new T.CircleGeometry(.036,lo?4:6),x+s*.042,.079,z-.045,-PI/2+.22,0,0,.8,1.5,1),new T.Color(hex).multiplyScalar(.3).getHex(),0,.8)};
  for(let j=0;j<4;j++)for(let i=0;i<8;i++){if(R()<.07)continue;const x=-.90+i*.205+R(-.015,.015),z=-.18+j*.235+R(-.012,.012);if(i>5&&j<2){for(let q=0;q<(lo?2:4);q++)k.add(box(.17,.022,.10,x+R(-.02,.02),.03+q*.022,z+R(-.02,.02),0,R(-.2,.2)),pick(DYE),12,.7);continue}const c=pick(LEATH);for(const s of[1,-1])shoe(x,z,c,s)}
  for(let i=0;i<7;i++)k.add(box(.32,.115,.2,-.86+(i%4)*.35,.075+(i>3?.117:0),-.50+R(-.02,.02),0,R(-.08,.08)),pick([0xb9854e,0xd8d2c4,0x6d7a86,0xa5332c]),10,.85);sack(k,.78,0,-.48,.24,0xffffff,2);seat(k,.25,-1.02,0x2a5fa0);O.shoes=k.done()}
 // ---- rolled scarves and tops filling a low platform
 {const k=kit();k.add(box(2.06,.05,1.26,0,.44,0,.10),0x8d6d42,2,.9);for(const s of[1,-1])for(const x of[-.95,0,.95])k.add(rod([x,0,s*.52],[x,.42-s*.05,s*.52],.024,4),0x7a5a38,2,.9);
  {const g=new T.PlaneGeometry(2.1,.42,12,2),p=g.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,Math.sin(p.getX(i)*17)*.018*(1-p.getY(i)));g.computeVertexNormals();k.add(at(g,0,.20,.66),0xffffff,10,.95,0,1);for(const s of[1,-1]){const h=new T.PlaneGeometry(1.26,.42,6,2);h.computeVertexNormals();k.add(at(h,s*1.045,.22,0,0,s*PI/2),0xffffff,10,.95,0,1)}}
  const nx=lo?8:11,nz=lo?5:7;for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const x=-.93+i*1.86/(nx-1)+R(-.02,.02),z=-.54+j*1.08/(nz-1)+R(-.02,.02);R()<.3?k.add(box(.17,R(.04,.09),.14,x,.505-z*.10,z,.10,R(-.3,.3)),pick(DYE),12,.85):k.add(blob(.1,x,.505-z*.10,z,1.12*11/nx,R(.42,.62),.72*7/nz,R(-.7,.7),7,4),pick(DYE),12,.85)}
  for(let i=0;i<3;i++)k.add(rod([.6+i*.12,.5,-.55],[.6+i*.12,.95+i*.1,-.6],.006,3),0x8a8a86,1,.5,.5);carton(k,-.6,0,-.05,.5,.34,.4,.2);bulb(k,-.92,-.56,1.7);O.rolls=k.done()}
 // ---- second-hand books: spines in cartons at the back, stacks, covers laid out in front
 {const k=kit(),COV=[0x8c2a22,0x1f3f6b,0x2c5a3a,0xc9b98a,0xd8cfb8,0x6a3a5a,0xb87a26,0x2a2a2e,0x4a7a8a,0xa8a294];cloth(k,2.24,1.56,0x3a5a7a,6,0);
  const bk=(x,y,z,w,h,d,ry,rx=0)=>{const f=k.n,c=pick(COV);k.add(box(w,h,d,0,h/2,0),c,10,.7).add(box(w*.96,h*.72,d+.004,-.004,h/2,.002),0xd8cdb0,10,.95);k.move(f,x,y,z,rx,ry,0)};
  for(let j=0;j<3;j++)for(let i=0;i<9;i++)if(R()<.94)bk(-.94+i*.235+R(-.02,.02),.026,.62-j*.30+R(-.02,.02),.155,R(.015,.035),.22,R(-.16,.16));
  for(const [x,n]of[[-.92,9],[-.70,12],[-.47,7],[.52,11],[.76,8],[.96,13]]){let y=.026;for(let i=0;i<(lo?n>>1:n);i++){const h=R(.018,.042)*(lo?2:1);bk(x+R(-.015,.015),y,-.30+R(-.015,.015),.16,h,.23,R(-.2,.2));y+=h}}
  for(const x of[-.72,.02,.70]){k.add(box(.64,.24,.012,x,.14,-.44),0x9a7448,10,.95).add(box(.64,.24,.012,x,.14,-.70),0x9a7448,10,.95);for(let q=0;q<(lo?9:16);q++){const w=.60/(lo?9:16),c=pick(COV);k.add(box(w*.92,R(.23,.31),.17,x-.29+(q+.5)*w,.17,-.57,0,0,R(-.08,.08)),c,10,.7)}}
  seat(k,.5,-1.12,0x7a5a38);O.books=k.done()}
 // ---- vegetables in shallow palm baskets, greens in bundles, a pair of scales
 {const k=kit();cloth(k,2.0,1.30,0x9a8a62,10,0);const basket=(x,z,r,hex,t,fr,sq)=>{k.add(lathe([[r*.62,0],[r*.98,.17],[r*1.02,.19],[r*.95,.18],[r*.6,.03]],lo?9:14).translate(x,.03,z),0xb08d56,2,.9);for(const y of[.07,.13])k.add(at(new T.TorusGeometry(r*(.62+y*2.05),.012,3,lo?9:14),x,.03+y,z,PI/2),0x8a6a3c,2,.9);heap(k,x,z,.17,r*.86,r*.86,.16,lo?fr*1.25:fr,hex,t,4,sq)};
  basket(-.66,.02,.33,0xc22a14,0,.042,1);basket(.02,.14,.31,0xffffff,1,.040,1.3);basket(.66,.02,.33,0xffffff,2,.045,1);
  // tied greens: a fan of stalks and a tuft of leaves
  for(let i=0;i<(lo?6:11);i++){const f=k.n,x=-.80+i*(1.62/(lo?5:10)),c=pick([0x2f6a22,0x3f7a2a,0x255a24,0x4a8636]);k.add(at(new T.ConeGeometry(.075,.26,5,1),0,.05,.05,PI/2+.05,0,0,1,1,.6),c,10,.9).add(at(new T.ConeGeometry(.10,.17,6,1),0,.06,.17,PI/2-.25,R(0,3),0,1,1,.55),new T.Color(c).multiplyScalar(1.25).getHex(),10,.9).add(at(new T.ConeGeometry(.07,.15,5,1),.03,.10,.12,PI/2-.6,.5,0,1,1,.5),c,10,.9).add(box(.05,.03,.02,0,.055,-.03),0xc9b98a,10,.9);k.move(f,x+R(-.02,.02),.03,.44+R(-.02,.02),0,R(-.25,.25),0)}
  for(let i=0;i<(lo?5:9);i++)k.add(blob(.05,-.18+i*.05+R(-.02,.02),.06+(i%2)*.05,-.36+R(-.05,.05),1,1,2.6,1.57+R(-.2,.2),6,4),0x6a8a2c,4,.5);
  k.add(box(.22,.10,.2,.50,.08,-.42),0x7a2f22,1,.6,.3).add(box(.42,.02,.03,.50,.17,-.42),0x8a8a86,1,.4,.7);for(const s of[1,-1])k.add(at(lathe([[.01,0],[.10,.012],[.135,.05]],10),.50+s*.2,.185,-.42),0xb4b4b0,1,.35,.85);sack(k,-.60,0,-.44,.21,0xb8a47a,0);sack(k,.86,0,-.44,.18,0xffffff,3);O.veg=k.done()}
 // ---- folding stand with sunglasses, phone covers and watches
 {const k=kit(),T1=.46,py=(v)=>.93+v*Math.sin(T1),pz=v=>.02-v*Math.cos(T1)*1;// v runs up the tilted board
  for(const s of[1,-1])k.add(rod([s*.55,0,.36],[s*.55,1.02,-.26],.014,5),0x8a8a86,1,.4,.7).add(rod([s*.52,0,-.36],[s*.52,.86,.32],.014,5),0x8a8a86,1,.4,.7);k.add(rod([-.55,.36,.14],[.55,.36,.14],.011,4),0x8a8a86,1,.4,.7);
  const f=k.n;k.add(box(1.34,.035,.86,0,0,0),0xe4e0d4,10,.9).add(box(1.38,.05,.03,0,.012,.44),0xffffff,0,.6,0,1).add(box(1.38,.05,.03,0,.012,-.44),0xffffff,0,.6,0,1).add(box(.03,.05,.9,.68,.012,0),0xffffff,0,.6,0,1).add(box(.03,.05,.9,-.68,.012,0),0xffffff,0,.6,0,1);
  const LN=[0x0c0c0e,0x2a1a10,0x101c2c,0x3a2410,0x0e2418];for(let j=0;j<(lo?4:5);j++)for(let i=0;i<4;i++){const x=-.57+i*.165,z=-.33+j*(lo?.20:.165),c=pick(LN);for(const s of[1,-1])k.add(at(new T.CircleGeometry(.031,7),x+s*.036,.045,z,-PI/2+.55,0,0,1.12,1,1),c,0,.1,.3);k.add(box(.145,.007,.008,x,.056,z-.022),pick([0x15120f,0xc9a24a,0x6a3a1c,0x15120f]),0,.3,.3).add(box(.006,.006,.10,x+.07,.03,z-.06),0x15120f,0,.4).add(box(.006,.006,.10,x-.07,.03,z-.06),0x15120f,0,.4)}
  for(let j=0;j<4;j++)for(let i=0;i<6;i++)k.add(box(.075,.014,.15,.11+i*.092,.028,-.31+j*.185,0,R(-.05,.05)),pick(DYE),12,.35).add(box(.022,.004,.03,.132+i*.092,.037,-.36+j*.185),0x101012,0,.3);
  k.move(f,0,.965,.0,T1);k.add(box(.5,.34,.34,-.1,.17,-.1,0,.2),0x9a7448,10,.95).add(rod([.62,.9,-.2],[.62,1.75,-.22],.008,3),0x8a8a86,1,.5,.5).add(ball(.034,7,5,.62,1.73,-.18),0xfff2d8,7,.4);O.stand=k.done()}
 // ---- clothes on a rail, more of them in a heap in front
 {const k=kit();for(const s of[1,-1])k.add(rod([s*.92,0,-.42],[s*.92,1.68,-.18],.016,5),0x9a9a96,1,.35,.8).add(rod([s*.92,0,.06],[s*.92,1.68,-.18],.016,5),0x9a9a96,1,.35,.8);k.add(rod([-1.0,1.68,-.18],[1.0,1.68,-.18],.016,6),0x9a9a96,1,.35,.8).add(rod([-.92,.30,-.38],[.92,.30,-.38],.012,4),0x9a9a96,1,.35,.8);
  const n=lo?11:18;for(let i=0;i<n;i++){const x=-.82+i*1.64/(n-1),c=pick(DYE),L=R(.62,1.02),g=new T.BufferGeometry(),P=[],I=[];// a shirt seen from its side: narrow at the hanger, wider below, sleeves hanging
   for(const [y,w]of[[1.60,.03],[1.56,.20],[1.30,.235],[1.58-L*.7,.22],[1.58-L,.24]])for(const s of[-1,1])P.push(x+Math.sin(y*9+i)*.012,y,-.18+s*w*(s>0?1:.9));for(let j=0;j<4;j++){const a=j*2;I.push(a,a+2,a+1,a+1,a+2,a+3)}const q=P.length/3;P.push(x,1.55,-.18+.19,x+.03,1.10,-.18+.27,x+.02,1.14,-.18+.18);I.push(q,q+1,q+2);
   g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(P.length/3*2),2));g.setIndex(I);g.translate(-x,0,.18);g.rotateY(i%5===2?1.25:R(-.55,.55));g.translate(x,0,-.18);g.computeVertexNormals();k.add(g,c,12,.92)}
  cloth(k,1.9,.62,0xffffff,10,1,.018,0,.34);for(let i=0;i<(lo?14:30);i++)k.add(blob(.13,R(-.75,.75),.05+R(0,.10),.34+R(-.16,.16),R(.8,1.3),.38,R(.7,1.1),R(0,3),7,4),pick(DYE),12,.92);O.rail=k.done()}
 // ---- toys: balls, cars, dolls, windmills on a cloth
 {const k=kit();cloth(k,2.0,1.34,0xffffff,10,1);const B=[0xc44034,0x3568b0,0xd8b03a,0x3a8a52,0xc97a9c,0xd07a34];
  for(let i=0;i<5;i++){const r=R(.09,.13);k.add(ball(r,lo?8:12,lo?6:8,-.78+i*.23,r+.02,-.42),B[i%6],12,.3).add(at(new T.SphereGeometry(r*1.012,lo?8:12,2,0,2*PI,1.25,.64),-.78+i*.23,r+.02,-.42,.5,0,.4),0xf0ece0,0,.3)}
  for(let i=0;i<8;i++){const f=k.n,c=pick(B);k.add(box(.085,.04,.19,0,.045,0),c,12,.3).add(box(.07,.035,.09,0,.08,-.01),0x1a2028,0,.15);if(!lo)for(const s of[1,-1])for(const z of[.055,-.055])k.add(cyl(.02,.02,.012,6,s*.042,.022,z,0,PI/2),0x121212,8,.9);k.move(f,-.80+(i%4)*.2,.02,.10+(i>3?.27:0),0,R(-.4,.4),0)}
  for(let i=0;i<7;i++){const f=k.n,c=pick(B);k.add(at(new T.ConeGeometry(.07,.17,7),0,.085,0),c,12,.6).add(ball(.042,7,5,0,.205,0),0xd9a98a,0,.5).add(ball(.046,7,4,0,.215,-.01,1,.95,1),pick([0x2a1a10,0xc9a24a,0x5a2a14]),0,.7);k.move(f,.12+(i%4)*.17,.02,-.36+(i>3?.22:0),0,R(-.5,.5),0)}
  for(let i=0;i<6;i++)k.add(box(.20,.27,.035,.20+(i%3)*.26,.045,.18+(i>2?.31:0),-PI/2,0,R(-.1,.1)),pick(B),12,.4).add(box(.13,.12,.037,.20+(i%3)*.26,.048,.18+(i>2?.31:0),-PI/2,0,0),0xeae4d4,0,.3);
  for(let i=0;i<4;i++){const x=.80+i*.05,h=.55+i*.07;k.add(rod([x,.0,-.52],[x-.05+i*.05,h,-.55],.005,3),0xe8e4d8,0,.5);for(let q=0;q<4;q++)k.add(at(new T.CircleGeometry(.055,3),x-.05+i*.05+Math.cos(q*PI/2)*.045,h+Math.sin(q*PI/2)*.045,-.54,0,.3,q*PI/2),B[(q+i)%6],12,.3)}O.toys=k.done()}
 // ---- balloons on a pole planted in a bucket, bags of spun sugar below them
 {const k=kit();k.add(lathe([[.0,0],[.13,0],[.165,.26],[.175,.27],[.15,.25],[0,.22]],10),0xffffff,0,.5,0,1).add(rod([0,.1,0],[0,2.5,0],.017,5),0x8a6a3c,2,.9);const H=[0xd04468,0x3a78bc,0xdcb53a,0x4a9c62,0xd87a3a,0x8a58a8,0xe8e2d4];
  const n=lo?10:17;for(let i=0;i<n;i++){const u=(i+.5)/n,f=i*2.39996,s=Math.sqrt(1-(1-2*u)**2),x=Math.cos(f)*s*.37,z=Math.sin(f)*s*.37,y=2.72+(1-2*u)*.42;k.add(blob(.155,x,y,z,.94,1.16,.94,0,lo?7:10,lo?5:7),H[i%7],12,.22)}
  for(let j=0;j<3;j++){k.add(rod([-.24,1.18+j*.34,0],[.24,1.18+j*.34,0],.009,3),0x8a6a3c,2,.9).add(rod([0,1.18+j*.34,-.24],[0,1.18+j*.34,.24],.009,3),0x8a6a3c,2,.9);for(let i=0;i<4;i++){const a=i*PI/2+j*.0;k.add(blob(.098,Math.cos(a)*.215,1.03+j*.34,Math.sin(a)*.215,.95,1.42,.95,R(0,3),lo?6:8,5),i%2?0xf2a8c4:0xf4e6ee,6,.35)}}O.balloon=k.done()}
 // ---- tea: painted box, ring burner, kettles, glasses on a tray, stools for the customers
 {const k=kit();k.add(box(1.18,.74,.62,0,.42,0),0xffffff,0,.6,0,1).add(box(1.26,.04,.70,0,.81,0),0xb8bab8,1,.35,.8).add(box(1.0,.46,.012,0,.44,.316),0xffffff,0,.6,0,2);for(const x of[-.5,.5])for(const z of[-.25,.25])k.add(box(.05,.06,.05,x,.03,z),0x2a2a28,1,.7,.4);
  k.add(cyl(.13,.15,.05,10,-.36,.855,-.08),0x2a2a28,1,.6,.5).add(at(lathe([[0,0],[.12,0],[.135,.05],[.115,.15],[.05,.20],[.02,.235],[0,.24]],lo?9:14),-.36,.885,-.08),0xb9bbb8,1,.28,.85).add(tube([[-.24,.93,-.08],[-.17,.98,-.08],[-.13,1.07,-.08]],.016,4,5),0xb9bbb8,1,.3,.8).add(tube([[-.45,1.05,-.08],[-.40,1.19,-.08],[-.30,1.19,-.08],[-.27,1.05,-.08]],.008,7,4),0x1a1918,8,.7);
  k.add(at(lathe([[0,0],[.075,0],[.08,.22],[.06,.26],[.035,.30],[0,.30]],lo?8:12),-.08,.83,-.16),0x9c2a20,0,.3);k.add(cyl(.17,.17,.012,lo?10:16,.26,.838,.08),0xc4c6c2,1,.25,.85);for(let i=0;i<7;i++){const a=i*1.047,q=i<6?.11:0;k.add(cyl(.027,.022,.085,7,.26+Math.cos(a)*q,.887,.08+Math.sin(a)*q),i%3?0x5a1d08:0xb8c2bc,0,.1)}
  for(let i=0;i<3;i++)k.add(cyl(.05,.05,.13,8,.14+i*.13,.895,-.24),[0xe8e4d8,0x2a1a10,0x6a4a20][i],0,.3).add(cyl(.052,.052,.025,8,.14+i*.13,.97,-.24),0xa02a22,0,.5);k.add(lathe([[0,0],[.13,0],[.145,.05],[.145,.36],[.10,.44],[.05,.46],[.05,.52],[0,.52]],lo?8:12).translate(.82,0,-.2),0x2a5fa0,1,.55,.3).add(tube([[.80,.50,-.2],[.7,.62,-.22],[.4,.78,-.3],[-.2,.80,-.28]],.01,7,3),0xc87a20,8,.7);
  k.add(rod([.56,.8,-.3],[.56,1.85,-.32],.01,4),0x8a8a86,1,.5,.5).add(ball(.036,7,5,.52,1.82,-.28),0xfff2d8,7,.4);seat(k,-.85,.95,0x2a5fa0);seat(k,-.35,1.25,0xa02a22);seat(k,.95,.85,0x2a5fa0);O.tea=k.done()}
 // ---- corn roasted over charcoal: palm crates for legs, cobs in rows, husks on the ground
 {const k=kit();crate(k,-.34,0,0,.42,.52,.50,0);crate(k,.34,0,0,.42,.52,.50,0);crate(k,0,.52,0,1.18,.26,.66,0);k.add(box(1.14,.02,.62,0,.70,0),0x8a7a5a,10,.95).add(box(.52,.09,.40,-.28,.80,-.02),0x2a2826,1,.8,.4).add(box(.46,.02,.34,-.28,.85,-.02),0x3a0f04,3,.95);
  for(let i=0;i<9;i++)k.add(box(.05,.035,.045,-.48+R(0,.4),.865,-.02+R(-.14,.14),R(0,2),R(0,2),0),i%3?0x141210:0xc8380c,i%3?3:7,.9);const cob=(x,y,z,ry,c,hk)=>{k.add(blob(.031,x,y,z,3.1,1,1,ry,6,5),c,4,.5);if(hk)k.add(at(new T.ConeGeometry(.03,.13,5),x-Math.cos(ry)*.13,y,z+Math.sin(ry)*.13,0,ry,PI/2),0xb8b070,10,.9)};
  for(let i=0;i<4;i++)cob(-.28+R(-.03,.03),.905,-.16+i*.085,R(-.15,.15),pick([0xb87818,0x8a4a12,0xd0a030]),0);for(let j=0;j<3;j++)for(let i=0;i<(j?5-j:5);i++)cob(.31+R(-.02,.02),.745+j*.052,-.22+i*.095+j*.045,PI*R(-.04,.04),0xe0bc48,1);
  for(let i=0;i<(lo?7:15);i++)k.add(at(new T.ConeGeometry(.035,.24,4),.62+R(-.24,.26),.035+R(0,.05),-.10+R(-.22,.3),PI/2+R(-.3,.3),R(0,6),0,1,1,.4),pick([0x9aa85a,0xb8b878,0x7a9040]),10,.9);k.add(at(new T.CircleGeometry(.13,3),-.05,.98,.2,-.9,0,.3),0xb79561,2,.9).add(blob(.2,-.82,.13,-.15,1,.75,1,0,8,5),0x3a3632,10,.95);O.corn=k.done()}
 // ---- prickly pears: painted box barrow on three wheels, fruit on ice, a jug of water
 {const k=kit();k.add(box(1.60,.44,.84,0,.66,0),0xffffff,0,.65,0,1).add(box(1.70,.06,.94,0,.90,0),0x9a7850,2,.85).add(box(1.40,.26,.012,0,.66,.427),0xffffff,0,.65,0,2).add(box(1.40,.26,.012,0,.66,-.427),0xffffff,0,.65,0,2);for(const s of[1,-1])k.add(box(1.72,.11,.03,0,.95,s*.47),0xffffff,0,.65,0,2).add(box(.03,.11,.94,s*.855,.95,0),0xffffff,0,.65,0,2).add(rod([-.80,.80,s*.34],[-1.22,.88,s*.34],.022,5),0x7a5a38,2,.85);
  for(const [x,z]of[[.5,.38],[.5,-.38],[-.55,0]])k.add(at(new T.TorusGeometry(.17,.045,5,lo?10:16),x,.215,z),0x171614,8,.92).add(cyl(.125,.125,.03,10,x,.215,z,PI/2),0x9a3a22,1,.6,.4).add(box(.05,.26,.10,x,.36,z),0x3a3632,1,.7,.4);
  k.add(blob(1,.12,.90,0,.64,.10,.42,0,10,5),0xb8c8c8,0,.15);const n=lo?34:78;for(let i=0;i<n;i++){const u=Math.sqrt((i+.5)/n),f=i*2.39996,c=pick([0xd86a1c,0xe08a28,0xc85018,0xa8a030,0xd8a038]);k.add(blob(.043,.12+Math.cos(f)*u*.60,.955+.20*Math.sqrt(Math.max(0,1-u*u)),Math.sin(f)*u*.38,1.45,1,1,R(0,6),lo?5:7,4),c,4,.5)}
  k.add(cyl(.095,.105,.24,9,-.66,1.05,-.2),0x3a7ab0,0,.35).add(cyl(.06,.05,.13,8,-.66,1.0,.15),0xd8d4c8,0,.4);for(let i=0;i<4;i++)k.add(cyl(.085,.07,.008,9,-.64,.945+i*.012,.33),0xe8e4d8,0,.4);k.add(rod([.12,.92,-.03],[.12,1.33,-.03],.007,3),0x8a6a3c,2,.9);O.fig=k.done()}
 // ---- flat loaves on palm-rib trays, a carrying crate of them beside
 {const k=kit(),loaf=(x,y,z,ry,rx=0,rz=0)=>k.add(at(new T.SphereGeometry(.112,lo?6:9,lo?3:4),x,y,z,rx,ry,rz,1,.27,1),pick([0xd9a869,0xc99250,0xe0b880,0xb87f42]),4,.85);for(const s of[1,-1])for(const x of[-.8,0,.8])k.add(rod([x+s*.05,0,s*.42],[x,.76,s*.18],.02,4),0x7a5a38,2,.9);
  for(let i=0;i<7;i++)k.add(box(1.96,.016,.035,0,.785,-.42+i*.14),0xb79561,2,.88);for(let i=0;i<(lo?7:11);i++)k.add(box(.028,.016,.94,-.92+i*1.84/(lo?6:10),.768,0),0xa9854f,2,.88);
  for(let j=0;j<4;j++)for(let i=0;i<9;i++)if(R()<.95)loaf(-.84+i*.21+R(-.03,.03),.825+R(0,.012),-.32+j*.21+R(-.03,.03),R(0,6),R(-.12,.12),R(-.12,.12));for(let i=0;i<(lo?11:22);i++)loaf(-.70+R(0,1.1),.87+R(0,.05),R(-.27,.27),R(0,6),R(-.25,.25),R(-.25,.25));
  crate(k,.62,.005,.05,.62,.5,.52,.1);for(let i=0;i<(lo?5:9);i++)loaf(.62+R(-.2,.2),.50+R(0,.06),.05+R(-.14,.14),R(0,6),R(-.3,.3),0);bulb(k,-.9,-.40,1.75);O.bread=k.done()}
 // ---- scarves on a tall frame, folded ones on a box in front
 {const k=kit();for(const s of[1,-1])k.add(rod([s*.98,0,-.34],[s*.98,2.02,-.12],.015,5),0x9a9a96,1,.4,.7).add(rod([s*.98,0,.10],[s*.98,2.02,-.12],.015,5),0x9a9a96,1,.4,.7);for(const y of[2.02,1.12])k.add(rod([-1.02,y,y>2?-.12:-.17],[1.02,y,y>2?-.12:-.17],.013,5),0x9a9a96,1,.4,.7);
  for(const [y,L,n,z]of[[2.02,1.0,lo?7:10,-.10],[1.12,.86,lo?6:9,-.15]])for(let i=0;i<n;i++){const w=1.94/n*1.06,g=new T.PlaneGeometry(w,L*R(.86,1.04),4,4),p=g.attributes.position,c=pick(DYE),a=R(0,6);for(let q=0;q<p.count;q++){const X=p.getX(q),Y=p.getY(q);p.setXYZ(q,X*(1-.10*Math.sin((Y/L+.5)*3)),Y,Math.sin(X*48+a)*.022*(1.1-Y/L)+(i%2)*.022)}g.computeVertexNormals();k.add(at(g,-.97+(i+.5)*1.94/n,y-L/2+.01,z),c,12,.9);const s=box(w*.92,.05,.004,0,-L*.36,.03);k.add(at(s,-.97+(i+.5)*1.94/n,y-L/2,z),pick(DYE),12,.9)}
  k.add(box(1.3,.44,.44,.1,.22,.22),0xffffff,10,.95,0,1);for(let i=0;i<6;i++)for(let q=0;q<(lo?2:4);q++)k.add(box(.19,.028,.34,-.42+i*.21,.455+q*.028+.014,.22,0,R(-.06,.06)),pick(DYE),12,.9);bulb(k,.98,.06,2.16);O.scarf=k.done()}
 // ---- keepsakes: little pyramids, cats, painted sheets, strings of beads
 {const k=kit();cloth(k,1.92,1.18,0xffffff,10,1);const ST=[0xc9a466,0x2a2826,0xd8cdb0,0x8a6a42,0x3f6a62];for(let i=0;i<9;i++){const s=[.05,.075,.10][i%3];k.add(at(new T.ConeGeometry(s*1.35,s*1.6,4),-.82+(i%5)*.19,.02+s*.8,.42-(i/5|0)*.21,0,PI/4),pick(ST),3,.7)}
  for(let i=0;i<9;i++){const f=k.n,c=pick(ST);k.add(lathe([[0,0],[.042,0],[.046,.03],[.028,.10],[.018,.135],[0,.14]],7),c,0,.35).add(ball(.026,7,5,0,.158,.008),c,0,.35);for(const s of[1,-1])k.add(at(new T.ConeGeometry(.010,.028,4),s*.014,.188,0),c,0,.35);k.move(f,.16+(i%5)*.17,.02,.40-(i/5|0)*.17,0,R(-.3,.3),0)}
  for(let i=0;i<4;i++)k.add(box(.26,.004,.36,-.74+i*.30,.035+i*.002,-.28,0,R(-.08,.08)),0xc8a868,10,.95).add(box(.19,.004,.28,-.74+i*.30,.039+i*.002,-.28,0,0),pick([0x8a3a22,0x2a4a7a,0x9a7a22]),12,.8);for(let i=0;i<6;i++)k.add(at(new T.TorusGeometry(.055,.008,3,10),.42+i*.09,.032,-.10+R(-.02,.02),PI/2,0,0,1,1.35,1),pick([0x2a8a9a,0xb02a22,0xd8b04a,0x1a3a7a]),12,.3);
  for(let i=0;i<3;i++)k.add(lathe([[0,0],[.05,0],[.06,.05],[.03,.15],[.045,.19],[.03,.18],[0,.02]],8).translate(.50+i*.17,.02,-.36),pick([0xb08a3a,0x9a5a2a,0x3f6a62]),1,.35,.6);carton(k,-.62,0,-.5,.36,.2,.24,.3);seat(k,.35,-.92,0x7a5a38);O.souv=k.done()}
 // a small card with a price
 {const g=new T.PlaneGeometry(1,1);g.deleteAttribute('uv');O.tag=g}
 return O}
// ---- price cards: invented words and numbers, written by hand on card
export function tagMaterial({T,U,shade},IN,VI,WP){
 const TXT=['٢٥ ج','٣ بـ ١٠٠','أي قطعة ٥٠','٤٠ ج','بلدي ١٥','عرض ٣٥','٦٠ ج','القطعة ٢٠','طازة ٣٠','٢ بـ ٧٥','١٥ ج','وصل حديثا','الكيلو ٢٠','٨٠ ج','آخر سعر ٤٥','٥ بـ ٥٠'],BG=['#efe6cf','#f2d33c','#e9e2d2','#f0679c','#c79a62','#efe6cf','#f29a38','#d9c39a'];
 const c=document.createElement('canvas');c.width=512;c.height=256;const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;t.flipY=false;
 const draw=()=>{const g=c.getContext('2d');g.textAlign='center';g.textBaseline='middle';g.direction='rtl';TXT.forEach((s,i)=>{const x=(i%4)*128,y=(i>>2)*64;g.fillStyle=BG[(i*5+(i>>2))%8];g.fillRect(x,y,128,64);g.save();g.translate(x+64,y+34);g.rotate(Math.sin(i*7.3)*.05);let f=42;do g.font=`700 ${f}px "Aref Ruqaa","Reem Kufi","Noto Naskh Arabic",sans-serif`;while(g.measureText(s).width>112&&(f-=2)>14);g.fillStyle=['#15120f','#a01818','#123a7a'][i%3];g.fillText(s,0,0);g.restore()});t.needsUpdate=true};
 draw();document.fonts?.ready?.then(draw);U.uTag={value:t};
 return shade(new T.MeshStandardMaterial({side:T.DoubleSide,roughness:.9}),IN,'vO=position;vM=iM;float fd=1.-smoothstep(iM.z*.72,iM.z,distance(instanceMatrix[3].xz,uDet.xy));transformed*=fd;'+WP,'uniform sampler2D uTag;\n'+VI,'{vec2 u=vO.xy+.5;if(!gl_FrontFacing)u.x=1.-u.x;float cl=floor(vM.y);vec3 c=texture2D(uTag,(vec2(mod(cl,4.),floor(cl*.25))+vec2(u.x*.97+.015,1.-(u.y*.95+.025)))*.25).rgb;if(!gl_FrontFacing)c=vec3(.42,.33,.22);diffuseColor.rgb=c*(.72+.2*ns(vO.xy*9.+vM.x*40.));gR=.9;}')}
// ---- where they stand
const geo=(a,o)=>[(o-31.241)*96410,(a-30.049)*110850],fr=x=>x-Math.floor(x),H=(a,b,c)=>fr(Math.sin(a*12.9898+b*78.233+c*37.719)*43758.5453);
// latitude, longitude, metres, how busy with sellers (1 is an ordinary downtown square), what they sell
const HOT=[[30.0520,31.2480,270,2.5,'market'],[30.0508,31.2462,110,2.4,'books'],[30.0535,31.2420,130,1.7,'food'],[30.0476,31.2622,130,1.7,'gifts'],[30.0545,31.2610,220,1.5,'market'],[30.0317,31.2425,150,1.6,'market'],[30.0620,31.2465,230,1.8,'market'],[30.0588,31.2280,140,1.3,'market'],
 // metro stations
 ...[[30.0523,31.2468],[30.0453,31.2441],[30.0536,31.2388],[30.0610,31.2460],[30.0384,31.2122],[30.0358,31.2002],[30.0260,31.2011],[30.0174,31.2039],[30.0107,31.2070],[30.0370,31.2383],[30.0293,31.2354],[30.0541,31.2559],[30.0617,31.2669],[30.0567,31.2420],[30.0666,31.2130],[30.0177,31.2311],[30.0061,31.2296]].map(q=>[...q,85,1.7,'market'])].map(q=>[...geo(q[0],q[1]),...q.slice(2)]);
// swept and guarded places: share of the usual number of sellers
const CALM=[[30.0444,31.2357,360,.16],[30.0444,31.2357,95,0],[29.9948,31.1200,560,0],[29.9925,31.1240,430,0],[30.0467,31.2336,140,.1],[30.0293,31.2595,340,.12],[30.0288,31.2495,120,0],[30.0446,31.2255,130,.3],[29.9765,31.1325,1100,.22],[29.9680,31.1290,1100,.05],[30.0475,31.2336,150,.2]].map(q=>[...geo(q[0],q[1]),q[2],q[3]]);
// monuments and gates that keep their own space: latitude, longitude, metres
const KEEP=[[30.04782,31.23853,17],[30.0444,31.2357,40],[30.0438,31.2292,16],[30.0432,31.2330,16],[30.0514,31.2466,12],[30.0496,31.2414,12],[29.97526,31.13758,60]].map(q=>[...geo(q[0],q[1]),q[2]]);
const MIX={market:['shoes','rolls','rail','shoes','stand','toys','scarf','rolls','shoes','veg'],books:['books','books','books','stand','books','tea'],food:['veg','bread','corn','veg','fig','tea','cart','bread'],gifts:['scarf','rolls','toys','bread','stand','souv','balloon','tea'],river:['corn','balloon','tea','fig','stand','toys','corn','ful'],street:['shoes','stand','books','bread','toys','rail','veg','fig','tea','rolls','scarf','cart','corn','balloon'],tour:['souv','souv','scarf','tea','souv','balloon']};
const CLOTHS=[[.36,.05,.05],[.05,.14,.36],[.42,.40,.35],[.07,.22,.12],[.40,.30,.12],[.16,.10,.20],[.10,.30,.34]],PAINTS=[[.05,.26,.12],[.42,.05,.04],[.05,.15,.34],[.52,.36,.06],[.44,.42,.36],[.05,.30,.34]],VEG=[[.20,.34,.05],[.40,.16,.03],[.34,.05,.16],[.44,.36,.16],[.16,.05,.12],[.50,.30,.04]],BAGS=[[.55,.54,.50],[.05,.13,.32],[.02,.02,.022]],ONE=[1,1,1];
const at3=(a,h)=>a[Math.min(a.length-1,h*a.length|0)];
export function initVendors(w,X,{it,quarter,quiet,home,hit,pools}){
 const {gy,inBuilding,phone,L}=w,{nearEdges,project,E,at}=X,G=initOpenGround(w,X),TS=G.TS,CH=new Map();
 const busy=(x,y)=>{const z=quarter(x,y);let v=[.85,.35,1.25,.5,1,.5][z],th=z===5?'tour':H(Math.floor(x/64),Math.floor(y/64),5)<.3?'food':'street';for(const q of HOT){const d=Math.hypot(x-q[0],y-q[1])/q[2];if(d<1&&q[3]*(1-d*d*.6)>v){v=q[3]*(1-d*d*.6);th=q[4]}}
  for(const q of CALM){const d=Math.hypot(x-q[0],y-q[1])/q[2];if(d<1.2)v*=q[3]+(1-q[3])*Math.max(0,(d-.9)/.3)}return[v,th]};
 // every corner and edge of a rectangle on free ground; low goods also want it level
 const fits=(x,y,ux,uy,hl,hw,flat)=>{let lo=1e9,hi=-1e9;const n=Math.ceil(hl/.6),m=Math.ceil(hw/.6);for(let i=-n;i<=n;i++)for(let j=-m;j<=m;j++){const a=hl*i/n,b=hw*j/m,X=x+ux*a+uy*b,Y=y+uy*a-ux*b;if(G.clear(X,Y)<.35||G.flag(X,Y)&1)return false;if(i%n===0&&j%m===0){if(inBuilding(X,Y)>=0)return false;const z=gy(X,Y);lo=Math.min(lo,z);hi=Math.max(hi,z)}}return hi-lo<(flat?.07:.16)&&!quiet(x,y,7)&&!home(x,y,8.5)&&!KEEP.some(q=>Math.hypot(q[0]-x,q[1]-y)<q[2])};
 // the visible ground lies a little above gy where the land is not flat
 const lift=z=>z>.05?.11:0;
 const make=(k,x,y,fx,fy,id)=>{const K=KIND[k],r=c=>H(id*.731+7,c,k.length),z=gy(x,y),a=Math.atan2(fx,-fy)+(r(1)-.5)*.10,ux=Math.cos(a),uy=Math.sin(a),pt=(l,f)=>[x+ux*l+uy*f,y+uy*l-ux*f],V=[];
  const col=k==='veg'?VEG:k==='fig'||k==='tea'||k==='stand'||k==='balloon'?PAINTS:CLOTHS,o=it(k,x,y,z+lift(z),a,1,at3(col,r(2)),k==='shoes'?at3(BAGS,r(3)):at3(k==='veg'?VEG:PAINTS,r(3)),at3(BAGS,r(4)),r(5),.3,.22,K[0],K[1],ux,uy);V.push(o);
  o.shop=[K,pt,a,k];
  if(!phone||r(6)<.6)K[4].forEach(([cx,cy,cz,ry,rx],i)=>{const [X,Y]=pt(cx,cz),t=it('tag',X,Y,0,0,1,ONE,ONE,ONE,r(20+i),r(30+i)*16|0,0),b=a+ry,W=.21,Q=.13,c=Math.cos(b),s=Math.sin(b),cr=Math.cos(rx),sr=Math.sin(rx);t.M=[c*W,0,-s*W,0,s*sr*Q,cr*Q,c*sr*Q,0,s*cr,-sr,c*cr,0,X,z+lift(z)+cy,-Y,1];t.of=o;V.push(t)});
  if((k==='fig'||k==='veg'||k==='bread'||k==='corn'||k==='rolls'||k==='shoes')&&r(7)<(k==='fig'?.85:.38)){const [X,Y]=pt((r(8)<.5?1:-1)*(K[0]-.1),-K[1]-.12);if(G.clear(X,Y)>.5){const u=it('umb',X,Y,gy(X,Y)+lift(z),r(9)*6,1,at3(CLOTHS,r(10)),ONE,ONE,r(11),.5,.5,.16,.16);u.of=o;V.push(u)}}
  return V};
 const cartOf=(k,x,y,fx,fy,id)=>{const r=c=>H(id*.731+3,c,2),z=gy(x,y),a=Math.atan2(fx,-fy)+(r(1)-.5)*.08,ux=Math.cos(a),uy=Math.sin(a),V=[];
  if(k==='cart'){const o=it('cart',x,y,z+lift(z),a,1,at3(VEG,r(2)),at3(PAINTS,r(3)),at3(VEG,r(4)),r(5),.4,.4,1.22,.70,ux,uy);V.push(o);const X=x-uy*.35+ux*1.25,Y=y+ux*.35+uy*1.25;if(r(6)<.7&&G.clear(X,Y)>.6){const u=it('umb',X,Y,gy(X,Y)+lift(z),r(7)*6,1,at3(CLOTHS,r(8)),ONE,ONE,r(9),.5,.5,.16,.16);u.of=o;V.push(u)}}
  else{const o=it('ful',x,y,z,a,1,ONE,ONE,ONE,r(5),0,0,.98,.62,ux,uy);o.ty=[0,4,3,1][r(2)*4|0];o.led=r(3);V.push(o)}return V};
 const HL=k=>k==='cart'?1.3:k==='ful'?1.05:KIND[k][0],HW=k=>k==='cart'?.75:k==='ful'?.66:KIND[k][1];
 // ---- one tile: a few clusters, each a row, two facing rows or a single seller, set out along the nearest edge
 const tile=(i,j)=>{const key=(i+4000)*8192+j+4000,c0=CH.get(key);if(c0&&c0.nb===w.BL.length)return c0;if(CH.size>900)CH.clear();const out=[];out.nb=w.BL.length;CH.set(key,out);
  const cx=(i+.5)*TS,cy=(j+.5)*TS,[B]=busy(cx,cy);if(B<.03)return out;const t=G.tile(i,j);if(t.n<10)return out;
  const h=c=>H(i*1.31+.5,j*1.77+.25,c),cand=[];for(let r=0;r<TS;r++)for(let c=0;c<TS;c++){const q=r*TS+c;if(t.C[q]>1.0&&!(t.F[q]&1))cand.push(q)}if(!cand.length)return out;
  // a big yard gets more than its share of nothing: about one cluster to 300 square metres of downtown
  const m=Math.min(5,Math.floor(cand.length/310*B+h(1)*.95)),done=[];let id=(i*7919+j*104729)%1e6;
  for(let q=0,tr=0;q<m&&tr<m*5;tr++){const e=cand[h(10+tr)*cand.length|0],x=t.x+(e%TS)+.5,y=t.y+Math.floor(e/TS)+.5,c=t.C[e];if(done.some(p=>Math.hypot(p[0]-x,p[1]-y)<8.5))continue;
   // public ground only: a street close by, and no wall between
   let k0=-1,bd=30;for(const k of nearEdges(x,y,34,f=>!f.br&&f.c<3)){const d=project(E[k],x,y).d;if(d<bd){bd=d;k0=k}}if(k0<0)continue;const s=project(E[k0],x,y).s,p0=at(E[k0],s),dx=p0[0]-x,dy=p0[1]-y,dl=Math.hypot(dx,dy)||1;let wall=false;for(let f=.15;f<1;f+=.12)if(inBuilding(x+dx*f,y+dy*f)>=0){wall=true;break}if(wall)continue;
   // along the nearest edge of the open ground; well out in the open, along the street
   const gx=G.clear(x+1.5,y)-G.clear(x-1.5,y),gz=G.clear(x,y+1.5)-G.clear(x,y-1.5),gl=Math.hypot(gx,gz);let ux=p0[3],uy=p0[4];if(gl>.6&&c<4.5){ux=-gz/gl;uy=gx/gl;if(h(60+tr)<.5){ux=-ux;uy=-uy}}else if(h(61+tr)<.35){const o=ux;ux=-uy;uy=o}
   let nx=uy,ny=-ux;if((nx*dx+ny*dy)<0){nx=-nx;ny=-ny}if(bd<5&&c>3&&h(62+tr)<.5){nx=-nx;ny=-ny}
   const [b2,th0]=busy(x,y),th=G.flag(x,y)&2&&b2<1.6?'river':th0,mix=MIX[th],nn=1+Math.floor(h(70+tr)*Math.min(6,1.4+b2*1.7)),two=c>4.6&&nn>1&&h(80+tr)<.45,st=out.length;
   for(const side of two?[1,-1]:[1]){const fx=nx*side,fy=ny*side,ox=x+(two?-fx*2.0:0),oy=y+(two?-fy*2.0:0);let run=0;for(let a=0;a<nn;a++){id++;const kd=th==='market'||th==='books'||h(90+a+tr*7)<.8?at3(mix,H(id,a,4)):at3(MIX.street,H(id,a,5)),hl=HL(kd),hw=HW(kd),l=(a?run+hl+.28+.5*H(id,a,6):0);run=l+hl;const o=l-(nn-1)*1.05,X=ox+ux*o+fx*(H(id,a,7)-.5)*.3,Y=oy+uy*o+fy*(H(id,a,7)-.5)*.3;
     // room for the seller behind and a customer in front as well
     if(!fits(X-fx*.12,Y-fy*.12,ux,uy,hl+.12,hw+(kd==='tea'?1.05:.62),kd!=='cart'&&kd!=='ful'))continue;out.push(...(kd==='cart'||kd==='ful'?cartOf(kd,X,Y,fx,fy,id):make(kd,X,Y,fx,fy,id)))}}
   if(out.length>st){done.push([x,y]);q++;const f=out[st];f.lamp=1;
    // what sellers leave lying about: a crate, a couple of bags
    if(H(id,1,8)<.55*Math.min(1,trashAt(x,y))){const X=x-nx*2.1+ux*(H(id,1,9)-.5)*3,Y=y-ny*2.1+uy*(H(id,1,9)-.5)*3;if(fits(X,Y,ux,uy,.72,.5,false))out.push(H(id,1,10)<.5?it('bags',X,Y,gy(X,Y),Math.atan2(nx,-ny),.8,at3(BAGS,H(id,1,11)),at3(BAGS,H(id,1,12)),ONE,H(id,1,13),.4,.6,.72,.5,ux,uy):it('crate',X,Y,gy(X,Y),Math.atan2(nx,-ny),1,at3(VEG,H(id,1,11)),at3(VEG,H(id,1,12)),at3(VEG,H(id,1,13)),H(id,1,14),.4,.4,.62,.32,ux,uy))}}}
  return out};
 // the next ring of tiles is worked out between frames, so moving on never waits for it
 let ahead=0,qx=0,qy=0,qR=0;const idle=()=>{ahead=0;const t0=performance.now(),a=[];for(let i=Math.floor((qx-qR)/TS);i<=Math.floor((qx+qR)/TS);i++)for(let j=Math.floor((qy-qR)/TS);j<=Math.floor((qy+qR)/TS);j++){const c=CH.get((i+4000)*8192+j+4000);if(!c||c.nb!==w.BL.length)a.push([Math.hypot((i+.5)*TS-qx,(j+.5)*TS-qy),i,j])}
  a.sort((p,q)=>p[0]-q[0]);for(const [,i,j]of a){if(performance.now()-t0>4){ahead=setTimeout(idle,30);return}tile(i,j)}};
 // for the crowd: where sellers and customers belong. vendor: behind the goods, standing or (seat 'ground') sitting on the ground;
 // queue: in front of them; sit: on a stool that is part of the model, h its height. goods says what is sold there
 const spots={vendor:[],queue:[],sit:[]};w.vendors={spots};
 const LIT=new Set(['tea','stand','rolls','bread','scarf']),CART=['cart-ful','cart-liver','cart-corn','cart-potato','cart-drinks'];
 // called from clutter.js's fill(), after the street's own things: put(o) says whether there was still room for it
 const fill=(x,y,R,put)=>{const S=w.stores,VR=R*(rg(phone,.50,.80)),l=[],nile=w.life?.nile;for(let i=Math.floor((x-VR)/TS);i<=Math.floor((x+VR)/TS);i++)for(let j=Math.floor((y-VR)/TS);j<=Math.floor((y+VR)/TS);j++)if(Math.hypot((i+.5)*TS-x,(j+.5)*TS-y)<VR+23)for(const o of tile(i,j))l.push(o);
  const clash=o=>{const n=Math.ceil(o.hl/.5),m=Math.ceil(o.hw/.5);for(let i=-n;i<=n;i++)for(let j=-m;j<=m;j++){const a=o.hl*i/n,b=o.hw*j/m,X=o.x+o.ux*a+o.uy*b,Y=o.y+o.uy*a-o.ux*b;if(hit(X,Y,.12,o.z+.1)||S&&!S.free(X,Y,.2)||nile&&nile.solidAt&&nile.solidAt(X,Y,.25))return true}return false};
  const okd=new Set(),sp=spots;for(const k in sp)sp[k].length=0;let nc=0;
  // nearest first. What would not fit the budget is known beforehand, and nobody is sent to sell goods that have faded away
  const par=l.filter(o=>!o.of&&(o.D=Math.hypot(o.x-x,o.y-y))<VR&&!clash(o)).sort((a,b)=>a.D-b.D),sent=new Map();
  // a phone draws the nearest fourteen, whatever they sell; the edge comes in so that none of them pops
  let cap=0;if(phone){const v=par.filter(o=>o.shop);if(v.length>14){cap=Math.max(12,v[14].D-R*.216);for(let i=par.length;i--;)if(par[i].shop&&par[i].D>=v[14].D)par.splice(i,1)}for(const k in KIND)pools[k].cap=cap}
  const edge=k=>{const p=pools[k];if(!p)return VR*.85;const D=par.filter(o=>o.k===k);let e=R*p.far*.78;if(D.length>p.n)e=Math.max(12,Math.min(e,D[p.n].D-R*.216));if(cap&&KIND[k])e=Math.min(e,cap);return e*.86};
  for(const o of par){const lim=sent.get(o.k)??sent.set(o.k,edge(o.k)).get(o.k);const m=o.k==='ful'&&S&&S.all.find(q=>q.name.includes(CART[o.ty]));if(o.k==='ful'&&(!m||m.count>=m.max)||!put(o))continue;o.near=o.D<lim;okd.add(o);if(!o.near&&!m)continue;
   if(m){S.put(m,o.x,o.y,o.z+.015,o.a,[.5,.5,.5],[[1,.55,.2],[.3,1,.5],[1,.3,.3]][o.led*3|0],[1,1,1,0],[67+o.ty,0,0,1.1]);m.visible=true;nc++;sp.vendor.push({x:o.x-o.uy*.80,y:o.y+o.ux*.80,z:o.z,a:o.a,goods:CART[o.ty]});for(const e of[-.6,.1,.7])sp.queue.push({x:o.x+o.ux*e+o.uy*1.02,y:o.y+o.uy*e-o.ux*1.02,z:o.z,a:o.a+PI,goods:'cart'})}
   else{if(o.shop){const [K,pt,a,k]=o.shop,[sx,sz,how]=K[2],p=pt(sx,sz),stool=(q,b)=>{put({k:'stool',x:q[0],y:q[1],z:gy(q[0],q[1]),hl:.17,hw:.17,ux:1,uy:0});sp.sit.push({x:q[0],y:q[1],z:gy(q[0],q[1])+.1,a:b,h:.32,inside:1,goods:k})};if(how===2)stool(p,a);else sp.vendor.push({x:p[0],y:p[1],z:gy(p[0],p[1]),a,goods:k,seat:how?'ground':undefined});for(const c of K[3]){const q=pt(c[0],c[1]);if(G.clear(q[0],q[1])>.2)sp.queue.push({x:q[0],y:q[1],z:gy(q[0],q[1]),a:a+PI,goods:k})}if(k==='tea')for(const [u,v]of[[-.85,.95],[-.35,1.25],[.95,.85]])stool(pt(u,v),a+PI*(u>0?1.25:.85))}}
   if(S&&(LIT.has(o.k)||o.lamp)&&Math.hypot(o.x-x,o.y-y)<VR*.8)S.emitters.push({x:o.x,y:o.y,z:o.z+1.8,r:1,g:.76,b:.45,s:1.25,nx:o.uy,ny:-o.ux,kind:'cart'})}
  for(const o of l)if(o.of&&okd.has(o.of)&&o.of.near)put(o);
  if(nc)for(const m of S.all)if(m.name.includes('cart-')){m.instanceMatrix.needsUpdate=true;for(const k of['iA','iB','iM','iN'])m.geometry.attributes[k].needsUpdate=true}
  qx=x;qy=y;qR=VR+R*.24;if(!ahead)ahead=setTimeout(idle,60)};
 return{fill,tile,busy,ground:G}}
