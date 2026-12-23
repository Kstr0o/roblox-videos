// Living light and living dark (23/12, story "sun-under-bed"), reusable in any story:
//   littleSun   a sun with a face that travels, grows, talks and lights the room        shades      a crowd of night creatures with glowing eyes
//   longNight   a giant made of night sky: bends down, pinches lights out, breathes in  nightHand   only its hand, for close shots
//   morning     the dawn sweeping across a night sky        snowfall / snowJump          lampLights  street lights that go out one by one
//   breath      little clouds from the mouth in the cold: at [[x, y, z], ...]
//   inhale      everything loose flies toward a mouth
// Pure functions of (frame, seed). Keys are lists of { f, ... }: numbers and vectors move smoothly from one key to the next.
import * as THREE from "three";
import type { Registry } from "../core/registry";
import { ease } from "../core/ease";
import { hash01, rng } from "../core/rng";
import { NOISE, shader, Sparks } from "./energy";
import type { VfxBuilder } from "./index";

type V3 = [number, number, number];
export type K = { f: number; ease?: string; [k: string]: any };
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const sm = (a: number, b: number, x: number) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
/** value of `name` at frame f: smooth between the keys that carry it */
export const num = (keys: K[], name: string, f: number, d: number): number => {
  let a: K | null = null;
  for (const k of keys) { if (k[name] === undefined) continue; if (k.f <= f) { a = k; continue; } if (!a) return k[name]; return a[name] + (k[name] - a[name]) * ease(k.ease ?? "smooth", (f - a.f) / (k.f - a.f)); }
  return a ? a[name] : d;
};
export const vec = (keys: K[], name: string, f: number, d: V3, out = new THREE.Vector3()): THREE.Vector3 => {
  let a: K | null = null;
  for (const k of keys) {
    if (k[name] === undefined) continue;
    if (k.f <= f) { a = k; continue; }
    if (!a) return out.set(...(k[name] as V3));
    const u = ease(k.ease ?? "smooth", (f - a.f) / (k.f - a.f)), p = a[name] as V3, q = k[name] as V3;
    out.set(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u);
    if (k.hop) out.y += Math.sin(Math.PI * u) * k.hop; // thrown or jumping: an arc between the two keys
    return out;
  }
  return out.set(...((a ? a[name] : d) as V3));
};
export const step = <T,>(keys: { f: number; v: T }[] | undefined, f: number, d: T): T => { let v = d; for (const k of keys ?? []) if (k.f <= f) v = k.v; return v; };
export const glowQuad = (color: string, gain: number, pow: number) => shader(
  `varying vec2 q; void main() { q = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  `uniform vec3 uColor; uniform float uK; varying vec2 q; void main() { float n = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453); gl_FragColor = vec4(uColor * (pow(max(0.0, 1.0 - length(q)), ${pow.toFixed(2)}) + (n - 0.5) * 0.004) * uK, 1.0); }`,
  { uColor: { value: new THREE.Color(color).multiplyScalar(gain) }, uK: { value: 1 } });

// ---------------------------------------------------------------- the sun's faces
type Face = { eye: "round" | "arc" | "wide" | "half" | "sad" | "shut" | "tight"; brow?: number; browY?: number; mouth: "smile" | "open" | "frown" | "o" | "flat" | "grin" | "wobble" | "small" | "smirk"; look?: [number, number]; tear?: boolean; blush?: number; wink?: boolean };
export const SUN_FACES: Record<string, Face> = {
  smile: { eye: "round", mouth: "smile", blush: 0.5 }, happy: { eye: "arc", mouth: "smile", blush: 0.8 }, laugh: { eye: "arc", mouth: "open", blush: 0.9 }, grin: { eye: "round", mouth: "grin", blush: 0.6 },
  sad: { eye: "sad", brow: 1, mouth: "frown", blush: 0.2 }, cry: { eye: "sad", brow: 1, mouth: "wobble", tear: true, blush: 0.3 }, worried: { eye: "wide", brow: 0.8, mouth: "wobble" }, shock: { eye: "wide", brow: 0.4, browY: -14, mouth: "o" },
  deadpan: { eye: "half", mouth: "flat" }, smirk: { eye: "half", brow: -0.3, mouth: "smirk", blush: 0.3 }, brave: { eye: "round", brow: -1, mouth: "grin" }, sleepy: { eye: "shut", mouth: "small" }, small: { eye: "round", brow: 0.6, mouth: "small" }, wink: { eye: "round", wink: true, mouth: "grin", blush: 0.7 }, squeeze: { eye: "tight", brow: -0.6, mouth: "flat" },
};
const faceCache = new Map<string, THREE.CanvasTexture>();
const sunFace = (name: string, mouthOpen: number, blink: boolean, look: [number, number]) => {
  const key = [name, mouthOpen, blink, look].join();
  const done = faceCache.get(key); if (done) return done;
  const F = SUN_FACES[name]; if (!F) throw new Error(`littleSun: unknown face "${name}". Known: ${Object.keys(SUN_FACES).join(", ")}`);
  const S = 512, c = document.createElement("canvas"); c.width = c.height = S;
  const g = c.getContext("2d")!, ink = "#4a1604"; g.lineCap = "round"; g.lineJoin = "round";
  for (const s of [-1, 1]) {
    const x = S / 2 + s * 82, y = 224, shut = blink || F.eye === "shut" || (F.wink && s === 1);
    if (F.blush) { const b = g.createRadialGradient(x + s * 44, y + 74, 2, x + s * 44, y + 74, 40); b.addColorStop(0, `rgba(255,70,40,${0.6 * F.blush})`); b.addColorStop(1, "rgba(255,70,40,0)"); g.fillStyle = b; g.fillRect(x + s * 44 - 44, y + 30, 88, 88); }
    g.strokeStyle = g.fillStyle = ink; g.lineWidth = 13;
    if (F.eye === "arc" || (F.wink && s === 1)) { g.beginPath(); g.arc(x, y + 16, 32, Math.PI * 1.12, Math.PI * 1.88); g.stroke(); }
    else if (F.eye === "tight") { g.beginPath(); g.moveTo(x - s * 28, y - 18); g.lineTo(x + s * 22, y); g.lineTo(x - s * 28, y + 18); g.stroke(); }
    else if (shut) { g.beginPath(); g.arc(x, y - 12, 30, Math.PI * 0.14, Math.PI * 0.86); g.stroke(); }
    else {
      const rx = F.eye === "wide" ? 37 : 30, ry = F.eye === "wide" ? 48 : F.eye === "sad" ? 42 : 40;
      g.save(); if (F.eye === "half") { g.beginPath(); g.rect(x - 60, y - 6, 120, 90); g.clip(); }
      g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill();
      const ir = g.createLinearGradient(0, y - ry, 0, y + ry); ir.addColorStop(0.35, "rgba(190,70,10,0)"); ir.addColorStop(1, "rgba(255,130,30,0.95)"); g.fillStyle = ir; g.beginPath(); g.ellipse(x + look[0] * 10, y + 4 + look[1] * 8, rx * 0.8, ry * 0.82, 0, 0, 7); g.fill();
      g.fillStyle = "#fffbe8"; g.beginPath(); g.ellipse(x - 9 + look[0] * 12, y - 15 + look[1] * 9, 11, 13, 0, 0, 7); g.fill(); g.beginPath(); g.arc(x + 11 + look[0] * 12, y + 15 + look[1] * 9, 5.5, 0, 7); g.fill();
      if (F.eye === "sad") { g.fillStyle = "rgba(255,250,220,0.75)"; g.beginPath(); g.ellipse(x, y + 28, 20, 8, 0, 0, 7); g.fill(); }
      g.restore(); g.strokeStyle = ink;
      if (F.eye === "half") { g.lineWidth = 13; g.beginPath(); g.moveTo(x - 38, y - 6); g.lineTo(x + 38, y - 6); g.stroke(); }
    }
    if (F.brow !== undefined) { const t = F.brow * 15, by = y - 74 + (F.browY ?? 0); g.lineWidth = 14; g.beginPath(); g.moveTo(x - s * 28, by - t); g.lineTo(x + s * 28, by + t); g.stroke(); }
    if (F.tear) { g.fillStyle = "#c8ecff"; g.beginPath(); g.moveTo(x + s * 20, y + 40); g.quadraticCurveTo(x + s * 38, y + 78, x + s * 20, y + 84); g.quadraticCurveTo(x + s * 2, y + 78, x + s * 20, y + 40); g.fill(); }
  }
  const mx = S / 2, my = 322; g.strokeStyle = g.fillStyle = ink; g.lineWidth = 13;
  const hole = (w: number, h: number, y = my) => { g.fillStyle = "#6a1606"; g.beginPath(); g.ellipse(mx, y, w, h, 0, 0, 7); g.fill(); g.save(); g.clip(); g.fillStyle = "#ff6a4a"; g.beginPath(); g.ellipse(mx, y + h * 0.75, w * 0.7, h * 0.55, 0, 0, 7); g.fill(); g.restore(); };
  if (mouthOpen > 0) { if (mouthOpen === 3) hole(17, 21); else if (mouthOpen === 2) hole(38, 27); else hole(28, 13); }
  else if (F.mouth === "open") { g.fillStyle = "#6a1606"; g.beginPath(); g.moveTo(mx - 62, my - 22); g.quadraticCurveTo(mx, my - 8, mx + 62, my - 22); g.quadraticCurveTo(mx + 46, my + 62, mx, my + 62); g.quadraticCurveTo(mx - 46, my + 62, mx - 62, my - 22); g.fill(); g.save(); g.clip(); g.fillStyle = "#ff6a4a"; g.beginPath(); g.ellipse(mx, my + 58, 40, 28, 0, 0, 7); g.fill(); g.restore(); }
  else if (F.mouth === "o") hole(22, 30, my + 8);
  else { g.beginPath();
    if (F.mouth === "smile") g.arc(mx, my - 34, 52, Math.PI * 0.18, Math.PI * 0.82); else if (F.mouth === "grin") { g.arc(mx, my - 60, 82, Math.PI * 0.2, Math.PI * 0.8); } else if (F.mouth === "frown") g.arc(mx, my + 44, 46, Math.PI * 1.2, Math.PI * 1.8);
    else if (F.mouth === "flat") { g.moveTo(mx - 34, my); g.lineTo(mx + 34, my); } else if (F.mouth === "small") g.arc(mx, my - 14, 20, Math.PI * 0.15, Math.PI * 0.85); else if (F.mouth === "smirk") { g.moveTo(mx - 34, my + 4); g.quadraticCurveTo(mx + 14, my + 14, mx + 44, my - 18); }
    else { g.moveTo(mx - 42, my + 4); for (let i = 1; i <= 12; i++) g.lineTo(mx - 42 + i * 7, my + 4 + Math.sin(i * 1.55) * 8); }
    g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  if (faceCache.size > 160) faceCache.clear();
  faceCache.set(key, t); return t;
};

/** a figure of the Long Night: its material is a window into a night full of stars */
export const nightMat = (gain: number, haze: string, hazeTop: number) => {
  const m = shader(
    `varying vec3 vN, vW, vV, vL; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vL = position; vec4 mv = viewMatrix * w; vV = -mv.xyz; vN = normalize(mat3(viewMatrix) * mat3(modelMatrix) * normal); gl_Position = projectionMatrix * mv; }`,
    `uniform vec3 uRim, uHaze; uniform float uT, uGain, uTop, uK, uPx; varying vec3 vN, vW, vV, vL;
     void main() {
       vec3 n = normalize(vN), v = normalize(vV); float fr = clamp(1.0 - abs(dot(n, v)), 0.0, 1.0);
       vec2 s = gl_FragCoord.xy / uPx * 60.0;
       float neb = fbm(vec3(s * 0.13, uT * 0.002)), neb2 = fbm(vec3(s * 0.3 + 9.0, uT * 0.003));
       vec3 col = mix(vec3(0.0035, 0.005, 0.02), vec3(0.03, 0.024, 0.1), smoothstep(0.35, 0.75, neb)) + vec3(0.05, 0.02, 0.11) * pow(smoothstep(0.45, 0.8, neb2), 2.0);
       for (int i = 0; i < 2; i++) { vec2 q = s * (i == 0 ? 1.0 : 2.3) + float(i) * 13.7; vec2 c = floor(q); float h = fract(sin(dot(c, vec2(127.1, 311.7))) * 43758.5453), h2 = fract(h * 91.7);
         vec2 o = vec2(0.25 + 0.5 * h2, 0.25 + 0.5 * fract(h * 37.3)); float d = length(fract(q) - o); col += vec3(0.75, 0.86, 1.2) * step(0.72, h) * smoothstep(0.13, 0.0, d) * (0.5 + 1.6 * h2) * (0.7 + 0.3 * sin(uT * 0.2 + h * 40.0)); }
       float edge = pow(fr, 2.6) * (0.55 + 0.9 * fbm(vec3(vL * 0.12 + vec3(0.0, -uT * 0.02, 0.0))));
       col += uRim * edge * uGain;
       col = mix(uHaze, col, 0.25 + 0.75 * smoothstep(-6.0, uTop, vW.y));
       gl_FragColor = vec4(col, uK);
     }`,
    { uRim: { value: new THREE.Color("#5f7dff") }, uHaze: { value: new THREE.Color(haze) }, uT: { value: 0 }, uGain: { value: gain }, uTop: { value: hazeTop }, uK: { value: 1 }, uPx: { value: 1280 } },
    { transparent: false, depthWrite: true, blending: THREE.NormalBlending, side: THREE.FrontSide });
  m.onBeforeRender = (r) => { m.uniforms.uPx.value = r.getDrawingBufferSize(new THREE.Vector2()).y; };
  return m;
};
/** smoke of darkness curling off the outline */
export const wispMat = () => shader(
  `uniform float uT, uOut; varying float vA; varying vec3 vP, vNv, vVv; void main() { vec3 p = position; float n = fbm(vec3(p * 0.16 + vec3(0.0, -uT * 0.03, 0.0))); p += normal * uOut * (0.35 + n * 1.6); p.y += uOut * n * 1.4; vP = position; vA = n; vec4 mv = modelViewMatrix * vec4(p, 1.0); vVv = -mv.xyz; vNv = normalMatrix * normal; gl_Position = projectionMatrix * mv; }`,
  `uniform float uT, uK; varying float vA; varying vec3 vP, vNv, vVv; void main() { float n = fbm(vec3(vP * 0.3 + vec3(0.0, -uT * 0.05, uT * 0.01))); float fr = clamp(1.0 - abs(dot(normalize(vNv), normalize(vVv))), 0.0, 1.0); gl_FragColor = vec4(vec3(0.004, 0.006, 0.022) + vec3(0.03, 0.04, 0.13) * smoothstep(0.55, 0.7, n), smoothstep(0.42, 0.62, n) * smoothstep(1.0, 0.45, fr) * 0.75 * uK); }`,
  { uT: { value: 0 }, uOut: { value: 3 }, uK: { value: 1 } }, { blending: THREE.NormalBlending, side: THREE.FrontSide });

/** a tube along a bend, rewritten every frame (arms and fingers) */
export class Limb {
  readonly geo: THREE.BufferGeometry; private nu: number; private nv: number;
  constructor(nu = 18, nv = 10) {
    this.nu = nu; this.nv = nv; this.geo = new THREE.BufferGeometry(); const n = (nu + 1) * nv, idx: number[] = [];
    this.geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3)); this.geo.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(n * 3), 3)); this.geo.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(n * 2), 2));
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * nv + j, b = i * nv + ((j + 1) % nv), c = a + nv, d = b + nv; idx.push(a, b, c, b, d, c); }
    this.geo.setIndex(idx);
  }
  set(pts: THREE.Vector3[], radius: (u: number) => number) {
    const c = new THREE.CatmullRomCurve3(pts, false, "centripetal"), p = this.geo.getAttribute("position"), n = this.geo.getAttribute("normal"), T = new THREE.Vector3(), X = new THREE.Vector3(), Y = new THREE.Vector3(), q = new THREE.Vector3(), d = new THREE.Vector3(), ref = new THREE.Vector3(0.13, 0.2, 1).normalize();
    for (let i = 0; i <= this.nu; i++) {
      const u = i / this.nu; c.getPoint(u, q); c.getTangent(u, T); X.crossVectors(ref, T).normalize(); Y.crossVectors(T, X); const r = radius(u);
      for (let j = 0; j < this.nv; j++) { const a = (j / this.nv) * Math.PI * 2; d.copy(X).multiplyScalar(Math.cos(a)).addScaledVector(Y, Math.sin(a)); const k = i * this.nv + j; p.setXYZ(k, q.x + d.x * r, q.y + d.y * r, q.z + d.z * r); n.setXYZ(k, d.x, d.y, d.z); }
    }
    p.needsUpdate = n.needsUpdate = true; this.geo.computeBoundingSphere();
  }
}
/** palm, thumb and four long fingers that close toward the thumb (pinch 0..1). Lengths in units of `s` (palm about 1.6 s wide) */
export class Hand {
  readonly parts: THREE.Mesh[]; private f: Limb[]; private palm: THREE.Mesh;
  constructor(m: THREE.Material, private side: number, private fat = 1) {
    this.f = Array.from({ length: 5 }, () => new Limb(14, 10));
    this.palm = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 14), m); this.parts = [this.palm, ...this.f.map((l) => new THREE.Mesh(l.geo, m))];
    for (const p of this.parts) p.frustumCulled = false;
  }
  /** wrist position, direction the fingers point, direction the palm looks, size, how closed */
  set(w: THREE.Vector3, dir: THREE.Vector3, look: THREE.Vector3, s: number, pinch: number, spread = 1) {
    const D = dir.clone().normalize(), N = look.clone().addScaledVector(D, -look.dot(D)).normalize(), A = new THREE.Vector3().crossVectors(D, N).multiplyScalar(this.side), P = (a: number, d: number, n: number) => w.clone().addScaledVector(A, a * s).addScaledVector(D, d * s).addScaledVector(N, n * s);
    this.palm.position.copy(P(0, 0.75, 0)); this.palm.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(A.clone().multiplyScalar(this.side), D, N.clone())); this.palm.scale.set(0.82 * s, 1.0 * s, 0.4 * s);
    const tip = (i: number, k: number) => Math.max(0, pinch - k * 0.16 * i);
    for (let i = 0; i < 4; i++) { // index .. little finger
      const a = (0.62 - i * 0.42) , L = [2.5, 2.8, 2.55, 2.0][i], c = tip(i, 1), sp = spread * (0.34 - i * 0.24) * (1 - c * 0.7);
      this.f[i].set([P(a, 1.2, 0), P(a + sp * 0.35, 1.2 + L * 0.36, 0.12 + c * 0.3), P(a + sp * 0.75 + c * 0.05, 1.2 + L * (0.72 - c * 0.12), 0.1 + c * 1.0), P(a * (1 - c * 0.3) + sp + c * 0.12, 1.2 + L * (1 - c * 0.3), c * 1.62)], (u) => s * this.fat * (0.27 - 0.17 * u) * (u > 0.94 ? Math.max(0.05, (1 - u) / 0.06) : 1) * (1 + 0.14 * Math.sin(u * Math.PI * 3)));
    }
    this.f[4].set([P(0.6, 0.45, 0.05), P(1.15 - pinch * 0.2, 0.9 + pinch * 0.2, 0.3 + pinch * 0.4), P(1.35 - pinch * 0.4, 1.6 + pinch * 0.3, 0.4 + pinch * 0.95), P(1.4 - pinch * 0.62, 2.2 + pinch * 0.55, 0.35 + pinch * 1.32)], (u) => s * this.fat * (0.33 - 0.2 * u) * (u > 0.94 ? Math.max(0.05, (1 - u) / 0.06) : 1));
  }
}

export const addNight = (vfx: Registry<VfxBuilder>) => {
  // ---------------------------------------------------------------- littleSun
  // keys: [{ f, pos, size (radius), hop, tilt }], faces: [{ f, v }], talk: [[f0, f1]], look: [x, y], light, shadow, rays, squash: [f]
  vfx.add("littleSun", (p, seed) => {
    const keys = (p.keys ?? [{ f: 0, pos: p.pos ?? [0, 2, 0], size: p.size ?? 0.8 }]) as K[], g = new THREE.Group(), body = new THREE.Group(), gain = p.gain ?? 1;
    const mat = shader(`varying vec3 vN, vV, vP; void main() { vP = position; vec4 mv = modelViewMatrix * vec4(position, 1.0); vV = -mv.xyz; vN = normalMatrix * normal; gl_Position = projectionMatrix * mv; }`,
      `uniform float uT, uGain; varying vec3 vN, vV, vP; void main() { float fr = clamp(1.0 - dot(normalize(vN), normalize(vV)), 0.0, 1.0); float n = fbm(vec3(vP * 2.6 + vec3(0.0, uT * 0.012, uT * 0.02))), v = veins(vec3(vP * 3.4 + vec3(uT * 0.01)), 0.1);
        float faceArea = smoothstep(0.75, 0.2, fr);
        vec3 col = mix(vec3(1.0, 0.36, 0.016), vec3(1.0, 0.15, 0.004), smoothstep(0.25, 0.95, fr + (n - 0.5) * 0.7)); col = mix(col, vec3(1.0, 0.44, 0.03), faceArea * 0.8);
        col += vec3(0.9, 0.42, 0.08) * v * (1.0 - faceArea * 0.75) * 0.55; col *= 0.82 + 0.3 * n; col += vec3(1.0, 0.5, 0.12) * pow(fr, 3.0) * 1.2;
        gl_FragColor = vec4(col * uGain, 1.0); }`, { uT: { value: 0 }, uGain: { value: 0.84 * gain } }, { transparent: false, depthWrite: true, blending: THREE.NormalBlending, side: THREE.FrontSide });
    const ball = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 6), mat);
    const FA = 1.02, faceM = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, fog: false, toneMapped: true }), face = new THREE.Mesh(new THREE.SphereGeometry(1.012, 24, 24, Math.PI / 2 - FA, FA * 2, Math.PI / 2 - FA, FA * 2), faceM); face.renderOrder = 7;
    const corona = shader(`varying vec2 q; void main() { q = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      `uniform float uT, uGain; varying vec2 q; void main() { float r = length(q) * 2.6, a = atan(q.y, q.x); vec2 d = q / max(1e-4, length(q));
        float n = fbm(vec3(d * 2.6, r * 1.5 - uT * 0.055)), n2 = fbm(vec3(d * 6.0 + 4.0, r * 2.6 - uT * 0.09)); float len = 0.24 + 0.62 * n * n * 2.0 + 0.1 * n2;
        float fl = smoothstep(len, 0.0, r - 1.0) * smoothstep(0.85, 1.0, r) * (0.35 + 0.95 * n2);
        vec3 col = mix(vec3(1.0, 0.28, 0.04), vec3(1.0, 0.78, 0.26), smoothstep(0.5, 0.0, (r - 1.0) / max(0.05, len)));
        gl_FragColor = vec4(col * fl * uGain, 1.0); }`, { uT: { value: 0 }, uGain: { value: 1.0 * gain } });
    const fire = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 5.2), corona), glow = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), glowQuad("#ff7a1c", 0.26 * gain, 2.0)), wide = new THREE.Mesh(new THREE.PlaneGeometry(26, 26), glowQuad("#ff6a18", 0.09 * gain, 2.2));
    const rays = shader(`varying vec2 q; void main() { q = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      `uniform float uT, uK; varying vec2 q; void main() { float r = length(q); vec2 d = q / max(1e-4, r); float a = fbm(vec3(d * 3.4, uT * 0.006)) , b = fbm(vec3(d * 8.0, 5.0 - uT * 0.009)); float k = smoothstep(0.48, 0.78, a) * 0.8 + smoothstep(0.5, 0.8, b) * 0.5; gl_FragColor = vec4(vec3(1.0, 0.5, 0.16) * k * pow(max(0.0, 1.0 - r), 1.5) * smoothstep(0.02, 0.12, r) * uK, 1.0); }`, { uT: { value: 0 }, uK: { value: p.rays ?? 0.25 } });
    const shine = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), rays);
    fire.renderOrder = 5; glow.renderOrder = 4; wide.renderOrder = 3; shine.renderOrder = 3; for (const m of [fire, glow, wide, shine, ball, face]) m.frustumCulled = false;
    const light = new THREE.PointLight("#ff9a3c", 1, 0, 1.6);
    if (p.shadow) { light.castShadow = true; light.shadow.mapSize.set(1024, 1024); light.shadow.bias = -0.004; light.shadow.normalBias = 0.05; light.shadow.radius = 5; light.shadow.camera.near = 0.3; light.shadow.camera.far = 60; }
    const spark = new Sparks(p.sparks ?? 26, "#ffb84a", 1.6 * gain); body.add(ball, face); g.add(body, fire, glow, wide, shine, light, spark.mesh);
    const P = new THREE.Vector3(), Q = new THREE.Vector3(), look = (p.look ?? [0, 0]) as [number, number], off = Math.floor(hash01(seed, 9) * 80), TALK = [2, 1, 3, 1];
    return { object: g, update: (f, camera) => {
      vec(keys, "pos", f, [0, 2, 0], P); const size = num(keys, "size", f, 0.8), k = Math.ceil(f), v = num(keys, "power", f, 1);
      const beat = 1 + Math.sin(f * 0.16) * 0.02; let sq = 1; // squash and stretch: from the speed, and on the frames asked for
      vec(keys, "pos", f - 1, [0, 2, 0], Q); const sp = Math.min(0.24, Q.sub(P).length() / Math.max(0.3, size) * 0.3), vy = Math.abs(Q.y) > Math.hypot(Q.x, Q.z) ? 1 : -0.7; sq += sp * vy;
      for (const s of (p.squash ?? []) as number[]) { const d = f - s; if (d >= 0 && d < 16) sq += Math.exp(-d / 5) * Math.cos(d * 0.9) * -0.26; }
      const shake = num(keys, "shake", f, 0); if (shake) P.add(new THREE.Vector3(hash01(k * 3, seed) - 0.5, hash01(k * 3 + 1, seed) - 0.5, 0).multiplyScalar(shake * size));
      body.position.copy(P); body.scale.set(size * beat / Math.sqrt(sq), size * beat * sq, size * beat / Math.sqrt(sq));
      body.lookAt(p.face ? new THREE.Vector3(...(p.face as V3)) : camera.position); body.rotateZ(num(keys, "tilt", f, 0) * Math.PI / 180 + Math.sin(f * 0.07 + seed) * 0.03); body.rotateY(num(keys, "turn", f, 0) * Math.PI / 180); body.rotateX(num(keys, "nod", f, 0) * Math.PI / 180);
      const word = ((p.talk ?? []) as [number, number][]).find(([a, b]) => k >= a && k < b), open = word ? TALK[(Math.floor((k - word[0]) / 3) + (word[1] - word[0] > 9 ? 0 : 1)) % 4] : 0;
      faceM.map = sunFace(step(p.faces, k, "smile"), open, (k + off) % 88 < 3, step(p.looks, k, look)); faceM.needsUpdate = true;
      for (const [m, z] of [[fire, 0], [glow, 0], [wide, 0], [shine, 0]] as const) { m.position.copy(P); m.quaternion.copy(camera.quaternion); m.scale.setScalar(size * (1 + z)); }
      fire.position.addScaledVector(camera.getWorldDirection(Q), size * 0.55); // tongues behind the face
      mat.uniforms.uT.value = f; corona.uniforms.uT.value = f; rays.uniforms.uT.value = f; corona.uniforms.uGain.value = 1.0 * gain * v; mat.uniforms.uGain.value = 0.84 * gain * (0.5 + 0.5 * v); (glow.material as THREE.ShaderMaterial).uniforms.uK.value = v; (wide.material as THREE.ShaderMaterial).uniforms.uK.value = v; rays.uniforms.uK.value = num(keys, "rays", f, p.rays ?? 0.25) * v;
      light.position.copy(P).addScaledVector(Q, -size * (p.shadow ? 0 : 1.2)); light.position.y += size * (p.lightUp ?? 0.9); if (p.lightAt) light.position.add(new THREE.Vector3(...(p.lightAt as V3))); light.intensity = (p.light ?? 14) * Math.pow(size / 0.8, 1.4) * v * (0.94 + 0.06 * Math.sin(f * 0.7));
      ball.castShadow = false;
      spark.update(camera, (i, s) => { const L = 26 + hash01(i, 3) * 26, t = ((f + hash01(i, 4) * L) % L) / L, c = Math.floor((f + hash01(i, 4) * L) / L), a = hash01(i * 7 + c, seed) * 6.283, r = size * (1 + t * 1.5); s.x = P.x + Math.cos(a) * r; s.y = P.y + Math.sin(a) * r + t * size * 1.2; s.z = P.z; s.w = s.h = size * 0.11 * (1 - t); s.a = Math.min(1, t * 6) * (1 - t) * v; });
    } };
  });

  // ---------------------------------------------------------------- shades
  // count, area [x0, z0, x1, z1], look [x, y, z] (what they stare at), free: rectangles kept empty, tilt: frame when all the heads tilt, sink: [f0, f1] they melt into the ground
  vfx.add("shades", (p, seed) => {
    const n = p.count ?? 120, [x0, z0, x1, z1] = (p.area ?? [-14, -4, 14, 20]) as number[], r = rng(seed + 5), look = new THREE.Vector3(...((p.look ?? [0, 8, -10]) as V3)), free = (p.free ?? []) as number[][], g = new THREE.Group();
    const lathe = (pts: [number, number][], horns: number) => {
      const b = new THREE.LatheGeometry(pts.map(([a, y]) => new THREE.Vector2(a, y)), 18).toNonIndexed(), q = b.getAttribute("position"), out: number[] = [];
      for (let i = 0; i < q.count; i++) { const y = q.getY(i), a = Math.atan2(q.getZ(i), q.getX(i)), k = y < 0.4 ? 1 + 0.2 * Math.sin(a * 5) + 0.12 * Math.sin(a * 9 + 1) : 1; out.push(q.getX(i) * k, y, q.getZ(i) * k * 0.86); }
      for (const s of [-1, 1]) if (horns) { const top = pts[pts.length - 1][1], c = new THREE.ConeGeometry(0.13, horns, 6).toNonIndexed(); c.rotateZ(-s * (horns > 0.7 ? 0.35 : 0.5)); c.translate(s * 0.26, top - 0.12 + horns * 0.4, 0); const w = c.getAttribute("position"); for (let i = 0; i < w.count; i++) out.push(w.getX(i), w.getY(i), w.getZ(i)); }
      const o = new THREE.BufferGeometry(); o.setAttribute("position", new THREE.Float32BufferAttribute(out, 3)); o.computeVertexNormals(); return o;
    };
    const KINDS: { geo: THREE.BufferGeometry; eye: number; gap: number; size: number }[] = [
      { geo: lathe([[0.95, 0], [0.62, 0.5], [0.42, 1.6], [0.36, 2.6], [0.44, 3.2], [0.4, 3.75], [0.2, 4.05], [0, 4.1]], 0.9), eye: 3.4, gap: 0.17, size: 0.12 },
      { geo: lathe([[1.0, 0], [0.98, 0.5], [0.86, 1.2], [0.7, 1.7], [0.4, 2.0], [0, 2.08]], 0.55), eye: 1.45, gap: 0.27, size: 0.2 },
      { geo: lathe([[0.75, 0], [0.4, 0.6], [0.3, 2.2], [0.26, 4.2], [0.3, 5.0], [0.28, 5.5], [0.1, 5.8], [0, 5.85]], 0), eye: 5.15, gap: 0.12, size: 0.09 },
      { geo: lathe([[0.6, 0], [0.55, 0.4], [0.5, 0.9], [0.3, 1.2], [0, 1.28]], 0.35), eye: 0.8, gap: 0.17, size: 0.14 }];
    const all: { x: number; z: number; s: number; k: number; ph: number }[] = [];
    for (let i = 0; i < n * 30 && all.length < n; i++) {
      const x = x0 + r() * (x1 - x0), z = z0 + r() * (z1 - z0), k = Math.floor(r() * r() * 3.999), s = 0.85 + r() * 0.6, ph = r() * 6.283;
      if (free.some(([a, b, c, d]) => x > a && x < c && z > b && z < d) || all.some((q) => Math.hypot(q.x - x, q.z - z) < (p.gap ?? 1.15) * (q.s + s) * 0.5)) continue;
      all.push({ x, z, s, k, ph });
    }
    const mat = new THREE.MeshStandardMaterial({ color: p.color ?? "#0b1024", roughness: 0.75, side: THREE.DoubleSide }); mat.userData.kind = "skin"; mat.userData.snow = 0;
    const meshes = KINDS.map((K, k) => { const own = all.filter((q) => q.k === k), m = new THREE.InstancedMesh(K.geo, mat, Math.max(1, own.length)); m.count = own.length; m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; g.add(m); return { m, own, K }; });
    const eyeM = shader(`attribute float aA; varying vec2 q; varying float vA; void main() { q = uv * 2.0 - 1.0; vA = aA; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0); }`,
      `uniform vec3 uColor; varying vec2 q; varying float vA; void main() { float d = length(q * vec2(1.0, 0.82)); gl_FragColor = vec4(uColor * (smoothstep(0.52, 0.4, d) * 1.5 + pow(max(0.0, 1.0 - d), 3.0) * 0.32) * vA, 1.0); }`, { uColor: { value: new THREE.Color(p.eyes ?? "#bfe6ff").multiplyScalar(p.gain ?? 1.5) } });
    const eg = new THREE.PlaneGeometry(1, 1), ea = new THREE.InstancedBufferAttribute(new Float32Array(all.length * 2), 1); eg.setAttribute("aA", ea);
    const eyes = new THREE.InstancedMesh(eg, eyeM, Math.max(1, all.length * 2)); eyes.frustumCulled = false; eyes.renderOrder = 4; g.add(eyes);
    const O = new THREE.Object3D(), E = new THREE.Object3D(); O.rotation.order = "YXZ"; const sink = p.sink as number[] | undefined;
    return { object: g, update: (f) => {
      let e = 0;
      for (const { m, own, K } of meshes) {
        own.forEach((q, i) => {
          const dx = look.x - q.x, dz = look.z - q.z, t = f / 30, down = sink ? sm(sink[0] + q.ph * 1.6, sink[1] + q.ph * 1.6, f) : 0, d = p.tilt === undefined ? 0 : f - p.tilt - q.ph * 0.7, tilt = d > 0 ? 0.34 * ease("backOut", d / 5) : 0;
          O.position.set(q.x, -down * 5 * q.s - 0.05, q.z); O.rotation.set(-0.06 + Math.sin(t * 1.1 + q.ph) * 0.02, Math.atan2(dx, dz) + Math.sin(t * 0.5 + q.ph) * 0.06, Math.sin(t * 0.9 + q.ph * 2) * 0.045 + tilt * (q.ph > 3.14 ? 1 : 0.75)); O.scale.set(q.s, q.s * (1 + Math.sin(t * 1.4 + q.ph) * 0.025), q.s); O.updateMatrix(); m.setMatrixAt(i, O.matrix);
          const open = Math.floor(f + q.ph * 40) % 140 < 4 ? 0 : 1;
          for (const s of [-1, 1]) { E.position.set(s * K.gap, K.eye, 0.44 * (K.eye < 2 ? 1.75 : K.eye > 5 ? 0.7 : 0.9)); E.rotation.set(-0.08, 0, 0); E.scale.set(K.size * 2.2, K.size * 2.6 * open + 0.001, 1); E.updateMatrix(); eyes.setMatrixAt(e, E.matrix.premultiply(O.matrix)); ea.setX(e, 1 - down); e++; }
        });
        m.instanceMatrix.needsUpdate = true;
      }
      eyes.instanceMatrix.needsUpdate = true; ea.needsUpdate = true;
    } };
  });

  // ---------------------------------------------------------------- longNight
  // keys: [{ f, pos (feet), scale, lean (deg forward), head (deg down), turn, eyes 0..1, mouth 0..1, R: [x,y,z], L: [x,y,z] (hands, in units of the body, which is 100 tall and faces +Z), pinchR, pinchL }]
  vfx.add("longNight", (p) => {
    const keys = (p.keys ?? [{ f: 0, pos: p.pos ?? [0, -20, -160] }]) as K[], g = new THREE.Group(), up = new THREE.Group(), mat = nightMat(p.rim ?? 1.1, p.haze ?? "#122a5a", p.hazeTop ?? 14), wm = wispMat();
    const solid = (geo: THREE.BufferGeometry, wisp = true) => { const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; if (wisp) { const w = new THREE.Mesh(geo, wm); w.frustumCulled = false; w.renderOrder = 2; m.add(w); } return m; };
    // the robe: wide and ragged at the ground, narrow shoulders, folds running down
    const robe = new THREE.LatheGeometry(([[34, 0], [27, 8], [21, 24], [17.5, 42], [17, 56], [18.5, 66], [16, 74], [8, 80], [5, 84]] as [number, number][]).map(([r, y]) => new THREE.Vector2(r, y)), 64, 0, Math.PI * 2), q = robe.getAttribute("position");
    for (let i = 0; i < q.count; i++) { const y = q.getY(i), a = Math.atan2(q.getZ(i), q.getX(i)), low = 1 - y / 84, k = 1 + (0.09 * Math.sin(a * 9 + y * 0.05) + 0.05 * Math.sin(a * 17 + 2)) * (0.3 + low); q.setXYZ(i, q.getX(i) * k * 1.12, y - low * low * 5 * (0.5 + 0.5 * Math.sin(a * 13)), q.getZ(i) * k * 0.72); }
    robe.computeVertexNormals(); up.add(solid(robe));
    const neck = new THREE.Group(), head = new THREE.Group(); neck.position.set(0, 80, 1); neck.add(head); up.add(neck);
    const skull = new THREE.SphereGeometry(1, 40, 30), sp = skull.getAttribute("position"); for (let i = 0; i < sp.count; i++) { const y = sp.getY(i); sp.setXYZ(i, sp.getX(i) * (8.4 - (y < 0 ? 2.6 * y * y : 0)), y * 10.5 + 9, sp.getZ(i) * 7.6); } skull.computeVertexNormals(); head.add(solid(skull));
    for (const s of [-1, 1]) { // a crown of bare winter branches
      const lim = (pts: V3[], r0: number) => { const l = new Limb(16, 8); l.set(pts.map((v) => new THREE.Vector3(v[0] * s, v[1], v[2])), (u) => r0 * (1 - u * 0.92)); return solid(l.geo, false); };
      head.add(lim([[4.2, 16, 0], [9, 22, -1], [12.5, 30, 0], [11.5, 40, 2]], 1.25), lim([[9.6, 23, -1], [15.5, 25.5, 0], [19, 31, 1]], 0.75), lim([[12.3, 29.5, 0], [17, 34, -1], [18, 40, 0]], 0.6), lim([[11.9, 34, 1], [8, 38, 2], [7, 43.5, 2]], 0.5), lim([[2.2, 18, 0], [3.5, 25, 0], [2.8, 32, 1]], 0.7));
    }
    const eyeM = shader(`varying vec2 q; void main() { q = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      `uniform float uOpen, uK; uniform vec3 uColor; varying vec2 q; void main() { vec2 e = q * 2.2; float lid = 1.0 - uOpen; float moon = smoothstep(1.0, 0.92, length(e)) * smoothstep(0.84, 0.95, length(e - vec2(0.0, 0.2 + 0.5 * uOpen))); float g0 = pow(max(0.0, 1.0 - length(q)), 3.0) * 0.08; gl_FragColor = vec4(uColor * (moon * 0.62 + g0) * uK * step(0.02, uOpen), 1.0); }`,
      { uOpen: { value: 1 }, uK: { value: 1 }, uColor: { value: new THREE.Color(p.eyeColor ?? "#cfe4ff").multiplyScalar(1.5) } }), eyes = [-1, 1].map((s) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(13, 13), eyeM); m.position.set(s * 3.7, 10.8, 7.6); m.rotation.set(-0.06, s * 0.2, s * 0.16); m.renderOrder = 6; head.add(m); return m; });
    const mouthM = new THREE.MeshBasicMaterial({ color: "#02030a", fog: false }), lip = shader(`varying vec2 q; void main() { q = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`, `uniform float uK, uT; varying vec2 q; void main() { float r = length(q), a = atan(q.y, q.x); float rim = smoothstep(0.3, 0.0, abs(r - 0.86)) * 0.16, swirl = pow(max(0.0, sin(a * 5.0 + r * 9.0 - uT * 0.5)), 3.0) * smoothstep(0.12, 0.45, r) * smoothstep(0.86, 0.6, r) * 0.3; gl_FragColor = vec4(vec3(0.35, 0.45, 1.1) * (rim * 1.6 + swirl * 1.8) * uK, 1.0); }`, { uK: { value: 0 }, uT: { value: 0 } });
    const mouth = new THREE.Mesh(new THREE.CircleGeometry(1, 32), mouthM), ring = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 2.4), lip); mouth.position.set(0, 3.4, 7.0); ring.position.set(0, 3.4, 7.1); ring.renderOrder = 6; head.add(mouth, ring);
    const arms = [new Limb(30, 14), new Limb(30, 14)], hands = [new Hand(mat, 1), new Hand(mat, -1)]; for (const a of arms) up.add(solid(a.geo)); for (const h of hands) up.add(...h.parts);
    g.add(up); const A = new THREE.Vector3();
    return { object: g, update: (f) => {
      vec(keys, "pos", f, [0, -20, -160], g.position); const s = num(keys, "scale", f, 1), t = f / 30; g.scale.setScalar(s); g.rotation.y = (num(keys, "turn", f, p.yaw ?? 0) * Math.PI) / 180;
      up.rotation.x = ((num(keys, "lean", f, 0) + Math.sin(t * 0.9) * 0.7) * Math.PI) / 180; up.rotation.z = Math.sin(t * 0.6) * 0.008; neck.rotation.x = (num(keys, "head", f, 0) * Math.PI) / 180; neck.rotation.z = (num(keys, "tilt", f, 0) * Math.PI) / 180;
      const open = num(keys, "eyes", f, 1), m = num(keys, "mouth", f, 0), breath = num(keys, "chest", f, 0); eyeM.uniforms.uOpen.value = open; eyeM.uniforms.uK.value = num(keys, "gaze", f, 1); for (const e of eyes) e.visible = open > 0.02;
      mouth.visible = ring.visible = m > 0.02; mouth.scale.set(0.3 + m * 3.0, 0.1 + m * 4.0, 1); ring.scale.set(0.3 + m * 3.0, 0.1 + m * 4.0, 1); lip.uniforms.uK.value = m; lip.uniforms.uT.value = f; up.scale.set(1 + breath * 0.12, 1 + breath * 0.03, 1 + breath * 0.18);
      mat.uniforms.uT.value = wm.uniforms.uT.value = f; wm.uniforms.uOut.value = p.wisp ?? 2.6; mat.uniforms.uTop.value = p.hazeTop ?? 14;
      for (const [i, n] of [[0, "R"], [1, "L"]] as const) { // his right hand is on the viewer's left
        const sd = i ? 1 : -1, H = vec(keys, n, f, [sd * 21, 20 + Math.sin(t * 0.8 + i) * 1.2, 9], A).clone(), S0 = new THREE.Vector3(sd * 15, 69, 0), mid = S0.clone().lerp(H, 0.5).add(new THREE.Vector3(sd * 9, -3, -4)), pin = num(keys, "pinch" + n, f, 0.12);
        const fore = H.clone().sub(mid).normalize(), end = H.clone().addScaledVector(fore, 2); arms[i].set([S0.clone().add(new THREE.Vector3(-sd * 4, 1, 0)), S0, mid, H.clone(), end], (u) => 5.4 - 2.9 * u + Math.sin(u * 9 + 1) * 0.25);
        const dir = p["dir" + n] ? new THREE.Vector3(...(p["dir" + n] as V3)) : fore.clone().lerp(new THREE.Vector3(0, -0.4, 0.5), 0.35); hands[i].set(H, dir, new THREE.Vector3(-sd * 0.8, -0.25, 0.55), p.handSize ?? 4.6, pin);
      }
    } };
  });

  // ---------------------------------------------------------------- nightHand: a hand of the Long Night coming down from above
  // keys: [{ f, pos (point between thumb and index), pinch }], size, from: where the arm comes from
  vfx.add("nightHand", (p) => {
    const keys = (p.keys ?? [{ f: 0, pos: [0, 8, 0], pinch: 0 }]) as K[], g = new THREE.Group(), mat = nightMat(p.rim ?? 1.2, "#16305f", -5.9), wm = wispMat(), s = p.size ?? 3, hand = new Hand(mat, p.side ?? 1), arm = new Limb(24, 14), am = new THREE.Mesh(arm.geo, mat), w = new THREE.Mesh(arm.geo, wm); am.frustumCulled = w.frustumCulled = false; w.renderOrder = 2; wm.uniforms.uOut.value = s * 0.35;
    g.add(am, w, ...hand.parts); const P = new THREE.Vector3(), from = new THREE.Vector3(...((p.from ?? [6, 46, -14]) as V3)), dir = new THREE.Vector3(...((p.dir ?? [-0.12, -1, 0.16]) as V3)).normalize(), palm = new THREE.Vector3(...((p.palm ?? [0.55, 0, 0.85]) as V3));
    return { object: g, update: (f) => {
      vec(keys, "pos", f, [0, 8, 0], P); const pin = num(keys, "pinch", f, 0), N = palm.clone().addScaledVector(dir, -palm.dot(dir)).normalize(), A = new THREE.Vector3().crossVectors(dir, N).multiplyScalar(p.side ?? 1);
      const wrist = P.clone().addScaledVector(dir, -s * 2.75).addScaledVector(N, -s * 1.55).addScaledVector(A, -s * 0.75); wrist.x += Math.sin(f * 0.05) * 0.1 * s;
      hand.set(wrist, dir, N, s, pin); arm.set([from, from.clone().lerp(wrist, 0.45).add(new THREE.Vector3(s, 0, -s)), wrist.clone().addScaledVector(dir, -s * 1.6), wrist.clone().addScaledVector(dir, s * 0.5)], (u) => s * (1.5 - 0.95 * u)); mat.uniforms.uT.value = wm.uniforms.uT.value = f;
    } };
  });

  // ---------------------------------------------------------------- lampLights: [{ pos: [x, y, z], off: frame }]. The set's lamps are dark (lamps: false); these are their lights
  vfx.add("lampLights", (p, seed) => {
    const g = new THREE.Group(), L = ((p.lamps ?? []) as { pos: V3; off?: number; light?: number }[]).map((l) => {
      const a = new THREE.Group(); a.position.set(...l.pos); const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.54, 0.35, 1.06, 6), new THREE.MeshBasicMaterial({ color: "#ffd084", fog: false })); glass.position.y = 7.85;
      const h = new THREE.Mesh(new THREE.PlaneGeometry(9 * (p.halo ?? 1), 9 * (p.halo ?? 1)), glowQuad("#ff9c4a", 0.5 * (p.halo ?? 1), 2.2)); h.position.y = 7.85; const pool = new THREE.Mesh(new THREE.PlaneGeometry(15, 15).rotateX(-Math.PI / 2), glowQuad("#ff9c4a", 0.42, 1.5)); pool.position.y = 0.08; pool.renderOrder = 1; h.renderOrder = 4;
      const pl = l.light === 0 ? null : new THREE.PointLight("#ffa85a", l.light ?? 26, 26, 1.7); if (pl) { pl.position.y = 7.6; a.add(pl); } a.add(glass, h, pool); g.add(a); return { l, glass, h, pool, pl };
    }), smoke = new Sparks(L.length * 8, "#8a9ac8", 0.35); g.add(smoke.mesh);
    return { object: g, update: (f, camera) => {
      for (const [i, { l, glass, h, pool, pl }] of L.entries()) {
        const d = l.off === undefined ? -99 : f - l.off, k = d < -9 ? 1 : d < 0 ? 0.5 + 0.5 * hash01(Math.floor(f), seed + i) : d < 2 ? 1.6 * (1 - d / 2) : 0;
        (glass.material as THREE.MeshBasicMaterial).color.set("#ffd084").multiplyScalar(0.03 + 2.1 * k); h.quaternion.copy(camera.quaternion); (h.material as THREE.ShaderMaterial).uniforms.uK.value = (pool.material as THREE.ShaderMaterial).uniforms.uK.value = k; if (pl) pl.intensity = (l.light ?? 26) * k;
      }
      smoke.update(camera, (i, s) => { const { l } = L[Math.floor(i / 8)]; if (l.off === undefined) return; const t = (f - l.off - (i % 8) * 1.5) / 40; if (t < 0 || t > 1) return; s.x = l.pos[0] + Math.sin(t * 5 + i) * 0.4 * t; s.y = l.pos[1] + 8.4 + t * 4; s.z = l.pos[2]; s.w = s.h = 0.4 + t * 1.6; s.a = (1 - t) * Math.min(1, t * 8); });
    } };
  });

  // ---------------------------------------------------------------- breath: at [[x, y, z], ...] (the mouths), every (38 frames), size, gain
  vfx.add("breath", (p, seed) => {
    const g = new THREE.Group(), at = (p.at ?? [[0, 4.4, 0.7]]) as V3[], N = 6, every = p.every ?? 38, S = p.size ?? 1;
    const q = at.flatMap((m, i) => Array.from({ length: N }, (_, k) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), glowQuad("#a9c2f5", p.gain ?? 0.11, 1.6)); o.renderOrder = 5; g.add(o); return { o, m, i, k }; }));
    return { object: g, update: (f, camera) => { for (const { o, m, i, k } of q) {
      const local = f + hash01(i, seed) * every, n = Math.floor(local / every), t = (local - n * every - k * 1.6) / 26, on = t > 0 && t < 1; o.visible = on; if (!on) continue;
      const e = 1 - (1 - t) * (1 - t), a = hash01(k * 7 + n, seed + i) - 0.5, b = hash01(k * 13 + n, seed + i + 4) - 0.5;
      o.position.set(m[0] + (0.25 + e * (p.side ?? 1.5) + a * e * 0.7) * S, m[1] + (e * 0.3 + b * e * 0.4) * S, m[2] + e * (0.8 + k * 0.12) * S); o.quaternion.copy(camera.quaternion); o.scale.setScalar((0.16 + e * 0.5) * S);
      (o.material as THREE.ShaderMaterial).uniforms.uK.value = Math.min(1, t * 6) * (1 - t) * (1 - t) * 1.4;
    } } };
  });

  // ---------------------------------------------------------------- snowfall: a box of flakes around `centre` that never ends. up: frame when it starts to rise; wind; calm
  vfx.add("snowfall", (p, seed) => {
    const n = p.count ?? 900, r = rng(seed + 3), pos = new Float32Array(n * 3), rnd = new Float32Array(n * 4); for (let i = 0; i < n; i++) { pos.set([r(), r(), r()], i * 3); rnd.set([r(), r(), r(), r()], i * 4); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setAttribute("aR", new THREE.BufferAttribute(rnd, 4));
    const m = shader(`attribute vec4 aR; uniform float uS, uT, uPx, uSize; uniform vec3 uBox, uC; uniform vec2 uW; varying float vA;
      void main() { float sp = 0.6 + aR.x * 0.8; vec3 q = position; q.y = fract(q.y - uS * sp / uBox.y); q.x = fract(q.x + (uW.x * uT * sp + sin(uT * (0.5 + aR.y) + aR.z * 6.28) * 0.6) / uBox.x); q.z = fract(q.z + (uW.y * uT * sp + cos(uT * (0.4 + aR.z) + aR.w * 6.28) * 0.6) / uBox.z);
        vec4 mv = modelViewMatrix * vec4(uC + (q - 0.5) * uBox, 1.0); gl_Position = projectionMatrix * mv; float d = max(0.6, -mv.z), nr = smoothstep(9.0, 2.0, d); gl_PointSize = min(90.0, uPx * 0.5 * uSize * (0.45 + aR.w) * (1.0 + nr * 1.6) * projectionMatrix[1][1] / d); vA = (0.45 + 0.55 * aR.y) * mix(1.0, 0.28, nr) * smoothstep(0.0, 0.06, q.y) * smoothstep(1.0, 0.94, q.y) * smoothstep(1.2, 2.5, d); }`,
      `uniform vec3 uColor; varying float vA; void main() { float d = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(uColor, smoothstep(1.0, 0.25, d) * vA); }`,
      { uS: { value: 0 }, uT: { value: 0 }, uPx: { value: 1920 }, uSize: { value: p.size ?? 0.13 }, uBox: { value: new THREE.Vector3(...((p.box ?? [44, 26, 44]) as V3)) }, uC: { value: new THREE.Vector3(...((p.centre ?? [0, 10, 0]) as V3)) }, uW: { value: new THREE.Vector2(...((p.wind ?? [1.4, 0.4]) as [number, number])) }, uColor: { value: new THREE.Color(p.color ?? "#dfeaff").multiplyScalar(p.gain ?? 0.95) } }, { blending: THREE.NormalBlending });
    m.onBeforeRender = (rr) => { m.uniforms.uPx.value = rr.getDrawingBufferSize(new THREE.Vector2()).y; };
    const o = new THREE.Points(geo, m); o.frustumCulled = false; o.renderOrder = 6; const v = p.fall ?? 3.2;
    return { object: o, update: (f) => { const t = f / 30 + 40, u = p.up === undefined ? 0 : Math.max(0, f - p.up) / 30; m.uniforms.uT.value = t; m.uniforms.uS.value = v * (t - u) - (u > 0 ? (p.rise ?? 16) * (1 - Math.exp(-u * 2)) * 1.0 : 0); } };
  });

  // ---------------------------------------------------------------- snowJump: at frame `at` the snow of every roof jumps into the air and falls back. roofs: [[x, y, z, w, d]]
  vfx.add("snowJump", (p, seed) => {
    const roofs = (p.roofs ?? [[0, 0, 0, 12, 10]]) as number[][], per = p.count ?? 70, N = roofs.length * per, at = p.at ?? 0, power = p.power ?? 1, g = new THREE.Group(), geo = new THREE.IcosahedronGeometry(1, 3), q = geo.getAttribute("position");
    for (let i = 0; i < q.count; i++) { const k = 0.86 + 0.28 * hash01(Math.round(q.getX(i) * 2.2) * 7 + Math.round(q.getY(i) * 2.2) * 13 + Math.round(q.getZ(i) * 2.2) * 29, 3); const x = q.getX(i), y = q.getY(i), z = q.getZ(i); q.setXYZ(i, x * k, y * k * 0.75, z * k); geo.getAttribute("normal").setXYZ(i, x, y, z); }
    const mat = new THREE.MeshStandardMaterial({ color: "#eef3ff", roughness: 0.9 }); mat.userData.kind = "snow"; const im = new THREE.InstancedMesh(geo, mat, N); im.castShadow = true; im.frustumCulled = false; g.add(im);
    const dust = new Sparks(roofs.length * 26, p.dust ?? "#e8f0ff", (p.dustGain ?? 0.5) * Math.min(1, Math.sqrt(roofs.reduce((m, q) => Math.max(m, q[3] * q[4]), 0) / 100))); g.add(dust.mesh); const O = new THREE.Object3D(), h = (i: number, k: number) => hash01(i * 11 + k, seed);
    return { object: g, update: (f, camera) => {
      for (let i = 0; i < N; i++) { const [x, y, z, w, d] = roofs[i % roofs.length], t = (f - at - h(i, 1) * 4) / 30, vy = (7 + h(i, 2) * 13) * power, fall = 15; const Y = t > 0 ? vy * t - 0.5 * fall * t * t : 0, live = t > 0 && Y > -14; O.position.set(x + (h(i, 3) - 0.5) * w + (h(i, 4) - 0.5) * 5 * Math.max(0, t), y + 0.3 + Y, z + (h(i, 5) - 0.5) * d + (h(i, 6) - 0.5) * 5 * Math.max(0, t)); O.rotation.set(t * 5 * h(i, 7), t * 4, t * 3 * h(i, 8)); O.scale.setScalar(live ? 0.16 + h(i, 9) * h(i, 9) * 0.85 : 0.0001); O.updateMatrix(); im.setMatrixAt(i, O.matrix); }
      im.instanceMatrix.needsUpdate = true;
      dust.update(camera, (i, s) => { const [x, y, z, w, d] = roofs[i % roofs.length], t = (f - at - h(i, 21) * 3) / 34; if (t < 0 || t > 1.6) return; const e = 1 - Math.exp(-t * 3.5); s.x = x + (h(i, 22) - 0.5) * w * (1 + e * 0.5); s.y = y + e * (3 + h(i, 23) * 7) * power - t * 1.2; s.z = z + (h(i, 24) - 0.5) * d * (1 + e * 0.4); s.w = s.h = 2.4 + e * 6.5; s.a = Math.min(1, t * 10) * Math.pow(Math.max(0, 1 - t / 1.6), 1.5) * 0.55; });
    } };
  });

  // ---------------------------------------------------------------- morning: the dawn opens across the night sky from `from`. at, dur, light (golden sunlight that rises with it)
  vfx.add("morning", (p) => {
    const from = new THREE.Vector3(...((p.from ?? [0, 0.35, -1]) as V3)).normalize(), at = p.at ?? 0, dur = p.dur ?? 40;
    const m = shader(`varying vec3 vD; void main() { vD = position; vec4 mv = modelViewMatrix * vec4(position, 0.0); gl_Position = projectionMatrix * vec4(mv.xyz, 1.0); gl_Position.z = gl_Position.w * 0.99999; }`,
      `uniform vec3 uFrom; uniform float uK, uT; varying vec3 vD; void main() { vec3 d = normalize(vD); float a = acos(clamp(dot(d, uFrom), -1.0, 1.0)) / 3.1416, n = fbm(d * 5.0) - 0.5, front = uK * 1.25; float in0 = smoothstep(front, front - 0.22, a + n * 0.13), edge = smoothstep(0.12, 0.0, abs(a + n * 0.13 - front + 0.06)) * step(0.001, uK) * (1.0 - smoothstep(0.8, 1.0, uK));
        float h = max(d.y, 0.0); vec3 sky = mix(vec3(0.95, 0.5, 0.2), vec3(0.72, 0.3, 0.3), smoothstep(0.0, 0.22, h)); sky = mix(sky, vec3(0.1, 0.24, 0.6), smoothstep(0.12, 0.62, h)); float cl = smoothstep(0.5, 0.72, fbm(vec3(d.xz / (d.y + 0.16) * 1.4, uT * 0.004))) * smoothstep(0.02, 0.2, h); sky = mix(sky, vec3(0.95, 0.55, 0.4), cl * 0.7); sky += vec3(1.0, 0.6, 0.25) * pow(max(0.0, 1.0 - a * 2.6), 3.0) * 0.4;
        gl_FragColor = vec4(sky + vec3(1.6, 1.0, 0.5) * edge, clamp(in0 + edge * 0.7, 0.0, 1.0)); }`, { uFrom: { value: from }, uK: { value: 0 }, uT: { value: 0 } }, { blending: THREE.NormalBlending, side: THREE.BackSide });
    const g = new THREE.Group(), dome = new THREE.Mesh(new THREE.SphereGeometry(5000, 48, 32), m), key = new THREE.DirectionalLight("#ffbf70", 0), sky = new THREE.HemisphereLight("#ffd0a0", "#a07a70", 0); dome.frustumCulled = false; dome.renderOrder = -600; key.position.copy(from).multiplyScalar(80); if (p.front) key.position.set(...(p.front as V3)); g.add(dome, key, sky);
    return { object: g, update: (f) => { const k = clamp01((f - at) / dur), e = 1 - Math.pow(1 - k, 2.2); m.uniforms.uK.value = e; m.uniforms.uT.value = f; key.intensity = (p.light ?? 1.6) * sm(0.1, 0.8, k); sky.intensity = (p.fill ?? 0.6) * sm(0.1, 0.9, k); } };
  });

  // ---------------------------------------------------------------- nightClouds: a ring of heavy cloud round a giant. y, centre [x, z], r, color
  vfx.add("nightClouds", (p, seed) => {
    const n = p.count ?? 90, m = shader(`varying vec2 q; varying float vS; void main() { q = uv * 2.0 - 1.0; vS = instanceMatrix[3].x * 0.13; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0); }`,
      `uniform float uT; uniform vec3 uA, uB; varying vec2 q; varying float vS; void main() { float r = length(q), n = fbm(vec3(q * 1.7 + vS, uT * 0.004 + vS)); float a = smoothstep(1.0, 0.25, r + (n - 0.5) * 1.0); vec3 c = mix(uB, uA, smoothstep(-0.7, 0.7, q.y + (n - 0.5) * 1.6)); gl_FragColor = vec4(c, a * 0.62); }`,
      { uT: { value: 0 }, uA: { value: new THREE.Color(p.color ?? "#5f7cc0") }, uB: { value: new THREE.Color(p.dark ?? "#0c1534") } }, { blending: THREE.NormalBlending });
    const im = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), m, n), O = new THREE.Object3D(), [cx, cz] = (p.centre ?? [0, -100]) as number[], R = p.r ?? 60, y = p.y ?? 40; im.frustumCulled = false; im.renderOrder = 3; const g = new THREE.Group(); g.add(im);
    const all = Array.from({ length: n }, (_, i) => ({ a: hash01(i, seed) * 6.283, r: R * (0.35 + 0.9 * hash01(i, seed + 1)), y: y + (hash01(i, seed + 2) - 0.5) * (p.thick ?? 9), s: 20 + hash01(i, seed + 3) * 24 }));
    return { object: g, update: (f, camera) => { const back = camera.getWorldDirection(new THREE.Vector3()), P = new THREE.Vector3(), l = all.map((c) => { const a = c.a + f * 0.0012; P.set(cx + Math.cos(a) * c.r, c.y, cz + Math.sin(a) * c.r); return { c, p: P.clone(), d: P.clone().sub(camera.position).dot(back) }; }).sort((i, j) => j.d - i.d); l.forEach((q, i) => { O.position.copy(q.p); O.quaternion.copy(camera.quaternion); O.scale.set(q.c.s * 1.7, q.c.s * 0.8, 1); O.updateMatrix(); im.setMatrixAt(i, O.matrix); }); im.instanceMatrix.needsUpdate = true; m.uniforms.uT.value = f; } };
  });

  // ---------------------------------------------------------------- inhale: snow, sparks and mist dragged into a mouth at `to` from `at` on
  vfx.add("inhale", (p, seed) => {
    const n = p.count ?? 260, to = new THREE.Vector3(...((p.to ?? [0, 40, -80]) as V3)), box = (p.box ?? [60, 10, 60]) as V3, c = new THREE.Vector3(...((p.centre ?? [0, 0, -14]) as V3)), s0 = new Sparks(n, p.color ?? "#cfe0ff", p.gain ?? 0.8), at = p.at ?? 0, dur = p.dur ?? 90, P = new THREE.Vector3(), Q = new THREE.Vector3();
    const place = (i: number, k: number, t: number, out: THREE.Vector3) => { const e = t * t * (1.6 - 0.6 * t), a = hash01(i * 5 + k, seed) * 6.283 + t * 2.4, w = Math.sin(t * Math.PI) * (3 + hash01(i, 8) * 8); out.set(c.x + (hash01(i * 3 + k, 1) - 0.5) * box[0], c.y + hash01(i * 3 + k, 2) * box[1], c.z + (hash01(i * 3 + k, 3) - 0.5) * box[2]).lerp(to, e); out.x += Math.cos(a) * w; out.y += Math.sin(a) * w * 0.5; return out; };
    return { object: s0.mesh, update: (f, camera) => s0.update(camera, (i, s) => { const L = 26 + hash01(i, 5) * 26, T = f - at - hash01(i, 6) * L; if (T < 0 || f > at + dur) return; const k = Math.floor(T / L), t = (T % L) / L; place(i, k, t, P); place(i, k, Math.min(1, t + 0.05), Q); Q.sub(P); s.x = P.x; s.y = P.y; s.z = P.z; s.dx = Q.x; s.dy = Q.y; s.dz = Q.z; const big = i % 9 === 0; s.w = big ? 1.5 : 0.16 + hash01(i, 7) * 0.16; s.h = big ? 5 : 1.2 + t * 5; s.a = Math.min(1, t * 5) * Math.min(1, (1 - t) * 5) * (big ? 0.18 : 0.85); }) };
  });
};
