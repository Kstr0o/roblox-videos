// Last pass over a finished shot (23/12): rounds the edges of every box, adds the fine detail and plants grass on lawns.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { addDetail } from "./detail";

const rounded = new Map<string, THREE.BufferGeometry>();
/** the same box with a small round edge that catches the light; null when it is too thin to need one */
export const roundBox = (g: THREE.BufferGeometry, scale = new THREE.Vector3(1, 1, 1)): THREE.BufferGeometry | null => {
  if (g.type !== "BoxGeometry" || g.getAttribute("position").count !== 24) return null;
  g.computeBoundingBox();
  const s = g.boundingBox!.getSize(new THREE.Vector3()).multiply(scale), c = g.boundingBox!.getCenter(new THREE.Vector3()).multiply(scale), thin = Math.min(s.x, s.y, s.z);
  if (thin < 0.12) return null;
  const key = [s.x, s.y, s.z, c.x, c.y, c.z].map((v) => v.toFixed(3)).join();
  let q = rounded.get(key);
  if (!q) {
    q = new RoundedBoxGeometry(s.x, s.y, s.z, 2, Math.min(0.075, thin * 0.2)).translate(c.x, c.y, c.z);
    rounded.set(key, q);
  }
  return q;
};

const BLADE = (() => { // one tuft: five bent blades, dark at the root and light at the tip
  const pos: number[] = [], col: number[] = [], nor: number[] = [], r = rng(5);
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2 + r(), w = 0.05 + r() * 0.03, h = 0.5 + r() * 0.5, lean = 0.14 + r() * 0.22, x = Math.cos(a) * 0.12, z = Math.sin(a) * 0.12;
    const px = -Math.sin(a) * w, pz = Math.cos(a) * w, mx = x + Math.cos(a) * lean * 0.4, mz = z + Math.sin(a) * lean * 0.4, tx = x + Math.cos(a) * lean, tz = z + Math.sin(a) * lean;
    const v = [[x - px, 0, z - pz, 0.62], [x + px, 0, z + pz, 0.62], [mx + px * 0.7, h * 0.55, mz + pz * 0.7, 0.95], [mx - px * 0.7, h * 0.55, mz - pz * 0.7, 0.95], [tx, h, tz, 1.3]];
    for (const k of [0, 1, 2, 0, 2, 3, 3, 2, 4]) { pos.push(v[k][0], v[k][1], v[k][2]); col.push(v[k][3], v[k][3], v[k][3]); nor.push(0, 1, 0); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3));
  return g;
})();

/** tufts of grass on every free spot of the lawn near `centre` (roads, paths, houses and people keep their ground clear) */
const plantGrass = (scene: THREE.Scene, lawn: THREE.Mesh, centre: THREE.Vector3, blockers: THREE.Mesh[]) => {
  const R = 46, CELL = 0.5, N = (R * 2) / CELL, busy = new Uint8Array(N * N), b = new THREE.Box3();
  for (const m of blockers) {
    b.setFromObject(m);
    if (b.min.y > 0.6 || b.max.x - b.min.x > 300 && b.max.z - b.min.z > 300) continue;
    const i0 = Math.max(0, Math.floor((b.min.x - centre.x + R) / CELL)), i1 = Math.min(N - 1, Math.floor((b.max.x - centre.x + R) / CELL)), j0 = Math.max(0, Math.floor((b.min.z - centre.z + R) / CELL)), j1 = Math.min(N - 1, Math.floor((b.max.z - centre.z + R) / CELL));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) busy[j * N + i] = 1;
  }
  const area = new THREE.Box3().setFromObject(lawn), r = rng(91), M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), at: THREE.Matrix4[] = [], tone: number[] = [];
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const far = Math.hypot(i - N / 2, j - N / 2) * CELL, a = r(), x = centre.x - R + (i + r()) * CELL, z = centre.z - R + (j + r()) * CELL, turn = r(), size = r();
    if (busy[j * N + i] || far > R || a > 1 - 0.7 * (far / R) || x < area.min.x || x > area.max.x || z < area.min.z || z > area.max.z) continue;
    const s = 0.75 + size * 0.6;
    at.push(M.compose(new THREE.Vector3(x, area.max.y - 0.03, z), q.setFromAxisAngle(up, turn * 6.283), new THREE.Vector3(s, s * (0.8 + 0.5 * a), s)).clone()); tone.push(0.8 + 0.4 * r());
  }
  if (!at.length) return;
  const base = new THREE.Color((lawn.material as THREE.MeshStandardMaterial).userData.grass as string), c = new THREE.Color();
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.9, vertexColors: true, side: THREE.DoubleSide });
  const im = new THREE.InstancedMesh(BLADE, mat, at.length);
  at.forEach((m, i) => { im.setMatrixAt(i, m); im.setColorAt(i, c.copy(base).multiplyScalar(tone[i])); });
  im.receiveShadow = true; im.frustumCulled = false;
  scene.add(im);
};

export const polish = (scene: THREE.Scene, rim: THREE.Color, centre: THREE.Vector3) => {
  scene.updateMatrixWorld(true);
  const lawns: THREE.Mesh[] = [], solid: THREE.Mesh[] = [], edge = { value: rim };
  scene.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    const mats = (Array.isArray(m.material) ? m.material : [m.material]) as THREE.MeshStandardMaterial[];
    if (mats[0].userData.grass) lawns.push(m);
    else if (mats[0].isMeshStandardMaterial && !(m as unknown as THREE.InstancedMesh).isInstancedMesh) solid.push(m);
    const g = roundBox(m.geometry);
    if (g) m.geometry = g;
    for (const q of mats) if (q.isMeshStandardMaterial && !q.transparent) addDetail(q, edge);
  });
  for (const l of lawns) plantGrass(scene, l, centre, solid);
};
