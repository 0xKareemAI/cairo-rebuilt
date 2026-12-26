// Where tuk-tuks run, and how motorcycles pick their way through the traffic. Metres; x east, y north.
// ---- tuk-tuks: 0 none (Downtown core, Zamalek, Garden City), 1 thin, 2 common, 3 everywhere (informal quarters)
const HOT=[[-3278,3215,1500],[-5110,-1663,1300],[-6074,-4545,1050],[-7327,-5099,1000],[-3470,-4766,1100],[-9255,-7649,1050],[3471,-1441,1000],[1832,-887,560],[193,-7316,1100],[2796,-6540,1300],[-675,-4545,520],[2121,3990,900]];
export const tukZone=(x,y)=>{for(const [a,b,r] of HOT)if((x-a)**2+(y-b)**2<r*r)return 3;
 if((x+20)**2+(y-250)**2<900*900||(x+900)**2+(y+600)**2<430*430||(x+867)**2+(y+1333)**2<380*380)return 0;
 if(x>-2500&&x<-1180&&y>-1200&&y<1750)return 0;            // the islands
 if(x>-4200&&x<=-2500&&y>-800&&y<1900)return 1;           // Dokki and Mohandessin
 return 2};
// share of the traffic, by zone and class of street (1 side street, 2 main road)
export const tuks=(z,c)=>c===1?[0,.24,.34,.42][z]:c===2?[0,.05,.09,.13][z]:0;
// a bridge lane is only as wide as the deck that is really there. A is the list in solid.js: x, y, direction, length, height, slope, underside, its slope, left and right half widths with their slopes
export const deckFit=(e,A)=>{if(e.df)return true;if(!A.length)return true;e.df=1;let h=1e9;for(const f of[.15,.5,.85]){const L=e.len*f;let i=1;while(i<e.cum.length-1&&e.cum[i]<L)i++;const a=e.p[i-1],b=e.p[i],l=e.cum[i]-e.cum[i-1]||1,u=(L-e.cum[i-1])/l,ux=(b[0]-a[0])/l,uy=(b[1]-a[1])/l,x=a[0]+ux*u*l,y=a[1]+uy*u*l,z=a[2]+(b[2]-a[2])*u;let m=0;
  for(const g of A){const dx=x-g[0],dy=y-g[1],t=dx*g[2]+dy*g[3];if(t<-.6||t>g[4]+.6||Math.abs(g[5]+t*g[6]-z)>1.2||Math.abs(ux*g[2]+uy*g[3])<.9)continue;const c=dy*g[2]-dx*g[3],r=Math.min(g[9]+t*g[10]-c,g[11]+t*g[12]+c,g[13]?g[13]-Math.abs(c):99);if(r>m)m=r}if(m>0)h=Math.min(h,m)}
 if(h<1e8)e.w=Math.min(e.w,2*h-.2);return true};
// ---- motorcycles: free room across the street for a bike, in its own direction of travel (left is +).
// [a, b] is the strip the cars use, where nothing ever stands; [c, d] reaches to the kerb and has to be looked at first
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
const span=(e,k,d,flow,parks,side)=>{const c=d>0?'sp':'sn';if(e[c])return e[c];const w=e.w,one=flow(e,k);let a,b,l,r;
 if(parks(e)){const m=-side(k)*.99*d-(one?0:Math.min(1.5,w/4-.5));a=m-.5;b=m+.5;l=side(k)*d>0?w/2-2.55:w/2-.75;r=side(k)*d<0?w/2-2.55:w/2-.75}
 else{const m=one?(w>=9.5?w/4:w>7?1.6:0):0;if(one){a=-m-.5;b=m+.5}else{a=-(w>=9.5?.36*w:Math.min(w/4,1.9))-.5;b=-(w>=9.5?.14*w:Math.min(w/4,1.9))+.5}l=r=w/2-.75}
 if(!one){l=Math.min(l,w>7?-.6:-.45);b=Math.min(b,Math.max(l,a+.5))}if(e.br){const m=w/2-.85;a=Math.max(a,-m);b=Math.min(b,m);if(a>b)a=b=(a+b)/2;return e[c]=[a,b,a,b]}return e[c]=[a,b,Math.min(a,-r),Math.max(b,l)]};
export const slot=(e,k,o,base,flow,parks,side)=>{const g=span(e,k,o.d,flow,parks,side);return clamp(base+(o.sh||0),Math.min(g[2],base),Math.max(g[3],base))};
// the lane line moves when a street changes width or a bike turns into another street: keep the bike where it is and let it drift over
export const rebase=(o,q,X,Y,base)=>{o.sh=clamp((-(X-q[0])*q[4]+(Y-q[1])*q[3])*o.d-base,-5,5);o.tw=0};
const L=[];for(let i=0;i<64;i++)L.push({g:0,l:0,hw:0,side:false,v:0});
// look ahead a few times a second: stay behind what is in front, or slide into the gap beside it when there is room
export const weave=(o,e,k,dt,base,near,H2,flow,parks,side,time,foul)=>{const g=span(e,k,o.d,flow,parks,side),a=Math.min(g[0],base),b=Math.max(g[1],base),lo=Math.min(g[2],base),hi=Math.max(g[3],base),cur=clamp(base+o.sh,lo,hi);o.sh=cur-base;
 if((o.tw-=dt)<=0){o.tw=.28+(o.i%5)*.02;const sn=Math.sin(o.a),cs=-Math.cos(o.a);let n=0;
  const see=p=>{if(p===o||n>63||Math.abs((p.pz??o.pz)-o.pz)>3)return false;const ax=p.px-o.px,ay=p.py-o.py,f=ax*sn+ay*cs,l=ay*sn-ax*cs,al=Math.cos((p.a||0)-o.a),q=Math.sqrt(Math.max(0,1-al*al)),hl=p.hl*Math.abs(al)+p.hw*q;
   if(f+hl<-o.hl-.2||f>17)return false;const r=L[n++];r.g=f-hl-o.hl;r.l=l;r.hw=p.hw*Math.abs(al)+p.hl*q+o.hw;r.side=r.g<.25;r.v=p.pk?0:(p.v||0)*al;return false};
  near(H2,o.px,o.py,6,see);near(H2,o.px+sn*12,o.py+cs*12,6,p=>(p.px-o.px)*sn+(p.py-o.py)*cs>6?see(p):false);
  let best=-1e9,to=cur;for(let i=-2;i<9;i++){const c=i===-2?cur:i===-1?base:lo+(hi-lo)*i/8,D=c-cur,far=c<a-.05||c>b+.05;let d=13,no=false;if(far&&o.v>5&&i!==-2)continue;
   for(let j=0;j<n;j++){const p=L[j];if(p.side){const u=p.l,v=u-D;if(Math.abs(u)>=p.hw-.12&&(u>0?v<p.hw+.14:v>-p.hw-.14)&&Math.abs(D)>.05)no=true;continue}
    if(Math.abs(p.l-D)<p.hw+.17)d=Math.min(d,p.g+(p.v>0?p.v*1.6:p.v*3))}
   if(no)continue;let s=Math.min(13,d)-Math.abs(D)*1.3-Math.abs(c-base)*.35+(i===-2?.9:0)-(far?o.v>5?5:1.5:0);if(s<=best)continue;
   if(far){const x=o.px-cs*D,y=o.py+sn*D;for(const f of[1.2,2.6,4.2,6])if(foul(x+sn*f,y+cs*f)){s=Math.min(s,f-3-Math.abs(D));break}}if(s>best){best=s;to=c}}
  o.to=to}
 const w=o.v>4?Math.sin(time*.55+o.i*2.1)*.16:0,t=clamp(clamp(o.to??base,lo,hi)+w,Math.min(o.to??base,a),Math.max(o.to??base,b))-base,m=(o.st>.7?.35:Math.min(1.25,o.v*.22))*dt;o.sh+=clamp(t-o.sh,-m,m)};
// blocked for a moment: the rider paddles the bike round the obstacle with the feet, a few steps at a time. free(x,y,a) says whether it fits there
const TRY=[0,.6,-.6,1.2,-1.2,1.9,-1.9,2.7,-2.7];
export const paddle=(o,g,da,dt,free)=>{const h=Math.atan2(g[0]-o.px,g[1]-o.py);if(!((o.pt=(o.pt||0)-dt)>0)){o.pt=.6;o.pd=null;for(const t of TRY){const a=h+t*(o.i&1?1:-1);if(free(o.px+Math.sin(a)*.3,o.py+Math.cos(a)*.3,o.a)){o.pd=a;break}}}
 const a2=o.a+clamp(da,-.7*dt,.7*dt);if(free(o.px,o.py,a2))o.a=a2;if(o.pd==null)return null;const x=o.px+Math.sin(o.pd)*.45*dt,y=o.py+Math.cos(o.pd)*.45*dt;if(!free(x,y,o.a)){o.pt=0;return null}return[x,y]};
