// Historic Al-Azhar University (BL[4572]) and Mashiakhat Al-Azhar (BL[3575]) beside Al-Azhar Mosque in Old Cairo.
// Self-contained ES module: reuses landmarks.js's shared `marks.mat` (zero extra building shader compiles),
// emits m=14 warm lanterns picked up automatically by light.js, and provides a headless geometry builder for Node tests.

const TAU = Math.PI * 2;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;

// Verified OSM footprints (metres: [x_east, y_north]) used as resilient fallbacks if BL is omitted or reordered.
const FALLBACK = {
  univ: {
    idx: 4572,
    name: 'Al-Azhar University',
    info: 'Historic campus beside Al-Azhar Mosque, founded alongside the mosque in 970–972 CE and formalized as a modern university in 1961. Footprint mapped, Neo-Islamic facades and domes modelled.',
    h: 21.7,
    pts: [
      [2235.9, -452.5], [2248.9, -456.8], [2250.1, -455.8], [2257.5, -438.9],
      [2262.5, -437.2], [2263.7, -440.3], [2267.2, -441.5], [2280.1, -435.7],
      [2281.7, -431.8], [2279.7, -428.7], [2285.3, -426.7], [2303.9, -435.1],
      [2309.2, -421.2], [2276.0, -407.0], [2275.0, -411.0], [2253.5, -419.8],
      [2250.9, -417.5],
    ],
  },
  mashiakha: {
    idx: 3575,
    name: 'Mashiakhat Al-Azhar',
    info: 'Seat of the Grand Imam and administrative headquarters of Al-Azhar on Al-Azhar Street, directly opposite the historic mosque. Footprint mapped, colonnade and ceremonial domes modelled.',
    h: 19.0,
    pts: [
      [2062.4, -276.8], [2128.6, -272.7], [2135.2, -257.0],
      [2083.9, -238.1], [2073.9, -242.2],
    ],
  },
};

// Material IDs matching landmarks.js `marks.mat`
const M = {
  STONE: 0,
  PLASTER: 1,
  MARBLE: 2,
  GLASS: 4,
  BRASS: 5,
  WOOD: 6,
  ABLAQ: 10,
  FAIENCE: 11,
  PAVING: 12,
  LANTERN: 14,
  VEIN: 18,
  SCREEN: 31,
};

// Calibrated palette (landmarks.js multiplies aC.rgb by 2.32 -> 110 is neutral 1.0, matched to Al-Azhar Mosque)
const C = {
  stone: [116, 110, 101],
  stoneDark: [103, 97, 88],
  stoneTrim: [128, 122, 112],
  dome: [122, 115, 104],
  plaster: [128, 122, 112],
  marble: [109, 107, 104],
  vein: [114, 110, 104],
  ablaq: [116, 111, 104],
  faience: [112, 114, 114],
  glass: [112, 112, 112],
  wood: [162, 146, 130],
  screen: [116, 112, 105],
  brass: [118, 114, 106],
  paving: [124, 120, 114],
  lantern: [255, 198, 112],
};

// ---- 2D polygon utilities (in map coords [x_east, y_north], CCW positive area)

function signedArea2D(pts) {
  let a = 0;
  for (let i = 0, n = pts.length; i < n; i++) {
    const p = pts[i], q = pts[(i + 1) % n];
    a += p[0] * q[1] - q[0] * p[1];
  }
  return a * 0.5;
}

function pointInPoly2D(pts, x, y) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1];
    const xj = pts[j][0], yj = pts[j][1];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) {
      inside = !inside;
    }
  }
  return inside;
}

function distToPoly2D(pts, x, y) {
  let best = 1e9;
  for (let i = 0, n = pts.length; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    const dx = b[0] - a[0], dy = b[1] - a[1];
    const l2 = dx * dx + dy * dy || 1;
    const t = clamp(((x - a[0]) * dx + (y - a[1]) * dy) / l2, 0, 1);
    const d = Math.hypot(x - (a[0] + dx * t), y - (a[1] + dy * t));
    if (d < best) best = d;
  }
  return pointInPoly2D(pts, x, y) ? best : -best;
}

// Find the point inside `pts` (optionally biased toward a target point) with maximum inscribed clearance.
function findInscribedCenter(pts, xMin, xMax, yMin, yMax, step = 1.0, filter = null) {
  let bestX = 0, bestY = 0, bestD = -1e9;
  for (let x = xMin; x <= xMax; x += step) {
    for (let y = yMin; y <= yMax; y += step) {
      if (filter && !filter(x, y)) continue;
      const d = distToPoly2D(pts, x, y);
      if (d > bestD) {
        bestD = d;
        bestX = x;
        bestY = y;
      }
    }
  }
  // Local refinement pass
  const rStep = step * 0.25;
  for (let x = bestX - step; x <= bestX + step; x += rStep) {
    for (let y = bestY - step; y <= bestY + step; y += rStep) {
      if (filter && !filter(x, y)) continue;
      const d = distToPoly2D(pts, x, y);
      if (d > bestD) {
        bestD = d;
        bestX = x;
        bestY = y;
      }
    }
  }
  return { x: bestX, y: bestY, r: bestD };
}

// Simple ear-clipping triangulator for arbitrary simple CCW 2D polygons (no Three.js dependency).
function triangulateCCW(pts) {
  const n = pts.length;
  if (n < 3) return [];
  const V = [];
  for (let i = 0; i < n; i++) V.push(i);
  const tris = [];
  const cross = (a, b, c) =>
    (pts[b][0] - pts[a][0]) * (pts[c][1] - pts[a][1]) -
    (pts[b][1] - pts[a][1]) * (pts[c][0] - pts[a][0]);
  const inTri = (p, a, b, c) => {
    const c1 = cross(a, b, p), c2 = cross(b, c, p), c3 = cross(c, a, p);
    return c1 >= -1e-7 && c2 >= -1e-7 && c3 >= -1e-7;
  };
  let guard = n * n + 16;
  while (V.length > 3 && guard-- > 0) {
    let clipped = false;
    const m = V.length;
    for (let i = 0; i < m; i++) {
      const i0 = V[(i + m - 1) % m], i1 = V[i], i2 = V[(i + 1) % m];
      if (cross(i0, i1, i2) <= 1e-7) continue;
      let ok = true;
      for (let k = 0; k < m; k++) {
        const ik = V[k];
        if (ik === i0 || ik === i1 || ik === i2) continue;
        if (inTri(ik, i0, i1, i2)) { ok = false; break; }
      }
      if (ok) {
        tris.push([i0, i1, i2]);
        V.splice(i, 1);
        clipped = true;
        break;
      }
    }
    if (!clipped) {
      // Fallback clip of largest-area convex corner if polygon has near-collinear edges
      tris.push([V[0], V[1], V[2]]);
      V.splice(1, 1);
    }
  }
  if (V.length === 3) tris.push([V[0], V[1], V[2]]);
  return tris;
}

// Inward mitered offset ring for parapet inner wall & roof slab framing (clamped miter to stay inside).
function insetRing(pts, inset) {
  const n = pts.length;
  const out = new Array(n);
  for (let i = 0; i < n; i++) {
    const p0 = pts[(i + n - 1) % n], p1 = pts[i], p2 = pts[(i + 1) % n];
    const dx1 = p1[0] - p0[0], dy1 = p1[1] - p0[1], l1 = Math.hypot(dx1, dy1) || 1;
    const dx2 = p2[0] - p1[0], dy2 = p2[1] - p1[1], l2 = Math.hypot(dx2, dy2) || 1;
    // Inward normals for CCW polygon in (x, y_map): (-dy/l, dx/l)
    const n1x = -dy1 / l1, n1y = dx1 / l1;
    const n2x = -dy2 / l2, n2y = dx2 / l2;
    let bx = n1x + n2x, by = n1y + n2y;
    const bl = Math.hypot(bx, by);
    if (bl < 1e-4) {
      out[i] = [p1[0] + n1x * inset, p1[1] + n1y * inset];
    } else {
      bx /= bl; by /= bl;
      const denom = Math.max(0.45, bx * n1x + by * n1y);
      const dist = Math.min(inset * 1.8, inset / denom);
      out[i] = [p1[0] + bx * dist, p1[1] + by * dist];
    }
  }
  return out;
}

// ---- Footprint extraction & city data preparation

function locateBuilding(BL, fb) {
  if (!Array.isArray(BL)) return -1;
  const x0 = Math.round(fb.pts[0][0] * 10), y0 = Math.round(fb.pts[0][1] * 10);
  const nameRe = new RegExp(fb.name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'i');
  const match = (b) => {
    if (!b || !b[4] || !b[4][0]) return false;
    if (b[2] && nameRe.test(b[2])) return true;
    const r = b[4][0];
    return Math.hypot(r[0] - x0, r[1] - y0) < 35;
  };
  if (match(BL[fb.idx])) return fb.idx;
  for (let i = 0; i < BL.length; i++) {
    if (BL[i]?.[2] && nameRe.test(BL[i][2])) return i;
  }
  for (let i = 0; i < BL.length; i++) {
    const r = BL[i]?.[4]?.[0];
    if (r && Math.hypot(r[0] - x0, r[1] - y0) < 50) return i;
  }
  return -1;
}

function buildMeta(BL, fb) {
  const idx = locateBuilding(BL, fb);
  let pts = fb.pts.map((p) => [p[0], p[1]]);
  let h = fb.h;
  let name = fb.name;
  if (idx >= 0) {
    const b = BL[idx];
    const r = b[4][0];
    pts = [];
    for (let i = 0; i < r.length; i += 2) pts.push([r[i] / 10, r[i + 1] / 10]);
    h = b[0] > 0 ? b[0] / 10 : fb.h;
    if (b[2]) name = b[2];
    // Hide generic red-brick box while preserving collision solid (inBuilding) and rooftop height
    b[5] = 9;
  }
  // Ensure CCW winding in map coordinates (x east, y north)
  if (signedArea2D(pts) < 0) pts.reverse();

  let sx = 0, sy = 0, x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (const [x, y] of pts) {
    sx += x; sy += y;
    if (x < x0) x0 = x; if (x > x1) x1 = x;
    if (y < y0) y0 = y; if (y > y1) y1 = y;
  }
  const cx = sx / pts.length, cy = sy / pts.length;
  // Local map coords [lx, ly_map] and local scene coords [lx, lz = -ly_map]
  const localMap = pts.map(([x, y]) => [x - cx, y - cy]);
  const localScene = pts.map(([x, y]) => [x - cx, -(y - cy)]);
  let r = 0;
  for (const [lx, lz] of localScene) r = Math.max(r, Math.hypot(lx, lz));

  return {
    idx,
    name,
    info: fb.info,
    h,
    cx,
    cy,
    r,
    bboxMap: [x0 - cx, x1 - cx, y0 - cy, y1 - cy],
    pts,
    localMap,
    localScene,
  };
}

export function prepAzharUniv({ BL } = {}) {
  return {
    univ: buildMeta(BL, FALLBACK.univ),
    mashiakha: buildMeta(BL, FALLBACK.mashiakha),
  };
}

// ---- Geometry Builder (`Mk`) matching landmarks.js `marks.mat` attributes

class Mk {
  constructor() {
    this.p = []; // Float32 x,y,z
    this.n = []; // Float nx,ny,nz -> quantized to Int8x4
    this.c = []; // Uint8 r,g,b,ao
    this.m = []; // Uint8 matId,0,0,0
    this.i = []; // triangle indices
    this.resetFrame();
  }

  resetFrame() {
    this.ox = 0; this.oy = 0; this.oz = 0;
    this.tx = 1; this.tz = 0;
    this.nx = 0; this.nz = 1;
    return this;
  }

  // Right-handed wall-local frame along scene segment A(ax,az) -> B(bx,bz):
  //   local X (u): tangent along wall (0..L)
  //   local Y (y): up (+y)
  //   local Z (d): outward normal (-uz, 0, +ux) so d>0 projects outward, d<0 recesses inward
  wall(ax, az, bx, bz, y0 = 0) {
    const dx = bx - ax, dz = bz - az;
    const L = Math.hypot(dx, dz) || 1;
    this.ox = ax; this.oy = y0; this.oz = az;
    this.tx = dx / L; this.tz = dz / L;
    this.nx = -this.tz; this.nz = this.tx;
    return L;
  }

  // Transform a local point (u, y, d) to building-local scene coordinates
  toLocal(u, y, d) {
    return [
      this.ox + u * this.tx + d * this.nx,
      this.oy + y,
      this.oz + u * this.tz + d * this.nz,
    ];
  }

  // Transform a local direction (lu, ly, ld) to building-local scene direction
  dirToLocal(lu, ly, ld) {
    return [
      lu * this.tx + ld * this.nx,
      ly,
      lu * this.tz + ld * this.nz,
    ];
  }

  v(u, y, d, lu, ly, ld, rgb, matId, ao = 225) {
    const px = this.ox + u * this.tx + d * this.nx;
    const py = this.oy + y;
    const pz = this.oz + u * this.tz + d * this.nz;
    let wx = lu * this.tx + ld * this.nx;
    let wy = ly;
    let wz = lu * this.tz + ld * this.nz;
    const l = Math.hypot(wx, wy, wz) || 1;
    wx /= l; wy /= l; wz /= l;
    this.p.push(px, py, pz);
    this.n.push(wx, wy, wz);
    this.c.push(rgb[0] | 0, rgb[1] | 0, rgb[2] | 0, clamp(Math.round(ao), 0, 255));
    this.m.push(matId | 0, 0, 0, 0);
    return (this.p.length / 3 - 1) | 0;
  }

  tri(a, b, c, rgb, matId, ao0 = 225, ao1 = ao0, ao2 = ao0) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    const vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    if (nx * nx + ny * ny + nz * nz < 1e-12) return;
    const o = this.v(a[0], a[1], a[2], nx, ny, nz, rgb, matId, ao0);
    this.v(b[0], b[1], b[2], nx, ny, nz, rgb, matId, ao1);
    this.v(c[0], c[1], c[2], nx, ny, nz, rgb, matId, ao2);
    this.i.push(o, o + 1, o + 2);
  }

  // CCW front-facing quad (a,b,c,d): normal = (b-a) x (d-a)
  quad(a, b, c, d, rgb, matId, ao0 = 225, ao1 = ao0, ao2 = ao1, ao3 = ao0) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    let vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2];
    if (vx * vx + vy * vy + vz * vz < 1e-10) {
      vx = c[0] - a[0]; vy = c[1] - a[1]; vz = c[2] - a[2];
    }
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    if (nx * nx + ny * ny + nz * nz < 1e-12) return;
    const o = this.v(a[0], a[1], a[2], nx, ny, nz, rgb, matId, ao0);
    this.v(b[0], b[1], b[2], nx, ny, nz, rgb, matId, ao1);
    this.v(c[0], c[1], c[2], nx, ny, nz, rgb, matId, ao2);
    this.v(d[0], d[1], d[2], nx, ny, nz, rgb, matId, ao3);
    this.i.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }

  // Axis-aligned box in current frame. skip letters: f(+z), k(-z), l(-x), r(+x), t(+y), b(-y)
  box(x0, y0, z0, x1, y1, z1, rgb, matId, aoB = 190, aoT = 235, skip = '') {
    if (x1 <= x0 + 1e-5 || y1 <= y0 + 1e-5 || z1 <= z0 + 1e-5) return;
    if (!skip.includes('f')) this.quad([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], rgb, matId, aoB, aoB, aoT, aoT);
    if (!skip.includes('k')) this.quad([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], rgb, matId, aoB, aoB, aoT, aoT);
    if (!skip.includes('r')) this.quad([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], rgb, matId, aoB, aoB, aoT, aoT);
    if (!skip.includes('l')) this.quad([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], rgb, matId, aoB, aoB, aoT, aoT);
    if (!skip.includes('t')) this.quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], rgb, matId, aoT, aoT, aoT, aoT);
    if (!skip.includes('b')) this.quad([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], rgb, matId, aoB * 0.72, aoB * 0.72, aoB * 0.72, aoB * 0.72);
  }

  // Vertical cylinder / tapered shaft in current frame
  cyl(cx, y0, cz, r0, r1, h, segs, rgb, matId, aoB = 185, aoT = 235, capT = false, capB = false) {
    const y1 = y0 + h;
    const slope = (r0 - r1) / (h || 1);
    const o = this.p.length / 3;
    for (let i = 0; i <= segs; i++) {
      const a = (i / segs) * TAU;
      const ca = Math.cos(a), sa = Math.sin(a);
      this.v(cx + ca * r0, y0, cz + sa * r0, ca, slope, sa, rgb, matId, aoB);
      this.v(cx + ca * r1, y1, cz + sa * r1, ca, slope, sa, rgb, matId, aoT);
    }
    for (let i = 0; i < segs; i++) {
      const j = o + i * 2;
      this.i.push(j, j + 1, j + 3, j, j + 3, j + 2);
    }
    if (capT && r1 > 1e-4) {
      const mc = this.v(cx, y1, cz, 0, 1, 0, rgb, matId, aoT);
      for (let i = 0; i <= segs; i++) {
        const a = (i / segs) * TAU;
        this.v(cx + Math.cos(a) * r1, y1, cz + Math.sin(a) * r1, 0, 1, 0, rgb, matId, aoT);
      }
      for (let i = 0; i < segs; i++) this.i.push(mc, mc + 2 + i, mc + 1 + i);
    }
    if (capB && r0 > 1e-4) {
      const mc = this.v(cx, y0, cz, 0, -1, 0, rgb, matId, aoB * 0.75);
      for (let i = 0; i <= segs; i++) {
        const a = (i / segs) * TAU;
        this.v(cx + Math.cos(a) * r0, y0, cz + Math.sin(a) * r0, 0, -1, 0, rgb, matId, aoB * 0.75);
      }
      for (let i = 0; i < segs; i++) this.i.push(mc, mc + 1 + i, mc + 2 + i);
    }
  }

  // Smooth or ribbed dome/lathe surface in current frame: profile = [[r, y, ao], ...] bottom -> top
  lathe(cx, cz, profile, segs, rgb, matId, ribAmp = 0, ribCount = 0) {
    const rows = profile.length;
    const grid = [];
    for (let j = 0; j < rows; j++) {
      const [rBase, y, ao = 235] = profile[j];
      const t = j / Math.max(1, rows - 1);
      const ribEnv = Math.sin(t * Math.PI);
      const row = [];
      for (let i = 0; i <= segs; i++) {
        const a = (i / segs) * TAU;
        const rib = ribAmp > 0 && ribCount > 0 ? 1 + ribAmp * Math.cos(a * ribCount) * ribEnv : 1;
        const r = Math.max(0.002, rBase * rib);
        row.push([cx + Math.cos(a) * r, y, cz + Math.sin(a) * r, ao]);
      }
      grid.push(row);
    }
    const o = this.p.length / 3;
    const stride = segs + 1;
    for (let j = 0; j < rows; j++) {
      for (let i = 0; i <= segs; i++) {
        const p = grid[j][i];
        const pL = grid[j][(i + segs - 1) % segs];
        const pR = grid[j][(i + 1) % segs];
        const pD = grid[Math.max(0, j - 1)][i];
        const pU = grid[Math.min(rows - 1, j + 1)][i];
        // Tangent around (+a) and tangent upward (+j) -> outward normal = tUp x tAng (since +a goes +x->+z CW from above)
        const tx = pR[0] - pL[0], ty = pR[1] - pL[1], tz = pR[2] - pL[2];
        const ux = pU[0] - pD[0], uy = pU[1] - pD[1], uz = pU[2] - pD[2];
        let nx = uy * tz - uz * ty;
        let ny = uz * tx - ux * tz;
        let nz = ux * ty - uy * tx;
        if (nx * nx + ny * ny + nz * nz < 1e-10) {
          nx = 0; ny = j === rows - 1 ? 1 : -1; nz = 0;
        }
        this.v(p[0], p[1], p[2], nx, ny, nz, rgb, matId, p[3]);
      }
    }
    for (let j = 0; j < rows - 1; j++) {
      for (let i = 0; i < segs; i++) {
        const a = o + j * stride + i;
        const b = a + 1;
        const c = a + stride;
        const d = c + 1;
        this.i.push(a, c, d, a, d, b);
      }
    }
  }

  geo(T) {
    const nv = (this.p.length / 3) | 0;
    const nt = (this.i.length / 3) | 0;
    const pos = new Float32Array(this.p);
    const nor = new Int8Array(nv * 4);
    for (let k = 0; k < nv; k++) {
      nor[k * 4] = clamp(Math.round(this.n[k * 3] * 127), -127, 127);
      nor[k * 4 + 1] = clamp(Math.round(this.n[k * 3 + 1] * 127), -127, 127);
      nor[k * 4 + 2] = clamp(Math.round(this.n[k * 3 + 2] * 127), -127, 127);
      nor[k * 4 + 3] = 0;
    }
    const aC = new Uint8Array(this.c);
    const aM = new Uint8Array(this.m);
    const idx = nv > 65535 ? new Uint32Array(this.i) : new Uint16Array(this.i);
    if (!T) return { position: pos, normal: nor, aC, aM, index: idx, nv, nt };
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(pos, 3));
    g.setAttribute('normal', new T.BufferAttribute(nor, 4, true));
    g.setAttribute('aC', new T.BufferAttribute(aC, 4, true));
    g.setAttribute('aM', new T.BufferAttribute(aM, 4));
    g.setIndex(new T.BufferAttribute(idx, 1));
    g.computeBoundingBox();
    g.computeBoundingSphere();
    return g;
  }
}

// ---- Reusable Neo-Islamic Architectural Components

// Pointed Mamluk arch helper: curve points [u, y] from left spring (u0, yS) over apex (uMid, yA) to right spring (u1, yS).
function pointedArchPoints(u0, u1, yS, yA, halfSegs = 4) {
  const um = (u0 + u1) * 0.5;
  const hw = (u1 - u0) * 0.5;
  const rise = Math.max(0.05, yA - yS);
  const pts = [];
  for (let i = 0; i <= halfSegs * 2; i++) {
    const s = i / halfSegs - 1; // -1 .. 0 .. +1
    const t = 1 - Math.abs(s);  // 0 at spring .. 1 at apex
    // Pointed ogival profile: steeper start, crisp pointed crown
    const y = yS + rise * Math.pow(Math.sin(t * Math.PI * 0.5), 0.78);
    const u = um + Math.sign(s) * hw * Math.pow(Math.abs(s), 0.88);
    pts.push([u, y]);
  }
  return pts;
}

// Recessed pointed-arch window bay (authored in current wall-local frame):
// Builds an open projecting carved stone surround (zero occluding front face over the glass!),
// recessed glass/screen pane proud of the base wall (no z-fighting), mashrabiya mullions,
// pointed arch spandrels + shadowed intrados soffit, and projecting sill.
function addPointedWindow(mk, u0, u1, y0, y1, dBase, frameDepth, opts = {}) {
  const {
    matFill = M.GLASS,
    colFill = C.glass,
    colTrim = C.stoneTrim,
    frameW = 0.16,
    withMashrabiya = true,
    withScreenTop = false,
    withSill = true,
    halfSegs = 2,
    aoBase = 210,
  } = opts;
  const w = u1 - u0;
  const h = y1 - y0;
  const dWall = dBase + frameDepth;
  const dIn = dBase + 0.025;
  const rise = Math.min(w * 0.42, h * 0.30);
  const yS = y1 - rise;
  const arch = pointedArchPoints(u0, u1, yS, y1, halfSegs);

  // Open 3-sided carved stone surround (left jamb strip, right jamb strip, top lintel strip)
  // Leaves [u0..u1] x [y0..y1] completely open so recessed glass at dIn is 100% visible!
  if (frameW > 0.01) {
    mk.box(u0 - frameW, y0, dBase, u0, y1 + frameW, dWall, colTrim, M.STONE, aoBase - 25, aoBase + 15, 'krbt');
    mk.box(u1, y0, dBase, u1 + frameW, y1 + frameW, dWall, colTrim, M.STONE, aoBase - 25, aoBase + 15, 'klbt');
    mk.box(u0 - frameW, y1, dBase, u1 + frameW, y1 + frameW, dWall, colTrim, M.STONE, aoBase, aoBase + 20, 'kb');
  }

  // Recessed glazed / screen pane
  mk.quad([u0, y0, dIn], [u1, y0, dIn], [u1, y1, dIn], [u0, y1, dIn], colFill, matFill, aoBase * 0.72, aoBase * 0.72, aoBase * 0.85, aoBase * 0.85);

  // Optional carved Islamic stone screen in upper arch tympanum
  if (withScreenTop) {
    const dScr = dIn + 0.03;
    mk.quad([u0 + 0.03, yS - 0.10, dScr], [u1 - 0.03, yS - 0.10, dScr], [u1 - 0.03, y1 - 0.02, dScr], [u0 + 0.03, y1 - 0.02, dScr], C.screen, M.SCREEN, 150, 150, 180, 180);
  }

  // Lightweight carved wood mashrabiya mullions (front + shadow relief, compact tri count)
  if (withMashrabiya) {
    const um = (u0 + u1) * 0.5;
    const dW = dIn + 0.05;
    mk.quad([um - 0.045, y0, dW], [um + 0.045, y0, dW], [um + 0.045, yS + 0.04, dW], [um - 0.045, yS + 0.04, dW], C.wood, M.WOOD, 145, 145, 175, 175);
    mk.quad([u0, yS - 0.06, dW], [u1, yS - 0.06, dW], [u1, yS + 0.03, dW], [u0, yS + 0.03, dW], C.wood, M.WOOD, 150, 150, 172, 172);
    if (h > 2.2) {
      const yMid = y0 + (yS - y0) * 0.42;
      mk.quad([u0, yMid - 0.035, dW], [u1, yMid - 0.035, dW], [u1, yMid + 0.035, dW], [u0, yMid + 0.035, dW], C.wood, M.WOOD, 150, 150, 165, 165);
    }
  }

  // Side jamb inner reveals (facing into the recessed opening)
  mk.quad([u0, y0, dIn], [u0, y0, dWall], [u0, yS, dWall], [u0, yS, dIn], colTrim, M.STONE, 105, 175, 195, 115);
  mk.quad([u1, y0, dWall], [u1, y0, dIn], [u1, yS, dIn], [u1, yS, dWall], colTrim, M.STONE, 175, 105, 115, 195);
  // Bottom sill reveal
  mk.quad([u0, y0, dWall], [u1, y0, dWall], [u1, y0, dIn], [u0, y0, dIn], colTrim, M.STONE, 200, 200, 125, 125);

  // Arch spandrel front triangles + arch intrados soffit
  const midIdx = halfSegs;
  for (let i = 0; i < arch.length - 1; i++) {
    const a = arch[i], b = arch[i + 1];
    const cornerU = i < midIdx ? u0 : u1;
    mk.tri([a[0], a[1], dWall], [b[0], b[1], dWall], [cornerU, y1, dWall], colTrim, M.STONE, aoBase, aoBase, aoBase + 10);
    mk.quad([a[0], a[1], dIn], [b[0], b[1], dIn], [b[0], b[1], dWall], [a[0], a[1], dWall], colTrim, M.STONE, 95, 95, 155, 155);
  }

  // Projecting carved stone sill
  if (withSill) {
    mk.box(u0 - frameW - 0.06, y0 - 0.14, dBase, u1 + frameW + 0.06, y0, dWall + 0.10, colTrim, M.STONE, 145, 225, 'k');
  }
}

// Paired or single pale marble column with plinth & carved capital (in current frame)
function addColumn(mk, u, y0, y1, d, r, hi, colMat = M.MARBLE, colRgb = C.marble) {
  const segs = hi ? 8 : 5;
  const bh = Math.min(0.45, (y1 - y0) * 0.12);
  const ch = Math.min(0.42, (y1 - y0) * 0.11);
  // Square plinth base
  mk.box(u - r * 1.45, y0, d - r * 1.45, u + r * 1.45, y0 + bh, d + r * 1.45, C.stoneTrim, M.STONE, 120, 205, 'b');
  // Smooth marble shaft
  mk.cyl(u, y0 + bh, d, r, r * 0.92, y1 - y0 - bh - ch, segs, colRgb, colMat, 180, 225, false, false);
  // Flared capital & abacus
  mk.cyl(u, y1 - ch, d, r * 0.92, r * 1.38, ch * 0.7, segs, C.stoneTrim, M.STONE, 175, 220, false, false);
  mk.box(u - r * 1.5, y1 - ch * 0.3, d - r * 1.5, u + r * 1.5, y1, d + r * 1.5, C.stoneTrim, M.STONE, 165, 225, '');
}

// Stepped Mamluk stone merlon along parapet in current wall frame (2-tier stepped crest, crisp & lightweight)
function addMerlon(mk, uCenter, yBase, dFront, dBack, w = 0.90, h = 0.86) {
  const h1 = h * 0.46;
  mk.box(uCenter - w * 0.50, yBase, dBack, uCenter + w * 0.50, yBase + h1, dFront, C.stoneTrim, M.STONE, 208, 236, 'b');
  mk.box(uCenter - w * 0.24, yBase + h1, dBack, uCenter + w * 0.24, yBase + h, dFront, C.stoneTrim, M.STONE, 230, 250, 'b');
}

// Warm glowing Islamic lantern (m=14 + m=5 brass bracket/cap) at y <= 8.5m so light.js emits real street light!
function addLantern(mk, u, y, d, wallMounted = true) {
  if (wallMounted) {
    // Brass wall bracket arm
    mk.box(u - 0.05, y + 0.28, d - 0.02, u + 0.05, y + 0.36, d + 0.34, C.brass, M.BRASS, 170, 210, 'k');
    d += 0.30;
  } else {
    // Hanging brass chain/rod
    mk.box(u - 0.03, y + 0.28, d - 0.03, u + 0.03, y + 1.05, d + 0.03, C.brass, M.BRASS, 160, 195, '');
  }
  // Brass conical cap + bottom finial
  mk.cyl(u, y + 0.16, d, 0.20, 0.04, 0.18, 6, C.brass, M.BRASS, 190, 230, true, false);
  mk.cyl(u, y - 0.26, d, 0.03, 0.16, 0.10, 6, C.brass, M.BRASS, 180, 210, false, true);
  // Warm amber glowing lantern body (m=14!)
  mk.cyl(u, y - 0.16, d, 0.15, 0.18, 0.32, 6, C.lantern, M.LANTERN, 255, 255, false, false);
}

// Gilded brass crescent finial (`hilal`) atop domes
function addFinial(mk, cx, y0, cz, s = 1.0, hi = true) {
  const segs = hi ? 7 : 5;
  // Spire shaft
  mk.cyl(cx, y0 - 0.12 * s, cz, 0.14 * s, 0.045 * s, 2.35 * s, segs, C.brass, M.BRASS, 225, 255, true, false);
  // Three stacked brass globes
  for (const [gy, gr] of [[0.45, 0.26], [1.05, 0.20], [1.55, 0.15]]) {
    const prof = [
      [0.04 * s, y0 + (gy - gr) * s, 220],
      [gr * s, y0 + gy * s, 250],
      [0.04 * s, y0 + (gy + gr) * s, 255],
    ];
    mk.lathe(cx, cz, prof, segs, C.brass, M.BRASS);
  }
  // Crescent moon crown (built from small upright curved segments in XY plane)
  const cy = y0 + 2.52 * s, cr = 0.42 * s, ct = 0.065 * s;
  const nC = hi ? 6 : 4;
  for (let i = 0; i < nC; i++) {
    const a0 = lerp(-Math.PI * 0.72, Math.PI * 0.72, i / nC);
    const a1 = lerp(-Math.PI * 0.72, Math.PI * 0.72, (i + 1) / nC);
    const x0 = cx + Math.sin(a0) * cr, yA = cy - Math.cos(a0) * cr;
    const x1 = cx + Math.sin(a1) * cr, yB = cy - Math.cos(a1) * cr;
    const dx = x1 - x0, dy = yB - yA, l = Math.hypot(dx, dy) || 1;
    const px = (-dy / l) * ct, py = (dx / l) * ct;
    mk.quad(
      [x0 - px, yA - py, cz + ct], [x1 - px, yB - py, cz + ct],
      [x1 + px, yB + py, cz + ct], [x0 + px, yA + py, cz + ct],
      C.brass, M.BRASS, 245, 245, 255, 255
    );
    mk.quad(
      [x1 - px, yB - py, cz - ct], [x0 - px, yA - py, cz - ct],
      [x0 + px, yA + py, cz - ct], [x1 + px, yB + py, cz - ct],
      C.brass, M.BRASS, 245, 245, 255, 255
    );
  }
}

// Complete Neo-Islamic ribbed dome on octagonal drum with clerestory arches, faience collar & brass finial
function addNeoIslamicDome(mk, cx, yBase, cz, R, hi = true, opts = {}) {
  const {
    drumH = R * 0.68,
    domeH = R * 1.12,
    plinthH = R * 0.30,
    ribCount = 16,
    ribAmp = 0.042,
    finialScale = Math.max(0.65, R * 0.21),
    withClerestory = true,
  } = opts;
  mk.resetFrame();

  // 1. Chamfered square-to-octagonal transition plinth
  const pR = R * 1.12;
  mk.cyl(cx, yBase - 0.15, cz, pR, pR * 1.04, plinthH + 0.15, 8, C.stone, M.STONE, 165, 220, true, false);

  // 2. Octagonal drum with recessed clerestory arched windows (on near LOD)
  const yDrum0 = yBase + plinthH;
  const yDrum1 = yDrum0 + drumH;
  mk.cyl(cx, yDrum0, cz, R * 1.02, R * 1.02, drumH, 8, C.stone, M.STONE, 195, 232, false, false);

  // Ablaq lower band + Turquoise faience frieze collar at top of drum
  mk.cyl(cx, yDrum0 + 0.06, cz, R * 1.045, R * 1.045, Math.min(0.68, drumH * 0.22), 8, C.ablaq, M.ABLAQ, 200, 225, false, false);
  const fH = Math.min(0.62, drumH * 0.20);
  mk.cyl(cx, yDrum1 - fH - 0.22, cz, R * 1.04, R * 1.04, fH, 8, C.faience, M.FAIENCE, 220, 238, false, false);
  // Projecting drum cornice ring
  mk.cyl(cx, yDrum1 - 0.22, cz, R * 1.09, R * 1.12, 0.28, 8, C.stoneTrim, M.STONE, 215, 248, true, true);

  if (hi && withClerestory && drumH >= 2.2) {
    // Place 8 arched clerestory screens/windows around the octagonal drum faces
    const sideHalf = R * 1.02 * Math.tan(Math.PI / 8);
    const apothem = R * 1.02 * Math.cos(Math.PI / 8);
    for (let k = 0; k < 8; k++) {
      const a = ((k + 0.5) / 8) * TAU;
      const nx = Math.cos(a), nz = Math.sin(a);
      // Tangent perpendicular to outward normal (nx, nz): (-nz, nx) -> check wall frame:
      // wall(ax, az, bx, bz) has outward N = (-tz, tx). So we want (-tz, tx) = (nx, nz) => tx = nz, tz = -nx.
      const tx = nz, tz = -nx;
      const fx = cx + nx * apothem, fz = cz + nz * apothem;
      const ax = fx - tx * sideHalf, az = fz - tz * sideHalf;
      const bx = fx + tx * sideHalf, bz = fz + tz * sideHalf;
      const L = mk.wall(ax, az, bx, bz, 0);
      const ww = Math.min(L * 0.56, 1.55);
      const u0 = (L - ww) * 0.5, u1 = (L + ww) * 0.5;
      const wy0 = yDrum0 + drumH * 0.22, wy1 = yDrum1 - fH - 0.34;
      if (wy1 > wy0 + 0.7) {
        addPointedWindow(mk, u0, u1, wy0, wy1, 0.0, 0.18, {
          matFill: M.SCREEN,
          colFill: C.screen,
          frameW: 0.15,
          withMashrabiya: false,
          withScreenTop: false,
          withSill: false,
          halfSegs: 2,
          aoBase: 215,
        });
      }
    }
    mk.resetFrame();
  }

  // 3. Pointed Neo-Islamic ribbed dome shell
  const yDome0 = yDrum1 + 0.04;
  const rDome = R * 0.96;
  const steps = hi ? 7 : 5;
  const segs = hi ? ribCount * 2 : 12;
  const prof = [];
  for (let j = 0; j <= steps; j++) {
    const t = j / steps; // 0 bottom .. 1 apex
    // Classic Mamluk pointed profile: slightly bulbous vertical spring, tapering to an ogival point
    const r = t >= 1 ? 0.01 : rDome * Math.pow(Math.cos(t * Math.PI * 0.5), 0.78) * (1 + 0.05 * Math.sin(t * Math.PI));
    const y = yDome0 + domeH * Math.pow(Math.sin(t * Math.PI * 0.5), 0.92);
    const ao = lerp(195, 255, t);
    prof.push([r, y, ao]);
  }
  mk.lathe(cx, cz, prof, segs, C.dome, M.STONE, hi ? ribAmp : 0, hi ? ribCount : 0);

  // 4. Gilded brass crescent finial
  addFinial(mk, cx, yDome0 + domeH, cz, finialScale, hi);
}

// Corner rooftop domed kiosk pavilion
function addCornerKiosk(mk, cx, yBase, cz, R, hi = true) {
  mk.resetFrame();
  const baseH = hi ? 2.6 : 2.3;
  const domeH = R * 1.15;
  // Square/octagonal stone plinth
  mk.cyl(cx, yBase - 0.1, cz, R * 1.08, R * 1.05, 0.55, 8, C.stone, M.STONE, 165, 215, true, false);
  if (hi) {
    // Recessed screen core with 4 marble corner shafts
    mk.cyl(cx, yBase + 0.45, cz, R * 0.72, R * 0.72, baseH - 0.45, 8, C.screen, M.SCREEN, 140, 195, false, false);
    for (let k = 0; k < 4; k++) {
      const a = (k * 0.5 + 0.25) * Math.PI;
      const sx = cx + Math.cos(a) * R * 0.90;
      const sz = cz + Math.sin(a) * R * 0.90;
      mk.cyl(sx, yBase + 0.45, sz, 0.20, 0.18, baseH - 0.45, 6, C.marble, M.MARBLE, 190, 230, false, false);
    }
  } else {
    mk.cyl(cx, yBase + 0.45, cz, R * 0.92, R * 0.92, baseH - 0.45, 8, C.stone, M.STONE, 180, 220, false, false);
  }
  // Turquoise collar + cornice
  mk.cyl(cx, yBase + baseH - 0.36, cz, R * 0.98, R * 0.98, 0.32, 8, C.faience, M.FAIENCE, 215, 235, false, false);
  mk.cyl(cx, yBase + baseH - 0.06, cz, R * 1.08, R * 1.10, 0.24, 8, C.stoneTrim, M.STONE, 215, 245, true, true);

  // Scalloped/ribbed pointed cap dome
  const yD0 = yBase + baseH + 0.16;
  const steps = hi ? 6 : 4;
  const prof = [];
  for (let j = 0; j <= steps; j++) {
    const t = j / steps;
    const r = t >= 1 ? 0.01 : R * 0.94 * Math.pow(Math.cos(t * Math.PI * 0.5), 0.76);
    const y = yD0 + domeH * Math.pow(Math.sin(t * Math.PI * 0.5), 0.90);
    prof.push([r, y, lerp(200, 255, t)]);
  }
  mk.lathe(cx, cz, prof, hi ? 16 : 8, C.dome, M.STONE, hi ? 0.045 : 0, hi ? 8 : 0);
  addFinial(mk, cx, yD0 + domeH, cz, 0.68, hi);
}

// Monumental projecting Neo-Islamic entrance portal (pishtaq) in current wall-local frame
function addPortal(mk, uCenter, H, opts, hi, plaquesOut, buildingMeta) {
  const {
    width = 8.4,
    proj = 0.78,
    crownExtra = 2.4,
    archH = 8.4,
    plaqueAr = '',
    plaqueEn = '',
    primary = true,
  } = opts;

  const u0 = uCenter - width * 0.5;
  const u1 = uCenter + width * 0.5;
  const yTop = H + crownExtra;
  const recess = primary ? 1.35 : 0.95;

  // Main projecting portal mass (left pier, right pier, upper spandrel wall)
  const pierW = width * 0.23;
  const archU0 = u0 + pierW;
  const archU1 = u1 - pierW;
  const ySpring = archH * 0.64;

  // Ground skirt down to -0.6m so it never floats on uneven terrain
  mk.box(u0 - 0.12, -0.6, -0.1, u1 + 0.12, 0.22, proj + 0.36, C.paving, M.PAVING, 110, 185, 'b');

  // Left & right massive piers (bottom to crown)
  mk.box(u0, 0.0, -0.2, archU0, yTop, proj, C.stone, M.STONE, 125, 232, 'kb');
  mk.box(archU1, 0.0, -0.2, u1, yTop, proj, C.stone, M.STONE, 125, 232, 'kb');

  // Upper portal block above arch apex
  mk.box(archU0, archH, -0.2, archU1, yTop, proj, C.stone, M.STONE, 185, 238, 'kb');

  if (!hi) {
    // Clean FAR representation of recessed portal + faience band + upper glazed window quads
    mk.quad([archU0, 0.22, -0.15], [archU1, 0.22, -0.15], [archU1, archH, -0.15], [archU0, archH, -0.15], C.wood, M.WOOD, 110, 110, 145, 145);
    mk.box(u0 - 0.16, yTop - 0.55, -0.2, u1 + 0.16, yTop, proj + 0.24, C.stoneTrim, M.STONE, 200, 245, 'k');
    mk.box(u0 + 0.2, archH + 0.5, proj, u1 - 0.2, archH + 1.35, proj + 0.06, C.faience, M.FAIENCE, 210, 230, 'k');
    const yF0 = archH + 2.0, yF1 = H - 1.5;
    if (yF1 > yF0 + 2.0) {
      const nSt = yF1 - yF0 > 6.5 ? 2 : 1;
      const sh = (yF1 - yF0) / nSt;
      const nA = primary ? 3 : 2;
      const span = width - pierW * 1.2;
      const aw = (span - 0.35 * (nA + 1)) / nA;
      const sU = uCenter - span * 0.5 + 0.35;
      for (let s = 0; s < nSt; s++) {
        const wy0 = yF0 + s * sh + 0.35, wy1 = yF0 + (s + 1) * sh - 0.40;
        for (let k = 0; k < nA; k++) {
          const wu0 = sU + k * (aw + 0.35);
          mk.quad([wu0, wy0, proj + 0.04], [wu0 + aw, wy0, proj + 0.04], [wu0 + aw, wy1, proj + 0.04], [wu0, wy1, proj + 0.04], C.glass, M.GLASS, 145, 145, 175, 175);
        }
      }
    }
    return;
  }

  // Deep recessed vestibule walls + ceiling + carved wooden double doors + arched fanlight
  const dBack = proj - recess;
  // Vestibule side walls & ceiling
  mk.quad([archU0, 0.22, dBack], [archU0, 0.22, proj], [archU0, ySpring, proj], [archU0, ySpring, dBack], C.vein, M.VEIN, 95, 165, 185, 105);
  mk.quad([archU1, 0.22, proj], [archU1, 0.22, dBack], [archU1, ySpring, dBack], [archU1, ySpring, proj], C.vein, M.VEIN, 165, 95, 105, 185);
  // Back wall: tall carved wooden double doors + glazed arched fanlight above
  const doorH = Math.min(4.6, ySpring - 0.25);
  mk.quad([archU0, 0.22, dBack], [archU1, 0.22, dBack], [archU1, doorH, dBack], [archU0, doorH, dBack], C.wood, M.WOOD, 90, 90, 130, 130);
  // Door center seam + brass handles
  mk.box(uCenter - 0.06, 0.22, dBack, uCenter + 0.06, doorH, dBack + 0.08, C.stoneDark, M.STONE, 95, 130, 'k');
  mk.box(archU0, doorH, dBack, archU1, doorH + 0.22, dBack + 0.14, C.stoneTrim, M.STONE, 120, 160, 'k');
  // Arched fanlight above doors
  mk.quad([archU0, doorH + 0.22, dBack], [archU1, doorH + 0.22, dBack], [archU1, archH, dBack], [archU0, archH, dBack], C.screen, M.SCREEN, 135, 135, 165, 165);

  // Monumental pointed arch spandrel & ablaq voussoirs
  const arch = pointedArchPoints(archU0, archU1, ySpring, archH, 5);
  for (let i = 0; i < arch.length - 1; i++) {
    const a = arch[i], b = arch[i + 1];
    const cu = i < 5 ? archU0 : archU1;
    // Ablaq spandrel fill
    mk.tri([a[0], a[1], proj], [b[0], b[1], proj], [cu, archH, proj], C.ablaq, M.ABLAQ, 195, 195, 215);
    // Deep arch intrados soffit
    mk.quad([a[0], a[1], dBack], [b[0], b[1], dBack], [b[0], b[1], proj], [a[0], a[1], proj], C.ablaq, M.ABLAQ, 85, 85, 155, 155);
  }

  // Paired marble columns framing the portal arch!
  const colY0 = 0.22, colY1 = ySpring + 0.15;
  addColumn(mk, archU0 - 0.18, colY0, colY1, proj + 0.08, 0.21, true, M.MARBLE, C.marble);
  addColumn(mk, archU1 + 0.18, colY0, colY1, proj + 0.08, 0.21, true, M.MARBLE, C.marble);
  if (primary) {
    addColumn(mk, u0 + 0.36, colY0, colY1, proj + 0.06, 0.22, true, M.VEIN, C.vein);
    addColumn(mk, u1 - 0.36, colY0, colY1, proj + 0.06, 0.22, true, M.VEIN, C.vein);
  }

  // Ablaq horizontal frame band + Turquoise glazed faience frieze above arch
  mk.box(u0 - 0.08, archH - 0.12, proj - 0.05, u1 + 0.08, archH + 0.42, proj + 0.14, C.ablaq, M.ABLAQ, 190, 225, 'k');
  const yPlaque0 = archH + 0.48;
  const yPlaque1 = archH + 1.78;
  // Turquoise faience surround behind & beside the plaque
  mk.box(u0 + 0.25, yPlaque0, proj - 0.02, u1 - 0.25, yPlaque1, proj + 0.07, C.faience, M.FAIENCE, 205, 232, 'k');
  // Moulded cornice above plaque frieze
  mk.box(u0 - 0.10, yPlaque1, proj - 0.02, u1 + 0.10, yPlaque1 + 0.26, proj + 0.18, C.stoneTrim, M.STONE, 195, 240, 'k');

  // Record exact plaque placement for lightweight CanvasTexture mesh (near LOD only)
  if (primary && plaqueAr && plaquesOut) {
    const pW = Math.min(width * 0.56, 4.6);
    const pH = 1.15;
    const pPos = mk.toLocal(uCenter, (yPlaque0 + yPlaque1) * 0.5, proj + 0.11);
    const pNor = mk.dirToLocal(0, 0, 1);
    plaquesOut.push({
      pos: pPos,
      normal: pNor,
      width: pW,
      height: pH,
      ar: plaqueAr,
      en: plaqueEn,
      building: buildingMeta.name,
    });
  }

  // Upper portal stories: triple pointed-arch Islamic screen gallery (m=31 + m=4)
  const yGal0 = yPlaque1 + 0.65;
  const yGal1 = H - 1.45;
  if (yGal1 > yGal0 + 2.4) {
    const nStories = yGal1 - yGal0 > 6.5 ? 2 : 1;
    const stH = (yGal1 - yGal0) / nStories;
    for (let s = 0; s < nStories; s++) {
      const sy0 = yGal0 + s * stH + 0.28;
      const sy1 = yGal0 + (s + 1) * stH - 0.35;
      const nA = primary ? 3 : 2;
      const span = width - pierW * 1.1;
      const gap = 0.28;
      const aw = (span - gap * (nA + 1)) / nA;
      const startU = uCenter - span * 0.5 + gap;
      for (let k = 0; k < nA; k++) {
        const wu0 = startU + k * (aw + gap);
        const isCenterScreen = primary && k === 1;
        addPointedWindow(mk, wu0, wu0 + aw, sy0, sy1, proj, 0.22, {
          matFill: isCenterScreen ? M.SCREEN : M.GLASS,
          colFill: isCenterScreen ? C.screen : C.glass,
          frameW: 0.12,
          withMashrabiya: !isCenterScreen,
          withScreenTop: !isCenterScreen,
          halfSegs: 2,
          aoBase: 215,
        });
      }
      if (s < nStories - 1) {
        mk.box(u0 - 0.06, yGal0 + (s + 1) * stH - 0.18, proj - 0.02, u1 + 0.06, yGal0 + (s + 1) * stH + 0.12, proj + 0.14, C.ablaq, M.ABLAQ, 195, 230, 'k');
      }
    }
  }

  // Crowning turquoise frieze + projecting stone cornice + stepped merlons + brass accent finial
  mk.box(u0 + 0.15, yTop - 1.25, proj - 0.02, u1 - 0.15, yTop - 0.65, proj + 0.08, C.faience, M.FAIENCE, 215, 240, 'k');
  mk.box(u0 - 0.22, yTop - 0.62, -0.2, u1 + 0.22, yTop, proj + 0.32, C.stoneTrim, M.STONE, 200, 248, 'k');
  const mCount = primary ? 5 : 3;
  for (let k = 0; k < mCount; k++) {
    const mu = lerp(u0 + 0.65, u1 - 0.65, mCount > 1 ? k / (mCount - 1) : 0.5);
    addMerlon(mk, mu, yTop, proj + 0.24, proj - 0.12, 0.88, 0.95);
  }
  if (primary) {
    const fPos = mk.toLocal(uCenter, yTop + 0.92, proj * 0.5);
    mk.resetFrame();
    addFinial(mk, fPos[0], fPos[1], fPos[2], 0.58, true);
  }
}

// ---- Roof slab + perimeter parapet wall shared by both buildings

function addRoofAndParapet(mk, meta, H, parapetH, hi, merlonEdges = null) {
  mk.resetFrame();
  const ptsMap = meta.localMap;
  const ptsSc = meta.localScene;
  const n = ptsSc.length;

  // 1. Triangulate CCW polygon in (x, y_map) -> lift to scene (x, H, -y_map) with upward normal (0,1,0)
  // (B-A) x (C-A) for CCW (x,y_map) mapped to (x, H, -y_map) already points +Y!
  const tris = triangulateCCW(ptsMap);
  const oRoof = mk.p.length / 3;
  for (let i = 0; i < n; i++) {
    mk.v(ptsSc[i][0], H, ptsSc[i][1], 0, 1, 0, C.paving, M.PAVING, 225);
  }
  for (const [a, b, c] of tris) {
    mk.i.push(oRoof + a, oRoof + b, oRoof + c);
  }

  // 2. Perimeter parapet wall (outer face, inner face, flat coping top) + stepped merlons on near LOD
  const thick = 0.58;
  const innerMap = insetRing(ptsMap, thick);
  const innerSc = innerMap.map(([x, y]) => [x, -y]);
  const yP = H + parapetH;

  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const a = ptsSc[i], b = ptsSc[j];
    const ia = innerSc[i], ib = innerSc[j];
    // Outer parapet face
    mk.quad([a[0], H, a[1]], [b[0], H, b[1]], [b[0], yP, b[1]], [a[0], yP, a[1]], C.stoneTrim, M.STONE, 212, 212, 240, 240);
    // Inner parapet face
    mk.quad([ib[0], H, ib[1]], [ia[0], H, ia[1]], [ia[0], yP, ia[1]], [ib[0], yP, ib[1]], C.stone, M.STONE, 175, 175, 220, 220);
    // Top coping
    mk.quad([a[0], yP, a[1]], [b[0], yP, b[1]], [ib[0], yP, ib[1]], [ia[0], yP, ia[1]], C.stoneTrim, M.STONE, 242, 242, 240, 240);

    // Crowning stepped Mamluk merlons on near LOD
    if (hi && (!merlonEdges || merlonEdges.has(i))) {
      const L = mk.wall(a[0], a[1], b[0], b[1], 0);
      if (L >= 4.0) {
        const count = Math.max(2, Math.floor((L - 1.2) / 2.55));
        const step = (L - 1.4) / count;
        for (let k = 0; k < count; k++) {
          const u = 0.7 + (k + 0.5) * step;
          addMerlon(mk, u, yP, 0.04, -0.34, 0.88, 0.84);
        }
      }
      mk.resetFrame();
    }
  }
}

// ---- Wall bay facade builder (shared for both buildings, parameterized per edge)

function addFacadeEdge(mk, a, b, H, cfg, hi) {
  const L = mk.wall(a[0], a[1], b[0], b[1], 0);
  const {
    groundH = 5.2,
    stories = 3,
    colonnade = false,
    portalCenter = -1,
    portalWidth = 0,
    faienceY0 = H - 1.4,
    faienceY1 = H - 0.75,
    lanternSpacing = 0,
    bayTarget = 3.8,
  } = cfg;

  const pL = portalCenter >= 0 ? portalCenter - portalWidth * 0.5 - 0.15 : -1e9;
  const pR = portalCenter >= 0 ? portalCenter + portalWidth * 0.5 + 0.15 : -1e9;

  // Ground skirt (-0.6m..0) to guarantee zero floating gap on any ground height variation
  mk.quad([0, -0.6, 0], [L, -0.6, 0], [L, 0.0, 0], [0, 0.0, 0], C.stoneDark, M.STONE, 95, 95, 115, 115);

  if (!hi) {
    // FAR LOD: clean massing with rusticated ground, ablaq stringcourse, main shaft, faience strip, cornice,
    // plus lightweight m=4 glazed window quads (2 tris each) so distant day & night views stay articulated.
    mk.quad([0, 0, 0], [L, 0, 0], [L, groundH, 0], [0, groundH, 0], C.stoneDark, M.STONE, 115, 115, 185, 185);
    mk.quad([0, groundH, 0.06], [L, groundH, 0.06], [L, groundH + 0.7, 0.06], [0, groundH + 0.7, 0.06], C.ablaq, M.ABLAQ, 195, 195, 210, 210);
    mk.quad([0, groundH + 0.7, 0], [L, groundH + 0.7, 0], [L, faienceY0, 0], [0, faienceY0, 0], C.stone, M.STONE, 195, 195, 228, 228);
    mk.quad([0, faienceY0, 0.04], [L, faienceY0, 0.04], [L, faienceY1, 0.04], [0, faienceY1, 0.04], C.faience, M.FAIENCE, 215, 215, 232, 232);
    mk.quad([0, faienceY1, 0], [L, faienceY1, 0], [L, H, 0], [0, H, 0], C.stoneTrim, M.STONE, 225, 225, 240, 240);
    // Projecting top cornice
    mk.box(-0.04, H - 0.52, -0.02, L + 0.04, H, 0.32, C.stoneTrim, M.STONE, 195, 242, 'k');
    // Lightweight m=4 glazed window quads (2 tris/window) across ground + upper stories
    if (L >= 4.2) {
      const margin = 0.75;
      const nBays = Math.max(1, Math.round((L - 1.4) / bayTarget));
      const bw = (L - margin * 2) / nBays;
      const yUp0 = groundH + 0.7;
      const stH = (faienceY0 - yUp0 - 0.35) / stories;
      for (let k = 0; k < nBays; k++) {
        const bu0 = margin + k * bw, bu1 = bu0 + bw, bm = (bu0 + bu1) * 0.5;
        if (bu1 > pL && bu0 < pR) continue;
        // Ground opening / colonnade arch dark bay
        const gw = clamp(bw * (colonnade ? 0.62 : 0.46), 1.15, colonnade ? 2.8 : 2.0);
        const gy0 = colonnade ? 0.25 : 1.35, gy1 = groundH - 0.65;
        mk.quad([bm - gw * 0.5, gy0, 0.04], [bm + gw * 0.5, gy0, 0.04], [bm + gw * 0.5, gy1, 0.04], [bm - gw * 0.5, gy1, 0.04], C.glass, M.GLASS, 110, 110, 145, 145);
        // Upper story windows
        const ww = clamp(bw * 0.46, 1.1, 1.95);
        for (let s = 0; s < stories; s++) {
          const wy0 = yUp0 + s * stH + (s === 1 ? 0.62 : 0.48);
          const wy1 = yUp0 + (s + 1) * stH - 0.36;
          if (wy1 - wy0 < 1.2) continue;
          mk.quad([bm - ww * 0.5, wy0, 0.04], [bm + ww * 0.5, wy0, 0.04], [bm + ww * 0.5, wy1, 0.04], [bm - ww * 0.5, wy1, 0.04], C.glass, M.GLASS, 145, 145, 175, 175);
        }
      }
    }
    return L;
  }

  // NEAR LOD: Full architectural articulation!
  // 1. Main wall plane (recessed behind colonnade on ground story if colonnade=true)
  if (!colonnade) {
    // Rusticated plinth + ground wall
    mk.box(0, 0, -0.02, L, 0.95, 0.14, C.stoneDark, M.STONE, 105, 180, 'kb');
    mk.quad([0, 0.95, 0], [L, 0.95, 0], [L, groundH, 0], [0, groundH, 0], C.stoneDark, M.STONE, 165, 165, 195, 195);
  } else {
    // Deep recessed monumental arched colonnade along street frontage (recessed INWARD by 2.1m — zero street intrusion!)
    const colD = -2.1;
    // Recessed arcade back wall + floor + dark shadowed ceiling
    mk.quad([0, 0, colD], [L, 0, colD], [L, groundH, colD], [0, groundH, colD], C.plaster, M.PLASTER, 95, 95, 130, 130);
    mk.quad([0, 0.06, 0.08], [L, 0.06, 0.08], [L, 0.06, colD], [0, 0.06, colD], C.paving, M.PAVING, 155, 155, 105, 105);
    mk.quad([0, groundH - 0.15, colD], [L, groundH - 0.15, colD], [L, groundH - 0.15, 0], [0, groundH - 0.15, 0], C.stoneDark, M.STONE, 80, 80, 115, 115);
    // End piers closing the colonnade cleanly at u=0 and u=L
    mk.box(0, 0, colD, 1.35, groundH, 0.06, C.stone, M.STONE, 115, 195, 'b');
    mk.box(L - 1.35, 0, colD, L, groundH, 0.06, C.stone, M.STONE, 115, 195, 'b');

    // Split colonnade into left & right segments around the central portal
    const segs = portalCenter >= 0
      ? [[1.35, Math.max(1.35, pL - 0.2)], [Math.min(L - 1.35, pR + 0.2), L - 1.35]]
      : [[1.35, L - 1.35]];
    const ySpring = groundH * 0.62;
    const yApex = groundH - 0.42;

    for (const [s0, s1] of segs) {
      const span = s1 - s0;
      if (span < 3.0) continue;
      const nBays = Math.max(1, Math.round(span / 4.35));
      const bw = span / nBays;
      for (let k = 0; k < nBays; k++) {
        const bu0 = s0 + k * bw;
        const bu1 = bu0 + bw;
        const bm = (bu0 + bu1) * 0.5;
        const pier = 0.44;
        const au0 = bu0 + pier, au1 = bu1 - pier;

        // Pier between bays (paired marble column in front of stone pilaster core)
        if (k > 0) {
          mk.box(bu0 - pier * 0.6, 0, -0.42, bu0 + pier * 0.6, ySpring, 0.04, C.stone, M.STONE, 125, 195, 'b');
          addColumn(mk, bu0 - 0.20, 0.06, ySpring, 0.02, 0.16, true, M.MARBLE, C.marble);
          addColumn(mk, bu0 + 0.20, 0.06, ySpring, 0.02, 0.16, true, M.MARBLE, C.marble);
        } else {
          addColumn(mk, bu0 + 0.20, 0.06, ySpring, 0.02, 0.16, true, M.MARBLE, C.marble);
        }
        if (k === nBays - 1) {
          addColumn(mk, bu1 - 0.20, 0.06, ySpring, 0.02, 0.16, true, M.MARBLE, C.marble);
        }

        // Pointed colonnade arch spandrel (front & inner face + intrados soffit)
        const arch = pointedArchPoints(au0, au1, ySpring, yApex, 3);
        const dArchIn = -0.45;
        for (let i = 0; i < arch.length - 1; i++) {
          const pa = arch[i], pb = arch[i + 1];
          const cu = i < 3 ? bu0 : bu1;
          mk.tri([pa[0], pa[1], 0.04], [pb[0], pb[1], 0.04], [cu, groundH, 0.04], C.stone, M.STONE, 195, 195, 215);
          mk.tri([pb[0], pb[1], dArchIn], [pa[0], pa[1], dArchIn], [cu, groundH, dArchIn], C.stoneDark, M.STONE, 110, 110, 130);
          mk.quad([pa[0], pa[1], dArchIn], [pb[0], pb[1], dArchIn], [pb[0], pb[1], 0.04], [pa[0], pa[1], 0.04], C.ablaq, M.ABLAQ, 95, 95, 165, 165);
        }
        // Spandrel strip above apex
        mk.quad([bu0, yApex, 0.04], [bu1, yApex, 0.04], [bu1, groundH, 0.04], [bu0, groundH, 0.04], C.stone, M.STONE, 205, 205, 220, 220);

        // Recessed glazed doorway / arcade window on back wall
        const dw = Math.min(2.1, (au1 - au0) * 0.64);
        mk.quad([bm - dw * 0.5, 0.10, colD + 0.04], [bm + dw * 0.5, 0.10, colD + 0.04], [bm + dw * 0.5, ySpring + 0.2, colD + 0.04], [bm - dw * 0.5, ySpring + 0.2, colD + 0.04], C.glass, M.GLASS, 95, 95, 120, 120);
        mk.box(bm - dw * 0.5 - 0.06, ySpring - 0.45, colD + 0.02, bm + dw * 0.5 + 0.06, ySpring + 0.25, colD + 0.10, C.wood, M.WOOD, 105, 130, 'k');

        // Hanging warm glowing arcade lantern every alternate bay (at y=3.75m <= 9m -> light.js!)
        if (k % 2 === 0) {
          addLantern(mk, bm, 3.75, -0.95, false);
        }
      }
    }
  }

  // 2. Continuous Mamluk ablaq stringcourse above ground story
  mk.box(-0.02, groundH - 0.10, -0.02, L + 0.02, groundH + 0.68, 0.16, C.ablaq, M.ABLAQ, 185, 220, 'k');

  // 3. Upper wall shaft + turquoise faience frieze + crowning overhanging stone cornice
  const yUp0 = groundH + 0.68;
  mk.quad([0, yUp0, 0], [L, yUp0, 0], [L, faienceY0, 0], [0, faienceY0, 0], C.stone, M.STONE, 195, 195, 232, 232);
  mk.box(-0.02, faienceY0, -0.01, L + 0.02, faienceY1, 0.06, C.faience, M.FAIENCE, 215, 235, 'k');
  mk.quad([0, faienceY1, 0], [L, faienceY1, 0], [L, H, 0], [0, H, 0], C.stoneTrim, M.STONE, 220, 220, 240, 240);
  // Stepped classical/Mamluk cornice
  mk.box(-0.04, H - 0.66, -0.02, L + 0.04, H - 0.34, 0.20, C.stoneTrim, M.STONE, 185, 228, 'k');
  mk.box(-0.06, H - 0.34, -0.02, L + 0.06, H, 0.36, C.stoneTrim, M.STONE, 200, 246, 'k');

  // 4. Rhythmic facade bays across ground (if not colonnade) + upper stories
  if (L >= 4.2) {
    const nBays = Math.max(1, Math.round((L - 1.4) / bayTarget));
    const margin = 0.75;
    const bw = (L - margin * 2) / nBays;
    const upperSpan = faienceY0 - yUp0 - 0.35;
    const stH = upperSpan / stories;

    // Inter-story ablaq/stone belt molding
    for (let s = 1; s < stories; s++) {
      const ym = yUp0 + s * stH;
      const isAblaq = s === 1;
      mk.box(0, ym - 0.14, -0.01, L, ym + (isAblaq ? 0.34 : 0.14), 0.12, isAblaq ? C.ablaq : C.stoneTrim, isAblaq ? M.ABLAQ : M.STONE, 195, 228, 'k');
    }

    for (let k = 0; k < nBays; k++) {
      const bu0 = margin + k * bw;
      const bu1 = bu0 + bw;
      const bm = (bu0 + bu1) * 0.5;

      // Skip bays covered by a projecting portal
      if (bu1 > pL && bu0 < pR) continue;

      // Vertical stone pilaster on bay edge
      if (k > 0 && !(bu0 > pL && bu0 < pR)) {
        mk.box(bu0 - 0.18, yUp0, -0.01, bu0 + 0.18, faienceY0, 0.16, C.stoneTrim, M.STONE, 190, 232, 'k');
      }

      // Ground story arched window (when not an open colonnade)
      if (!colonnade) {
        const ww = clamp(bw * 0.48, 1.15, 2.05);
        addPointedWindow(mk, bm - ww * 0.5, bm + ww * 0.5, 1.38, groundH - 0.65, 0.0, 0.22, {
          matFill: M.GLASS,
          colFill: C.glass,
          frameW: 0.18,
          withMashrabiya: true,
          withScreenTop: true,
          withSill: true,
          halfSegs: 2,
          aoBase: 195,
        });
      }

      // Upper stories: pointed-arch windows with mashrabiya & alternating Islamic stone screens
      for (let s = 0; s < stories; s++) {
        const wy0 = yUp0 + s * stH + (s === 1 ? 0.62 : 0.48);
        const wy1 = yUp0 + (s + 1) * stH - 0.36;
        if (wy1 - wy0 < 1.3) continue;
        const ww = clamp(bw * 0.46, 1.1, 1.95);
        const isTop = s === stories - 1;
        addPointedWindow(mk, bm - ww * 0.5, bm + ww * 0.5, wy0, wy1, 0.0, 0.20, {
          matFill: isTop && k % 2 === 1 ? M.SCREEN : M.GLASS,
          colFill: isTop && k % 2 === 1 ? C.screen : C.glass,
          frameW: 0.16,
          withMashrabiya: !(isTop && k % 2 === 1),
          withScreenTop: isTop && k % 2 === 0,
          withSill: true,
          halfSegs: 2,
          aoBase: 215,
        });
      }
    }
  }

  // 5. Exterior wall-mounted warm Cairo lanterns (m=14 at y=4.1m <= 9m -> picked up by light.js!)
  if (lanternSpacing > 0 && !colonnade) {
    const count = Math.max(1, Math.floor((L - 3.0) / lanternSpacing));
    for (let k = 0; k < count; k++) {
      const lu = lerp(2.2, L - 2.2, count > 1 ? k / (count - 1) : 0.5);
      if (lu > pL - 0.4 && lu < pR + 0.4) continue;
      addLantern(mk, lu, 4.1, 0.02, true);
    }
  }

  return L;
}

// ---- Building 1: Historic Al-Azhar University (BL[4572], 17-vertex footprint, H = 21.7m)

function buildUniversity(meta, hi, plaquesOut) {
  const mk = new Mk();
  const pts = meta.localScene;
  const ptsMap = meta.localMap;
  const n = pts.length;
  const H = meta.h;
  const [x0, x1, y0, y1] = meta.bboxMap;

  // Identify primary street/plaza edges dynamically by length & outward normal (robust even if vertex order shifts)
  const edges = [];
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
    // Outward normal in scene (nx, nz) -> map (nx, -nz)
    const nx = -dz / (L || 1), nz = dx / (L || 1);
    edges.push({ i, a, b, L, nx, nz, nyMap: -nz });
  }

  // Main NW/North entrance portal: longest North-facing edge facing toward El-Azhar St (nyMap > 0.7, nx < 0 -> Edge 14, 23.2m)
  let mainPortalIdx = edges.find((e) => e.L > 18 && e.nyMap > 0.7 && e.nx < 0)?.i ?? 14;
  // Secondary West portal: longest West-facing edge toward Al-Azhar Mosque (nx < -0.7 -> Edge 16, 38.1m)
  let westPortalIdx = edges.find((e) => e.L > 25 && e.nx < -0.7)?.i ?? 16;
  // Grand NNE facade: longest North-East-facing edge (Edge 12, 36.1m)
  let northEastIdx = edges.find((e) => e.L > 25 && e.nyMap > 0.7 && e.nx > 0)?.i ?? 12;

  const merlonEdges = new Set(edges.filter((e) => e.L >= 10).map((e) => e.i));

  // Build all 17 perimeter facades
  for (const e of edges) {
    const isMain = e.i === mainPortalIdx;
    const isWest = e.i === westPortalIdx;
    const isNE = e.i === northEastIdx;
    const hasPortal = isMain || isWest;
    const portalWidth = isMain ? 8.4 : isWest ? 7.2 : 0;

    addFacadeEdge(mk, e.a, e.b, H, {
      groundH: 5.2,
      stories: 3,
      colonnade: false,
      portalCenter: hasPortal ? e.L * 0.5 : -1,
      portalWidth,
      faienceY0: H - 1.5,
      faienceY1: H - 0.85,
      lanternSpacing: isMain || isWest || isNE ? 9.5 : 0,
      bayTarget: 4.95,
    }, hi);

    if (hasPortal) {
      mk.wall(e.a[0], e.a[1], e.b[0], e.b[1], 0);
      addPortal(mk, e.L * 0.5, H, {
        width: portalWidth,
        proj: isMain ? 0.80 : 0.66,
        crownExtra: isMain ? 2.5 : 1.9,
        archH: isMain ? 8.6 : 7.8,
        plaqueAr: isMain ? 'جامعة الأزهر' : '',
        plaqueEn: isMain ? 'AL-AZHAR UNIVERSITY' : '',
        primary: isMain,
      }, hi, plaquesOut, meta);
      // Flanking portal lanterns at street height (y=4.2m <= 9m -> light.js)
      if (hi) {
        mk.wall(e.a[0], e.a[1], e.b[0], e.b[1], 0);
        const halfP = portalWidth * 0.5 - 0.45;
        addLantern(mk, e.L * 0.5 - halfP, 4.2, isMain ? 0.80 : 0.66, true);
        addLantern(mk, e.L * 0.5 + halfP, 4.2, isMain ? 0.80 : 0.66, true);
      }
    }
    mk.resetFrame();
  }

  // Roof slab, parapet, and crowning stepped merlons
  addRoofAndParapet(mk, meta, H, 1.0, hi, merlonEdges);

  // Central monumental Neo-Islamic ribbed dome at max inscribed center (strictly inside polygon!)
  const mainC = findInscribedCenter(ptsMap, x0, x1, y0, y1, 1.2);
  const domeR = clamp(mainC.r * 0.52, 4.2, 5.8);
  addNeoIslamicDome(mk, mainC.x, H, -mainC.y, domeR, hi, {
    drumH: 3.9,
    domeH: 6.4,
    plinthH: 1.75,
    ribCount: 12,
    ribAmp: 0.048,
    finialScale: 1.22,
  });

  // Two wing pavilion domes (strictly inside SW wing and East wing, verified by inscribed clearance!)
  const westWing = findInscribedCenter(ptsMap, x0, mainC.x - 10, y0, y1, 1.2);
  if (westWing.r >= 3.4) {
    addCornerKiosk(mk, westWing.x, H, -westWing.y, clamp(westWing.r * 0.56, 2.2, 3.1), hi);
  }
  const eastWing = findInscribedCenter(ptsMap, mainC.x + 12, x1, y0, y1, 1.2);
  if (eastWing.r >= 3.4) {
    addCornerKiosk(mk, eastWing.x, H, -eastWing.y, clamp(eastWing.r * 0.56, 2.2, 3.1), hi);
  }

  // Subtle rooftop mechanical/courtyard clerestory penthouse on near LOD (strictly inside roof)
  if (hi) {
    mk.resetFrame();
    const ph = findInscribedCenter(ptsMap, mainC.x - 6, mainC.x + 14, y0, mainC.y - 4, 1.5);
    if (ph.r >= 3.2 && Math.hypot(ph.x - mainC.x, ph.y - mainC.y) > domeR + 2.4) {
      mk.box(ph.x - 2.2, H, -ph.y - 1.6, ph.x + 2.2, H + 2.2, -ph.y + 1.6, C.stone, M.STONE, 175, 228, 'b');
      mk.box(ph.x - 2.35, H + 2.1, -ph.y - 1.75, ph.x + 2.35, H + 2.38, -ph.y + 1.75, C.stoneTrim, M.STONE, 210, 245, '');
    }
  }

  return mk;
}

// ---- Building 2: Mashiakhat Al-Azhar (BL[3575], 5-vertex footprint, H = 19.0m)

function buildMashiakha(meta, hi, plaquesOut) {
  const mk = new Mk();
  const pts = meta.localScene;
  const ptsMap = meta.localMap;
  const n = pts.length;
  const H = meta.h;
  const [x0, x1, y0, y1] = meta.bboxMap;

  const edges = [];
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
    const nx = -dz / (L || 1), nz = dx / (L || 1);
    edges.push({ i, a, b, L, nx, nz, nyMap: -nz });
  }

  // Edge 0 (66.3m) runs directly along Al-Azhar Street facing South toward Al-Azhar Mosque (nyMap < -0.8)
  const frontIdx = edges.find((e) => e.L > 50 && e.nyMap < -0.7)?.i ?? 0;
  // Edge 4 (36.5m) faces WNW toward the Al-Azhar preset camera
  const westIdx = edges.find((e) => e.L > 25 && e.nx < -0.7)?.i ?? 4;

  for (const e of edges) {
    const isFront = e.i === frontIdx;
    const isWest = e.i === westIdx;
    const portalWidth = isFront ? 10.6 : isWest ? 6.8 : 0;

    addFacadeEdge(mk, e.a, e.b, H, {
      groundH: 5.4,
      stories: 2,
      colonnade: isFront,
      portalCenter: isFront || isWest ? e.L * 0.5 : -1,
      portalWidth,
      faienceY0: H - 1.5,
      faienceY1: H - 0.85,
      lanternSpacing: isWest ? 9.5 : isFront ? 0 : 14.0,
      bayTarget: isFront ? 4.85 : 4.85,
    }, hi);

    if (isFront || isWest) {
      mk.wall(e.a[0], e.a[1], e.b[0], e.b[1], 0);
      addPortal(mk, e.L * 0.5, H, {
        width: portalWidth,
        proj: isFront ? 0.76 : 0.60,
        crownExtra: isFront ? 2.7 : 1.7,
        archH: isFront ? 8.8 : 7.6,
        plaqueAr: isFront ? 'مشيخة الأزهر' : '',
        plaqueEn: isFront ? 'MASHIAKHAT AL-AZHAR' : '',
        primary: isFront,
      }, hi, plaquesOut, meta);
      if (hi) {
        mk.wall(e.a[0], e.a[1], e.b[0], e.b[1], 0);
        const halfP = portalWidth * 0.5 - 0.55;
        addLantern(mk, e.L * 0.5 - halfP, 4.2, isFront ? 0.76 : 0.60, true);
        addLantern(mk, e.L * 0.5 + halfP, 4.2, isFront ? 0.76 : 0.60, true);
      }
    }
    mk.resetFrame();
  }

  // Roof slab, parapet, and crowning stepped merlons around all 5 facades
  addRoofAndParapet(mk, meta, H, 0.95, hi, null);

  // Central ceremonial ribbed dome strictly inside the 5-vertex footprint
  const mainC = findInscribedCenter(ptsMap, x0, x1, y0, y1, 1.0);
  const domeR = clamp(mainC.r * 0.37, 5.2, 6.3);
  addNeoIslamicDome(mk, mainC.x, H, -mainC.y, domeR, hi, {
    drumH: 3.8,
    domeH: 6.2,
    plinthH: 1.75,
    ribCount: 12,
    ribAmp: 0.048,
    finialScale: 1.25,
  });

  // Up to 4 corner domed kiosks placed strictly inside the polygon near major corners
  const kiosks = [];
  for (let i = 0; i < n; i++) {
    const p = ptsMap[i];
    // Pull corner inward toward mainC until strictly inside with >= 4.2m clearance from all edges
    let placed = null;
    for (let t = 0.22; t <= 0.52; t += 0.04) {
      const kx = lerp(p[0], mainC.x, t);
      const ky = lerp(p[1], mainC.y, t);
      const clr = distToPoly2D(ptsMap, kx, ky);
      const sep = Math.hypot(kx - mainC.x, ky - mainC.y);
      if (clr >= 4.0 && sep >= domeR + 4.4) {
        if (kiosks.every((q) => Math.hypot(kx - q[0], ky - q[1]) >= 8.5)) {
          placed = [kx, ky, Math.min(2.65, clr * 0.55)];
          break;
        }
      }
    }
    if (placed) kiosks.push(placed);
    if (kiosks.length >= 4) break;
  }
  for (const [kx, ky, kr] of kiosks) {
    addCornerKiosk(mk, kx, H, -ky, kr, hi);
  }

  // Decorative central rooftop courtyard parapet framing on near LOD
  if (hi) {
    mk.resetFrame();
    const rBox = domeR + 1.85;
    if (distToPoly2D(ptsMap, mainC.x, mainC.y) > rBox + 1.5) {
      mk.cyl(mainC.x, H, -mainC.y, rBox, rBox, 0.72, 8, C.stoneTrim, M.STONE, 195, 232, true, false);
    }
  }

  return mk;
}

// ---- Pure headless geometry builder (exported for Node unit tests and browser init)

export function buildAzharGeos(prepData, T) {
  const data = prepData || prepAzharUniv({});
  const univPlaques = [];
  const mashPlaques = [];

  const univFar = buildUniversity(data.univ, false, null).geo(T);
  const univNear = buildUniversity(data.univ, true, univPlaques).geo(T);
  const mashFar = buildMashiakha(data.mashiakha, false, null).geo(T);
  const mashNear = buildMashiakha(data.mashiakha, true, mashPlaques).geo(T);

  return {
    univ: { far: univFar, near: univNear, plaques: univPlaques, meta: data.univ },
    mashiakha: { far: mashFar, near: mashNear, plaques: mashPlaques, meta: data.mashiakha },
  };
}

// ---- Bilingual Arabic/English carved entrance plaques (browser CanvasTexture, near LOD only)

function createPlaqueMesh(T, desc, origin, userData) {
  if (typeof document === 'undefined') return null;
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 192;
  const g = canvas.getContext('2d');
  if (!g) return null;

  // Warm carved limestone tablet with subtle recessed border
  g.fillStyle = '#c8b89a';
  g.fillRect(0, 0, 512, 192);
  g.strokeStyle = '#6f5c41';
  g.lineWidth = 10;
  g.strokeRect(8, 8, 496, 176);
  g.strokeStyle = '#b98f46';
  g.lineWidth = 3;
  g.strokeRect(20, 20, 472, 152);

  // Subtle corner diamond accents
  g.fillStyle = '#1f6a60';
  for (const [cx, cy] of [[34, 34], [478, 34], [34, 158], [478, 158]]) {
    g.beginPath();
    g.moveTo(cx, cy - 7); g.lineTo(cx + 7, cy); g.lineTo(cx, cy + 7); g.lineTo(cx - 7, cy);
    g.closePath();
    g.fill();
  }

  // Arabic title + English subtitle
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillStyle = '#241b12';
  g.font = '700 62px "Reem Kufi","Amiri","Noto Naskh Arabic",Georgia,serif';
  g.fillText(desc.ar, 256, 76, 430);
  g.fillStyle = '#3c2e1f';
  g.font = '600 28px Georgia,"Times New Roman",serif';
  g.fillText(desc.en, 256, 138, 430);

  const tex = new T.CanvasTexture(canvas);
  tex.colorSpace = T.SRGBColorSpace;
  tex.anisotropy = 4;

  const mat = new T.MeshStandardMaterial({
    map: tex,
    emissiveMap: tex,
    emissive: new T.Color(0xffd28a),
    emissiveIntensity: 0.05,
    roughness: 0.72,
    metalness: 0.04,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2,
  });

  const geo = new T.PlaneGeometry(desc.width, desc.height);
  const mesh = new T.Mesh(geo, mat);
  mesh.position.set(
    origin[0] + desc.pos[0],
    origin[1] + desc.pos[1],
    origin[2] + desc.pos[2]
  );
  // Orient plane normal (+Z) to face outward along desc.normal
  mesh.rotation.y = Math.atan2(desc.normal[0], desc.normal[2]);
  mesh.castShadow = false;
  mesh.receiveShadow = true;
  mesh.renderOrder = 22;
  mesh.visible = false;
  mesh.matrixAutoUpdate = false;
  mesh.updateMatrix();
  mesh.userData.name = userData.name;
  mesh.userData.info = userData.info;
  return { mesh, mat, tex, geo };
}

// ---- Main browser initialization

export async function initAzharUniv(w, getMarks, prepData) {
  const { T, S, U, cam, phone, mons, gy, dirty } = w;
  while (!getMarks || !getMarks()) {
    await new Promise((r) => setTimeout(r, 120));
  }
  const { mat } = getMarks();
  const data = prepData || prepAzharUniv({ BL: w.BL });
  const built = buildAzharGeos(data, T);

  const items = [];
  const plaqueRecords = [];
  const meshes = [];

  for (const key of ['univ', 'mashiakha']) {
    const entry = built[key];
    const m = entry.meta;
    const g0 = typeof gy === 'function' ? gy(m.cx, m.cy) : 0;
    const origin = [m.cx, g0, -m.cy];
    const ud = { name: m.name, info: m.info };

    const farMesh = new T.Mesh(entry.far, mat);
    farMesh.position.set(origin[0], origin[1], origin[2]);
    farMesh.castShadow = true;
    farMesh.receiveShadow = true;
    farMesh.renderOrder = 21;
    farMesh.userData.name = ud.name;
    farMesh.userData.info = ud.info;
    farMesh.matrixAutoUpdate = false;
    farMesh.updateMatrix();
    S.add(farMesh);
    if (mons) mons.push(farMesh);

    const nearMesh = new T.Mesh(entry.near, mat);
    nearMesh.position.set(origin[0], origin[1], origin[2]);
    nearMesh.castShadow = true;
    nearMesh.receiveShadow = true;
    nearMesh.renderOrder = 21;
    nearMesh.userData.name = ud.name;
    nearMesh.userData.info = ud.info;
    nearMesh.visible = false;
    nearMesh.matrixAutoUpdate = false;
    nearMesh.updateMatrix();
    S.add(nearMesh);
    if (mons) mons.push(nearMesh);

    meshes.push(farMesh, nearMesh);

    const plaques = [];
    for (const desc of entry.plaques) {
      const rec = createPlaqueMesh(T, desc, origin, ud);
      if (rec) {
        S.add(rec.mesh);
        plaques.push(rec.mesh);
        plaqueRecords.push(rec);
        meshes.push(rec.mesh);
      }
    }

    items.push({
      x: origin[0],
      z: origin[2],
      r: m.r,
      far: farMesh,
      near: nearMesh,
      plaques,
      isNear: false,
    });
  }

  const NR = phone ? 380 : 620;
  const HYS = 28;
  const NR_IN = NR - HYS * 0.5;
  const NR_OUT = NR + HYS * 0.5;
  const PLAQUE_D = NR * 0.72;
  let lastNight = -1;

  const frame = () => {
    const p = cam.position;
    let changed = false;
    for (let i = 0; i < items.length; i++) {
      const it = items[i];
      const dx = p.x - it.x;
      const dz = p.z - it.z;
      const dy = p.y > 60 ? (p.y - 60) * 0.8 : 0;
      const d = Math.hypot(dx, dz, dy) - it.r;
      const nextNear = it.isNear ? d < NR_OUT : d < NR_IN;
      if (nextNear !== it.isNear) {
        it.isNear = nextNear;
        it.near.visible = nextNear;
        it.far.visible = !nextNear;
        changed = true;
      }
      const showPlaque = it.isNear && d < PLAQUE_D;
      for (let k = 0; k < it.plaques.length; k++) {
        if (it.plaques[k].visible !== showPlaque) {
          it.plaques[k].visible = showPlaque;
          changed = true;
        }
      }
    }
    const nt = U?.uNight?.value || 0;
    if (Math.abs(nt - lastNight) > 0.005) {
      lastNight = nt;
      const em = 0.04 + nt * 0.45;
      for (let i = 0; i < plaqueRecords.length; i++) {
        plaqueRecords[i].mat.emissiveIntensity = em;
      }
    }
    if (changed && typeof dirty === 'function') dirty();
  };

  const dispose = () => {
    for (const it of items) {
      S.remove(it.far);
      S.remove(it.near);
      it.far.geometry.dispose();
      it.near.geometry.dispose();
      if (mons) {
        let idx = mons.indexOf(it.far);
        if (idx >= 0) mons.splice(idx, 1);
        idx = mons.indexOf(it.near);
        if (idx >= 0) mons.splice(idx, 1);
      }
    }
    for (const rec of plaqueRecords) {
      S.remove(rec.mesh);
      rec.geo.dispose();
      rec.mat.dispose();
      rec.tex.dispose();
    }
  };

  frame();
  if (typeof dirty === 'function') dirty();
  return { frame, meshes, dispose };
}
