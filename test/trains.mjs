// Headless verification suite for Cairo Metro & National Railways (PR #7).
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import * as T from 'three';
import { sampleTrack, stepTrain, buildTrainGeometries } from '../site/trains.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const rail = JSON.parse(fs.readFileSync(path.join(ROOT, 'site', 'rail.json'), 'utf8'));

let passed = 0;
const test = (name, fn) => { fn(); console.log(`PASS: ${name}`); passed++; };

const ptInPoly = (x, y, poly) => {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c;
  }
  return c;
};

test('rail.json has all 5 twin-track corridors within map bounds', () => {
  const lines = new Set(rail.tracks.map(t => t.line));
  for (const l of ['M1', 'M2', 'M3', 'ENR_R', 'ENR_G']) assert.ok(lines.has(l), `Missing corridor ${l}`);
  assert.equal(rail.tracks.length, 10, `Expected 10 twin-track polylines, got ${rail.tracks.length}`);
  const sz = fs.statSync(path.join(ROOT, 'site', 'rail.json')).size;
  assert.ok(sz < 100 * 1024, `rail.json too large: ${sz} bytes`);
  for (const t of rail.tracks) {
    assert.ok(t.p.length >= 6 && t.p.length % 3 === 0, `Bad points on ${t.id}`);
    for (let i = 0; i < t.p.length; i += 3) {
      const x = t.p[i] / 10, y = t.p[i + 1] / 10, z = t.p[i + 2] / 10;
      assert.ok(Number.isFinite(x) && Number.isFinite(y) && Number.isFinite(z));
      assert.ok(x >= -13000 && x <= 2420 && y >= -9420 && y <= 1660, `${t.id} out of bounds: ${x},${y}`);
    }
  }
  console.log(`  rail.json: ${(sz / 1024).toFixed(1)} KB, ${rail.tracks.length} tracks, ${rail.stations.length} stations`);
});

test('Metro Line 3 viaduct runs elevated >= 10 m above valley ground', () => {
  const m3 = rail.tracks.filter(t => t.line === 'M3');
  assert.equal(m3.length, 2);
  for (const t of m3) {
    assert.equal(t.elev, 1);
    for (let i = 2; i < t.p.length; i += 3) assert.ok(t.p[i] / 10 >= 10.0, `M3 height too low: ${t.p[i] / 10}`);
  }
  assert.ok(rail.viaduct.length >= 30, 'Viaduct centerline missing');
});

test('ENR Ramses tracks pass cleanly inside Ramses Station vaulted shed', () => {
  const SHED = [[499.3, 1511.6], [667.5, 1599.9], [645.5, 1644.2], [475.0, 1557.0]];
  for (const id of ['ENR_R_E', 'ENR_R_W']) {
    const t = rail.tracks.find(x => x.id === id);
    const pts = [], cum = [0];
    for (let i = 0; i < t.p.length; i += 3) pts.push([t.p[i] / 10, t.p[i + 1] / 10, t.p[i + 2] / 10]);
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    let hits = 0;
    for (let s = 0; s <= cum[cum.length - 1]; s += 10) {
      const q = sampleTrack(pts, cum, s);
      if (ptInPoly(q.x, q.y, SHED)) hits++;
    }
    assert.ok(hits >= 10, `${id} only had ${hits} samples inside Ramses shed`);
  }
});

test('All station stops sit inside their assigned tracks', () => {
  assert.ok(rail.stations.length >= 13);
  for (const st of rail.stations) {
    assert.ok(Object.keys(st.stops).length > 0, `Station ${st.en} has no track stops`);
    for (const [tid, s] of Object.entries(st.stops)) {
      const t = rail.tracks.find(x => x.id === tid);
      assert.ok(t && s > 0 && s < t.len, `Invalid stop ${tid}@${s} for ${st.en}`);
    }
  }
});

test('buildTrainGeometries produces 5 valid, lean archetypes (<= 1500 tris each)', () => {
  const geos = buildTrainGeometries(T);
  const keys = ['enrLoco', 'enrCoach', 'm1Car', 'm2Car', 'm3Car'];
  const summary = [];
  for (const k of keys) {
    const g = geos[k];
    assert.ok(g, `Missing geometry ${k}`);
    const pos = g.attributes.position.array;
    const nrm = g.attributes.normal.array;
    const tris = g.index.count / 3;
    assert.ok(tris > 40 && tris <= 1500, `${k} tris out of budget: ${tris}`);
    for (let i = 0; i < pos.length; i++) assert.ok(Number.isFinite(pos[i]) && Number.isFinite(nrm[i]), `Non-finite vertex in ${k}`);
    summary.push(`${k}=${tris}t`);
    g.dispose();
  }
  console.log(`  geometries: ${summary.join(', ')}`);
});

test('sampleTrack & stepTrain handle smooth curves, station dwell, and wrap-around', () => {
  const pts = [[0, 0, 0], [100, 0, 0], [100, 100, 5]];
  const cum = [0, 100, 200];
  const q0 = sampleTrack(pts, cum, 50);
  assert.ok(Math.abs(q0.x - 50) < 1e-6 && Math.abs(q0.tx - 1) < 1e-6);
  const q1 = sampleTrack(pts, cum, 150);
  assert.ok(Math.abs(q1.y - 50) < 1e-6 && Math.abs(q1.z - 2.5) < 1e-6 && q1.pitch > 0);

  const tr = { s: 40, v: 10, vmax: 16, dwell: 0, dwellTime: 3, lastStop: -1, tailLen: 40 };
  let sawStop = false, sawResume = false;
  for (let i = 0; i < 300; i++) {
    stepTrain(tr, 0.1, 200, [80]);
    assert.ok(Number.isFinite(tr.s) && Number.isFinite(tr.v));
    if (tr.dwell > 0 && tr.v === 0) sawStop = true;
    if (sawStop && tr.dwell === 0 && tr.v > 1) sawResume = true;
  }
  assert.ok(sawStop, 'Train never stopped at station');
  assert.ok(sawResume, 'Train never resumed after station dwell');
});

console.log(`\nALL ${passed} TRAIN/RAIL TESTS PASSED`);
