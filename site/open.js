// Two things several modules ask about a place: how much rubbish lies there, and how much open ground there is.
const geo=(a,o)=>[(o-31.241)*96410,(a-30.049)*110850];
// ---- rubbish: skips, bags and bins (clutter.js) and litter (wear.js) both multiply their odds by trashAt(x, y).
// 1 is the amount of the first version. The city as a whole has a little more, the places below far less, with soft edges:
// latitude, longitude, metres, share
export const TRASH=1.07;
const SWEPT=[[29.9765,31.1325,1000,.3],[29.9753,31.1400,560,.3],[29.9850,31.1330,470,.3],[29.9680,31.1290,1000,.3],[30.0442,31.2360,350,.5],[29.9948,31.1200,520,.4],[29.9925,31.1240,430,.4]].map(([a,o,r,v])=>[...geo(a,o),r,v]);
export const trashAt=(x,y)=>{let v=TRASH;for(const q of SWEPT){const d=Math.hypot(x-q[0],y-q[1])/q[2];if(d>=1.25)continue;let t=Math.min(1,(1.25-d)/.35);t*=t*(3-2*t);v=Math.min(v,TRASH+(q[3]-TRASH)*t)}return v};
// ---- open ground: one-metre cells in 32 m tiles, drawn the first time someone asks and kept. Walls, carriageways with the strip
// people walk along, water, bridge ramps, railways, fields and trunks close a cell; clear(x, y) answers how many metres of
// free ground lie round a point (0 to 8). flag: 1 lawn, 2 paved promenade.
export function initOpenGround(w,{E,nearEdges}){
 const {gy,BL,grid,gk,GRID,L}=w,TS=32,MG=8,N=TS+MG*2,lay=[],land=[],trees=new Map(),tiles=new Map(),tk=(i,j)=>(i+4000)*8192+j+4000;
 const WALL=1,SHUT=2,LAWN=4,PROM=8;
 const poly=(l,bit)=>{if(!l||!l[0]||!l[0].length)return;const [p,ix]=l,n=ix.length/3,b=new Float32Array(n*4);for(let i=0;i<n;i++){const a=ix[i*3]*2,c=ix[i*3+1]*2,d=ix[i*3+2]*2;b[i*4]=Math.min(p[a],p[c],p[d])/10;b[i*4+1]=Math.min(p[a+1],p[c+1],p[d+1])/10;b[i*4+2]=Math.max(p[a],p[c],p[d])/10;b[i*4+3]=Math.max(p[a+1],p[c+1],p[d+1])/10}lay.push({p,ix,b,n,bit})};
 const add=g=>{for(const [k,b]of[['nile',SHUT],['pond',SHUT],['rail',SHUT],['field',SHUT],['green',LAWN],['prom',PROM]])poly(g[k],b);if(g.bank)land.push(...g.bank[0]);
  const t=g.trees0&&g.trees0[0];if(t)for(let i=0;i<t.length;i+=3){const k=tk(Math.floor(t[i]/10/TS),Math.floor(t[i+1]/10/TS));let a=trees.get(k);if(!a)trees.set(k,a=[]);a.push(t[i]/10,t[i+1]/10)}tiles.clear()};add(L);
 // distance in cells to the nearest cell with this bit, by two sweeps
 const dist=(b,bit)=>{const d=new Float32Array(N*N);for(let i=0;i<N*N;i++)d[i]=b[i]&bit?0:99;const f=(i,j,v)=>{if(d[j]+v<d[i])d[i]=d[j]+v};
  for(let r=0;r<N;r++)for(let c=0;c<N;c++){const i=r*N+c;if(c)f(i,i-1,1);if(r){f(i,i-N,1);if(c)f(i,i-N-1,1.414);if(c<N-1)f(i,i-N+1,1.414)}}
  for(let r=N;r--;)for(let c=N;c--;){const i=r*N+c;if(c<N-1)f(i,i+1,1);if(r<N-1){f(i,i+N,1);if(c<N-1)f(i,i+N+1,1.414);if(c)f(i,i+N-1,1.414)}}return d};
 const cl=v=>v<0?0:v>N?N:v,build=(ti,tj)=>{const x0=ti*TS-MG,y0=tj*TS-MG,x1=x0+N,y1=y0+N,b=new Uint8Array(N*N),xs=[],seen=new Set();
  // fills between the crossings of one row, for rings in tenths of a metre
  const cross=(g,Y)=>{for(let i=0,j=g.length-2;i<g.length;j=i,i+=2)if((g[i+1]>Y)!==(g[j+1]>Y))xs.push((g[j]-g[i])*(Y-g[i+1])/(g[j+1]-g[i+1])+g[i])};
  for(let i=Math.floor(x0/GRID);i<=Math.floor(x1/GRID);i++)for(let j=Math.floor(y0/GRID);j<=Math.floor(y1/GRID);j++)for(const q of grid.get(gk(i+2000,j+2000))||[])seen.add(q);
  for(const q of seen)for(let r=0;r<N;r++){xs.length=0;for(const g of BL[q][4])cross(g,(y0+r+.5)*10);xs.sort((a,c)=>a-c);for(let i=0;i+1<xs.length;i+=2)for(let c=cl(Math.floor(xs[i]/10-x0)),e=cl(Math.ceil(xs[i+1]/10-x0));c<e;c++)b[r*N+c]|=WALL}
  for(let r=0;r<N;r++){const row=new Uint8Array(N);for(const g of land){xs.length=0;cross(g,(y0+r+.5)*10);xs.sort((a,c)=>a-c);for(let i=0;i+1<xs.length;i+=2)for(let c=cl(Math.ceil(xs[i]/10-x0)),e=cl(Math.floor(xs[i+1]/10-x0));c<e;c++)row[c]^=1}for(let c=0;c<N;c++)if(!row[c])b[r*N+c]|=SHUT}
  for(const l of lay)for(let i=0;i<l.n;i++){const o=i*4,B=l.b;if(B[o]>x1||B[o+2]<x0||B[o+1]>y1||B[o+3]<y0)continue;const g=[];for(let k=0;k<3;k++){const v=l.ix[i*3+k]*2;g.push(l.p[v],l.p[v+1])}
   for(let r=cl(Math.floor(B[o+1]-y0)),r1=cl(Math.ceil(B[o+3]-y0));r<r1;r++){xs.length=0;cross(g,(y0+r+.5)*10);if(xs.length>1)for(let c=cl(Math.round(Math.min(xs[0],xs[1])/10-x0)),e=cl(Math.round(Math.max(xs[0],xs[1])/10-x0));c<e;c++)b[r*N+c]|=l.bit}}
  for(const k of nearEdges(x0+N/2,y0+N/2,N*.75+14,()=>true)){const e=E[k],m=e.br?e.w/2+3:e.c>0?e.w/2+1.9:Math.min(e.w/2,1.5);
   for(let i=1;i<e.p.length;i++){const A=e.p[i-1],B=e.p[i],dx=B[0]-A[0],dy=B[1]-A[1],q=dx*dx+dy*dy||1;for(let r=cl(Math.floor(Math.min(A[1],B[1])-m-y0)),r1=cl(Math.ceil(Math.max(A[1],B[1])+m-y0));r<r1;r++)for(let c=cl(Math.floor(Math.min(A[0],B[0])-m-x0)),c1=cl(Math.ceil(Math.max(A[0],B[0])+m-x0));c<c1;c++){
    if(b[r*N+c]&SHUT)continue;const X=x0+c+.5-A[0],Y=y0+r+.5-A[1],s=Math.max(0,Math.min(1,(X*dx+Y*dy)/q));if(Math.hypot(X-dx*s,Y-dy*s)<m&&(!e.br||w.bridges&&w.bridges.hit(X+A[0],Y+A[1],gy(X+A[0],Y+A[1])+.1,.6)))b[r*N+c]|=SHUT}}}
  for(let i=ti-1;i<=ti+1;i++)for(let j=tj-1;j<=tj+1;j++){const t=trees.get(tk(i,j));if(t)for(let k=0;k<t.length;k+=2){const c=Math.floor(t[k]-x0),r=Math.floor(t[k+1]-y0);if(c>=0&&r>=0&&c<N&&r<N)b[r*N+c]|=SHUT}}
  const dW=dist(b,WALL),dS=dist(b,SHUT),C=new Float32Array(TS*TS),F=new Uint8Array(TS*TS);let n=0;
  // along a wall stay the doors, the shop fronts and whoever walks past them
  for(let r=0;r<TS;r++)for(let c=0;c<TS;c++){const i=(r+MG)*N+c+MG,v=Math.max(0,Math.min(8,dW[i]-2.1,dS[i]-.5));C[r*TS+c]=v;F[r*TS+c]=(b[i]&LAWN?1:0)|(b[i]&PROM?2:0);if(v>1.2&&!(b[i]&LAWN))n++}
  return{x:ti*TS,y:tj*TS,C,F,n,nb:BL.length}};
 const tile=(i,j)=>{const k=tk(i,j);let t=tiles.get(k);if(!t||t.nb!==BL.length){if(tiles.size>900)tiles.clear();tiles.set(k,t=build(i,j))}return t};
 const cell=(x,y)=>{const i=Math.floor(x/TS),j=Math.floor(y/TS);return[tile(i,j),Math.floor(y-j*TS)*TS+Math.floor(x-i*TS)]};
 return w.openGround={TS,tile,add,clear:(x,y)=>{const [t,c]=cell(x,y);return t.C[c]},flag:(x,y)=>{const [t,c]=cell(x,y);return t.F[c]},has:(i,j)=>{const t=tiles.get(tk(i,j));return!!t&&t.nb===BL.length}}}
