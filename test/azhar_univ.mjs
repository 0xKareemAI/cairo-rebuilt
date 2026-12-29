// Headless geometry, footprint, budget, and LOD tests for Al-Azhar University & Mashiakhat Al-Azhar.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as T from 'three';
import { prepAzharUniv, buildAzharGeos, initAzharUniv } from '../site/azhar_univ.js';

const BL = JSON.parse(readFileSync(new URL('../site/buildings.json', import.meta.url), 'utf8'));
const VALID_MATS = new Set([0, 1, 2, 4, 5, 6, 10, 11, 12, 14, 18, 31]);

// 1. Verify footprint lookup and style=9 suppression on real buildings.json
const prep = prepAzharUniv({ BL });
assert.equal(prep.univ.idx, 4572, 'Al-Azhar University should resolve to BL[4572]');
assert.equal(prep.mashiakha.idx, 3575, 'Mashiakhat Al-Azhar should resolve to BL[3575]');
assert.equal(BL[4572][5], 9, 'BL[4572] must be marked style === 9');
assert.equal(BL[3575][5], 9, 'BL[3575] must be marked style === 9');
assert.equal(prep.univ.name, 'Al-Azhar University');
assert.equal(prep.mashiakha.name, 'Mashiakhat Al-Azhar');

// 2. Build geometries and assert attributes, indices, bounds, and triangle budgets
const built = buildAzharGeos(prep, T);
const summary = [];

for (const [key, label] of [['univ', 'Al-Azhar University'], ['mashiakha', 'Mashiakhat Al-Azhar']]) {
  const entry = built[key];
  const { meta, plaques } = entry;
  const [xMin, xMax, yMin, yMax] = meta.bboxMap;
  // In scene coords, x = lx and z = -ly_map, so z spans [-yMax, -yMin]
  const zMin = -yMax, zMax = -yMin;

  assert.ok(Array.isArray(plaques) && plaques.length >= 1, `${label}: expected at least one plaque descriptor`);
  for (const pl of plaques) {
    assert.ok(pl.ar && pl.en, `${label}: plaque must include bilingual ar/en strings`);
    assert.ok(pl.pos.every(Number.isFinite), `${label}: plaque pos must be finite`);
    assert.ok(pl.normal.every(Number.isFinite), `${label}: plaque normal must be finite`);
  }

  for (const [lod, maxTris] of [['far', 3500], ['near', 20000]]) {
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

    const nv = pos.count;
    const nt = idx.count / 3;
    assert.ok(nt <= maxTris, `${label} ${lod}: tris ${nt} exceeded budget ${maxTris}`);

    // Finite positions and non-zero normals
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

    // Valid material IDs & near lantern check (y <= 9m for light.js)
    let lanternLow = 0;
    for (let v = 0; v < nv; v++) {
      const matId = aM.array[v * 4];
      assert.ok(VALID_MATS.has(matId), `${label} ${lod}: unexpected material id ${matId}`);
      if (matId === 14 && pos.array[v * 3 + 1] <= 9.0) lanternLow++;
    }
    if (lod === 'near') {
      assert.ok(lanternLow > 0, `${label} near: expected m=14 lantern vertices at y <= 9m for light.js`);
    }

    // Bounding sphere and footprint containment (allowing small portal/cornice/lantern overhang)
    g.computeBoundingBox();
    g.computeBoundingSphere();
    const bs = g.boundingSphere;
    const bb = g.boundingBox;
    assert.ok(bs && Number.isFinite(bs.radius) && bs.radius > 1, `${label} ${lod}: non-zero finite boundingSphere required`);
    assert.ok(Number.isFinite(bs.center.x) && Number.isFinite(bs.center.y) && Number.isFinite(bs.center.z), `${label} ${lod}: finite boundingSphere center required`);

    const padXZ = 2.5;
    assert.ok(bb.min.x >= xMin - padXZ && bb.max.x <= xMax + padXZ, `${label} ${lod}: X bounds [${bb.min.x.toFixed(1)}, ${bb.max.x.toFixed(1)}] outside footprint [${xMin.toFixed(1)}, ${xMax.toFixed(1)}] ± ${padXZ}`);
    assert.ok(bb.min.z >= zMin - padXZ && bb.max.z <= zMax + padXZ, `${label} ${lod}: Z bounds [${bb.min.z.toFixed(1)}, ${bb.max.z.toFixed(1)}] outside footprint [${zMin.toFixed(1)}, ${zMax.toFixed(1)}] ± ${padXZ}`);
    assert.ok(bb.min.y >= -1.0 && bb.max.y <= meta.h + 22.0, `${label} ${lod}: Y bounds [${bb.min.y.toFixed(1)}, ${bb.max.y.toFixed(1)}] out of expected range`);
    assert.ok(bs.radius <= meta.r + 22.0, `${label} ${lod}: boundingSphere radius ${bs.radius.toFixed(1)} exceeds footprint radius ${meta.r.toFixed(1)} + 22`);

    summary.push(`${key}.${lod}: ${nv} verts, ${nt} tris (r=${bs.radius.toFixed(1)}m)`);
  }
}

// 3. Verify initAzharUniv LOD toggle and clean disposal in headless Three.js scene
const S = new T.Scene();
const cam = new T.PerspectiveCamera();
const mons = [];
const mat = new T.MeshStandardMaterial();
const U = { uNight: { value: 0 } };
let dirtyCalls = 0;
cam.position.set(0, 100, 0); // far from Al-Azhar (~2200m away)
const inst = await initAzharUniv(
  { T, S, U, cam, phone: false, mons, gy: () => 0, dirty: () => { dirtyCalls++; } },
  () => ({ mat }),
  prep
);
assert.equal(mons.length, 4, 'initAzharUniv should push 4 meshes (2 far + 2 near) to mons');
assert.equal(mons.filter(m => m.visible).length, 2, 'Only far meshes should be visible at >2km');
cam.position.set(prep.univ.cx, 30, -prep.univ.cy); // right next to Al-Azhar University
inst.frame();
const univVisible = mons.filter(m => m.userData.name === 'Al-Azhar University' && m.visible);
assert.equal(univVisible.length, 1, 'Exactly one LOD mesh should be visible for Al-Azhar University');
assert.equal(univVisible[0].geometry.index.count / 3, built.univ.near.index.count / 3, 'Near LOD should activate up close');
assert.ok(dirtyCalls >= 2, 'dirty() should fire on init and LOD swap');
inst.dispose();
assert.equal(mons.length, 0, 'dispose() should remove meshes from mons');
assert.equal(S.children.length, 0, 'dispose() should remove meshes from scene');
mat.dispose();

console.log('azhar_univ.mjs PASS:', summary.join(' | '));
