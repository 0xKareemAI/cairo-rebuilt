// Prepares surfaces for the graphics chip in the background, many at once. Without this the browser prepares each one
// the moment it is first drawn and stands still meanwhile: over a minute on a first visit to some Windows laptops.
// A surface that is not ready yet is simply left out of the picture until it is.
import * as T from 'three';
const PAUSE=700;// the driver goes on working for a moment after the browser calls a program done
export function initWarm(R,S,cam,ready){
 const gl=R.getContext();if(!gl.getExtension('KHR_parallel_shader_compile'))return null;
 const rt=new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType}),seen=new WeakSet,made=new Map,wait=new Map,depth=[0,1,2].map(side=>new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side})),SS=[1,0,2];let later=[],total=0,done=0;
 const key=(m,o)=>m.uuid+(o.isInstancedMesh?'i'+(o.instanceColor?1:0):'')+(o.isPoints?'p':'')+(o.isSprite?'s':'')+(o.geometry&&o.geometry.attributes.tangent?'t':'')+(o.geometry&&o.geometry.morphAttributes.position?'m':'');
 const run=(list,tone)=>{if(!list.length)return[];const n=R.info.programs.length,tm=R.toneMapping,t=R.getRenderTarget();if(!tone)R.toneMapping=T.NoToneMapping;R.setRenderTarget(tone?null:rt);try{R.compile({traverse(f){for(const o of list)f(o)},traverseVisible(){}},cam,S)}catch(e){console.error(e)}R.setRenderTarget(t);R.toneMapping=tm;return R.info.programs.slice(n)};
 const hold=(m,p)=>{const w=wait.get(m);if(w){w.push(...p);return}p=[...p];p.t=performance.now();wait.set(m,p);total++;m.visible=false};
 // a program that another surface has already asked for counts as well
 const also=(m,p)=>{const c=R.properties.get(m).currentProgram;if(c&&!p.includes(c))p.push(c);return p};
 // one mesh at a time, so each new program is known by its surface
 const prep=o=>{const g=p=>p.filter(q=>!q.isReady());for(const m of Array.isArray(o.material)?o.material:[o.material]){if(!m)continue;const was=m.visible||wait.has(m);if(!was)continue;let k=key(m,o);if(!made.has(k)){made.set(k,1);const p=g(also(m,run([Array.isArray(o.material)?Object.create(o,{material:{value:m}}):o])));if(p.length)hold(m,p)}
   if(o.castShadow){const c=o.customDepthMaterial,d=c||depth[m.shadowSide??SS[m.side]];if(c)c.side=m.shadowSide??SS[m.side];k=key(d,o);let p=made.get(k);if(!p){p=also(d,run([Object.create(o,{material:{value:d}})]));made.set(k,p)}const q=g(p);if(q.length)hold(m,q)}}};
 const shown=o=>{for(let p=o;p;p=p.parent)if(!p.visible)return false;return true};
 let idle=false,beat=0;
 const scan=()=>{S.traverse(o=>{if(!(o.isMesh||o.isPoints||o.isLine||o.isSprite)||seen.has(o)||!o.material)return;if(shown(o)){seen.add(o);prep(o)}else if(!o.userData.wq){o.userData.wq=1;later.push(o)}})};
 return{get left(){return wait.size||idle&&later.length},get hidden(){return later.length},get part(){return total?done/total:1},
  // the full-screen passes: [surface, goes straight to the screen]
  passes(q,l){for(const [m,out] of l){q.material=m;const p=run([q],out).filter(x=>!x.isReady());if(p.length)hold(m,p)}},
  scan,
  // something is about to be drawn for the first time
  see(o){o.traverse(q=>{if((q.isMesh||q.isPoints||q.isLine||q.isSprite)&&q.material&&!seen.has(q)&&shown(q)){seen.add(q);prep(q)}})},
  // asking the graphics chip how far it is makes the page wait for its answer, so while someone plays it is asked only a few times a second
  tick(){if(idle&&++beat%12)return;scan();if(wait.size){let got=0;for(const [m,p] of wait)if(performance.now()-p.t>90000||p.every(q=>q.isReady())&&performance.now()-(p.r||(p.r=performance.now()))>PAUSE){wait.delete(m);m.visible=true;done++;got=1}if(got)ready()}
   if(idle&&later.length){const t=performance.now();while(later.length&&wait.size<2&&performance.now()-t<3){const o=later.shift();if(!seen.has(o)){seen.add(o);prep(o)}}}},
  // from here on also what is still hidden, such as cars and shops, a little every frame
  rest(){idle=true}}}
