// Ramses Station (Misr Station, BL[4714] head-house + BL[3623] vaulted train shed)
// and Misr Station Mosque (BL[4705]) on Ramses Square, Cairo.
// Self-contained ES module: reuses landmarks.js's shared `marks.mat` (zero new building shader compiles),
// emits m=14 warm lanterns picked up automatically by light.js, and exports a pure headless geometry builder.

const TAU = Math.PI * 2;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;

// Verified OSM footprints (metres: [x_east, y_north]) used as resilient fallbacks if BL is omitted or reordered.
const FALLBACK = {
  headhouse: {
    idx: 4714,
    name: 'Ramses Station',
    info: 'Cairo’s historic main railway terminal (Misr Station) on Ramses Square, rebuilt in grand Neo-Mamluk style in the 1920s. Footprint mapped; Arabesque facades, domes, station clock, and arched concourse portals modelled.',
    h: 17.5,
    pts: [
      [499.3, 1511.5], [474.9, 1557.0], [567.0, 1604.1], [565.2, 1607.4],
      [561.3, 1605.4], [559.2, 1609.4], [446.2, 1550.0], [444.2, 1553.9],
      [421.0, 1541.8], [429.1, 1526.7], [434.3, 1529.5], [432.7, 1532.5],
      [459.0, 1546.3], [461.8, 1541.0], [462.8, 1541.5], [490.0, 1490.2],
      [732.9, 1617.7], [726.0, 1630.7],
    ],
  },
  shed: {
    idx: 3623,
    name: 'Ramses Station',
    info: 'Cairo’s historic main railway terminal (Misr Station) on Ramses Square, rebuilt in grand Neo-Mamluk style in the 1920s. Multi-bay vaulted iron-and-glass railway train shed modelled on its real platform footprint.',
    h: 18.3,
    pts: [
      [499.3, 1511.6], [667.5, 1599.9], [645.5, 1644.2], [475.0, 1557.0],
    ],
  },
  mosque: {
    idx: 4705,
    name: 'Misr Station Mosque',
    info: 'Historic Cairene mosque standing beside Misr Station on Ramses Square. Footprint mapped; Mamluk-revival stone facades, ribbed dome, slender minaret, and qibla bay modelled.',
    h: 10.7,
    pts: [
      [421.7, 1505.0], [425.4, 1509.8], [409.0, 1522.5], [395.8, 1505.7],
      [412.2, 1492.9], [416.9, 1498.9], [418.4, 1498.4], [421.4, 1499.6],
      [422.7, 1502.3],
    ],
  },
};

// Material IDs matching landmarks.js `marks.mat` (+32 sets `uq=true` to suppress excess night floodlighting on masonry)
const M = {
  STONE: 0,
  PLASTER: 1,
  MARBLE: 2,
  IRON: 3,
  GLASS: 4,
  BRASS: 5,
  WOOD: 6,
  ABLAQ: 10,
  FAIENCE: 11,
  PAVING: 12,
  LANTERN: 14,
  VEIN: 18,
  SKYLIGHT: 22,
  SCREEN: 31,
};
const UQ = 32;

// Calibrated palette (landmarks.js multiplies aC.rgb by 2.32 -> 110 is neutral 1.0)
const C = {
  stone: [118, 111, 100],
  stoneDark: [104, 97, 87],
  stoneTrim: [130, 123, 111],
  dome: [124, 116, 104],
  plaster: [128, 122, 112],
  marble: [110, 108, 105],
  vein: [115, 110, 103],
  iron: [84, 88, 92],
  ironDark: [62, 66, 70],
  ironRoof: [96, 100, 103],
  ablaq: [118, 111, 103],
  faience: [112, 115, 115],
  glass: [112, 112, 114],
  glassRoof: [122, 126, 130],
  wood: [158, 142, 126],
  screen: [118, 113, 104],
  brass: [120, 115, 106],
  paving: [122, 118, 112],
  platform: [104, 100, 95],
  lantern: [255, 198, 112],
};

// ---- 2D polygon utilities (map coords [x_east, y_north], CCW positive area)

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

function findInscribedCenter(pts, xMin, xMax, yMin, yMax, step = 1.0, filter = null) {
  let bestX = 0, bestY = 0, bestD = -1e9;
  for (let x = xMin; x <= xMax; x += step) {
    for (let y = yMin; y <= yMax; y += step) {
      if (filter && !filter(x, y)) continue;
      const d = distToPoly2D(pts, x, y);
      if (d > bestD) { bestD = d; bestX = x; bestY = y; }
    }
  }
  const rStep = step * 0.25;
  for (let x = bestX - step; x <= bestX + step; x += rStep) {
    for (let y = bestY - step; y <= bestY + step; y += rStep) {
      if (filter && !filter(x, y)) continue;
      const d = distToPoly2D(pts, x, y);
      if (d > bestD) { bestD = d; bestX = x; bestY = y; }
    }
  }
  return { x: bestX, y: bestY, r: bestD };
}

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
      tris.push([V[0], V[1], V[2]]);
      V.splice(1, 1);
    }
  }
  if (V.length === 3) tris.push([V[0], V[1], V[2]]);
  return tris;
}

function insetRing(pts, inset) {
  const n = pts.length;
  const out = new Array(n);
  for (let i = 0; i < n; i++) {
    const p0 = pts[(i + n - 1) % n], p1 = pts[i], p2 = pts[(i + 1) % n];
    const dx1 = p1[0] - p0[0], dy1 = p1[1] - p0[1], l1 = Math.hypot(dx1, dy1) || 1;
    const dx2 = p2[0] - p1[0], dy2 = p2[1] - p1[1], l2 = Math.hypot(dx2, dy2) || 1;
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

function locateBuilding(BL, fb, byNameOnly = false) {
  if (!Array.isArray(BL)) return -1;
  const x0 = Math.round(fb.pts[0][0] * 10), y0 = Math.round(fb.pts[0][1] * 10);
  const nv = fb.pts.length;
  const nameRe = fb.name ? new RegExp(fb.name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'i') : null;
  const matchVertex = (b) => {
    const r = b?.[4]?.[0];
    if (!r) return false;
    const n = r.length / 2;
    if (Math.abs(n - nv) > 2) return false;
    return Math.hypot(r[0] - x0, r[1] - y0) < 40;
  };
  const bAt = BL[fb.idx];
  if (bAt && (matchVertex(bAt) || (byNameOnly && nameRe && bAt[2] && nameRe.test(bAt[2])))) {
    return fb.idx;
  }
  if (byNameOnly && nameRe) {
    for (let i = 0; i < BL.length; i++) {
      const b = BL[i];
      if (b?.[2] && nameRe.test(b[2]) && Math.abs((b[4]?.[0]?.length || 0) / 2 - nv) <= 2) return i;
    }
  }
  for (let i = 0; i < BL.length; i++) {
    if (matchVertex(BL[i])) return i;
  }
  return -1;
}

function buildMeta(BL, fb, byNameOnly = false) {
  const idx = locateBuilding(BL, fb, byNameOnly);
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
    // Suppress generic box while keeping collision solid (inBuilding) and rooftop height
    b[5] = 9;
  }
  if (signedArea2D(pts) < 0) pts.reverse();

  let sx = 0, sy = 0, x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (const [x, y] of pts) {
    sx += x; sy += y;
    if (x < x0) x0 = x; if (x > x1) x1 = x;
    if (y < y0) y0 = y; if (y > y1) y1 = y;
  }
  const cx = sx / pts.length, cy = sy / pts.length;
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

export function prepRamses({ BL } = {}) {
  return {
    headhouse: buildMeta(BL, FALLBACK.headhouse, false),
    shed: buildMeta(BL, FALLBACK.shed, true),
    mosque: buildMeta(BL, FALLBACK.mosque, true),
  };
}

// ---- Geometry Builder (`Mk`) matching landmarks.js `marks.mat` attributes

class Mk {
  constructor() {
    this.p = [];
    this.n = [];
    this.c = [];
    this.m = [];
    this.i = [];
    this.uq = 0;
    this.resetFrame();
  }

  resetFrame() {
    this.ox = 0; this.oy = 0; this.oz = 0;
    this.tx = 1; this.tz = 0;
    this.nx = 0; this.nz = 1;
    return this;
  }

  // Right-handed wall-local frame along scene segment A(ax,az) -> B(bx,bz):
  //   u = tangent (0..L), y = up (+Y), d = outward normal (-tz, 0, +tx)
  wall(ax, az, bx, bz, y0 = 0) {
    const dx = bx - ax, dz = bz - az;
    const L = Math.hypot(dx, dz) || 1;
    this.ox = ax; this.oy = y0; this.oz = az;
    this.tx = dx / L; this.tz = dz / L;
    this.nx = -this.tz; this.nz = this.tx;
    return L;
  }

  // Arbitrary right-handed horizontal frame at origin (ox, oy, oz) with X-axis (ux, uz) and Z-axis (-uz, ux)
  frame(ox, oy, oz, ux, uz) {
    const L = Math.hypot(ux, uz) || 1;
    this.ox = ox; this.oy = oy; this.oz = oz;
    this.tx = ux / L; this.tz = uz / L;
    this.nx = -this.tz; this.nz = this.tx;
    return this;
  }

  toLocal(u, y, d) {
    return [
      this.ox + u * this.tx + d * this.nx,
      this.oy + y,
      this.oz + u * this.tz + d * this.nz,
    ];
  }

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
    const em = matId === M.GLASS || matId === M.LANTERN || matId === M.SKYLIGHT || matId === M.SCREEN;
    const mid = (matId | 0) + (this.uq && !em && matId < 32 ? UQ : 0);
    this.m.push(mid, 0, 0, 0);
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

  box(x0, y0, z0, x1, y1, z1, rgb, matId, aoB = 190, aoT = 235, skip = '') {
    if (x1 <= x0 + 1e-5 || y1 <= y0 + 1e-5 || z1 <= z0 + 1e-5) return;
    if (!skip.includes('f')) this.quad([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], rgb, matId, aoB, aoB, aoT, aoT);
    if (!skip.includes('k')) this.quad([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], rgb, matId, aoB, aoB, aoT, aoT);
    if (!skip.includes('r')) this.quad([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], rgb, matId, aoB, aoB, aoT, aoT);
    if (!skip.includes('l')) this.quad([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], rgb, matId, aoB, aoB, aoT, aoT);
    if (!skip.includes('t')) this.quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], rgb, matId, aoT, aoT, aoT, aoT);
    if (!skip.includes('b')) this.quad([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], rgb, matId, aoB * 0.72, aoB * 0.72, aoB * 0.72, aoB * 0.72);
  }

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

// ---- Shared Neo-Mamluk Architectural Primitives

function pointedArchPoints(u0, u1, yS, yA, halfSegs = 3) {
  const um = (u0 + u1) * 0.5;
  const hw = (u1 - u0) * 0.5;
  const rise = Math.max(0.05, yA - yS);
  const pts = [];
  for (let i = 0; i <= halfSegs * 2; i++) {
    const s = i / halfSegs - 1;
    const t = 1 - Math.abs(s);
    const y = yS + rise * Math.pow(Math.sin(t * Math.PI * 0.5), 0.78);
    const u = um + Math.sign(s) * hw * Math.pow(Math.abs(s), 0.88);
    pts.push([u, y]);
  }
  return pts;
}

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

  if (frameW > 0.01) {
    mk.box(u0 - frameW, y0, dBase, u0, y1 + frameW, dWall, colTrim, M.STONE, aoBase - 25, aoBase + 15, 'krbt');
    mk.box(u1, y0, dBase, u1 + frameW, y1 + frameW, dWall, colTrim, M.STONE, aoBase - 25, aoBase + 15, 'klbt');
    mk.box(u0 - frameW, y1, dBase, u1 + frameW, y1 + frameW, dWall, colTrim, M.STONE, aoBase, aoBase + 20, 'kb');
  }

  mk.quad([u0, y0, dIn], [u1, y0, dIn], [u1, y1, dIn], [u0, y1, dIn], colFill, matFill, aoBase * 0.72, aoBase * 0.72, aoBase * 0.85, aoBase * 0.85);

  if (withScreenTop) {
    const dScr = dIn + 0.03;
    mk.quad([u0 + 0.03, yS - 0.10, dScr], [u1 - 0.03, yS - 0.10, dScr], [u1 - 0.03, y1 - 0.02, dScr], [u0 + 0.03, y1 - 0.02, dScr], C.screen, M.SCREEN, 150, 150, 180, 180);
  }

  if (withMashrabiya) {
    const um = (u0 + u1) * 0.5;
    const dW = dIn + 0.05;
    mk.quad([um - 0.045, y0, dW], [um + 0.045, y0, dW], [um + 0.045, yS + 0.04, dW], [um - 0.045, yS + 0.04, dW], C.wood, M.WOOD, 145, 145, 175, 175);
    mk.quad([u0, yS - 0.06, dW], [u1, yS - 0.06, dW], [u1, yS + 0.03, dW], [u0, yS + 0.03, dW], C.wood, M.WOOD, 150, 150, 172, 172);
  }

  // Jamb & sill reveals
  mk.quad([u0, y0, dIn], [u0, y0, dWall], [u0, yS, dWall], [u0, yS, dIn], colTrim, M.STONE, 105, 175, 195, 115);
  mk.quad([u1, y0, dWall], [u1, y0, dIn], [u1, yS, dIn], [u1, yS, dWall], colTrim, M.STONE, 175, 105, 115, 195);
  mk.quad([u0, y0, dWall], [u1, y0, dWall], [u1, y0, dIn], [u0, y0, dIn], colTrim, M.STONE, 200, 200, 125, 125);

  const midIdx = halfSegs;
  for (let i = 0; i < arch.length - 1; i++) {
    const a = arch[i], b = arch[i + 1];
    const cornerU = i < midIdx ? u0 : u1;
    mk.tri([a[0], a[1], dWall], [b[0], b[1], dWall], [cornerU, y1, dWall], colTrim, M.STONE, aoBase, aoBase, aoBase + 10);
    mk.quad([a[0], a[1], dIn], [b[0], b[1], dIn], [b[0], b[1], dWall], [a[0], a[1], dWall], colTrim, M.STONE, 95, 95, 155, 155);
  }

  if (withSill) {
    mk.box(u0 - frameW - 0.06, y0 - 0.14, dBase, u1 + frameW + 0.06, y0, dWall + 0.10, colTrim, M.STONE, 145, 225, 'k');
  }
}

function addColumn(mk, u, y0, y1, d, r, hi, colMat = M.MARBLE, colRgb = C.marble) {
  const segs = hi ? 7 : 5;
  const bh = Math.min(0.45, (y1 - y0) * 0.12);
  const ch = Math.min(0.42, (y1 - y0) * 0.11);
  mk.box(u - r * 1.45, y0, d - r * 1.45, u + r * 1.45, y0 + bh, d + r * 1.45, C.stoneTrim, M.STONE, 120, 205, 'b');
  mk.cyl(u, y0 + bh, d, r, r * 0.92, y1 - y0 - bh - ch, segs, colRgb, colMat, 180, 225, false, false);
  mk.cyl(u, y1 - ch, d, r * 0.92, r * 1.38, ch * 0.7, segs, C.stoneTrim, M.STONE, 175, 220, false, false);
  mk.box(u - r * 1.5, y1 - ch * 0.3, d - r * 1.5, u + r * 1.5, y1, d + r * 1.5, C.stoneTrim, M.STONE, 165, 225, '');
}

function addMerlon(mk, uCenter, yBase, dFront, dBack, w = 0.92, h = 0.88) {
  const h1 = h * 0.46;
  mk.box(uCenter - w * 0.50, yBase, dBack, uCenter + w * 0.50, yBase + h1, dFront, C.stoneTrim, M.STONE, 208, 236, 'b');
  mk.box(uCenter - w * 0.24, yBase + h1, dBack, uCenter + w * 0.24, yBase + h, dFront, C.stoneTrim, M.STONE, 230, 250, 'b');
}

// Warm glowing Islamic lantern (m=14 at y <= 8.5m -> automatically picked up by light.js!)
function addLantern(mk, u, y, d, wallMounted = true) {
  if (wallMounted) {
    mk.box(u - 0.05, y + 0.28, d - 0.02, u + 0.05, y + 0.36, d + 0.36, C.brass, M.BRASS, 170, 210, 'k');
    d += 0.32;
  } else {
    mk.box(u - 0.03, y + 0.28, d - 0.03, u + 0.03, y + 1.15, d + 0.03, C.brass, M.BRASS, 160, 195, '');
  }
  mk.cyl(u, y + 0.16, d, 0.21, 0.04, 0.18, 6, C.brass, M.BRASS, 190, 230, true, false);
  mk.cyl(u, y - 0.28, d, 0.03, 0.16, 0.10, 6, C.brass, M.BRASS, 180, 210, false, true);
  mk.cyl(u, y - 0.18, d, 0.16, 0.19, 0.34, 6, C.lantern, M.LANTERN, 255, 255, false, false);
}

// Gilded brass crescent finial (`hilal`) atop domes & minaret
function addFinial(mk, cx, y0, cz, s = 1.0, hi = true) {
  const segs = hi ? 6 : 5;
  mk.cyl(cx, y0 - 0.12 * s, cz, 0.13 * s, 0.045 * s, 2.30 * s, segs, C.brass, M.BRASS, 225, 255, true, false);
  for (const [gy, gr] of [[0.45, 0.26], [1.02, 0.20], [1.52, 0.15]]) {
    mk.lathe(cx, cz, [
      [0.04 * s, y0 + (gy - gr) * s, 220],
      [gr * s, y0 + gy * s, 250],
      [0.04 * s, y0 + (gy + gr) * s, 255],
    ], segs, C.brass, M.BRASS);
  }
  const cy = y0 + 2.48 * s, cr = 0.42 * s, ct = 0.065 * s;
  const nC = hi ? 5 : 4;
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

// Neo-Mamluk ribbed dome on octagonal drum with ablaq band, turquoise faience collar, clerestory screens & brass finial
function addNeoMamlukDome(mk, cx, yBase, cz, R, hi = true, opts = {}) {
  const {
    drumH = R * 0.65,
    domeH = R * 1.15,
    plinthH = R * 0.30,
    ribCount = 12,
    ribAmp = 0.046,
    finialScale = Math.max(0.65, R * 0.22),
    withClerestory = true,
  } = opts;
  mk.resetFrame();

  const pR = R * 1.12;
  mk.cyl(cx, yBase - 0.15, cz, pR, pR * 1.04, plinthH + 0.15, 8, C.stone, M.STONE, 165, 220, true, false);

  const yDrum0 = yBase + plinthH;
  const yDrum1 = yDrum0 + drumH;
  mk.cyl(cx, yDrum0, cz, R * 1.02, R * 1.02, drumH, 8, C.stone, M.STONE, 195, 232, false, false);
  mk.cyl(cx, yDrum0 + 0.06, cz, R * 1.045, R * 1.045, Math.min(0.66, drumH * 0.24), 8, C.ablaq, M.ABLAQ, 200, 225, false, false);
  const fH = Math.min(0.58, drumH * 0.20);
  mk.cyl(cx, yDrum1 - fH - 0.22, cz, R * 1.04, R * 1.04, fH, 8, C.faience, M.FAIENCE, 220, 238, false, false);
  mk.cyl(cx, yDrum1 - 0.22, cz, R * 1.09, R * 1.12, 0.26, 8, C.stoneTrim, M.STONE, 215, 248, true, true);

  if (hi && withClerestory && drumH >= 2.0) {
    const sideHalf = R * 1.02 * Math.tan(Math.PI / 8);
    const apothem = R * 1.02 * Math.cos(Math.PI / 8);
    for (let k = 0; k < 8; k++) {
      const a = ((k + 0.5) / 8) * TAU;
      const nx = Math.cos(a), nz = Math.sin(a);
      const tx = nz, tz = -nx;
      const fx = cx + nx * apothem, fz = cz + nz * apothem;
      const L = mk.wall(fx - tx * sideHalf, fz - tz * sideHalf, fx + tx * sideHalf, fz + tz * sideHalf, 0);
      const ww = Math.min(L * 0.52, 1.45);
      const wy0 = yDrum0 + drumH * 0.24, wy1 = yDrum1 - fH - 0.30;
      if (wy1 > wy0 + 0.65) {
        addPointedWindow(mk, (L - ww) * 0.5, (L + ww) * 0.5, wy0, wy1, 0.0, 0.16, {
          matFill: M.SCREEN,
          colFill: C.screen,
          frameW: 0.13,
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

  const yDome0 = yDrum1 + 0.04;
  const rDome = R * 0.96;
  const steps = hi ? 7 : 5;
  const segs = hi ? ribCount * 2 : 12;
  const prof = [];
  for (let j = 0; j <= steps; j++) {
    const t = j / steps;
    const r = t >= 1 ? 0.01 : rDome * Math.pow(Math.cos(t * Math.PI * 0.5), 0.78) * (1 + 0.05 * Math.sin(t * Math.PI));
    const y = yDome0 + domeH * Math.pow(Math.sin(t * Math.PI * 0.5), 0.92);
    prof.push([r, y, lerp(195, 255, t)]);
  }
  mk.lathe(cx, cz, prof, segs, C.dome, M.STONE, hi ? ribAmp : 0, hi ? ribCount : 0);
  addFinial(mk, cx, yDome0 + domeH, cz, finialScale, hi);
}

function addRoofAndParapet(mk, meta, H, parapetH, hi, merlonEdges = null, skipInnerEdges = null) {
  mk.resetFrame();
  const ptsMap = meta.localMap;
  const ptsSc = meta.localScene;
  const n = ptsSc.length;

  const tris = triangulateCCW(ptsMap);
  const oRoof = mk.p.length / 3;
  for (let i = 0; i < n; i++) {
    mk.v(ptsSc[i][0], H, ptsSc[i][1], 0, 1, 0, C.paving, M.PAVING, 225);
  }
  for (const [a, b, c] of tris) {
    mk.i.push(oRoof + a, oRoof + b, oRoof + c);
  }

  const thick = 0.58;
  const innerMap = insetRing(ptsMap, thick);
  const innerSc = innerMap.map(([x, y]) => [x, -y]);
  const yP = H + parapetH;

  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const a = ptsSc[i], b = ptsSc[j];
    const ia = innerSc[i], ib = innerSc[j];
    mk.quad([a[0], H, a[1]], [b[0], H, b[1]], [b[0], yP, b[1]], [a[0], yP, a[1]], C.stoneTrim, M.STONE, 212, 212, 240, 240);
    mk.quad([ib[0], H, ib[1]], [ia[0], H, ia[1]], [ia[0], yP, ia[1]], [ib[0], yP, ib[1]], C.stone, M.STONE, 175, 175, 220, 220);
    mk.quad([a[0], yP, a[1]], [b[0], yP, b[1]], [ib[0], yP, ib[1]], [ia[0], yP, ia[1]], C.stoneTrim, M.STONE, 242, 242, 240, 240);

    if (hi && (!merlonEdges || merlonEdges.has(i)) && !(skipInnerEdges && skipInnerEdges.has(i))) {
      const L = mk.wall(a[0], a[1], b[0], b[1], 0);
      if (L >= 4.0) {
        // Dense stepped merlons on front Ramses Square facades; clean rhythmic merlons on long 120-274m wings
        const activeL = L > 180 ? 84.0 : L > 100 ? 64.0 : L;
        const spacing = L > 90 ? 4.8 : 2.85;
        const count = Math.max(2, Math.floor((activeL - 1.4) / spacing));
        const step = (activeL - 1.6) / count;
        for (let k = 0; k < count; k++) {
          const u = 0.8 + (k + 0.5) * step;
          addMerlon(mk, u, yP, 0.02, -0.34, 0.88, 0.84);
        }
      }
      mk.resetFrame();
    }
  }
}

// ============================================================================
// 1. RAMSES STATION HEAD-HOUSE & WINGS (BL[4714], 18-vert footprint, H = 17.5m)
// ============================================================================

// Iconic Misr Station Grand Central Entrance Portal (Pishtaq) on Ramses Square facade:
// Sweeping Mamluk ablaq outer arch, recessed triple-arched glazed concourse portal,
// station facade clock medallion, bilingual plaque, turquoise faience frieze & stepped merlons.
function addStationGrandPortal(mk, uCenter, H, hi, plaquesOut, clocksOut, meta) {
  const width = 16.4;
  const proj = 0.92;
  const crownExtra = 3.9;
  const yTop = H + crownExtra;
  const u0 = uCenter - width * 0.5;
  const u1 = uCenter + width * 0.5;
  const pierW = 2.65;
  const archU0 = u0 + pierW;
  const archU1 = u1 - pierW;
  const archH = 10.9;
  const ySpring = 6.9;

  // Ground paving steps & foundation skirt (-0.8m)
  mk.box(u0 - 0.25, -0.8, -0.1, u1 + 0.25, 0.24, proj + 0.55, C.paving, M.PAVING, 110, 190, 'b');

  // Left & right massive projecting limestone piers + upper portal wall above arch
  mk.box(u0, 0.0, -0.2, archU0, yTop, proj, C.stone, M.STONE, 125, 232, 'kb');
  mk.box(archU1, 0.0, -0.2, u1, yTop, proj, C.stone, M.STONE, 125, 232, 'kb');
  mk.box(archU0, archH, -0.2, archU1, yTop, proj, C.stone, M.STONE, 190, 240, 'kb');

  // Ablaq horizontal bands on flanking piers
  mk.box(u0 - 0.04, 5.4, -0.1, archU0 + 0.04, 6.2, proj + 0.09, C.ablaq, M.ABLAQ, 185, 222, 'k');
  mk.box(archU1 - 0.04, 5.4, -0.1, u1 + 0.04, 6.2, proj + 0.09, C.ablaq, M.ABLAQ, 185, 222, 'k');

  if (!hi) {
    // FAR LOD: recessed glazed concourse quad, faience frieze, clock surround & crowning cornice
    mk.quad([archU0, 0.24, -0.12], [archU1, 0.24, -0.12], [archU1, archH, -0.12], [archU0, archH, -0.12], C.glass, M.GLASS, 115, 115, 165, 165);
    mk.box(u0 + 0.3, archH + 0.5, proj, u1 - 0.3, archH + 1.4, proj + 0.07, C.faience, M.FAIENCE, 210, 235, 'k');
    // Distant clock medallion silhouette
    mk.box(uCenter - 1.5, archH + 2.4, proj, uCenter + 1.5, archH + 5.4, proj + 0.14, C.stoneTrim, M.STONE, 210, 245, 'k');
    mk.quad([uCenter - 1.15, archH + 2.75, proj + 0.17], [uCenter + 1.15, archH + 2.75, proj + 0.17], [uCenter + 1.15, archH + 5.05, proj + 0.17], [uCenter - 1.15, archH + 5.05, proj + 0.17], C.lantern, M.LANTERN, 235, 235, 245, 245);
    mk.box(u0 - 0.22, yTop - 0.65, -0.2, u1 + 0.22, yTop, proj + 0.30, C.stoneTrim, M.STONE, 200, 248, 'k');
    return;
  }

  // NEAR LOD: Deep recessed concourse vestibule (-1.75m) with triple-arched glazed railway portal!
  const dBack = proj - 1.75;
  // Vestibule side reveals & paved floor
  mk.quad([archU0, 0.24, dBack], [archU0, 0.24, proj], [archU0, ySpring, proj], [archU0, ySpring, dBack], C.vein, M.VEIN, 95, 165, 185, 105);
  mk.quad([archU1, 0.24, proj], [archU1, 0.24, dBack], [archU1, ySpring, dBack], [archU1, ySpring, proj], C.vein, M.VEIN, 165, 95, 105, 185);
  mk.quad([archU0, 0.24, proj], [archU1, 0.24, proj], [archU1, 0.24, dBack], [archU0, 0.24, dBack], C.paving, M.PAVING, 165, 165, 110, 110);

  // Back wall: glazed triple-arched concourse entrance with carved wood mullions & marble columns
  const span = archU1 - archU0;
  const subW = span / 3;
  const doorArchH = 7.4;
  const doorSpring = 5.4;
  // Upper Islamic screen tympanum above the triple doors (fills arch space cleanly)
  mk.quad([archU0, doorArchH, dBack], [archU1, doorArchH, dBack], [archU1, archH, dBack], [archU0, archH, dBack], C.screen, M.SCREEN, 130, 130, 175, 175);
  // Warm interior concourse glass behind the 3 arches
  mk.quad([archU0, 0.24, dBack], [archU1, 0.24, dBack], [archU1, doorArchH, dBack], [archU0, doorArchH, dBack], C.glass, M.GLASS, 110, 110, 155, 155);

  for (let k = 0; k < 3; k++) {
    const su0 = archU0 + k * subW;
    const su1 = su0 + subW;
    const sm = (su0 + su1) * 0.5;
    // Carved timber mullions & transom inside each glazed concourse arch
    mk.quad([sm - 0.06, 0.24, dBack + 0.06], [sm + 0.06, 0.24, dBack + 0.06], [sm + 0.06, doorArchH - 0.1, dBack + 0.06], [sm - 0.06, doorArchH - 0.1, dBack + 0.06], C.wood, M.WOOD, 110, 110, 145, 145);
    mk.quad([su0 + 0.12, 3.85, dBack + 0.06], [su1 - 0.12, 3.85, dBack + 0.06], [su1 - 0.12, 4.08, dBack + 0.06], [su0 + 0.12, 4.08, dBack + 0.06], C.wood, M.WOOD, 120, 120, 145, 145);
    // Pointed arch spandrel for each of the 3 entrance arches
    const subArch = pointedArchPoints(su0 + 0.18, su1 - 0.18, doorSpring, doorArchH - 0.15, 3);
    for (let i = 0; i < subArch.length - 1; i++) {
      const pa = subArch[i], pb = subArch[i + 1];
      const cu = i < 3 ? su0 : su1;
      mk.tri([pa[0], pa[1], dBack + 0.14], [pb[0], pb[1], dBack + 0.14], [cu, doorArchH, dBack + 0.14], C.stoneTrim, M.STONE, 155, 155, 180);
    }
    if (k > 0) {
      addColumn(mk, su0, 0.24, doorSpring, dBack + 0.16, 0.19, true, M.MARBLE, C.marble);
    }
  }

  // Grand outer monumental Mamluk ablaq pointed arch & deep coffered intrados
  const mainArch = pointedArchPoints(archU0, archU1, ySpring, archH, 6);
  for (let i = 0; i < mainArch.length - 1; i++) {
    const pa = mainArch[i], pb = mainArch[i + 1];
    const cu = i < 6 ? archU0 : archU1;
    mk.tri([pa[0], pa[1], proj], [pb[0], pb[1], proj], [cu, archH, proj], C.ablaq, M.ABLAQ, 195, 195, 220);
    mk.quad([pa[0], pa[1], dBack], [pb[0], pb[1], dBack], [pb[0], pb[1], proj], [pa[0], pa[1], proj], C.ablaq, M.ABLAQ, 85, 85, 160, 160);
  }

  // Paired pale marble columns framing the monumental arch & outer pier edges
  addColumn(mk, archU0 - 0.22, 0.24, ySpring + 0.18, proj + 0.10, 0.24, true, M.MARBLE, C.marble);
  addColumn(mk, archU1 + 0.22, 0.24, ySpring + 0.18, proj + 0.10, 0.24, true, M.MARBLE, C.marble);
  addColumn(mk, u0 + 0.42, 0.24, ySpring + 0.18, proj + 0.08, 0.23, true, M.VEIN, C.vein);
  addColumn(mk, u1 - 0.42, 0.24, ySpring + 0.18, proj + 0.08, 0.23, true, M.VEIN, C.vein);

  // Decorative niche windows on the left & right flanking piers (upper story)
  for (const pu of [u0 + pierW * 0.5, u1 - pierW * 0.5]) {
    addPointedWindow(mk, pu - 0.65, pu + 0.65, 12.2, 15.8, proj, 0.20, {
      matFill: M.SCREEN,
      colFill: C.screen,
      frameW: 0.14,
      withMashrabiya: false,
      withSill: true,
      halfSegs: 2,
      aoBase: 215,
    });
  }

  // Ablaq band + Turquoise faience frieze + Bilingual Plaque (`محطة مصر — RAMSES STATION`)
  mk.box(u0 - 0.10, archH - 0.10, proj - 0.04, u1 + 0.10, archH + 0.42, proj + 0.16, C.ablaq, M.ABLAQ, 195, 228, 'k');
  const yPl0 = archH + 0.46;
  const yPl1 = archH + 1.92;
  mk.box(u0 + 0.28, yPl0, proj - 0.02, u1 - 0.28, yPl1, proj + 0.08, C.faience, M.FAIENCE, 210, 235, 'k');
  mk.box(u0 - 0.12, yPl1, proj - 0.02, u1 + 0.12, yPl1 + 0.28, proj + 0.20, C.stoneTrim, M.STONE, 200, 242, 'k');

  if (plaquesOut) {
    plaquesOut.push({
      pos: mk.toLocal(uCenter, (yPl0 + yPl1) * 0.5, proj + 0.12),
      normal: mk.dirToLocal(0, 0, 1),
      width: 6.4,
      height: 1.32,
      ar: 'محطة مصر',
      en: 'RAMSES STATION',
      building: meta.name,
    });
  }

  // Iconic Station Facade Clock in carved Neo-Mamluk medallion (y = 13.8..18.2m) flanked by glazed gallery arches!
  const clockY = yPl1 + 2.45;
  const clockR = 1.52;
  // Carved octagonal stone + brass clock bezel projecting cleanly at proj + 0.22
  const nSeg = 12;
  const oBezel = mk.p.length / 3;
  const dClk0 = proj, dClk1 = proj + 0.24;
  for (let i = 0; i <= nSeg; i++) {
    const a = (i / nSeg) * TAU;
    const ca = Math.cos(a), sa = Math.sin(a);
    const rOut = clockR + 0.34;
    const rIn = clockR + 0.04;
    // Outer stone octagon ring
    const a1 = ((i + 1) / nSeg) * TAU;
    const ca1 = Math.cos(a1), sa1 = Math.sin(a1);
    if (i < nSeg) {
      // Front face of stone clock frame
      mk.quad(
        [uCenter + ca * rIn, clockY + sa * rIn, dClk1],
        [uCenter + ca * rOut, clockY + sa * rOut, dClk1],
        [uCenter + ca1 * rOut, clockY + sa1 * rOut, dClk1],
        [uCenter + ca1 * rIn, clockY + sa1 * rIn, dClk1],
        C.stoneTrim, M.STONE, 220, 225, 225, 220
      );
      // Side rim of stone frame
      mk.quad(
        [uCenter + ca * rOut, clockY + sa * rOut, dClk1],
        [uCenter + ca * rOut, clockY + sa * rOut, dClk0],
        [uCenter + ca1 * rOut, clockY + sa1 * rOut, dClk0],
        [uCenter + ca1 * rOut, clockY + sa1 * rOut, dClk1],
        C.brass, M.BRASS, 215, 195, 195, 215
      );
    }
  }
  void oBezel;
  // Backplate behind clock face (warm lantern backing in case CanvasTexture hasn't loaded or headless test runs)
  mk.quad(
    [uCenter - clockR * 0.92, clockY - clockR * 0.92, dClk1 - 0.04],
    [uCenter + clockR * 0.92, clockY - clockR * 0.92, dClk1 - 0.04],
    [uCenter + clockR * 0.92, clockY + clockR * 0.92, dClk1 - 0.04],
    [uCenter - clockR * 0.92, clockY + clockR * 0.92, dClk1 - 0.04],
    C.stoneTrim, M.STONE, 235, 235, 245, 245
  );
  if (clocksOut) {
    clocksOut.push({
      pos: mk.toLocal(uCenter, clockY, dClk1 + 0.03),
      normal: mk.dirToLocal(0, 0, 1),
      radius: clockR,
      building: meta.name,
    });
  }

  // Twin pointed-arch gallery windows flanking the station clock medallion
  addPointedWindow(mk, archU0 + 0.35, uCenter - clockR - 0.65, yPl1 + 0.75, yTop - 2.35, proj, 0.22, {
    matFill: M.GLASS, colFill: C.glass, frameW: 0.14, withMashrabiya: true, withScreenTop: true, halfSegs: 2, aoBase: 215,
  });
  addPointedWindow(mk, uCenter + clockR + 0.65, archU1 - 0.35, yPl1 + 0.75, yTop - 2.35, proj, 0.22, {
    matFill: M.GLASS, colFill: C.glass, frameW: 0.14, withMashrabiya: true, withScreenTop: true, halfSegs: 2, aoBase: 215,
  });

  // Crowning turquoise faience frieze + projecting cornice + stepped Mamluk merlons + brass finial
  mk.box(u0 + 0.18, yTop - 1.45, proj - 0.02, u1 - 0.18, yTop - 0.75, proj + 0.08, C.faience, M.FAIENCE, 215, 240, 'k');
  mk.box(u0 - 0.28, yTop - 0.72, -0.2, u1 + 0.28, yTop, proj + 0.38, C.stoneTrim, M.STONE, 200, 248, 'k');
  for (let k = 0; k < 7; k++) {
    const mu = lerp(u0 + 0.85, u1 - 0.85, k / 6);
    addMerlon(mk, mu, yTop, proj + 0.30, proj - 0.12, 0.96, 1.02);
  }
  const fPos = mk.toLocal(uCenter, yTop + 1.0, proj * 0.5);
  mk.resetFrame();
  addFinial(mk, fPos[0], fPos[1], fPos[2], 0.72, true);
}

// Secondary side-entrance Neo-Mamluk pavilion along the grand Ramses Street south facade
function addSidePortal(mk, uCenter, H, hi) {
  const width = 9.2;
  const proj = 0.62;
  const yTop = H + 2.1;
  const u0 = uCenter - width * 0.5, u1 = uCenter + width * 0.5;
  const pierW = 2.0, archU0 = u0 + pierW, archU1 = u1 - pierW;
  const archH = 7.6, ySpring = 5.1;

  mk.box(u0 - 0.14, -0.8, -0.1, u1 + 0.14, 0.20, proj + 0.32, C.paving, M.PAVING, 110, 185, 'b');
  mk.box(u0, 0.0, -0.2, archU0, yTop, proj, C.stone, M.STONE, 125, 230, 'kb');
  mk.box(archU1, 0.0, -0.2, u1, yTop, proj, C.stone, M.STONE, 125, 230, 'kb');
  mk.box(archU0, archH, -0.2, archU1, yTop, proj, C.stone, M.STONE, 190, 238, 'kb');

  if (!hi) {
    mk.quad([archU0, 0.20, -0.10], [archU1, 0.20, -0.10], [archU1, archH, -0.10], [archU0, archH, -0.10], C.glass, M.GLASS, 115, 115, 160, 160);
    mk.box(u0 - 0.16, yTop - 0.55, -0.2, u1 + 0.16, yTop, proj + 0.24, C.stoneTrim, M.STONE, 200, 245, 'k');
    return;
  }

  const dBack = proj - 1.15;
  mk.quad([archU0, 0.20, dBack], [archU1, 0.20, dBack], [archU1, archH, dBack], [archU0, archH, dBack], C.glass, M.GLASS, 105, 105, 150, 150);
  mk.quad([archU0, 0.20, dBack], [archU0, 0.20, proj], [archU0, ySpring, proj], [archU0, ySpring, dBack], C.vein, M.VEIN, 95, 165, 185, 105);
  mk.quad([archU1, 0.20, proj], [archU1, 0.20, dBack], [archU1, ySpring, dBack], [archU1, ySpring, proj], C.vein, M.VEIN, 165, 95, 105, 185);
  const arch = pointedArchPoints(archU0, archU1, ySpring, archH, 4);
  for (let i = 0; i < arch.length - 1; i++) {
    const a = arch[i], b = arch[i + 1];
    const cu = i < 4 ? archU0 : archU1;
    mk.tri([a[0], a[1], proj], [b[0], b[1], proj], [cu, archH, proj], C.ablaq, M.ABLAQ, 195, 195, 218);
    mk.quad([a[0], a[1], dBack], [b[0], b[1], dBack], [b[0], b[1], proj], [a[0], a[1], proj], C.ablaq, M.ABLAQ, 90, 90, 160, 160);
  }
  addColumn(mk, archU0 - 0.18, 0.20, ySpring + 0.1, proj + 0.08, 0.20, true, M.MARBLE, C.marble);
  addColumn(mk, archU1 + 0.18, 0.20, ySpring + 0.1, proj + 0.08, 0.20, true, M.MARBLE, C.marble);

  mk.box(u0 + 0.2, archH + 0.3, proj - 0.02, u1 - 0.2, archH + 1.15, proj + 0.07, C.faience, M.FAIENCE, 210, 232, 'k');
  // Upper pair of glazed arched windows
  const wy0 = archH + 1.75, wy1 = H - 1.85;
  addPointedWindow(mk, uCenter - 2.35, uCenter - 0.35, wy0, wy1, proj, 0.20, {
    matFill: M.GLASS, colFill: C.glass, frameW: 0.14, withMashrabiya: true, withScreenTop: true, halfSegs: 2, aoBase: 215,
  });
  addPointedWindow(mk, uCenter + 0.35, uCenter + 2.35, wy0, wy1, proj, 0.20, {
    matFill: M.GLASS, colFill: C.glass, frameW: 0.14, withMashrabiya: true, withScreenTop: true, halfSegs: 2, aoBase: 215,
  });
  mk.box(u0 - 0.2, yTop - 0.58, -0.2, u1 + 0.2, yTop, proj + 0.26, C.stoneTrim, M.STONE, 200, 245, 'k');
  for (let k = 0; k < 4; k++) {
    addMerlon(mk, lerp(u0 + 0.75, u1 - 0.75, k / 3), yTop, proj + 0.20, proj - 0.12, 0.88, 0.90);
  }
}

// Parameterized Neo-Mamluk facade edge builder for BL[4714] head-house & wings
function addStationEdge(mk, a, b, H, cfg, hi) {
  const L = mk.wall(a[0], a[1], b[0], b[1], 0);
  const {
    groundH = 5.4,
    stories = 2,
    colonnade = false,
    portalCenter = -1,
    portalWidth = 0,
    faienceY0 = H - 1.45,
    faienceY1 = H - 0.82,
    bayTarget = 5.6,
    lanternSpacing = 0,
    lanternMaxU = L,
    sharedInner = false,
    uActiveStart = 0,
    uActiveEnd = L,
    lightweightWindows = false,
  } = cfg;

  // Ground foundation skirt (-0.8m..0) so walls never float
  mk.quad([0, -0.8, 0], [L, -0.8, 0], [L, 0.0, 0], [0, 0.0, 0], C.stoneDark, M.STONE, 95, 95, 115, 115);

  // Shared inner edges meeting BL[3623] train shed: completely flush at d=0 (zero outward projection -> zero z-fighting!)
  if (sharedInner) {
    mk.quad([0, 0, 0], [L, 0, 0], [L, groundH, 0], [0, groundH, 0], C.stoneDark, M.STONE, 115, 115, 175, 175);
    mk.quad([0, groundH, 0], [L, groundH, 0], [L, H, 0], [0, H, 0], C.stone, M.STONE, 180, 180, 222, 222);
    return L;
  }

  const pL = portalCenter >= 0 ? portalCenter - portalWidth * 0.5 - 0.2 : -1e9;
  const pR = portalCenter >= 0 ? portalCenter + portalWidth * 0.5 + 0.2 : -1e9;

  if (!hi) {
    mk.quad([0, 0, 0], [L, 0, 0], [L, groundH, 0], [0, groundH, 0], C.stoneDark, M.STONE, 115, 115, 185, 185);
    mk.quad([0, groundH, 0.05], [L, groundH, 0.05], [L, groundH + 0.68, 0.05], [0, groundH + 0.68, 0.05], C.ablaq, M.ABLAQ, 195, 195, 212, 212);
    mk.quad([0, groundH + 0.68, 0], [L, groundH + 0.68, 0], [L, faienceY0, 0], [0, faienceY0, 0], C.stone, M.STONE, 195, 195, 228, 228);
    mk.quad([0, faienceY0, 0.04], [L, faienceY0, 0.04], [L, faienceY1, 0.04], [0, faienceY1, 0.04], C.faience, M.FAIENCE, 215, 215, 232, 232);
    mk.quad([0, faienceY1, 0], [L, faienceY1, 0], [L, H, 0], [0, H, 0], C.stoneTrim, M.STONE, 225, 225, 240, 240);
    if (uActiveEnd - uActiveStart > 3.0) {
      mk.box(uActiveStart, H - 0.50, -0.02, uActiveEnd, H, 0.28, C.stoneTrim, M.STONE, 195, 242, 'k');
    }
    // Lightweight m=4 glazed window quads (2 tris/window) so FAR LOD stays articulated day & night
    const spanL = uActiveEnd - uActiveStart;
    if (spanL >= 4.5) {
      const farStep = Math.max(bayTarget, L > 90 ? 15.0 : 6.2);
      const nBays = Math.max(1, Math.round((spanL - 1.6) / farStep));
      const bw = (spanL - 1.6) / nBays;
      const yUp0 = groundH + 0.68;
      const stH = (faienceY0 - yUp0 - 0.35) / stories;
      for (let k = 0; k < nBays; k++) {
        const bu0 = uActiveStart + 0.8 + k * bw, bu1 = bu0 + bw, bm = (bu0 + bu1) * 0.5;
        if (bu1 > pL && bu0 < pR) continue;
        const gw = clamp(bw * 0.48, 1.3, 2.8);
        mk.quad([bm - gw * 0.5, colonnade ? 0.3 : 1.35, 0.04], [bm + gw * 0.5, colonnade ? 0.3 : 1.35, 0.04], [bm + gw * 0.5, groundH - 0.65, 0.04], [bm - gw * 0.5, groundH - 0.65, 0.04], C.glass, M.GLASS, 110, 110, 150, 150);
        const ww = clamp(bw * 0.44, 1.2, 2.3);
        for (let s = 0; s < stories; s++) {
          const wy0 = yUp0 + s * stH + 0.50;
          const wy1 = yUp0 + (s + 1) * stH - 0.38;
          if (wy1 - wy0 < 1.2) continue;
          mk.quad([bm - ww * 0.5, wy0, 0.04], [bm + ww * 0.5, wy0, 0.04], [bm + ww * 0.5, wy1, 0.04], [bm - ww * 0.5, wy1, 0.04], C.glass, M.GLASS, 145, 145, 178, 178);
        }
      }
    }
    return L;
  }

  // NEAR LOD
  if (!colonnade) {
    mk.box(uActiveStart, 0, -0.02, uActiveEnd, 0.95, 0.12, C.stoneDark, M.STONE, 105, 180, 'kb');
    if (uActiveStart > 0.1) mk.quad([0, 0, 0], [uActiveStart, 0, 0], [uActiveStart, groundH, 0], [0, groundH, 0], C.stoneDark, M.STONE, 125, 125, 185, 185);
    if (uActiveEnd < L - 0.1) mk.quad([uActiveEnd, 0, 0], [L, 0, 0], [L, groundH, 0], [uActiveEnd, groundH, 0], C.stoneDark, M.STONE, 125, 125, 185, 185);
    mk.quad([uActiveStart, 0.95, 0], [uActiveEnd, 0.95, 0], [uActiveEnd, groundH, 0], [uActiveStart, groundH, 0], C.stoneDark, M.STONE, 165, 165, 195, 195);
  } else {
    // Recessed pointed-arch station arcade along Ramses Square (recessed inward -1.85m -> zero street intrusion!)
    const colD = -1.85;
    mk.quad([0, 0, colD], [L, 0, colD], [L, groundH, colD], [0, groundH, colD], C.plaster, M.PLASTER, 95, 95, 130, 130);
    mk.quad([0, 0.06, 0.06], [L, 0.06, 0.06], [L, 0.06, colD], [0, 0.06, colD], C.paving, M.PAVING, 155, 155, 105, 105);
    mk.quad([0, groundH - 0.14, colD], [L, groundH - 0.14, colD], [L, groundH - 0.14, 0], [0, groundH - 0.14, 0], C.stoneDark, M.STONE, 80, 80, 115, 115);
    mk.box(0, 0, colD, 1.30, groundH, 0.06, C.stone, M.STONE, 115, 195, 'b');
    mk.box(L - 1.30, 0, colD, L, groundH, 0.06, C.stone, M.STONE, 115, 195, 'b');

    const segs = portalCenter >= 0
      ? [[1.30, Math.max(1.30, pL - 0.15)], [Math.min(L - 1.30, pR + 0.15), L - 1.30]]
      : [[1.30, L - 1.30]];
    const ySpring = groundH * 0.62;
    const yApex = groundH - 0.40;

    for (const [s0, s1] of segs) {
      const span = s1 - s0;
      if (span < 3.0) continue;
      const nBays = Math.max(1, Math.round(span / 4.8));
      const bw = span / nBays;
      for (let k = 0; k < nBays; k++) {
        const bu0 = s0 + k * bw, bu1 = bu0 + bw, bm = (bu0 + bu1) * 0.5;
        const pier = 0.44;
        const au0 = bu0 + pier, au1 = bu1 - pier;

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

        const arch = pointedArchPoints(au0, au1, ySpring, yApex, 3);
        const dArchIn = -0.44;
        for (let i = 0; i < arch.length - 1; i++) {
          const pa = arch[i], pb = arch[i + 1];
          const cu = i < 3 ? bu0 : bu1;
          mk.tri([pa[0], pa[1], 0.04], [pb[0], pb[1], 0.04], [cu, groundH, 0.04], C.stone, M.STONE, 195, 195, 215);
          mk.tri([pb[0], pb[1], dArchIn], [pa[0], pa[1], dArchIn], [cu, groundH, dArchIn], C.stoneDark, M.STONE, 110, 110, 130);
          mk.quad([pa[0], pa[1], dArchIn], [pb[0], pb[1], dArchIn], [pb[0], pb[1], 0.04], [pa[0], pa[1], 0.04], C.ablaq, M.ABLAQ, 95, 95, 165, 165);
        }
        mk.quad([bu0, yApex, 0.04], [bu1, yApex, 0.04], [bu1, groundH, 0.04], [bu0, groundH, 0.04], C.stone, M.STONE, 205, 205, 220, 220);

        const dw = Math.min(2.3, (au1 - au0) * 0.64);
        mk.quad([bm - dw * 0.5, 0.10, colD + 0.04], [bm + dw * 0.5, 0.10, colD + 0.04], [bm + dw * 0.5, ySpring + 0.2, colD + 0.04], [bm - dw * 0.5, ySpring + 0.2, colD + 0.04], C.glass, M.GLASS, 95, 95, 125, 125);
        mk.box(bm - dw * 0.5 - 0.06, ySpring - 0.42, colD + 0.02, bm + dw * 0.5 + 0.06, ySpring + 0.22, colD + 0.10, C.wood, M.WOOD, 105, 130, 'k');

        if (k % 2 === 0) addLantern(mk, bm, 3.85, -0.88, false);
      }
    }
  }

  // Continuous Mamluk ablaq belt course + upper wall shaft + turquoise faience frieze + cornice
  if (uActiveEnd - uActiveStart > 0.5) {
    mk.box(uActiveStart, groundH - 0.10, -0.02, uActiveEnd, groundH + 0.68, 0.16, C.ablaq, M.ABLAQ, 185, 222, 'k');
    mk.box(uActiveStart, faienceY0, -0.01, uActiveEnd, faienceY1, 0.06, C.faience, M.FAIENCE, 215, 235, 'k');
    mk.box(uActiveStart, H - 0.64, -0.02, uActiveEnd, H - 0.32, 0.20, C.stoneTrim, M.STONE, 185, 228, 'k');
    mk.box(uActiveStart, H - 0.32, -0.02, uActiveEnd, H, 0.34, C.stoneTrim, M.STONE, 200, 246, 'k');
  }
  const yUp0 = groundH + 0.68;
  mk.quad([0, yUp0, 0], [L, yUp0, 0], [L, faienceY0, 0], [0, faienceY0, 0], C.stone, M.STONE, 195, 195, 232, 232);
  mk.quad([0, faienceY0, 0], [L, faienceY0, 0], [L, H, 0], [0, H, 0], C.stoneTrim, M.STONE, 220, 220, 240, 240);

  // Rhythmic facade bays across active span
  const spanL = uActiveEnd - uActiveStart;
  if (spanL >= 4.2) {
    const margin = 0.85;
    const nBays = Math.max(1, Math.round((spanL - margin * 2) / bayTarget));
    const bw = (spanL - margin * 2) / nBays;
    const upperSpan = faienceY0 - yUp0 - 0.35;
    const stH = upperSpan / stories;

    for (let s = 1; s < stories; s++) {
      const ym = yUp0 + s * stH;
      mk.box(uActiveStart, ym - 0.14, -0.01, uActiveEnd, ym + 0.30, 0.12, C.ablaq, M.ABLAQ, 195, 228, 'k');
    }

    for (let k = 0; k < nBays; k++) {
      const bu0 = uActiveStart + margin + k * bw;
      const bu1 = bu0 + bw;
      const bm = (bu0 + bu1) * 0.5;
      if (bu1 > pL && bu0 < pR) continue;

      if (k > 0 && !(bu0 > pL && bu0 < pR)) {
        mk.box(bu0 - 0.18, yUp0, -0.01, bu0 + 0.18, faienceY0, 0.14, C.stoneTrim, M.STONE, 190, 232, 'k');
      }

      if (!colonnade) {
        const ww = clamp(bw * 0.44, 1.3, 2.35);
        if (lightweightWindows) {
          // Compact recessed arch window for very long 120–274m side wing elevations (budget-conscious!)
          mk.quad([bm - ww * 0.5, 1.38, 0.04], [bm + ww * 0.5, 1.38, 0.04], [bm + ww * 0.5, groundH - 0.65, 0.04], [bm - ww * 0.5, groundH - 0.65, 0.04], C.glass, M.GLASS, 145, 145, 180, 180);
          mk.box(bm - ww * 0.5 - 0.14, groundH - 0.68, 0.0, bm + ww * 0.5 + 0.14, groundH - 0.46, 0.14, C.stoneTrim, M.STONE, 190, 225, 'klr');
          mk.box(bm - ww * 0.5 - 0.14, 1.22, 0.0, bm + ww * 0.5 + 0.14, 1.38, 0.16, C.stoneTrim, M.STONE, 165, 215, 'klr');
        } else {
          addPointedWindow(mk, bm - ww * 0.5, bm + ww * 0.5, 1.38, groundH - 0.65, 0.0, 0.20, {
            matFill: M.GLASS, colFill: C.glass, frameW: 0.16, withMashrabiya: true, withScreenTop: true, halfSegs: 2, aoBase: 195,
          });
        }
      }

      for (let s = 0; s < stories; s++) {
        const wy0 = yUp0 + s * stH + 0.55;
        const wy1 = yUp0 + (s + 1) * stH - 0.38;
        if (wy1 - wy0 < 1.2) continue;
        const ww = clamp(bw * 0.44, 1.2, 2.25);
        const isTop = s === stories - 1;
        if (lightweightWindows) {
          mk.quad([bm - ww * 0.5, wy0, 0.04], [bm + ww * 0.5, wy0, 0.04], [bm + ww * 0.5, wy1, 0.04], [bm - ww * 0.5, wy1, 0.04], C.glass, M.GLASS, 155, 155, 185, 185);
          mk.quad([bm - 0.04, wy0, 0.07], [bm + 0.04, wy0, 0.07], [bm + 0.04, wy1, 0.07], [bm - 0.04, wy1, 0.07], C.wood, M.WOOD, 145, 145, 170, 170);
          mk.box(bm - ww * 0.5 - 0.14, wy1, 0.0, bm + ww * 0.5 + 0.14, wy1 + 0.22, 0.14, C.stoneTrim, M.STONE, 195, 232, 'klr');
          mk.box(bm - ww * 0.5 - 0.14, wy0 - 0.14, 0.0, bm + ww * 0.5 + 0.14, wy0, 0.16, C.stoneTrim, M.STONE, 165, 215, 'klr');
        } else {
          addPointedWindow(mk, bm - ww * 0.5, bm + ww * 0.5, wy0, wy1, 0.0, 0.20, {
            matFill: isTop && k % 3 === 1 ? M.SCREEN : M.GLASS,
            colFill: isTop && k % 3 === 1 ? C.screen : C.glass,
            frameW: 0.15,
            withMashrabiya: !(isTop && k % 3 === 1),
            withScreenTop: isTop && k % 3 !== 1,
            halfSegs: 2,
            aoBase: 215,
          });
        }
      }
    }
  }

  // Exterior wall-mounted warm Cairo lanterns (m=14 at y=4.15m <= 9m -> light.js!)
  if (lanternSpacing > 0 && !colonnade) {
    const uEndL = Math.min(uActiveEnd - 2.0, lanternMaxU);
    const lSpan = uEndL - (uActiveStart + 2.0);
    if (lSpan > 2.0) {
      const count = Math.max(1, Math.floor(lSpan / lanternSpacing));
      for (let k = 0; k < count; k++) {
        const lu = lerp(uActiveStart + 2.4, uEndL, count > 1 ? k / (count - 1) : 0.5);
        if (lu > pL - 0.5 && lu < pR + 0.5) continue;
        addLantern(mk, lu, 4.15, 0.02, true);
      }
    }
  }

  return L;
}

function buildHeadHouse(meta, hi, plaquesOut, clocksOut) {
  const mk = new Mk();
  const pts = meta.localScene;
  const ptsMap = meta.localMap;
  const n = pts.length;
  const H = meta.h;

  const edges = [];
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
    const nx = -dz / (L || 1), nz = dx / (L || 1);
    edges.push({ i, a, b, L, nx, nz, nyMap: -nz });
  }

  // Dynamically identify key faces of BL[4714] by geometry & outward direction (resilient to vertex shifts):
  // - Main Ramses Square facade: Edge 14 (~58m, facing WSW: nx < -0.75, nyMap < -0.3)
  const mainFrontIdx = edges.find((e) => e.L > 45 && e.L < 75 && e.nx < -0.7 && e.nyMap < -0.3)?.i ?? 14;
  // - Forecourt Wing facade facing SSE into the square: Edge 11 (~29.7m, nx > 0.3, nyMap < -0.7)
  const forecourtIdx = edges.find((e) => e.L > 22 && e.L < 40 && e.nyMap < -0.7 && e.nx > 0.3)?.i ?? 11;
  // - Grand South Avenue facade along Ramses St: Edge 15 (~274m, nyMap < -0.7)
  const southAveIdx = edges.find((e) => e.L > 200 && e.nyMap < -0.7)?.i ?? 15;
  // - North Wing exterior facade: Edge 5 (~127.7m, nyMap > 0.7)
  const northWingIdx = edges.find((e) => e.L > 100 && e.L < 180 && e.nyMap > 0.7)?.i ?? 5;
  // - NW Wing NNW facade: Edge 7 (~26m, nyMap > 0.7)
  const nwNorthIdx = edges.find((e) => e.L > 20 && e.L < 35 && e.nyMap > 0.7)?.i ?? 7;
  // - NW Wing WSW facade (partially adjacent to BL[4713] on second half): Edge 8 (~17.1m, nx < -0.7)
  const nwWestIdx = edges.find((e) => e.L > 14 && e.L < 22 && e.nx < -0.7)?.i ?? 8;
  // - East end of South Wing: Edge 16 (~14.7m, nx > 0.7)
  const eastEndIdx = edges.find((e) => e.L > 12 && e.L < 20 && e.nx > 0.7)?.i ?? 16;

  // Shared inner edges facing BL[3623] train shed: Edge 0 (~51.6m ENE), Edge 1 (~103.4m SSE), Edge 17 (~256m NNW)
  const innerBackIdx = edges.find((e) => e.L > 45 && e.L < 60 && e.nx > 0.75)?.i ?? 0;
  const innerNorthIdx = edges.find((e) => e.L > 90 && e.L < 120 && e.nyMap < -0.7)?.i ?? 1;
  const innerSouthIdx = edges.find((e) => e.L > 200 && e.nyMap > 0.7)?.i ?? 17;

  const sharedSet = new Set([innerBackIdx, innerNorthIdx, innerSouthIdx]);
  const merlonEdges = new Set([mainFrontIdx, forecourtIdx, southAveIdx, northWingIdx, nwNorthIdx, eastEndIdx]);

  for (const e of edges) {
    const isMain = e.i === mainFrontIdx;
    const isForecourt = e.i === forecourtIdx;
    const isSouthAve = e.i === southAveIdx;
    const isNorthWing = e.i === northWingIdx;
    const isNWWest = e.i === nwWestIdx;
    const isShared = sharedSet.has(e.i);

    const sidePortalU = isSouthAve ? 38.0 : -1;

    // Suppress excess night wall floodlighting on wing & flanking facades so m=14 lanterns,
    // lit windows, clock, hero central portal, and ribbed domes pop naturally at night.
    mk.uq = UQ;
    addStationEdge(mk, e.a, e.b, H, {
      groundH: 5.4,
      stories: 2,
      colonnade: isMain,
      portalCenter: isMain ? e.L * 0.5 : sidePortalU,
      portalWidth: isMain ? 16.4 : isSouthAve ? 9.2 : 0,
      faienceY0: H - 1.45,
      faienceY1: H - 0.82,
      bayTarget: isSouthAve ? 12.8 : isNorthWing ? 12.4 : isMain ? 5.2 : 5.5,
      lanternSpacing: isForecourt ? 9.5 : isSouthAve ? 18.0 : 0,
      lanternMaxU: isSouthAve ? 105.0 : e.L,
      sharedInner: isShared,
      // On Edge 8 (nwWestIdx), BL[4713] (h=12.2m) abuts the second half u > 8.2 -> keep that portion flush!
      uActiveStart: 0,
      uActiveEnd: isNWWest ? Math.min(e.L, 8.0) : e.L,
      lightweightWindows: isSouthAve || isNorthWing,
    }, hi);

    if (isMain) {
      // Hero central Ramses Square portal stays softly monument-lit at night
      mk.uq = 0;
      mk.wall(e.a[0], e.a[1], e.b[0], e.b[1], 0);
      addStationGrandPortal(mk, e.L * 0.5, H, hi, plaquesOut, clocksOut, meta);
      if (hi) {
        mk.wall(e.a[0], e.a[1], e.b[0], e.b[1], 0);
        // Flanking monumental portal street lanterns + central hanging concourse lantern (m=14, y <= 8.5m)
        addLantern(mk, e.L * 0.5 - 7.4, 4.2, 0.92, true);
        addLantern(mk, e.L * 0.5 + 7.4, 4.2, 0.92, true);
        addLantern(mk, e.L * 0.5, 4.5, 0.10, false);
      }
    } else if (isSouthAve) {
      mk.uq = UQ;
      mk.wall(e.a[0], e.a[1], e.b[0], e.b[1], 0);
      addSidePortal(mk, sidePortalU, H, hi);
      if (hi) {
        mk.wall(e.a[0], e.a[1], e.b[0], e.b[1], 0);
        addLantern(mk, sidePortalU - 4.0, 4.15, 0.62, true);
        addLantern(mk, sidePortalU + 4.0, 4.15, 0.62, true);
      }
    }
    mk.resetFrame();
  }

  // Roof slab, parapet, and stepped Mamluk merlons (unfloodlit so domes stand out at night)
  mk.uq = UQ;
  addRoofAndParapet(mk, meta, H, 1.0, hi, merlonEdges, sharedSet);
  mk.uq = 0;

  // Iconic Neo-Mamluk Domes positioned symmetrically along the Ramses Square Head-House roof!
  // Compute station axis directly from mainFront edge (v14 -> v15 goes SSE, inward normal goes ENE)
  const mf = edges[mainFrontIdx];
  const mAx = mf.a[0], mAz = mf.a[1], mBx = mf.b[0], mBz = mf.b[1];
  const mL = mf.L || 1;
  // Tangent along main facade (a->b) and inward normal (into the head-house roof)
  const tx = (mBx - mAx) / mL, tz = (mBz - mAz) / mL;
  const inX = tz, inZ = -tx; // opposite of outward (-tz, tx)

  const placeDomeIfClear = (uAlong, dInward, R, opts) => {
    const sx = mAx + tx * uAlong + inX * dInward;
    const sz = mAz + tz * uAlong + inZ * dInward;
    // Check clearance in localMap (x, -z)
    const clr = distToPoly2D(ptsMap, sx, -sz);
    if (clr >= R * 1.15) {
      addNeoMamlukDome(mk, sx, H, sz, R, hi, opts);
      return true;
    }
    return false;
  };

  // 1. Grand Central Concourse Ribbed Dome directly behind the central pishtaq & clock
  placeDomeIfClear(mL * 0.5, 9.0, 5.1, {
    drumH: 3.8, domeH: 6.2, plinthH: 1.7, ribCount: 12, ribAmp: 0.048, finialScale: 1.25, withClerestory: true,
  });

  // 2. Twin Flanking Corner Pavilion Ribbed Domes with Brass Finials (symmetric ±21.6m from center!)
  placeDomeIfClear(mL * 0.5 - 21.6, 9.0, 3.8, {
    drumH: 2.9, domeH: 4.8, plinthH: 1.35, ribCount: 10, ribAmp: 0.046, finialScale: 0.96, withClerestory: false,
  });
  placeDomeIfClear(mL * 0.5 + 21.6, 9.0, 3.8, {
    drumH: 2.9, domeH: 4.8, plinthH: 1.35, ribCount: 10, ribAmp: 0.046, finialScale: 0.96, withClerestory: false,
  });

  // 3. Forecourt NW Wing Pavilion Dome (found cleanly via inscribed search in the NW wing!)
  const [x0, , , y1] = meta.bboxMap;
  const nwWingC = findInscribedCenter(ptsMap, x0, x0 + 38, y1 - 38, y1, 1.5);
  if (nwWingC.r >= 4.2) {
    addNeoMamlukDome(mk, nwWingC.x, H, -nwWingC.y, clamp(nwWingC.r * 0.44, 2.8, 3.5), hi, {
      drumH: 2.6, domeH: 4.3, plinthH: 1.2, ribCount: 10, ribAmp: 0.045, finialScale: 0.85, withClerestory: false,
    });
  }

  return mk;
}

// ============================================================================
// 2. RAMSES STATION TRAIN SHED (BL[3623], 4-vert 190.5 x 50.5m, H = 18.3m)
// ============================================================================

function buildTrainShed(meta, hi) {
  const mk = new Mk();
  // Train shed masonry/iron uses uq (+32) so perimeter walls blend naturally into night Cairo
  mk.uq = UQ;
  const pts = meta.localScene; // 4 verts in scene coords [x, z = -y_map]
  const ptsMap = meta.localMap;

  // Identify the 4 edges of BL[3623]:
  // Edge 0: South long edge (v0->v1, ~190m ENE, shared with BL[4714] Edge 17)
  // Edge 1: East track-facing gable end (v1->v2, ~49.5m NNW, OPEN!)
  // Edge 2: North long edge (v2->v3, ~191.5m WSW, U=0..103 shared with BL[4714] Edge 1, U=103..191 EXPOSED!)
  // Edge 3: West head-house interface (v3->v0, ~51.5m SSE, shared with BL[4714] Edge 0)
  // Build a clean orthonormal shed-local frame aligned to Edge 0 (v0->v1):
  //   X (u): along tracks ENE from West end (u=0) to East track gable (u=lenU)
  //   Y (y): up (+Y)
  //   Z (w): across platforms from North (-halfW) to South (+halfW) (right-handed: u x y = +w)
  // Let's compute directly from the 4 vertices so it matches the exact OSM quad!
  let southIdx = 0, bestLen = 0;
  for (let i = 0; i < pts.length; i++) {
    const a = ptsMap[i], b = ptsMap[(i + 1) % pts.length];
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy);
    // South edge runs ENE (dx > 0, outward normal SSE: dy/L > 0, -dx/L < 0)
    if (L > 120 && dx > 0 && L > bestLen) { bestLen = L; southIdx = i; }
  }
  const pSW = pts[southIdx];
  const pSE = pts[(southIdx + 1) % pts.length];
  const pNE = pts[(southIdx + 2) % pts.length];
  const pNW = pts[(southIdx + 3) % pts.length];

  // Track axis unit vector in scene XZ: from West midpoint -> East midpoint
  const midWx = (pSW[0] + pNW[0]) * 0.5, midWz = (pSW[1] + pNW[1]) * 0.5;
  const midEx = (pSE[0] + pNE[0]) * 0.5, midEz = (pSE[1] + pNE[1]) * 0.5;
  const duX = midEx - midWx, duZ = midEz - midWz;
  const rawLen = Math.hypot(duX, duZ) || 190;
  const ux = duX / rawLen, uz = duZ / rawLen;
  // Right-handed Z-axis (w = -uz, ux) -> verify direction:
  // In scene coords, u = ENE (+0.885, -0.465). Then (-uz, ux) = (+0.465, +0.885) = SSE (toward pSW)!
  const wx = -uz, wz = ux;

  // Measure exact min/max u and w of all 4 vertices so we stay 100% inside BL[3623]
  const projP = (p) => [
    (p[0] - midWx) * ux + (p[1] - midWz) * uz,
    (p[0] - midWx) * wx + (p[1] - midWz) * wz,
  ];
  const cSW = projP(pSW), cSE = projP(pSE), cNE = projP(pNE), cNW = projP(pNW);

  // CRITICAL Z-FIGHTING GUARD:
  // Inset strictly inside BL[3623] on ALL boundaries meeting BL[4714] (West u=0, South +w, North -w):
  //   West end: u0 = max(cSW[0], cNW[0]) + 0.65m (clean separation from BL[4714] Edge 0!)
  //   East gable end: u1 = min(cSE[0], cNE[0]) - 0.15m
  //   North side (-w): wN = max(cNW[1], cNE[1]) + 0.55m (clean separation from BL[4714] Edge 1!)
  //   South side (+w): wS = min(cSW[1], cSE[1]) - 0.55m (clean separation from BL[4714] Edge 17!)
  const u0 = Math.max(cSW[0], cNW[0]) + 0.65;
  const u1 = Math.min(cSE[0], cNE[0]) - 0.15;
  const wN = Math.max(cNW[1], cNE[1]) + 0.55;
  const wS = Math.min(cSW[1], cSE[1]) - 0.55;
  const spanU = u1 - u0;
  const spanW = wS - wN;

  mk.frame(midWx, 0, midWz, ux, uz);

  // Three parallel vaulted railway bays across spanW (~48m):
  //   Bay 0 (North): 29% width, eave 13.6m, peak 19.2m
  //   Bay 1 (Center Grand Nave): 42% width, eave 14.2m, peak 21.8m
  //   Bay 2 (South): 29% width, eave 13.6m, peak 19.2m
  const b0 = wN;
  const b1 = wN + spanW * 0.29;
  const b2 = wS - spanW * 0.29;
  const b3 = wS;
  const bays = [
    { w0: b0, w1: b1, yEave: 13.6, rise: 5.5, monH: 1.15, segs: hi ? 8 : 5 },
    { w0: b1, w1: b2, yEave: 14.2, rise: 7.4, monH: 1.45, segs: hi ? 10 : 6 },
    { w0: b2, w1: b3, yEave: 13.6, rise: 5.5, monH: 1.15, segs: hi ? 8 : 5 },
  ];

  const wallH = 13.6;

  // 1. Perimeter arcaded railway station side walls (North w=wN, South w=wS) + foundation skirt (-0.8m)
  const addSideWall = (wPos, outwardSign) => {
    // outwardSign: -1 for North (-w), +1 for South (+w)
    const wallT = 0.65;
    const wIn = wPos - outwardSign * wallT;
    const wOut = wPos;
    const y0 = -0.8;

    // Helper for outward-facing quad along u=[a..b], y=[ya..yb] at w=wVal
    const faceU = (ua, ub, ya, yb, wVal, sign, rgb, matId, aoB, aoT) => {
      if (sign > 0) {
        mk.quad([ua, ya, wVal], [ub, ya, wVal], [ub, yb, wVal], [ua, yb, wVal], rgb, matId, aoB, aoB, aoT, aoT);
      } else {
        mk.quad([ub, ya, wVal], [ua, ya, wVal], [ua, yb, wVal], [ub, yb, wVal], rgb, matId, aoB, aoB, aoT, aoT);
      }
    };

    // Lower solid limestone base + ablaq band + upper arcaded clerestory wall
    faceU(u0, u1, y0, 4.4, wOut, outwardSign, C.stoneDark, M.STONE, 100, 175);
    faceU(u0, u1, 4.4, 5.1, wOut + outwardSign * 0.05, outwardSign, C.ablaq, M.ABLAQ, 185, 215);
    faceU(u0, u1, 5.1, wallH, wOut, outwardSign, C.stone, M.STONE, 190, 228);
    // Inner face of perimeter wall (visible inside open East track portal!)
    faceU(u0, u1, 0.0, wallH, wIn, -outwardSign, C.stoneDark, M.STONE, 115, 165);
    // Top eaves gutter coping
    const wLo = Math.min(wIn, wOut), wHi = Math.max(wIn, wOut);
    mk.quad([u0, wallH, wHi], [u1, wallH, wHi], [u1, wallH, wLo], [u0, wallH, wLo], C.iron, M.IRON, 200, 200, 200, 200);

    // Rhythmic tall arched clerestory station windows along the wall (lightweight quads on FAR, framed iron-arch bays on NEAR)
    const nWin = hi ? 15 : 10;
    const step = (spanU - 4.0) / nWin;
    for (let k = 0; k < nWin; k++) {
      const um = u0 + 2.0 + (k + 0.5) * step;
      const hw = step * 0.34;
      const wy0 = 5.65, wy1 = wallH - 1.35;
      const wG = wOut + outwardSign * 0.04;
      faceU(um - hw, um + hw, wy0, wy1, wG, outwardSign, C.glass, M.GLASS, 145, 185);
      if (hi) {
        // Dark iron vertical mullion + pilaster pier between windows (only on exposed North stretch & full wall rhythm)
        faceU(um - 0.08, um + 0.08, wy0, wy1, wOut + outwardSign * 0.07, outwardSign, C.ironDark, M.IRON, 150, 180);
        faceU(um - hw, um + hw, (wy0 + wy1) * 0.5 - 0.08, (wy0 + wy1) * 0.5 + 0.08, wOut + outwardSign * 0.07, outwardSign, C.ironDark, M.IRON, 155, 175);
        // Subtle vertical pilaster on exposed North section (u > 100) to avoid cluttering hidden wing sides
        if (outwardSign < 0 && um > u0 + 96) {
          const pu = u0 + 2.0 + k * step;
          mk.box(pu - 0.38, 0.0, wOut - 0.24, pu + 0.38, wallH, wOut + 0.02, C.stoneTrim, M.STONE, 140, 225, 'b');
        }
      }
    }
  };

  addSideWall(wN, -1);
  addSideWall(wS, +1);

  // 2. Interior raised stone railway platforms (visible inside the open East arched track portals!)
  mk.quad([u0, 0.05, wS - 0.6], [u1, 0.05, wS - 0.6], [u1, 0.05, wN + 0.6], [u0, 0.05, wN + 0.6], C.ironDark, M.IRON, 75, 75, 75, 75);
  // 4 raised stone platforms along the shed
  const platW = [
    [wN + 0.65, wN + 4.8],
    [b1 - 2.6, b1 + 2.6],
    [b2 - 2.6, b2 + 2.6],
    [wS - 4.8, wS - 0.65],
  ];
  for (const [pw0, pw1] of platW) {
    mk.box(u0 + 0.2, 0.0, pw0, u1 - 0.2, 1.15, pw1, C.platform, M.PAVING, 115, 165, 'b');
  }

  // 3. Vaulted Iron-and-Glass Roofs + Raised Clerestory Glass Monitors + Interior/Exterior Riveted Iron Arch Trusses!
  const nTrussBays = hi ? 12 : 1;
  const trussStep = spanU / nTrussBays;

  for (let bi = 0; bi < bays.length; bi++) {
    const bay = bays[bi];
    const wm = (bay.w0 + bay.w1) * 0.5;
    const hw = (bay.w1 - bay.w0) * 0.5;
    const segs = bay.segs;

    // Compute elliptical barrel vault arch profile points [w, y] from w0 -> w1
    const archPts = [];
    for (let s = 0; s <= segs; s++) {
      const th = Math.PI * (1 - s / segs); // pi (w0) -> 0 (w1)
      const w = wm + Math.cos(th) * hw;
      const y = bay.yEave + Math.sin(th) * bay.rise;
      archPts.push([w, y, s / segs]);
    }

    // Outer & inner barrel vault cladding: alternating dark iron roof bands (m=3) & smooth skylight glass (m=22)!
    // Using m=22 (instead of m=4) avoids landmarks.js's binary vertical-window step() contour banding on curved roofs.
    for (let s = 0; s < segs; s++) {
      const a = archPts[s], b = archPts[s + 1];
      const fracMid = (a[2] + b[2]) * 0.5;
      // Wide longitudinal glass skylight strips along the upper haunches (0.22..0.42 and 0.58..0.78)
      const isGlass = (fracMid > 0.20 && fracMid < 0.44) || (fracMid > 0.56 && fracMid < 0.80);
      const matId = isGlass ? M.SKYLIGHT : M.IRON;
      const col = isGlass ? C.glassRoof : C.ironRoof;
      const ao0 = lerp(175, 245, Math.sin(a[2] * Math.PI));
      const ao1 = lerp(175, 245, Math.sin(b[2] * Math.PI));

      mk.quad([u0, b[1], b[0]], [u1, b[1], b[0]], [u1, a[1], a[0]], [u0, a[1], a[0]], col, matId, ao1, ao1, ao0, ao0);

      // Inner soffit underside (visible from platforms / open East gable end)
      if (hi) {
        const yOff = 0.28;
        mk.quad([u0, a[1] - yOff, a[0]], [u1, a[1] - yOff, a[0]], [u1, b[1] - yOff, b[0]], [u0, b[1] - yOff, b[0]], isGlass ? C.glassRoof : C.ironDark, matId, 105, 105, 105, 105);
      }
    }

    // Raised longitudinal glass clerestory lantern ridge monitor running along the crown of each vault!
    const monHW = hw * 0.22;
    const yBaseM = bay.yEave + bay.rise - 0.15;
    const yTopM = yBaseM + bay.monH;
    // Glazed monitor side walls (m=22 smooth skylight glass)
    mk.quad([u1, yBaseM, wm - monHW], [u0, yBaseM, wm - monHW], [u0, yTopM, wm - monHW], [u1, yTopM, wm - monHW], C.glassRoof, M.SKYLIGHT, 195, 195, 225, 225);
    mk.quad([u0, yBaseM, wm + monHW], [u1, yBaseM, wm + monHW], [u1, yTopM, wm + monHW], [u0, yTopM, wm + monHW], C.glassRoof, M.SKYLIGHT, 195, 195, 225, 225);
    // Pitched dark riveted iron monitor cap roof
    const yPeakM = yTopM + 0.55;
    mk.quad([u0, yPeakM, wm], [u1, yPeakM, wm], [u1, yTopM, wm - monHW - 0.22], [u0, yTopM, wm - monHW - 0.22], C.iron, M.IRON, 240, 240, 210, 210);
    mk.quad([u0, yTopM, wm + monHW + 0.22], [u1, yTopM, wm + monHW + 0.22], [u1, yPeakM, wm], [u0, yPeakM, wm], C.iron, M.IRON, 210, 210, 240, 240);
    // East & West gable end caps of the ridge monitor
    mk.tri([u1, yTopM, wm - monHW], [u1, yTopM, wm + monHW], [u1, yPeakM, wm], C.ironDark, M.IRON, 200, 200, 235);
    mk.quad([u1, yBaseM, wm - monHW], [u1, yBaseM, wm + monHW], [u1, yTopM, wm + monHW], [u1, yTopM, wm - monHW], C.glassRoof, M.SKYLIGHT, 175, 175, 205, 205);
    mk.tri([u0, yTopM, wm + monHW], [u0, yTopM, wm - monHW], [u0, yPeakM, wm], C.ironDark, M.IRON, 200, 200, 235);
    mk.quad([u0, yBaseM, wm + monHW], [u0, yBaseM, wm - monHW], [u0, yTopM, wm - monHW], [u0, yTopM, wm + monHW], C.glassRoof, M.SKYLIGHT, 175, 175, 205, 205);

    // Riveted exterior iron arch ribs & interior transverse trusses on NEAR LOD
    if (hi) {
      const ribH = 0.34, ribT = 0.26;
      for (let t = 0; t <= nTrussBays; t++) {
        const ut = u0 + t * trussStep;
        const uA = Math.max(u0, ut - ribT * 0.5);
        const uB = Math.min(u1, ut + ribT * 0.5);
        for (let s = 0; s < segs; s++) {
          const a = archPts[s], b = archPts[s + 1];
          // Exterior proud iron arch rib (+0.26m above cladding -> reads crisply from aerial & street views!)
          mk.quad([uA, b[1] + ribH, b[0]], [uB, b[1] + ribH, b[0]], [uB, a[1] + ribH, a[0]], [uA, a[1] + ribH, a[0]], C.ironDark, M.IRON, 210, 210, 210, 210);
          // Front/back faces of exterior rib
          mk.quad([uB, a[1], a[0]], [uB, b[1], b[0]], [uB, b[1] + ribH, b[0]], [uB, a[1] + ribH, a[0]], C.iron, M.IRON, 175, 175, 205, 205);
          mk.quad([uA, b[1], b[0]], [uA, a[1], a[0]], [uA, a[1] + ribH, a[0]], [uA, b[1] + ribH, b[0]], C.iron, M.IRON, 175, 175, 205, 205);
        }
        // Horizontal iron tie-rod across the open bay on the East half (visible inside open track portals!)
        if (t >= nTrussBays - 4) {
          mk.box(uA, bay.yEave - 0.15, bay.w0 + 0.4, uB, bay.yEave + 0.15, bay.w1 - 0.4, C.ironDark, M.IRON, 130, 160, '');
        }
      }
    }

    // 4. Dramatic Open Arched Track-Facing Gable Screen (East End u = u1!)
    // Glazed iron-framed semicircular arch tympanum above y = yEave - 1.2m, OPEN below for trains & platforms!
    const yScreenBot = bay.yEave - 1.2;
    const dG = 0.28;
    // Bottom horizontal iron truss girder spanning the open platform portal
    mk.box(u1 - 0.55, yScreenBot - 0.45, bay.w0, u1 + 0.04, yScreenBot, bay.w1, C.ironDark, M.IRON, 140, 195, '');
    for (let s = 0; s < segs; s++) {
      const a = archPts[s], b = archPts[s + 1];
      // Outer East-facing glazed gable screen (normal +u: check (b-a) x up -> (+Z,±Y) x +Y = -X, so reverse order for +X!)
      // Wait: for normal +X (+u), quad(A, B, C, D) in YZ plane:
      //   A=(u1, yBot, b[0]), B=(u1, yBot, a[0]), C=(u1, a[1], a[0]), D=(u1, b[1], b[0])
      //   AB = (0, 0, a[0]-b[0]) (negative Z), AD = (0, b[1]-yBot, 0) (+Y)
      //   AB x AD = (-(a[0]-b[0])*(b[1]-yBot), 0, 0) = (+(b[0]-a[0])*(b[1]-yBot), 0, 0) => +X! Verified!
      mk.quad([u1 - 0.08, yScreenBot, b[0]], [u1 - 0.08, yScreenBot, a[0]], [u1 - 0.08, a[1], a[0]], [u1 - 0.08, b[1], b[0]], C.glassRoof, M.GLASS, 165, 165, 210, 210);
      // Inner West-facing side of East gable screen
      if (hi) {
        mk.quad([u1 - dG, yScreenBot, a[0]], [u1 - dG, yScreenBot, b[0]], [u1 - dG, b[1], b[0]], [u1 - dG, a[1], a[0]], C.glass, M.GLASS, 130, 130, 165, 165);
        // Heavy curved iron arch fascia band outlining the East gable arch
        const rThick = 0.52;
        mk.quad([u1 + 0.04, a[1] - rThick, a[0]], [u1 + 0.04, b[1] - rThick, b[0]], [u1 + 0.04, b[1] + 0.12, b[0]], [u1 + 0.04, a[1] + 0.12, a[0]], C.ironDark, M.IRON, 175, 175, 215, 215);
        // Vertical iron mullions inside the glazed arch screen
        if (s > 0 && s < segs) {
          mk.box(u1 - 0.20, yScreenBot, a[0] - 0.09, u1 + 0.02, a[1], a[0] + 0.09, C.ironDark, M.IRON, 155, 195, '');
        }
      }
    }

    // 5. West End Upper Concourse Bulkhead (at u = u0, strictly clear of BL[4714] by +0.65m!)
    // Closes the vaulted arches cleanly above BL[4714]'s 17.5m roof so zero open roof holes exist
    for (let s = 0; s < segs; s++) {
      const a = archPts[s], b = archPts[s + 1];
      // Outward West normal (-X): quad([u0, yBot, a[0]], [u0, yBot, b[0]], [u0, b[1], b[0]], [u0, a[1], a[0]])
      mk.quad([u0, yScreenBot, a[0]], [u0, yScreenBot, b[0]], [u0, b[1], b[0]], [u0, a[1], a[0]], C.glass, M.GLASS, 155, 155, 200, 200);
    }
    // Lower dark interior concourse bulkhead wall at u = u0 + 0.15m
    mk.quad([u0 + 0.15, 0.0, bay.w0], [u0 + 0.15, 0.0, bay.w1], [u0 + 0.15, yScreenBot, bay.w1], [u0 + 0.15, yScreenBot, bay.w0], C.stoneDark, M.STONE, 90, 90, 130, 130);
  }

  // 6. Heavy riveted iron columns & longitudinal valley gutter beams between the 3 vaults!
  for (const wCol of [b1, b2]) {
    // Longitudinal iron valley box-girder beam supporting adjacent vault springs
    mk.box(u0, 13.1, wCol - 0.45, u1, 14.3, wCol + 0.45, C.ironDark, M.IRON, 145, 205, '');
    // Heavy stone/iron end pier at East track gable end
    mk.box(u1 - 1.4, -0.5, wCol - 0.85, u1 + 0.12, 14.4, wCol + 0.85, C.stone, M.STONE, 125, 215, 'b');
    mk.box(u1 - 1.5, 4.4, wCol - 0.92, u1 + 0.18, 5.1, wCol + 0.92, C.ablaq, M.ABLAQ, 185, 215, '');
    // Interior riveted iron platform columns along the shed
    const nCols = hi ? 10 : 3;
    for (let k = 1; k < nCols; k++) {
      const uc = lerp(u0 + 12, u1 - 12, k / nCols);
      mk.box(uc - 0.28, 1.15, wCol - 0.28, uc + 0.28, 13.2, wCol + 0.28, C.ironDark, M.IRON, 115, 165, 'b');
    }
    // Warm overhead platform lanterns near East gable end (m=14 at y=6.2m <= 9m -> light.js!)
    if (hi) {
      addLantern(mk, u1 - 4.0, 6.2, wCol, false);
      addLantern(mk, u1 - 24.0, 6.2, wCol, false);
      addLantern(mk, u1 - 48.0, 6.2, wCol, false);
    }
  }

  // Corner stone piers framing the outer North & South edges of the East track gable end
  for (const wEnd of [wN, wS]) {
    const wLo = wEnd === wN ? wN : wS - 1.3;
    const wHi = wEnd === wN ? wN + 1.3 : wS;
    mk.box(u1 - 1.5, -0.5, wLo, u1 + 0.15, wallH + 1.6, wHi, C.stoneTrim, M.STONE, 130, 232, 'b');
    mk.box(u1 - 1.6, wallH + 1.3, wLo - 0.12, u1 + 0.25, wallH + 1.8, wHi + 0.12, C.stoneTrim, M.STONE, 200, 245, '');
  }

  return mk;
}

// ============================================================================
// 3. MISR STATION MOSQUE (BL[4705], 9-vert footprint, H = 10.7m)
// ============================================================================

// Slender 3-tier Cairene Mamluk Minaret rising from mosque roof (yBase = 10.7m -> ~31m!)
function addMamlukMinaret(mk, cx, yBase, cz, hi) {
  mk.resetFrame();
  const s = 1.72; // square base half-width
  // 1. Chamfered square stone base (yBase -> yBase + 4.4m)
  const y1 = yBase + 4.4;
  mk.box(cx - s, yBase - 0.2, cz - s, cx + s, y1, cz + s, C.stone, M.STONE, 175, 228, 'b');
  mk.box(cx - s - 0.08, y1 - 0.65, cz - s - 0.08, cx + s + 0.08, y1 - 0.10, cz + s + 0.08, C.ablaq, M.ABLAQ, 195, 225, '');
  mk.box(cx - s - 0.16, y1 - 0.10, cz - s - 0.16, cx + s + 0.16, y1 + 0.26, cz + s + 0.16, C.stoneTrim, M.STONE, 210, 245, '');

  // 2. First octagonal shaft (y1 + 0.26 -> y2 = y1 + 6.5m)
  const y2 = y1 + 6.5;
  mk.cyl(cx, y1 + 0.26, cz, 1.52, 1.44, y2 - (y1 + 0.26), 8, C.stone, M.STONE, 195, 234, false, false);
  mk.cyl(cx, y2 - 1.15, cz, 1.48, 1.48, 0.52, 8, C.faience, M.FAIENCE, 215, 238, false, false);

  // Corbeled muqarnas first balcony + carved stone balustrade
  mk.cyl(cx, y2 - 0.55, cz, 1.45, 2.08, 0.72, 8, C.stoneTrim, M.STONE, 185, 230, true, true);
  mk.cyl(cx, y2 + 0.17, cz, 2.05, 2.05, 0.96, 8, C.screen, M.SCREEN, 210, 242, true, false);

  // 3. Second slender octagonal/cylindrical shaft (y2 + 0.17 -> y3 = y2 + 5.1m)
  const y3 = y2 + 5.1;
  mk.cyl(cx, y2 + 0.17, cz, 1.18, 1.08, y3 - (y2 + 0.17), 8, C.stone, M.STONE, 200, 238, false, false);
  mk.cyl(cx, y3 - 0.95, cz, 1.12, 1.12, 0.45, 8, C.ablaq, M.ABLAQ, 205, 235, false, false);

  // Second upper balcony
  mk.cyl(cx, y3 - 0.45, cz, 1.10, 1.62, 0.58, 8, C.stoneTrim, M.STONE, 190, 235, true, true);
  mk.cyl(cx, y3 + 0.13, cz, 1.58, 1.58, 0.80, 8, C.screen, M.SCREEN, 215, 245, true, false);

  // 4. Open 8-columned Mamluk mabkhara pavilion cupola (y3 + 0.13 -> y4 = y3 + 2.9m)
  const y4 = y3 + 2.9;
  if (hi) {
    for (let k = 0; k < 8; k++) {
      const a = (k / 8) * TAU;
      mk.cyl(cx + Math.cos(a) * 0.88, y3 + 0.13, cz + Math.sin(a) * 0.88, 0.11, 0.10, y4 - (y3 + 0.13), 5, C.marble, M.MARBLE, 205, 240, false, false);
    }
    // Warm glowing lantern core inside pavilion
    mk.cyl(cx, y3 + 0.8, cz, 0.35, 0.35, 1.2, 6, C.lantern, M.LANTERN, 255, 255, true, true);
  } else {
    mk.cyl(cx, y3 + 0.13, cz, 0.90, 0.86, y4 - (y3 + 0.13), 8, C.stoneTrim, M.STONE, 205, 238, false, false);
  }
  mk.cyl(cx, y4 - 0.12, cz, 1.08, 1.14, 0.24, 8, C.stoneTrim, M.STONE, 215, 248, true, true);

  // Bulbous Mamluk finial helmet cap + gilded brass crescent finial (`hilal`)
  const yCap0 = y4 + 0.10;
  const prof = [
    [0.92, yCap0, 210],
    [1.04, yCap0 + 0.55, 225],
    [0.82, yCap0 + 1.25, 238],
    [0.44, yCap0 + 1.95, 248],
    [0.02, yCap0 + 2.55, 255],
  ];
  mk.lathe(cx, cz, prof, hi ? 14 : 8, C.dome, M.STONE, hi ? 0.05 : 0, hi ? 8 : 0);
  addFinial(mk, cx, yCap0 + 2.55, cz, 0.82, hi);
}

// Projecting Neo-Mamluk Mosque Entrance Portal on Edge 1 (facing Ramses Station forecourt)
function addMosquePortal(mk, uCenter, H, hi, plaquesOut, meta) {
  const width = 5.4;
  const proj = 0.62;
  const yTop = H + 2.1;
  const u0 = uCenter - width * 0.5, u1 = uCenter + width * 0.5;
  const pierW = 1.25, archU0 = u0 + pierW, archU1 = u1 - pierW;
  const archH = 6.2, ySpring = 4.2;

  mk.box(u0 - 0.12, -0.8, -0.1, u1 + 0.12, 0.20, proj + 0.34, C.paving, M.PAVING, 110, 185, 'b');
  mk.box(u0, 0.0, -0.2, archU0, yTop, proj, C.stone, M.STONE, 125, 232, 'kb');
  mk.box(archU1, 0.0, -0.2, u1, yTop, proj, C.stone, M.STONE, 125, 232, 'kb');
  mk.box(archU0, archH, -0.2, archU1, yTop, proj, C.stone, M.STONE, 190, 238, 'kb');

  if (!hi) {
    mk.quad([archU0, 0.20, -0.10], [archU1, 0.20, -0.10], [archU1, archH, -0.10], [archU0, archH, -0.10], C.wood, M.WOOD, 110, 110, 150, 150);
    mk.box(u0 + 0.18, archH + 0.3, proj, u1 - 0.18, archH + 1.0, proj + 0.06, C.faience, M.FAIENCE, 210, 232, 'k');
    mk.box(u0 - 0.14, yTop - 0.45, -0.2, u1 + 0.14, yTop, proj + 0.20, C.stoneTrim, M.STONE, 200, 245, 'k');
    return;
  }

  const dBack = proj - 1.05;
  mk.quad([archU0, 0.20, dBack], [archU0, 0.20, proj], [archU0, ySpring, proj], [archU0, ySpring, dBack], C.vein, M.VEIN, 95, 165, 185, 105);
  mk.quad([archU1, 0.20, proj], [archU1, 0.20, dBack], [archU1, ySpring, dBack], [archU1, ySpring, proj], C.vein, M.VEIN, 165, 95, 105, 185);
  mk.quad([archU0, 0.20, dBack], [archU1, 0.20, dBack], [archU1, 3.8, dBack], [archU0, 3.8, dBack], C.wood, M.WOOD, 90, 90, 130, 130);
  mk.quad([archU0, 3.8, dBack], [archU1, 3.8, dBack], [archU1, archH, dBack], [archU0, archH, dBack], C.screen, M.SCREEN, 135, 135, 170, 170);

  const arch = pointedArchPoints(archU0, archU1, ySpring, archH, 4);
  for (let i = 0; i < arch.length - 1; i++) {
    const a = arch[i], b = arch[i + 1];
    const cu = i < 4 ? archU0 : archU1;
    mk.tri([a[0], a[1], proj], [b[0], b[1], proj], [cu, archH, proj], C.ablaq, M.ABLAQ, 195, 195, 218);
    mk.quad([a[0], a[1], dBack], [b[0], b[1], dBack], [b[0], b[1], proj], [a[0], a[1], proj], C.ablaq, M.ABLAQ, 90, 90, 160, 160);
  }
  addColumn(mk, archU0 - 0.16, 0.20, ySpring + 0.1, proj + 0.08, 0.17, true, M.MARBLE, C.marble);
  addColumn(mk, archU1 + 0.16, 0.20, ySpring + 0.1, proj + 0.08, 0.17, true, M.MARBLE, C.marble);

  mk.box(u0 - 0.06, archH - 0.08, proj - 0.04, u1 + 0.06, archH + 0.34, proj + 0.12, C.ablaq, M.ABLAQ, 195, 225, 'k');
  const yPl0 = archH + 0.38, yPl1 = archH + 1.48;
  mk.box(u0 + 0.18, yPl0, proj - 0.02, u1 - 0.18, yPl1, proj + 0.07, C.faience, M.FAIENCE, 210, 235, 'k');
  mk.box(u0 - 0.08, yPl1, proj - 0.02, u1 + 0.08, yPl1 + 0.22, proj + 0.16, C.stoneTrim, M.STONE, 200, 240, 'k');

  if (plaquesOut) {
    plaquesOut.push({
      pos: mk.toLocal(uCenter, (yPl0 + yPl1) * 0.5, proj + 0.11),
      normal: mk.dirToLocal(0, 0, 1),
      width: 3.6,
      height: 0.96,
      ar: 'مسجد محطة مصر',
      en: 'MISR STATION MOSQUE',
      building: meta.name,
    });
  }

  // Upper Islamic stone screen oculus/window + crowning cornice + stepped merlons
  addPointedWindow(mk, uCenter - 0.95, uCenter + 0.95, yPl1 + 0.45, yTop - 1.15, proj, 0.18, {
    matFill: M.SCREEN, colFill: C.screen, frameW: 0.13, withMashrabiya: false, withSill: true, halfSegs: 2, aoBase: 215,
  });
  mk.box(u0 - 0.18, yTop - 0.50, -0.2, u1 + 0.18, yTop, proj + 0.26, C.stoneTrim, M.STONE, 200, 246, 'k');
  for (let k = 0; k < 4; k++) {
    addMerlon(mk, lerp(u0 + 0.60, u1 - 0.60, k / 3), yTop, proj + 0.18, proj - 0.10, 0.80, 0.82);
  }
}

function buildMosque(meta, hi, plaquesOut) {
  const mk = new Mk();
  const pts = meta.localScene;
  const ptsMap = meta.localMap;
  const n = pts.length;
  const H = meta.h; // 10.7m
  const [x0, x1, y0, y1] = meta.bboxMap;

  const edges = [];
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
    const nx = -dz / (L || 1), nz = dx / (L || 1);
    edges.push({ i, a, b, L, nx, nz, nyMap: -nz });
  }

  // Edge 1 (~20.7m, facing NE toward Ramses Station forecourt: nx > 0.5, nyMap > 0.6) -> Main Portal!
  const neIdx = edges.find((e) => e.L > 18 && e.nx > 0.4 && e.nyMap > 0.6)?.i ?? 1;
  // Edge 3 (~20.8m, facing SW directly onto Ramses Square: nx < -0.4, nyMap < -0.6) -> Grand street facade!
  const swIdx = edges.find((e) => e.L > 18 && e.nx < -0.4 && e.nyMap < -0.6)?.i ?? 3;
  // Edge 2 (~21.4m, facing NW; last ~4.6m near v3 touches BL[4715] h=6.7m!)
  const nwIdx = edges.find((e) => e.L > 18 && e.nx < -0.6 && e.nyMap > 0.4)?.i ?? 2;

  for (const e of edges) {
    // Perimeter mosque walls use uq (+32) so m=14 lanterns, arched windows, portal, dome & minaret stand out at night
    mk.uq = UQ;
    const L = mk.wall(e.a[0], e.a[1], e.b[0], e.b[1], 0);
    const isNE = e.i === neIdx;
    const isSW = e.i === swIdx;
    const isNW = e.i === nwIdx;
    const isLong = e.L > 14;
    const isApse = !isLong; // SE Qibla wall + polygonal mihrab bay!

    const uEnd = isNW ? Math.min(L, L - 5.0) : L;
    const pL = isNE ? L * 0.5 - 2.9 : -1e9;
    const pR = isNE ? L * 0.5 + 2.9 : -1e9;
    const yMid = 4.6;
    const fai0 = H - 1.30, fai1 = H - 0.72;

    // Ground skirt (-0.8m)
    mk.quad([0, -0.8, 0], [L, -0.8, 0], [L, 0.0, 0], [0, 0.0, 0], C.stoneDark, M.STONE, 95, 95, 115, 115);

    if (!hi) {
      mk.quad([0, 0, 0], [L, 0, 0], [L, yMid, 0], [0, yMid, 0], C.stoneDark, M.STONE, 120, 120, 185, 185);
      mk.quad([0, yMid, 0.04], [L, yMid, 0.04], [L, yMid + 0.58, 0.04], [0, yMid + 0.58, 0.04], C.ablaq, M.ABLAQ, 195, 195, 212, 212);
      mk.quad([0, yMid + 0.58, 0], [L, yMid + 0.58, 0], [L, fai0, 0], [0, fai0, 0], C.stone, M.STONE, 195, 195, 228, 228);
      mk.quad([0, fai0, 0.03], [L, fai0, 0.03], [L, fai1, 0.03], [0, fai1, 0.03], C.faience, M.FAIENCE, 215, 215, 232, 232);
      mk.quad([0, fai1, 0], [L, fai1, 0], [L, H, 0], [0, H, 0], C.stoneTrim, M.STONE, 225, 225, 240, 240);
      if (isLong) {
        mk.box(0, H - 0.44, -0.02, uEnd, H, 0.24, C.stoneTrim, M.STONE, 195, 242, 'k');
        const nB = 4;
        const bw = (uEnd - 1.6) / nB;
        for (let k = 0; k < nB; k++) {
          const bm = 0.8 + (k + 0.5) * bw;
          if (bm > pL && bm < pR) continue;
          mk.quad([bm - 0.72, 1.4, 0.04], [bm + 0.72, 1.4, 0.04], [bm + 0.72, 4.1, 0.04], [bm - 0.72, 4.1, 0.04], C.glass, M.GLASS, 130, 130, 165, 165);
          mk.quad([bm - 0.65, 5.7, 0.04], [bm + 0.65, 5.7, 0.04], [bm + 0.65, fai0 - 0.55, 0.04], [bm - 0.65, fai0 - 0.55, 0.04], C.glass, M.GLASS, 150, 150, 180, 180);
        }
      }
    } else {
      // NEAR LOD: Rusticated base, ablaq stringcourse, main limestone shaft, turquoise faience frieze & cornice
      mk.box(0, 0, -0.02, uEnd, 0.85, 0.12, C.stoneDark, M.STONE, 105, 180, 'kb');
      if (uEnd < L - 0.1) mk.quad([uEnd, 0, 0], [L, 0, 0], [L, yMid, 0], [uEnd, yMid, 0], C.stoneDark, M.STONE, 125, 125, 185, 185);
      mk.quad([0, 0.85, 0], [uEnd, 0.85, 0], [uEnd, yMid, 0], [0, yMid, 0], C.stoneDark, M.STONE, 165, 165, 195, 195);
      mk.box(0, yMid - 0.08, -0.02, uEnd, yMid + 0.58, 0.14, C.ablaq, M.ABLAQ, 188, 222, 'k');
      mk.quad([0, yMid + 0.58, 0], [L, yMid + 0.58, 0], [L, fai0, 0], [0, fai0, 0], C.stone, M.STONE, 195, 195, 232, 232);
      mk.box(0, fai0, -0.01, uEnd, fai1, 0.06, C.faience, M.FAIENCE, 215, 235, 'k');
      mk.quad([0, fai1, 0], [L, fai1, 0], [L, H, 0], [0, H, 0], C.stoneTrim, M.STONE, 222, 222, 240, 240);
      mk.box(0, H - 0.46, -0.02, uEnd, H, 0.28, C.stoneTrim, M.STONE, 198, 246, 'k');

      if (isLong) {
        const nBays = isNW ? 3 : 4;
        const bw = (uEnd - 1.8) / nBays;
        for (let k = 0; k < nBays; k++) {
          const bu0 = 0.9 + k * bw, bu1 = bu0 + bw, bm = (bu0 + bu1) * 0.5;
          if (bu1 > pL && bu0 < pR) continue;
          // Lower glazed pointed window
          addPointedWindow(mk, bm - 0.78, bm + 0.78, 1.35, yMid - 0.45, 0.0, 0.18, {
            matFill: M.GLASS, colFill: C.glass, frameW: 0.15, withMashrabiya: true, withScreenTop: false, halfSegs: 2, aoBase: 195,
          });
          // Upper carved Islamic stone screen (qamariyya)
          addPointedWindow(mk, bm - 0.68, bm + 0.68, yMid + 1.05, fai0 - 0.55, 0.0, 0.16, {
            matFill: M.SCREEN, colFill: C.screen, frameW: 0.14, withMashrabiya: false, withSill: true, halfSegs: 2, aoBase: 215,
          });
        }
        // Street-facing lanterns on SW (Ramses Square) facade (y=3.9m <= 9m -> light.js!)
        if (isSW) {
          addLantern(mk, L * 0.25, 3.9, 0.02, true);
          addLantern(mk, L * 0.75, 3.9, 0.02, true);
        }
      } else if (isApse && L >= 2.6) {
        // Upper Islamic stone screen windows on the SE Qibla / mihrab apse faces!
        const hw = Math.min(L * 0.28, 0.65);
        addPointedWindow(mk, L * 0.5 - hw, L * 0.5 + hw, yMid + 1.15, fai0 - 0.55, 0.0, 0.14, {
          matFill: M.SCREEN, colFill: C.screen, frameW: 0.12, withMashrabiya: false, withSill: true, halfSegs: 2, aoBase: 215,
        });
      }
    }

    if (isNE) {
      // Hero mosque entrance portal stays softly monument-lit at night
      mk.uq = 0;
      mk.wall(e.a[0], e.a[1], e.b[0], e.b[1], 0);
      addMosquePortal(mk, L * 0.5, H, hi, plaquesOut, meta);
      if (hi) {
        mk.wall(e.a[0], e.a[1], e.b[0], e.b[1], 0);
        addLantern(mk, L * 0.5 - 2.35, 3.9, 0.62, true);
        addLantern(mk, L * 0.5 + 2.35, 3.9, 0.62, true);
      }
    }
    mk.resetFrame();
  }

  // Roof slab, parapet, and stepped Mamluk merlons (unfloodlit so dome & minaret stand out cleanly at night)
  mk.uq = UQ;
  const merlonEdges = new Set(edges.filter((e) => e.L >= 5.0).map((e) => e.i));
  addRoofAndParapet(mk, meta, H, 0.88, hi, merlonEdges);
  mk.uq = 0;

  // Central Ribbed Mosque Dome at max inscribed center of the 9-vert footprint
  const mainC = findInscribedCenter(ptsMap, x0, x1, y0, y1, 0.6);
  const domeR = clamp(mainC.r * 0.44, 3.8, 4.6);
  addNeoMamlukDome(mk, mainC.x, H, -mainC.y, domeR, hi, {
    drumH: 2.9, domeH: 5.2, plinthH: 1.25, ribCount: 12, ribAmp: 0.050, finialScale: 1.05, withClerestory: true,
  });

  // Slender Mamluk Minaret strictly inside the mosque's prominent East corner facing Ramses Square & Station!
  // Pull v1 (East corner, max x in ptsMap) inward toward mainC until strictly inside by >= 2.2m & clear of dome!
  let eastV = ptsMap[0];
  for (const p of ptsMap) if (p[0] > eastV[0]) eastV = p;
  let mx = mainC.x + 5.2, my = mainC.y + 1.2;
  for (let t = 0.18; t <= 0.48; t += 0.03) {
    const tx = lerp(eastV[0], mainC.x, t);
    const ty = lerp(eastV[1], mainC.y, t);
    const clr = distToPoly2D(ptsMap, tx, ty);
    const sep = Math.hypot(tx - mainC.x, ty - mainC.y);
    if (clr >= 2.15 && sep >= domeR + 2.5) {
      mx = tx; my = ty;
      break;
    }
  }
  addMamlukMinaret(mk, mx, H, -my, hi);

  return mk;
}

// ============================================================================
// Pure headless geometry builder (exported for Node tests and browser init)
// ============================================================================

export function buildRamsesGeos(prepData, T) {
  const data = prepData || prepRamses({});
  const headPlaques = [];
  const headClocks = [];
  const mosquePlaques = [];

  const headFar = buildHeadHouse(data.headhouse, false, null, null).geo(T);
  const headNear = buildHeadHouse(data.headhouse, true, headPlaques, headClocks).geo(T);
  const shedFar = buildTrainShed(data.shed, false).geo(T);
  const shedNear = buildTrainShed(data.shed, true).geo(T);
  const mosqueFar = buildMosque(data.mosque, false, null).geo(T);
  const mosqueNear = buildMosque(data.mosque, true, mosquePlaques).geo(T);

  return {
    headhouse: { far: headFar, near: headNear, plaques: headPlaques, clocks: headClocks, meta: data.headhouse },
    shed: { far: shedFar, near: shedNear, plaques: [], clocks: [], meta: data.shed },
    mosque: { far: mosqueFar, near: mosqueNear, plaques: mosquePlaques, clocks: [], meta: data.mosque },
  };
}

// ---- Bilingual Arabic/English carved entrance plaques & Station Facade Clock (browser CanvasTexture, near LOD only)

function createPlaqueMesh(T, desc, origin, userData) {
  if (typeof document === 'undefined') return null;
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 192;
  const g = canvas.getContext('2d');
  if (!g) return null;

  g.fillStyle = '#c8b89a';
  g.fillRect(0, 0, 512, 192);
  g.strokeStyle = '#6f5c41';
  g.lineWidth = 10;
  g.strokeRect(8, 8, 496, 176);
  g.strokeStyle = '#b98f46';
  g.lineWidth = 3;
  g.strokeRect(20, 20, 472, 152);

  g.fillStyle = '#1f6a60';
  for (const [cx, cy] of [[34, 34], [478, 34], [34, 158], [478, 158]]) {
    g.beginPath();
    g.moveTo(cx, cy - 7); g.lineTo(cx + 7, cy); g.lineTo(cx, cy + 7); g.lineTo(cx - 7, cy);
    g.closePath();
    g.fill();
  }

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
  mesh.position.set(origin[0] + desc.pos[0], origin[1] + desc.pos[1], origin[2] + desc.pos[2]);
  mesh.rotation.y = Math.atan2(desc.normal[0], desc.normal[2]);
  mesh.castShadow = false;
  mesh.receiveShadow = true;
  mesh.renderOrder = 22;
  mesh.visible = false;
  mesh.matrixAutoUpdate = false;
  mesh.updateMatrix();
  mesh.userData.name = userData.name;
  mesh.userData.info = userData.info;
  return { mesh, mat, tex, geo, isClock: false };
}

function createClockMesh(T, desc, origin, userData) {
  if (typeof document === 'undefined') return null;
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 256;
  const g = canvas.getContext('2d');
  if (!g) return null;

  const cx = 128, cy = 128, r = 120;
  // Warm cream railway clock dial
  g.fillStyle = '#f2e5c9';
  g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.fill();
  // Ornate bronze & turquoise outer rings
  g.strokeStyle = '#6f5528';
  g.lineWidth = 10;
  g.beginPath(); g.arc(cx, cy, r - 4, 0, TAU); g.stroke();
  g.strokeStyle = '#1f6a60';
  g.lineWidth = 4;
  g.beginPath(); g.arc(cx, cy, r - 14, 0, TAU); g.stroke();

  // 12 hour markers + Roman/Eastern Arabic numerals
  const nums = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'];
  g.fillStyle = '#241a10';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.font = '700 20px Georgia,serif';
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * TAU - Math.PI * 0.5;
    const ca = Math.cos(a), sa = Math.sin(a);
    g.strokeStyle = '#241a10';
    g.lineWidth = i % 3 === 0 ? 4 : 2;
    g.beginPath();
    g.moveTo(cx + ca * (r - 20), cy + sa * (r - 20));
    g.lineTo(cx + ca * (r - 30), cy + sa * (r - 30));
    g.stroke();
    g.fillText(nums[i], cx + ca * (r - 44), cy + sa * (r - 44));
  }

  // Classic railway hands set to 10:10
  const drawHand = (ang, len, lw) => {
    g.strokeStyle = '#1c150e';
    g.lineWidth = lw;
    g.lineCap = 'round';
    g.beginPath();
    g.moveTo(cx, cy);
    g.lineTo(cx + Math.cos(ang) * len, cy + Math.sin(ang) * len);
    g.stroke();
  };
  drawHand((-60 - 90) * Math.PI / 180, 56, 7);  // hour hand ~10
  drawHand((60 - 90) * Math.PI / 180, 82, 5);   // minute hand ~2 (10 min)
  g.fillStyle = '#b98f46';
  g.beginPath(); g.arc(cx, cy, 8, 0, TAU); g.fill();

  const tex = new T.CanvasTexture(canvas);
  tex.colorSpace = T.SRGBColorSpace;
  tex.anisotropy = 4;

  const mat = new T.MeshStandardMaterial({
    map: tex,
    emissiveMap: tex,
    emissive: new T.Color(0xffdfa0),
    emissiveIntensity: 0.08,
    roughness: 0.55,
    metalness: 0.06,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2,
  });

  const geo = new T.CircleGeometry(desc.radius, 24);
  const mesh = new T.Mesh(geo, mat);
  mesh.position.set(origin[0] + desc.pos[0], origin[1] + desc.pos[1], origin[2] + desc.pos[2]);
  mesh.rotation.y = Math.atan2(desc.normal[0], desc.normal[2]);
  mesh.castShadow = false;
  mesh.receiveShadow = true;
  mesh.renderOrder = 22;
  mesh.visible = false;
  mesh.matrixAutoUpdate = false;
  mesh.updateMatrix();
  mesh.userData.name = userData.name;
  mesh.userData.info = userData.info;
  return { mesh, mat, tex, geo, isClock: true };
}

// ============================================================================
// Main browser initialization
// ============================================================================

export async function initRamses(w, getMarks, prepData) {
  const { T, S, U, cam, phone, mons, gy, dirty } = w;
  while (!getMarks || !getMarks()) {
    await new Promise((r) => setTimeout(r, 120));
  }
  const { mat } = getMarks();
  const data = prepData || prepRamses({ BL: w.BL });
  const built = buildRamsesGeos(data, T);

  const items = [];
  const decalRecords = [];
  const meshes = [];

  for (const key of ['headhouse', 'shed', 'mosque']) {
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

    const decals = [];
    for (const desc of entry.plaques || []) {
      const rec = createPlaqueMesh(T, desc, origin, ud);
      if (rec) {
        S.add(rec.mesh);
        decals.push(rec.mesh);
        decalRecords.push(rec);
        meshes.push(rec.mesh);
      }
    }
    for (const desc of entry.clocks || []) {
      const rec = createClockMesh(T, desc, origin, ud);
      if (rec) {
        S.add(rec.mesh);
        decals.push(rec.mesh);
        decalRecords.push(rec);
        meshes.push(rec.mesh);
      }
    }

    items.push({
      x: origin[0],
      z: origin[2],
      r: m.r,
      far: farMesh,
      near: nearMesh,
      decals,
      isNear: false,
    });
  }

  const NR = phone ? 380 : 620;
  const HYS = 28;
  const NR_IN = NR - HYS * 0.5;
  const NR_OUT = NR + HYS * 0.5;
  const DECAL_D = NR * 0.78;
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
      const showDecal = it.isNear && d < DECAL_D;
      for (let k = 0; k < it.decals.length; k++) {
        if (it.decals[k].visible !== showDecal) {
          it.decals[k].visible = showDecal;
          changed = true;
        }
      }
    }
    const nt = U?.uNight?.value || 0;
    if (Math.abs(nt - lastNight) > 0.005) {
      lastNight = nt;
      for (let i = 0; i < decalRecords.length; i++) {
        const rec = decalRecords[i];
        rec.mat.emissiveIntensity = rec.isClock ? 0.08 + nt * 0.85 : 0.04 + nt * 0.45;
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
    for (const rec of decalRecords) {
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
