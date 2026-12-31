// Living Cairo Metro & National Railways: ENR Ramses/Giza trains, Metro Lines 1/2/3,
// concrete Line 3 viaduct (w/ BS collision), station canopies, catenary portals, and night lights.
// Self-contained ES module: zero extra dependencies beyond three.js.

// ---- Track sampling (exported for headless Node tests)
export function sampleTrack(pts, cum, s) {
  const n = pts.length;
  const maxS = cum[n - 1];
  const sc = s < 0 ? 0 : s > maxS ? maxS : s;
  let lo = 1, hi = n - 1;
  while (lo < hi) {
    const m = (lo + hi) >> 1;
    if (cum[m] < sc) lo = m + 1; else hi = m;
  }
  const a = pts[lo - 1], b = pts[lo];
  const seg = cum[lo] - cum[lo - 1] || 1;
  const t = (sc - cum[lo - 1]) / seg;
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
  const dl = Math.hypot(dx, dy) || 1;
  return {
    x: a[0] + dx * t,
    y: a[1] + dy * t,
    z: a[2] + dz * t,
    tx: dx / dl,
    ty: dy / dl,
    pitch: Math.atan2(dz, dl),
  };
}

// Timetable step for a single train along one track (exported for headless Node tests)
export function stepTrain(tr, dt, trackLen, stops) {
  const acc = 1.05, dec = 1.15, vmax = tr.vmax;
  if (tr.dwell > 0) {
    tr.dwell = Math.max(0, tr.dwell - dt);
    tr.v = 0;
    return;
  }
  // Look ahead for the next station stop
  let dStop = 1e9, stopIdx = -1;
  for (let i = 0; i < stops.length; i++) {
    const d = stops[i] - tr.s;
    if (d > 0.2 && d < dStop) { dStop = d; stopIdx = i; }
  }
  let targetV = vmax;
  if (stopIdx >= 0 && tr.lastStop !== stopIdx) {
    const vBrake = Math.sqrt(Math.max(0, 2 * dec * dStop));
    if (vBrake < targetV) targetV = vBrake;
    if (dStop < Math.max(0.8, tr.v * dt + 0.35)) {
      tr.s = stops[stopIdx];
      tr.v = 0;
      tr.dwell = tr.dwellTime;
      tr.lastStop = stopIdx;
      return;
    }
  }
  if (tr.v < targetV) tr.v = Math.min(targetV, tr.v + acc * dt);
  else tr.v = Math.max(targetV, tr.v - dec * dt);
  tr.s += tr.v * dt;
  const wrapPad = tr.tailLen + 25;
  if (tr.s > trackLen + wrapPad) {
    tr.s = -20;
    tr.lastStop = -1;
    tr.v = Math.max(2, vmax * 0.6);
  }
}

// ---- Lean procedural geometry builder (position, normal, aC Uint8 RGBA, aM Uint8 matID)
// Local car coordinates: X = width (right), Y = height (up from railhead), Z = length (+Z forward)
function MeshBuilder() {
  const p = [], n = [], c = [], m = [], ix = [];
  const pushV = (x, y, z, nx, ny, nz, col, mat, ao = 240) => {
    p.push(x, y, z);
    n.push(nx, ny, nz);
    c.push(col[0], col[1], col[2], ao);
    m.push(mat);
    return (p.length / 3) - 1;
  };
  const quad = (a, b, d, e, col, mat, ao0 = 240, ao1 = ao0) => {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    const vx = e[0] - a[0], vy = e[1] - a[1], vz = e[2] - a[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const l = Math.hypot(nx, ny, nz) || 1;
    nx /= l; ny /= l; nz /= l;
    const k = p.length / 3;
    pushV(a[0], a[1], a[2], nx, ny, nz, col, mat, ao0);
    pushV(b[0], b[1], b[2], nx, ny, nz, col, mat, ao0);
    pushV(d[0], d[1], d[2], nx, ny, nz, col, mat, ao1);
    pushV(e[0], e[1], e[2], nx, ny, nz, col, mat, ao1);
    ix.push(k, k + 1, k + 2, k, k + 2, k + 3);
  };
  const box = (cx, cy, cz, sx, sy, sz, col, mat, aoBot = 200, aoTop = 248) => {
    const hx = sx * 0.5, hy = sy * 0.5, hz = sz * 0.5;
    const x0 = cx - hx, x1 = cx + hx, y0 = cy - hy, y1 = cy + hy, z0 = cz - hz, z1 = cz + hz;
    quad([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], col, mat, aoBot, aoTop); // +Z
    quad([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], col, mat, aoBot, aoTop); // -Z
    quad([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], col, mat, aoBot, aoTop); // +X
    quad([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], col, mat, aoBot, aoTop); // -X
    quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], col, mat, aoTop, aoTop); // +Y
    quad([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], col, mat, aoBot, aoBot); // -Y
  };
  // Tapered nose/roof wedge along Z
  const prismZ = (z0, z1, y0, y1, w0b, w0t, w1b, w1t, col, mat, ao = 235) => {
    const a = [-w0b, y0, z0], b = [w0b, y0, z0], d = [w0t, y1, z0], e = [-w0t, y1, z0];
    const f = [-w1b, y0, z1], g = [w1b, y0, z1], h = [w1t, y1, z1], k = [-w1t, y1, z1];
    quad(f, g, h, k, col, mat, ao);
    quad(b, a, e, d, col, mat, ao);
    quad(g, b, d, h, col, mat, ao);
    quad(a, f, k, e, col, mat, ao);
    quad(k, h, d, e, col, mat, ao);
    quad(a, b, g, f, col, mat, 185);
  };
  const toGeo = T => {
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(new Float32Array(p), 3));
    g.setAttribute('normal', new T.BufferAttribute(new Float32Array(n), 3));
    g.setAttribute('aC', new T.BufferAttribute(new Uint8Array(c), 4, true));
    g.setAttribute('aM', new T.BufferAttribute(new Uint8Array(m), 1));
    g.setIndex(new T.BufferAttribute(p.length / 3 > 65535 ? new Uint32Array(ix) : new Uint16Array(ix), 1));
    g.computeBoundingSphere();
    return g;
  };
  return { quad, box, prismZ, toGeo };
}

// Materials: 0 paint, 1 window (night glow), 2 metal/bogie, 3 headlight, 4 concrete, 5 steel/rail, 6 taillight, 7 station glow
const COL = {
  enrRed: [184, 34, 36],
  enrWhite: [232, 228, 218],
  enrGold: [224, 174, 48],
  enrTeal: [24, 108, 122],
  m1Steel: [194, 199, 206],
  m1Orange: [212, 74, 36],
  m1Blue: [28, 72, 148],
  m2White: [228, 231, 236],
  m2Blue: [22, 68, 146],
  m2Red: [192, 42, 48],
  m3White: [238, 240, 238],
  m3Green: [16, 132, 92],
  m3Gold: [204, 176, 86],
  dark: [42, 46, 54],
  roof: [132, 136, 142],
  glass: [28, 42, 58],
  head: [255, 240, 205],
  tail: [235, 38, 32],
  conc: [168, 162, 149],
  concDk: [136, 131, 120],
  rail: [94, 90, 86],
  steel: [110, 118, 126],
  stGlow: [255, 224, 168],
};

function addBogies(mb, zOff, w = 2.15) {
  for (const s of [1, -1]) {
    const z = zOff * s;
    mb.box(0, 0.48, z, w, 0.46, 2.55, COL.dark, 2, 140, 195);
    for (const ax of [-0.85, 0.85]) mb.box(0, 0.34, z + ax, w + 0.14, 0.62, 0.62, COL.dark, 2, 120, 170);
  }
}

function addSideWindows(mb, hw, y, h, zList, wLen) {
  for (const z of zList) {
    mb.box(hw + 0.015, y, z, 0.04, h, wLen, COL.glass, 1, 220, 245);
    mb.box(-hw - 0.015, y, z, 0.04, h, wLen, COL.glass, 1, 220, 245);
  }
}

export function buildTrainGeometries(T) {
  // 1. ENR Diesel Locomotive (19.2 m)
  const loco = MeshBuilder();
  const L = 19.2, W = 2.95, hw = W * 0.5;
  addBogies(loco, 6.2);
  loco.box(0, 0.96, 0, W - 0.1, 0.38, L - 0.6, COL.dark, 2, 160, 200);
  loco.box(0, 2.32, 0, W, 2.40, L - 2.4, COL.enrWhite, 0, 210, 248);
  // Iconic ENR red/gold lower band
  loco.box(0, 1.56, 0, W + 0.04, 0.92, L - 2.2, COL.enrRed, 0, 205, 240);
  loco.box(0, 2.08, 0, W + 0.06, 0.16, L - 2.1, COL.enrGold, 0, 230, 245);
  // Tapered nose & cab ends
  loco.prismZ(L * 0.5 - 1.3, L * 0.5, 1.15, 3.35, hw, hw * 0.92, hw * 0.88, hw * 0.78, COL.enrRed, 0);
  loco.prismZ(-L * 0.5, -L * 0.5 + 1.3, 1.15, 3.35, hw * 0.88, hw * 0.78, hw, hw * 0.92, COL.enrRed, 0);
  // Sloped cab windshields + roof radiator pods
  loco.box(0, 2.86, L * 0.5 - 0.35, 2.1, 0.72, 0.16, COL.glass, 1);
  loco.box(0, 2.86, -L * 0.5 + 0.35, 2.1, 0.72, 0.16, COL.glass, 1);
  loco.prismZ(-L * 0.5 + 1.2, L * 0.5 - 1.2, 3.52, 3.92, hw, hw * 0.78, hw, hw * 0.78, COL.roof, 2);
  for (const z of [-4.0, 0, 4.0]) loco.box(0, 3.98, z, 1.55, 0.30, 2.6, COL.dark, 2);
  addSideWindows(loco, hw, 2.85, 0.72, [-6.4, -4.4, 4.4, 6.4], 1.25);
  // Front headlights & rear tail markers
  for (const sx of [-0.72, 0.72]) {
    loco.box(sx, 1.65, L * 0.5 + 0.04, 0.34, 0.24, 0.08, COL.head, 3);
    loco.box(sx, 1.65, -L * 0.5 - 0.04, 0.28, 0.20, 0.08, COL.tail, 6);
  }
  loco.box(0, 3.36, L * 0.5 - 0.12, 0.38, 0.26, 0.10, COL.head, 3);

  // 2. ENR Passenger Coach (21.6 m)
  const coach = MeshBuilder();
  const cL = 21.6;
  addBogies(coach, 7.6);
  coach.box(0, 0.94, 0, W - 0.15, 0.34, cL - 0.6, COL.dark, 2, 160, 200);
  coach.box(0, 2.30, 0, W, 2.40, cL - 0.8, COL.enrWhite, 0, 210, 248);
  coach.box(0, 1.46, 0, W + 0.04, 0.70, cL - 0.75, COL.enrTeal, 0, 205, 238);
  coach.box(0, 1.88, 0, W + 0.05, 0.14, cL - 0.75, COL.enrRed, 0, 225, 242);
  coach.prismZ(-cL * 0.5 + 0.4, cL * 0.5 - 0.4, 3.50, 3.88, hw, hw * 0.78, hw, hw * 0.78, COL.roof, 2);
  for (const z of [-6.0, 6.0]) coach.box(0, 3.92, z, 1.75, 0.24, 2.8, COL.enrWhite, 2);
  // End gangway bellows
  coach.box(0, 2.15, cL * 0.5 - 0.18, 1.35, 2.15, 0.45, COL.dark, 2);
  coach.box(0, 2.15, -cL * 0.5 + 0.18, 1.35, 2.15, 0.45, COL.dark, 2);
  addSideWindows(coach, hw, 2.55, 0.82, [-8.4, -6.5, -4.6, -2.7, -0.8, 1.1, 3.0, 4.9, 6.8, 8.7], 1.25);

  // Helper for Metro cars (M1, M2, M3)
  const buildMetro = (len, wd, bodyCol, stripe1, stripe2, raked, panto) => {
    const mb = MeshBuilder();
    const h = wd * 0.5;
    addBogies(mb, len * 0.34, wd - 0.75);
    mb.box(0, 0.90, 0, wd - 0.18, 0.30, len - 0.6, COL.dark, 2, 160, 195);
    mb.box(0, 2.22, 0, wd, 2.34, len - (raked ? 1.8 : 0.8), bodyCol, 0, 212, 248);
    mb.box(0, 1.48, 0, wd + 0.04, 0.52, len - (raked ? 1.7 : 0.7), stripe1, 0, 210, 240);
    mb.box(0, 1.80, 0, wd + 0.05, 0.15, len - (raked ? 1.65 : 0.7), stripe2, 0, 225, 245);
    mb.prismZ(-len * 0.5 + 0.6, len * 0.5 - 0.6, 3.39, 3.68, h, h * 0.80, h, h * 0.80, COL.roof, 2);
    // Roof AC pods
    for (const z of [-len * 0.25, len * 0.25]) mb.box(0, 3.72, z, 1.65, 0.22, 2.2, COL.m2White, 2);
    if (panto) {
      mb.box(0, 3.88, 0, 0.9, 0.08, 1.6, COL.steel, 5);
      mb.box(0, 4.18, 0, 1.45, 0.07, 0.18, COL.steel, 5);
    }
    // Nose & tail windshields + lights
    mb.prismZ(len * 0.5 - 0.95, len * 0.5, 1.05, 3.32, h, h * 0.88, h * (raked ? 0.80 : 0.94), h * 0.76, stripe1, 0);
    mb.prismZ(-len * 0.5, -len * 0.5 + 0.95, 1.05, 3.32, h * (raked ? 0.80 : 0.94), h * 0.76, h, h * 0.88, stripe1, 0);
    mb.box(0, 2.62, len * 0.5 - 0.18, wd * 0.72, 0.78, 0.18, COL.glass, 1);
    mb.box(0, 2.62, -len * 0.5 + 0.18, wd * 0.72, 0.78, 0.18, COL.glass, 1);
    mb.box(0, 1.46, len * 0.5 + 0.04, wd * 0.60, 0.18, 0.08, COL.head, 3);
    mb.box(0, 1.46, -len * 0.5 - 0.04, wd * 0.55, 0.16, 0.08, COL.tail, 6);
    // Side windows & door recesses
    const wins = [];
    for (let z = -len * 0.36; z <= len * 0.37; z += len * 0.12) wins.push(z);
    addSideWindows(mb, h, 2.48, 0.88, wins, 1.42);
    return mb.toGeo(T);
  };

  return {
    enrLoco: loco.toGeo(T),
    enrCoach: coach.toGeo(T),
    m1Car: buildMetro(17.4, 2.85, COL.m1Steel, COL.m1Orange, COL.m1Blue, false, true),
    m2Car: buildMetro(17.4, 2.85, COL.m2White, COL.m2Blue, COL.m2Red, false, false),
    m3Car: buildMetro(18.4, 2.90, COL.m3White, COL.m3Green, COL.m3Gold, true, false),
  };
}

// ---- Main initializer
export async function initTrains(w) {
  const { T, S, U, shade, wp, phone, gy, get, mons, BS, world } = w;
  const data = await get('rail.json');
  const tracks = data.tracks.map(t => {
    const pts = [], cum = [0];
    for (let i = 0; i < t.p.length; i += 3) pts.push([t.p[i] / 10, t.p[i + 1] / 10, t.p[i + 2] / 10]);
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    return { ...t, pts, cum, len: cum[cum.length - 1] };
  });
  const trackById = Object.fromEntries(tracks.map(t => [t.id, t]));
  const stopsByTrack = {};
  for (const t of tracks) stopsByTrack[t.id] = [];
  for (const st of data.stations) {
    for (const [tid, s] of Object.entries(st.stops || {})) {
      if (stopsByTrack[tid]) stopsByTrack[tid].push(s);
    }
  }
  for (const tid in stopsByTrack) stopsByTrack[tid].sort((a, b) => a - b);

  // ---- Shared PBR material (cars, rails, viaduct, canopies, lights)
  const makeMat = inst => {
    const VH = 'attribute vec4 aC;attribute float aM;varying vec4 vC;varying float vM;\n';
    const VB = inst
      ? 'vC=aC;vM=aM;vP=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;'
      : 'vC=aC;vM=aM;' + wp;
    const FH = 'varying vec4 vC;varying float vM;float gE=0.;vec3 gEc=vec3(0.);\n';
    const FB = `int m=int(vM+.5);vec3 c=vC.rgb;float n=ns(vP.xz*.55+vP.y*.3);
      if(m==0){c*=.94+.08*n;gR=.42;gM=.18;}
      else if(m==1){gR=.12;gM=.35;gE=uNight*1.45;gEc=vec3(1.,.78,.44);}
      else if(m==2){c*=.90+.12*n;gR=.38;gM=.55;}
      else if(m==3){gR=.2;gM=0.;gE=.35+uNight*3.2;gEc=vec3(1.,.92,.75);}
      else if(m==4){c*=.84+.24*n;c=mix(c,vec3(.34,.28,.20),smoothstep(2.2,0.,vP.y)*.28);gR=.92;gM=0.;}
      else if(m==5){c*=.88+.18*n;gR=.48;gM=.45;}
      else if(m==6){gR=.2;gM=0.;gE=.25+uNight*2.2;gEc=vec3(1.,.12,.08);}
      else{gR=.25;gM=0.;gE=.10+uNight*2.4;gEc=vec3(1.,.80,.48);}
      diffuseColor.rgb=c*mix(.52,1.,vC.a);`;
    const FE = 'if(gE>0.)totalEmissiveRadiance+=gEc*gE;';
    return shade(new T.MeshStandardMaterial({ roughness: 0.5, metalness: 0.15 }), VH, VB, FH, FB, FE);
  };
  const matStatic = makeMat(false);
  const matInst = makeMat(true);

  // ---- Static rail geometry: ballast + dual steel rails + Line 3 viaduct + station canopies
  const st = MeshBuilder();
  const addStrip = (pts, hw, h0, h1, col, mat) => {
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i];
      const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy);
      if (l < 0.05) continue;
      const nx = -dy / l, ny = dx / l;
      const A = (o, h) => [a[0] + nx * o, a[2] + h, -(a[1] + ny * o)];
      const B = (o, h) => [b[0] + nx * o, b[2] + h, -(b[1] + ny * o)];
      st.quad(A(-hw, h1), A(hw, h1), B(hw, h1), B(-hw, h1), col, mat);
      if (h1 > h0) {
        st.quad(A(hw, h0), B(hw, h0), B(hw, h1), A(hw, h1), col, mat, 190, 235);
        st.quad(B(-hw, h0), A(-hw, h0), A(-hw, h1), B(-hw, h1), col, mat, 190, 235);
        st.quad(B(-hw, h0), B(hw, h0), A(hw, h0), A(-hw, h0), col, mat, 165);
      }
    }
  };

  for (const t of tracks) {
    // Trackbed ribbon + dual standard-gauge (1.435 m) steel rails
    addStrip(t.pts, 1.35, -0.14, 0.0, COL.concDk, 4);
    for (const s of [-0.72, 0.72]) {
      const off = t.pts.map((p, i) => {
        const a = t.pts[Math.max(0, i - 1)], b = t.pts[Math.min(t.pts.length - 1, i + 1)];
        const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1;
        return [p[0] - dy / l * s, p[1] + dx / l * s, p[2]];
      });
      addStrip(off, 0.07, 0.0, 0.14, COL.rail, 5);
    }
  }

  // Cairo Metro Line 3 Concrete Box-Girder Viaduct + Tapered Piers + BS collision
  const vPts = [];
  for (let i = 0; i < data.viaduct.length; i += 3) {
    vPts.push([data.viaduct[i] / 10, data.viaduct[i + 1] / 10, data.viaduct[i + 2] / 10]);
  }
  const vCum = [0];
  for (let i = 1; i < vPts.length; i++) vCum.push(vCum[i - 1] + Math.hypot(vPts[i][0] - vPts[i - 1][0], vPts[i][1] - vPts[i - 1][1]));
  if (vPts.length >= 2) {
    addStrip(vPts, 4.9, -1.6, -0.12, COL.conc, 4);
    // Side acoustic parapets
    for (const sd of [-1, 1]) {
      const par = vPts.map((p, i) => {
        const a = vPts[Math.max(0, i - 1)], b = vPts[Math.min(vPts.length - 1, i + 1)];
        const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1;
        return [p[0] - dy / l * sd * 4.75, p[1] + dx / l * sd * 4.75, p[2]];
      });
      addStrip(par, 0.22, -0.12, 1.05, COL.conc, 4);
    }
    // Register viaduct segments in BS so kite flies cleanly over/under box girder
    for (let i = 1; i < vPts.length; i++) {
      const a = vPts[i - 1], b = vPts[i];
      BS?.deckSeg?.(a[0], a[1], a[2] - 0.12, a[2] - 1.6, b[0], b[1], b[2] - 0.12, b[2] - 1.6, 4.9, 4.9, 4.9, 4.9, 0);
    }
    // Concrete piers every 28 m
    const pierStep = 28;
    for (let s = 14; s < vCum[vCum.length - 1] - 10; s += pierStep) {
      const q = sampleTrack(vPts, vCum, s);
      const gz = gy(q.x, q.y) - 0.5;
      const hTop = q.z - 1.6;
      if (hTop - gz < 2.0) continue;
      // Rotate local pier around Y to align with viaduct
      const nx = -q.ty, ny = q.tx;
      const mkBox = (ox, hw, hl, y0, y1, col) => {
        const cx = q.x + nx * ox, cy = q.y + ny * ox;
        const c = (u, v, y) => [cx + nx * u * hw + q.tx * v * hl, y, -(cy + ny * u * hw + q.ty * v * hl)];
        st.quad(c(-1, 1, y0), c(1, 1, y0), c(1, 1, y1), c(-1, 1, y1), col, 4, 185, 235);
        st.quad(c(1, -1, y0), c(-1, -1, y0), c(-1, -1, y1), c(1, -1, y1), col, 4, 185, 235);
        st.quad(c(1, 1, y0), c(1, -1, y0), c(1, -1, y1), c(1, 1, y1), col, 4, 185, 235);
        st.quad(c(-1, -1, y0), c(-1, 1, y0), c(-1, 1, y1), c(-1, -1, y1), col, 4, 185, 235);
        st.quad(c(-1, 1, y1), c(1, 1, y1), c(1, -1, y1), c(-1, -1, y1), col, 4, 240);
      };
      mkBox(0, 1.35, 0.85, gz, hTop - 0.9, COL.concDk);
      mkBox(0, 3.85, 1.05, hTop - 0.9, hTop, COL.conc);
      BS?.pier?.(q.x, q.y, q.tx, q.ty, 0.95, 1.45, gz, hTop);
    }
  }

  // Station platform canopies (elevated M3 + surface M1/M2; skip Ramses & Giza main)
  const addStation = s => {
    const ux = Math.sin(s.a), uy = -Math.cos(s.a); // along track (map coords)
    const nx = -uy, ny = ux;
    const len = s.elev ? 110 : 94;
    const hl = len * 0.5;
    const platOff = s.elev ? 4.4 : 4.2;
    const c = (u, v, y) => [s.x + nx * u + ux * v, s.z + y, -(s.y + ny * u + uy * v)];
    const rBox = (u0, u1, v0, v1, y0, y1, col, mat) => {
      st.quad(c(u0, v1, y0), c(u1, v1, y0), c(u1, v1, y1), c(u0, v1, y1), col, mat);
      st.quad(c(u1, v0, y0), c(u0, v0, y0), c(u0, v0, y1), c(u1, v0, y1), col, mat);
      st.quad(c(u1, v1, y0), c(u1, v0, y0), c(u1, v0, y1), c(u1, v1, y1), col, mat);
      st.quad(c(u0, v0, y0), c(u0, v1, y0), c(u0, v1, y1), c(u0, v0, y1), col, mat);
      st.quad(c(u0, v1, y1), c(u1, v1, y1), c(u1, v0, y1), c(u0, v0, y1), col, mat);
      st.quad(c(u0, v0, y0), c(u1, v0, y0), c(u1, v1, y0), c(u0, v1, y0), col, mat, 175);
    };
    const roofCol = s.line === 'M3' ? COL.m3Green : s.line === 'M2' ? COL.m2Blue : COL.m1Orange;
    for (const sd of [-1, 1]) {
      const uA = sd * (platOff - 1.5), uB = sd * (platOff + 1.5);
      const u0 = Math.min(uA, uB), u1 = Math.max(uA, uB);
      // Raised concrete platform
      rBox(u0, u1, -hl, hl, -0.1, 1.05, COL.conc, 4);
      // Steel canopy deck + coloured fascia trim
      rBox(u0 - 0.3, u1 + 0.3, -hl + 2, hl - 2, 4.35, 4.65, s.elev ? COL.m3White : COL.conc, 5);
      rBox(sd > 0 ? u1 + 0.25 : u0 - 0.45, sd > 0 ? u1 + 0.45 : u0 - 0.25, -hl + 2, hl - 2, 4.25, 4.78, roofCol, 0);
      // Warm night light strip underneath canopy
      rBox(sd * platOff - 0.22, sd * platOff + 0.22, -hl + 8, hl - 8, 4.26, 4.35, COL.stGlow, 7);
      // Support columns
      for (let v = -hl + 10; v <= hl - 10; v += 20) {
        rBox(sd * platOff - 0.16, sd * platOff + 0.16, v - 0.16, v + 0.16, 1.05, 4.35, COL.steel, 5);
      }
    }
    if (s.elev) {
      // Cross-head beam connecting M3 canopy roof across twin tracks
      rBox(-platOff - 1.7, platOff + 1.7, -hl + 2, hl - 2, 5.15, 5.45, COL.m3White, 5);
      for (const v of [-hl + 18, 0, hl - 18]) rBox(-platOff - 1.6, platOff + 1.6, v - 0.3, v + 0.3, 4.65, 5.15, COL.steel, 5);
    }
  };
  for (const s of data.stations) if (s.canopy) addStation(s);

  const staticGeo = st.toGeo(T);
  const staticMesh = new T.Mesh(staticGeo, matStatic);
  staticMesh.receiveShadow = true;
  staticMesh.castShadow = !phone;
  staticMesh.renderOrder = 18;
  staticMesh.name = 'rail_infrastructure';
  staticMesh.userData.name = 'Cairo Metro Line 3 Viaduct';
  S.add(staticMesh);
  mons.push(staticMesh);

  // ---- M1 overhead catenary portals (desktop only)
  let catMesh = null;
  if (!phone && trackById.M1_S && trackById.M1_N) {
    const cm = MeshBuilder();
    cm.box(-4.2, 3.0, 0, 0.22, 6.0, 0.22, COL.steel, 5);
    cm.box(4.2, 3.0, 0, 0.22, 6.0, 0.22, COL.steel, 5);
    cm.box(0, 5.85, 0, 8.7, 0.22, 0.22, COL.steel, 5);
    const m1s = trackById.M1_S;
    const nCat = Math.floor(m1s.len / 48);
    catMesh = new T.InstancedMesh(cm.toGeo(T), matInst, Math.max(1, nCat));
    catMesh.count = 0;
    const M4 = new T.Matrix4(), Q4 = new T.Quaternion(), UP = new T.Vector3(0, 1, 0), V = new T.Vector3(), ONE = new T.Vector3(1, 1, 1);
    for (let s = 24; s < m1s.len - 24 && catMesh.count < nCat; s += 48) {
      const q = sampleTrack(m1s.pts, m1s.cum, s);
      const yaw = Math.atan2(q.tx, -q.ty);
      Q4.setFromAxisAngle(UP, yaw);
      // Offset ~2.1 m left toward track centerline
      M4.compose(V.set(q.x - q.ty * 2.1, q.z - 0.14, -(q.y + q.tx * 2.1)), Q4, ONE);
      catMesh.setMatrixAt(catMesh.count++, M4);
    }
    catMesh.instanceMatrix.needsUpdate = true;
    catMesh.computeBoundingSphere();
    catMesh.renderOrder = 19;
    S.add(catMesh);
  }

  // ---- Build articulated train fleet (InstancedMesh per car archetype)
  const geos = buildTrainGeometries(T);
  const fleet = [];
  const addConsist = (tid, arch, carLen, count, s0, vmax, dwellTime) => {
    const trk = trackById[tid];
    if (!trk) return;
    const cars = [];
    for (let i = 0; i < count; i++) {
      cars.push({ kind: i === 0 && arch === 'ENR' ? 'enrLoco' : arch === 'ENR' ? 'enrCoach' : arch, off: i * (carLen + 0.55) + carLen * 0.5, len: carLen });
    }
    fleet.push({
      tid, trk, stops: stopsByTrack[tid] || [],
      s: s0 % Math.max(1, trk.len), v: vmax * 0.7, vmax, dwell: 0, dwellTime, lastStop: -1,
      tailLen: count * (carLen + 0.55), cars,
      name: trk.line === 'M1' ? 'Cairo Metro Line 1' : trk.line === 'M2' ? 'Cairo Metro Line 2'
        : trk.line === 'M3' ? 'Cairo Metro Line 3' : 'Egyptian National Railways',
    });
  };

  // ENR Ramses (slow scenic arrivals right inside Ramses vaulted shed)
  addConsist('ENR_R_E', 'ENR', 21.6, 5, 420, 10, 16);
  if (!phone) addConsist('ENR_R_W', 'ENR', 21.6, 5, 190, 10, 16);
  // ENR Giza Upper Egypt mainline
  const egCount = phone ? 2 : 4;
  for (let i = 0; i < egCount; i++) {
    addConsist(i % 2 === 0 ? 'ENR_G_N' : 'ENR_G_S', 'ENR', 21.6, 6, (i * 5800 + 1200) % 11600, 20, 14);
  }
  // Metro Line 1 (surface, 5-car consists)
  const m1Count = phone ? 3 : 6;
  for (let i = 0; i < m1Count; i++) {
    addConsist(i % 2 === 0 ? 'M1_S' : 'M1_N', 'm1Car', 17.4, 5, (i * 2750 + 600) % 8500, 18, 10);
  }
  // Metro Line 2 (surface + bridge, 5-car consists)
  const m2Count = phone ? 2 : 4;
  for (let i = 0; i < m2Count; i++) {
    addConsist(i % 2 === 0 ? 'M2_S' : 'M2_N', 'm2Car', 17.4, 5, (i * 2650 + 400) % 5700, 18, 10);
  }
  // Metro Line 3 (elevated viaduct, 4-car modern emerald consists)
  addConsist('M3_S', 'm3Car', 18.4, 4, 280, 17, 12);
  addConsist('M3_N', 'm3Car', 18.4, 4, 240, 17, 12);

  // Allocate one InstancedMesh per car archetype
  const counts = { enrLoco: 0, enrCoach: 0, m1Car: 0, m2Car: 0, m3Car: 0 };
  for (const tr of fleet) for (const c of tr.cars) counts[c.kind]++;
  const meshes = {};
  const labelFor = {
    enrLoco: 'Egyptian National Railways', enrCoach: 'Egyptian National Railways',
    m1Car: 'Cairo Metro Line 1', m2Car: 'Cairo Metro Line 2', m3Car: 'Cairo Metro Line 3',
  };
  for (const k in counts) {
    const m = new T.InstancedMesh(geos[k], matInst, Math.max(1, counts[k]));
    m.count = 0;
    m.frustumCulled = false;
    m.castShadow = !phone;
    m.receiveShadow = true;
    m.renderOrder = 22;
    m.instanceMatrix.setUsage(T.DynamicDrawUsage);
    m.userData.name = labelFor[k];
    S.add(m);
    mons.push(m);
    meshes[k] = m;
  }

  // Register night headlight cones + station platform pools
  const headPos = [];
  if (world?.lights?.add) {
    world.lights.add((x, z, R, emit) => {
      for (const h of headPos) {
        if (Math.abs(h.x - x) < R + 16 && Math.abs(h.z - z) < R + 16) {
          emit([h.x, h.z, h.y + 1.5, phone ? 18 : 26, 48, 40, 26, h.dx, h.dz, -0.08, 0.72, 1.5]);
        }
      }
      for (const s of data.stations) {
        if (!s.canopy) continue;
        const sz = -s.y;
        if (Math.abs(s.x - x) < R + 40 && Math.abs(sz - z) < R + 40) {
          emit([s.x, sz, s.z + 4.1, phone ? 22 : 30, 32, 24, 14, 0, 0, 1, 0, 4.1]);
        }
      }
    });
  }

  // ---- Zero-alloc frame loop
  const M4 = new T.Matrix4(), Q4 = new T.Quaternion(), E4 = new T.Euler(0, 0, 0, 'YXZ');
  const P4 = new T.Vector3(), SC = new T.Vector3(1, 1, 1);
  const maxDist = phone ? 1600 : 2800;
  let lastT = U.uTime.value;

  const frame = cam => {
    const nowT = U.uTime.value;
    const dt = Math.min(0.1, Math.max(0, nowT - lastT));
    lastT = nowT;
    const cx = cam.position.x, cz = cam.position.z;
    for (const k in meshes) meshes[k].count = 0;
    headPos.length = 0;

    for (const tr of fleet) {
      if (dt > 0) stepTrain(tr, dt, tr.trk.len, tr.stops);
      // Quick visibility cull on train head
      const hq = sampleTrack(tr.trk.pts, tr.trk.cum, Math.max(0, Math.min(tr.trk.len, tr.s)));
      if (Math.hypot(hq.x - cx, -hq.y - cz) > maxDist + tr.tailLen) continue;
      if (tr.s > 0 && tr.s < tr.trk.len) {
        headPos.push({ x: hq.x + hq.tx * 2.5, y: hq.z, z: -(hq.y + hq.ty * 2.5), dx: hq.tx, dz: -hq.ty });
      }
      for (const c of tr.cars) {
        const sc = tr.s - c.off;
        if (sc < -c.len * 0.5 || sc > tr.trk.len + c.len * 0.5) continue;
        // Articulated 2-bogie sampling for smooth curve tracking
        const f = sampleTrack(tr.trk.pts, tr.trk.cum, sc + c.len * 0.35);
        const r = sampleTrack(tr.trk.pts, tr.trk.cum, sc - c.len * 0.35);
        const mx = (f.x + r.x) * 0.5, my = (f.y + r.y) * 0.5, mz = (f.z + r.z) * 0.5;
        const dx = f.x - r.x, dy = f.y - r.y, dz = f.z - r.z;
        const dl = Math.hypot(dx, dy) || 1;
        const yaw = Math.atan2(dx, -dy);
        const rx = -Math.atan2(dz, dl);
        E4.set(rx, yaw, 0);
        Q4.setFromEuler(E4);
        // Scale down gently near tunnel portal / map edge wrap to avoid popping
        const edge = Math.min(sc + c.len * 0.5, tr.trk.len + c.len * 0.5 - sc);
        const kVis = Math.min(1, Math.max(0.01, edge / 8));
        M4.compose(P4.set(mx, mz, -my), Q4, SC.set(1, 1, kVis));
        const im = meshes[c.kind];
        im.setMatrixAt(im.count++, M4);
      }
    }
    for (const k in meshes) {
      const im = meshes[k];
      im.visible = im.count > 0;
      if (im.count > 0) im.instanceMatrix.needsUpdate = true;
    }
  };

  return {
    frame, fleet, tracks, stations: data.stations, meshes, staticMesh,
    setTrainPos(idx, s) { const tr = fleet[idx]; if (tr) { tr.s = s; tr.v = 0; tr.dwell = 5; } },
    get stats() {
      return {
        trains: fleet.length,
        tracks: tracks.length,
        stations: data.stations.length,
        visibleCars: Object.values(meshes).reduce((a, m) => a + m.count, 0),
      };
    },
  };
}
