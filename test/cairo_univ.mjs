// Headless footprint-capture, geometry, budget, LOD and disposal tests for Cairo University (Giza campus).
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as T from 'three';
import { filterCairoUniv, buildCairoUnivGeos, initCairoUniv, LANDMARK_INFO } from '../site/cairo_univ.js';

const read = (f) => JSON.parse(readFileSync(new URL('../site/' + f, import.meta.url), 'utf8'));
const VALID_MATS = new Set([0, 1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 14, 18, 31]);
const NAMES = {
  mainHall: 'Cairo University Main Hall', clockTower: 'Cairo University Clock Tower', law: 'Faculty of Law',
  arts: 'Faculty of Arts', science: 'Faculty of Science', library: 'Central Library',
  economics: 'Faculty of Economics & Political Science',
};
// far <= 1,800 tris per building; near <= 14,000 (Main Hall) / 8,000 (others); campus near total < 55,000
const FAR_MAX = 1800, NEAR_MAX = { mainHall: 14000 }, NEAR_DEFAULT = 8000, NEAR_TOTAL = 55000;

// ---- 1. filterCairoUniv on the real streamed data (giza_buildings.json plain; fill_b17.json packed as giza.js reads it)
assert.equal(filterCairoUniv(null), 0, 'null list is ignored');
assert.equal(filterCairoUniv([]), 0, 'empty list is ignored');
const giza = read('giza_buildings.json');
const before = giza.map((b) => b[5]);
const gm = filterCairoUniv(giza);
const gizaHit = giza.reduce((n, b, i) => n + (b[5] === 9 && before[i] !== 9 ? 1 : 0), 0);
assert.equal(gm, 11, 'giza_buildings.json should yield 11 Cairo University parts');
assert.ok(gizaHit >= 1 && gizaHit <= gm, 'matched Giza footprints are marked style 9');
for (let i = 0; i < giza.length; i++) {
  if (giza[i][5] === 9 && before[i] !== 9) {
    const r = giza[i][4][0];
    let sx = 0, sy = 0;
    for (let k = 0; k < r.length; k += 2) { sx += r[k]; sy += r[k + 1]; }
    const cx = sx / r.length * 2 / 10, cy = sy / r.length * 2 / 10;
    assert.ok(cx > -3350 && cx < -2940 && cy > -2560 && cy < -2240, `style 9 only inside the campus box (got ${cx.toFixed(0)},${cy.toFixed(0)})`);
  }
}

const fill = read('fill_b17.json'), SR = 'mfwgtex', list = [];
{
  const { n, v } = fill;
  let i = 0;
  while (i < v.length) {
    const h = v[i++], s = SR[v[i++]], nm = n[v[i++]], f = v[i++], R = v[i++], rg = [];
    for (let r = 0; r < R; r++) {
      const c = v[i++], p = new Array(c * 2);
      let x = 0, y = 0;
      for (let k = 0; k < c; k++) { p[k * 2] = x += v[i++]; p[k * 2 + 1] = y += v[i++]; }
      rg.push(p);
    }
    list.push([h, s, nm, f & 1, rg, f >> 1]);
  }
}
const fm = filterCairoUniv(list);
assert.equal(fm, 4, 'fill_b17.json should yield 4 Cairo University parts (Main Hall, portico, Law, Arts)');
assert.equal(list.filter((b) => b[5] === 9).length, fm, 'only matched fill buildings hidden');

// ---- 2. geometry builder, using the footprints just captured by filterCairoUniv
const gyFlat = () => 0;
const built = buildCairoUnivGeos(null, T, gyFlat);
const near$ = {}, far$ = {}, summary = [];
let nearTotal = 0, farTotal = 0, lowLanterns = 0;
for (const key of Object.keys(NAMES)) {
  const e = built[key];
  assert.ok(e, `${key}: built entry`);
  assert.equal(e.meta.name, NAMES[key], `${key}: userData.name string`);
  assert.equal(LANDMARK_INFO[key].name, NAMES[key], `${key}: LANDMARK_INFO name`);
  assert.ok(e.meta.info && e.meta.info.length > 40, `${key}: info text`);
  assert.ok(Array.isArray(e.plaques) && (e.plaques.length >= 1 || key === 'clockTower'), `${key}: plaque descriptor`);
  for (const p of e.plaques) {
    assert.ok(p.pos.every(Number.isFinite) && p.normal.every(Number.isFinite), `${key}: plaque pos/normal finite`);
  }
  for (const lod of ['far', 'near']) {
    const g = e[lod], tag = `${key}.${lod}`;
    assert.ok(g instanceof T.BufferGeometry, `${tag}: BufferGeometry`);
    const pos = g.getAttribute('position'), nor = g.getAttribute('normal'), aC = g.getAttribute('aC'), aM = g.getAttribute('aM'), idx = g.getIndex();
    assert.ok(pos && pos.itemSize === 3 && pos.count > 0 && pos.array instanceof Float32Array, `${tag}: Float32 position`);
    assert.ok(nor && nor.itemSize === 4 && nor.normalized && nor.array instanceof Int8Array && nor.count === pos.count, `${tag}: normalized Int8x4 normal`);
    assert.ok(aC && aC.itemSize === 4 && aC.normalized && aC.array instanceof Uint8Array && aC.count === pos.count, `${tag}: normalized Uint8x4 aC`);
    assert.ok(aM && aM.itemSize === 4 && aM.array instanceof Uint8Array && aM.count === pos.count, `${tag}: Uint8x4 aM`);
    assert.ok(idx && idx.array instanceof Uint16Array && idx.count > 0 && idx.count % 3 === 0, `${tag}: Uint16 triangle index`);
    const nv = pos.count, nt = idx.count / 3;
    for (let i = 0; i < pos.array.length; i++) assert.ok(Number.isFinite(pos.array[i]), `${tag}: finite position ${i}`);
    for (let v = 0; v < nv; v++) {
      const x = nor.array[v * 4], y = nor.array[v * 4 + 1], z = nor.array[v * 4 + 2];
      assert.ok(x * x + y * y + z * z > 0, `${tag}: non-zero normal at ${v}`);
    }
    for (let i = 0; i < idx.count; i++) assert.ok(idx.array[i] < nv, `${tag}: index ${idx.array[i]} out of range`);
    // no degenerate (zero-area) triangles
    let degen = 0;
    for (let i = 0; i < idx.count; i += 3) {
      const a = idx.array[i] * 3, b = idx.array[i + 1] * 3, c = idx.array[i + 2] * 3, P = pos.array;
      const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
      const cx = uy * vz - uz * vy, cy = uz * vx - ux * vz, cz = ux * vy - uy * vx;
      if (cx * cx + cy * cy + cz * cz < 1e-14) degen++;
    }
    assert.ok(degen <= nt * 0.002, `${tag}: ${degen} degenerate triangles`);
    let low = 0, glass = 0;
    for (let v = 0; v < nv; v++) {
      const m = aM.array[v * 4];
      assert.ok(VALID_MATS.has(m), `${tag}: material id ${m}`);
      if (m === 14 && pos.array[v * 3 + 1] <= 9.5) low++;
      if (m === 4) glass++;
    }
    if (lod === 'far') {
      assert.ok(nt <= FAR_MAX, `${tag}: ${nt} tris exceeds ${FAR_MAX}`);
      assert.ok(glass > 0, `${tag}: far LOD keeps m=4 window quads`);
      farTotal += nt; far$[key] = nt;
    } else {
      assert.ok(nt <= (NEAR_MAX[key] || NEAR_DEFAULT), `${tag}: ${nt} tris exceeds budget`);
      assert.ok(glass > 0, `${tag}: near LOD has m=4 glass`);
      nearTotal += nt; near$[key] = nt; lowLanterns += low;
    }
    g.computeBoundingBox(); g.computeBoundingSphere();
    const bs = g.boundingSphere, bb = g.boundingBox;
    assert.ok(Number.isFinite(bs.radius) && bs.radius > 5 && Number.isFinite(bs.center.x + bs.center.y + bs.center.z), `${tag}: finite bounding sphere`);
    assert.ok(bb.min.y >= -2 && bb.max.y <= 75, `${tag}: y range [${bb.min.y.toFixed(1)}, ${bb.max.y.toFixed(1)}]`);
    assert.ok(bs.radius <= e.meta.r + 30, `${tag}: bounding sphere ${bs.radius.toFixed(1)} vs footprint radius ${e.meta.r.toFixed(1)}`);
    summary.push(`${tag}:${nt}t`);
  }
}
assert.ok(nearTotal < NEAR_TOTAL, `campus near total ${nearTotal} must stay < ${NEAR_TOTAL}`);
assert.ok(lowLanterns > 0, 'near LOD emits m=14 lantern vertices at street level for light.js');
assert.ok(built.mainHall.near.boundingBox.max.y > 45, 'Great Dome rises above 45 m');
assert.equal(built.clockTower.clockFaces.length, 4, 'Clock Tower has four dials');
assert.ok(built.clockTower.near.boundingBox.max.y > 38, 'Clock Tower is ~42 m tall');

// ---- 3. initCairoUniv: LOD switching with hysteresis, plaques/clocks, and dispose()
// a stub canvas lets the plaque + clock-dial paths run without a browser
const noop = new Proxy(function () {}, { get: (_, k) => (k === 'width' ? 10 : noop), apply: () => noop, set: () => true });
const ctx = new Proxy({}, { get: (_, k) => (k === 'measureText' ? () => ({ width: 10 }) : k === 'createLinearGradient' || k === 'createRadialGradient' ? () => ({ addColorStop() {} }) : () => {}), set: () => true });
globalThis.document = { createElement: () => ({ width: 0, height: 0, getContext: () => ctx, style: {} }) };

for (const phone of [false, true]) {
  const S = new T.Scene(), cam = new T.PerspectiveCamera(), mons = [], mat = new T.MeshStandardMaterial();
  const U = { uNight: { value: 0 } };
  let dirty = 0;
  let marks = null;
  const ready = initCairoUniv({ T, S, U, cam, phone, mons, gy: () => 0, dirty: () => { dirty++; } }, () => marks);
  setTimeout(() => { marks = { mat }; }, 30); // marks arrive late, like landmarks.js
  const inst = await ready;
  assert.equal(mons.length, 14, 'initCairoUniv pushes 7 far + 7 near meshes to mons');
  assert.equal(new Set(mons.map((m) => m.userData.name)).size, 7, '7 distinct clickable names');
  assert.deepEqual([...new Set(mons.map((m) => m.userData.name))].sort(), Object.values(NAMES).sort());
  for (const m of mons) {
    assert.equal(m.material, mat, 'reuses marks.mat (no new shader)');
    assert.ok(m.castShadow && m.receiveShadow && m.renderOrder === 21 && m.matrixAutoUpdate === false, 'mesh flags');
    assert.ok(m.userData.info, 'info text on mesh');
  }

  const mh = inst.items.find((it) => it.far.userData.name === NAMES.mainHall);
  const NR = phone ? 420 : 720;
  cam.position.set(mh.x + mh.r + NR + 400, 80, mh.z);
  inst.frame();
  assert.ok(inst.items.every((it) => it.far.visible && !it.near.visible), 'far LOD only when distant');
  cam.position.set(mh.x, 30, mh.z + mh.r + 60);
  inst.frame();
  assert.ok(mh.near.visible && !mh.far.visible, 'near LOD up close');
  assert.ok(dirty >= 2, 'dirty() fires on init and LOD swap');
  for (const it of inst.items) assert.notEqual(it.near.visible, it.far.visible, 'exactly one LOD visible');
  // hysteresis: stepping just past NR (inside NR + 15) must keep near; beyond must drop to far
  cam.position.set(mh.x, 30, mh.z + mh.r + NR + 8);
  inst.frame();
  assert.ok(mh.near.visible, 'hysteresis keeps near just past NR');
  cam.position.set(mh.x, 30, mh.z + mh.r + NR + 60);
  inst.frame();
  assert.ok(mh.far.visible && !mh.near.visible, 'far again beyond NR + hysteresis');
  // plaques and dials only near
  for (const it of inst.items) for (const p of it.plaques) assert.equal(p.mesh.visible, false, 'plaques hidden when far');
  cam.position.set(mh.x, 30, mh.z + mh.r + 40);
  U.uNight.value = 1;
  inst.frame();
  assert.ok(mh.plaques.length > 0 && mh.plaques.every((p) => p.mesh.visible), 'plaques show up close');
  const ct = inst.items.find((it) => it.far.userData.name === NAMES.clockTower);
  assert.equal(ct.clocks.length, 4, 'four clock-dial meshes');
  cam.position.set(ct.x, 30, ct.z + ct.r + 30);
  inst.frame();
  assert.ok(ct.clocks.every((c) => c.mesh.visible), 'clock dials show up close');
  // ground re-sync when terrain streams in
  const y0 = mh.far.position.y;
  inst.syncGround();
  assert.equal(mh.far.position.y, y0, 'syncGround is stable on flat ground');
  const nScene = S.children.length;
  assert.ok(nScene > 14, 'plaques/dials added to scene');

  inst.dispose();
  assert.equal(mons.length, 0, 'dispose() empties mons');
  assert.equal(S.children.length, 0, 'dispose() removes every mesh from the scene');
  mat.dispose();
}
delete globalThis.document;

console.log('cairo_univ.mjs PASS: matched giza=' + gm + ' fill=' + fm + ' | far total ' + farTotal + ' tris (max ' + Math.max(...Object.values(far$)) + ') | near total ' + nearTotal + ' tris | ' + Object.entries(near$).map(([k, v]) => k + '=' + v).join(' ') + ' | m=14 low verts ' + lowLanterns);
