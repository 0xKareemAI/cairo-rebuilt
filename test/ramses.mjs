// Headless geometry, footprint, budget, lantern, LOD, and disposal tests for Ramses Station & Misr Station Mosque.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as T from 'three';
import { prepRamses, buildRamsesGeos, initRamses } from '../site/ramses.js';

const BL = JSON.parse(readFileSync(new URL('../site/buildings.json', import.meta.url), 'utf8'));
const VALID_MATS = new Set([0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 14, 18, 22, 31]);

// 1. Verify footprint lookup and style=9 suppression on real buildings.json
const prep = prepRamses({ BL });
assert.equal(prep.headhouse.idx, 4714, 'Ramses Station head-house should resolve to BL[4714]');
assert.equal(prep.shed.idx, 3623, 'Ramses Station train shed should resolve to BL[3623]');
assert.equal(prep.mosque.idx, 4705, 'Misr Station Mosque should resolve to BL[4705]');
assert.equal(BL[4714][5], 9, 'BL[4714] must be marked style === 9');
assert.equal(BL[3623][5], 9, 'BL[3623] must be marked style === 9');
assert.equal(BL[4705][5], 9, 'BL[4705] must be marked style === 9');
assert.equal(prep.headhouse.name, 'Ramses Station');
assert.equal(prep.shed.name, 'Ramses Station');
assert.equal(prep.mosque.name, 'Misr Station Mosque');

// Fallback check when BL is omitted
const fbPrep = prepRamses({});
assert.equal(fbPrep.headhouse.idx, -1);
assert.equal(fbPrep.shed.idx, -1);
assert.equal(fbPrep.mosque.idx, -1);

// 2. Build geometries and assert attributes, indices, bounds, lanterns, and triangle budgets
const built = buildRamsesGeos(prep, T);
const summary = [];

const SPECS = [
  ['headhouse', 'Ramses Station Head-House', 2500, 14000, 1, 1],
  ['shed', 'Ramses Station Train Shed', 2500, 10000, 0, 0],
  ['mosque', 'Misr Station Mosque', 2500, 6000, 1, 0],
];

for (const [key, label, maxFar, maxNear, minPlaques, minClocks] of SPECS) {
  const entry = built[key];
  const { meta, plaques, clocks } = entry;
  const [xMin, xMax, yMin, yMax] = meta.bboxMap;
  const zMin = -yMax, zMax = -yMin;

  assert.ok(Array.isArray(plaques) && plaques.length >= minPlaques, `${label}: expected >= ${minPlaques} plaque(s)`);
  for (const pl of plaques) {
    assert.ok(pl.ar && pl.en, `${label}: plaque must include bilingual ar/en strings`);
    assert.ok(pl.pos.every(Number.isFinite), `${label}: plaque pos must be finite`);
    assert.ok(pl.normal.every(Number.isFinite), `${label}: plaque normal must be finite`);
  }
  assert.ok(Array.isArray(clocks) && clocks.length >= minClocks, `${label}: expected >= ${minClocks} clock(s)`);
  for (const ck of clocks) {
    assert.ok(Number.isFinite(ck.radius) && ck.radius > 0.5, `${label}: clock radius must be positive finite`);
    assert.ok(ck.pos.every(Number.isFinite), `${label}: clock pos must be finite`);
    assert.ok(ck.normal.every(Number.isFinite), `${label}: clock normal must be finite`);
  }

  for (const [lod, maxTris] of [['far', maxFar], ['near', maxNear]]) {
    const g = entry[lod];
    assert.ok(g instanceof T.BufferGeometry, `${label} ${lod}: expected BufferGeometry`);

    const pos = g.getAttribute('position');
    const nor = g.getAttribute('normal');
    const aC = g.getAttribute('aC');
    const aM = g.getAttribute('aM');
    const idx = g.getIndex();

    assert.ok(pos && pos.itemSize === 3 && pos.count > 0, `${label} ${lod}: valid position attribute required`);
    assert.ok(nor && nor.itemSize === 4 && nor.normalized && nor.count === pos.count, `${label} ${lod}: normalized Int8x4 normal required`);
    assert.ok(nor.array instanceof Int8Array, `${label} ${lod}: normal backing array must be Int8Array`);
    assert.ok(aC && aC.itemSize === 4 && aC.normalized && aC.count === pos.count, `${label} ${lod}: normalized Uint8x4 aC required`);
    assert.ok(aC.array instanceof Uint8Array, `${label} ${lod}: aC backing array must be Uint8Array`);
    assert.ok(aM && aM.itemSize === 4 && aM.count === pos.count, `${label} ${lod}: Uint8x4 aM required`);
    assert.ok(aM.array instanceof Uint8Array, `${label} ${lod}: aM backing array must be Uint8Array`);
    assert.ok(idx && idx.count > 0 && idx.count % 3 === 0, `${label} ${lod}: valid triangle index buffer required`);
    assert.ok(idx.array instanceof Uint16Array, `${label} ${lod}: index buffer must fit Uint16Array`);

    const nv = pos.count;
    const nt = idx.count / 3;
    assert.ok(nt <= maxTris, `${label} ${lod}: tris ${nt} exceeded budget ${maxTris}`);

    // Finite positions and non-zero finite normals
    for (let i = 0; i < pos.array.length; i++) {
      assert.ok(Number.isFinite(pos.array[i]), `${label} ${lod}: non-finite position at ${i}`);
    }
    for (let v = 0; v < nv; v++) {
      const nx = nor.array[v * 4], ny = nor.array[v * 4 + 1], nz = nor.array[v * 4 + 2];
      assert.ok(Number.isFinite(nx) && Number.isFinite(ny) && Number.isFinite(nz), `${label} ${lod}: non-finite normal at v=${v}`);
      assert.ok(nx * nx + ny * ny + nz * nz > 0, `${label} ${lod}: zero normal at v=${v}`);
    }

    // Valid in-range indices
    for (let i = 0; i < idx.count; i++) {
      const k = idx.array[i];
      assert.ok(Number.isInteger(k) && k >= 0 && k < nv, `${label} ${lod}: index ${k} out of range [0, ${nv})`);
    }

    // Valid material IDs (supporting landmarks.js +32 unfloodlit flag), glass/skylight quads, & near m=14 lanterns (y <= 9m for light.js)
    let lanternLow = 0;
    let glassVerts = 0;
    let skylightVerts = 0;
    for (let v = 0; v < nv; v++) {
      const matId = aM.array[v * 4];
      const baseMat = matId >= 32 ? matId - 32 : matId;
      assert.ok(matId < 64 && VALID_MATS.has(baseMat), `${label} ${lod}: unexpected material id ${matId}`);
      if (baseMat === 14 && pos.array[v * 3 + 1] <= 9.0) lanternLow++;
      if (baseMat === 4) glassVerts++;
      if (baseMat === 22) skylightVerts++;
    }
    assert.ok(glassVerts > 0, `${label} ${lod}: expected m=4 glazed window vertices`);
    if (key === 'shed') {
      assert.ok(skylightVerts > 0, `${label} ${lod}: expected m=22 curved skylight roof vertices`);
    }
    if (lod === 'near') {
      assert.ok(lanternLow > 0, `${label} near: expected m=14 lantern vertices at y <= 9m for light.js`);
    }

    // Bounding sphere and footprint containment
    g.computeBoundingBox();
    g.computeBoundingSphere();
    const bs = g.boundingSphere;
    const bb = g.boundingBox;
    assert.ok(bs && Number.isFinite(bs.radius) && bs.radius > 1, `${label} ${lod}: non-zero finite boundingSphere required`);
    assert.ok(Number.isFinite(bs.center.x) && Number.isFinite(bs.center.y) && Number.isFinite(bs.center.z), `${label} ${lod}: finite boundingSphere center required`);

    const padXZ = 2.5;
    assert.ok(bb.min.x >= xMin - padXZ && bb.max.x <= xMax + padXZ, `${label} ${lod}: X bounds [${bb.min.x.toFixed(1)}, ${bb.max.x.toFixed(1)}] outside footprint [${xMin.toFixed(1)}, ${xMax.toFixed(1)}] ± ${padXZ}`);
    assert.ok(bb.min.z >= zMin - padXZ && bb.max.z <= zMax + padXZ, `${label} ${lod}: Z bounds [${bb.min.z.toFixed(1)}, ${bb.max.z.toFixed(1)}] outside footprint [${zMin.toFixed(1)}, ${zMax.toFixed(1)}] ± ${padXZ}`);
    assert.ok(bb.min.y >= -1.0 && bb.max.y <= meta.h + 26.0, `${label} ${lod}: Y bounds [${bb.min.y.toFixed(1)}, ${bb.max.y.toFixed(1)}] out of expected range`);
    assert.ok(bs.radius <= meta.r + 26.0, `${label} ${lod}: boundingSphere radius ${bs.radius.toFixed(1)} exceeds footprint radius ${meta.r.toFixed(1)} + 26`);

    summary.push(`${key}.${lod}: ${nv}v/${nt}t (r=${bs.radius.toFixed(1)}m${lod === 'near' ? `, L14=${lanternLow}` : ''})`);
  }
}

// 3. Verify initRamses LOD switching, hysteresis, mesh flags, and clean disposal in headless Three.js scene
const S = new T.Scene();
const cam = new T.PerspectiveCamera();
const mons = [];
const mat = new T.MeshStandardMaterial();
const U = { uNight: { value: 0 } };
let dirtyCalls = 0;

cam.position.set(0, 100, 0); // far from Ramses Square (~1600m away)
const inst = await initRamses(
  { T, S, U, cam, phone: false, mons, gy: () => 0, dirty: () => { dirtyCalls++; } },
  () => ({ mat }),
  prep
);

assert.equal(mons.length, 6, 'initRamses should push 6 meshes (3 far + 3 near) to mons');
assert.equal(inst.meshes.length, 6, 'initRamses should expose 6 headless meshes');
for (const m of mons) {
  assert.equal(m.matrixAutoUpdate, false, 'landmark mesh should disable matrixAutoUpdate');
  assert.equal(m.castShadow, true, 'landmark mesh should cast shadows');
  assert.equal(m.receiveShadow, true, 'landmark mesh should receive shadows');
  assert.equal(m.renderOrder, 21, 'landmark mesh should use renderOrder 21');
  assert.ok(m.userData.name === 'Ramses Station' || m.userData.name === 'Misr Station Mosque', 'unexpected userData.name');
}
assert.equal(mons.filter(m => m.visible).length, 3, 'Only 3 far meshes should be visible at >1.5km');

// Move camera to Ramses Square -> near LOD should activate for all 3 structures
cam.position.set(prep.headhouse.cx, 30, -prep.headhouse.cy);
inst.frame();
const nearVisible = mons.filter(m => m.visible);
assert.equal(nearVisible.length, 3, 'Exactly 3 meshes (one LOD per structure) should be visible up close');
assert.equal(
  nearVisible.reduce((s, m) => s + m.geometry.index.count / 3, 0),
  (built.headhouse.near.index.count + built.shed.near.index.count + built.mosque.near.index.count) / 3,
  'All 3 visible meshes up close should be near LOD'
);
assert.ok(dirtyCalls >= 2, 'dirty() should fire on init and LOD swap');

// Verify hysteresis: at d = NR + 6m (inside NR + 14m band) mosque stays near; far away switches back to far
cam.position.set(prep.mosque.cx + prep.mosque.r + 626, 30, -prep.mosque.cy);
inst.frame();
const mosqueMid = mons.filter(m => m.userData.name === 'Misr Station Mosque' && m.visible);
assert.equal(mosqueMid.length, 1);
assert.equal(mosqueMid[0].geometry.index.count, built.mosque.near.index.count, 'Mosque should stay near inside hysteresis band');

cam.position.set(0, 100, 0);
inst.frame();
const mosqueFar = mons.filter(m => m.userData.name === 'Misr Station Mosque' && m.visible);
assert.equal(mosqueFar.length, 1);
assert.equal(mosqueFar[0].geometry.index.count, built.mosque.far.index.count, 'Mosque should return to far LOD beyond NR_OUT');

// Clean disposal
inst.dispose();
assert.equal(mons.length, 0, 'dispose() should remove all meshes from mons');
assert.equal(S.children.length, 0, 'dispose() should remove all meshes from scene');
mat.dispose();

console.log('ramses.mjs PASS:', summary.join(' | '));
