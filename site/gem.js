// The Grand Egyptian Museum and the ground around it: long stone wall, folded roof, plaza with the hanging obelisk,
// palm garden, car parks and the footbridge to the pyramids. The site plan comes from build_gem.py (gem.json); every shape is made here.
// Map coordinates: x east, y north, z up, in metres. The scene has z = -y.
import {rg,ri} from './lod.js';
import * as T from 'three';
const TAU=Math.PI*2,hs=(a,b=0)=>{const x=Math.sin(a*127.1+b*311.7)*43758.5453;return x-Math.floor(x)},mix=(a,b,t)=>a+(b-a)*t;
const lin=h=>new T.Color(h).toArray();
// ---- modeller: flat faces in map coordinates, each corner with a colour, a surface kind and two numbers for the shader
class Geo{constructor(){this.p=[];this.n=[];this.c=[];this.q=[];this.i=[]}
 v(P,N,c,k,u,v,e){this.p.push(P[0],P[2],-P[1]);this.n.push(N[0]*127,N[2]*127,-N[1]*127,0);this.c.push(Math.min(255,c[0]*255),Math.min(255,c[1]*255),Math.min(255,c[2]*255),e*255);this.q.push(u,v,k);return this.p.length/3-1}
 face(P,k,c,uv,e=0){const [a,b]=P,d=P[P.length-1];let ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=d[0]-a[0],vy=d[1]-a[1],vz=d[2]-a[2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx,l=Math.hypot(x,y,z)||1;const N=[x/l,y/l,z/l],o=P.map((q,i)=>this.v(q,N,c,k,uv[i][0],uv[i][1],e));for(let i=2;i<o.length;i++)this.i.push(o[0],o[i-1],o[i]);return this}
 // a wall between two map points
 wall(a,b,z0,z1,k,c,e=0,u0=0,z2=z0,z3=z1){const l=Math.hypot(b[0]-a[0],b[1]-a[1]);return this.face([[a[0],a[1],z0],[b[0],b[1],z2],[b[0],b[1],z3],[a[0],a[1],z1]],k,c,[[u0,z0],[u0+l,z2],[u0+l,z3],[u0,z1]],e)}
 tri(a,b,c){const p=this.p,n=this.n,V=i=>[p[i*3],p[i*3+1],p[i*3+2]],A=V(a),B=V(b),C=V(c),u=B.map((v,i)=>v-A[i]),v=C.map((q,i)=>q-A[i]),d=(u[1]*v[2]-u[2]*v[1])*n[a*4]+(u[2]*v[0]-u[0]*v[2])*n[a*4+1]+(u[0]*v[1]-u[1]*v[0])*n[a*4+2];d<0?this.i.push(a,c,b):this.i.push(a,b,c)}
 // upright prism over an outline that runs counter-clockwise
 prism(r,z0,z1,k,c,kt=k,ct=c,e=0){const n=r.length/2,V=[];let u=0;for(let i=0;i<n;i++){const j=(i+1)%n,a=[r[i*2],r[i*2+1]],b=[r[j*2],r[j*2+1]];this.wall(a,b,z0,z1,k,c,e,u);u+=Math.hypot(b[0]-a[0],b[1]-a[1]);V.push(new T.Vector2(...a))}
  if(kt===null)return this;const o=V.map(q=>this.v([q.x,q.y,z1],[0,0,1],ct,kt,q.x,q.y,0));for(const f of T.ShapeUtils.triangulateShape(V,[]))this.tri(o[f[0]],o[f[1]],o[f[2]]);return this}
 // turned box: centre, half sizes along its own axes, heights
 box(x,y,a,hx,hy,z0,z1,k,c,e=0,kt=k,ct=c){const s=Math.sin(a),q=Math.cos(a),P=(u,v)=>[x+u*q-v*s,y+u*s+v*q];return this.prism([...P(-hx,-hy),...P(hx,-hy),...P(hx,hy),...P(-hx,hy)],z0,z1,k,c,kt,ct,e)}
 // a bar of square section between two points
 bar(A,B,r,k,c,e=0,r2=r){const d=[B[0]-A[0],B[1]-A[1],B[2]-A[2]],l=Math.hypot(...d)||1,f=d.map(v=>v/l),h=Math.abs(f[2])>.97?[1,0,0]:[0,0,1],s=[f[1]*h[2]-f[2]*h[1],f[2]*h[0]-f[0]*h[2],f[0]*h[1]-f[1]*h[0]],m=Math.hypot(...s);for(let i=0;i<3;i++)s[i]/=m;const t=[s[1]*f[2]-s[2]*f[1],s[2]*f[0]-s[0]*f[2],s[0]*f[1]-s[1]*f[0]],at=(P,q,u,v)=>P.map((w,i)=>w+(s[i]*u+t[i]*v)*q),K=[[-1,-1],[1,-1],[1,1],[-1,1]];
  for(let i=0;i<4;i++){const a=K[i],b=K[(i+1)%4];this.face([at(A,r,...b),at(A,r,...a),at(B,r2,...a),at(B,r2,...b)],k,c,[[0,0],[r*2,0],[r*2,l],[0,l]],e)}return this}
 geo(){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(this.p,3));g.setAttribute('normal',new T.BufferAttribute(new Int8Array(this.n),4,true));g.setAttribute('aC',new T.BufferAttribute(new Uint8Array(this.c),4,true));g.setAttribute('aQ',new T.Float32BufferAttribute(this.q,3));g.setIndex(this.i);g.computeBoundingSphere();return g}}
// ---- surfaces
const K={plain:0,stone:1,alab:2,dark:3,glass:4,roof:5,louv:6,conc:7,granite:8,obel:9,metal:10,plaster:11,fins:12,bars:13,lamp:14,cloth:15,rail:16,white:17,lime:18,hall:19,gold:20,net:21,slat:22,leaf:23,bus:24,strip:25};
const VH='attribute vec4 aC;attribute vec3 aQ;varying vec4 vC;varying vec3 vQ;varying float vG;\n',VB='vC=aC;vQ=aQ;vG=aC.a;',FH=`varying vec4 vC;varying vec3 vQ;varying float vG;vec3 gE=vec3(0.);
float ln(float x,float w,float fw){float d=min(fract(x),1.-fract(x));return (1.-smoothstep(w,w+fw,d))*min(1.,w/max(fw,1e-4)*1.5+.12);}\n`;
const FB=`int k=int(vQ.z+.5);vec2 q=vQ.xy;vec2 dq=fwidth(q);float fw=max(dq.x,dq.y),near=1.-smoothstep(.02,.35,fw),n1=ns(q*.32),n2=ns(q*2.1);vec3 c=vC.rgb;gR=.85;
if(k==1){ // pale stone in triangles: small joints, long slanting gaps, and perforated bronze triangles in rows
 vec2 p=vec2(q.x/4.9,(q.y-1.2)/4.2435);float r=floor(p.y),f=fract(p.y),s=p.x-p.y*.5,i=floor(s),t=fract(s);float fs=fw/4.2;
 bool lo=q.y<1.2+4.2435*.72;vec2 p4=p*4.;float s4=p4.x-p4.y*.5,up=step(fract(s4)+fract(p4.y),1.);float id=h21(vec2(floor(s4)*2.+up,floor(p4.y))),big=h21(vec2(floor(s*.5)*2.+7.,floor(p.y*.5)));
 c=mix(vec3(.70,.645,.555),vec3(.83,.785,.70),mix(id,.5,smoothstep(.1,.7,fw)))*(.92+.13*big)*(.90+.16*n1);c=mix(c,c*vec3(1.03,.95,.86),smoothstep(.55,.8,h21(floor(vec2(s4*.5,p4.y*.5))+3.))*.5);c*=mix(vec3(1.),tx2(q,2.,4.8),.3);
 float j=max(max(ln(p4.y,.010,fs*4.),ln(s4,.010,fs*4.)),ln(s4+p4.y,.010,fs*4.));c*=1.-.32*j*near;
 float seg=step(.36,h21(vec2(floor(s/3.+.5),floor(p.y/2.)))),dj=ln(s/3.,.007,fs/3.)*seg;float s2=s+p.y,sg2=step(.72,h21(vec2(floor(s2/4.+.5),floor(p.y/2.)+9.)));dj=max(dj,ln(s2/4.,.0055,fs/4.)*sg2);dj=max(dj,ln((q.y-4.25)/60.,.0010,fw/60.));c=mix(c,vec3(.05,.045,.04),dj*.88);
 float fr=min(min(f,t),1.-f-t);bool g=t+f<1.&&mod(i+2.*r,3.)<.5&&r>.5&&mod(r,3.)>.5&&h21(vec2(i,r))>.10&&fr>.045&&vC.a<.5;
 if(g){vec2 h=fract(q/.13)-.5;float ho=mix(.32,step(.30,length(h)),1.-smoothstep(.03,.12,fw));float sub=max(max(ln(p4.y*.5,.018,fs*2.),ln(s4*.5,.018,fs*2.)),ln((s4+p4.y)*.5,.018,fs*2.));c=mix(vec3(.085,.062,.04),vec3(.335,.25,.15),ho)*(1.-.5*sub);gR=.5;gM=.35;gE=vec3(1.,.55,.17)*.05;}
 bmp(q/4.8,2.,.008);gE+=c*vec3(1.,.68,.33)*(.10+.95*exp(-max(0.,q.y)/11.)*(.55+.45*smoothstep(.0,.9,.5+.5*sin(q.x*.72))))*.72;
}else if(k==2){ // green-grey alabaster in courses, lit from inside at night
 vec2 b=vec2(q.x/1.25+.5*mod(floor(q.y/.62),2.),q.y/.62);float id=h21(floor(b)),j=max(ln(b.x,.016,fw/1.25),ln(b.y,.03,fw/.62)),ve=ns(q*vec2(1.7,3.1)+ns(q*2.4)*3.);
 c=mix(vec3(.235,.25,.195),vec3(.40,.405,.32),mix(id,.5,smoothstep(.1,.8,fw))*.65+ve*.35)*vC.rgb*2.;c*=1.-.45*j;gR=.42;gE=mix(vec3(.92,.36,.03),vec3(1.,.60,.15),ve*.6+id*.4)*(.40+.9*id*ve)*(1.-.75*j)*1.15;
}else if(k==3){ // dark tiles with ringed names
 vec2 b=vec2(q.x/.78,q.y/1.55+.5*mod(floor(q.x/.78),2.));float id=h21(floor(b)),j=max(ln(b.x,.02,fw/.78),ln(b.y,.012,fw/1.55));vec2 e=(fract(b)-.5)*vec2(.78,1.55),h=abs(e)-vec2(.12,.42);float d=length(max(h,0.))-.13,ring=1.-smoothstep(.018,.018+fw,abs(d));float gl=step(.55,h21(floor(e*vec2(11.,9.))+floor(b)*7.))*step(d,-.05);
 c=mix(vec3(.105,.11,.122),vec3(.17,.17,.175),id)*(1.-.4*j);c=mix(c,vec3(.23,.19,.11),(ring*.55+gl*.35)*(1.-smoothstep(.10,.4,fw)));gR=.38;gE=c*vec3(1.,.7,.38)*.9*exp(-max(0.,q.y-3.)/16.);
}else if(k==4){ // tall glass front: steel triangles, every other one darker
 vec2 p=vec2(q.x/7.2,(q.y)/6.235);float r=floor(p.y),f=fract(p.y),s=p.x-p.y*.5,t=fract(s),u=step(t+f,1.),id=h21(vec2(floor(s)*2.+u,r));vec2 p3=p*3.;float s3=p3.x-p3.y*.5,fs=fw/6.2;
 float j3=max(max(ln(p3.y,.03,fs*3.),ln(s3,.03,fs*3.)),ln(s3+p3.y,.03,fs*3.)),j=max(max(ln(p.y,.021,fs),ln(s,.021,fs)),ln(s+p.y,.021,fs));
 c=mix(vec3(.028,.036,.042),vec3(.105,.125,.128),u*.75+id*.25);gR=.10;gM=.25;c=mix(c,vec3(.20,.20,.195),j3*.55);c=mix(c,vec3(.33,.32,.30),j);if(max(j,j3)>.4)gR=.55;gE=vec3(1.,.66,.30)*(.05+.34*smoothstep(.45,.98,h21(vec2(floor(s3)*3.1,floor(p3.y))))*(1.-u*.6))*(1.-j)*(1.-.6*j3);
}else if(k==5){ // folded roof sheets
 float a=ln(q.x/1.5,.02,fw/1.5),b=ln(q.y/6.,.006,fw/6.);c=vC.rgb*(.86+.20*n1+.10*(h21(floor(q/vec2(1.5,6.)))-.5));c*=mix(vec3(1.),tx2(q,2.,4.),.3);c*=1.-.35*max(a,b);gR=.62;gM=.12;gE=c*.03;
}else if(k==6){ // upright blades in front of the roof windows
 float b=fract(q.x/.95);float bl=smoothstep(.0,.02+fw,b)*(1.-smoothstep(.42,.44+fw,b));bl=mix(bl,.42,smoothstep(.25,.9,fw));c=mix(vec3(.035,.038,.042),vec3(.40,.385,.355),bl);gR=mix(.2,.7,bl);gE=vec3(1.,.63,.26)*(1.-bl)*.22*step(.72,h21(vec2(floor(q.x/9.),3.)));
}else if(k==7||k==17){ // concrete in panels; 17 is the white kind
 vec2 b=q/vec2(k==7?3.6:2.4,k==7?2.7:2.9);float id=h21(floor(b)),j=max(ln(b.x,.006,fw/3.),ln(b.y,.007,fw/2.7));c=vC.rgb*(.86+.16*n1+.09*id)*mix(vec3(1.),tx2(q,2.,3.6),.5)*(1.-.4*j);if(k==17&&vG>.9){float st=fract(q.x/19.);if(st>.35&&st<.8){float tx1=(st-.35)/.45,b1=fract(q.x/.95);float hh=.55+1.5*(tx1<.5?tx1*2.:2.-tx1*2.);float sl=step(b1,.36)*step(.42,q.y)*step(q.y,hh);c=mix(c,vec3(.05,.052,.055),sl*(1.-smoothstep(.2,.8,fw)*.6));}}bmp(q/3.6,2.,.012);gE=c*vec3(1.,.72,.40)*.22*exp(-max(0.,q.y)/7.)*vG;
}else if(k==8){c=vec3(.032,.033,.036)*(.8+.5*ns(q*23.));vec2 b=vec2(q.x/1.45,q.y/.95);c*=1.-.55*max(ln(b.x,.008,fw/1.4),ln(b.y,.012,fw/.95));gR=.24;gE=vec3(1.,.66,.32)*.003;
}else if(k==9){ // the obelisk: rose granite with one column of signs
 c=mix(vec3(.47,.355,.275),vec3(.63,.50,.39),ns(q*9.)*near+.5*(1.-near))*(.82+.28*ns(q*vec2(1.,.4)));float w=1.02-.021*q.y,in1=step(abs(q.x),w*.36)*step(1.1,q.y)*step(q.y,13.7);vec2 g=vec2(q.x/(w*.72)+.5,q.y/.62);vec2 e=fract(g*vec2(2.,1.));float a=h21(floor(g*vec2(2.,1.))),m=smoothstep(.09,.05,abs(length((e-.5)*vec2(1.,1.3+a))-.16-.16*a))+smoothstep(.07,.03,abs(e.y-.2-.6*a))*step(.15,e.x)*step(e.x,.85)*step(.4,a);
 c*=1.-.42*clamp(m,0.,1.)*in1*(1.-smoothstep(.04,.2,fw));c*=1.-.3*(1.-smoothstep(.01,.03+fw,abs(abs(q.x)-w*.38)))*step(1.,q.y)*step(q.y,13.8);gR=.6;gE=c*vec3(1.,.66,.30)*(.95*exp(-q.y/6.)+.34);
}else if(k==11){c=vC.rgb*(.88+.14*n1)*mix(vec3(1.),tx2(q,0.,4.),.4);bmp(q/4.,0.,.02);
}else if(k==12){ // stone fins with glass between
 float b=fract(q.x/1.7),fi=1.-smoothstep(.34,.36+fw/1.7,b);fi=mix(fi,.36,smoothstep(.4,1.4,fw));bool top=vG>.5;if(top){c=vC.rgb*(.9+.12*n1);}else{c=mix(vec3(.045,.055,.06),vC.rgb*(.9+.12*n1),fi);gR=mix(.12,.8,fi);gE=vec3(1.,.70,.38)*.22*(1.-fi)*step(.5,h21(vec2(floor(q.x/1.7),floor(q.y/4.))));}
}else if(k==13||k==16){ // fence bars; 16 is the bridge railing with its triangular posts
 float g=vG*8.;bool post;float cov;if(k==13){float a=fract(q.x/2.6);post=a<.03||q.y<.0||abs(g-7.6)<.12||abs(g-.55)<.12;cov=.30;if(!post){float b=fract(q.x/.125);float ba=smoothstep(.0,.05,b)*step(b,.30);float cv=mix(ba,cov,smoothstep(.02,.06,fw));if(cv<fract(52.9829189*fract(dot(gl_FragCoord.xy+uFr,vec2(.06711056,.00583715))))+.001)discard;}}
 else{float a=fract(q.x/1.9)*1.9,h=vG;post=h>.90||h<.07||(a<.80*(1.-h)+.06&&a>-.0&&(a>.80*(1.-h)-.12||a<.12));if(!post){float b=fract(q.x/.16);float cv=mix(step(b,.34),.34,smoothstep(.02,.07,fw));if(cv<fract(52.9829189*fract(dot(gl_FragCoord.xy+uFr,vec2(.06711056,.00583715))))+.001)discard;}}
 c=vC.rgb*(k==13?1.:1.);gR=.5;gM=.3;
}else if(k==14){c=vC.rgb;gE=vC.rgb*mix(3.2,3.2,vG);gR=.4;
}else if(k==18){vec2 b=vec2(q.x/1.8+.37*mod(floor(q.y/.42),2.),q.y/.42);c=vC.rgb*mix(vec3(1.),tx2(q,3.,2.4),.45)*(.88+.16*h21(floor(b)))*(1.-.35*max(ln(b.x,.006,fw/1.8),ln(b.y,.02,fw/.42)));bmp(q/2.4,3.,.015);gE=c*vec3(1.,.68,.34)*.10;
}else if(k==19){ // ticket halls: glass between slim piers, solid band above
 float b=fract(q.x/2.4);bool pier=b<.10;if(vG>.5||pier){c=vC.rgb*(.9+.12*n1);}else{c=vec3(.05,.065,.07);gR=.08;gM=.1;gE=vec3(1.,.80,.55)*.55;c=mix(c,vec3(.2),ln(q.x/1.2,.02,fw/1.2)*.6);}
}else if(k==20){c=vec3(.72,.49,.17);gR=.3;gM=.9;gE=vec3(1.,.62,.16)*.35;
}else if(k==21){ // glass canopy: pale panes in a white triangular frame
 vec2 p=vec2(q.x/1.55,q.y/1.34);float s=p.x-p.y*.5,j=max(max(ln(p.y,.055,fw/1.34),ln(s,.055,fw/1.5)),ln(s+p.y,.055,fw/1.5));if(j<.35){if(fract(52.9829189*fract(dot(gl_FragCoord.xy+uFr,vec2(.06711056,.00583715))))>.42)discard;c=vec3(.33,.36,.355);gR=.22;}else{c=vec3(.72,.74,.74);gR=.45;}gE=vec3(1.,.8,.5)*.05;
}else if(k==22){float b=fract(q.x/.24);float cv=mix(step(b,.52),.52,smoothstep(.03,.12,fw));if(cv<fract(52.9829189*fract(dot(gl_FragCoord.xy+uFr,vec2(.06711056,.00583715))))+.001)discard;c=vC.rgb;gE=vec3(1.,.62,.24)*.10;
}else if(k==23){float a=ns(q*9.)*.6+ns(q*23.)*.4;c=vC.rgb*(.45+1.1*mix(a,.5,smoothstep(.05,.4,fw)));gS=.6;gR=.8;
}else if(k==24){ // coach side: dark window band, plain white paint
 float h=q.y;bool win=h>1.45&&h<2.65&&vG<.5;c=win?mix(vec3(.02,.025,.03),vec3(.11),ln(q.x/1.65,.02,fw/1.65)):vC.rgb*(h<.55?.55:1.);gR=win?.07:.32;
}else if(k==15){c=vC.rgb*(.8+.3*ns(vec2(q.x*3.,q.y*.5)));gR=.95;
}else{c=vC.rgb*(.92+.14*n2*near);gR=k==10?.45:.75;gM=k==10?.45:0.;}
diffuseColor.rgb=c;`,FE='totalEmissiveRadiance+=gE*uNight;';
// ---- ground
const GVH='attribute float aK;varying float vK;\n',GFB=`int k=int(vK+.5);vec2 w=vP.xz;float fw=max(fwidth(w.x),fwidth(w.y)),near=1.-smoothstep(.03,.40,fw),n1=ns(w*.06),n2=ns(w*.7),n3=ns(w*5.3);vec3 c;gR=.86;
if(k==0||k==11||k==1){ // limestone slabs in long rows, set at the angle of the museum's wall
 vec2 q=vec2(w.x*.606+w.y*.7955,-w.x*.7955+w.y*.606);float r=floor(q.y/.9),h=h21(vec2(r,4.)),L=1.5+h*.9;vec2 b=vec2(q.x/L+h*7.,q.y/.9);float id=h21(floor(b)),d=min(min(fract(b.x),1.-fract(b.x))*L,min(fract(b.y),1.-fract(b.y))*.9),j=1.-smoothstep(.006,.012+fw,d);
 float band=step(.94,h21(vec2(floor(q.x/9.6),2.)));c=k==1?vec3(.215,.23,.25):mix(vec3(.545,.475,.375),vec3(.625,.56,.462),mix(id,.5,1.-near));c*=.90+.12*n1+.10*(id-.5)*near;c=mix(c,c*vec3(.90,.92,.95),band*(k==0?1.:0.));c*=mix(vec3(1.),tx2(w,2.,4.1),.35);c*=1.-.42*j*(.25+.75*near);c*=1.-.10*smoothstep(.55,.8,n2);
 // wide joints that divide the plaza into bays
 float J=max(ln(q.x/9.6,.0025,fw/9.6),ln(q.y/14.4,.0017,fw/14.4));c=mix(c,c*.55,J);gR=.74;bmp(w/4.1,2.,.0015);
}else if(k==2||k==9){float g=mix(ns(w*17.)*.55+ns(w*41.)*.45,.5,1.-near);c=(k==2?vec3(.575,.475,.345):vec3(.36,.255,.165))*(.72+.34*g+.18*n1+.10*n2);c*=mix(vec3(1.),tx2(w,6.,2.2),.45);bmp(w/2.2,6.,.022);gR=.97;
}else if(k==3){float fd=clamp(fw*2.,0.,1.),b=ns(w*17.)*.6+ns(w*43.)*.4,m=step(.5,fract((w.x*.606+w.y*.7955)/2.4));c=mix(vec3(.062,.125,.022),vec3(.125,.20,.045),n1*.6+n2*.4)*(.62+.62*mix(b,.5,fd))*(.94+.10*m);c=mix(c,vec3(.20,.19,.07),smoothstep(.70,.9,ns(w*.21)*.7+n2*.3)*.5);gR=.95;gS=.8;
}else if(k==4){float a=ns(w*1.9+3.),p=smoothstep(.42,.62,a*.7+n3*.3);c=vec3(.13,.098,.068)*(.7+.6*n3);c=mix(c,mix(vec3(.075,.105,.03),vec3(.085,.06,.062),step(.5,ns(w*.055+9.)))*(.5+1.*n3),p);gR=1.;bmp(w/2.,6.,.03);
}else if(k==5||k==6){c=(k==5?vec3(.335,.315,.285):vec3(.165,.160,.152))*tx2(w,4.,3.6)*(.80+.30*n1);c=mix(c,vec3(.40,.325,.225)*(.8+.3*n2),smoothstep(.50,.9,n1*.6+n2*.4)*.45);if(k==5){vec2 b=vec2(w.x*.74+w.y*.67,-w.x*.67+w.y*.74)/vec2(9.,6.);c*=1.-.22*max(ln(b.x,.003,fw/9.),ln(b.y,.004,fw/6.));}bmp(w/3.6,4.,.02);gR=.93;
}else if(k==7){c=vec3(.62,.61,.58)*(.75+.3*n2);
}else if(k==8){vec2 e=(texture2D(uWat,w/3.1+vec2(uTime*.012,-uTime*.009)).xy-.5)*.10+(texture2D(uWat,w.yx/1.1-uTime*.02).xy-.5)*.05;gN=normalize(vec3(e.x,1.,e.y));c=vec3(.020,.034,.038);gR=.05;gE2=vec3(.9,.62,.30)*.03;
}else{c=vec3(.42,.40,.36)*tx2(w,2.,3.6)*(.85+.2*n1);vec2 b=w/4.;c*=1.-.3*max(ln(b.x,.004,fw/4.),ln(b.y,.004,fw/4.));bmp(w/3.6,2.,.012);}
diffuseColor.rgb=c;`;
export function initGem(W){const {S,U,cam,phone,shade,wp,get,mons,gy,world,life}=W;let D=null,built=false;U.uGc={value:new T.Vector3(0,0,-1)};const spots={},emit=[];
const api=world.gem={spots,ready:()=>built,group:null,lights:emit};
const inR=(r,x,y)=>{let c=false;for(let i=0,j=r.length-2;i<r.length;j=i,i+=2)if((r[i+1]>y)!==(r[j+1]>y)&&x<(r[j]-r[i])*(y-r[i+1])/(r[j+1]-r[i+1])+r[i])c=!c;return c};
api.inside=(x,y)=>!!D&&x>-12240&&x<-11060&&y>-6640&&y<-5600&&D.site.some(r=>inR(r,x,y));
api.old=r=>{const a=r[0];return a.length>60&&a[0]<-115000&&a[0]>-120000&&a[1]<-57000&&a[1]>-64000};
// ---- before the desert is drawn: levels, and what the old map data had here
api.prep=async(ground,streets,blds,L)=>{D=await get('gem.json');const [TW,,MW]=D.size;if(ground[0][3]===TW&&ground[2].length===MW){for(let i=0;i<D.grid.length;i+=2)ground[1][D.grid[i]]=D.grid[i+1];for(let i=0;i<D.mesh.length;i+=2)ground[4][D.mesh[i]]=D.mesh[i+1]}else console.warn('gem: ground grid changed, run build_gem.py');
 const lay=f=>{for(const k of D.deck)if(f[0]===k[0]&&f[1]===k[1])for(let i=0;i<f.length/3;i++)f[i*3+2]=k[i+2]};for(const r of streets)if(r[3])lay(r[4]);const mid=r=>{const p=r[4],n=r[3]?3:2,i=Math.floor(p.length/n/2)*n;return[p[i]/10,p[i+1]/10]};
 for(const r of streets){if(!r[4]?.length)continue;if(r[3]&&r[0]===0&&Math.hypot(r[4][0]/10-D.prom[0],r[4][1]/10-D.prom[1])<1){r[1]=136;r[6]=1;continue}if(r[3]||r[0]>1)continue;const [x,y]=mid(r);if(api.inside(x,y)){r[0]=0;r[1]=Math.min(r[1],22);r[5]=undefined;r[6]=1}}
 for(let i=blds.length-1;i>=0;i--){const r=blds[i][4][0];let x=0,y=0;for(let k=0;k<r.length;k+=2){x+=r[k];y+=r[k+1]}x/=r.length*5;y/=r.length*5;if(api.inside(x,y))blds.splice(i,1)}
 // this module draws the footbridge itself, so the plain deck of the same line is left out (records hold running differences, seven numbers a point, in centimetres)
 {const B=L.bridges[0],n=D.prom.length,A=D.prom,near=(x,y)=>Math.min(Math.hypot(x-A[0],y-A[1]),Math.hypot(x-A[n-3],y-A[n-2]))<12;if(B.s)B.s=B.s.filter(r=>{let x=0,y=0,hit=0;for(let i=5;i+1<r.length;i+=7){x+=r[i];y+=r[i+1];if((i===5||i+8>=r.length)&&near(x/100,y/100))hit++}return hit<2})}
 // trees: ours instead of the mapped ones. The city draws a palm or a leafy tree by a rule on the position, so the last decimetre is chosen to fit.
 const t=L.trees0[0],o=[];for(let i=0;i<t.length;i+=3)if(!api.inside(t[i]/10,t[i+1]/10))o.push(t[i],t[i+1],t[i+2]);const put=(x,y,h,pm)=>{const X=Math.round(x*10),Y=Math.round(y*10);for(let d=0;d<30;d++){const a=X+(d%6)-2,b=Y+Math.floor(d/6)-2;if((Math.abs(Math.sin(a*.37+b*.71))<.75)===pm){o.push(a,b,Math.round(h*10/(pm?1.55:1.2)));return}}};
 for(let i=0;i<D.palm.length;i+=3)if(!phone||i%9!==6)put(D.palm[i],D.palm[i+1],D.palm[i+2],true);for(let i=0;i<D.tree.length;i+=3)put(D.tree[i],D.tree[i+1],D.tree[i+2],false);t.length=0;for(const v of o)t.push(v);if(W.trees)await api.plant(W.trees)};
// with the species models of trees.js: give it the parsed trees.json before it lays out the 'g' set. Mapped trees inside the grounds go, ours come in:
// date palms (11), young ones (12), small shade trees (1 ficus, 6 flame tree), clipped hedges and planted beds
api.plant=async data=>{D=D||await get('gem.json');const d=data.g;if(!d||d.gem)return;const de=(b,A)=>{const q=atob(b),u=new Uint8Array(q.length);for(let i=0;i<u.length;i++)u[i]=q.charCodeAt(i);return new A(u.buffer)},en=a=>{const u=new Uint8Array(a.buffer);let q='';for(let i=0;i<u.length;i+=8192)q+=String.fromCharCode(...u.subarray(i,i+8192));return btoa(q)};
 const P=de(d.p,Int32Array),Q=de(d.q,Uint8Array),L=de(d.l,Int32Array),p=[],q=[],l=[];for(let i=0;i<d.n;i++)if(!api.inside(P[i*2]/10,P[i*2+1]/10)){p.push(P[i*2],P[i*2+1]);q.push(...Q.subarray(i*5,i*5+5))}
 for(let i=0;i<L.length;){const n=L[i]===0?5:4;if(!api.inside(L[i+1]/10,L[i+2]/10))l.push(...L.subarray(i,i+n));i+=n}
 const put=(x,y,h,w,k)=>{p.push(Math.round(x*10),Math.round(y*10));q.push(Math.round(h*10),Math.round(w*20),k,Math.floor(hs(x,y)*255),0)};for(let i=0;i<D.palm.length;i+=3){const [x,y,h]=D.palm.slice(i,i+3);h<5.7?put(x,y,h*.85,3.3,12):put(x,y,h*1.12,3.3+.5*hs(y,x),11)}for(let i=0;i<D.tree.length;i+=3){const [x,y,h]=D.tree.slice(i,i+3);put(x,y,h*1.1,h*.55,hs(x,y)<.6?1:6)}
 for(const h of D.hedge)l.push(0,...h.map(v=>Math.round(v*10)));for(const r of D.bed){let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(let i=0;i<r.length;i+=2){x0=Math.min(x0,r[i]);x1=Math.max(x1,r[i]);y0=Math.min(y0,r[i+1]);y1=Math.max(y1,r[i+1])}for(let x=x0;x<x1;x+=1.9)for(let y=y0;y<y1;y+=1.9){const X=x+hs(x,y),Y=y+hs(y,x);if(inR(r,X,Y))l.push(hs(X,Y)<.12?1:5,Math.round(X*10),Math.round(Y*10),Math.round(hs(Y,X)*6283))}}
 d.n=p.length/2;d.p=en(new Int32Array(p));d.q=en(new Uint8Array(q));d.l=en(new Int32Array(l));d.gem=1;api.planted=true};
// ---- after the desert: everything else
api.build=()=>{if(!D||built)return;const G=new T.Group();api.group=G;S.add(G);const mat=shade(new T.MeshStandardMaterial({roughness:.85,side:T.DoubleSide}),VH,VB+wp,FH,FB,FE),detail=[],LIME=lin(0xcdbd9f),GREY=lin(0x8d9091),STEEL=lin(0x6f7577),BLACK=lin(0x23272a),CON=lin(0xb9b3a6),WHITE=lin(0xe0ddd5),WARM=[1,.72,.40];
 const mesh=(g,o={})=>{const m=new T.Mesh(g.geo?g.geo():g,o.mat||mat);m.renderOrder=o.ro||21;m.castShadow=o.cast!==false;m.receiveShadow=true;m.userData.name=o.name;G.add(m);if(o.name)mons.push(m);if(o.far)detail.push({m,r:o.far});return m};
 const solid=(r,h)=>W.solid([Math.round(h*10),'w','',0,[r.map(v=>Math.round(v*10))],9]),solidBox=(x,y,a,hx,hy,h)=>{const s=Math.sin(a),c=Math.cos(a),P=(u,v)=>[x+u*c-v*s,y+u*s+v*c];solid([...P(-hx,-hy),...P(hx,-hy),...P(hx,hy),...P(-hx,hy)],h)};
 // ==== ground
 {const n=D.k.length,p=new Float32Array(n*3),kk=new Float32Array(n);for(let i=0;i<n;i++){const x=D.v[i*3]/100+D.o[0],y=D.v[i*3+1]/100+D.o[1];p[i*3]=x;p[i*3+1]=gy(x,y)+.035;p[i*3+2]=-y;kk[i]=D.k[i]}
  const gm=shade(new T.MeshStandardMaterial({roughness:.9,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),GVH,'vK=aK;'+wp,'varying float vK;vec3 gE2=vec3(0.);\n'+FH.slice(FH.indexOf('float ln(')),GFB,'totalEmissiveRadiance+=gE2*uNight;');api.groundMat=gm;
  // cut into tiles, so only what is in view is drawn
  const tl=new Map(),TS=220;for(let t=0;t<D.i.length;t+=3){const a=D.i[t],k=Math.floor(p[a*3]/TS)+','+Math.floor(p[a*3+2]/TS);let o=tl.get(k);if(!o)tl.set(k,o=[]);o.push(D.i[t],D.i[t+1],D.i[t+2])}
  for(const ix of tl.values()){const map=new Map(),P=[],Q=[],I=[];for(const v of ix){let j=map.get(v);if(j===undefined){map.set(v,j=Q.length);P.push(p[v*3],p[v*3+1],p[v*3+2]);Q.push(kk[v])}I.push(j)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('aK',new T.Float32BufferAttribute(Q,1));g.setIndex(I);g.computeVertexNormals();g.computeBoundingSphere();const m=mesh(g,{mat:gm,ro:16,cast:false});m.userData.ground=1;m.name='gemGround'}}
 // ==== the museum
 const [ax,ay,bx,by]=D.W,WLn=Math.hypot(bx-ax,by-ay),lx=(bx-ax)/WLn,ly=(by-ay)/WLn,nx=-ly,ny=lx,at=(u,o)=>[ax+lx*u+nx*o,ay+ly*u+ny*o],Z0=3.1,zt=s=>27.1+.02*s,H=u=>zt(Math.max(0,u)*.7955),P3=(u,o,z)=>{const q=at(u,o);return[q[0],q[1],z]};
 const M=new Geo();
 {const SK=2.4,sk=(pts,k=K.stone,o=SK)=>{const V=pts.map(q=>new T.Vector2(-q[0],q[1])),f=T.ShapeUtils.triangulateShape(V,[]),i0=pts.map(([u,v])=>M.v(P3(u,o,Z0+v),[nx,ny,0],[.5,.5,.5],k,u,v,0));for(const t of f)M.tri(i0[t[0]],i0[t[1]],i0[t[2]])},h=u=>H(u)-Z0;
  const L1=[[-9,-1],[112,-1],[129.5,h(129.5)],[4.5,h(4.5)]],L2=[[154,-1],[WLn,-1],[WLn,h(WLn)],[243,h(243)],[221,2.6],[207,h(207)],[136.5,h(136.5)]];sk(L1);sk(L2);
  // edges of the stone skin, and the coping along its top
  const edge=(P,back=.0,k=K.conc)=>{for(let i=0;i<P.length;i++){const a=P[i],b=P[(i+1)%P.length];if(a[1]<0&&b[1]<0)continue;M.face([P3(a[0],SK,Z0+a[1]),P3(a[0],back,Z0+a[1]),P3(b[0],back,Z0+b[1]),P3(b[0],SK,Z0+b[1])],k,lin(0xa9a08f),[[a[0],a[1]],[a[0]+2,a[1]],[b[0]+2,b[1]],[b[0],b[1]]])}};edge(L1);edge(L2);
  // back of the blade where it runs past the corner
  M.face([P3(-9,0,Z0-1),P3(4.5,0,H(4.5)),P3(4.5,0,Z0-1)],K.conc,CON,[[-9,0],[4.5,24],[4.5,0]]);
  // main door: dark recess, floating pyramid on leaning legs
  M.face([P3(110,.2,Z0-1),P3(156,.2,Z0-1),P3(136.8,.2,H(133)-.3),P3(129.2,.2,H(133)-.3)].reverse(),K.dark,[1,1,1],[[156,0],[110,0],[129.2,24],[136.8,24]].reverse());
  M.face([P3(121,.32,Z0),P3(146,.32,Z0),P3(146,.32,Z0+5),P3(121,.32,Z0+5)].reverse(),K.hall,GREY,[[0,5],[25,5],[25,0],[0,0]]);
  const pyr=(A,F,B,X,cut,strip,cap=.86)=>{ // A,B on the wall, F the corner that stands out, X the tip; cut = how high the front corner floats
   const up=(P,Q,t)=>P.map((v,i)=>mix(v,Q[i],t)),t=cut/(X[2]-Z0),C=up(F,X,t),g=[.5,.5,.5];for(const [E0,s] of[[A,1],[B,-1]]){const l=Math.hypot(F[0]-E0[0],F[1]-E0[1]),hX=X[2]-Z0,k1=up(E0,X,cap),k2=up(F,X,cap),w=strip/l,C1=s>0?[C[0]+(E0[0]-F[0])*w*(1-t),C[1]+(E0[1]-F[1])*w*(1-t),C[2]-(cut*w)]:C,k3=s>0&&strip?up(C1,X,(cap-t)/(1-t)):k2;
     const q=[E0,C1,k3,k1],uv=[[0,0],[l*(1-w),cut],[l*(1-.5*cap),hX*cap],[l*.5*cap,hX*cap]];M.face(s>0?q:[...q].reverse(),K.alab,g,s>0?uv:[...uv].reverse());
     const c=[k1,k2,X],cv=[[0,0],[1,0],[.5,1]];M.face(s>0?c:[...c].reverse(),K.gold,g,s>0?cv:[...cv].reverse());
     if(s>0&&strip)M.face([C1,C,k2,k3],K.hall,lin(0x4a5a62),[[.3,cut],[1.6,cut],[1.6,hX*cap],[.3,hX*cap]],1)}
   if(cut){M.face([A,B,C],K.metal,lin(0x3a3f44),[[0,0],[9,0],[5,9]]);
    for(const [a,b] of[[.30,.12],[.62,.10],[.90,.05]])for(const E0 of[A,B]){const T0=up(E0,C,a),ft=[mix(E0[0],F[0],a-b),mix(E0[1],F[1],a-b),Z0-.3];const g0=up(ft,[X[0],X[1],Z0-.3],.10);M.bar(g0,[T0[0],T0[1],T0[2]+.15],.62,K.dark,[1,1,1],0,.5);const p=[];for(let i=0;i<4;i++)p.push(g0[0]+[-.6,.6,.6,-.6][i],g0[1]+[-.6,-.6,.6,.6][i]);solid(p,4)}}};
  pyr(P3(116.5,.3,Z0),P3(133.5,18.5,Z0),P3(150,.3,Z0),P3(133,.6,Z0+20.2),6.2,2.2);
  pyr(P3(46.7,SK,Z0-.4),P3(57,14.5,Z0-.4),P3(70.3,SK,Z0-.4),P3(58.5,SK,Z0+15.8),0,0);solid([...at(46.7,0),...at(70.3,0),...at(57,14.5)],16);
  pyr(P3(244.5,SK,Z0-.4),P3(255,22.3,Z0-.4),P3(289.5,SK,Z0-.4),P3(262,SK,Z0+20.8),0,0);solid([...at(244.5,0),...at(289.5,0),...at(255,22.3)],20);
  {const q=[(244.5+255)/2-.3,(SK+22.3)/2],a=Math.atan2(ly,lx)+Math.atan2(20,10.5),c=at(...q);M.box(c[0],c[1],a,2.5,.55,Z0-.5,Z0+4.,K.dark,[1,1,1])}
  // two stone blades by the staff door
  for(const u of[194,202]){const q=[P3(u-.7,SK,Z0-1),P3(u+.7,SK,Z0-1),P3(u+.7,8.2,Z0-1),P3(u-.7,8.2,Z0-1)],t=[P3(u-.7,SK,Z0+9.8),P3(u+.7,SK,Z0+9.8),P3(u+.7,3.6,Z0+9.8),P3(u-.7,3.6,Z0+9.8)];for(let i=1;i<4;i++){const j=(i+1)%4;M.face([q[i],q[j],t[j],t[i]].reverse(),K.lime,LIME,[[0,0],[5,0],[5,9.8],[0,9.8]])}M.face(t,K.lime,LIME,[[0,0],[1,0],[1,4],[0,4]]);solid(q.flatMap(p=>[p[0],p[1]]),10)}
  // the high opening: glass at the back, blue-grey sides, a beam across
  M.face([P3(205,-9,Z0+1),P3(245,-9,Z0+1),P3(245,-9,H(225)-2),P3(205,-9,H(225)-2)].reverse(),K.glass,[1,1,1],[[40,0],[0,0],[0,24],[40,24]].reverse());
  const dp=(a,b)=>M.face([P3(a[0],0,Z0+a[1]),P3(a[0],-9,Z0+a[1]),P3(b[0],-9,Z0+b[1]),P3(b[0],0,Z0+b[1])],K.conc,lin(0x8f877b),[[0,a[1]],[9,a[1]],[9,b[1]],[0,b[1]]]);dp([243,h(243)],[221,2.6]);dp([221,2.6],[207,h(207)]);
  M.face([P3(204,SK,H(207)-1.7),P3(246,SK,H(243)-1.7),P3(246,SK,H(243)),P3(204,SK,H(207))].reverse(),K.conc,lin(0xa9a08f),[[0,2],[40,2],[40,0],[0,0]]);M.face([P3(204,SK,H(207)-1.7),P3(246,SK,H(243)-1.7),P3(246,-9,H(243)-1.7),P3(204,-9,H(207)-1.7)],K.louv,[1,1,1],[[0,0],[40,0],[40,9],[0,9]]);
  // open frame at the south end
  for(const o of[SK-.2,-5]){M.bar(P3(WLn+7.5,o,Z0-1),P3(WLn+7.5,o,H(WLn)),.9,K.conc,CON)}M.bar(P3(WLn-.5,SK-.2,H(WLn)-.9),P3(WLn+8.4,SK-.2,H(WLn)-.9),.9,K.conc,CON);M.bar(P3(WLn+7.5,-5,H(WLn)-.9),P3(WLn+7.5,SK,H(WLn)-.9),.9,K.conc,CON);for(const o of[SK-.2,-5]){const q=at(WLn+7.5,o);solidBox(q[0],q[1],0,1,1,20)}
  solid([...at(-9,0),...at(-9,SK),...at(113,SK),...at(113,0)].reverse(),24);solid([...at(153,0),...at(153,SK),...at(WLn,SK),...at(WLn,0)].reverse(),24)}
 // ---- roof: six long folds that fan out towards the plateau, each with a row of windows along its eastern edge
 {const F=[0,.119,.269,.4145,.617,.784,1],E=[360,336,324.7,313,289.2,298],xw=s=>-11865+.3945*s,xe=s=>-11742.2+.7618*s,pt=(f,s,z)=>[mix(xw(s),xe(s),f),-5951.5-s,z],ROOF=lin(0xb5afa2),RID=lin(0xd6d1c6);const lo=(s,j)=>{const k=Math.min(1,Math.max(0,s)/26);return zt(s)-.9-2.8*k-(j%2?1.35*k:0)};
  for(let i=0;i<6;i++){const f0=F[i],f1=F[i+1],e=E[i],n=Math.round(e/21),w=mix(122,240,.5)*(f1-f0),ds=e/n,rid=1.5/w;
   for(let j=0;j<n;j++){const a=j*ds-(j?0:2.5),b=(j+1)*ds,m=(j+.5)*ds;const h0=pt(f1-rid,a,zt(a)-.12),h1=pt(f1-rid,b,zt(b)-.12),l0=pt(f0,a,lo(a,0)),l1=pt(f0,b,lo(b,0)),lm=pt(f0,m,lo(m,1)),hm=pt(f1-rid,m,zt(m)-.12),uv=(f,s)=>[f*w,s];
    M.face([l0,h0,lm].reverse(),K.roof,ROOF,[uv(0,a),uv(1,a),uv(0,m)].reverse());M.face([h0,h1,lm].reverse(),K.roof,ROOF,[uv(1,a),uv(1,b),uv(0,m)].reverse());M.face([h1,l1,lm].reverse(),K.roof,ROOF,[uv(1,b),uv(0,b),uv(0,m)].reverse());
    M.face([pt(f1-rid,a,zt(a)-.12),pt(f1-rid,b,zt(b)-.12),pt(f1,b,zt(b)),pt(f1,a,zt(a))],K.plain,RID,[[0,a],[0,b],[1.5,b],[1.5,a]]);
    if(i<5)M.face([pt(f1,a,zt(a)-6),pt(f1,b,zt(b)-6),pt(f1,b,zt(b)),pt(f1,a,zt(a))].reverse(),K.louv,[1,1,1],[[a,0],[b,0],[b,4],[a,4]].reverse())}
   // south end of each fold, down to the ground, and the stepped side wall
   const g=p=>gy(p[0],p[1])-1.5,A=pt(f0,e,lo(e,0)),B=pt(f1,e,zt(e));const Hx=pt(f1-rid,e,zt(e)-.12);M.face([[A[0],A[1],Math.min(g(A),A[2])],[B[0],B[1],Math.min(g(B),B[2])],B,Hx,A],K.conc,CON,[[0,g(A)],[w,g(B)],[w,B[2]],[w-1.5,B[2]],[0,A[2]]],0);
   const nb=E[i+1];if(i<5&&nb<e){const s0=nb,p=pt(f1,s0,zt(s0)),q=pt(f1,e,zt(e));M.face([[p[0],p[1],g(p)],[q[0],q[1],g(q)],q,p].reverse(),K.conc,CON,[[0,g(p)],[e-s0,g(q)],[e-s0,q[2]],[0,p[2]]].reverse())}else if(i<5){const p=pt(f1,e,lo(e,0)),q=pt(f1,nb,lo(nb,0));M.face([[p[0],p[1],g(p)],[q[0],q[1],g(q)],q,p],K.conc,CON,[[0,g(p)],[nb-e,g(q)],[nb-e,q[2]],[0,p[2]]])}
   // north front: the gable between the glass and the fold
   const a0=pt(f0,0,Z0+21),a1=pt(f1,0,Z0+21);M.face([a0,pt(f0,0,lo(0,0)),pt(f1,0,zt(0)-.1),a1],K.conc,lin(0x8f8b83),[[0,0],[0,3],[20,5],[20,0]])}
  // glass front and the long west wall
  M.face([[-11742.2,-5951.6,Z0-1],[-11866.5,-5951.6,Z0-1],[-11866.5,-5951.6,Z0+22.7],[-11742.2,-5951.6,Z0+22.7]].reverse(),K.glass,[1,1,1],[[0,22.7],[124,22.7],[124,-1],[0,-1]]);
  for(let j=0;j<18;j++){const a=j*20,b=a+20,p=pt(0,a,0),q=pt(0,b,0);M.face([[p[0],p[1],gy(p[0]-1,p[1])-2],[p[0],p[1],lo(a,0)],[q[0],q[1],lo(b,0)],[q[0],q[1],gy(q[0]-1,q[1])-2]],K.conc,CON,[[a,0],[a,lo(a,0)],[b,lo(b,0)],[b,0]])}
  solid(D.main,30)}
 // glass canopy before the north front
 {const X=[-11804.5,-5950.5,Z0+14.2],L=[-11823,-5951.4,Z0+3.6],R=[-11786.2,-5951.4,Z0+3.6],F=[-11807.5,-5935.6,Z0+4.2];M.face([L,F,X],K.net,WHITE,[[0,0],[21,0],[14,17]]);M.face([F,R,X],K.net,WHITE,[[0,0],[26,0],[12,17]]);for(const [a,b] of[[L,F],[F,R],[F,X],[L,X],[R,X]])M.bar(a,b,.16,K.metal,WHITE);
  for(let i=0;i<5;i++)for(const [P,Q] of[[L,F],[R,F]]){const t=(i+.5)/5,p=P.map((v,j)=>mix(v,Q[j],t)),c=[mix(p[0],-11804.5,.22),mix(p[1],-5949,.22)];M.bar([c[0],c[1],Z0-.3],p,.17,K.metal,WHITE)}}
 // ---- the low north wing: the same stone towards the plaza, white service blocks behind
 {const [fx,fy,gx,gy_]=D.F,l=Math.hypot(gx-fx,gy_-fy),ux=(gx-fx)/l,uy=(gy_-fy)/l,ox=-uy,oy=ux,p=(u,o)=>[fx+ux*u+ox*o,fy+uy*u+oy*o],q3=(u,o,z)=>[...p(u,o),z],HT=[11.6,13.4];M.face([q3(-2,.6,Z0-1),q3(l,.6,Z0-1),q3(l,.6,Z0+HT[1]),q3(-2,.6,Z0+HT[0])],K.stone,[.5,.5,.5],[[2,-1],[-l,-1],[-l,HT[1]],[2,HT[0]]]);
  M.face([q3(-2,-.4,Z0-1),q3(-2,.6,Z0-1),q3(-2,.6,Z0+HT[0]),q3(-2,-.4,Z0+HT[0])].reverse(),K.conc,CON,[[0,0],[1,0],[1,11],[0,11]]);M.face([q3(-2,.6,Z0+HT[0]),q3(l,.6,Z0+HT[1]),q3(l,-.6,Z0+HT[1]),q3(-2,-.6,Z0+HT[0])],K.plain,LIME,[[0,0],[l,0],[l,1],[0,1]]);M.face([q3(-2,-.6,Z0-1),q3(-2,-.6,Z0+HT[0]),q3(l,-.6,Z0+HT[1]),q3(l,-.6,Z0-1)],K.conc,CON,[[0,0],[0,11],[l,13],[l,0]]);
  const cuts=[0,.21,.42,.62,.81,1],bk=t=>[mix(-11961.8,-11875.1,t),mix(-5764.4,-6007.3,t)];for(let i=0;i<5;i++){const a=cuts[i],b=cuts[i+1],A=p(a*l,-.6),B=p(b*l,-.6),C=bk(b*.80),E=bk(a*.80);const r=[...A,...E,...C,...B],z=Z0+[8.2,9.,9.9,10.8,11.6][i];M.prism(r,Z0-1.5,z,K.plaster,WHITE,K.plain,lin(0xcfcbc1));const mx=(A[0]+B[0]+C[0]+E[0])/4,my=(A[1]+B[1]+C[1]+E[1])/4;for(let j=0;j<3;j++)M.box(mx+(j-1)*5,my-(j-1)*7,.3,1.4,1.1,z,z+1.3,K.metal,GREY);solid(r,z-Z0+1)}
  const r=[...p(l,-.6),...bk(.8),...bk(1),-11845,-6001.2,-11865.5,-5952];M.prism(r,Z0-1.5,Z0+13.5,K.plaster,WHITE,K.plain,lin(0xcfcbc1));solid(r,14);solid([...p(-2,-1),...p(l,-1),...p(l,1),...p(-2,1)],12);
  // four small alabaster pyramids along the wall
  for(const u of[26,72,118,166]){const A=q3(u-5,.6,Z0-.3),B=q3(u+5,.6,Z0-.3),F=q3(u,6.2,Z0-.3),X=q3(u,.6,Z0+8.6),c=[.5,.5,.5];M.face([A,F,X],K.alab,c,[[0,0],[7.5,0],[3.7,9]]);M.face([F,B,X],K.alab,c,[[0,0],[7.5,0],[3.7,9]]);solid([...p(u-5,0),...p(u+5,0),...p(u,6.2)],8)}}
 // ---- other buildings
 for(const b of D.block){const r=b.r;let lo=1e9,hi=-1e9;for(let i=0;i<r.length;i+=2){const z=gy(r[i],r[i+1]);lo=Math.min(lo,z);hi=Math.max(hi,z)}const z0=lo-.6,z1=hi+b.h;
  if(b.k==='boats'){M.prism(r,z0,z1-2.2,K.fins,lin(0xd8d0be),null);M.prism(r,z1-2.2,z1,K.fins,lin(0xd8d0be),K.plain,lin(0xc9c5bb),1)}
  else if(b.k==='booth'){M.prism(r,z0,hi+.95,K.plaster,WHITE,null);M.prism(r,hi+.95,z1-.5,K.hall,GREY,null);M.prism(r,z1-.5,z1,K.plain,WHITE,K.plain,WHITE)}
  else if(b.k==='annex')M.prism(r,z0,z1,K.conc,CON,K.plain,CON);
  else{M.prism(r,z0,z1-1.3,K.hall,LIME,null);M.prism(r,z1-1.3,z1,K.hall,LIME,K.plain,lin(0xc4bba8),1)}solid(r,z1-lo)}
 mesh(M,{name:'Grand Egyptian Museum'}).name='gemMuseum';
 // ==== the plaza: obelisk on its black gate, shade roofs, walls
 const Q=new Geo(),OB=[-11537.9,-6033.4],zO=gy(...OB);
 {const [x,y]=OB,a=Math.PI/4,sd=[9.9,8.0,6.1];for(let i=0;i<3;i++){const z=zO-.4+(i?.4+i*.42:0);Q.box(x,y,a,sd[i],sd[i],z,zO+.42*(i+1),K.lime,LIME)}
  for(let s=0;s<4;s++){const b=a+s*Math.PI/2,c=Math.cos(b),d=Math.sin(b);for(let i=0;i<3;i++){const o=sd[i]+.24;Q.box(x+c*o,y+d*o,b,.26,3.6,zO+.42*i-.2,zO+.42*i+.21,K.lime,LIME)}}
  solidBox(x,y,a,10.1,10.1,1.3);const z=zO+1.26,h=4.25,B=(px,py,hx,hy,z0,z1)=>Q.box(x+Math.cos(a)*px-Math.sin(a)*py,y+Math.sin(a)*px+Math.cos(a)*py,a,hx,hy,z0,z1,K.granite,[1,1,1]);for(const sx of[-1,1])for(const sy of[-1,1]){B(sx*3.2,sy*3.2,1.05,1.05,z,z+h)}
  B(0,0,4.25,4.25,z+h,z+h+1.45);for(let s=0;s<4;s++){const b=a+s*Math.PI/2,c=Math.cos(b),d=Math.sin(b),e=(u,o,zz)=>[x+c*o-d*u,y+d*o+c*u,zz];for(const t of[-1,1])Q.face([e(t*2.15,4.25,z+h),e(t*2.15,4.25,z+h-.9),e(t*1.25,4.25,z+h)],K.granite,[1,1,1],[[0,0],[0,.9],[.9,0]]),Q.face([e(t*2.15,4.25,z+h-.9),e(t*2.15,2.2,z+h-.9),e(t*1.25,2.2,z+h),e(t*1.25,4.25,z+h)],K.granite,[1,1,1],[[0,0],[2,0],[2,1],[0,1]])}
  const zb=z+h+1.45,ht=14.5,w0=1.02,w1=.70,C=(w,s,zz)=>{const b=a+s*Math.PI/2;return[x+Math.cos(b)*w-Math.sin(b)*w,y+Math.sin(b)*w+Math.cos(b)*w,zz]};Q.box(x,y,a,1.35,1.35,zb-.02,zb+.16,K.metal,lin(0xc9a765));
  for(let s=0;s<4;s++){const A=C(w0,s-1,zb),B2=C(w0,s,zb),A1=C(w1,s-1,zb+ht),B1=C(w1,s,zb+ht);Q.face([A,B2,B1,A1],K.obel,[1,1,1],[[-w0,0],[w0,0],[w1,ht],[-w1,ht]]);Q.face([A1,B1,[x,y,zb+ht+1.9]],K.obel,[1,1,1],[[-.3,ht],[.3,ht],[0,ht+1.9]])}
  emit.push({x,y:zO+4,z:-y,h:4,r:16,c:[7,4.6,2]},{x:x+5,y:zO+1.5,z:-y+5,h:1.5,r:14,c:[14,9,4]})}
 for(const [x,y,a,l,w] of D.perg){const z=gy(x,y),s=Math.sin(a),c=Math.cos(a),n=Math.round(l/3.2),P=(u,v)=>[x+u*c-v*s,y+u*s+v*c];for(let i=0;i<=n;i++){const u=(i/n-.5)*(l-.4);for(const v of[-w/2+.15,w/2-.15]){const p=P(u,v);Q.box(p[0],p[1],a,.09,.12,z-.2,z+3.05,K.plain,LIME)}const p=P(u,0);Q.box(p[0],p[1],a,.07,w/2,z+3.05,z+3.25,K.plain,LIME)}
  for(const v of[-w/2+.15,w/2-.15]){const p=P(0,v);Q.box(p[0],p[1],a,l/2,.09,z+2.92,z+3.08,K.plain,LIME)}{const p=[P(-l/2,-w/2),P(l/2,-w/2),P(l/2,w/2),P(-l/2,w/2)].map(q=>[...q,z+3.3]);Q.face(p,K.slat,lin(0xc6bba6),[[0,0],[l,0],[l,w],[0,w]])}
  for(let i=0;i<n;i+=3){const u=((i+1.5)/n-.5)*l,p=P(u,.2);Q.box(p[0],p[1],a,2.1,.32,z-.1,z+.46,K.lime,LIME);const e=P(u,.2-.34);Q.box(e[0],e[1],a,2.1,.012,z+.02,z+.09,K.lamp,WARM);solidBox(p[0],p[1],a,2.1,.34,.5)}for(let u=-l/2+6;u<l/2;u+=13){const p=P(u,0);emit.push({x:p[0],y:z+2.6,z:-p[1],h:2.6,r:9,c:[9,6,2.6]})}}
 for(const [h,t,k,p] of D.wall){for(let i=0;i+3<p.length;i+=2){const l=Math.hypot(p[i+2]-p[i],p[i+3]-p[i+1]),n=Math.ceil(l/6),a=Math.atan2(p[i+3]-p[i+1],p[i+2]-p[i]);for(let j=0;j<n;j++){const u=(j+.5)/n,x=mix(p[i],p[i+2],u),y=mix(p[i+1],p[i+3],u),d=l/n/2,z0=Math.min(gy(x-Math.cos(a)*d,y-Math.sin(a)*d),gy(x+Math.cos(a)*d,y+Math.sin(a)*d)),z=gy(x,y);const ca=Math.cos(a),sa=Math.sin(a),e=(s,o)=>[x+ca*d*s-sa*o,y+sa*d*s+ca*o],zz=s=>gy(x+ca*d*s,y+sa*d*s)+h,kk=k?K.conc:K.lime,cc=k?CON:LIME,b0=z0-.5,u0=j*l/n,u1=u0+l/n;for(const f of[-1,1]){const A=e(-1,f*t/2),B=e(1,f*t/2);Q.face([[...A,b0],[...B,b0],[...B,zz(1)],[...A,zz(-1)]],kk,cc,[[u0,0],[u1,0],[u1,h],[u0,h]]);const C=e(f,-t/2),E=e(f,t/2);Q.face([[...C,b0],[...E,b0],[...E,zz(f)],[...C,zz(f)]],kk,cc,[[0,0],[t,0],[t,h],[0,h]])}Q.face([[...e(-1,-t/2),zz(-1)],[...e(1,-t/2),zz(1)],[...e(1,t/2),zz(1)],[...e(-1,t/2),zz(-1)]],kk,cc,[[u0,0],[u1,0],[u1,t],[u0,t]])}const x=(p[i]+p[i+2])/2,y=(p[i+1]+p[i+3])/2;solidBox(x,y,a,l/2,Math.max(.45,t/2),h)}}
 for(const r of D.pool){solid(r,.35);const x=(r[0]+r[4])/2,y=(r[1]+r[5])/2;for(let i=0;i<r.length;i+=2){const j=(i+2)%r.length,a=Math.atan2(r[j+1]-r[i+1],r[j]-r[i]),l=Math.hypot(r[j]-r[i],r[j+1]-r[i+1]);if(l<.3)continue;const cx=(r[i]+r[j])/2+Math.sin(a)*.2,cy=(r[i+1]+r[j+1])/2-Math.cos(a)*.2;Q.box(cx,cy,a,l/2+.35,.2,gy(cx,cy)-.2,gy(cx,cy)+.2,K.lime,LIME)}}
 for(let i=0;i<D.bench.length;i+=3){const [x,y,a]=D.bench.slice(i,i+3),z=gy(x,y);Q.box(x,y,a,1.25,.3,z-.1,z+.45,K.lime,LIME);solidBox(x,y,a,1.25,.32,.5)}
 // cloth banners in plain wine red, direction posts, posts across the gates
 const POST=[];const post=(x,y,h,r,c=STEEL,e=0)=>{const z=gy(x,y);Q.box(x,y,0,r,r,z-.2,z+h,K.metal,c);POST.push([x,y,r+.05])};
 for(const [x,y] of[[-11528,-6012],[-11517,-6022],[-11516,-6044],[-11527,-6055],[-11559,-6022],[-11559,-6045],[-11488,-6034],[-11480,-6043],[-11500,-6020]]){const z=gy(x,y);post(x,y,6.4,.07,BLACK);Q.box(x+.55,y,0,.45,.015,z+1.7,z+6.2,K.cloth,lin(0x7d3b46))}
 for(const [x,y,a] of[[-11604,-6052,.6],[-11671,-6022,.2],[-11478,-6076,.8],[-11447,-6133,.8],[-11733,-5940,-.4],[-11829,-5746,.3],[-11500,-6236,.9]]){const z=gy(x,y);Q.box(x,y,a,.42,.06,z-.1,z+2.3,K.metal,BLACK);Q.box(x,y,a,.34,.07,z+1.35,z+2.12,K.lamp,[.16,.15,.13]);solidBox(x,y,a,.45,.25,2.3)}
 for(const [x0,y0,x1,y1] of[[-11490.5,-6020.8,-11481.7,-6031],[-11946,-5728,-11941.5,-5720],[-11382,-6109.5,-11372,-6120]])for(let i=1;i<5;i++){const x=mix(x0,x1,i/5),y=mix(y0,y1,i/5),z=gy(x,y);Q.box(x,y,.7,.10,.10,z-.1,z+.8,K.metal,STEEL);Q.box(x,y,.7,.105,.105,z+.66,z+.72,K.lamp,WARM);POST.push([x,y,.16])}
 mesh(Q,{far:phone?700:2600}).name='gemPlaza';
 // ---- fence round the grounds
 {const N=new Geo();for(const p of D.fence)for(let i=0;i+3<p.length;i+=2){const l=Math.hypot(p[i+2]-p[i],p[i+3]-p[i+1]),n=Math.ceil(l/12),a=Math.atan2(p[i+3]-p[i+1],p[i+2]-p[i]);for(let j=0;j<n;j++){const A=[mix(p[i],p[i+2],j/n),mix(p[i+1],p[i+3],j/n)],B=[mix(p[i],p[i+2],(j+1)/n),mix(p[i+1],p[i+3],(j+1)/n)],za=gy(...A),zb=gy(...B),u=j/n*l,v=(j+1)/n*l,C=lin(0x9aa0a1);const o=[[...A,za+.3],[...B,zb+.3],[...B,zb+3.2],[...A,za+3.2]],e=[.0,.0,1,1],uv=[[u,0],[v,0],[v,2.9],[u,2.9]],dx=B[0]-A[0],dy=B[1]-A[1],q=Math.hypot(dx,dy),nn=[dy/q,-dx/q,0],ix=o.map((P,k)=>N.v(P,nn,C,K.bars,uv[k][0],uv[k][1],e[k]));N.tri(ix[0],ix[1],ix[2]);N.tri(ix[0],ix[2],ix[3]);N.box((A[0]+B[0])/2,(A[1]+B[1])/2,a,q/2,.16,Math.min(za,zb)-.3,(za+zb)/2+.34,K.conc,CON)}solidBox((p[i]+p[i+2])/2,(p[i+1]+p[i+3])/2,a,l/2,.55,3.2)}mesh(N,{far:ri(phone,500,1500),cast:false}).name='gemFence'}
 // ---- clipped hedges along the terraces and low planting in the beds
 {const N=new Geo(),C=lin(0x4f6b2a);for(const [x0,y0,x1,y1] of D.hedge){const l=Math.hypot(x1-x0,y1-y0),n=Math.ceil(l/6),a=Math.atan2(y1-y0,x1-x0);for(let i=0;i<n;i++){const t=(i+.5)/n,x=mix(x0,x1,t),y=mix(y0,y1,t),h=.72+.14*hs(x,y);N.box(x,y,a,l/n/2,.38,gy(x,y)-.5,gy(x,y)+h,K.leaf,C)}}
  let k=0;for(const r of D.bed){let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(let i=0;i<r.length;i+=2){x0=Math.min(x0,r[i]);x1=Math.max(x1,r[i]);y0=Math.min(y0,r[i+1]);y1=Math.max(y1,r[i+1])}const st=phone?2.1:1.25,cc=hs(++k,5)<.5?lin(0x55702f):lin(0x5a464c);for(let x=x0;x<x1;x+=st)for(let y=y0;y<y1;y+=st){const X=x+(hs(x,y)-.5)*st,Y=y+(hs(y,x)-.5)*st;if(!inR(r,X,Y)||hs(X,Y)<.18)continue;const z=gy(X,Y),R=.34+.3*hs(X,Y+3),h=.28+.34*hs(X+1,Y),c=cc.map(v=>v*(.7+.6*hs(X,Y+9))),o=[];for(let i=0;i<5;i++){const b=i/5*TAU+X;o.push([X+Math.cos(b)*R,Y+Math.sin(b)*R,z+h*.55])}for(let i=0;i<5;i++){const p=o[i],q=o[(i+1)%5];N.face([[X,Y,z+h],p,q],K.leaf,c,[[0,0],[.3,.4],[.5,.1]]);N.face([p,[p[0],p[1],z-.05],[q[0],q[1],z-.05],q],K.leaf,c.map(v=>v*.6),[[0,.3],[0,0],[.4,0],[.4,.3]])}}}
  if(!api.planted)mesh(N,{far:phone?160:420}).name='gemPlanting'}
 // ==== the footbridge to the pyramids
 {const p=D.prom,N=new Geo(),n=p.length/3,hw=7.4,pts=[];let run=0;for(let i=0;i<n;i++){const j=Math.max(0,i-1),k=Math.min(n-1,i+1),dx=p[k*3]-p[j*3],dy=p[k*3+1]-p[j*3+1],l=Math.hypot(dx,dy);if(i)run+=Math.hypot(p[i*3]-p[i*3-3],p[i*3+1]-p[i*3-2]);let mt=1;if(i&&i<n-1){const ex=p[i*3]-p[j*3],ey=p[i*3+1]-p[j*3+1],el=Math.hypot(ex,ey);mt=Math.min(1.5,1/Math.max(.5,Math.abs((ex*dx+ey*dy)/el/l)))}
   const x=p[i*3],y=p[i*3+1],z=Math.max(p[i*3+2],gy(x,y)+.12),sx=-dy/l*mt,sy=dx/l*mt;pts.push({x,y,z,L:[x+sx*hw,y+sy*hw],R:[x-sx*hw,y-sy*hw],u:run})}
  const PV=lin(0xc9c0ae),end=run-155;for(let i=0;i+1<n;i++){const a=pts[i],b=pts[i+1],ramp=(a.u+b.u)/2>run-118;N.face([[...a.R,a.z],[...b.R,b.z],[...b.L,b.z],[...a.L,a.z]].reverse(),K.lime,PV,[[a.u,-hw],[b.u,-hw],[b.u,hw],[a.u,hw]].reverse());
   for(const s of['L','R']){const A=a[s],B=b[s],f=s==='L'?0:1,fl=q=>f?q:[...q].reverse(),lz=q=>gy(q[0],q[1])-.6,za=ramp?Math.min(a.z-.9,lz(A)):a.z-1.35,zb=ramp?Math.min(b.z-.9,lz(B)):b.z-1.35;N.face(fl([[...A,za],[...B,zb],[...B,b.z+.16],[...A,a.z+.16]]),K.white,WHITE,fl([[a.u,0],[b.u,0],[b.u,1.5],[a.u,1.5]]),.4);
    if(ramp){const t=u=>1.15+2.3*Math.sin(Math.min(1,Math.max(0,(run-u)/108))*Math.PI*.62),ha=t(a.u),hb=t(b.u),ix=(a[s][0]-(f?a.L:a.R)[0])/14.8*.45,iy=(a[s][1]-(f?a.L:a.R)[1])/14.8*.45;for(const o of[0,1])N.face(fl([[A[0]-ix*o,A[1]-iy*o,a.z],[B[0]-ix*o,B[1]-iy*o,b.z],[B[0]-ix*o,B[1]-iy*o,b.z+hb],[A[0]-ix*o,A[1]-iy*o,a.z+ha]]),K.white,WHITE,fl([[a.u,0],[b.u,0],[b.u,hb],[a.u,ha]]),1);N.face([[A[0],A[1],a.z+ha],[B[0],B[1],b.z+hb],[B[0]-ix,B[1]-iy,b.z+hb],[A[0]-ix,A[1]-iy,a.z+ha]],K.white,WHITE,[[0,0],[1,0],[1,1],[0,1]])}
    else{const o=[[...A,a.z+.16],[...B,b.z+.16],[...B,b.z+1.32],[...A,a.z+1.32]],e=[0,0,1,1],uv=[[a.u,0],[b.u,0],[b.u,1.16],[a.u,1.16]],dx=B[0]-A[0],dy=B[1]-A[1],q=Math.hypot(dx,dy)||1,nn=[dy/q,-dx/q,0],ix=o.map((P,k)=>N.v(P,nn,BLACK,K.rail,uv[k][0],uv[k][1],e[k]));N.tri(ix[0],ix[1],ix[2]);N.tri(ix[0],ix[2],ix[3])}}
   if(!ramp)N.face([[...a.R,a.z-1.35],[...b.R,b.z-1.35],[...b.L,b.z-1.35],[...a.L,a.z-1.35]],K.conc,CON,[[a.u,0],[b.u,0],[b.u,15],[a.u,15]]);
   world.bridges?.seg(a.x,a.y,a.z,b.x,b.y,b.z,hw-.1)}
  for(let i=0;i<D.pier.length;i+=4){const [x,y,z,a]=D.pier.slice(i,i+4);N.box(x,y,a,.6,3.4,gy(x,y)-1,z-1.3,K.conc,CON);world.bridges?.pier(x,y,Math.cos(a),Math.sin(a),.6,3.4)}
  // two open steel pyramids where the ramp reaches the deck
  const near=u=>{let i=0;while(i<n-2&&pts[i+1].u<u)i++;const a=pts[i],b=pts[i+1],t=(u-a.u)/(b.u-a.u||1);return{x:mix(a.x,b.x,t),y:mix(a.y,b.y,t),z:mix(a.z,b.z,t),L:[mix(a.L[0],b.L[0],t),mix(a.L[1],b.L[1],t)],R:[mix(a.R[0],b.R[0],t),mix(a.R[1],b.R[1],t)]}};
  for(const s of['L','R']){const c=near(run-126),o=c[s],k=1.28,x=c.x+(o[0]-c.x)*k,y=c.y+(o[1]-c.y)*k,z=c.z-1,X=[x,y,c.z+9.5],B=[0,1,2,3].map(i=>[x+[-1,1,1,-1][i]*2.6,y+[-1,-1,1,1][i]*2.6,gy(x,y)-.2]);for(let i=0;i<4;i++){N.bar(B[i],X,.11,K.metal,BLACK);for(const t of[.35,.62]){const a=B[i].map((v,j)=>mix(v,X[j],t)),b=B[(i+1)%4].map((v,j)=>mix(v,X[j],t)),q=B[(i+1)%4].map((v,j)=>mix(v,X[j],t-.3));N.bar(a,b,.07,K.metal,BLACK);N.bar(a,q,.05,K.metal,BLACK)}}}
  for(let u=20;u<run-20;u+=34){const c=near(u),s=(u/34|0)%2?'L':'R',x=mix(c.x,c[s][0],.93),y=mix(c.y,c[s][1],.93);N.box(x,y,0,.07,.07,c.z,c.z+5.2,K.metal,GREY);N.box(x,y,.5,.38,.38,c.z,c.z+.35,K.conc,CON);N.box(x,y,.5,.13,.13,c.z+5.05,c.z+5.22,K.lamp,WARM);N.box(x,y,.3,.16,.12,c.z+2.6,c.z+3.1,K.metal,GREY);emit.push({x,y:c.z+5,z:-y,h:5,r:15,c:[13,9.5,5.5]})}
  const m=mesh(N,{far:phone?1500:4200,name:'Walkway to the pyramids'});m.name='gemBridge';api.near=near;api.promLen=run}
 // ==== repeated things
 const inst=(g,list,o={})=>{const m=new T.InstancedMesh(g.geo?g.geo():g,o.mat||mat,list.length),X=new T.Matrix4,q=new T.Quaternion,up=new T.Vector3(0,1,0);list.forEach(([x,y,z,a,s=1],i)=>{X.compose(new T.Vector3(x,z,-y),q.setFromAxisAngle(up,a),new T.Vector3(s,s,s));m.setMatrixAt(i,X)});m.computeBoundingSphere();m.renderOrder=22;m.castShadow=o.cast!==false;m.receiveShadow=true;m.name=o.name||'';G.add(m);detail.push({m,r:o.far||400});return m};
 const imat=api.imat=shade(new T.MeshStandardMaterial({roughness:.7,side:T.DoubleSide}),VH,VB+'vP=(instanceMatrix*vec4(transformed,1.)).xyz;',FH,FB,FE);
 {const a=[],b=[];for(let i=0;i<D.lamp.length;i+=3){const [x,y,k]=D.lamp.slice(i,i+3),z=gy(x,y);(k?b:a).push([x,y,z,k?.9:hs(x,y)*6.28]);POST.push([x,y,.2]);emit.push({x,y:z+(k?8.6:6.6),z:-y,h:k?8.6:6.6,r:k?20:17,c:k?[30,23,14]:[19,13.5,7]})}
  const g=new Geo();g.box(0,0,0,.24,.24,-.3,.12,K.conc,CON);g.box(0,0,0,.075,.075,0,7.2,K.metal,GREY);for(const [s,h] of[[1,7.05],[-1,7.05],[1,6.55],[-1,6.55]]){g.box(s*.24,0,.0,.15,.11,h-.12,h+.12,K.metal,BLACK);g.box(s*.24,-.115,0,.12,.008,h-.09,h+.09,K.lamp,WARM)}
  const t=new Geo();t.box(0,0,0,.22,.22,-.3,.2,K.conc,CON);t.bar([0,0,0],[0,0,9],.09,K.metal,GREY,0,.055);for(const s of[-1,1]){t.bar([0,0,8.8],[s*1.5,0,9.25],.045,K.metal,GREY);t.box(s*1.7,0,0,.36,.12,9.2,9.3,K.metal,GREY);t.box(s*1.7,0,0,.3,.09,9.17,9.2,K.lamp,WARM)}
  if(a.length)inst(g,a,{mat:imat,far:phone?260:800,name:'gemLamps'});if(b.length)inst(t,b,{mat:imat,far:phone?320:1000,name:'gemLamps2'})}
 // electric carts: white roof, two benches
 {const g=new Geo(),W2=lin(0xe9e8e4),BK=lin(0x1c1d1f);g.box(0,0,0,.62,1.35,.32,.55,K.plain,W2);g.box(0,1.28,0,.6,.32,.32,.86,K.plain,W2);g.box(0,.25,0,.58,.26,.55,.82,K.plain,BK);g.box(0,.0,0,.58,.06,.8,1.25,K.plain,BK);g.box(0,-.75,0,.58,.26,.55,.82,K.plain,BK);g.box(0,-1.,0,.58,.06,.8,1.25,K.plain,BK);g.box(0,-.05,0,.66,1.42,1.93,2.0,K.plain,W2);for(const x of[-.58,.58])for(const y of[1.05,-1.25])g.bar([x,y,.6],[x,y*.95,1.95],.022,K.metal,BK);g.face([[-.56,1.12,.86],[.56,1.12,.86],[.56,.98,1.5],[-.56,.98,1.5]],K.hall,GREY,[[.3,0],[1.4,0],[1.4,1],[.3,1]]);
  for(const x of[-.56,.56])for(const y of[.95,-.95]){const o=[];for(let i=0;i<10;i++){const a=i/10*TAU;o.push([x+Math.sign(x)*.08,y+Math.cos(a)*.24,.24+Math.sin(a)*.24])}g.face(o,K.plain,BK,o.map(()=>[0,0]));for(let i=0;i<10;i++){const a=o[i],b=o[(i+1)%10],s=Math.sign(x)*.16;g.face([a,b,[b[0]-s,b[1],b[2]],[a[0]-s,a[1],a[2]]],K.plain,BK,[[0,0],[0,0],[0,0],[0,0]])}}
  const l=[];const put=(x,y,z,a)=>{l.push([x,y,z,a]);solidAt(x,y,a)},solidAt=(x,y,a)=>{if(Math.abs(gy(x,y)-0)<20)POST.push([x,y,.9])};const P=api.near(api.promLen-30),P1=api.near(api.promLen-70),h=Math.atan2(P1.y-P.y,P1.x-P.x)-Math.PI/2;for(let i=0;i<6;i++){const c=api.near(api.promLen-26-i*4.2),x=mix(c.x,c.R[0],.62),y=mix(c.y,c.R[1],.62);l.push([x,y,c.z,h])}
  for(const [x,y,a] of[[-11628,-6093,2.2],[-11632,-6088,2.2],[-11160,-6330,.8],[-11158,-6327,.8],[-11462,-6088,1.6],[-11700,-6010,2.4],[-11896,-5742,1.5]])put(x,y,gy(x,y),a);inst(g,l,{mat:imat,far:ri(phone,140,380),name:'gemCarts'});api.carts=l}
 // coaches in the coach park; cars there and in the car parks. Near the viewer the city's own parked cars take over.
 {const g=new Geo(),W2=lin(0xe6e6e3),BK=lin(0x191a1c);g.prism([-1.25,-6,1.25,-6,1.25,6,-1.25,6],.35,3.05,K.bus,W2,null);g.prism([-1.2,-5.9,1.2,-5.9,1.2,5.9,-1.2,5.9],3.05,3.25,K.plain,W2,K.plain,W2);g.box(0,-1.5,0,.95,2.4,3.25,3.45,K.plain,W2);g.face([[-1.15,6.02,1.05],[1.15,6.02,1.05],[1.15,6.02,2.8],[-1.15,6.02,2.8]],K.hall,GREY,[[.3,0],[1.1,0],[1.1,1],[.3,1]]);for(const x of[-1.12,1.12])for(const y of[3.6,-3.3])for(let i=0;i<10;i++){const a=i/10*TAU,b=(i+1)/10*TAU,s=Math.sign(x)*.15;g.face([[x+s,y,.5],[x+s,y+Math.cos(a)*.5,.5+Math.sin(a)*.5],[x+s,y+Math.cos(b)*.5,.5+Math.sin(b)*.5]],K.plain,BK,[[0,0],[0,0],[0,0]])}
  const l=[];for(let i=0;i<D.coach.length;i+=3){const [x,y,a]=D.coach.slice(i,i+3);l.push([x,y,gy(x,y)+.03,a+Math.PI]);solidBox(x,y,a,1.3,6.05,3)}inst(g,l,{mat:imat,far:ri(phone,600,2200),name:'gemCoaches'})}
 {const g=new Geo(),C=[1,1,1],BK=[.03,.03,.032];g.prism([-.84,-2.1,.84,-2.1,.84,2.1,-.84,2.1],.28,.86,K.metal,C,K.metal,C);{const b=[[-.76,-1.75],[.76,-1.75],[.76,.95],[-.76,.95]],t=[[-.62,-1.2],[.62,-1.2],[.62,.35],[-.62,.35]];for(let i=0;i<4;i++){const j=(i+1)%4;g.face([[...b[i],.86],[...b[j],.86],[...t[j],1.42],[...t[i],1.42]],K.plain,BK,[[0,0],[0,0],[0,0],[0,0]])}g.face(t.map(q=>[...q,1.43]),K.metal,C,[[0,0],[0,0],[0,0],[0,0]])}
  const l=[];for(let i=0;i<D.car.length;i+=3){const [x,y,a]=D.car.slice(i,i+3);l.push([x,y,gy(x,y)+.03,a+Math.PI])}const cm=shade(new T.MeshStandardMaterial({roughness:.4}),VH+'uniform vec3 uGc;\n',VB+'{vec4 o=instanceMatrix[3];if(distance(o.xz,uGc.xy)<uGc.z)transformed*=0.;}vP=(instanceMatrix*vec4(transformed,1.)).xyz;'+'\n#ifdef USE_INSTANCING_COLOR\nvC.rgb*=instanceColor;\n#endif\n',FH,FB,FE),m=inst(g,l,{mat:cm,far:ri(phone,700,2600),name:'gemCars'}),PC=[0xdededa,0xe2e2de,0xd8d8d4,0xb4b7b8,0xa3a7a9,0x85898b,0x35373a,0x232427,0x5e2224,0x2c3c50,0xb5aa92,0xc8c4b8].map(h=>new T.Color(h));for(let i=0;i<l.length;i++)m.setColorAt(i,PC[hs(l[i][0],l[i][1])*PC.length|0]);api.cmat=cm}
 for(const k in D.spots)spots[k]=D.spots[k].map(([x,y])=>({x,y,z:gy(x,y)}));api.posts=POST;const BD=[...D.bed,...D.pool].map(r=>{const xs=r.filter((v,i)=>i%2===0),ys=r.filter((v,i)=>i%2);return[Math.min(...xs)-.3,Math.min(...ys)-.3,Math.max(...xs)+.3,Math.max(...ys)+.3,r]});api.inBed=(x,y)=>{for(const b of BD)if(x>b[0]&&x<b[2]&&y>b[1]&&y<b[3]&&inR(b[4],x,y))return true;return false};W.mats(mat,imat,api.groundMat,api.cmat);
 api.frame=()=>{const x=cam.position.x,z=cam.position.z,d=Math.hypot(x+11650,z-6000);G.visible=d<(phone?5200:9000)+700;if(!G.visible)return;for(const o of detail){const s=o.m.isInstancedMesh?o.m.boundingSphere:o.m.geometry.boundingSphere;o.m.visible=Math.hypot(s.center.x-x,s.center.z-z)-s.radius<o.r}};W.onFrame(api.frame);built=true;W.dirty()};
// what street life needs to know: posts to walk round, and cars in the marked bays near the viewer
api.detail=(x,y,R,posts,car)=>{if(!built||Math.abs(x+11600)>R+800||Math.abs(y+6200)>R+800)return;for(const p of api.posts)if(Math.abs(p[0]-x)<R&&Math.abs(p[1]-y)<R)posts.push(p);const c=D.car,l=[];for(let i=0;i<c.length;i+=3){const d=Math.hypot(c[i]-x,c[i+1]-y);if(d<R)l.push([d,i])}l.sort((a,b)=>a[0]-b[0]);let far=R*.8;for(const [d,i] of l)if(!car(c[i],c[i+1],c[i+2])){far=Math.min(far,d);break}U.uGc.value.set(x,-y,far)};
world.lights?.add((x,z,R,out)=>{if(built)for(const e of emit)if(Math.abs(e.x-x)<R&&Math.abs(e.z-z)<R)out([e.x,e.z,e.y,e.r,e.c[0],e.c[1],e.c[2],0,0,1,0,Math.max(1.4,e.h)])});
return api}
