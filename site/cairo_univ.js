// Cairo University Main Campus (Giza): Main Hall & 52m Great Dome, 42m Clock Tower,
// Faculty of Law, Faculty of Arts, Faculty of Science, Central Library, and
// Faculty of Economics & Political Science — modelled on their real OSM footprints.
//
// Self-contained ES module:
// - Zero top-level bare imports (pure headless `buildCairoUnivGeos` usable in Node tests).
// - Reuses landmarks.js's shared `marks.mat` (zero new building shader compiles).
// - Exports `filterCairoUniv(list)` for asynchronous interception inside app.js's `addBuildings(list)`
//   (marks matched giza_buildings.json / fill_b17.json footprints `b[5] = 9` before `reg(i)`).
// - Emits `m=14` warm lanterns at `y <= 9m` automatically picked up by light.js.

const TAU = Math.PI * 2;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;

// ---- Verified OSM footprints (metres: [x_east, y_north]) from giza_buildings.json & fill_b17.json.
// Used as resilient defaults and exact matching targets for `filterCairoUniv(list)`.

const OSM_PARTS = {
  mainHall: {
    name: 'Main Hall',
    h: 18.0,
    cx: -3111.2,
    cy: -2400.1,
    tol: 12,
    minVerts: 30,
    rings: [[
      [-3121.2, -2375.5], [-3121.9, -2371.3], [-3144.2, -2376.0], [-3143.5, -2379.3],
      [-3148.0, -2379.7], [-3146.2, -2392.8], [-3169.7, -2396.4], [-3168.2, -2404.0],
      [-3171.5, -2404.5], [-3168.8, -2421.1], [-3165.5, -2420.6], [-3164.2, -2428.4],
      [-3142.2, -2425.1], [-3139.9, -2438.4], [-3107.0, -2432.5], [-3110.0, -2420.5],
      [-3097.7, -2417.7], [-3099.4, -2406.9], [-3088.2, -2405.1], [-3087.2, -2411.7],
      [-3085.8, -2411.5], [-3084.4, -2420.0], [-3085.8, -2420.3], [-3083.8, -2432.3],
      [-3063.5, -2429.0], [-3067.3, -2405.8], [-3071.4, -2406.3], [-3073.8, -2388.8],
      [-3070.1, -2388.3], [-3074.2, -2363.2], [-3094.5, -2366.5], [-3092.5, -2378.4],
      [-3090.7, -2378.1], [-3089.4, -2386.2], [-3091.2, -2386.5], [-3090.1, -2393.4],
      [-3101.3, -2395.2], [-3103.0, -2385.4], [-3113.4, -2387.5], [-3116.2, -2374.7],
    ]],
  },
  mainPortico: {
    name: '',
    h: 20.0,
    cx: -3069.3,
    cy: -2397.1,
    tol: 6,
    maxVerts: 8,
    rings: [[
      [-3067.1, -2387.9], [-3073.8, -2388.8], [-3071.4, -2406.3], [-3064.7, -2405.4],
    ]],
  },
  mainDome: {
    name: 'Main Hall',
    h: 41.0,
    cx: -3122.6,
    cy: -2407.1,
    tol: 8,
    minVerts: 12,
    maxVerts: 28,
    rings: [[
      [-3123.9, -2424.5], [-3118.4, -2423.9], [-3113.3, -2421.6], [-3109.1, -2417.8],
      [-3106.4, -2413.0], [-3105.2, -2407.6], [-3105.8, -2402.0], [-3108.1, -2397.0],
      [-3111.9, -2392.9], [-3117.3, -2389.9], [-3123.4, -2388.9], [-3129.5, -2390.1],
      [-3134.8, -2393.3], [-3138.7, -2398.1], [-3140.7, -2404.0], [-3140.6, -2410.1],
      [-3138.3, -2415.9], [-3134.3, -2420.6], [-3129.4, -2423.3],
    ]],
  },
  mainCupola: {
    name: 'Main Hall',
    h: 51.0,
    cx: -3123.4,
    cy: -2406.6,
    tol: 6,
    maxVerts: 11,
    rings: [[
      [-3122.8, -2410.1], [-3120.3, -2408.2], [-3120.2, -2405.9], [-3121.5, -2404.0],
      [-3123.8, -2403.5], [-3125.8, -2404.5], [-3126.7, -2407.4], [-3125.8, -2409.2],
    ]],
  },
  mainNotchOverlap: {
    // Minor OSM box overlapping Main Hall's north wing (gb[4390]); suppressed so zero z-fighting occurs.
    name: '',
    h: 13.1,
    cx: -3111.9,
    cy: -2382.5,
    tol: 4,
    maxVerts: 6,
    suppressOnly: true,
    rings: [[
      [-3109.3, -2385.4], [-3109.7, -2379.3], [-3114.5, -2379.6], [-3114.1, -2385.8],
    ]],
  },
  clockTower: {
    name: 'Cairo University Clock Tower',
    h: 42.0,
    cx: -3088.5,
    cy: -2329.8,
    tol: 8,
    maxVerts: 8,
    rings: [[
      [-3093.7, -2326.0], [-3092.3, -2334.9], [-3083.3, -2333.5], [-3084.7, -2324.7],
    ]],
  },
  clockAnnexSouth: {
    name: '',
    h: 11.8,
    cx: -3085.9,
    cy: -2346.2,
    tol: 6,
    maxVerts: 10,
    rings: [[
      [-3083.3, -2333.5], [-3092.3, -2334.9], [-3089.4, -2352.1],
      [-3087.6, -2353.5], [-3082.3, -2352.7], [-3080.6, -2350.6],
    ]],
  },
  clockAnnexNorth: {
    name: '',
    h: 3.3,
    cx: -3090.9,
    cy: -2315.1,
    tol: 6,
    maxVerts: 10,
    rings: [[
      [-3093.7, -2326.0], [-3084.7, -2324.7], [-3087.0, -2310.3],
      [-3089.4, -2308.6], [-3094.9, -2309.5], [-3096.0, -2311.7],
    ]],
  },
  law: {
    name: 'Faculty of Law',
    h: 13.2,
    cx: -3001.7,
    cy: -2459.6,
    tol: 12,
    minVerts: 12,
    rings: [
      [
        [-2964.9, -2444.3], [-2965.9, -2438.3], [-2990.5, -2442.2], [-2990.6, -2441.6],
        [-3005.3, -2443.0], [-3017.5, -2445.9], [-3017.4, -2446.5], [-3042.3, -2450.4],
        [-3041.4, -2456.5], [-3045.4, -2461.1], [-3043.4, -2474.0], [-3038.0, -2477.4],
        [-3037.3, -2482.0], [-3012.3, -2478.0], [-3011.8, -2481.3], [-2985.8, -2477.2],
        [-2986.4, -2473.9], [-2960.8, -2469.9], [-2961.9, -2463.1], [-2957.8, -2457.3],
        [-2959.1, -2447.0],
      ],
      [[-3015.4, -2468.2], [-3025.5, -2470.0], [-3027.1, -2460.9], [-3017.0, -2459.1]],
      [[-2991.6, -2454.9], [-2981.4, -2453.1], [-2979.8, -2462.1], [-2990.0, -2463.9]],
    ],
  },
  arts: {
    name: '',
    h: 13.6,
    cx: -3025.1,
    cy: -2318.2,
    tol: 12,
    minVerts: 12,
    rings: [
      [
        [-3038.2, -2308.1], [-3062.8, -2311.8], [-3061.7, -2319.0], [-3063.7, -2319.3],
        [-3066.6, -2322.3], [-3064.6, -2335.6], [-3061.2, -2337.7], [-3058.8, -2337.3],
        [-3057.9, -2343.1], [-2981.9, -2331.6], [-2983.0, -2324.7], [-2978.3, -2321.0],
        [-2979.6, -2309.2], [-2983.8, -2306.7], [-2985.7, -2307.0], [-2986.7, -2300.2],
        [-3011.9, -2304.1], [-3012.4, -2301.3], [-3038.7, -2305.3],
      ],
      [[-3034.2, -2330.1], [-3043.9, -2331.6], [-3045.4, -2321.7], [-3035.6, -2320.2]],
      [[-3010.3, -2316.3], [-3000.1, -2314.7], [-2998.6, -2324.6], [-3008.8, -2326.2]],
    ],
  },
  scienceSouth: {
    name: '',
    h: 14.1,
    cx: -3248.4,
    cy: -2429.2,
    tol: 12,
    minVerts: 20,
    rings: [[
      [-3245.2, -2424.7], [-3246.0, -2419.9], [-3280.9, -2425.7], [-3280.7, -2427.0],
      [-3294.5, -2429.3], [-3294.0, -2432.0], [-3306.4, -2434.1], [-3304.8, -2443.5],
      [-3292.4, -2441.4], [-3291.9, -2444.5], [-3278.1, -2442.2], [-3277.6, -2445.7],
      [-3242.7, -2439.8], [-3243.9, -2432.7], [-3237.4, -2431.6], [-3236.1, -2439.6],
      [-3228.9, -2438.4], [-3228.5, -2440.6], [-3226.1, -2441.4], [-3223.5, -2441.3],
      [-3221.0, -2440.5], [-3218.9, -2439.0], [-3219.3, -2436.9], [-3212.7, -2435.8],
      [-3217.2, -2408.5], [-3223.2, -2409.5], [-3223.5, -2407.9], [-3225.6, -2407.1],
      [-3229.9, -2407.2], [-3233.6, -2409.6], [-3233.4, -2411.1], [-3240.5, -2412.3],
      [-3238.7, -2423.7],
    ]],
  },
  scienceNorth: {
    name: '',
    h: 13.6,
    cx: -3257.2,
    cy: -2385.0,
    tol: 12,
    minVerts: 10,
    rings: [[
      [-3309.2, -2384.7], [-3307.2, -2396.7], [-3285.0, -2393.2], [-3284.3, -2397.5],
      [-3269.8, -2395.2], [-3270.5, -2390.9], [-3242.5, -2386.5], [-3242.0, -2389.9],
      [-3197.8, -2382.9], [-3200.3, -2367.5], [-3245.7, -2374.6], [-3245.3, -2377.1],
      [-3250.5, -2377.9], [-3250.9, -2375.4],
    ]],
  },
  scienceBridge: {
    name: '',
    h: 4.2,
    cx: -3238.2,
    cy: -2400.6,
    tol: 5,
    maxVerts: 6,
    rings: [[
      [-3242.0, -2389.9], [-3238.4, -2411.9], [-3234.3, -2411.3], [-3237.9, -2389.2],
    ]],
  },
  library: {
    name: '',
    h: 15.0,
    cx: -3111.2,
    cy: -2508.0,
    tol: 12,
    minVerts: 10,
    rings: [[
      [-3142.2, -2486.7], [-3133.7, -2539.0], [-3118.3, -2536.5], [-3120.8, -2520.9],
      [-3097.7, -2517.1], [-3095.1, -2533.0], [-3080.2, -2530.6], [-3088.6, -2478.9],
      [-3104.3, -2481.5], [-3102.6, -2491.9], [-3124.6, -2495.5], [-3126.5, -2484.1],
    ]],
  },
  economics: {
    name: 'Faculty of Economics And Political Science',
    h: 18.1,
    cx: -3275.3,
    cy: -2273.0,
    tol: 12,
    minVerts: 10,
    rings: [[
      [-3264.3, -2266.7], [-3264.2, -2267.4], [-3319.3, -2275.9], [-3318.4, -2281.6],
      [-3322.3, -2282.2], [-3321.7, -2285.8], [-3318.0, -2285.3], [-3317.0, -2291.9],
      [-3227.2, -2278.1], [-3229.7, -2261.7], [-3243.6, -2263.9], [-3243.7, -2263.4],
      [-3248.5, -2264.1], [-3248.1, -2266.2], [-3259.1, -2267.9], [-3259.4, -2266.0],
    ]],
  },
};

export const LANDMARK_INFO = {
  mainHall: {
    name: 'Cairo University Main Hall',
    info: 'Grand Celebration Hall (1928–1935), centerpiece of Cairo University’s Giza campus. Footprint and 52 m copper-patina Great Dome mapped; its colonnaded eastern portico, drum clerestory, and Beaux-Arts facades are modelled.',
  },
  clockTower: {
    name: 'Cairo University Clock Tower',
    info: 'Iconic 42 m Giza campus clock tower rising beside the Grand Plaza (1937). Footprint and flanking stone wings mapped; its limestone shaft, four illuminated clock dials, arched belfry, and patina cupola are modelled.',
  },
  law: {
    name: 'Faculty of Law',
    info: 'One of Egypt’s oldest faculties (founded 1868, moved to Giza in 1929), framing the south side of Cairo University’s Grand Plaza. Footprint and twin open courtyards mapped; Neo-Classical portico and facades modelled.',
  },
  arts: {
    name: 'Faculty of Arts',
    info: 'Founding faculty of Cairo University (1908), framing the north flank of the Grand Plaza opposite the Faculty of Law. Footprint and twin open courtyards mapped; matching Neo-Classical colonnade portico modelled.',
  },
  science: {
    name: 'Faculty of Science',
    info: 'Established in 1925 west of the Main Hall, comprising twin Neo-Classical academic wings linked by a stone arcade. Footprints mapped; limestone colonnade pilasters, pedimented entry, and lecture facades modelled.',
  },
  library: {
    name: 'Central Library',
    info: 'Historic H-plan Central Library south of Main Hall housing Cairo University’s rare manuscripts and academic collections. Footprint mapped; colonnaded reading wings and rooftop clerestory skylight monitor modelled.',
  },
  economics: {
    name: 'Faculty of Economics & Political Science',
    info: 'Founded in 1960 on the northwest campus. Footprint mapped; its mid-century Cairo academic facade with ground-floor colonnaded loggia, horizontal ribbon slabs, and brise-soleil sun-breakers is modelled.',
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
  BRONZE: 7,
  PATINA: 11,
  PAVING: 12,
  LANTERN: 14,
  VEIN: 18,
};

// Calibrated palette (landmarks.js multiplies aC.rgb by 2.32 -> 110 is neutral 1.0)
const C = {
  stone: [122, 115, 105],
  stoneDark: [106, 99, 90],
  stoneTrim: [135, 129, 118],
  drum: [129, 123, 113],
  plaster: [132, 126, 116],
  marble: [122, 119, 114],
  vein: [118, 114, 108],
  glass: [112, 112, 112],
  wood: [152, 136, 120],
  bronze: [132, 148, 138],
  patina: [116, 124, 118],
  brass: [124, 118, 108],
  paving: [124, 120, 113],
  lantern: [255, 204, 122],
  clockDial: [148, 144, 134],
};

// ---- 2D polygon & hole triangulation utilities (pure JS, no Three.js dependency)

function signedArea2D(pts) {
  let a = 0;
  for (let i = 0, n = pts.length; i < n; i++) {
    const p = pts[i], q = pts[(i + 1) % n];
    a += p[0] * q[1] - q[0] * p[1];
  }
  return a * 0.5;
}

function ensureCCW(pts) {
  const out = pts.map((p) => [p[0], p[1]]);
  if (signedArea2D(out) < 0) out.reverse();
  return out;
}

function ensureCW(pts) {
  const out = pts.map((p) => [p[0], p[1]]);
  if (signedArea2D(out) > 0) out.reverse();
  return out;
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
  let guard = n * n + 32;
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
        // Skip bridge duplicate vertices sharing exact coords with triangle corners
        const px = pts[ik][0], py = pts[ik][1];
        if (
          (Math.abs(px - pts[i0][0]) < 1e-6 && Math.abs(py - pts[i0][1]) < 1e-6) ||
          (Math.abs(px - pts[i1][0]) < 1e-6 && Math.abs(py - pts[i1][1]) < 1e-6) ||
          (Math.abs(px - pts[i2][0]) < 1e-6 && Math.abs(py - pts[i2][1]) < 1e-6)
        ) continue;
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
      // Drop degenerate collinear vertex first if present
      let dropped = false;
      for (let i = 0; i < V.length; i++) {
        const i0 = V[(i + V.length - 1) % V.length], i1 = V[i], i2 = V[(i + 1) % V.length];
        if (Math.abs(cross(i0, i1, i2)) <= 1e-6) {
          V.splice(i, 1);
          dropped = true;
          break;
        }
      }
      if (!dropped) {
        tris.push([V[0], V[1], V[2]]);
        V.splice(1, 1);
      }
    }
  }
  if (V.length === 3 && cross(V[0], V[1], V[2]) > 1e-7) tris.push([V[0], V[1], V[2]]);
  return tris;
}

// Merge CW holes into a CCW outer ring via horizontal +X ray bridges (Eberly algorithm), then triangulate.
function triangulateWithHoles(outerCCW, holesCW) {
  let poly = outerCCW.map((p) => [p[0], p[1]]);
  if (!holesCW || !holesCW.length) {
    return { pts: poly, tris: triangulateCCW(poly) };
  }
  const sortedHoles = holesCW
    .map((h) => ensureCW(h))
    .map((h) => {
      let bestI = 0;
      for (let i = 1; i < h.length; i++) {
        if (h[i][0] > h[bestI][0] || (h[i][0] === h[bestI][0] && h[i][1] > h[bestI][1])) bestI = i;
      }
      return { ring: h, maxI: bestI, maxX: h[bestI][0] };
    })
    .sort((a, b) => b.maxX - a.maxX);

  const cross2 = (a, b, c) =>
    (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);

  for (const { ring, maxI } of sortedHoles) {
    const M = ring[maxI];
    let bestT = Infinity;
    let bestEdge = -1;
    const n = poly.length;
    for (let i = 0; i < n; i++) {
      const a = poly[i], b = poly[(i + 1) % n];
      if ((a[1] > M[1]) === (b[1] > M[1])) continue;
      // For a CCW polygon, exterior is to the right of upward edges crossing M.y (a.y <= M.y < b.y)
      if (b[1] <= a[1]) continue;
      const t = (M[1] - a[1]) / (b[1] - a[1]);
      const ix = a[0] + t * (b[0] - a[0]);
      if (ix >= M[0] - 1e-6 && ix - M[0] < bestT) {
        bestT = ix - M[0];
        bestEdge = i;
      }
    }
    let bridgeIdx = 0;
    if (bestEdge >= 0) {
      const a = poly[bestEdge], b = poly[(bestEdge + 1) % n];
      const I = [M[0] + bestT, M[1]];
      let pIdx = a[0] >= b[0] ? bestEdge : (bestEdge + 1) % n;
      const P = poly[pIdx];
      // Check if any reflex vertex of `poly` lies strictly inside triangle (M, I, P)
      let bestAng = Infinity;
      let bestDist = Infinity;
      let chosen = pIdx;
      for (let i = 0; i < n; i++) {
        if (i === pIdx) continue;
        const R = poly[i];
        if (R[0] < M[0] - 1e-6) continue;
        const prev = poly[(i + n - 1) % n], next = poly[(i + 1) % n];
        if (cross2(prev, R, next) >= -1e-7) continue; // convex, skip
        const s1 = cross2(M, I, R), s2 = cross2(I, P, R), s3 = cross2(P, M, R);
        const sameSign = (s1 >= -1e-7 && s2 >= -1e-7 && s3 >= -1e-7) || (s1 <= 1e-7 && s2 <= 1e-7 && s3 <= 1e-7);
        if (!sameSign) continue;
        const dx = R[0] - M[0], dy = R[1] - M[1];
        const ang = Math.abs(Math.atan2(dy, dx));
        const d2 = dx * dx + dy * dy;
        if (ang < bestAng - 1e-6 || (Math.abs(ang - bestAng) <= 1e-6 && d2 < bestDist)) {
          bestAng = ang;
          bestDist = d2;
          chosen = i;
        }
      }
      bridgeIdx = chosen;
    } else {
      // Fallback: nearest visible vertex in poly
      let bestD = Infinity;
      for (let i = 0; i < n; i++) {
        const d = Math.hypot(poly[i][0] - M[0], poly[i][1] - M[1]);
        if (d < bestD) { bestD = d; bridgeIdx = i; }
      }
    }
    const reordered = [];
    for (let k = 0; k < ring.length; k++) reordered.push(ring[(maxI + k) % ring.length]);
    const nextPoly = [
      ...poly.slice(0, bridgeIdx + 1),
      ...reordered,
      reordered[0],
      poly[bridgeIdx],
      ...poly.slice(bridgeIdx + 1),
    ];
    poly = nextPoly;
  }
  return { pts: poly, tris: triangulateCCW(poly) };
}

// Inward mitered offset ring for parapet inner wall (works for CCW outer or CW hole when sign = +/-1).
function offsetRing(pts, inset) {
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
      const dist = Math.min(Math.abs(inset) * 1.7, Math.abs(inset) / denom) * Math.sign(inset);
      out[i] = [p1[0] + bx * dist, p1[1] + by * dist];
    }
  }
  return out;
}

// ---- Async footprint capture & filtering inside app.js's `addBuildings(list)`

const captured = Object.create(null);
const listeners = [];

function parseRingsFromBL(b) {
  return b[4].map((r) => {
    const pts = [];
    for (let i = 0; i < r.length; i += 2) pts.push([r[i] / 10, r[i + 1] / 10]);
    return pts;
  });
}

function ringCentroid(pts) {
  let sx = 0, sy = 0;
  for (let i = 0; i < pts.length; i++) { sx += pts[i][0]; sy += pts[i][1]; }
  return [sx / (pts.length || 1), sy / (pts.length || 1)];
}

/**
 * Called inside app.js's `addBuildings(list)` BEFORE `reg(i)` as Giza & fill_b17 stream in.
 * Detects all targeted Cairo University footprints, captures their exact OSM rings/heights,
 * marks `b[5] = 9` (hiding generic extruded boxes while preserving collision solids),
 * and notifies any live Cairo University instance.
 */
export function filterCairoUniv(list) {
  if (!Array.isArray(list) || !list.length) return 0;
  let matched = 0;
  for (let idx = 0; idx < list.length; idx++) {
    const b = list[idx];
    if (!b || !b[4] || !b[4][0] || b[4][0].length < 6) continue;
    const r0 = b[4][0];
    const nv = r0.length >> 1;
    let sx = 0, sy = 0;
    for (let k = 0; k < r0.length; k += 2) { sx += r0[k]; sy += r0[k + 1]; }
    const cx = sx / (nv * 10), cy = sy / (nv * 10);
    // Fast campus bounding reject before checking individual OSM parts
    if (cx < -3350 || cx > -2940 || cy < -2560 || cy > -2240) continue;

    for (const key in OSM_PARTS) {
      const spec = OSM_PARTS[key];
      if (spec.minVerts && nv < spec.minVerts) continue;
      if (spec.maxVerts && nv > spec.maxVerts) continue;
      const d = Math.hypot(cx - spec.cx, cy - spec.cy);
      if (d <= spec.tol) {
        b[5] = 9; // hide generic box while keeping collision solid in grid/box!
        matched++;
        if (!spec.suppressOnly) {
          captured[key] = {
            h: b[0] > 0 ? b[0] / 10 : spec.h,
            name: b[2] || spec.name,
            rings: parseRingsFromBL(b),
            cx,
            cy,
          };
        }
        break;
      }
    }
  }
  if (matched > 0) {
    for (let i = 0; i < listeners.length; i++) listeners[i](captured);
  }
  return matched;
}

function getPartData(overrides, key) {
  const src = (overrides && overrides[key]) || captured[key] || OSM_PARTS[key];
  const outer = ensureCCW(src.rings[0]);
  const holes = (src.rings.slice(1) || []).map((h) => ensureCW(h));
  const [cx, cy] = ringCentroid(outer);
  return {
    h: src.h,
    name: src.name || OSM_PARTS[key].name,
    outer,
    holes,
    cx,
    cy,
  };
}

function makeLandmarkMeta(key, parts, gyFn) {
  const info = LANDMARK_INFO[key];
  // Compute combined centroid & radius across all constituent parts
  let sx = 0, sy = 0, cnt = 0;
  let minGy = Infinity;
  for (const p of parts) {
    for (const [x, y] of p.outer) {
      sx += x; sy += y; cnt++;
      if (typeof gyFn === 'function') {
        const g = gyFn(x, y);
        if (g < minGy) minGy = g;
      }
    }
  }
  const cx = sx / (cnt || 1);
  const cy = sy / (cnt || 1);
  if (!Number.isFinite(minGy)) minGy = 0;
  let r = 0;
  const allPts = [];
  for (const p of parts) {
    for (const [x, y] of p.outer) {
      r = Math.max(r, Math.hypot(x - cx, y - cy));
      allPts.push([x, y]);
    }
  }
  return { key, name: info.name, info: info.info, cx, cy, minGy, r, pts: allPts };
}

// ---- Geometry Builder (`Mk`) matching landmarks.js `marks.mat` vertex layout

class Mk {
  constructor() {
    this.p = []; // Float32 x,y,z
    this.n = []; // Float32 nx,ny,nz -> quantized Int8x4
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
  //   local Z (d): outward normal (-tz, 0, +tx) so d>0 projects outward, d<0 recesses inward
  wall(ax, az, bx, bz, y0 = 0) {
    const dx = bx - ax, dz = bz - az;
    const L = Math.hypot(dx, dz) || 1;
    this.ox = ax; this.oy = y0; this.oz = az;
    this.tx = dx / L; this.tz = dz / L;
    this.nx = -this.tz; this.nz = this.tx;
    return L;
  }

  // Oriented box frame centered at (cx, y0, cz) with local +X = (tx, tz), local +Z = (-tz, tx)
  frameAt(cx, y0, cz, tx, tz) {
    const l = Math.hypot(tx, tz) || 1;
    this.ox = cx; this.oy = y0; this.oz = cz;
    this.tx = tx / l; this.tz = tz / l;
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

// ---- Reusable Beaux-Arts / Neo-Classical Architectural Components

// Semicircular Classical arch curve [u, y] from (u0, yS) over (uMid, yA) to (u1, yS)
function roundArchPoints(u0, u1, yS, yA, halfSegs = 2) {
  const um = (u0 + u1) * 0.5;
  const hw = (u1 - u0) * 0.5;
  const rise = Math.max(0.05, yA - yS);
  const pts = [];
  for (let i = 0; i <= halfSegs * 2; i++) {
    const ang = Math.PI * (1 - i / (halfSegs * 2)); // PI -> 0
    pts.push([um + Math.cos(ang) * hw, yS + Math.sin(ang) * rise]);
  }
  return pts;
}

// Recessed Neo-Classical arched or rectangular window (zero z-fighting, lean visible-face surround)
function addClassicalWindow(mk, u0, u1, y0, y1, dBase, depth, opts = {}) {
  const {
    arched = true,
    frameW = 0.14,
    withMullions = true,
    withSill = true,
    withKeystone = false,
    halfSegs = 2,
    aoBase = 212,
  } = opts;
  const w = u1 - u0;
  const h = y1 - y0;
  const dWall = dBase + depth;
  const dIn = dBase + 0.025;

  // Front face of 3-sided carved stone surround (zero hidden back/inner faces -> saves ~20 tris/window!)
  if (frameW > 0.01) {
    mk.quad([u0 - frameW, y0, dWall], [u0, y0, dWall], [u0, y1 + frameW, dWall], [u0 - frameW, y1 + frameW, dWall], C.stoneTrim, M.STONE, aoBase - 18, aoBase - 18, aoBase + 12, aoBase + 12);
    mk.quad([u1, y0, dWall], [u1 + frameW, y0, dWall], [u1 + frameW, y1 + frameW, dWall], [u1, y1 + frameW, dWall], C.stoneTrim, M.STONE, aoBase - 18, aoBase - 18, aoBase + 12, aoBase + 12);
    mk.quad([u0, y1, dWall], [u1, y1, dWall], [u1, y1 + frameW, dWall], [u0, y1 + frameW, dWall], C.stoneTrim, M.STONE, aoBase + 4, aoBase + 4, aoBase + 18, aoBase + 18);
  }

  // Recessed glazed window pane (M.GLASS glows warmly at night!)
  mk.quad([u0, y0, dIn], [u1, y0, dIn], [u1, y1, dIn], [u0, y1, dIn], C.glass, M.GLASS, aoBase * 0.72, aoBase * 0.72, aoBase * 0.86, aoBase * 0.86);

  // Crisp wood/bronze mullions
  const rise = arched ? Math.min(w * 0.44, h * 0.30) : 0;
  const yS = y1 - rise;
  if (withMullions) {
    const um = (u0 + u1) * 0.5;
    const dM = dIn + 0.035;
    const yCross = arched ? yS : y0 + h * 0.62;
    mk.quad([um - 0.04, y0, dM], [um + 0.04, y0, dM], [um + 0.04, yCross, dM], [um - 0.04, yCross, dM], C.wood, M.WOOD, 145, 145, 175, 175);
    mk.quad([u0, yCross - 0.04, dM], [u1, yCross - 0.04, dM], [u1, yCross + 0.04, dM], [u0, yCross + 0.04, dM], C.wood, M.WOOD, 150, 150, 175, 175);
  }

  // Inner jamb reveals + sill reveal
  mk.quad([u0, y0, dIn], [u0, y0, dWall], [u0, yS, dWall], [u0, yS, dIn], C.stoneTrim, M.STONE, 105, 175, 195, 115);
  mk.quad([u1, y0, dWall], [u1, y0, dIn], [u1, yS, dIn], [u1, yS, dWall], C.stoneTrim, M.STONE, 175, 105, 115, 195);

  if (arched) {
    const arch = roundArchPoints(u0, u1, yS, y1, halfSegs);
    for (let i = 0; i < arch.length - 1; i++) {
      const a = arch[i], b = arch[i + 1];
      const cu = i < halfSegs ? u0 : u1;
      mk.tri([a[0], a[1], dWall], [b[0], b[1], dWall], [cu, y1, dWall], C.stoneTrim, M.STONE, aoBase, aoBase, aoBase + 10);
      mk.quad([a[0], a[1], dIn], [b[0], b[1], dIn], [b[0], b[1], dWall], [a[0], a[1], dWall], C.stoneTrim, M.STONE, 95, 95, 155, 155);
    }
    if (withKeystone) {
      const um = (u0 + u1) * 0.5;
      mk.quad([um - 0.14, y1 - 0.12, dWall + 0.08], [um + 0.14, y1 - 0.12, dWall + 0.08], [um + 0.14, y1 + frameW + 0.10, dWall + 0.08], [um - 0.14, y1 + frameW + 0.10, dWall + 0.08], C.stoneTrim, M.STONE, 215, 215, 246, 246);
    }
  } else {
    mk.quad([u0, y1, dIn], [u1, y1, dIn], [u1, y1, dWall], [u0, y1, dWall], C.stoneTrim, M.STONE, 95, 95, 155, 155);
  }

  if (withSill) {
    const sL = u0 - frameW - 0.06, sR = u1 + frameW + 0.06, dS = dWall + 0.09;
    mk.quad([sL, y0 - 0.14, dS], [sR, y0 - 0.14, dS], [sR, y0, dS], [sL, y0, dS], C.stoneTrim, M.STONE, 165, 165, 225, 225);
    mk.quad([sL, y0, dS], [sR, y0, dS], [sR, y0, dIn], [sL, y0, dIn], C.stoneTrim, M.STONE, 228, 228, 130, 130);
  }
}

// Classical column with moulded square plinth, tapered shaft, torus rings & Ionic/Corinthian abacus capital
function addClassicalColumn(mk, u, y0, y1, d, r, hi, colMat = M.MARBLE, colRgb = C.marble, segOverride = 0) {
  const segs = segOverride || (hi ? 8 : 5);
  const h = y1 - y0;
  const bh = clamp(h * 0.10, 0.35, 0.95);
  const ch = clamp(h * 0.09, 0.35, 0.90);
  // Square plinth + classical shaft with subtle entasis + flared capital & abacus
  mk.box(u - r * 1.45, y0, d - r * 1.45, u + r * 1.45, y0 + bh, d + r * 1.45, C.stoneTrim, M.STONE, 130, 208, 'b');
  mk.cyl(u, y0 + bh, d, r, r * 0.88, h - bh - ch, segs, colRgb, colMat, 185, 232, false, false);
  mk.cyl(u, y1 - ch, d, r * 0.88, r * 1.38, ch * 0.70, segs, C.stoneTrim, M.STONE, 180, 228, false, false);
  mk.box(u - r * 1.48, y1 - ch * 0.30, d - r * 1.48, u + r * 1.48, y1, d + r * 1.48, C.stoneTrim, M.STONE, 175, 236, 'b');
}

// Classical triangular pediment in current wall-local frame (spans [u0..u1], base y0 -> apex yPeak, depth [d0..d1])
function addPediment(mk, u0, u1, y0, yPeak, d0, d1, hi = true) {
  const um = (u0 + u1) * 0.5;
  const dTymp = d1 - (hi ? 0.36 : 0.16);
  const rakeT = 0.42;
  // Horizontal cornice base shelf
  mk.box(u0 - 0.35, y0 - 0.36, d0, u1 + 0.35, y0, d1 + 0.24, C.stoneTrim, M.STONE, 195, 246, 'k');
  // Recessed triangular tympanum (front + back)
  mk.tri([u0 + 0.4, y0, dTymp], [u1 - 0.4, y0, dTymp], [um, yPeak - 0.35, dTymp], C.plaster, M.PLASTER, 195, 195, 225);
  mk.tri([u1, y0, d0], [u0, y0, d0], [um, yPeak, d0], C.stone, M.STONE, 185, 185, 215);
  // Left & right raking cornices (front fascia + top sloped coping + inner soffit)
  const corners = [
    [u0 - 0.25, y0, um, yPeak + rakeT, u0 + 0.45, y0, um, yPeak - 0.25],
    [um, yPeak + rakeT, u1 + 0.25, y0, um, yPeak - 0.25, u1 - 0.45, y0],
  ];
  // Left slope
  const [lx0, ly0, lx1, ly1, ilx0, ily0, ilx1, ily1] = corners[0];
  mk.quad([ilx0, ily0, d1 + 0.16], [ilx1, ily1, d1 + 0.16], [lx1, ly1, d1 + 0.16], [lx0, ly0, d1 + 0.16], C.stoneTrim, M.STONE, 210, 232, 248, 225);
  mk.quad([lx0, ly0, d1 + 0.16], [lx1, ly1, d1 + 0.16], [lx1, ly1, d0], [lx0, ly0, d0], C.stoneTrim, M.STONE, 235, 250, 240, 225);
  mk.quad([ilx0, ily0, dTymp], [ilx1, ily1, dTymp], [ilx1, ily1, d1 + 0.16], [ilx0, ily0, d1 + 0.16], C.stoneDark, M.STONE, 115, 130, 175, 165);
  // Right slope
  const [rx0, ry0, rx1, ry1, irx0, iry0, irx1, iry1] = corners[1];
  mk.quad([irx0, iry0, d1 + 0.16], [irx1, iry1, d1 + 0.16], [rx1, ry1, d1 + 0.16], [rx0, ry0, d1 + 0.16], C.stoneTrim, M.STONE, 232, 210, 225, 248);
  mk.quad([rx0, ry0, d1 + 0.16], [rx1, ry1, d1 + 0.16], [rx1, ry1, d0], [rx0, ry0, d0], C.stoneTrim, M.STONE, 250, 235, 225, 240);
  mk.quad([irx0, iry0, dTymp], [irx1, iry1, dTymp], [irx1, iry1, d1 + 0.16], [irx0, iry0, d1 + 0.16], C.stoneDark, M.STONE, 130, 115, 165, 175);

  // Carved acroterion / medallion ornament in tympanum on near LOD
  if (hi) {
    const rMed = clamp((yPeak - y0) * 0.24, 0.35, 0.85);
    const yMed = y0 + (yPeak - y0) * 0.40;
    mk.box(um - rMed, yMed - rMed * 0.7, dTymp, um + rMed, yMed + rMed * 0.7, dTymp + 0.18, C.stoneTrim, M.STONE, 200, 242, 'k');
    // Apex acroterion finial
    mk.box(um - 0.36, yPeak + rakeT - 0.05, d1 - 0.35, um + 0.36, yPeak + rakeT + 0.75, d1 + 0.18, C.stoneTrim, M.STONE, 215, 248, 'b');
  }
}

// Warm glowing classical wall/pedestal lantern (`m=14` at y <= 8.5m so light.js emits real street light!)
function addLantern(mk, u, y, d, wallMounted = true) {
  if (wallMounted) {
    mk.box(u - 0.05, y + 0.26, d - 0.02, u + 0.05, y + 0.34, d + 0.34, C.brass, M.BRASS, 175, 215, 'k');
    d += 0.30;
  } else {
    mk.box(u - 0.03, y + 0.28, d - 0.03, u + 0.03, y + 0.95, d + 0.03, C.brass, M.BRASS, 165, 200, '');
  }
  mk.cyl(u, y + 0.15, d, 0.20, 0.04, 0.18, 6, C.brass, M.BRASS, 195, 232, true, false);
  mk.cyl(u, y - 0.24, d, 0.03, 0.16, 0.10, 6, C.brass, M.BRASS, 180, 210, false, true);
  // Warm amber glowing globe (m=14!)
  mk.cyl(u, y - 0.14, d, 0.16, 0.18, 0.30, 6, C.lantern, M.LANTERN, 255, 255, false, false);
}

// Gilded brass finial spire atop domes & cupolas
function addBrassFinial(mk, cx, y0, cz, s = 1.0, hi = true) {
  const segs = hi ? 7 : 5;
  mk.cyl(cx, y0 - 0.15 * s, cz, 0.16 * s, 0.05 * s, 2.8 * s, segs, C.brass, M.BRASS, 225, 255, true, false);
  for (const [gy, gr] of [[0.55, 0.34], [1.30, 0.24], [1.95, 0.16]]) {
    mk.lathe(cx, cz, [
      [0.05 * s, y0 + (gy - gr) * s, 220],
      [gr * s, y0 + gy * s, 252],
      [0.05 * s, y0 + (gy + gr) * s, 255],
    ], segs, C.brass, M.BRASS);
  }
}

// ---- Roof slab (with optional courtyard holes!) + Perimeter Parapet + Courtyard Paving

function addRoofAndParapets(mk, part, ox, oy, H, parapetH, hi) {
  mk.resetFrame();
  const outerMap = part.outer.map(([x, y]) => [x - ox, y - oy]);
  const holesMap = part.holes.map((h) => h.map(([x, y]) => [x - ox, y - oy]));

  // 1. Roof slab with exact holes cut out for courtyards
  const { pts: roofPts, tris } = triangulateWithHoles(outerMap, holesMap);
  const oRoof = mk.p.length / 3;
  for (let i = 0; i < roofPts.length; i++) {
    mk.v(roofPts[i][0], H, -roofPts[i][1], 0, 1, 0, C.paving, M.PAVING, 225);
  }
  for (const [a, b, c] of tris) {
    mk.i.push(oRoof + a, oRoof + b, oRoof + c);
  }

  // 2. Outer parapet wall
  const thick = 0.56;
  const yP = H + parapetH;
  const addRingParapet = (ringMap, insetSign) => {
    const innerMap = offsetRing(ringMap, thick * insetSign);
    const n = ringMap.length;
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      const a = [ringMap[i][0], -ringMap[i][1]];
      const b = [ringMap[j][0], -ringMap[j][1]];
      const ia = [innerMap[i][0], -innerMap[i][1]];
      const ib = [innerMap[j][0], -innerMap[j][1]];
      mk.quad([a[0], H, a[1]], [b[0], H, b[1]], [b[0], yP, b[1]], [a[0], yP, a[1]], C.stoneTrim, M.STONE, 212, 212, 240, 240);
      mk.quad([ib[0], H, ib[1]], [ia[0], H, ia[1]], [ia[0], yP, ia[1]], [ib[0], yP, ib[1]], C.stone, M.STONE, 175, 175, 220, 220);
      mk.quad([a[0], yP, a[1]], [b[0], yP, b[1]], [ib[0], yP, ib[1]], [ia[0], yP, ia[1]], C.stoneTrim, M.STONE, 244, 244, 240, 240);
    }
  };
  addRingParapet(outerMap, 1);

  // 3. Courtyard interior holes: parapet rim + paved ground slab + subtle central planter curb
  for (const hMap of holesMap) {
    addRingParapet(hMap, -1);
    const hCCW = ensureCCW(hMap);
    const hTris = triangulateCCW(hCCW);
    const oC = mk.p.length / 3;
    for (let i = 0; i < hCCW.length; i++) {
      mk.v(hCCW[i][0], 0.08, -hCCW[i][1], 0, 1, 0, C.paving, M.PAVING, 185);
    }
    for (const [a, b, c] of hTris) {
      mk.i.push(oC + a, oC + b, oC + c);
    }
    if (hi) {
      const [hcx, hcy] = ringCentroid(hCCW);
      mk.cyl(hcx, 0.08, -hcy, 1.55, 1.45, 0.55, 8, C.stoneTrim, M.STONE, 160, 225, true, false);
    }
  }
}

// ---- Neo-Classical Facade Edge Builder (shared across Main Hall, Law, Arts, Science, Library)

function addClassicalEdge(mk, a, b, H, cfg, hi) {
  const L = mk.wall(a[0], a[1], b[0], b[1], 0);
  const {
    groundH = 4.2,
    stories = 2,
    bayTarget = 4.8,
    portalCenter = -1,
    portalWidth = 0,
    lanternSpacing = 0,
    archedGround = true,
    archedUpper = true,
    pilasters = true,
    skirtDepth = 1.5,
  } = cfg;

  const pL = portalCenter >= 0 ? portalCenter - portalWidth * 0.5 - 0.15 : -1e9;
  const pR = portalCenter >= 0 ? portalCenter + portalWidth * 0.5 + 0.15 : -1e9;

  // Foundation skirt extending -1.5m below minGy so zero floating ever occurs on Giza terrain
  mk.quad([0, -skirtDepth, 0], [L, -skirtDepth, 0], [L, 0.0, 0], [0, 0.0, 0], C.stoneDark, M.STONE, 95, 95, 120, 120);

  if (!hi) {
    // FAR LOD: crisp limestone massing + belt course + cornice + lightweight m=4 window quads
    mk.quad([0, 0, 0], [L, 0, 0], [L, groundH, 0], [0, groundH, 0], C.stoneDark, M.STONE, 125, 125, 190, 190);
    mk.quad([0, groundH, 0.05], [L, groundH, 0.05], [L, groundH + 0.45, 0.05], [0, groundH + 0.45, 0.05], C.stoneTrim, M.STONE, 200, 200, 225, 225);
    mk.quad([0, groundH + 0.45, 0], [L, groundH + 0.45, 0], [L, H, 0], [0, H, 0], C.stone, M.STONE, 195, 195, 232, 232);
    mk.box(-0.04, H - 0.62, -0.02, L + 0.04, H, 0.34, C.stoneTrim, M.STONE, 195, 245, 'kbt');

    if (L >= 7.5) {
      const margin = 0.95;
      const nBays = Math.max(1, Math.round((L - 1.8) / (bayTarget * 1.25)));
      const bw = (L - margin * 2) / nBays;
      const yUp0 = groundH + 0.55;
      const stH = (H - 1.0 - yUp0) / stories;
      for (let k = 0; k < nBays; k++) {
        const bu0 = margin + k * bw, bu1 = bu0 + bw, bm = (bu0 + bu1) * 0.5;
        if (bu1 > pL && bu0 < pR) continue;
        const ww = clamp(bw * 0.44, 1.15, 2.2);
        if (groundH >= 3.2) {
          mk.quad([bm - ww * 0.5, 1.25, 0.04], [bm + ww * 0.5, 1.25, 0.04], [bm + ww * 0.5, groundH - 0.55, 0.04], [bm - ww * 0.5, groundH - 0.55, 0.04], C.glass, M.GLASS, 125, 125, 155, 155);
        }
        for (let s = 0; s < stories; s++) {
          const wy0 = yUp0 + s * stH + 0.50;
          const wy1 = yUp0 + (s + 1) * stH - 0.42;
          if (wy1 - wy0 < 1.1) continue;
          mk.quad([bm - ww * 0.5, wy0, 0.04], [bm + ww * 0.5, wy0, 0.04], [bm + ww * 0.5, wy1, 0.04], [bm - ww * 0.5, wy1, 0.04], C.glass, M.GLASS, 145, 145, 178, 178);
        }
      }
    }
    return L;
  }

  // NEAR LOD: Rusticated base + moulded stringcourse + upper wall + classical dentilled cornice + windows + pilasters
  mk.box(0, 0, -0.02, L, 0.85, 0.14, C.stoneDark, M.STONE, 108, 182, 'kb');
  mk.quad([0, 0.85, 0], [L, 0.85, 0], [L, groundH, 0], [0, groundH, 0], C.stoneDark, M.STONE, 165, 165, 200, 200);
  // Classical belt stringcourse
  mk.box(-0.02, groundH - 0.08, -0.02, L + 0.02, groundH + 0.46, 0.18, C.stoneTrim, M.STONE, 190, 232, 'k');

  const yUp0 = groundH + 0.46;
  const yCorn0 = H - 0.86;
  mk.quad([0, yUp0, 0], [L, yUp0, 0], [L, yCorn0, 0], [0, yCorn0, 0], C.stone, M.STONE, 196, 196, 232, 232);
  // Two-step overhanging Classical entablature & cornice
  mk.box(-0.04, yCorn0, -0.02, L + 0.04, H - 0.42, 0.22, C.stoneTrim, M.STONE, 185, 230, 'kt');
  mk.box(-0.08, H - 0.42, -0.02, L + 0.08, H, 0.42, C.stoneTrim, M.STONE, 202, 248, 'k');

  if (L >= 5.2) {
    const margin = 0.90;
    const nBays = Math.max(1, Math.round((L - 1.8) / bayTarget));
    const bw = (L - margin * 2) / nBays;
    const upperSpan = yCorn0 - yUp0 - 0.30;
    const stH = upperSpan / stories;

    for (let s = 1; s < stories; s++) {
      const ym = yUp0 + s * stH;
      mk.box(0, ym - 0.12, -0.01, L, ym + 0.16, 0.12, C.stoneTrim, M.STONE, 195, 230, 'klr');
    }

    for (let k = 0; k < nBays; k++) {
      const bu0 = margin + k * bw, bu1 = bu0 + bw, bm = (bu0 + bu1) * 0.5;
      if (bu1 > pL && bu0 < pR) continue;

      if (pilasters && k > 0 && !(bu0 > pL && bu0 < pR)) {
        mk.box(bu0 - 0.22, yUp0, -0.01, bu0 + 0.22, yCorn0, 0.18, C.stoneTrim, M.STONE, 192, 235, 'kbt');
      }

      const ww = clamp(bw * 0.44, 1.15, 2.20);
      if (groundH >= 3.2) {
        addClassicalWindow(mk, bm - ww * 0.5, bm + ww * 0.5, 1.25, groundH - 0.52, 0.0, 0.18, {
          arched: archedGround,
          frameW: 0.14,
          withMullions: true,
          withSill: true,
          halfSegs: 2,
          aoBase: 195,
        });
      }

      for (let s = 0; s < stories; s++) {
        const wy0 = yUp0 + s * stH + 0.46;
        const wy1 = yUp0 + (s + 1) * stH - 0.36;
        if (wy1 - wy0 < 1.25) continue;
        // Authentic Beaux-Arts hierarchy: arched piano nobile (s===0), crisp rectangular attic story (s>0)
        const isArched = archedUpper && s === 0;
        addClassicalWindow(mk, bm - ww * 0.5, bm + ww * 0.5, wy0, wy1, 0.0, 0.18, {
          arched: isArched,
          frameW: 0.14,
          withMullions: true,
          withSill: true,
          withKeystone: isArched,
          halfSegs: 2,
          aoBase: 215,
        });
      }
    }
  }

  // Exterior wall-mounted warm Cairo lanterns (y = 4.0m <= 9m -> light.js)
  if (lanternSpacing > 0) {
    const count = Math.max(1, Math.floor((L - 3.6) / lanternSpacing));
    for (let k = 0; k < count; k++) {
      const lu = lerp(2.6, L - 2.6, count > 1 ? k / (count - 1) : 0.5);
      if (lu > pL - 0.6 && lu < pR + 0.6) continue;
      addLantern(mk, lu, 4.0, 0.02, true);
    }
  }

  return L;
}

// Reusable projecting Neo-Classical Columned Pedimented Portico (for Law, Arts, Science, Library)
function addFacultyPortico(mk, uCenter, H, opts, hi, plaquesOut, meta) {
  const {
    width = 13.6,
    proj = 1.65,
    nCols = 4,
    pedimentH = 2.8,
    plaqueAr = '',
    plaqueEn = '',
  } = opts;

  const u0 = uCenter - width * 0.5;
  const u1 = uCenter + width * 0.5;
  const podH = 0.72;
  const entY0 = H - 1.55;
  const entY1 = H + 0.35;

  // Ceremonial stone podium + steps (with -1.5m skirt)
  mk.box(u0 - 0.45, -1.5, -0.1, u1 + 0.45, podH, proj + 0.45, C.paving, M.PAVING, 115, 200, 'b');
  if (hi) {
    mk.box(u0 - 0.20, 0.0, proj + 0.45, u1 + 0.20, podH * 0.52, proj + 0.92, C.paving, M.PAVING, 135, 205, 'kb');
  }

  // Portico back wall with carved double wooden doors + classical fanlight
  const dBack = 0.04;
  const doorW = Math.min(4.2, width * 0.34);
  const doorH = Math.min(4.8, entY0 * 0.42);
  mk.quad([u0, podH, dBack], [u1, podH, dBack], [u1, entY0, dBack], [u0, entY0, dBack], C.vein, M.VEIN, 155, 155, 195, 195);
  mk.box(uCenter - doorW * 0.5 - 0.25, podH, dBack, uCenter + doorW * 0.5 + 0.25, doorH + 0.35, dBack + 0.18, C.stoneTrim, M.STONE, 140, 205, 'k');
  mk.quad([uCenter - doorW * 0.5, podH, dBack + 0.19], [uCenter + doorW * 0.5, podH, dBack + 0.19], [uCenter + doorW * 0.5, doorH, dBack + 0.19], [uCenter - doorW * 0.5, doorH, dBack + 0.19], C.wood, M.WOOD, 110, 110, 145, 145);
  // Arched fanlight & upper gallery window above door
  if (entY0 > doorH + 2.4) {
    mk.quad([uCenter - doorW * 0.45, doorH + 0.85, dBack + 0.12], [uCenter + doorW * 0.45, doorH + 0.85, dBack + 0.12], [uCenter + doorW * 0.45, entY0 - 0.9, dBack + 0.12], [uCenter - doorW * 0.45, entY0 - 0.9, dBack + 0.12], C.glass, M.GLASS, 130, 130, 175, 175);
  }

  // Classical columns supporting the entablature
  const colD = proj - 0.12;
  for (let k = 0; k < nCols; k++) {
    const cu = lerp(u0 + 0.95, u1 - 0.95, nCols > 1 ? k / (nCols - 1) : 0.5);
    addClassicalColumn(mk, cu, podH, entY0, colD, 0.32, hi, M.MARBLE, C.marble);
  }

  // Entablature architrave & frieze block
  mk.box(u0 - 0.18, entY0, -0.15, u1 + 0.18, entY1, proj + 0.28, C.stoneTrim, M.STONE, 195, 242, 'k');
  // Triangular classical pediment crowning the portico
  addPediment(mk, u0 - 0.15, u1 + 0.15, entY1, entY1 + pedimentH, -0.12, proj + 0.30, hi);

  // Bilingual carved stone plaque on the entablature frieze (near LOD only)
  if (hi && plaqueAr && plaquesOut) {
    const pW = Math.min(width * 0.58, 5.4);
    const pH = 1.25;
    plaquesOut.push({
      pos: mk.toLocal(uCenter, (entY0 + entY1) * 0.5, proj + 0.32),
      normal: mk.dirToLocal(0, 0, 1),
      width: pW,
      height: pH,
      ar: plaqueAr,
      en: plaqueEn,
      building: meta.name,
    });
  }

  // Flanking warm portico entrance lanterns (`m=14` at y = 4.1m <= 9m -> light.js!)
  if (hi) {
    addLantern(mk, uCenter - doorW * 0.5 - 0.65, 4.1, dBack + 0.12, true);
    addLantern(mk, uCenter + doorW * 0.5 + 0.65, 4.1, dBack + 0.12, true);
  }
}

// ---- LANDMARK 1: Cairo University Main Hall + Monumental Eastern Portico + 52m Great Dome

function buildMainHall(parts, meta, hi, plaquesOut) {
  const mk = new Mk();
  const hall = parts.mainHall;
  const port = parts.mainPortico;
  const dome = parts.mainDome;
  const ox = meta.cx, oy = meta.cy;
  const H = hall.h; // 18.0 m

  const outerSc = hall.outer.map(([x, y]) => [x - ox, -(y - oy)]);
  const n = outerSc.length;

  // Identify the recessed eastern edge behind `mainPortico` so we don't draw double exterior windows behind the portico
  const portCenterLocal = [port.cx - ox, -(port.cy - oy)];

  for (let i = 0; i < n; i++) {
    const a = outerSc[i], b = outerSc[(i + 1) % n];
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
    const mx = (a[0] + b[0]) * 0.5, mz = (a[1] + b[1]) * 0.5;
    const nx = -dz / (L || 1), nz = dx / (L || 1);
    const nyMap = -nz;

    // Edge immediately behind the eastern portico (facing East, within 6m of portico center)
    const behindPortico = nx > 0.85 && Math.hypot(mx - portCenterLocal[0], mz - portCenterLocal[1]) < 8.5;
    if (behindPortico) {
      // Draw clean marble/stone portico vestibule back wall with triple monumental doors & lanterns
      mk.wall(a[0], a[1], b[0], b[1], 0);
      mk.quad([0, -1.5, 0], [L, -1.5, 0], [L, H, 0], [0, H, 0], C.vein, M.VEIN, 135, 135, 195, 195);
      // Triple grand bronze-framed mahogany entrance doors
      const mid = L * 0.5;
      for (const du of [-4.4, 0, 4.4]) {
        const dw = du === 0 ? 3.2 : 2.3;
        const dh = du === 0 ? 5.6 : 4.8;
        mk.box(mid + du - dw * 0.5 - 0.22, 1.5, 0, mid + du + dw * 0.5 + 0.22, 1.5 + dh + 0.3, 0.20, C.stoneTrim, M.STONE, 140, 200, 'k');
        mk.quad([mid + du - dw * 0.5, 1.5, 0.22], [mid + du + dw * 0.5, 1.5, 0.22], [mid + du + dw * 0.5, 1.5 + dh, 0.22], [mid + du - dw * 0.5, 1.5 + dh, 0.22], C.wood, M.WOOD, 105, 105, 145, 145);
        // Upper tall reading-gallery arched window above each door
        if (hi) {
          addClassicalWindow(mk, mid + du - dw * 0.45, mid + du + dw * 0.45, 8.6, 14.2, 0.0, 0.22, {
            arched: true, frameW: 0.16, withKeystone: true, halfSegs: 2, aoBase: 195,
          });
        }
      }
      if (hi) {
        addLantern(mk, mid - 2.3, 4.8, 0.14, true);
        addLantern(mk, mid + 2.3, 4.8, 0.14, true);
        addLantern(mk, mid - 6.3, 4.8, 0.14, true);
        addLantern(mk, mid + 6.3, 4.8, 0.14, true);
      }
      mk.resetFrame();
      continue;
    }

    const isEastWing = nx > 0.85 && L > 18;
    const isMajorSide = L > 18 && Math.abs(nyMap) > 0.85;
    addClassicalEdge(mk, a, b, H, {
      groundH: 4.5,
      stories: 2,
      bayTarget: L > 18 ? 5.6 : 6.4,
      lanternSpacing: isEastWing ? 9.5 : isMajorSide ? 14.0 : 0,
      archedGround: true,
      archedUpper: true,
      pilasters: L >= 14,
    }, hi);
    mk.resetFrame();
  }

  // Roof slab + perimeter stone parapet (H = 18.0 m, parapet to 19.3 m)
  addRoofAndParapets(mk, hall, ox, oy, H, 1.30, hi);

  // ---- Monumental Hexastyle Pedimented Eastern Portico on exact `f17[9607]` OSM footprint!
  {
    const pSc = port.outer.map(([x, y]) => [x - ox, -(y - oy)]);
    // Find the east-facing front edge (longest edge with outward nx > 0.85)
    let frontA = pSc[0], frontB = pSc[1], depthP = 6.7;
    for (let i = 0; i < pSc.length; i++) {
      const a = pSc[i], b = pSc[(i + 1) % pSc.length];
      const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
      const nx = -dz / (L || 1);
      if (nx > 0.85 && L > 10) {
        frontA = a; frontB = b;
        // Depth is distance from front edge to opposite vertex
        const opp = pSc[(i + 2) % pSc.length];
        depthP = Math.abs((opp[0] - a[0]) * (-dz / L) + (opp[1] - a[1]) * (dx / L));
        break;
      }
    }
    const Lp = mk.wall(frontA[0], frontA[1], frontB[0], frontB[1], 0);
    // In this frame: d = 0 is the exact East outer front of the portico, d = -depthP is the Main Hall wall!
    const podH = 1.55;
    const entY0 = 15.2;
    const entY1 = 18.4;

    // Monumental stepped limestone podium & ceremonial grand stairs descending east
    mk.box(-0.35, -1.5, -depthP - 0.25, Lp + 0.35, podH, 0.15, C.paving, M.PAVING, 120, 210, 'kb');
    if (hi) {
      // 4 crisp broad ceremonial steps extending slightly onto the grand plaza approach
      for (let st = 0; st < 4; st++) {
        const sy1 = podH * (1 - (st + 1) / 4.2);
        const sd0 = 0.15 + st * 0.55;
        const sd1 = sd0 + 0.58;
        mk.box(0.4, -1.5, sd0, Lp - 0.4, Math.max(0.12, sy1), sd1, C.paving, M.PAVING, 130, 212, 'kb');
      }
      // Flanking granite/stone stair cheek balustrades with warm pedestal lanterns (`m=14`!)
      mk.box(-0.45, -1.5, 0.15, 0.45, podH + 0.42, 2.35, C.stoneTrim, M.STONE, 140, 222, 'kb');
      mk.box(Lp - 0.45, -1.5, 0.15, Lp + 0.45, podH + 0.42, 2.35, C.stoneTrim, M.STONE, 140, 222, 'kb');
      addLantern(mk, 0.0, podH + 0.85, 1.95, false);
      addLantern(mk, Lp, podH + 0.85, 1.95, false);
    }

    // 6 Colossal front Classical marble columns across the 17.7 m eastern front + 2 return columns per flank!
    const nFrontCols = hi ? 6 : 4;
    for (let k = 0; k < nFrontCols; k++) {
      const cu = lerp(0.95, Lp - 0.95, k / (nFrontCols - 1));
      addClassicalColumn(mk, cu, podH, entY0, -0.55, 0.50, hi, M.MARBLE, C.marble, hi ? 8 : 4);
    }
    if (hi) {
      // Return side columns connecting portico front to Main Hall wall
      addClassicalColumn(mk, 0.95, podH, entY0, -depthP * 0.50, 0.48, true, M.MARBLE, C.marble);
      addClassicalColumn(mk, Lp - 0.95, podH, entY0, -depthP * 0.50, 0.48, true, M.MARBLE, C.marble);
    }

    // Coffered Classical entablature & portico roof deck (`entY0 .. entY1`)
    mk.box(-0.25, entY0, -depthP - 0.35, Lp + 0.25, entY1, 0.35, C.stoneTrim, M.STONE, 185, 244, 'k');
    // Portico roof parapet behind pediment
    mk.box(-0.20, entY1, -depthP - 0.20, Lp + 0.20, entY1 + 0.75, -0.45, C.stone, M.STONE, 200, 236, 'kb');

    // Monumental Beaux-Arts Triangular Pediment (`18.4 .. 23.0 m`) facing East!
    addPediment(mk, -0.35, Lp + 0.35, entY1, entY1 + 4.4, -depthP * 0.35, 0.42, hi);

    // Bilingual carved stone plaque on the portico frieze (`جامعة القاهرة — CAIRO UNIVERSITY`)
    if (hi && plaquesOut) {
      plaquesOut.push({
        pos: mk.toLocal(Lp * 0.5, (entY0 + entY1) * 0.5, 0.40),
        normal: mk.dirToLocal(0, 0, 1),
        width: 7.4,
        height: 1.65,
        ar: 'جامعة القاهرة',
        en: 'CAIRO UNIVERSITY',
        building: meta.name,
      });
    }
    mk.resetFrame();
  }

  // ---- ICONIC 52 m CAIRO UNIVERSITY GREAT DOME (centered at real OSM dome `gb[12]`)
  {
    const dcx = dome.cx - ox;
    const dcz = -(dome.cy - oy);
    const R = 15.8; // matches 35.5m OSM drum base cleanly

    // 1. Monumental circular stepped stone pedestal base seated solidly on Main Hall roof (`17.6 .. 20.8 m`)
    const drumSegs = hi ? 24 : 10;
    mk.cyl(dcx, H - 0.4, dcz, R + 2.2, R + 1.8, 1.8, drumSegs, C.stone, M.STONE, 170, 222, true, false);
    if (hi) mk.cyl(dcx, H + 1.4, dcz, R + 1.5, R + 1.2, 1.4, drumSegs, C.stoneTrim, M.STONE, 185, 235, true, false);

    // 2. Tall Colonnaded Circular Drum (`20.8 .. 30.8 m`)
    const yDrum0 = H + (hi ? 2.8 : 1.4);
    const yDrum1 = H + 12.8; // 30.8 m
    mk.cyl(dcx, yDrum0, dcz, R, R, yDrum1 - yDrum0, drumSegs, C.drum, M.STONE, 192, 234, false, false);

    // Lower drum moulding + upper Classical drum entablature & circular balustrade ring
    if (hi) {
      mk.cyl(dcx, yDrum0, dcz, R + 0.48, R + 0.36, 0.95, drumSegs, C.stoneTrim, M.STONE, 195, 235, true, false);
      mk.cyl(dcx, yDrum1 - 1.35, dcz, R + 0.40, R + 0.65, 0.72, drumSegs, C.stoneTrim, M.STONE, 195, 240, false, true);
    }
    mk.cyl(dcx, yDrum1 - 0.63, dcz, R + 0.95, R + 1.05, 0.75, drumSegs, C.stoneTrim, M.STONE, 212, 250, true, hi);
    if (hi) mk.cyl(dcx, yDrum1 + 0.12, dcz, R + 0.42, R + 0.32, 1.10, drumSegs, C.stoneTrim, M.STONE, 205, 244, true, false);

    // Arched Clerestory Windows around the drum (16 in near, 10 lightweight quads in far)
    const nWin = hi ? 16 : 10;
    for (let k = 0; k < nWin; k++) {
      const a = ((k + 0.5) / nWin) * TAU;
      const nx = Math.cos(a), nz = Math.sin(a);
      const tx = nz, tz = -nx;
      const rW = R + 0.04;
      const wx = dcx + nx * rW, wz = dcz + nz * rW;
      const halfW = hi ? 1.55 : 1.55;
      mk.wall(wx - tx * halfW, wz - tz * halfW, wx + tx * halfW, wz + tz * halfW, 0);
      if (hi) {
        addClassicalWindow(mk, 0.25, halfW * 2 - 0.25, yDrum0 + 1.65, yDrum1 - 2.05, 0.0, 0.24, {
          arched: true, frameW: 0.18, withMullions: true, withSill: true, withKeystone: true, halfSegs: 2, aoBase: 215,
        });
      } else {
        mk.quad([0.25, yDrum0 + 1.65, 0.08], [halfW * 2 - 0.25, yDrum0 + 1.65, 0.08], [halfW * 2 - 0.25, yDrum1 - 2.05, 0.08], [0.25, yDrum1 - 2.05, 0.08], C.glass, M.GLASS, 145, 145, 185, 185);
      }
      mk.resetFrame();

      // Engaged Classical marble columns encircling the drum (near LOD!)
      if (hi) {
        const ca = (k / nWin) * TAU;
        const rCol = R + 0.62;
        const cpx = dcx + Math.cos(ca) * rCol;
        const cpz = dcz + Math.sin(ca) * rCol;
        addClassicalColumn(mk, cpx, yDrum0 + 0.88, yDrum1 - 1.32, cpz, 0.42, true, M.MARBLE, C.marble, 6);
      }
    }

    // 3. Broad Ribbed Copper-Patina Great Dome Shell (`31.8 .. 45.2 m`, iconic green-patina!)
    const yDome0 = yDrum1 + 1.00; // 31.8 m
    const domeH = 13.4;           // apex collar at 45.2 m
    const rDome = R - 0.25;       // 15.55 m
    const steps = hi ? 8 : 5;
    const segs = hi ? 28 : 12;
    const prof = [];
    for (let j = 0; j <= steps; j++) {
      const t = j / steps; // 0 bottom .. 1 oculus collar
      const ang = t * Math.PI * 0.435;
      const r = lerp(3.40, rDome, Math.cos(ang) * (1 + 0.03 * Math.sin(t * Math.PI)));
      const y = yDome0 + domeH * Math.pow(Math.sin(t * Math.PI * 0.5), 0.90);
      prof.push([r, y, lerp(195, 255, t)]);
    }
    mk.lathe(dcx, dcz, prof, segs, C.patina, M.PATINA, hi ? 0.026 : 0, hi ? 16 : 0);

    // 16 Crisp Bronze Structural Meridian Ribs hugging the copper-patina dome (near LOD!)
    if (hi) {
      const nRibs = 16;
      const rW = 0.22;
      for (let k = 0; k < nRibs; k++) {
        const a = (k / nRibs) * TAU;
        const ca = Math.cos(a), sa = Math.sin(a);
        const px = -sa * rW, pz = ca * rW;
        for (let j = 0; j < steps; j++) {
          const r0 = prof[j][0] * 1.032, y0 = prof[j][1];
          const r1 = prof[j + 1][0] * 1.032, y1 = prof[j + 1][1];
          const x0 = dcx + ca * r0, z0 = dcz + sa * r0;
          const x1 = dcx + ca * r1, z1 = dcz + sa * r1;
          mk.quad(
            [x0 - px, y0, z0 - pz], [x0 + px, y0, z0 + pz],
            [x1 + px, y1, z1 + pz], [x1 - px, y1, z1 - pz],
            C.bronze, M.BRONZE, 200, 200, 238, 238
          );
        }
      }
    }

    // 4. Crowning Circular Lantern Cupola (`45.2 .. 51.6 m`, matching OSM `gb[13]` h=51m!)
    const yLan0 = yDome0 + domeH; // 45.2 m
    const rLan = 3.55;
    const lanSegs = hi ? 12 : 6;
    mk.cyl(dcx, yLan0 - 0.35, dcz, rLan + 0.45, rLan + 0.25, 1.05, lanSegs, C.stoneTrim, M.STONE, 205, 245, true, false);
    mk.cyl(dcx, yLan0 + 0.70, dcz, rLan * 0.76, rLan * 0.76, 3.05, lanSegs, C.glass, M.GLASS, 165, 205, false, false);
    if (hi) {
      for (let k = 0; k < 8; k++) {
        const a = (k / 8) * TAU;
        addClassicalColumn(mk, dcx + Math.cos(a) * (rLan - 0.15), yLan0 + 0.70, yLan0 + 3.75, dcz + Math.sin(a) * (rLan - 0.15), 0.24, true, M.MARBLE, C.marble, 6);
      }
    }
    mk.cyl(dcx, yLan0 + 3.75, dcz, rLan + 0.38, rLan + 0.48, 0.55, lanSegs, C.stoneTrim, M.STONE, 215, 250, true, hi);
    const yCap0 = yLan0 + 4.30;
    const capProf = [];
    const capSteps = hi ? 4 : 3;
    for (let j = 0; j <= capSteps; j++) {
      const t = j / capSteps;
      const r = t >= 1 ? 0.02 : rLan * 0.94 * Math.pow(Math.cos(t * Math.PI * 0.5), 0.82);
      const y = yCap0 + 2.55 * Math.pow(Math.sin(t * Math.PI * 0.5), 0.90);
      capProf.push([r, y, lerp(205, 255, t)]);
    }
    mk.lathe(dcx, dcz, capProf, hi ? 16 : 6, C.patina, M.PATINA, hi ? 0.03 : 0, hi ? 8 : 0);
    // 5. Gilded brass finial spire (`52.0 .. 55.2 m`)
    addBrassFinial(mk, dcx, yCap0 + 2.52, dcz, 1.15, hi);
  }

  return mk;
}

// ---- LANDMARK 2: Cairo University Clock Tower (`gb[2908]` 42m + `gb[2109]` & `gb[2266]` Wings)

function buildClockTower(parts, meta, hi, clockFacesOut) {
  const mk = new Mk();
  const tower = parts.clockTower;
  const southWing = parts.clockAnnexSouth;
  const northWing = parts.clockAnnexNorth;
  const ox = meta.cx, oy = meta.cy;

  // 1. Attached South Limestone Wing (`gb[2109]`, h = 11.8 m) & North Stone Pavilion (`gb[2266]`, h = 4.2 m)
  const buildAnnex = (part, H, stories) => {
    const ptsSc = part.outer.map(([x, y]) => [x - ox, -(y - oy)]);
    for (let i = 0; i < ptsSc.length; i++) {
      const a = ptsSc[i], b = ptsSc[(i + 1) % ptsSc.length];
      addClassicalEdge(mk, a, b, H, {
        groundH: Math.min(3.8, H * 0.42),
        stories,
        bayTarget: 4.4,
        lanternSpacing: H > 8 ? 10.0 : 0,
        archedGround: true,
        archedUpper: true,
        pilasters: H > 8,
      }, hi);
      mk.resetFrame();
    }
    addRoofAndParapets(mk, part, ox, oy, H, H > 8 ? 0.95 : 0.65, hi);
  };
  buildAnnex(southWing, southWing.h, 1);
  buildAnnex(northWing, Math.max(4.2, northWing.h), 1);

  // 2. Iconic 42 m Cairo University Clock Tower on exact rotated OSM square (`gb[2908]`)
  const tSc = tower.outer.map(([x, y]) => [x - ox, -(y - oy)]);
  // Determine exact grid orientation from first edge of the 4-vert square
  const e0x = tSc[1][0] - tSc[0][0], e0z = tSc[1][1] - tSc[0][1];
  const sideL = Math.hypot(e0x, e0z) || 9.0;
  const ux = e0x / sideL, uz = e0z / sideL;
  const tcx = tower.cx - ox, tcz = -(tower.cy - oy);

  // Use oriented frame centered at tower footprint center!
  mk.frameAt(tcx, 0, tcz, ux, uz);
  const hw0 = sideL * 0.50; // ~4.55 m (matches exact 9.1m square footprint)

  // Stepped rusticated plinth base (`-1.5 .. 6.8 m`)
  mk.box(-hw0 - 0.25, -1.5, -hw0 - 0.25, hw0 + 0.25, 1.4, hw0 + 0.25, C.stoneDark, M.STONE, 100, 185, 'b');
  mk.box(-hw0, 1.4, -hw0, hw0, 6.8, hw0, C.stoneDark, M.STONE, 145, 208, 'b');
  mk.box(-hw0 - 0.28, 6.45, -hw0 - 0.28, hw0 + 0.28, 7.05, hw0 + 0.28, C.stoneTrim, M.STONE, 185, 236, '');

  // Tall limestone shaft (`7.05 .. 25.8 m`, gently stepped inward to ~8.1 m wide)
  const hw1 = hw0 * 0.89; // ~4.05 m
  mk.box(-hw1, 7.05, -hw1, hw1, 25.8, hw1, C.stone, M.STONE, 180, 232, 'b');

  // Rhythmic horizontal stone stringcourses along shaft
  for (const yBand of [13.2, 19.6]) {
    mk.box(-hw1 - 0.22, yBand - 0.22, -hw1 - 0.22, hw1 + 0.22, yBand + 0.22, hw1 + 0.22, C.stoneTrim, M.STONE, 192, 238, '');
  }

  // Corner vertical pilasters along shaft on near LOD
  if (hi) {
    const pw = 0.68;
    for (const sx of [-1, 1]) {
      for (const sz of [-1, 1]) {
        mk.box(
          sx * (hw1 - pw * 0.5) - pw * 0.5, 7.05, sz * (hw1 - pw * 0.5) - pw * 0.5,
          sx * (hw1 - pw * 0.5) + pw * 0.5, 25.8, sz * (hw1 - pw * 0.5) + pw * 0.5,
          C.stoneTrim, M.STONE, 190, 238, 'b'
        );
      }
    }
  }

  // Projecting stone balcony & cornice below clock chamber (`25.8 .. 27.2 m`)
  const hwBal = hw0 * 1.05; // ~4.78 m
  mk.box(-hw1 - 0.35, 25.3, -hw1 - 0.35, hw1 + 0.35, 25.85, hw1 + 0.35, C.stoneTrim, M.STONE, 185, 232, '');
  mk.box(-hwBal, 25.85, -hwBal, hwBal, 26.55, hwBal, C.stoneTrim, M.STONE, 200, 246, '');
  // Corner stone balustrade piers
  if (hi) {
    for (const sx of [-1, 1]) {
      for (const sz of [-1, 1]) {
        mk.box(sx * (hwBal - 0.45) - 0.38, 26.55, sz * (hwBal - 0.45) - 0.38, sx * (hwBal - 0.45) + 0.38, 27.65, sz * (hwBal - 0.45) + 0.38, C.stoneTrim, M.STONE, 210, 246, 'b');
      }
    }
  }

  // Square Clock Chamber (`26.55 .. 33.8 m`, ~7.6 m wide)
  const hwClk = hw0 * 0.84; // ~3.82 m
  mk.box(-hwClk, 26.55, -hwClk, hwClk, 33.8, hwClk, C.stone, M.STONE, 198, 238, 'b');
  mk.box(-hwClk - 0.38, 33.4, -hwClk - 0.38, hwClk + 0.38, 34.15, hwClk + 0.38, C.stoneTrim, M.STONE, 205, 248, '');

  // All 4 tower faces: arched ground doorway/window + vertical lancet shaft windows + clock dial surrounds + warm lanterns!
  const faceDirs = [
    [ux, uz],
    [-uz, ux],
    [-ux, -uz],
    [uz, -ux],
  ];
  for (let f = 0; f < 4; f++) {
    const [ftx, ftz] = faceDirs[f];
    const fnx = -ftz, fnz = ftx; // outward normal of this face

    // Ground archway & lanterns on East/West exposed faces (avoid buried south/north wing faces at ground)
    mk.frameAt(tcx + fnx * hw0, 0, tcz + fnz * hw0, ftx, ftz);
    if (hi) {
      addClassicalWindow(mk, -1.55, 1.55, 1.45, 5.55, 0.0, 0.24, {
        arched: true, frameW: 0.22, withKeystone: true, halfSegs: 2, aoBase: 195,
      });
      if (f === 0 || f === 2) {
        addLantern(mk, -2.35, 4.3, 0.04, true);
        addLantern(mk, 2.35, 4.3, 0.04, true);
      }
    } else {
      mk.quad([-1.5, 1.5, 0.04], [1.5, 1.5, 0.04], [1.5, 5.5, 0.04], [-1.5, 5.5, 0.04], C.glass, M.GLASS, 125, 125, 165, 165);
    }

    // Shaft vertical arched lancet windows (2 tiers: 8.2..12.6m and 14.4..24.4m)
    mk.frameAt(tcx + fnx * hw1, 0, tcz + fnz * hw1, ftx, ftz);
    if (hi) {
      addClassicalWindow(mk, -1.05, 1.05, 8.2, 12.4, 0.0, 0.22, { arched: true, frameW: 0.18, halfSegs: 2, aoBase: 205 });
      addClassicalWindow(mk, -1.05, 1.05, 14.4, 18.8, 0.0, 0.22, { arched: true, frameW: 0.18, halfSegs: 2, aoBase: 210 });
      addClassicalWindow(mk, -1.15, 1.15, 20.6, 24.5, 0.0, 0.22, { arched: true, frameW: 0.18, withKeystone: true, halfSegs: 2, aoBase: 215 });
    } else {
      mk.quad([-1.05, 8.4, 0.04], [1.05, 8.4, 0.04], [1.05, 24.4, 0.04], [-1.05, 24.4, 0.04], C.glass, M.GLASS, 145, 145, 180, 180);
    }

    // Clock Face Surround + Glowing Dial on all 4 faces at y = 30.2 m!
    mk.frameAt(tcx + fnx * hwClk, 0, tcz + fnz * hwClk, ftx, ftz);
    const clkY = 30.15;
    const clkR = 2.15;
    // Octagonal bronze bezel ring + recessed warm glowing dial disc (visible even at far LOD!)
    const segsC = hi ? 12 : 8;
    const oDial = mk.p.length / 3;
    mk.v(0, clkY, 0.16, 0, 0, 1, C.lantern, M.LANTERN, 255);
    for (let i = 0; i <= segsC; i++) {
      const a = (i / segsC) * TAU;
      mk.v(Math.cos(a) * (clkR - 0.16), clkY + Math.sin(a) * (clkR - 0.16), 0.16, 0, 0, 1, C.lantern, M.LANTERN, 255);
    }
    for (let i = 0; i < segsC; i++) mk.i.push(oDial, oDial + 1 + i, oDial + 2 + i);

    // Bronze circular frame ring surrounding dial
    for (let i = 0; i < segsC; i++) {
      const a0 = (i / segsC) * TAU, a1 = ((i + 1) / segsC) * TAU;
      const ri = clkR - 0.16, ro = clkR + 0.16;
      mk.quad(
        [Math.cos(a0) * ri, clkY + Math.sin(a0) * ri, 0.22],
        [Math.cos(a0) * ro, clkY + Math.sin(a0) * ro, 0.22],
        [Math.cos(a1) * ro, clkY + Math.sin(a1) * ro, 0.22],
        [Math.cos(a1) * ri, clkY + Math.sin(a1) * ri, 0.22],
        C.bronze, M.BRONZE, 195, 195, 225, 225
      );
    }

    // Record exact Clock Face CanvasTexture plane for crisp Roman numerals & clock hands!
    if (hi && clockFacesOut) {
      clockFacesOut.push({
        pos: mk.toLocal(0, clkY, 0.24),
        normal: mk.dirToLocal(0, 0, 1),
        radius: clkR - 0.10,
      });
    }
  }

  // 3. Open Arched Belfry Gallery (`34.15 .. 38.6 m`)
  mk.frameAt(tcx, 0, tcz, ux, uz);
  const hwBel = hwClk * 0.86; // ~3.28 m
  const yBel0 = 34.15, yBel1 = 38.45;
  // Inner recessed dark belfry core + 4 heavy corner stone piers + 8 classical marble columns
  mk.box(-hwBel * 0.45, yBel0, -hwBel * 0.45, hwBel * 0.45, yBel1, hwBel * 0.45, C.bronze, M.BRONZE, 110, 165, 'b');
  for (const sx of [-1, 1]) {
    for (const sz of [-1, 1]) {
      const px = sx * (hwBel - 0.55), pz = sz * (hwBel - 0.55);
      mk.box(px - 0.52, yBel0, pz - 0.52, px + 0.52, yBel1, pz + 0.52, C.stoneTrim, M.STONE, 195, 240, 'b');
    }
  }
  if (hi) {
    // Paired belfry columns on all 4 sides
    for (const s of [-1, 1]) {
      addClassicalColumn(mk, -0.95, yBel0, yBel1 - 0.3, s * (hwBel - 0.28), 0.20, true, M.MARBLE, C.marble);
      addClassicalColumn(mk, 0.95, yBel0, yBel1 - 0.3, s * (hwBel - 0.28), 0.20, true, M.MARBLE, C.marble);
      addClassicalColumn(mk, s * (hwBel - 0.28), yBel0, yBel1 - 0.3, -0.95, 0.20, true, M.MARBLE, C.marble);
      addClassicalColumn(mk, s * (hwBel - 0.28), yBel0, yBel1 - 0.3, 0.95, 0.20, true, M.MARBLE, C.marble);
    }
  }
  // Overhanging belfry cornice (`38.2 .. 39.0 m`)
  mk.box(-hwBel - 0.42, yBel1 - 0.25, -hwBel - 0.42, hwBel + 0.42, yBel1 + 0.55, hwBel + 0.42, C.stoneTrim, M.STONE, 205, 250, '');

  // 4. Crowned Copper-Patina Pavilion Cupola & Gilded Brass Finial (`39.0 .. 44.8 m`)
  mk.resetFrame();
  const yCup0 = yBel1 + 0.55; // 39.0 m
  const rCup = hwBel * 0.88;  // ~2.88 m
  mk.cyl(tcx, yCup0, tcz, rCup + 0.20, rCup + 0.12, 0.95, 8, C.stoneTrim, M.STONE, 205, 242, true, false);
  const yDom0 = yCup0 + 0.95; // 39.95 m
  const cupProf = [];
  for (let j = 0; j <= 6; j++) {
    const t = j / 6;
    const r = t >= 1 ? 0.02 : rCup * Math.pow(Math.cos(t * Math.PI * 0.5), 0.78);
    const y = yDom0 + 2.85 * Math.pow(Math.sin(t * Math.PI * 0.5), 0.90);
    cupProf.push([r, y, lerp(200, 255, t)]);
  }
  mk.lathe(tcx, tcz, cupProf, hi ? 16 : 8, C.patina, M.PATINA, hi ? 0.04 : 0, hi ? 8 : 0);
  addBrassFinial(mk, tcx, yDom0 + 2.82, tcz, 0.82, hi);

  return mk;
}

// ---- LANDMARKS 3 & 4: Faculty of Law & Faculty of Arts (Twin Courtyard Neo-Classical Palaces)

function buildCourtyardFaculty(part, meta, cfg, hi, plaquesOut) {
  const mk = new Mk();
  const ox = meta.cx, oy = meta.cy;
  const H = part.h;
  const outerSc = part.outer.map(([x, y]) => [x - ox, -(y - oy)]);

  // Find the primary plaza-facing entrance edge matching `cfg.plazaDirY` (+1 for Law facing North, -1 for Arts facing South)
  let bestIdx = -1, bestScore = -1e9;
  for (let i = 0; i < outerSc.length; i++) {
    const a = outerSc[i], b = outerSc[(i + 1) % outerSc.length];
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
    if (L < 12) continue;
    const nx = -dz / L, nyMap = -(dx / L);
    const align = nyMap * cfg.plazaDirY;
    if (align > 0.85) {
      // Prefer central long edge near cx
      const mx = (a[0] + b[0]) * 0.5;
      const score = L - Math.abs(mx) * 0.8;
      if (score > bestScore) { bestScore = score; bestIdx = i; }
    }
  }

  for (let i = 0; i < outerSc.length; i++) {
    const a = outerSc[i], b = outerSc[(i + 1) % outerSc.length];
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
    const isPortalEdge = i === bestIdx;
    const portalW = isPortalEdge ? Math.min(13.6, L * 0.78) : 0;

    addClassicalEdge(mk, a, b, H, {
      groundH: 4.1,
      stories: 2,
      bayTarget: 5.4,
      portalCenter: isPortalEdge ? L * 0.5 : -1,
      portalWidth: portalW,
      lanternSpacing: L > 20 ? 13.0 : 0,
      archedGround: true,
      archedUpper: true,
      pilasters: L >= 14,
    }, hi);

    if (isPortalEdge) {
      mk.wall(a[0], a[1], b[0], b[1], 0);
      addFacultyPortico(mk, L * 0.5, H, {
        width: portalW,
        proj: 1.65,
        nCols: 4,
        pedimentH: 2.7,
        plaqueAr: cfg.plaqueAr,
        plaqueEn: cfg.plaqueEn,
      }, hi, plaquesOut, meta);
    }
    mk.resetFrame();
  }

  // Interior Courtyard Facades (each hole is CW -> wall outward normal faces INTO the courtyard!)
  for (const hole of part.holes) {
    const hSc = hole.map(([x, y]) => [x - ox, -(y - oy)]);
    for (let i = 0; i < hSc.length; i++) {
      const a = hSc[i], b = hSc[(i + 1) % hSc.length];
      addClassicalEdge(mk, a, b, H, {
        groundH: 4.0,
        stories: 2,
        bayTarget: 5.2,
        lanternSpacing: 0,
        archedGround: false,
        archedUpper: false,
        pilasters: false,
        skirtDepth: 0.4,
      }, hi);
      mk.resetFrame();
    }
  }

  // Roof slab with twin open courtyards + parapets + courtyard paving
  addRoofAndParapets(mk, part, ox, oy, H, 1.05, hi);
  return mk;
}

// ---- LANDMARK 5: Faculty of Science (Twin Neo-Classical Wings `gb[89]` & `gb[115]` + Stone Bridge `gb[2773]`)

function buildScience(parts, meta, hi, plaquesOut) {
  const mk = new Mk();
  const ox = meta.cx, oy = meta.cy;

  // Helper to build one Science wing
  const buildWing = (part, isSouth) => {
    const H = part.h;
    const outerSc = part.outer.map(([x, y]) => [x - ox, -(y - oy)]);
    let portalIdx = -1;
    if (isSouth) {
      // Grand East facade of South wing facing Main Hall (nx > 0.85, L > 20)
      let bestL = 0;
      for (let i = 0; i < outerSc.length; i++) {
        const a = outerSc[i], b = outerSc[(i + 1) % outerSc.length];
        const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
        const nx = -dz / (L || 1);
        if (nx > 0.85 && L > bestL) { bestL = L; portalIdx = i; }
      }
    }
    for (let i = 0; i < outerSc.length; i++) {
      const a = outerSc[i], b = outerSc[(i + 1) % outerSc.length];
      const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
      const isPortal = i === portalIdx;
      const portalW = isPortal ? 12.6 : 0;

      addClassicalEdge(mk, a, b, H, {
        groundH: 4.2,
        stories: 2,
        bayTarget: isSouth ? 7.8 : 8.6,
        portalCenter: isPortal ? L * 0.5 : -1,
        portalWidth: portalW,
        lanternSpacing: isPortal ? 9.5 : L > 30 ? 18.0 : 0,
        archedGround: isSouth,
        archedUpper: isSouth,
        pilasters: L >= 18,
      }, hi);

      if (isPortal) {
        mk.wall(a[0], a[1], b[0], b[1], 0);
        addFacultyPortico(mk, L * 0.5, H, {
          width: portalW,
          proj: 1.55,
          nCols: 4,
          pedimentH: 2.6,
          plaqueAr: 'كلية العلوم',
          plaqueEn: 'FACULTY OF SCIENCE',
        }, hi, plaquesOut, meta);
      }
      mk.resetFrame();
    }
    addRoofAndParapets(mk, part, ox, oy, H, 1.0, hi);
  };

  buildWing(parts.scienceSouth, true);
  buildWing(parts.scienceNorth, false);

  // Connecting stone arcade walkway between Science South & North wings (`gb[2773]`)
  if (parts.scienceBridge) {
    const br = parts.scienceBridge;
    const bH = Math.max(4.4, br.h);
    const bSc = br.outer.map(([x, y]) => [x - ox, -(y - oy)]);
    for (let i = 0; i < bSc.length; i++) {
      const a = bSc[i], b = bSc[(i + 1) % bSc.length];
      addClassicalEdge(mk, a, b, bH, {
        groundH: bH - 0.6,
        stories: 1,
        bayTarget: 4.4,
        archedGround: true,
        archedUpper: false,
        pilasters: false,
      }, false);
      mk.resetFrame();
    }
    addRoofAndParapets(mk, br, ox, oy, bH, 0.55, false);
  }

  return mk;
}

// ---- LANDMARK 6: Central Library (`gb[59]`, H-plan Neo-Classical Library + Rooftop Skylight Clerestory)

function buildLibrary(part, meta, hi, plaquesOut) {
  const mk = new Mk();
  const ox = meta.cx, oy = meta.cy;
  const H = part.h; // 15.0 m
  const outerSc = part.outer.map(([x, y]) => [x - ox, -(y - oy)]);

  // Identify North central entry facade facing Main Hall (`nyMap > 0.85, L > 18`)
  let portalIdx = -1, bestL = 0;
  for (let i = 0; i < outerSc.length; i++) {
    const a = outerSc[i], b = outerSc[(i + 1) % outerSc.length];
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
    const nyMap = -(dx / (L || 1));
    if (nyMap > 0.85 && L > bestL) { bestL = L; portalIdx = i; }
  }

  for (let i = 0; i < outerSc.length; i++) {
    const a = outerSc[i], b = outerSc[(i + 1) % outerSc.length];
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
    const isPortal = i === portalIdx;
    const portalW = isPortal ? 13.0 : 0;

    addClassicalEdge(mk, a, b, H, {
      groundH: 4.3,
      stories: 2,
      bayTarget: 5.5,
      portalCenter: isPortal ? L * 0.5 : -1,
      portalWidth: portalW,
      lanternSpacing: L > 25 ? 12.5 : 0,
      archedGround: true,
      archedUpper: true,
      pilasters: L >= 14,
    }, hi);

    if (isPortal) {
      mk.wall(a[0], a[1], b[0], b[1], 0);
      addFacultyPortico(mk, L * 0.5, H, {
        width: portalW,
        proj: 1.50,
        nCols: 4,
        pedimentH: 2.5,
        plaqueAr: 'المكتبة المركزية',
        plaqueEn: 'CENTRAL LIBRARY',
      }, hi, plaquesOut, meta);
    }
    mk.resetFrame();
  }

  addRoofAndParapets(mk, part, ox, oy, H, 1.15, hi);

  // Rooftop Reading-Room Skylight Clerestory Monitor aligned to campus grid strictly inside H-plan crossbar
  {
    const dirE = [0.987, -0.158]; // scene (+x, -y_map) east axis of Cairo Univ grid
    mk.frameAt(0, H, 0, dirE[0], dirE[1]);
    const mw = 9.5, md = 5.4, mh = 2.8;
    // Stone base curb & corner piers
    mk.box(-mw, 0, -md, mw, 0.75, md, C.stoneTrim, M.STONE, 195, 236, 'b');
    // Glazed clerestory band (glows softly from reading hall at night!)
    mk.box(-mw + 0.2, 0.75, -md + 0.2, mw - 0.2, mh - 0.35, md - 0.2, C.glass, M.GLASS, 155, 195, 'tb');
    // Overhanging skylight cornice & pitched copper-patina/bronze monitor cap
    mk.box(-mw - 0.35, mh - 0.35, -md - 0.35, mw + 0.35, mh, md + 0.35, C.stoneTrim, M.STONE, 205, 245, '');
    // Pitched skylight roof ridge
    const ridgeY = mh + 1.55;
    mk.quad([-mw, mh, md], [mw, mh, md], [mw - 1.4, ridgeY, 0], [-mw + 1.4, ridgeY, 0], C.patina, M.PATINA, 210, 210, 248, 248);
    mk.quad([mw, mh, -md], [-mw, mh, -md], [-mw + 1.4, ridgeY, 0], [mw - 1.4, ridgeY, 0], C.patina, M.PATINA, 210, 210, 248, 248);
    mk.tri([mw, mh, md], [mw, mh, -md], [mw - 1.4, ridgeY, 0], C.bronze, M.BRONZE, 205, 205, 242);
    mk.tri([-mw, mh, -md], [-mw, mh, md], [-mw + 1.4, ridgeY, 0], C.bronze, M.BRONZE, 205, 205, 242);
    if (hi) {
      // Rhythmic limestone piers dividing clerestory bays
      for (const px of [-mw, -mw * 0.5, 0, mw * 0.5, mw]) {
        for (const pz of [-md, md]) {
          mk.box(px - 0.28, 0.75, pz - 0.28, px + 0.28, mh - 0.35, pz + 0.28, C.stoneTrim, M.STONE, 195, 238, 'tb');
        }
      }
    }
    mk.resetFrame();
  }

  return mk;
}

// ---- LANDMARK 7: Faculty of Economics & Political Science (`gb[128]`, Mid-Century Modern Cairo Academic Facade)

function buildEconomics(part, meta, hi, plaquesOut) {
  const mk = new Mk();
  const ox = meta.cx, oy = meta.cy;
  const H = part.h; // 18.1 m
  const outerSc = part.outer.map(([x, y]) => [x - ox, -(y - oy)]);

  // Identify main 90.9 m South facade facing the campus (`nyMap < -0.85, L > 70`)
  let frontIdx = -1, bestL = 0;
  for (let i = 0; i < outerSc.length; i++) {
    const a = outerSc[i], b = outerSc[(i + 1) % outerSc.length];
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz);
    const nyMap = -(dx / (L || 1));
    if (nyMap < -0.85 && L > bestL) { bestL = L; frontIdx = i; }
  }

  const loggiaH = 4.6;
  const stories = 4;

  for (let i = 0; i < outerSc.length; i++) {
    const a = outerSc[i], b = outerSc[(i + 1) % outerSc.length];
    const L = mk.wall(a[0], a[1], b[0], b[1], 0);
    const isFront = i === frontIdx;

    // Ground skirt (-1.5m .. 0)
    mk.quad([0, -1.5, 0], [L, -1.5, 0], [L, 0.0, 0], [0, 0.0, 0], C.stoneDark, M.STONE, 95, 95, 120, 120);

    if (!hi) {
      // FAR LOD: crisp mid-century horizontal ribbon bands + glass strips + roof slab overhang
      mk.quad([0, 0, 0], [L, 0, 0], [L, loggiaH, 0], [0, loggiaH, 0], C.stoneDark, M.STONE, 120, 120, 180, 180);
      mk.quad([0, loggiaH, 0], [L, loggiaH, 0], [L, H, 0], [0, H, 0], C.plaster, M.PLASTER, 195, 195, 235, 235);
      mk.box(-0.04, H - 0.55, -0.02, L + 0.04, H, 0.42, C.stoneTrim, M.STONE, 200, 248, 'k');
      if (L >= 8.0) {
        const stH = (H - 0.65 - loggiaH) / stories;
        for (let s = 0; s < stories; s++) {
          const wy0 = loggiaH + s * stH + 0.95;
          const wy1 = loggiaH + (s + 1) * stH - 0.25;
          mk.quad([1.2, wy0, 0.04], [L - 1.2, wy0, 0.04], [L - 1.2, wy1, 0.04], [1.2, wy1, 0.04], C.glass, M.GLASS, 145, 145, 180, 180);
        }
      }
      mk.resetFrame();
      continue;
    }

    // NEAR LOD:
    if (isFront) {
      // Deep recessed ground-floor colonnaded loggia (`d = -2.2m` inward -> zero street overlap!)
      const colD = -2.2;
      mk.quad([0, 0, colD], [L, 0, colD], [L, loggiaH, colD], [0, loggiaH, colD], C.glass, M.GLASS, 105, 105, 140, 140);
      mk.quad([0, 0.06, 0.08], [L, 0.06, 0.08], [L, 0.06, colD], [0, 0.06, colD], C.paving, M.PAVING, 160, 160, 105, 105);
      mk.quad([0, loggiaH - 0.14, colD], [L, loggiaH - 0.14, colD], [L, loggiaH - 0.14, 0], [0, loggiaH - 0.14, 0], C.plaster, M.PLASTER, 95, 95, 130, 130);
      mk.box(0, 0, colD, 1.4, loggiaH, 0.06, C.stone, M.STONE, 125, 195, 'b');
      mk.box(L - 1.4, 0, colD, L, loggiaH, 0.06, C.stone, M.STONE, 125, 195, 'b');

      // Crisp rectangular mid-century marble/travertine pilotis piers along loggia
      const nBays = Math.max(4, Math.round((L - 2.8) / 5.4));
      const bw = (L - 2.8) / nBays;
      for (let k = 0; k <= nBays; k++) {
        const pu = 1.4 + k * bw;
        if (k > 0 && k < nBays) {
          mk.box(pu - 0.28, 0.06, -0.52, pu + 0.28, loggiaH - 0.10, 0.04, C.marble, M.MARBLE, 155, 220, 'b');
        }
        if (k < nBays && k % 2 === 0) {
          addLantern(mk, pu + bw * 0.5, 3.75, -1.0, false);
        }
      }

      // Cantilevered mid-century entrance canopy at center of South facade + bilingual plaque!
      const mid = L * 0.5;
      mk.box(mid - 7.5, loggiaH - 0.35, -0.1, mid + 7.5, loggiaH + 0.22, 2.15, C.stoneTrim, M.STONE, 185, 244, 'k');
      // Subtle vertical stone fascia panel above canopy for crisp plaque backing
      mk.box(mid - 5.2, loggiaH + 0.22, -0.02, mid + 5.2, loggiaH + 1.85, 0.24, C.stoneTrim, M.STONE, 200, 240, 'k');
      if (plaquesOut) {
        plaquesOut.push({
          pos: mk.toLocal(mid, loggiaH + 1.04, 0.28),
          normal: mk.dirToLocal(0, 0, 1),
          width: 6.4,
          height: 1.35,
          ar: 'كلية الاقتصاد والعلوم السياسية',
          en: 'ECONOMICS & POLITICAL SCIENCE',
          building: meta.name,
        });
      }
      addLantern(mk, mid - 5.8, 3.9, 0.06, true);
      addLantern(mk, mid + 5.8, 3.9, 0.06, true);
    } else {
      // Side/rear solid ground wall with clean modern glazing
      mk.quad([0, 0, 0], [L, 0, 0], [L, loggiaH, 0], [0, loggiaH, 0], C.stoneDark, M.STONE, 145, 145, 195, 195);
      if (L >= 10) {
        mk.quad([1.2, 1.3, 0.04], [L - 1.2, 1.3, 0.04], [L - 1.2, loggiaH - 0.65, 0.04], [1.2, loggiaH - 0.65, 0.04], C.glass, M.GLASS, 130, 130, 165, 165);
      }
    }

    // Upper 4 stories: continuous horizontal ribbon slabs + recessed glazed strips + vertical brise-soleil fins!
    const stH = (H - 0.65 - loggiaH) / stories;
    mk.quad([0, loggiaH, 0], [L, loggiaH, 0], [L, H, 0], [0, H, 0], C.plaster, M.PLASTER, 195, 195, 232, 232);
    for (let s = 0; s < stories; s++) {
      const ySlab0 = loggiaH + s * stH;
      const ySlab1 = ySlab0 + 0.92;
      const yWin1 = loggiaH + (s + 1) * stH;
      // Projecting horizontal concrete/limestone spandrel ribbon
      mk.box(-0.02, ySlab0, -0.02, L + 0.02, ySlab1, 0.24, C.stoneTrim, M.STONE, 192, 238, 'k');
      if (L >= 9.0) {
        // Continuous horizontal academic ribbon window
        mk.quad([1.0, ySlab1, 0.04], [L - 1.0, ySlab1, 0.04], [L - 1.0, yWin1, 0.04], [1.0, yWin1, 0.04], C.glass, M.GLASS, 145, 145, 182, 182);
        // Vertical brise-soleil sun-breaker fins on long facades (clean, rhythmic, low-poly!)
        if (L >= 14.0) {
          const finStep = isFront ? 3.2 : 4.2;
          const nFins = Math.max(2, Math.floor((L - 2.4) / finStep));
          for (let f = 0; f <= nFins; f++) {
            const fu = lerp(1.2, L - 1.2, f / nFins);
            mk.box(fu - 0.07, ySlab1, 0.02, fu + 0.07, yWin1, 0.44, C.stoneTrim, M.STONE, 188, 234, 'k');
          }
        }
      }
    }

    // Crisp cantilevered mid-century roof slab overhang
    mk.box(-0.08, H - 0.62, -0.02, L + 0.08, H, 0.68, C.stoneTrim, M.STONE, 200, 250, 'k');
    mk.resetFrame();
  }

  addRoofAndParapets(mk, part, ox, oy, H, 0.85, hi);

  // Recessed rooftop seminar/mechanical penthouse strictly inside roof
  if (hi) {
    mk.frameAt(0, H, 0, 0.987, -0.158);
    mk.box(-14, 0, -4.2, 14, 2.5, 4.2, C.plaster, M.PLASTER, 185, 232, 'b');
    mk.box(-14.4, 2.4, -4.6, 14.4, 2.85, 4.6, C.stoneTrim, M.STONE, 210, 248, '');
    mk.resetFrame();
  }

  return mk;
}

// ---- Pure headless geometry builder (exported for Node unit tests and browser init)

export function buildCairoUnivGeos(overrides, T, gyFn = null) {
  const parts = {
    mainHall: getPartData(overrides, 'mainHall'),
    mainPortico: getPartData(overrides, 'mainPortico'),
    mainDome: getPartData(overrides, 'mainDome'),
    mainCupola: getPartData(overrides, 'mainCupola'),
    clockTower: getPartData(overrides, 'clockTower'),
    clockAnnexSouth: getPartData(overrides, 'clockAnnexSouth'),
    clockAnnexNorth: getPartData(overrides, 'clockAnnexNorth'),
    law: getPartData(overrides, 'law'),
    arts: getPartData(overrides, 'arts'),
    scienceSouth: getPartData(overrides, 'scienceSouth'),
    scienceNorth: getPartData(overrides, 'scienceNorth'),
    scienceBridge: getPartData(overrides, 'scienceBridge'),
    library: getPartData(overrides, 'library'),
    economics: getPartData(overrides, 'economics'),
  };

  const metas = {
    mainHall: makeLandmarkMeta('mainHall', [parts.mainHall, parts.mainPortico], gyFn),
    clockTower: makeLandmarkMeta('clockTower', [parts.clockTower, parts.clockAnnexSouth, parts.clockAnnexNorth], gyFn),
    law: makeLandmarkMeta('law', [parts.law], gyFn),
    arts: makeLandmarkMeta('arts', [parts.arts], gyFn),
    science: makeLandmarkMeta('science', [parts.scienceSouth, parts.scienceNorth], gyFn),
    library: makeLandmarkMeta('library', [parts.library], gyFn),
    economics: makeLandmarkMeta('economics', [parts.economics], gyFn),
  };

  const mainPlaques = [];
  const clockFaces = [];
  const lawPlaques = [];
  const artsPlaques = [];
  const sciPlaques = [];
  const libPlaques = [];
  const econPlaques = [];

  return {
    mainHall: {
      meta: metas.mainHall,
      far: buildMainHall(parts, metas.mainHall, false, null).geo(T),
      near: buildMainHall(parts, metas.mainHall, true, mainPlaques).geo(T),
      plaques: mainPlaques,
      clockFaces: [],
    },
    clockTower: {
      meta: metas.clockTower,
      far: buildClockTower(parts, metas.clockTower, false, null).geo(T),
      near: buildClockTower(parts, metas.clockTower, true, clockFaces).geo(T),
      plaques: [],
      clockFaces,
    },
    law: {
      meta: metas.law,
      far: buildCourtyardFaculty(parts.law, metas.law, { plazaDirY: 1, plaqueAr: 'كلية الحقوق', plaqueEn: 'FACULTY OF LAW' }, false, null).geo(T),
      near: buildCourtyardFaculty(parts.law, metas.law, { plazaDirY: 1, plaqueAr: 'كلية الحقوق', plaqueEn: 'FACULTY OF LAW' }, true, lawPlaques).geo(T),
      plaques: lawPlaques,
      clockFaces: [],
    },
    arts: {
      meta: metas.arts,
      far: buildCourtyardFaculty(parts.arts, metas.arts, { plazaDirY: -1, plaqueAr: 'كلية الآداب', plaqueEn: 'FACULTY OF ARTS' }, false, null).geo(T),
      near: buildCourtyardFaculty(parts.arts, metas.arts, { plazaDirY: -1, plaqueAr: 'كلية الآداب', plaqueEn: 'FACULTY OF ARTS' }, true, artsPlaques).geo(T),
      plaques: artsPlaques,
      clockFaces: [],
    },
    science: {
      meta: metas.science,
      far: buildScience(parts, metas.science, false, null).geo(T),
      near: buildScience(parts, metas.science, true, sciPlaques).geo(T),
      plaques: sciPlaques,
      clockFaces: [],
    },
    library: {
      meta: metas.library,
      far: buildLibrary(parts.library, metas.library, false, null).geo(T),
      near: buildLibrary(parts.library, metas.library, true, libPlaques).geo(T),
      plaques: libPlaques,
      clockFaces: [],
    },
    economics: {
      meta: metas.economics,
      far: buildEconomics(parts.economics, metas.economics, false, null).geo(T),
      near: buildEconomics(parts.economics, metas.economics, true, econPlaques).geo(T),
      plaques: econPlaques,
      clockFaces: [],
    },
  };
}

// ---- Bilingual Carved Limestone Plaques & Glowing Clock Dial (browser CanvasTextures)

function createPlaqueMesh(T, desc, origin, ud) {
  if (typeof document === 'undefined') return null;
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 160;
  const g = canvas.getContext('2d');
  if (!g) return null;

  g.fillStyle = '#d2c5ac';
  g.fillRect(0, 0, 512, 160);
  g.strokeStyle = '#6f5f47';
  g.lineWidth = 10;
  g.strokeRect(8, 8, 496, 144);
  g.strokeStyle = '#b48d48';
  g.lineWidth = 3;
  g.strokeRect(20, 20, 472, 120);

  // Subtle verdigris corner rosettes tying plaques to the Great Dome patina
  g.fillStyle = '#256c5c';
  for (const [cx, cy] of [[34, 34], [478, 34], [34, 126], [478, 126]]) {
    g.beginPath();
    g.arc(cx, cy, 5.5, 0, TAU);
    g.fill();
  }

  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillStyle = '#231b12';
  g.font = '700 50px "Reem Kufi","Amiri","Noto Naskh Arabic",Georgia,serif';
  g.fillText(desc.ar, 256, 62, 430);
  g.fillStyle = '#3b2f20';
  g.font = '600 24px Georgia,"Times New Roman",serif';
  g.fillText(desc.en, 256, 114, 430);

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
  mesh.userData.name = ud.name;
  mesh.userData.info = ud.info;
  return { mesh, mat, tex, geo, localPos: desc.pos };
}

function createClockMaterial(T) {
  if (typeof document === 'undefined') return null;
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 256;
  const g = canvas.getContext('2d');
  if (!g) return null;

  // Warm illuminated ivory dial face
  const grad = g.createRadialGradient(128, 128, 16, 128, 128, 122);
  grad.addColorStop(0, '#fffaf0');
  grad.addColorStop(0.82, '#f2e6cf');
  grad.addColorStop(1, '#cbb997');
  g.fillStyle = grad;
  g.beginPath();
  g.arc(128, 128, 124, 0, TAU);
  g.fill();

  // Outer bronze bezel & minute chapter ring
  g.strokeStyle = '#332b22';
  g.lineWidth = 7;
  g.beginPath(); g.arc(128, 128, 120, 0, TAU); g.stroke();
  g.lineWidth = 2;
  g.beginPath(); g.arc(128, 128, 108, 0, TAU); g.stroke();
  g.beginPath(); g.arc(128, 128, 72, 0, TAU); g.stroke();

  // 60 minute ticks + 12 bold hour ticks & Roman numerals
  const romans = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'];
  g.fillStyle = '#1f1912';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.font = '700 20px Georgia,"Times New Roman",serif';
  for (let i = 0; i < 60; i++) {
    const a = (i / 60) * TAU - Math.PI * 0.5;
    const ca = Math.cos(a), sa = Math.sin(a);
    const r0 = i % 5 === 0 ? 105 : 112;
    g.lineWidth = i % 5 === 0 ? 3.5 : 1.5;
    g.beginPath();
    g.moveTo(128 + ca * r0, 128 + sa * r0);
    g.lineTo(128 + ca * 117, 128 + sa * 117);
    g.stroke();
  }
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * TAU - Math.PI * 0.5;
    g.fillText(romans[i], 128 + Math.cos(a) * 90, 128 + Math.sin(a) * 90);
  }

  // Ornate dark bronze hour & minute hands (classic 10:10 silhouette)
  const drawHand = (angle, len, width) => {
    g.save();
    g.translate(128, 128);
    g.rotate(angle);
    g.fillStyle = '#1a1510';
    g.beginPath();
    g.moveTo(-width * 0.6, 16);
    g.lineTo(width * 0.6, 16);
    g.lineTo(width * 0.22, -len);
    g.lineTo(-width * 0.22, -len);
    g.closePath();
    g.fill();
    g.restore();
  };
  drawHand(-Math.PI * 0.30, 60, 8.5);
  drawHand(Math.PI * 0.33, 86, 6.0);
  g.fillStyle = '#b48b3c';
  g.beginPath(); g.arc(128, 128, 8, 0, TAU); g.fill();

  const tex = new T.CanvasTexture(canvas);
  tex.colorSpace = T.SRGBColorSpace;
  tex.anisotropy = 4;

  const mat = new T.MeshStandardMaterial({
    map: tex,
    emissiveMap: tex,
    emissive: new T.Color(0xffdfa6),
    emissiveIntensity: 0.14,
    roughness: 0.52,
    metalness: 0.05,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2,
  });
  return { mat, tex };
}

// ---- Main browser initialization

export async function initCairoUniv(w, getMarks, overrides = null) {
  const { T, S, U, cam, phone, mons, gy, dirty } = w;
  while (!getMarks || !getMarks()) {
    await new Promise((r) => setTimeout(r, 120));
  }
  const { mat } = getMarks();
  const built = buildCairoUnivGeos(overrides, T, gy);

  const items = [];
  const plaqueRecords = [];
  const clockMeshes = [];
  const meshes = [];
  let clockShared = null;
  let clockGeo = null;

  const keys = ['mainHall', 'clockTower', 'law', 'arts', 'science', 'library', 'economics'];

  for (const key of keys) {
    const entry = built[key];
    const m = entry.meta;
    const g0 = m.minGy;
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
        plaques.push(rec);
        plaqueRecords.push(rec);
        meshes.push(rec.mesh);
      }
    }

    const clocks = [];
    if (entry.clockFaces.length) {
      clockShared = clockShared || createClockMaterial(T);
      if (clockShared) {
        clockGeo = clockGeo || new T.CircleGeometry(entry.clockFaces[0].radius, 24);
        for (const cf of entry.clockFaces) {
          const cm = new T.Mesh(clockGeo, clockShared.mat);
          cm.position.set(origin[0] + cf.pos[0], origin[1] + cf.pos[1], origin[2] + cf.pos[2]);
          cm.rotation.y = Math.atan2(cf.normal[0], cf.normal[2]);
          cm.castShadow = false;
          cm.receiveShadow = true;
          cm.renderOrder = 22;
          cm.visible = false;
          cm.matrixAutoUpdate = false;
          cm.updateMatrix();
          cm.userData.name = ud.name;
          cm.userData.info = ud.info;
          S.add(cm);
          clocks.push({ mesh: cm, localPos: cf.pos });
          clockMeshes.push(cm);
          meshes.push(cm);
        }
      }
    }

    items.push({
      x: origin[0],
      y: origin[1],
      z: origin[2],
      r: m.r,
      pts: m.pts,
      far: farMesh,
      near: nearMesh,
      plaques,
      clocks,
      isNear: false,
    });
  }

  // Re-sample ground height once Giza terrain finishes loading (triggered by filterCairoUniv!)
  const syncGround = () => {
    if (typeof gy !== 'function') return;
    let moved = false;
    for (let i = 0; i < items.length; i++) {
      const it = items[i];
      let minG = Infinity;
      for (let k = 0; k < it.pts.length; k++) {
        const g = gy(it.pts[k][0], it.pts[k][1]);
        if (g < minG) minG = g;
      }
      if (!Number.isFinite(minG)) continue;
      if (Math.abs(minG - it.y) > 0.01) {
        it.y = minG;
        it.far.position.y = minG;
        it.far.updateMatrix();
        it.near.position.y = minG;
        it.near.updateMatrix();
        for (let k = 0; k < it.plaques.length; k++) {
          it.plaques[k].mesh.position.y = minG + it.plaques[k].localPos[1];
          it.plaques[k].mesh.updateMatrix();
        }
        for (let k = 0; k < it.clocks.length; k++) {
          it.clocks[k].mesh.position.y = minG + it.clocks[k].localPos[1];
          it.clocks[k].mesh.updateMatrix();
        }
        moved = true;
      }
    }
    if (moved && typeof dirty === 'function') dirty();
  };
  listeners.push(syncGround);

  // Strict 2-tier LOD switching with 30 m hysteresis & zero per-frame allocations
  const NR = phone ? 420 : 720;
  const HYS = 30;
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
        if (it.plaques[k].mesh.visible !== showPlaque) {
          it.plaques[k].mesh.visible = showPlaque;
          changed = true;
        }
      }
      for (let k = 0; k < it.clocks.length; k++) {
        if (it.clocks[k].mesh.visible !== it.isNear) {
          it.clocks[k].mesh.visible = it.isNear;
          changed = true;
        }
      }
    }
    const nt = U?.uNight?.value || 0;
    if (Math.abs(nt - lastNight) > 0.005) {
      lastNight = nt;
      const em = 0.04 + nt * 0.48;
      for (let i = 0; i < plaqueRecords.length; i++) {
        plaqueRecords[i].mat.emissiveIntensity = em;
      }
      if (clockShared) {
        clockShared.mat.emissiveIntensity = 0.14 + nt * 1.45;
      }
    }
    if (changed && typeof dirty === 'function') dirty();
  };

  const dispose = () => {
    const li = listeners.indexOf(syncGround);
    if (li >= 0) listeners.splice(li, 1);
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
    for (const cm of clockMeshes) S.remove(cm);
    if (clockGeo) clockGeo.dispose();
    if (clockShared) {
      clockShared.mat.dispose();
      clockShared.tex.dispose();
    }
  };

  frame();
  if (typeof dirty === 'function') dirty();
  return { frame, meshes, items, syncGround, dispose };
}
