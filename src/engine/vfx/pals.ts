// Shared pieces for things that are not people but act (29/12): meshes, cartoon eyes with lids, blinking and talking.
import * as THREE from "three";

export type V3 = [number, number, number];
export const d2r = Math.PI / 180, cl = (x: number) => Math.min(1, Math.max(0, x));
export const mesh = (g: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, p: V3 = [0, 0, 0], r: V3 = [0, 0, 0]) => {
  const o = new THREE.Mesh(geo, m); o.position.set(...p); o.rotation.set(...r); o.castShadow = o.receiveShadow = true; g.add(o); return o;
};
export const grp = (g: THREE.Object3D, p: V3 = [0, 0, 0]) => { const o = new THREE.Group(); o.position.set(...p); g.add(o); return o; };
export const free = (g: THREE.Object3D) => { g.traverse((o) => { o.frustumCulled = false; }); return g; };
const flat = (c: string) => new THREE.MeshBasicMaterial({ color: c });
/** a cartoon eye of radius s that looks to +Z; set(x, y, shut) = where it looks (-1..1) and how closed the lids are (0..1), low = lower lid */
export const eye = (g: THREE.Object3D, s: number, iris: string, lid: THREE.Material, pos: V3 = [0, 0, 0], small = 1) => {
  const e = grp(g, pos), white = mesh(e, new THREE.SphereGeometry(s, 32, 22), new THREE.MeshStandardMaterial({ color: "#e6e2d6", roughness: 0.4, emissive: "#fff4dc", emissiveIntensity: 0.05 })), p = grp(e);
  white.scale.z = 0.62;
  const disc = (r: number, c: string, z: number, x = 0, y = 0) => { const m = new THREE.Mesh(new THREE.CircleGeometry(r * s, 32), flat(c)); m.position.set(x * s, y * s, z * s); p.add(m); };
  disc(0.56 * small, "#241812", 0); disc(0.49 * small, iris, 0.012); disc(0.28 * small, "#0c090e", 0.024); disc(0.14 * small, "#ffffff", 0.036, -0.17 * small, 0.2 * small);
  const half = (r: number) => new THREE.SphereGeometry(s * r, 32, 12, 0, 6.2832, 0, Math.PI / 2), up = grp(e), lo = grp(e);
  mesh(up, half(1.08), lid).scale.z = 0.74; mesh(lo, half(1.07), lid).scale.z = 0.74;
  return { e, set: (x: number, y: number, shut: number, low = 0) => {
    p.position.set(x * 0.34 * s, y * 0.34 * s, s * 0.62 * Math.sqrt(Math.max(0.2, 1 - (x * x + y * y) * 0.14)) + 0.03 * s); p.rotation.set(-y * 0.3, x * 0.3, 0);
    up.rotation.x = (-78 + 108 * cl(shut)) * d2r; lo.rotation.x = Math.PI + (62 - 60 * cl(low)) * d2r;
  } };
};
export const blinkAt = (f: number, seed: number) => (Math.ceil(f) + Math.floor(seed * 37)) % 92 < 4 ? 1 : 0;
/** 0..1 how open the mouth is at frame f, from the frames in which it speaks (`talkWords` in the story) */
export const talkAt = (talk: [number, number][] | undefined, f: number) => { const k = Math.ceil(f), t = (talk ?? []).find(([a, b]) => k >= a && k < b); return t ? [0.8, 0.3, 0.6, 0.4][Math.floor((k - t[0]) / 3) % 4] : 0; };
/** a dark mouth that opens: say 0..1, smile -1..1 */
export const mouth = (g: THREE.Object3D, w: number, pos: V3, dark = "#2a100c", tongue = "#d8685a") => {
  const m = grp(g, pos), hole = new THREE.Mesh(new THREE.CircleGeometry(w / 2, 30), flat(dark)), tg = new THREE.Mesh(new THREE.CircleGeometry(w / 3.2, 24), flat(tongue)), lines = [-1, 0, 1].map((k) => {
    const c = new THREE.QuadraticBezierCurve3(new THREE.Vector3(-w / 2, k * w * 0.16, 0), new THREE.Vector3(0, -k * w * 0.22, w * 0.05), new THREE.Vector3(w / 2, k * w * 0.16, 0)); const o = new THREE.Mesh(new THREE.TubeGeometry(c, 18, w * 0.055, 6), flat(dark)); m.add(o); return o; });
  m.add(hole, tg); tg.position.z = 0.01 * w;
  return { m, set: (say: number, smile = 0) => {
    const open = say > 0.08; hole.visible = tg.visible = open; hole.scale.set(0.62 + 0.2 * smile, 0.16 + say * 0.62, 1); tg.scale.set(0.8, 0.3 + say * 0.5, 1); tg.position.y = -w * 0.17 * say;
    const k = smile > 0.33 ? 2 : smile < -0.33 ? 0 : 1; lines.forEach((l, i) => { l.visible = !open && i === k; });
  } };
};
