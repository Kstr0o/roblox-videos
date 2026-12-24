// The mountain that wakes up (24/12, story "yawn-power"), reusable in any story:
//   mountain    a mountain with two peaks for ears whose front is a face: eyes with lids, bags, brows of pine trees, a nose
//               somebody can stand on, a mouth that roars, trembles and yawns, and two stone hands
//   ridgeRing   its body lying down: a wooded ridge curled round a place, like a sleeping cat
//   skyPuffs    round clouds that move, stretch and get swallowed        heldHouse  a whole house that somebody lifts and puts down
//   snore       letters Z and a bubble that grows and shrinks
// Pure functions of (frame, seed). Keys are lists of { f, ... } as in night.ts.
import * as THREE from "three";
import { mergeGeometries, mergeVertices } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import type { Registry } from "../core/registry";
import { ease } from "../core/ease";
import { hash01, rng } from "../core/rng";
import { at, surface } from "../sets/kit";
import { cottage, thaw } from "../sets/winter";
import { glowQuad, num, vec, type K } from "./night";
import { Avatar } from "../avatar/build";
import { evalClip } from "../anim/clips";
import { evalStep } from "../core/ease";
import type { VfxBuilder } from "./index";

type V3 = [number, number, number];
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const sm = (a: number, b: number, x: number) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
// value noise in space
const h3 = (x: number, y: number, z: number) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967295; };
const vn = (x: number, y: number, z: number) => {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), u = x - i, v = y - j, w = z - k, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v), c = w * w * (3 - 2 * w);
  return mix(mix(mix(h3(i, j, k), h3(i + 1, j, k), a), mix(h3(i, j + 1, k), h3(i + 1, j + 1, k), a), b), mix(mix(h3(i, j, k + 1), h3(i + 1, j, k + 1), a), mix(h3(i, j + 1, k + 1), h3(i + 1, j + 1, k + 1), a), b), c);
};
export const fbm3 = (x: number, y: number, z: number, o = 4) => { let s = 0, a = 0.5, n = 0; for (let i = 0; i < o; i++) { s += a * vn(x, y, z); n += a; x = x * 2.03 + 7.1; y = y * 2.03 + 3.3; z = z * 2.03 + 5.7; a *= 0.5; } return s / n; };
/** sharp crests: 0 in the valleys, 1 on the edges */
const ridge3 = (x: number, y: number, z: number, o = 4) => { let s = 0, a = 0.5, n = 0; for (let i = 0; i < o; i++) { const q = 1 - Math.abs(vn(x, y, z) * 2 - 1); s += a * q * q; n += a; x = x * 2.1 + 3.1; y = y * 2.1 + 9.2; z = z * 2.1 + 1.7; a *= 0.5; } return s / n; };

/** one block of living stone: a box rounded and knocked about */
const lump = (w: number, h: number, d: number, seed: number, round = 0.42, rough = 0.1) => {
  const g0 = new THREE.BoxGeometry(1, 1, 1, 7, 7, 7); g0.deleteAttribute("uv"); g0.deleteAttribute("normal"); const g = mergeVertices(g0), p = g.getAttribute("position"), v = new THREE.Vector3(), s = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); s.copy(v).normalize().multiplyScalar(0.62); v.lerp(s, round); const n = 1 + (ridge3(v.x * 2.2 + seed * 3.7, v.y * 2.2, v.z * 2.2 + seed, 3) - 0.45) * rough * 3; p.setXYZ(i, v.x * n * w, v.y * n * h, v.z * n * d); }
  g.computeVertexNormals(); return g;
};
/** a little fir: three skirts and a trunk, with the light and the dark painted in */
const firGeo = () => {
  const parts: THREE.BufferGeometry[] = [], paint = (g: THREE.BufferGeometry, lo: string, hi: string, y0: number, y1: number) => { const q = g.index ? g.toNonIndexed() : g, p = q.getAttribute("position"), c = new Float32Array(p.count * 3), a = new THREE.Color(lo), b = new THREE.Color(hi), m = new THREE.Color(); for (let i = 0; i < p.count; i++) { m.copy(a).lerp(b, clamp01((p.getY(i) - y0) / (y1 - y0))); c.set([m.r, m.g, m.b], i * 3); } q.setAttribute("color", new THREE.BufferAttribute(c, 3)); q.deleteAttribute("uv"); q.computeVertexNormals(); return q; };
  parts.push(paint(new THREE.CylinderGeometry(0.05, 0.07, 0.3, 5).translate(0, 0.1, 0), "#3a281c", "#4a3424", 0, 0.3));
  for (const [y, r, h] of [[0.42, 0.34, 0.46], [0.66, 0.27, 0.42], [0.88, 0.18, 0.38]]) parts.push(paint(new THREE.ConeGeometry(r, h, 7).translate(0, y, 0), "#dfe6df", "#ffffff", y - h / 2, y + h / 2));
  return mergeGeometries(parts)!;
};
export const firs = (n: number) => { const m = new THREE.MeshStandardMaterial({ color: "#ffffff", vertexColors: true, roughness: 0.92, flatShading: true }), im = new THREE.InstancedMesh(firGeo(), m, n); im.castShadow = true; im.frustumCulled = false; return im; };
const GREENS = ["#2c5a46", "#35684c", "#264d40", "#3f7350", "#5a7a48", "#24483c"], AUTUMN = ["#b8652e", "#c98a34", "#8f4a2c"];

// ---------------------------------------------------------------- what a face is made of
type Face = { lid: number; low: number; slant: number; brow: number; browY: number; open: number; wide: number; curve: number; ears: number; pupil: number; glow: number; puff: number };
const F0: Face = { lid: 0.1, low: 0, slant: 0, brow: 0, browY: 0, open: 0, wide: 1, curve: 0, ears: 0, pupil: 0.7, glow: 0.4, puff: 0 };
export const MOUNTAIN_FACES: Record<string, Face> = {
  asleep: { ...F0, lid: 1, low: 1, brow: 0.1, curve: -0.15, glow: 0 },            // a mountain like any other
  furious: { ...F0, lid: 0.3, low: 0.35, slant: 1, brow: -1, browY: -2.4, curve: -1, wide: 1.06, ears: 0.6, pupil: 0, glow: 1 },
  roar: { ...F0, lid: 0.24, low: 0.45, slant: 1, brow: -1, browY: -1.6, open: 0.78, wide: 1.34, curve: -0.6, ears: 1, pupil: 0, glow: 1.15 },
  stare: { ...F0, lid: 0.2, low: 0.2, slant: 0.5, brow: -0.5, curve: -0.6, pupil: 0.15, glow: 0.8 },
  tired: { ...F0, lid: 0.52, low: 0.2, slant: -0.5, brow: 0.9, browY: 0.5, curve: -0.7, wide: 0.85, ears: -0.35, pupil: 0.75, glow: 0.35 },
  puzzled: { ...F0, lid: 0.05, low: 0, brow: 0.5, browY: 2.6, open: 0.07, wide: 0.45, pupil: 0.85, glow: 0.35 },
  fight: { ...F0, lid: 0.34, low: 0.6, slant: -0.4, brow: 0.5, browY: -1.2, curve: -0.9, wide: 0.7, ears: 0.2, pupil: 0.5, glow: 0.45, puff: 1 },
  yawn: { ...F0, lid: 1, low: 1, slant: -0.7, brow: 1, browY: 3.2, open: 1.22, wide: 1.06, curve: 0, ears: 0.75, glow: 0 },
  sleepy: { ...F0, lid: 0.72, low: 0.25, slant: -0.6, brow: 0.7, curve: 0.5, wide: 0.8, ears: -0.5, pupil: 1, glow: 0.22 },
  content: { ...F0, lid: 1, low: 1, slant: -0.5, brow: 0.6, browY: 0.6, curve: 0.95, wide: 0.72, ears: -0.2, glow: 0 },
};
const EX = 13.5, EY = 70.5, ER = 7;      // eyes
/** radius of the mountain at height y (0 to 100), before any relief */
const PROFILE: [number, number][] = [[0, 88], [8, 76], [18, 62], [30, 49], [42, 41], [54, 37.5], [66, 36], [78, 33], [87, 27.5], [94, 18.5], [98.4, 8], [100, 0.01]];
const radius = (y: number) => { for (let i = 1; i < PROFILE.length; i++) if (y <= PROFILE[i][0]) { const [a, p] = PROFILE[i - 1], [b, q] = PROFILE[i], t = (y - a) / (b - a), s = i > 8 ? 1 - Math.pow(1 - t, 0.62) : t; return mix(p, q, i > 8 ? t * 0.35 + 0.65 * s : t); } return 0; };

const eyeTex = new Map<string, THREE.CanvasTexture>();
/** the eyeball seen from the front: tired red veins, a burning iris, a cat's pupil that opens as it calms down */
const eyeball = (pupil: number) => {
  const q = Math.round(pupil * 8), key = String(q), hit = eyeTex.get(key); if (hit) return hit;
  const S = 1024, c = document.createElement("canvas"); c.width = c.height = S; const g = c.getContext("2d")!, r = rng(17), m = S / 2, k = q / 8;
  const w = g.createRadialGradient(m, m, S * 0.16, m, m, S * 0.5); w.addColorStop(0, "#fff0d8"); w.addColorStop(0.5, "#ffc4a0"); w.addColorStop(0.85, "#e8603a"); w.addColorStop(1, "#7a1a14"); g.fillStyle = w; g.fillRect(0, 0, S, S);
  g.lineCap = "round"; for (let i = 0; i < 46; i++) { let a = r() * 6.283, R = S * 0.5; g.strokeStyle = `rgba(${190 + r() * 40},${20 + r() * 20},${16},${0.55 + r() * 0.4})`; let x = m + Math.cos(a) * R, y = m + Math.sin(a) * R; g.lineWidth = 7 + r() * 8; while (R > S * (0.27 + r() * 0.07)) { R -= 14 + r() * 16; a += (r() - 0.5) * 0.24; const nx = m + Math.cos(a) * R, ny = m + Math.sin(a) * R; g.beginPath(); g.moveTo(x, y); g.lineTo(nx, ny); g.stroke(); x = nx; y = ny; g.lineWidth = Math.max(1.6, g.lineWidth * 0.86); } }
  const R = S * 0.25, i0 = g.createRadialGradient(m, m, R * 0.15, m, m, R); i0.addColorStop(0, "#ffe27a"); i0.addColorStop(0.42, "#ff8a22"); i0.addColorStop(0.8, "#e22a10"); i0.addColorStop(1, "#5a0a0a"); g.fillStyle = i0; g.beginPath(); g.arc(m, m, R, 0, 7); g.fill();
  g.strokeStyle = "rgba(255,226,120,0.4)"; for (let i = 0; i < 70; i++) { const a = i / 70 * 6.283 + r() * 0.05; g.lineWidth = 2 + r() * 4; g.beginPath(); g.moveTo(m + Math.cos(a) * R * 0.34, m + Math.sin(a) * R * 0.34); g.lineTo(m + Math.cos(a) * R * (0.6 + r() * 0.32), m + Math.sin(a) * R * (0.6 + r() * 0.32)); g.stroke(); }
  g.strokeStyle = "#2a0608"; g.lineWidth = 16; g.beginPath(); g.arc(m, m, R, 0, 7); g.stroke();
  g.fillStyle = "#140408"; g.beginPath(); g.ellipse(m, m, R * mix(0.17, 0.72, k), R * mix(0.86, 0.76, k), 0, 0, 7); g.fill();
  g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(m - R * 0.42, m - R * 0.5, R * mix(0.13, 0.26, k), R * mix(0.17, 0.31, k), 0.4, 0, 7); g.fill(); g.globalAlpha = 0.85; g.beginPath(); g.arc(m + R * 0.4, m + R * 0.46, R * mix(0.05, 0.13, k), 0, 7); g.fill(); g.globalAlpha = 1;
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; eyeTex.set(key, t); return t;
};
const frontUV = (g: THREE.BufferGeometry, r: number) => { const p = g.getAttribute("position"), uv = g.getAttribute("uv"); for (let i = 0; i < p.count; i++) uv.setXY(i, 0.5 + p.getX(i) / (2 * r), 0.5 + p.getY(i) / (2 * r)); return g; };

/** a hand made of stones: palm, four fingers of three pieces, a thumb. Sizes in units of `s` (the palm is 1.9 wide) */
class StoneHand {
  readonly group = new THREE.Group(); private f: THREE.Group[][] = [];
  constructor(m: THREE.Material, private side: number, seed: number) {
    const add = (p: THREE.Object3D, g: THREE.BufferGeometry, y: number) => { const o = new THREE.Mesh(g, m); o.position.y = y; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; p.add(o); };
    add(this.group, lump(2.2, 2.1, 1.15, seed), 1.0); add(this.group, lump(1.5, 1.0, 1.1, seed + 9), -0.05);
    const chain = (x: number, y: number, z: number, L: number[], w: number, i: number) => { const js: THREE.Group[] = []; let p: THREE.Object3D = this.group; L.forEach((l, k) => { const j = new THREE.Group(); j.position.set(k ? 0 : x, k ? L[k - 1] * 0.94 : y, k ? 0 : z); add(j, lump(w * (1 - k * 0.1), l * 1.16, w * (0.98 - k * 0.1), seed + i * 5 + k), l / 2); p.add(j); p = j; js.push(j); }); this.f.push(js); };
    for (let i = 0; i < 4; i++) chain((0.78 - i * 0.52) * side * -1, 1.85 - Math.abs(i - 1.2) * 0.1, 0.05, [[0.95, 0.78, 0.6], [1.05, 0.88, 0.66], [0.98, 0.82, 0.62], [0.8, 0.62, 0.5]][i], 0.56 - (i === 3 ? 0.08 : 0), i);
    chain(1.02 * side * -1, 0.5, 0.3, [0.95, 0.8], 0.66, 5);
  }
  /** wrist, direction of the fingers, direction the palm looks, size, how closed (0 open .. 1 fist) */
  set(w: THREE.Vector3, dir: THREE.Vector3, look: THREE.Vector3, s: number, curl: number) {
    const D = dir.clone().normalize(), N = look.clone().addScaledVector(D, -look.dot(D)).normalize(), X = new THREE.Vector3().crossVectors(D, N);
    this.group.position.copy(w); this.group.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, D, N)); this.group.scale.setScalar(s);
    for (let i = 0; i < 4; i++) this.f[i].forEach((j, k) => j.rotation.set(curl * [0.95, 1.25, 0.95][k], 0, k ? 0 : (0.14 - i * 0.1) * this.side * (1 - curl)));
    this.f[4].forEach((j, k) => j.rotation.set(k ? curl * 0.9 : 0.35 + curl * 0.75, 0, (k ? 0.1 : 0.85 - curl * 0.45) * this.side));
  }
}

const COLS = 301, ROWS = 206;
export const addMountain = (vfx: Registry<VfxBuilder>) => {
  // ---------------------------------------------------------------- mountain
  // It is 100 units tall and faces +Z; its eyes are at y 70, the ledge of its nose at y 61.5 (somebody stands there: see `noseAt` in historia_kit.py).
  // keys: [{ f, pos, scale, turn, pitch, yaw, roll (degrees, head), look [x, y] (-1..1), cross (0..1, cross-eyed), wob (trembling mouth), breath, + any channel of a face, R, L (wrists), dirR, palmR, curlR... }],
  // faces: [{ f, v, dur (6) }] names in MOUNTAIN_FACES, blink [f...], night (true), trees (true), light (red light of the eyes, 40), throat (colour of the light in its mouth), dust (bits falling from the lip)
  vfx.add("mountain", (p, seed) => {
    const keys = (p.keys ?? [{ f: 0, pos: p.pos ?? [0, 0, -160], scale: p.scale ?? 2 }]) as K[], faces = (p.faces ?? [{ f: 0, v: "asleep" }]) as { f: number; v: string; dur?: number }[], g = new THREE.Group(), head = new THREE.Group(), night = p.night !== false;
    for (const q of faces) if (!MOUNTAIN_FACES[q.v]) throw new Error(`mountain: unknown face "${q.v}". Known: ${Object.keys(MOUNTAIN_FACES).join(", ")}`);
    const n = COLS * ROWS, pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 3), bx = new Float32Array(n), by = new Float32Array(n), bz = new Float32Array(n), front = new Float32Array(n), stat = new Float32Array(n), base = new Float32Array(n * 3), kk = new Float32Array(n);
    const rock = new THREE.Color(p.rock ?? "#8d8590"), rock2 = new THREE.Color("#6c6276"), moss = new THREE.Color("#58714a"), snow = new THREE.Color("#e6eefc"), bagC = new THREE.Color("#63508a"), inC = new THREE.Color("#8a2f3c"), deepC = new THREE.Color("#12040a"), c = new THREE.Color();
    const noseH = (x: number, y: number) => { // bridge, then a ball with a flat top to stand on
      const t = clamp01((76 - y) / 14), br = y > 50 ? (0.6 + 5.4 * t) * Math.exp(-Math.pow(x / (3 + 2.4 * t), 4)) * sm(50, 56, y) : 0, e = Math.pow(Math.abs(x) / 8.2, 2.6) + Math.pow(Math.max(0, 57 - y) / 5.2, 2.4); const ball = e < 1 && y < 62.4 ? 10.5 * Math.pow(1 - e, 0.42) * sm(62.4, 61.2, y) : 0;
      return br + ball - 2.6 * Math.exp(-(Math.pow((Math.abs(x) - 3.4) / 1.5, 2) + Math.pow((y - 53.6) / 1.2, 2)));
    };
    const sculpt = (x: number, y: number) => { const ax = Math.abs(x) - EX, s = Math.pow((ax * ax) / 74 + ((y - EY) * (y - EY)) / 62, 2); return -8.2 * Math.exp(-s) + 3.4 * Math.exp(-(Math.pow((Math.abs(x) - 23) / 8, 2) + Math.pow((y - 57) / 7, 2))) + noseH(x, y); };
    for (let j = 0; j < ROWS; j++) {
      const v = j / (ROWS - 1), y = v < 0.17 ? (v / 0.17) * 24 : v < 0.9 ? 24 + ((v - 0.17) / 0.73) * 64 : 88 + ((v - 0.9) / 0.1) * 12, R = radius(y);
      for (let i = 0; i < COLS; i++) {
        const s = (i / (COLS - 1)) * 2 - 1, q = Math.abs(s), a = Math.PI * Math.sign(s) * (0.4 * q + 0.6 * Math.pow(q, 2.7)), k = j * COLS + i, ca = Math.cos(a), sa = Math.sin(a), fr = sm(0.2, 0.72, ca) * sm(8, 19, y);
        const crag = (ridge3(sa * R * 0.055 + 3, y * 0.045, ca * R * 0.055 + seed * 0 + 1.3, 5) - 0.42), fine = fbm3(sa * R * 0.22, y * 0.3, ca * R * 0.22 + 9, 3) - 0.5, amp = mix(13 * sm(100, 20, y) + 2.5, 1.5, fr), strata = Math.sin(y * 1.25 + fbm3(sa * 3, y * 0.1, ca * 3, 2) * 9) * mix(0.5, 0.22, fr);
        const r = Math.max(0.01, R + (R > 1 ? crag * amp * 1.5 + fine * mix(2.4, 0.9, fr) + strata : 0));
        const top = sm(84, 97, y) * (ridge3(sa * R * 0.09 + 11, 4.2, ca * R * 0.09 + 6, 4) - 0.28) * 17; bx[k] = sa * r; by[k] = y + top; bz[k] = ca * r - top * 0.25; front[k] = fr; stat[k] = sculpt(sa * r, y) * fr; kk[k] = sm(16, 40, y);
        const val = 0.78 + crag * 0.75 + fine * 0.35 + strata * 0.14; c.copy(rock2).lerp(rock, clamp01(0.45 + fine * 1.4 + crag)); c.multiplyScalar(val);
        c.lerp(moss, sm(40, 14, y + fine * 26) * 0.85 * (1 - fr * 0.7)); c.lerp(snow, sm(86, 91.5, y + fine * 9 + crag * 6) * 0.95);
        const so = Math.exp(-Math.pow(Math.pow(Math.abs(bx[k]) - EX, 2) / 78 + Math.pow(y - EY, 2) / 66, 2)) * fr; c.multiplyScalar(1 - 0.5 * so); base.set([c.r, c.g, c.b], k * 3);
      }
    }
    const idx: number[] = []; for (let j = 0; j < ROWS - 1; j++) for (let i = 0; i < COLS - 1; i++) { const a = j * COLS + i; idx.push(a, a + 1, a + COLS, a + 1, a + COLS + 1, a + COLS); }
    const geo = new THREE.BufferGeometry(); geo.setIndex(idx); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setAttribute("normal", new THREE.BufferAttribute(nor, 3)); geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
    const stone = (o: { color?: string; vc?: boolean; zoom?: number } = {}) => { const m = surface("rock", o.color ?? "#ffffff", { zoom: o.zoom ?? p.grain ?? 0.16, snow: 0 }); m.vertexColors = !!o.vc; m.roughness = 0.94; return m; };
    const bodyM = stone({ vc: true }), body = new THREE.Mesh(geo, bodyM); body.frustumCulled = false; body.castShadow = body.receiveShadow = true; bodyM.side = THREE.DoubleSide; g.add(body, head);
    const put = (o: THREE.Object3D, parent: THREE.Object3D = head) => { o.traverse((q) => { q.frustumCulled = false; const m = q as THREE.Mesh; if (m.isMesh) m.castShadow = m.receiveShadow = true; }); parent.add(o); return o; };
    // two peaks that are also two ears
    const ears = [-1, 1].map((s) => {
      const e = new THREE.Group(), q = new THREE.ConeGeometry(15.5, 37, 56, 34, true), k = q.getAttribute("position"), cc = new Float32Array(k.count * 3);
      for (let i = 0; i < k.count; i++) { let x = k.getX(i), y = k.getY(i) + 18.5, z = k.getZ(i); const u = y / 37, cr = ridge3(x * 0.11 + s * 5, y * 0.09, z * 0.11, 4) - 0.42, f = 1 + cr * 0.75 * (1 - u * 0.4); x *= f; z *= f * 0.72; const inner = Math.exp(-(Math.pow(x / (7.6 * (1.02 - u)), 2) + Math.pow((u - 0.36) / 0.3, 2))) * (z > 0 ? 1 : 0); z -= inner * 6.4; x += s * u * u * 3.4; k.setXYZ(i, x, y - 3, z);
        c.copy(rock2).lerp(rock, clamp01(0.5 + cr)).multiplyScalar(0.8 + cr * 0.7); c.lerp(new THREE.Color("#a8687a"), inner * 0.75); c.lerp(snow, sm(0.52, 0.68, u + cr * 0.35) * 0.95 * (1 - inner * 0.6)); cc.set([c.r, c.g, c.b], i * 3); }
      q.setAttribute("color", new THREE.BufferAttribute(cc, 3)); q.computeVertexNormals(); const m = stone({ vc: true }); m.side = THREE.DoubleSide; e.add(new THREE.Mesh(q, m)); e.position.set(s * 20.5, 84, -5); put(e); return e;
    });
    // eyes
    const eyeM = [0, 1].map(() => new THREE.MeshBasicMaterial({ fog: false })), lidM = stone({ color: "#6a5c80", zoom: 0.3 }), eyes: THREE.Group[] = [], up: THREE.Group[] = [], low: THREE.Group[] = [], halos: THREE.Mesh[] = [];
    [-1, 1].forEach((s, i) => {
      const e = new THREE.Group(), z = Math.sqrt(36 * 36 - EX * EX) - 8.6; e.position.set(s * EX, EY, z); e.rotation.y = s * 0.2; const b = new THREE.Mesh(frontUV(new THREE.SphereGeometry(ER, 48, 32), ER), eyeM[i]), ball = new THREE.Group(); ball.add(b); e.add(ball); eyes.push(ball);
      for (const [list, t0] of [[up, 0], [low, Math.PI / 2]] as const) { const l = new THREE.Group(), sh = new THREE.SphereGeometry(ER * 1.085, 48, 20, 0, Math.PI * 2, t0, Math.PI / 2), k = sh.getAttribute("position"); for (let q = 0; q < k.count; q++) { const w = 1 + (fbm3(k.getX(q) * 0.7 + s * 9, k.getY(q) * 0.7, k.getZ(q) * 0.7, 3) - 0.5) * 0.1; k.setXYZ(q, k.getX(q) * w, k.getY(q) * w, k.getZ(q) * w); } sh.computeVertexNormals(); const lm = new THREE.Mesh(sh, lidM), rim = new THREE.Mesh(new THREE.TorusGeometry(ER * 1.075, 0.42, 10, 60), lidM); rim.rotation.x = Math.PI / 2; l.add(lm, rim); e.add(l); list.push(l); }
      put(e); b.castShadow = false; const h = new THREE.Mesh(new THREE.PlaneGeometry(64, 64), glowQuad("#ff2a14", 0.3, 2.8)); h.position.set(s * EX, EY, z + 9); h.renderOrder = 4; h.frustumCulled = false; head.add(h); halos.push(h);
    });
    const lamp = new THREE.PointLight("#ff4a22", 0, 0, 1.5); lamp.position.set(0, 67, 78); head.add(lamp);
    // teeth, tongue, the light at the bottom of the throat
    const toothM = stone({ color: "#d9cdb2", zoom: 0.5 }), teeth = Array.from({ length: 17 }, (_, i) => put(new THREE.Mesh(lump(2.1 + hash01(i, 3) * 0.7, 3.4 + hash01(i, 4) * 1.6, 2, i + 40, 0.3, 0.12), toothM)) as THREE.Mesh), tongue = put(new THREE.Mesh(lump(1, 1, 1, 71, 0.8, 0.05), new THREE.MeshStandardMaterial({ color: "#b8586c", roughness: 0.6 }))) as THREE.Mesh, uv = put(new THREE.Mesh(lump(1.5, 4.6, 1.5, 77, 0.7), new THREE.MeshStandardMaterial({ color: "#a84a5e", roughness: 0.6 }))) as THREE.Mesh;
    const thM = glowQuad(p.throat ?? "#ff6a2a", 0.9, 1.5), th = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), thM), thL = new THREE.PointLight(p.throat ?? "#ff6a2a", 0, 0, 1.4); th.renderOrder = 3; th.frustumCulled = false; head.add(th, thL);
    // woods: on the slopes, and the brows
    const r = rng(seed + 11), O = new THREE.Object3D(), NB = 26, slope = p.trees === false ? null : firs(p.pines ?? 620), brows = firs(NB * 2);
    if (slope) { for (let i = 0; i < slope.count; i++) { const y = 1 + Math.pow(r(), 1.3) * 38, back = y > 22, a = back ? Math.PI * (0.42 + r() * 1.16) : r() * 6.283, s = Math.sin(a), q = Math.cos(a); const j = Math.min(ROWS - 1, Math.round((y < 24 ? (y / 24) * 0.17 : 0.17 + ((y - 24) / 64) * 0.73) * (ROWS - 1))); let bi = 0, bd = 9; for (let k = 0; k < COLS; k += 2) { const o = j * COLS + k, d = Math.abs(Math.atan2(bx[o], bz[o]) - Math.atan2(s, q)); if (d < bd) { bd = d; bi = o; } } O.position.set(bx[bi] * 0.99, by[bi] - 0.4, bz[bi] * 0.99); O.rotation.set((r() - 0.5) * 0.14, r() * 6, (r() - 0.5) * 0.14); O.scale.setScalar((p.pine ?? 4.4) * (0.65 + r() * 0.7)); O.updateMatrix(); slope.setMatrixAt(i, O.matrix); slope.setColorAt(i, c.set(r() < (p.autumn ?? 0.16) ? AUTUMN[i % 3] : GREENS[i % 6]).multiplyScalar(0.9 + r() * 0.3)); } g.add(slope); }
    const bt = Array.from({ length: NB * 2 }, (_, i) => ({ s: i < NB ? -1 : 1, u: ((i % NB) + r() * 0.7) / NB, d: (i % 3) - 1 + (r() - 0.5) * 0.8, h: 4.2 + r() * 2.6, t: r() })); bt.forEach((q, i) => brows.setColorAt(i, c.set(GREENS[i % 6]).multiplyScalar(0.8 + q.t * 0.3))); head.add(brows);
    // hands
    const hasHands = keys.some((k) => k.R || k.L), handM = stone({ color: p.handColor ?? "#8d8590", zoom: 0.5 }), hands = hasHands ? [new StoneHand(handM, 1, 3), new StoneHand(handM, -1, 5)] : [], arm = hands.map((h, i) => { g.add(h.group); return Array.from({ length: 6 }, (_, k) => { const m = new THREE.Mesh(lump(1, 1, 1, 90 + i * 9 + k, 0.5), handM); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; g.add(m); return m; }); });
    const face = (f: number) => { let cur: Face = { ...MOUNTAIN_FACES[faces[0].v] }; for (const q of faces.slice(1)) { if (q.f > f) break; const u = ease("smooth", clamp01((f - q.f) / (q.dur ?? 6))), T = MOUNTAIN_FACES[q.v]; const o = {} as Face; for (const k of Object.keys(cur) as (keyof Face)[]) o[k] = mix(cur[k], T[k], u); cur = o; } for (const k of Object.keys(cur) as (keyof Face)[]) cur[k] = num(keys, k, f, cur[k]); return cur; };
    const E = new THREE.Euler(), Q = new THREE.Quaternion(), M = new THREE.Matrix4(), PV = 27, L = new THREE.Vector3(), A = new THREE.Vector3();
    return { object: g, update: (f, camera) => {
      const t = f / 30, F = face(f), wob = num(keys, "wob", f, 0), br = Math.sin(t * (p.rate ?? 1.1)) * num(keys, "breath", f, 0.5); vec(keys, "pos", f, [0, 0, -160], g.position); g.scale.setScalar(num(keys, "scale", f, 2)); g.rotation.set(0, num(keys, "turn", f, 0) * Math.PI / 180, num(keys, "lay", f, 0) * Math.PI / 180);
      E.set((num(keys, "pitch", f, 0) + br * 0.8) * Math.PI / 180, num(keys, "yaw", f, 0) * Math.PI / 180, num(keys, "roll", f, 0) * Math.PI / 180, "YXZ"); Q.setFromEuler(E); M.makeRotationFromQuaternion(Q); const e = M.elements; head.quaternion.copy(Q); head.position.set(0, PV, 0).sub(A.set(0, PV, 0).applyQuaternion(Q)); head.position.y += br * 0.35;
      // mouth
      const o = F.open * 11.5, w = 12.4 * F.wide, yc = 44.2 - o * 0.56, D = Math.min(24, 2.2 + o * 2.3), cu = F.curve * 3.0, chin = 30.5 - o * 1.05, Yc = (x: number) => yc + cu * Math.min(1.3, (x / w) * (x / w)) - cu * 0.35 + wob * 0.75 * Math.sin((x / w) * 8.5 + f * 1.25) * Math.cos(x * 0.9 - f * 0.9), Hh = (x: number) => { const u = x / w; return Math.abs(u) < 1 ? (o + 0.42) * Math.pow(1 - u * u, 0.56) : 0; };
      const bIn = 79 + F.browY + F.brow * 4.4, bOut = 81 + F.browY * 0.5 - F.brow * 4.2, By = (x: number) => { const u = clamp01((Math.abs(x) - 3) / 23); return mix(bIn, bOut, u) + Math.sin(u * Math.PI) * 1.7; }, bw = (x: number) => sm(1, 4.5, Math.abs(x)) * sm(29, 23, Math.abs(x));
      const dyn = (x: number, y: number): number => {
        let d = 5.6 * Math.exp(-Math.pow((y - By(x)) / 3.1, 2)) * bw(x); const ax = Math.abs(x) - EX, bag = p.bags ?? 1;
        if (y > 50 && y < 66 && Math.abs(ax) < 10) { const u = Math.pow(1 - (ax * ax) / 100, 0.55), y1 = 64.8 - 0.012 * ax * ax * -1, a1 = clamp01((y1 - y) / 6.2), b1 = sm(57.2, 58.6, y - 0.03 * ax * ax); d += bag * 4.4 * u * Math.pow(a1, 0.8) * b1; const v2 = Math.abs(ax) < 7.6 ? Math.pow(1 - (ax * ax) / 58, 0.6) : 0; d += bag * 2.7 * v2 * clamp01((58.2 - y) / 3) * sm(53.4, 54.6, y - 0.03 * ax * ax); }
        d += 4.6 * Math.exp(-(Math.pow(x / 12, 2) + Math.pow((y - chin) / 5.6, 2))); if (F.puff) d += F.puff * 4.2 * Math.exp(-(Math.pow((Math.abs(x) - 17) / 7, 2) + Math.pow((y - 46) / 7, 2)));
        if (Math.abs(x) < w + 5 && y > yc - o - 8 && y < yc + o + 8) { const ed = Math.abs(x) < w ? Math.abs(y - Yc(x)) - Hh(x) : Math.hypot(Math.abs(x) - w, y - Yc(x)) + 0.1; d += 2.5 * Math.exp(-Math.pow((ed - 1.5) / 1.7, 2)) * (Math.abs(x) < w ? 1 : 0.8); if (ed < 0.5) d -= D * sm(0.5, -Math.min(2.2, 0.35 + o * 0.35), ed); }
        return d;
      };
      for (let k = 0; k < n; k++) {
        const fr = front[k]; let x = bx[k], y = by[k], z = bz[k], cr = base[k * 3], cg = base[k * 3 + 1], cb = base[k * 3 + 2];
        if (fr > 0.01) {
          z += stat[k] + dyn(x, y) * fr;
          if (Math.abs(x) < w && y > yc - o - 3 && y < yc + o + 3) { const ed = Math.abs(y - Yc(x)) - Hh(x), q = sm(0.35, -0.9, ed) * Math.min(1, 0.55 + o * 0.2), dd = sm(-0.5, -4.5, ed); cr = mix(cr, mix(inC.r * 0.75, deepC.r, dd), q); cg = mix(cg, mix(inC.g * 0.75, deepC.g, dd), q); cb = mix(cb, mix(inC.b * 0.75, deepC.b, dd), q); }
          const ax = Math.abs(x) - EX; if (y > 52 && y < 66 && Math.abs(ax) < 11) { const q = 0.72 * fr * sm(11, 8, Math.abs(ax)) * sm(52.5, 55, y) * sm(66, 64, y), ln = 1 - 0.45 * Math.exp(-Math.pow((y - 57.5 - 0.03 * ax * ax) / 0.7, 2)); cr = mix(cr, bagC.r, q) * ln; cg = mix(cg, bagC.g, q) * ln; cb = mix(cb, bagC.b, q) * ln; }
        }
        const kw = kk[k]; if (kw > 0) { const yy = y - PV, rx = e[0] * x + e[4] * yy + e[8] * z, ry = e[1] * x + e[5] * yy + e[9] * z + PV + br * 0.35, rz = e[2] * x + e[6] * yy + e[10] * z; x += (rx - x) * kw; y += (ry - y) * kw; z += (rz - z) * kw; }
        pos[k * 3] = x; pos[k * 3 + 1] = y; pos[k * 3 + 2] = z; col[k * 3] = cr; col[k * 3 + 1] = cg; col[k * 3 + 2] = cb;
      }
      for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) { const a = (j * COLS + Math.max(0, i - 1)) * 3, b = (j * COLS + Math.min(COLS - 1, i + 1)) * 3, d = (Math.max(0, j - 1) * COLS + i) * 3, u = (Math.min(ROWS - 1, j + 1) * COLS + i) * 3, ax = pos[b] - pos[a], ay = pos[b + 1] - pos[a + 1], az = pos[b + 2] - pos[a + 2], bx2 = pos[u] - pos[d], by2 = pos[u + 1] - pos[d + 1], bz2 = pos[u + 2] - pos[d + 2]; let nx = ay * bz2 - az * by2, ny = az * bx2 - ax * bz2, nz = ax * by2 - ay * bx2; const l = Math.hypot(nx, ny, nz) || 1, k = (j * COLS + i) * 3; nor[k] = nx / l; nor[k + 1] = ny / l; nor[k + 2] = nz / l; }
      for (const q of ["position", "normal", "color"]) geo.getAttribute(q).needsUpdate = true;
      const z0 = (x: number, y: number) => Math.sqrt(Math.max(4, radius(y) ** 2 - x * x)), surf = (x: number, y: number) => z0(x, y) + sculpt(x, y) + dyn(x, y);
      // eyes and lids
      const bl = ((p.blink ?? []) as number[]).reduce((q, b) => Math.max(q, 1 - Math.min(1, Math.abs(f - b - 3) / 3.2)), 0), lid = Math.max(F.lid, bl), lw = Math.max(F.low, bl * 0.8); vec(keys, "look", f, [0, 0, 0], L); const tex = eyeball(F.pupil);
      [-1, 1].forEach((s, i) => { eyes[i].rotation.set(-L.y * 0.5, L.x * 0.55 - s * num(keys, "cross", f, 0) * 0.62, 0); up[i].rotation.set(mix(-64, 22, lid) * Math.PI / 180, 0, -s * F.slant * 0.24 * (1 - lid * 0.4)); low[i].rotation.set(mix(58, 21, lw) * Math.PI / 180, 0, s * F.slant * 0.06); eyeM[i].map = tex; eyeM[i].color.setRGB(0.42 + F.glow * 0.62, 0.42 + F.glow * 0.16, 0.42 + F.glow * 0.02); eyeM[i].needsUpdate = eyeM[i].map !== tex; ears[i].rotation.set(-F.ears * 0.5 + Math.sin(t * 1.7 + i) * 0.015, -s * F.ears * 0.35, -s * (0.1 + (F.ears > 0 ? F.ears * 0.42 : -F.ears * 0.6)) + (i ? 1 : -1) * Math.sin(t * 0.9) * 0.01); const hm = halos[i].material as THREE.ShaderMaterial; hm.uniforms.uK.value = F.glow * (1 - lid) * (night ? 1 : 0.2) * (0.92 + 0.08 * Math.sin(f * 0.6)); if (camera) halos[i].quaternion.copy(camera.quaternion).premultiply(g.getWorldQuaternion(new THREE.Quaternion()).multiply(Q).invert()); });
      lamp.intensity = (p.light ?? 40) * 1000 * F.glow * (1 - lid * 0.9) * (night ? 1 : 0) * Math.pow(num(keys, "scale", f, 2) / 2, 1.5) * 0.02;
      // what is inside the mouth
      const vis = clamp01((F.open - 0.1) / 0.16); teeth.forEach((m, i) => { const top = i < 9, k = top ? 9 : 8, x = (((top ? i : i - 9) + 0.5) / k * 2 - 1) * w * 0.84, h = Hh(x), y = Yc(x) + (top ? 1 : -1) * Math.max(0.3, h - 1.1); m.visible = vis > 0.02; m.position.set(x, y, z0(x, y) - 1.7 - Math.min(2, o * 0.2)); m.rotation.set(0, x * 0.022, (hash01(i, 8) - 0.5) * 0.16); m.scale.set(w * 0.081, vis * (0.55 + 0.5 * F.open), 1); });
      tongue.visible = uv.visible = F.open > 0.2; tongue.position.set(0, yc - o + 2.4 + 1.2 * F.open, z0(0, yc) - 9.5); tongue.scale.set(w * 1.12, 3.4 + o * 0.22, 15); tongue.rotation.x = -0.12 - 0.1 * F.open; uv.position.set(0, yc + o * 0.62, z0(0, yc) - 14); uv.rotation.z = Math.sin(f * 0.5) * 0.12; uv.scale.setScalar(0.8 + 0.4 * F.open);
      const thk = num(keys, "throat", f, p.throatK ?? 0); th.visible = thk > 0.01 && F.open > 0.1; th.position.set(0, yc, z0(0, yc) - 13); th.scale.set(w * 2.6, o * 2.9, 1); thM.uniforms.uK.value = thk; thL.position.set(0, yc, z0(0, yc) - 4); thL.intensity = thk * F.open * 900;
      bt.forEach((q, i) => { const x = q.s * (3.4 + q.u * 22.5), y = By(x) + 1.4 + q.d * 1.1; O.position.set(x, y - 0.9, surf(x, y) - 0.7 + q.d * 0.4); O.rotation.set(0.5 + 0.1 * Math.sin(t * 2 + i), q.t * 6, q.s * (0.5 * F.brow - 0.12) + (q.t - 0.5) * 0.3, "ZXY"); O.scale.setScalar(q.h * (0.75 + 0.35 * Math.sin(Math.PI * clamp01(q.u + 0.15)))); O.updateMatrix(); brows.setMatrixAt(i, O.matrix); }); brows.instanceMatrix.needsUpdate = true;
      hands.forEach((h, i) => { const N = i ? "L" : "R", sd = i ? 1 : -1, W = vec(keys, N, f, [sd * 60, -20, 40], new THREE.Vector3()).clone(), d = vec(keys, "dir" + N, f, [0, -0.3, 1], new THREE.Vector3()), l = vec(keys, "palm" + N, f, [0, -1, -0.2], new THREE.Vector3()), S0 = new THREE.Vector3(sd * 46, 30, 6), mid = S0.clone().lerp(W, 0.5).add(new THREE.Vector3(sd * 14, 6, 4)), cv = new THREE.CatmullRomCurve3([S0, mid, W.clone().addScaledVector(d.clone().normalize(), -2)]), s = num(keys, "handSize", f, p.handSize ?? 8); h.set(W, d, l, s, num(keys, "curl" + N, f, 0.25)); arm[i].forEach((m, k) => { const u = (k + 0.4) / 6, q = cv.getPoint(u), ta = cv.getTangent(u); m.position.copy(q); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), ta); const th2 = mix(17, s * 1.75, u); m.scale.set(th2, cv.getLength() / 6 * 1.45, th2); }); });
    } };
  });

  // ---------------------------------------------------------------- ridgeRing: a long back of rock and woods lying round a place, tail included
  // pos [x, y, z], radius (105), from, to (degrees round the centre, 0 = +Z, growing to +X), height (40), width (46), autumn, breath
  vfx.add("ridgeRing", (p, seed) => {
    const g = new THREE.Group(), R = p.radius ?? 105, a0 = (p.from ?? 40) * Math.PI / 180, a1 = (p.to ?? 340) * Math.PI / 180, H = p.height ?? 40, W = p.width ?? 46, NA = 360, NR = 60, pos = new Float32Array(NA * NR * 3), col = new Float32Array(NA * NR * 3), c = new THREE.Color(), rock = new THREE.Color("#8d8590"), rock2 = new THREE.Color("#6c6276"), moss = new THREE.Color("#56704a"), snow = new THREE.Color("#e6eefc"), r = rng(seed + 3); g.position.set(...((p.pos ?? [0, 0, 0]) as V3));
    const tall = (u: number) => H * (0.52 + 0.48 * Math.sin(Math.PI * clamp01(u * 0.92 + 0.12))) * Math.pow(sm(1.0, 0.72, u), 0.8), wide = (u: number) => W * (0.34 + 0.66 * sm(1.02, 0.6, u)), Rr = (u: number) => R - sm(0.72, 1, u) * (p.tuck ?? 14), P = (u: number, v: number): V3 => { const a = mix(a0, a1, u), w = wide(u), q = Math.abs(v), rr = Rr(u) + v * w, x = Math.sin(a) * rr, z = Math.cos(a) * rr, n = ridge3(x * 0.035, 1.7, z * 0.035, 5) - 0.42, dome = Math.pow(Math.max(0, 1 - q * q), 0.75), spine = Math.exp(-Math.pow(v / 0.2, 2)) * (ridge3(u * 26, 2, 5, 2) - 0.2) * 6 * sm(1, 0.7, u); return [x, tall(u) * dome * (1 + n * 0.85) + spine * dome - 0.6, z]; };
    for (let i = 0; i < NA; i++) for (let j = 0; j < NR; j++) { const u = i / (NA - 1), v = (j / (NR - 1)) * 2 - 1, q = P(u, v), k = (i * NR + j) * 3, f = fbm3(q[0] * 0.09, 3, q[2] * 0.09, 3) - 0.5; pos.set(q, k); c.copy(rock2).lerp(rock, clamp01(0.5 + f * 1.6)).multiplyScalar(0.95 + f * 0.6); c.lerp(moss, sm(0.62, 0.2, q[1] / H + f * 0.4) * 0.9); c.lerp(snow, sm(0.8, 0.94, q[1] / H + f * 0.3)); col.set([c.r, c.g, c.b], k); }
    const idx: number[] = []; for (let i = 0; i < NA - 1; i++) for (let j = 0; j < NR - 1; j++) { const a = i * NR + j; idx.push(a, a + 1, a + NR, a + 1, a + NR + 1, a + NR); } const geo = new THREE.BufferGeometry(); geo.setIndex(idx); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setAttribute("color", new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals();
    const m = surface("rock", "#ffffff", { zoom: 0.16, snow: 0 }); m.vertexColors = true; m.side = THREE.DoubleSide; const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; g.add(o);
    const T = firs(p.pines ?? 900), O = new THREE.Object3D(); for (let i = 0; i < T.count; i++) { const v = (r() < 0.5 ? -1 : 1) * (0.25 + r() * 0.72), q = P(r() * 0.97, v); O.position.set(q[0], q[1] - 0.3, q[2]); O.rotation.y = r() * 6; O.scale.setScalar((p.pine ?? 7) * (0.6 + r() * 0.7)); O.updateMatrix(); T.setMatrixAt(i, O.matrix); T.setColorAt(i, c.set(r() < (p.autumn ?? 0.16) ? AUTUMN[i % 3] : GREENS[i % 6])); } g.add(T);
    return { object: g, update: (f) => { g.scale.set(1, 1 + 0.03 * Math.sin(f / 30 * 1.1), 1); } };
  });

  // ---------------------------------------------------------------- skyPuffs: round clouds. items: [{ keys: [{ f, pos, size, stretch (along the way it moves), show }], seed }], color, shade, gain
  vfx.add("skyPuffs", (p, seed) => {
    const g = new THREE.Group(), M = new THREE.MeshStandardMaterial({ color: p.color ?? "#c9c4ea", roughness: 1, emissive: p.shade ?? "#3a3470", emissiveIntensity: p.gain ?? 0.6, fog: false });
    const L = ((p.items ?? []) as { keys: K[]; seed?: number }[]).map((it, i) => { const q = new THREE.Group(), r = rng((it.seed ?? i) * 13 + seed); for (let k = 0; k < 15; k++) { const u = (k / 14) * 2 - 1, s = (0.5 + 0.36 * r()) * (1 - 0.5 * u * u), o = new THREE.Mesh(new THREE.IcosahedronGeometry(s, 3), M); o.position.set(u * 1.55, Math.abs(r()) * 0.42 * (1 - u * u) - 0.05, (r() - 0.5) * 0.7); o.scale.y = 0.86; q.add(o); } q.traverse((o) => { o.frustumCulled = false; }); g.add(q); return { it, q }; }), a = new THREE.Vector3(), b = new THREE.Vector3(), X = new THREE.Vector3(1, 0, 0);
    return { object: g, update: (f) => { for (const { it, q } of L) { vec(it.keys, "pos", f, [0, 60, -100], a); vec(it.keys, "pos", f + 1, [0, 60, -100], b); const s = num(it.keys, "size", f, 6), st = num(it.keys, "stretch", f, 0); q.visible = num(it.keys, "show", f, 1) > 0.01 && s > 0.02; q.position.copy(a); b.sub(a); if (st > 0.02 && b.lengthSq() > 1e-5) q.quaternion.setFromUnitVectors(X, b.normalize()); else q.quaternion.identity(); q.scale.set(s * (1 + st), s / Math.sqrt(1 + st), s / Math.sqrt(1 + st)); } } };
  });

  // ---------------------------------------------------------------- heldHouse: a cottage of the vale that moves. keys: [{ f, pos, rx, ry, rz, scale }], house: options of `cottage`, earth (true: torn ground under it),
  // balcony (true: a little balcony at the front, floor at y 5.2), people [{ def, pos, yaw, clip, faces, talk }] who move with the house
  vfx.add("heldHouse", (p, seed) => {
    const g = new THREE.Group(), h = at(g, 0, 0), keys = (p.keys ?? [{ f: 0, pos: [0, 0, 0] }]) as K[]; h.userData.merge = true; cottage(h, { seed: 4, w: 11, d: 10, h: 9.4, kind: "plaster", wall: "#e8c37a", roof: "#3f6f78", door: "#3a6ab0", dark: 0, ...(p.house ?? {}) }); if (p.snowy !== true) thaw(h);
    if (p.earth !== false) { const soil = surface("rock", "#6a4c3a", { zoom: 0.7, snow: 0 }), r = rng(seed); for (let i = 0; i < 16; i++) { const x = (r() - 0.5) * 11, z = (r() - 0.5) * 10, s = 2.6 + r() * 2.6, m = new THREE.Mesh(lump(s, s * (0.8 + r() * 0.9), s, i, 0.5, 0.2), soil); m.position.set(x, -0.9 - r() * 1.5 * (1 - Math.hypot(x, z) / 9), z); m.castShadow = true; h.add(m); } }
    if (p.balcony) { const b = at(g, 2.6, 5.0), wd = surface("plank", "#7a5236", { zoom: 1.4, snow: 0 }), wv = surface("plank", "#6a4630", { zoom: 1.6, turn: true, snow: 0 }), bx = (s: V3, q: V3, m: THREE.Material) => { const o = new THREE.Mesh(new THREE.BoxGeometry(...s), m); o.position.set(q[0], q[1] + s[1] / 2, q[2]); o.castShadow = o.receiveShadow = true; b.add(o); }; b.userData.merge = true; bx([5.4, 0.4, 2.8], [0, 4.9, 1.5], wd); for (const s of [-1, 1]) { bx([0.24, 0.24, 2.7], [s * 2.55, 7.3, 1.5], wd); bx([0.4, 1.9, 0.4], [s * 2.2, 3.1, 0.5], wv); for (let i = 0; i < 4; i++) bx([0.2, 2.2, 0.2], [s * 2.55, 5.2, 0.5 + i * 0.7], wv); } bx([5.4, 0.28, 0.32], [0, 7.3, 2.8], wd); for (let i = 0; i < 9; i++) bx([0.22, 2.2, 0.22], [-2.5 + i * 0.625, 5.2, 2.8], wv); }
    const folk = ((p.people ?? []) as Record<string, any>[]).map((q, i) => { const fs = (q.faces ?? [{ f: 0, v: "worried" }]) as { f: number; v: string }[], a = new Avatar(q.def, fs[0].v), o = (q.pos ?? [0, 5.3, 0]) as V3; a.root.position.set(...o); a.root.rotation.y = (q.yaw ?? 0) * Math.PI / 180; g.add(a.root); return { a, q, fs, i }; });
    return { object: g, update: (f) => { for (const { a, q, fs, i } of folk) { a.setPose(evalClip(q.clip ?? "rest", f + (q.phase ?? 0))); const k = Math.ceil(f), t = ((q.talk ?? []) as [number, number][]).find(([x, y]) => k >= x && k < y); a.setExpression(evalStep(fs, k), t ? { mouth: (["bigD", "smallD", "o", "smallD"] as const)[Math.floor((k - t[0]) / 3) % 4] } : (k + i * 31) % 84 < 3 ? { blink: true } : undefined); } vec(keys, "pos", f, [0, 0, 0], g.position); g.rotation.set(num(keys, "rx", f, 0) * Math.PI / 180, num(keys, "ry", f, 0) * Math.PI / 180, num(keys, "rz", f, 0) * Math.PI / 180); g.scale.setScalar(num(keys, "scale", f, 1)); } };
  });

  // ---------------------------------------------------------------- snore: letters that float up from pos. every (22 frames), life (54), size (1), color, drift [x, y, z], bubble (radius of a sleep bubble, 0), start
  vfx.add("snore", (p, seed) => {
    const g = new THREE.Group(), S = 128, c = document.createElement("canvas"); c.width = c.height = S; const q = c.getContext("2d")!; q.font = "900 116px Arial, sans-serif"; q.textAlign = "center"; q.textBaseline = "middle"; q.lineJoin = "round"; q.lineWidth = 16; q.strokeStyle = "#2a2454"; q.strokeText("Z", S / 2, S / 2 + 6); q.fillStyle = "#ffffff"; q.fillText("Z", S / 2, S / 2 + 6);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const every = p.every ?? 22, life = p.life ?? 54, n = Math.ceil(life / every) + 1, o = (p.pos ?? [0, 5, 0]) as V3, d = (p.drift ?? [1.6, 4.2, 0.4]) as V3, sz = p.size ?? 1, L = Array.from({ length: n }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, fog: false, color: new THREE.Color(p.color ?? "#dfe6ff") })); s.renderOrder = 6; g.add(s); return s; });
    const bm = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 28), new THREE.MeshPhysicalMaterial({ color: "#bfe4ff", roughness: 0.04, transparent: true, opacity: 0.34, clearcoat: 1, depthWrite: false })); bm.visible = !!p.bubble; g.add(bm);
    return { object: g, update: (f) => { const k0 = f - (p.start ?? 0) + life; L.forEach((s, i) => { const k = Math.floor(k0 / every) - i, a = k0 - k * every, u = a / life; s.visible = u >= 0 && u < 1 && (p.start === undefined || k * every - life >= -0.5); if (!s.visible) return; const w = hash01(k, seed) * 2 - 1; s.position.set(o[0] + d[0] * u + Math.sin(u * 7 + k) * 0.35 * sz, o[1] + d[1] * u, o[2] + d[2] * u); s.scale.setScalar(sz * (0.45 + 1.1 * u) * Math.min(1, u * 8)); s.material.rotation = w * 0.35; s.material.opacity = 1 - sm(0.7, 1, u); }); if (p.bubble) { const b = p.bubble * (0.72 + 0.28 * Math.sin(f / 30 * (p.rate ?? 2.2))); bm.scale.setScalar(b); bm.position.set(o[0], o[1] - b * 0.4, o[2] + b * 0.7); } } };
  });
};
