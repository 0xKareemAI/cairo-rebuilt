// Flies the bird without graphics and prints what it does.
import * as T from 'three';global.innerHeight=800;global.innerWidth=1200;global.window={};
const {initBird,plumage}=await import('../site/bird.js');
let blk=(x,y)=>-1;const S=new T.Scene,BL=[[500,'g','',0,0,1],[120,'g','',0,0,1]];
const U={uNight:{value:0},uSun:{value:new T.Vector3(.3,.9,.3)},uSunCol:{value:new T.Color(1,1,1)}};
const mk=(o={})=>initBird({BR:{deck:(x,y,z,lo)=>lo,hit:()=>null},S,U,cam:new T.PerspectiveCamera(),shade:m=>m,phone:false,gy:()=>0,inBuilding:(x,y)=>blk(x,y),onLand:()=>true,BL,baseZ:()=>0,mons:[],spires:[],pyramids:()=>[],muted:()=>true,...o});
const I=(o={})=>({turn:0,pitch:0,flap:0,tuck:0,...o});
const run=(b,s,i,each)=>{for(let k=0;k<s*60;k++){b.step(1/60,typeof i==='function'?i(k/60,b):i);b.pose(1/60);b.camera(1/60);each&&each(k/60,b);if(!isFinite(b.p.x+b.p.y+b.v.x+b.cam))0;if(Number.isNaN(b.p.y))throw Error('NaN')}};
const st=b=>`v ${b.me.v.toFixed(1)} alt ${b.p.y.toFixed(0)} vy ${b.v.y.toFixed(2)} bank ${(b.B.bank*57.3).toFixed(0)} n ${b.B.n.toFixed(2)}`;
{const b=mk();console.log('tris',b.mesh.geometry.index.count/3,'wild',b.wild.geometry.index.count/3);
 U.uNight.value=1;b.place(-3000,-3000,400,0);let y0,x0;run(b,8,I());y0=b.p.y;const z0=b.p.z,xx=b.p.x;run(b,20,I());console.log('glide',st(b),'sink',((y0-b.p.y)/20).toFixed(2),'ground ratio',(Math.hypot(b.p.z-z0,b.p.x-xx)/(y0-b.p.y)).toFixed(1));}
{const b=mk();b.place(-3000,-3000,100,0);const y=[];run(b,12,I(),(t)=>{});for(let i=0;i<8;i++){run(b,1,I());y.push(b.me.v.toFixed(1)+'/'+b.v.y.toFixed(1))}console.log('steady speeds',y.join(' '))}
{const b=mk();b.place(-3000,-3000,100,0);run(b,3,I());const y=b.p.y;run(b,10,I({flap:1}));console.log('flap level stick',st(b),'climb',((b.p.y-y)/10).toFixed(2));run(b,10,I({flap:1,pitch:.5}));console.log('flap+pull',st(b))}
{const b=mk();b.place(-3000,-3000,300,0);run(b,3,I());let a0=b.me.a,tot=0,la=a0;const y=b.p.y;run(b,10,I({turn:1}),()=>{tot+=Math.atan2(Math.sin(b.me.a-la),Math.cos(b.me.a-la));la=b.me.a});console.log('turn right 10s: deg',(tot*57.3).toFixed(0),st(b),'lost',(y-b.p.y).toFixed(0),'radius',(b.me.v*10/Math.abs(tot)).toFixed(1))}
{const b=mk();b.place(-3000,-3000,600,0);run(b,3,I());const y=b.p.y;let mx=0;run(b,8,I({tuck:1,pitch:-.7}),()=>{mx=Math.max(mx,b.me.v)});console.log('stoop 8s',st(b),'max km/h',(mx*3.6).toFixed(0),'fell',(y-b.p.y).toFixed(0));const yb=b.p.y;let lo=1e9,nm=0;run(b,6,I({pitch:1}),()=>{lo=Math.min(lo,b.p.y);nm=Math.max(nm,b.B.n)});console.log(' pull out: lowest',(yb-lo).toFixed(0),'below, n',nm.toFixed(1),st(b),'regained',(b.p.y-lo).toFixed(0))
 b.place(-3000,-3000,600,0);run(b,7,I({tuck:1,pitch:-.7}));run(b,8,I());console.log(' hands off after stoop',st(b))}
{const b=mk();b.place(-3000,-3000,200,0);run(b,10,I({pitch:1}));console.log('full pull 10s',st(b))}
{U.uNight.value=0;const b=mk();let c=null;for(let i=-8;i<8&&!c;i++)c=b.column(i,3);b.place(c.x-20,c.y,70,0);for(let k=0;k<4;k++){run(b,30,()=>{const h=b.p.y*.16,dx=c.x-b.p.x,dz=-c.y+h-b.p.z,d=Math.hypot(dx,dz),e=Math.atan2(Math.sin(Math.atan2(dx,dz)-b.me.a),Math.cos(Math.atan2(dx,dz)-b.me.a));return I({turn:d>c.r*.55?Math.max(-1,Math.min(1,-e*1.2)):.5})});console.log('circling warm air',st(b),'core',c.w.toFixed(1),'r',c.r.toFixed(0),'lift now',b.B.lift.toFixed(1))}}
{U.uNight.value=1;const b=mk();b.place(-3000,-3000,25,0);let t0;run(b,30,(t,b)=>I({pitch:b.p.y<4?.6:-.05}),(t)=>{if(b.B.perch&&!t0)t0=t});console.log('landing: perched',b.B.perch,'after',t0,'y',b.p.y.toFixed(2));run(b,2,I());run(b,.2,I({flap:1}));run(b,3,I({flap:1}));console.log(' take-off',st(b),'perch',b.B.perch)}
{const b=mk();b.place(0,-100,30,Math.PI);blk=(x,y)=>Math.abs(x)<30&&y>-40&&y<20?0:-1;let hits=0,ins=0;run(b,14,I(),()=>{if(b.B.hit>.49)hits++;if(blk(b.p.x,-b.p.z)>=0&&b.p.y<49.5)ins++});console.log('wall head-on: hits',hits,'frames inside',ins,st(b));
 b.place(0,-100,50.6,Math.PI);ins=0;run(b,8,I(),()=>{if(blk(b.p.x,-b.p.z)>=0&&b.p.y<49.9)ins++});console.log('roof edge: inside',ins,'perch',b.B.perch,st(b));
 blk=()=>-1;b.sit(0,-500,0);run(b,3,I());console.log('sit',b.B.perch,b.p.y.toFixed(2))
 const t=performance.now();b.place(-3000,-3000,400,0);run(b,30,I({turn:.3}));console.log('ms a frame, all of it',((performance.now()-t)/1800).toFixed(3))}
