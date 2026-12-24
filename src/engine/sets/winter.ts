// The snowed-in town (23/12), three places of one world: the street, the garden in front of a house, and the rooftops.
//   winterStreet  cobbles with snow, timber houses with lit windows on both sides, lamps, fences, pines, mountains, the moon
//   winterGarden  one house facing +Z at z = -13 with its white garden, fence and trees; the camera can look both ways
//   winterRoofs   the actors stand at y 0 on a flat snowed roof; the other roofs (ROOFS, with room for crowds) spread below
// Everything a close camera sees has relief (surface()), thickness and something on top of it. Houses are merged per material.
import * as THREE from "three";
import { hash01, rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";
import { fbmField } from "../tex/textures";
import { at, ball, box, cyl, lit, matte, pine, surface } from "./kit";

type V3 = [number, number, number];
type Any = Record<string, any>;
const add = (g: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, p: V3, rot: V3 = [0, 0, 0], shadow = true) => {
  const o = new THREE.Mesh(geo, m); o.position.set(...p); o.rotation.set(...rot); o.castShadow = shadow; o.receiveShadow = true; g.add(o); return o;
};
const shade = (hex: string, k: number) => "#" + new THREE.Color(hex).multiplyScalar(k).getHexString();

/** a thick soft slab of snow: rounded edges, lumpy top, flat underneath (centre of the bottom face at 0) */
const drift = (w: number, d: number, t: number, seed: number, lump = 0.25) => {
  const nx = Math.max(4, Math.min(40, Math.round(w * 2.2))), nz = Math.max(4, Math.min(40, Math.round(d * 2.2))), g = new THREE.PlaneGeometry(2, 2, nx, nz), p = g.getAttribute("position"), r = hash01(seed, 3) * 50;
  for (let i = 0; i < p.count; i++) {
    const u = p.getX(i), v = -p.getY(i), ex = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), 9)), 0.42), ez = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(v), 9)), 0.42), x = u * w / 2, z = v * d / 2;
    const n = Math.sin(x * 1.3 + r) * Math.sin(z * 1.7 + r * 2) * 0.5 + Math.sin(x * 3.1 + r * 3) * Math.sin(z * 2.7 + r) * 0.3;
    p.setXYZ(i, x + (Math.abs(u) === 1 ? Math.sin(z * 2.3 + r) * 0.07 : 0), Math.min(ex, ez) * t * (1 + n * lump), z + (Math.abs(v) === 1 ? Math.sin(x * 2.1 + r) * 0.07 : 0));
  }
  g.computeVertexNormals();
  return g;
};
/** snowed ground: flat inside `calm` (a function that says how flat each spot is, 1 = flat), rolling outside */
export const field = (size: number, seg: number, seed: number, high: number, calm: (x: number, z: number) => number) => {
  const g = new THREE.PlaneGeometry(size, size, seg, seg).rotateX(-Math.PI / 2), p = g.getAttribute("position"), n = fbmField(256, seed, 6, 4);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), q = n[(Math.floor((z / size + 0.5) * 1020) & 255) * 256 + (Math.floor((x / size + 0.5) * 1020) & 255)];
    p.setY(i, (q - 0.2) * high * (1 - calm(x, z)));
  }
  g.computeVertexNormals();
  return g;
};

export const snowM = () => { const m = surface("snow", "#c9d6ee", { roughness: 0.92 }); m.side = THREE.DoubleSide; m.userData.snowCap = true; return m; };
/** a window with somebody home: warm light, curtains, the cross of the frame is added as wood */
const glow: Record<string, THREE.CanvasTexture> = {};
const windowTex = (seed: number) => {
  const k = String(seed % 4);
  if (glow[k]) return glow[k];
  const { canvas, ctx } = makeCanvas(128, 160), r = rng(700 + (seed % 4)), g = ctx.createRadialGradient(64, 60, 8, 64, 80, 110);
  g.addColorStop(0, "#fff0bc"); g.addColorStop(0.45, "#ffc061"); g.addColorStop(1, "#b85a22");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 160);
  ctx.fillStyle = "rgba(120,44,20,0.75)"; if (seed % 2) { ctx.fillRect(20, 104, 26, 56); ctx.fillRect(28, 88, 10, 20); } else { ctx.beginPath(); ctx.arc(92, 116, 15, 0, 7); ctx.fill(); ctx.fillRect(84, 126, 16, 34); } // a plant, a jar
  for (const s of [0, 1]) for (let i = 0; i < 4; i++) { ctx.fillStyle = i % 2 ? "rgba(214,70,48,0.85)" : "rgba(170,44,34,0.85)"; const w = 8 + r() * 3; ctx.fillRect(s ? 128 - (i + 1) * 9 : i * 9, 0, w, 160); }
  return (glow[k] = toTexture(canvas));
};
export const winMat = (seed: number, gain: number) => new THREE.MeshBasicMaterial({ map: windowTex(seed), color: new THREE.Color().setScalar(gain) });
/** a round glow without texture steps (the moon's halo covers half the picture) */
const halo = (R: number, color: string, k: number, pow = 2.2) => {
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide, uniforms: { c: { value: new THREE.Color(color).multiplyScalar(k) } },
    vertexShader: "varying vec2 q; void main() { q = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `uniform vec3 c; varying vec2 q; void main() { float n = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453); gl_FragColor = vec4(c * (pow(max(0.0, 1.0 - length(q)), ${pow.toFixed(2)}) + (n - 0.5) * 0.006), 1.0); }` });
  return new THREE.Mesh(new THREE.PlaneGeometry(R * 2, R * 2), m);
};
let DISC: THREE.Texture | null = null;
/** light spilled on the snow: a soft warm pool, cheaper than a lamp for every window */
export const pool = (g: THREE.Object3D, x: number, z: number, w: number, d: number, color: string, k: number, y = 0.05) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: (DISC ??= softDiscTexture(128, 0.02)), color: new THREE.Color(color).multiplyScalar(k), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.renderOrder = 1; m.userData.keep = true; g.add(m); return m;
};
const icicles = (g: THREE.Object3D, x0: number, x1: number, y: number, z: number, seed: number, alongZ = false) => {
  const r = rng(seed), geo: THREE.BufferGeometry[] = [], ice = ICE();
  for (let x = x0; x < x1; x += 0.28 + r() * 0.75) { const l = 0.25 + r() * r() * 1.3, c = new THREE.ConeGeometry(0.05 + l * 0.06, l, 6); c.rotateX(Math.PI); c.translate(alongZ ? z : x, y - l / 2, alongZ ? x : z); geo.push(c); }
  for (const c of geo) add(g, c, ice, [0, 0, 0], [0, 0, 0], false);
};
let ICEM: THREE.MeshStandardMaterial | null = null;
const ICE = () => { ICEM = new THREE.MeshStandardMaterial({ color: "#cfe6ff", roughness: 0.16, metalness: 0.1, emissive: "#5a86c0", emissiveIntensity: 0.25 }); ICEM.userData.snowCap = true; return ICEM; };
/** the same house, lamp or fence in a season without snow: takes off every drift and icicle */
export const thaw = (g: THREE.Object3D) => { const off: THREE.Object3D[] = []; g.traverse((o) => { if (((o as THREE.Mesh).material as THREE.Material | undefined)?.userData?.snowCap) off.push(o); }); for (const o of off) o.removeFromParent(); return g; };

export type Cottage = { w?: number; d?: number; h?: number; wall?: string; kind?: "plaster" | "plank" | "brick"; roof?: string; timber?: string; seed: number; dark?: number; flat?: boolean; fairy?: boolean; far?: boolean; door?: string; attic?: boolean };
/** a timber house facing +Z with a stone foot, beams, shutters, a snowed shingle roof, icicles and a brick chimney. flat = a roof terrace at height h */
export const cottage = (g: THREE.Object3D, c: Cottage) => {
  const w = c.w ?? 12, d = c.d ?? 10, h = c.h ?? 9, r = rng(c.seed * 31 + 7), kind = c.kind ?? (["plaster", "plank", "brick"] as const)[c.seed % 3];
  g.userData.merge = true;
  const wall = kind === "plank" ? surface("plank", c.wall ?? "#8a4a34", { snow: 0 }) : kind === "brick" ? surface("brick", c.wall ?? "#9a5240", { snow: 0 }) : matte(c.wall ?? "#d8c8ac", 0.92);
  const beam = surface("plank", c.timber ?? "#4a3020", { zoom: 1.6 }), beamV = surface("plank", c.timber ?? "#4a3020", { zoom: 1.6, turn: true }), stone = surface("rock", "#6e7280", { zoom: 2.4 }), snow = snowM(), trim = matte("#e6ddcc", 0.7);
  const shut = matte(["#2f5a4a", "#7a2a2a", "#2c4a7a", "#6a4a7a"][c.seed % 4], 0.7), roofM = surface("shingle", c.roof ?? "#6a3a34"), ice = c.far !== true;
  box(g, [w, h, d], [0, 0, 0], wall);
  box(g, [w + 0.5, 1.3, d + 0.5], [0, 0, 0], stone);
  if (kind !== "brick") { // the timber frame, on the front and both sides
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(g, [0.6, h, 0.6], [sx * (w / 2 - 0.08), 0, sz * (d / 2 - 0.08)], beamV);
    for (const y of h > 9 ? [1.2, h / 2 + 0.2, h - 0.5] : [1.2, h - 0.5]) { for (const sz of [-1, 1]) box(g, [w + 0.12, 0.5, 0.42], [0, y, sz * (d / 2)], beam); for (const sx of [-1, 1]) box(g, [0.42, 0.5, d + 0.12], [sx * (w / 2), y, 0], beam); }
    if (kind === "plaster") for (const sx of [-1, 1]) { const b = box(g, [0.36, h * 0.42, 0.34], [sx * (w / 2 - 1.3), h * 0.55, d / 2 + 0.02], beamV); b.rotation.z = sx * 0.55; }
  }
  // door: stone step, frame, planks, iron, a lantern and a wreath
  const dx = (c.seed % 2 ? -1 : 1) * w * 0.2, z1 = d / 2;
  box(g, [3.6, 0.45, 2.0], [dx, 0, z1 + 0.9], stone); add(g, drift(3.2, 0.8, 0.22, c.seed), snow, [dx, 0.44, z1 + 0.35]);
  box(g, [2.9, 5.4, 0.34], [dx, 0.4, z1], beamV); box(g, [2.25, 4.8, 0.46], [dx, 0.4, z1], surface("plank", c.door ?? "#7a2f24", { turn: true, zoom: 1.5 }));
  const iron = surface("metal", "#5a5c66"); for (const y of [1.4, 4.0]) box(g, [1.9, 0.18, 0.54], [dx - 0.1, y, z1], iron); ball(g, 0.14, [dx + 0.82, 2.6, z1 + 0.32], surface("metal", "#d8a850"), 2);
  add(g, new THREE.TorusGeometry(0.5, 0.17, 8, 18), matte("#2f5a34", 0.95), [dx, 4.15, z1 + 0.34]); ball(g, 0.12, [dx, 3.7, z1 + 0.5], matte("#d83a30", 0.5), 1);
  box(g, [3.4, 0.25, 1.5], [dx, 6.0, z1 + 0.6], beam); add(g, drift(3.5, 1.55, 0.4, c.seed + 5), snow, [dx, 6.24, z1 + 0.62]); if (ice) icicles(g, dx - 1.6, dx + 1.6, 6.0, z1 + 1.3, c.seed + 90);
  box(g, [0.5, 0.7, 0.5], [dx + 1.95, 4.2, z1 + 0.4], lit("#ffd890", 1.5)); box(g, [0.64, 0.14, 0.64], [dx + 1.95, 4.9, z1 + 0.4], iron); box(g, [0.64, 0.14, 0.64], [dx + 1.95, 4.06, z1 + 0.4], iron);
  pool(g, dx, z1 + 2.8, 9, 7, "#ff9a48", 0.34);
  // windows
  const win = (x: number, y: number, on: boolean, ww = 2.4, hh = 2.6) => {
    box(g, [ww + 0.6, hh + 0.6, 0.3], [x, y - 0.3, z1 + 0.02], trim);
    add(g, new THREE.PlaneGeometry(ww, hh), on ? winMat(c.seed + Math.round(x), 1.35) : new THREE.MeshStandardMaterial({ color: "#1b2740", roughness: 0.12, metalness: 0.2 }), [x, y + hh / 2, z1 + 0.2], [0, 0, 0], false);
    box(g, [0.13, hh, 0.14], [x, y, z1 + 0.22], trim); box(g, [ww, 0.13, 0.14], [x, y + hh * 0.52, z1 + 0.22], trim);
    box(g, [ww + 1, 0.24, 0.75], [x, y - 0.42, z1 + 0.28], beam); add(g, drift(ww + 0.9, 0.7, 0.3, c.seed + x * 3 + y), snow, [x, y - 0.19, z1 + 0.32]);
    for (const k of [-1, 1]) { box(g, [0.95, hh + 0.35, 0.16], [x + k * (ww / 2 + 0.82), y - 0.15, z1 + 0.12], shut); for (let i = 0; i < 5; i++) box(g, [0.72, 0.1, 0.2], [x + k * (ww / 2 + 0.82), y + 0.2 + i * hh * 0.19, z1 + 0.16], shut); }
    if (on) pool(g, x, z1 + 2.4, 5.5, 6, "#ff9a48", 0.2);
  };
  const two = h > 9, on = () => r() > (c.dark ?? 0.25);
  win(-dx * 1.35, 2.4, on());
  if (two) { win(-w * 0.27, h * 0.5 + 1.5, on()); win(w * 0.27, h * 0.5 + 1.5, on()); }
  for (const sx of [-1, 1]) { // side windows, simpler
    const lit0 = on(), y = two ? h * 0.5 + 1.5 : 2.6; box(g, [0.3, 3, 2.9], [sx * w / 2, y - 0.3, 0], trim);
    add(g, new THREE.PlaneGeometry(2.3, 2.4), lit0 ? winMat(c.seed + 1, 1.3) : new THREE.MeshStandardMaterial({ color: "#1b2740", roughness: 0.12 }), [sx * (w / 2 + 0.17), y + 1.2, 0], [0, sx * Math.PI / 2, 0], false); box(g, [0.36, 2.4, 0.13], [sx * w / 2, y, 0], trim);
  }
  if (c.flat) { // a terrace: planks, a parapet with snow on it, a hatch
    box(g, [w + 1.2, 0.6, d + 1.2], [0, h - 0.6, 0], beam);
    add(g, drift(w + 1.1, d + 1.1, 0.24, c.seed + 11, 0.4), snow, [0, h - 0.12, 0]);
    for (const [ww, dd, x, z] of [[w + 1.2, 0.4, 0, -d / 2 - 0.4], [0.4, d + 1.2, -w / 2 - 0.4, 0], [0.4, d + 1.2, w / 2 + 0.4, 0]] as const) { box(g, [ww, 1.1, dd], [x, h, z], beam); add(g, drift(ww + 0.15, dd + 0.3, 0.36, c.seed + x), snow, [x, h + 1.08, z]); }
    if (ice) icicles(g, -w / 2 - 0.5, w / 2 + 0.5, h - 0.6, d / 2 + 0.55, c.seed + 91);
  } else { // gable roof: shingles, snow with thick lips, boards, icicles
    const rise = h * 0.5 + 1, half = w / 2 + 1.1, len = Math.hypot(rise, half), ang = Math.atan2(rise, half), dd = d + 2.2;
    const tri = new THREE.ExtrudeGeometry(new THREE.Shape([new THREE.Vector2(-w / 2, 0), new THREE.Vector2(w / 2, 0), new THREE.Vector2(0, rise * (w / 2) / half)]), { depth: d - 0.1, bevelEnabled: false });
    add(g, tri, wall, [0, h, -d / 2 + 0.05]);
    for (const sx of [-1, 1]) {
      const s = new THREE.Group(); s.position.set(sx * half / 2, h + rise / 2 - 0.1, 0); s.rotation.z = -sx * ang; g.add(s);
      box(s, [len, 0.42, dd], [0, 0, 0], roofM); add(s, drift(len + 0.25, dd + 0.2, 0.62 + hash01(c.seed, sx + 3) * 0.3, c.seed + sx, 0.3), snow, [-sx * 0.12, 0.38, 0]);
      const b = new THREE.Group(); b.position.set(sx * half / 2, h + rise / 2 - 0.35, 0); b.rotation.z = -sx * ang; g.add(b); for (const z of [-dd / 2, dd / 2]) box(b, [len + 0.1, 0.7, 0.24], [0, -0.1, z], beam);
      if (ice) icicles(g, -dd / 2, dd / 2, h - 0.1, sx * (half + 0.05), c.seed + sx * 7, true);
    }
    add(g, drift(2.2, dd + 0.3, 0.7, c.seed + 21), snow, [0, h + rise - 0.25, 0]);
    if (c.attic !== false) { add(g, new THREE.CircleGeometry(0.95, 24), winMat(c.seed + 2, on() ? 1.35 : 0.12), [0, h + rise * 0.36, d / 2 + 0.06], [0, 0, 0], false); add(g, new THREE.TorusGeometry(1, 0.17, 8, 24), trim, [0, h + rise * 0.36, d / 2 + 0.1]); box(g, [1.9, 0.12, 0.12], [0, h + rise * 0.36 - 0.06, d / 2 + 0.12], trim); box(g, [0.12, 1.9, 0.12], [0, h + rise * 0.36 - 0.95, d / 2 + 0.12], trim); }
    const cx = -Math.sign(dx) * w * 0.24, cy = h + rise * 0.3; box(g, [1.9, rise * 0.95 + 1.6, 1.9], [cx, cy, -d * 0.15], surface("brick", "#8e4a3c", { zoom: 1.3 })); box(g, [2.3, 0.4, 2.3], [cx, cy + rise * 0.95 + 1.5, -d * 0.15], stone); add(g, drift(2.3, 2.3, 0.45, c.seed + 9), snow, [cx, cy + rise * 0.95 + 1.88, -d * 0.15]);
  }
  if (c.fairy) for (let i = 0; i <= 16; i++) ball(g, 0.14, [-w / 2 - 0.6 + i * (w + 1.2) / 16, h - 0.35 - Math.abs(Math.sin(i * Math.PI / 4)) * 0.55, d / 2 + 1.25], lit(["#ff5a4a", "#ffc84a", "#5ae08a", "#5ab4ff"][i % 4], 1.5), 0);
  return g;
};

/** an old iron street lamp with snow on its hat; `light` = a real light, otherwise only the glow */
export const lampPost = (g: THREE.Object3D, light: number, on = true) => {
  const iron = surface("metal", "#3a3e4a", { snow: 0.4 }); g.userData.merge = true;
  cyl(g, 0.55, 0.7, [0, 0, 0], iron, 8, 0.4); cyl(g, 0.17, 6.6, [0, 0.6, 0], iron, 8, 0.13); for (const y of [1.3, 6.6]) cyl(g, 0.27, 0.24, [0, y, 0], iron, 8);
  box(g, [1.5, 0.12, 0.12], [0, 6.2, 0], iron); cyl(g, 0.34, 0.2, [0, 7.1, 0], iron, 6, 0.5);
  const glass = cyl(g, 0.36, 1.1, [0, 7.3, 0], on ? lit("#ffd084", 2.1) : matte("#1a2236", 0.2), 6, 0.55); glass.castShadow = false;
  for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; box(g, [0.07, 1.15, 0.07], [Math.cos(a) * 0.5, 7.28, Math.sin(a) * 0.5], iron); }
  cyl(g, 0.78, 0.5, [0, 8.4, 0], iron, 6, 0.12); add(g, drift(1.35, 1.35, 0.42, 4), snowM(), [0, 8.58, 0]);
  if (!on) return g;
  pool(g, 0, 0, 13, 13, "#ff9c4a", 0.36, 0.06);
  const h = new THREE.Sprite(new THREE.SpriteMaterial({ map: (DISC ??= softDiscTexture(128, 0.02)), color: new THREE.Color("#ff9c4a").multiplyScalar(0.34), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); h.scale.setScalar(5.5); h.position.y = 7.8; g.add(h);
  if (light) { const l = new THREE.PointLight("#ffa85a", light, 26, 1.7); l.position.y = 7.6; g.add(l); }
  return g;
};
/** wooden fence from a to b with snow on every post */
export const fence = (parent: THREE.Object3D, a: [number, number], b: [number, number], seed: number) => {
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]), g = at(parent, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, THREE.MathUtils.radToDeg(-Math.atan2(b[1] - a[1], b[0] - a[0]))), wood = surface("plank", "#6a4c36", { turn: true, zoom: 2 }), rail = surface("plank", "#6a4c36", { zoom: 2 }), snow = snowM(), r = rng(seed);
  g.userData.merge = true;
  for (const y of [0.9, 2.1]) box(g, [L, 0.24, 0.16], [0, y, -0.12], rail);
  for (let x = -L / 2 + 0.3; x < L / 2; x += 0.78) { const h = 2.7 + r() * 0.35, p = box(g, [0.52, h, 0.18], [x, 0, 0], wood); p.rotation.z = (r() - 0.5) * 0.08; add(g, drift(0.62, 0.36, 0.28, seed + x * 9), snow, [x, h - 0.02, 0]); }
  add(g, drift(L, 1.7, 0.75, seed + 3, 0.5), snow, [0, -0.05, 0.1]);
  return g;
};
const snowman = (g: THREE.Object3D, seed: number) => {
  const s = snowM(), k = matte("#17171c", 0.6), red = matte("#c83a34", 0.95); g.userData.merge = true;
  for (const [R, y] of [[1.45, 1.2], [1.05, 3.2], [0.75, 4.75]]) add(g, new THREE.IcosahedronGeometry(R, 4), s, [0, y, 0]);
  for (const x of [-0.26, 0.26]) ball(g, 0.1, [x, 4.95, 0.68], k, 1); for (let i = 0; i < 5; i++) ball(g, 0.06, [-0.28 + i * 0.14, 4.5 - Math.sin(i * 0.78) * 0.12, 0.73], k, 1); for (const y of [2.8, 3.3]) ball(g, 0.1, [0, y, 1.02], k, 1);
  add(g, new THREE.ConeGeometry(0.13, 0.75, 8), matte("#e8782a", 0.8), [0, 4.75, 1.0], [Math.PI / 2, 0, 0]);
  add(g, new THREE.TorusGeometry(0.72, 0.2, 8, 20), red, [0, 4.1, 0], [Math.PI / 2, 0, 0]); box(g, [0.4, 1.3, 0.2], [0.5, 2.85, 0.85], red);
  cyl(g, 0.72, 0.8, [0, 5.35, 0], k, 16); cyl(g, 1.05, 0.12, [0, 5.32, 0], k, 18);
  for (const sx of [-1, 1]) { const a = cyl(g, 0.07, 1.9, [sx * 1.7, 3.0, 0], matte("#4a3426", 0.9), 6, 0.04); a.rotation.z = -sx * (1.0 + (seed % 3) * 0.12); }
  return g;
};
export const barrel = (g: THREE.Object3D, k = 1) => { const w = surface("plank", "#7a5434", { turn: true, zoom: 2.4 }), i = surface("metal", "#4a4c56"); g.userData.merge = true; cyl(g, 0.75 * k, 1.0 * k, [0, 0, 0], w, 16, 0.95 * k); cyl(g, 0.95 * k, 1.0 * k, [0, k, 0], w, 16, 0.75 * k); for (const y of [0.25, 0.92, 1.6]) cyl(g, (y > 0.5 && y < 1.2 ? 0.98 : 0.86) * k, 0.14 * k, [0, y * k, 0], i, 16); add(g, drift(1.5 * k, 1.5 * k, 0.4 * k, 6), snowM(), [0, 1.98 * k, 0]); return g; };
export const crate = (g: THREE.Object3D, s: number, seed: number) => { const w = surface("plank", "#8a6440", { zoom: 2 }), e = surface("plank", "#5e4028", { zoom: 2 }); g.userData.merge = true; box(g, [s, s, s], [0, 0, 0], w); for (const x of [-1, 1]) for (const z of [-1, 1]) box(g, [0.2, s + 0.06, 0.2], [x * s / 2, 0, z * s / 2], e); for (const y of [0, s - 0.16]) { box(g, [s + 0.14, 0.2, s + 0.14], [0, y, 0], e); } add(g, drift(s + 0.15, s + 0.15, 0.36, seed), snowM(), [0, s + 0.02, 0]); return g; };
export const logs = (g: THREE.Object3D) => { const b = surface("plank", "#5e4430", { zoom: 2 }), e = matte("#c89a66", 0.9); g.userData.merge = true; for (let row = 0; row < 4; row++) for (let i = 0; i < 6 - row; i++) { const x = (i - (5 - row) / 2) * 0.86, y = 0.42 + row * 0.74; add(g, new THREE.CylinderGeometry(0.42, 0.42, 3, 12), b, [x, y, 0], [Math.PI / 2, 0, 0]); add(g, new THREE.CylinderGeometry(0.34, 0.34, 3.06, 12), e, [x, y, 0], [Math.PI / 2, 0, 0]); } add(g, drift(3.2, 3.1, 0.7, 8), snowM(), [0, 3.0, 0]); return g; };
const sled = (g: THREE.Object3D) => { const red = surface("plank", "#b8342c", { zoom: 2, snow: 0.3 }), i = surface("metal", "#8a8e9a"); g.userData.merge = true; for (const x of [-0.8, 0, 0.8]) box(g, [0.62, 0.14, 3.6], [x, 0.8, 0], red); for (const x of [-1, 1]) { box(g, [0.14, 0.14, 4], [x * 0.95, 0.05, 0], i); for (const z of [-1.2, 1.2]) box(g, [0.12, 0.7, 0.12], [x * 0.95, 0.12, z], i); const t = add(g, new THREE.TorusGeometry(0.42, 0.07, 6, 12, Math.PI), i, [x * 0.95, 0.5, 2.0], [0, Math.PI / 2, -Math.PI / 2]); t.rotation.set(0, -Math.PI / 2, -Math.PI / 2); } return g; };
const footprints = (parent: THREE.Object3D, pts: [number, number][], every = 1.35) => {
  const at0: THREE.Matrix4[] = [], M = new THREE.Object3D(); let side = 1;
  for (let i = 1; i < pts.length; i++) { const [x0, z0] = pts[i - 1], [x1, z1] = pts[i], L = Math.hypot(x1 - x0, z1 - z0), a = Math.atan2(x1 - x0, z1 - z0); for (let q = 0; q < L; q += every) { const u = q / L; side = -side; M.position.set(x0 + (x1 - x0) * u + Math.cos(a) * side * 0.42, 0.05, z0 + (z1 - z0) * u - Math.sin(a) * side * 0.42); M.rotation.set(-Math.PI / 2, 0, a); M.scale.set(1, 1.5, 1); M.updateMatrix(); at0.push(M.matrix.clone()); } }
  const im = new THREE.InstancedMesh(new THREE.CircleGeometry(0.42, 14), new THREE.MeshBasicMaterial({ map: (DISC ??= softDiscTexture(128, 0.02)), color: "#24365e", transparent: true, opacity: 0.6, depthWrite: false }), at0.length); at0.forEach((m, i) => im.setMatrixAt(i, m)); im.renderOrder = 1; im.frustumCulled = false; parent.add(im);
};

/** the far world: snowed mountains, a forest line, the moon with its halo, stars */
export const winterSky = (scene: THREE.Object3D, p: Any) => {
  const r = rng(p.seed ?? 5);
  if (p.mountains !== false) for (let i = 0; i < 11; i++) {
    const R = 150 + r() * 130, H = 120 + r() * 170, a = (p.view ?? 0) + (i - 5) * 0.3 + (r() - 0.5) * 0.15, D = 620 + r() * 260, g = new THREE.ConeGeometry(R, H, 44, 26), q = g.getAttribute("position"), n = fbmField(128, 300 + i, 5, 5, 0.6);
    for (let k = 0; k < q.count; k++) { const y = q.getY(k) / H + 0.5, t = Math.atan2(q.getZ(k), q.getX(k)), v = n[((Math.floor((t / 6.2832 + 0.5) * 128) & 127) + (Math.floor(y * 90) & 127) * 128)], f = 1 + (v - 0.5) * 1.5 * Math.min(1, (1 - y) * 3); q.setXYZ(k, q.getX(k) * f, q.getY(k) + (v - 0.5) * H * 0.16 * (1 - y), q.getZ(k) * f); }
    g.computeVertexNormals();
    const m = surface("rock", p.rock ?? "#3a4766", { zoom: 0.12, snow: 1.2 }); m.fog = false; const o = add(scene, g, m, [Math.sin(a) * D, H / 2 - 30, -Math.cos(a) * D], [0, r() * 6, 0], false); o.receiveShadow = false;
  }
  if (p.stars !== false) {
    const N = 900, pos = new Float32Array(N * 3), col = new Float32Array(N * 3), v = new THREE.Vector3();
    for (let i = 0; i < N; i++) { const u = r() * Math.PI * 2, y = 0.06 + r() * 0.94; v.set(Math.cos(u) * Math.sqrt(1 - y * y), y, Math.sin(u) * Math.sqrt(1 - y * y)).multiplyScalar(3000); pos.set([v.x, v.y, v.z], i * 3); const k = 0.25 + Math.pow(r(), 5) * 2.4, w = r(); col.set([k * (0.8 + 0.2 * w), k * 0.92, k * (1.15 - 0.2 * w)], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    const s = new THREE.Points(g, new THREE.PointsMaterial({ size: 11, map: (DISC ??= softDiscTexture(128, 0.02)), vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); s.frustumCulled = false; s.renderOrder = -900; scene.add(s);
  }
  if (p.moon !== null) {
    const mp = (p.moon ?? [-210, 330, -900]) as V3, R = p.moonSize ?? 62, { canvas, ctx } = makeCanvas(512, 256), q = rng(77); ctx.fillStyle = "#e9eefc"; ctx.fillRect(0, 0, 512, 256);
    for (let i = 0; i < 46; i++) { const x = q() * 512, y = 30 + q() * 196, s = 4 + q() * q() * 44; ctx.fillStyle = `rgba(${150 + q() * 40},${165 + q() * 40},${205 + q() * 30},${0.18 + q() * 0.3})`; ctx.beginPath(); ctx.arc(x, y, s, 0, 7); ctx.fill(); }
    const m = new THREE.Mesh(new THREE.SphereGeometry(R, 40, 24), new THREE.MeshBasicMaterial({ map: toTexture(canvas), color: new THREE.Color("#dfe8ff").multiplyScalar(1.25), fog: false })); m.position.set(...mp); m.renderOrder = -800; scene.add(m);
    for (const [k, a, e] of [[2.6, 0.5, 2.4], [6.5, 0.3, 2.6]]) { const h = halo(R * k, "#7fa4ff", a, e); h.position.set(...mp); h.lookAt(0, 0, 0); h.renderOrder = -850; scene.add(h); }
  }
};
const forest = (scene: THREE.Object3D, n: number, seed: number, where: (r: () => number) => [number, number] | null, y = 0) => {
  const r = rng(seed); for (let i = 0; i < n; i++) { const q = where(r), s = 0.9 + r() * 0.9, yaw = r() * 360; if (!q) continue; const g = at(scene, q[0], q[1], yaw, y); g.userData.merge = true; pine(g, ["#24483a", "#2c5240", "#1f3f38"][i % 3], s); }
};
const WALLS = ["#d9c7a6", "#7e4030", "#9c5844", "#c9b7a0", "#54606e", "#8a5240", "#d6b896", "#3f5a58", "#a5604a"], ROOF = ["#5a3230", "#3c4458", "#5e4636", "#46384a"];
const home = (i: number, o: Partial<Cottage> = {}): Cottage => ({ seed: i, wall: undefined, roof: ROOF[i % 4], h: 8.6 + (i % 3) * 1.9, w: 11 + (i % 4), d: 10 + (i % 2) * 2, fairy: i % 3 === 0, ...o, ...(o.wall ? {} : { wall: WALLS[(i * 3 + (i % 3)) % 9] }) });

export const buildWinterStreet = (scene: THREE.Scene, p: Any) => {
  scene.userData.snow = p.snow ?? 1; winterSky(scene, p);
  const on = p.lamps !== false, snow = snowM(), W = 6.4;
  add(scene, field(420, 150, 21, 7, (x, z) => Math.max(Math.abs(x) < 34 && z > -95 ? 1 : 0, 0)), snow, [0, -0.02, -60], [0, 0, 0], false);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(W * 2, 190).rotateX(-Math.PI / 2), surface("cobble", "#6b7186")); road.position.set(0, 0.04, -60); road.receiveShadow = true; scene.add(road);
  for (const sx of [-1, 1]) { // kerb stones and the bank of shovelled snow along them
    const g = at(scene, 0, 0); g.userData.merge = true; const st = surface("rock", "#868b9c", { zoom: 2.4, snow: 0.7 });
    for (let z = 26, i = 0; z > -100; z -= 2.1, i++) box(g, [0.8, 0.42 + hash01(i, 4) * 0.12, 2.0], [sx * (W + 0.35), 0, z], st);
    for (let z = 24, i = 0; z > -100; z -= 7, i++) add(g, drift(3 + hash01(i, 9 + sx) * 1.6, 8.4, 0.75 + hash01(i, 11 + sx) * 0.7, i * 5 + sx, 0.5), snow, [sx * (W + 2.2), -0.05, z]);
  }
  const n = p.houses ?? 6;
  for (let i = 0; i < n; i++) for (const sx of [-1, 1]) { const k = i * 2 + (sx > 0 ? 1 : 0) + (p.seed ?? 1), z = 6 - i * 16.5 - (sx > 0 ? 6 : 0); cottage(at(scene, sx * (17.5 + (k % 3)), z, -sx * 90), home(k, { far: i > 2, dark: p.dark ?? 0.2 })); }
  if (p.end !== false) cottage(at(scene, -1, -108, 0), home(4, { w: 16, h: 13, d: 12, far: true, dark: 0 }));
  for (let i = 0; i < 6; i++) lampPost(at(scene, (i % 2 ? 1 : -1) * (W + 1.1), 1 - i * 13), on && i < 3 ? (p.lampLight ?? 26) : 0, on && i >= (p.lampsOut ?? 0));
  snowman(at(scene, -10.6, -4.5, 40), 1); barrel(at(scene, 9.4, 4.6)); barrel(at(scene, 10.6, 3.2), 0.85); crate(at(scene, 9.3, -8.8, 14), 1.9, 4); crate(at(scene, 11, -9.6, -20), 1.5, 5); logs(at(scene, -11.4, 5.2, 90)); sled(at(scene, 9.6, -3.2, 28));
  footprints(scene, p.steps ?? [[1.5, 20], [0.6, 4], [1.2, -20], [-0.4, -60]]); footprints(scene, [[-2.6, 18], [-3.2, -14], [-2.2, -50]]);
  forest(scene, 46, 31, (r) => { const s = r() < 0.5 ? -1 : 1, x = s * (30 + r() * 46), z = 20 - r() * 150; return [x, z]; }, -0.3);
};

export const buildWinterGarden = (scene: THREE.Scene, p: Any) => {
  scene.userData.snow = p.snow ?? 1; winterSky(scene, p);
  add(scene, field(420, 150, 23, 8, (x, z) => (Math.abs(x) < 44 && Math.abs(z) < 46 ? 1 : 0)), snowM(), [0, -0.02, 0], [0, 0, 0], false);
  cottage(at(scene, 0, -13), { seed: 2, w: 15, d: 11, h: 11.5, wall: "#d9c7a6", kind: "plaster", roof: "#5a3230", fairy: true, dark: p.dark ?? 0, door: "#2f5f7a" });
  for (const [x, z, y, i] of [[-24, -16, 18, 4], [25, -18, -16, 7], [-26, 20, 120, 5], [27, 22, -125, 9], [-9, 44, 180, 8], [11, 46, 178, 6]] as const) cottage(at(scene, x, z, y), home(i, { far: Math.abs(z) > 30, dark: 0.35 }));
  const path = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 30).rotateX(-Math.PI / 2), surface("cobble", "#6b7186", { snow: 1.25 })); path.position.set(3, 0.035, 8.5); path.receiveShadow = true; scene.add(path);
  fence(scene, [-17, 22], [1, 22], 3); fence(scene, [5, 22], [17, 22], 4); fence(scene, [-17, -8], [-17, 22], 5); fence(scene, [17, 22], [17, -8], 6);
  lampPost(at(scene, -13.5, 24.5), p.lampLight ?? 24, p.lamps !== false); lampPost(at(scene, 9.4, -4), 0, p.lamps !== false);
  snowman(at(scene, -9.6, -2, 25), 2); sled(at(scene, 8.8, -4.6, -30)); logs(at(scene, -12.4, -12, 0)); barrel(at(scene, 10.6, -6.4));
  footprints(scene, [[3, 20], [2.6, 6], [3, -5]]); footprints(scene, [[-9, -1], [-3, 3], [2.4, 5]]);
  forest(scene, 60, 33, (r) => { const a = r() * 6.283, d = 48 + r() * 50; return [Math.cos(a) * d, Math.sin(a) * d]; }, -0.3);
};

/** flat roofs around the main one where a crowd can stand: centre x, z, width, depth, height of the floor (the main roof is 0) */
export const ROOFS: [number, number, number, number, number][] = [[-20, -5, 13, 11, -1.6], [19, -8, 12, 11, -0.8], [-11, -24, 13, 10, -2.8], [8, -27, 14, 11, -1.8], [-31, -26, 13, 11, -3.4], [28, -30, 13, 11, -2.6], [-3, -46, 15, 11, -4.0], [-24, -48, 13, 10, -3.2], [20, -50, 14, 11, -3.6]];
export const buildWinterRoofs = (scene: THREE.Scene, p: Any) => {
  scene.userData.snow = p.snow ?? 1; winterSky(scene, { ...p, moon: p.moon === undefined ? [-260, 300, -900] : p.moon });
  const G = -13, snow = snowM();
  add(scene, field(460, 120, 25, 9, (x, z) => (Math.abs(x) < 50 && z > -110 && z < 40 ? 1 : 0)), snow, [0, G, -40], [0, 0, 0], false);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(7, 130).rotateX(-Math.PI / 2), surface("cobble", "#6b7186")); road.position.set(0, G + 0.05, -60); scene.add(road);
  // our roof: boards under trodden snow, parapet, brick chimney with a lid, hatch, weather vane, a string of lights
  const g = at(scene, 0, 0); g.userData.merge = true; const beam = surface("plank", "#4a3020", { zoom: 1.6 }), wood = surface("plank", "#7a5a3e", { snow: 0.7 }), brick = surface("brick", "#8e4a3c", { zoom: 1.2 }), iron = surface("metal", "#4a4e5c");
  box(g, [18, 12.4, 13], [0, G, -0.5], surface("plank", "#7e4030", { snow: 0 })); box(g, [19.4, 0.6, 14.4], [0, -0.78, -0.5], wood); add(g, drift(19.2, 14.2, 0.2, 7, 0.5), snow, [0, -0.14, -0.5]);
  for (const [w, d, x, z] of [[19.4, 0.5, 0, -7.6], [0.5, 14.4, -9.6, -0.5], [0.5, 14.4, 9.6, -0.5]] as const) { box(g, [w, 1.5, d], [x, 0, z], beam); add(g, drift(w + 0.2, d + 0.45, 0.5, x + z, 0.35), snow, [x, 1.46, z]); add(g, drift(w > 1 ? w : 1.7, d > 1 ? d : 1.7, 0.55, x - z, 0.6), snow, [x - Math.sign(x) * 0.7, 0, z + (z < -5 ? 0.7 : 0)]); }
  box(g, [2.8, 5.4, 2.4], [-6.6, 0, -5], brick); box(g, [3.4, 0.5, 3], [-6.6, 5.4, -5], surface("rock", "#7a7f90", { zoom: 2 })); for (const x of [-7.3, -5.9]) { cyl(g, 0.45, 1.3, [x, 5.9, -5], matte("#a85a3e", 0.9), 12); } add(g, drift(3.4, 3, 0.55, 12), snow, [-6.6, 5.88, -5]);
  box(g, [3.4, 0.9, 3], [6, 0, -4.8], wood); const lid = box(g, [3.5, 0.2, 3.1], [6, 1.6, -6.0], wood); lid.rotation.x = -0.9; box(g, [2.6, 0.1, 2.2], [6, 0.86, -4.8], lit("#ffb45a", 1.2));
  cyl(g, 0.09, 4.2, [0, 1.5, -7.6], iron, 6); box(g, [2.6, 0.1, 0.1], [0, 4.6, -7.6], iron); add(g, new THREE.ConeGeometry(0.3, 0.8, 3), iron, [1.5, 4.65, -7.6], [0, 0, -Math.PI / 2]); box(g, [0.9, 0.7, 0.07], [-1.1, 4.3, -7.6], iron);
  for (let i = 0; i <= 26; i++) ball(g, 0.15, [-9.3 + i * 18.6 / 26, 1.35 - Math.abs(Math.sin(i * Math.PI / 6.5)) * 0.6, -7.25], lit(["#ff5a4a", "#ffc84a", "#5ae08a", "#5ab4ff"][i % 4], 1.5), 0);
  icicles(g, -9.6, 9.6, -0.5, 6.75, 77); const hl = new THREE.PointLight("#ff9c4a", p.hatch ?? 14, 16, 1.6); hl.position.set(6, 2.4, -3.8); scene.add(hl);
  ROOFS.forEach(([x, z, w, d, y], i) => { cottage(at(scene, x, z, 0, G), { ...home(i + 3, { w, d, h: y - G, flat: true, far: i > 3, dark: p.dark ?? 0.25 }), fairy: i % 2 === 0 }); });
  for (const [x, z, yaw, i, h] of [[-44, -8, 70, 1, 9], [42, -12, -70, 2, 9], [-46, -52, 40, 3, 11], [44, -56, -40, 8, 10], [2, -72, 0, 6, 12], [-22, -76, 10, 4, 10], [26, -78, -12, 5, 11], [-62, -30, 80, 7, 10], [62, -36, -80, 9, 10]] as const) cottage(at(scene, x, z, yaw, G), home(i, { h, far: true, dark: 0.3 }));
  for (const [x, z] of [[-5.4, -14], [5.6, -36], [-5.6, -56]] as const) lampPost(at(scene, x, z, 0, G), 0, p.lamps !== false);
  forest(scene, 60, 35, (r) => { const a = -Math.PI * r(), d = 85 + r() * 70; return [Math.cos(a) * d, Math.sin(a) * d - 20]; }, G);
};
