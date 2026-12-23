// A town on a cliff over the sea (24/12), two places of one world where everybody can throw something:
//   seaTown      the square at the edge: cobbles, plaster houses with tiled roofs on both sides, lanterns, a low wall and the sea
//                beyond it (the camera looks to -Z over the water; behind the actors, +Z, the street climbs to the clock tower)
//   throwYard    the school yard where power is practised: flagstones with a painted target, the scarred wall behind it (z -9)
//                and, facing it, the school with its arches and the flags of fire, ice and lightning (z +34)
// Params: moon ([x, y, z] or null), moonSize, stars, lamps, lampLight, dark (share of windows out), sea (colour), glitter [x, z]
import * as THREE from "three";
import { hash01, rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";
import { NOISE } from "../vfx/energy";
import { at, ball, box, cyl, lit, matte, surface } from "./kit";
import { winterSky } from "./winter";

type V3 = [number, number, number];
type Any = Record<string, any>;
const add = (g: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, p: V3, rot: V3 = [0, 0, 0], shadow = true) => {
  const o = new THREE.Mesh(geo, m); o.position.set(...p); o.rotation.set(...rot); o.castShadow = shadow; o.receiveShadow = true; g.add(o); return o;
};
const tone = (hex: string, k: number) => "#" + new THREE.Color(hex).multiplyScalar(k).getHexString();

/** old plaster: warm patches, damp at the foot, cracks and a few bare bricks */
const plasters = new Map<string, THREE.CanvasTexture>();
const plaster = (color: string, seed: number) => {
  const key = color + (seed % 3); let t = plasters.get(key);
  if (!t) {
    const S = 512, { canvas, ctx } = makeCanvas(S), r = rng(seed % 3 + 40);
    ctx.fillStyle = color; ctx.fillRect(0, 0, S, S);
    for (let i = 0; i < 70; i++) { const x = r() * S, y = r() * S, R = 20 + r() * 90, g = ctx.createRadialGradient(x, y, 0, x, y, R), c = r() < 0.5 ? "255,240,214" : "96,60,40"; g.addColorStop(0, `rgba(${c},${0.05 + r() * 0.09})`); g.addColorStop(1, `rgba(${c},0)`); ctx.fillStyle = g; ctx.fillRect(x - R, y - R, R * 2, R * 2); }
    const damp = ctx.createLinearGradient(0, S, 0, S * 0.72); damp.addColorStop(0, "rgba(70,60,60,0.45)"); damp.addColorStop(1, "rgba(70,60,60,0)"); ctx.fillStyle = damp; ctx.fillRect(0, 0, S, S);
    for (let k = 0; k < 4; k++) { // where the plaster fell off
      const x = 40 + r() * (S - 140), y = 60 + r() * (S - 160); ctx.save(); ctx.beginPath(); for (let i = 0; i < 11; i++) { const a = i / 11 * 6.283, q = 22 + r() * 22; ctx.lineTo(x + Math.cos(a) * q * 1.4, y + Math.sin(a) * q); } ctx.closePath(); ctx.fillStyle = "#6e4434"; ctx.fill(); ctx.clip();
      for (let j = -4; j < 5; j++) for (let i = -4; i < 5; i++) { ctx.fillStyle = tone("#b8694a", 0.8 + r() * 0.4); ctx.fillRect(x + i * 22 + (j & 1) * 11, y + j * 11, 19, 8); } ctx.restore();
    }
    ctx.strokeStyle = "rgba(60,40,34,0.5)"; for (let k = 0; k < 5; k++) { let x = r() * S, y = r() * S; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(x, y); for (let i = 0; i < 7; i++) { x += (r() - 0.5) * 50; y += r() * 34; ctx.lineTo(x, y); } ctx.stroke(); }
    t = toTexture(canvas); plasters.set(key, t);
  }
  return new THREE.MeshStandardMaterial({ map: t, bumpMap: t, bumpScale: 0.8, roughness: 0.94 });
};
const homes: Record<string, THREE.CanvasTexture> = {};
/** a lit window: warm room, curtains, now and then somebody's shape */
const warmPane = (seed: number) => {
  const k = String(seed % 4); if (homes[k]) return homes[k];
  const { canvas, ctx } = makeCanvas(128, 176), g = ctx.createRadialGradient(64, 70, 6, 64, 90, 120), r = rng(910 + (seed % 4));
  g.addColorStop(0, "#fff2c4"); g.addColorStop(0.5, "#ffb95a"); g.addColorStop(1, "#a8481e"); ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 176);
  if (seed % 4 === 1) { ctx.fillStyle = "rgba(80,30,16,0.75)"; ctx.fillRect(48, 96, 34, 80); ctx.fillRect(52, 72, 24, 26); }
  for (const s of [0, 1]) for (let i = 0; i < 3; i++) { ctx.fillStyle = i % 2 ? "rgba(250,236,208,0.85)" : "rgba(226,204,170,0.85)"; ctx.fillRect(s ? 128 - (i + 1) * 11 : i * 11, 0, 10 + r() * 2, 176); }
  return (homes[k] = toTexture(canvas));
};
let DISC: THREE.Texture | null = null;
const pool = (g: THREE.Object3D, x: number, z: number, w: number, d: number, k: number, color = "#ff9a48") => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: (DISC ??= softDiscTexture(128, 0.02)), color: new THREE.Color(color).multiplyScalar(k), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  m.rotation.x = -Math.PI / 2; m.position.set(x, 0.09, z); m.renderOrder = 1; m.userData.keep = true; g.add(m);
};

export type Villa = { w?: number; d?: number; h?: number; wall?: string; roof?: string; shutter?: string; seed: number; dark?: number; far?: boolean; balcony?: boolean; night?: boolean };
/** a plaster house facing +Z: stone corners, arched door, shutters, flower boxes, a balcony, and a low roof of curved tiles */
export const villa = (g: THREE.Object3D, c: Villa) => {
  const w = c.w ?? 12, d = c.d ?? 11, h = c.h ?? 11, r = rng(c.seed * 53 + 9), z1 = d / 2; g.userData.merge = true;
  const wall = plaster(c.wall ?? "#e0b27a", c.seed), stone = surface("rock", "#b8a48c", { zoom: 2.2, snow: 0 }), wood = surface("plank", "#6a4630", { turn: true, zoom: 1.8, snow: 0 }), sh = surface("plank", c.shutter ?? "#2f6f78", { zoom: 2.6, snow: 0 }), iron = surface("metal", "#34323a", { snow: 0 }), tile = matte(c.roof ?? "#b8583a", 0.85), tile2 = matte(tone(c.roof ?? "#b8583a", 0.78), 0.88);
  box(g, [w, h, d], [0, 0, 0], wall); box(g, [w + 0.4, 1.1, d + 0.4], [0, 0, 0], stone);
  for (const sx of [-1, 1]) for (let y = 1.1, i = 0; y < h - 0.6; y += 0.92, i++) box(g, [i % 2 ? 1.1 : 0.72, 0.84, i % 2 ? 0.72 : 1.1], [sx * (w / 2 - (i % 2 ? 0.42 : 0.24)), y, z1 - (i % 2 ? 0.24 : 0.42)], stone);
  box(g, [w + 0.3, 0.3, d + 0.3], [0, h * 0.5 + 0.3, 0], stone);
  // the door: an arch of stones round planks, a step and a lantern
  const dx = (c.seed % 2 ? -1 : 1) * w * 0.22;
  box(g, [2.5, 3.6, 0.3], [dx, 0.35, z1], wood); add(g, new THREE.CylinderGeometry(1.25, 1.25, 0.3, 24, 1, false, -Math.PI / 2, Math.PI), wood, [dx, 3.95, z1], [Math.PI / 2, 0, 0]);
  for (let i = 0; i <= 10; i++) { const a = (i / 10) * Math.PI, b = box(g, [0.52, 0.62, 0.5], [0, 0, 0], stone); b.position.set(dx + Math.cos(a) * 1.55, 3.95 + Math.sin(a) * 1.55, z1 + 0.06); b.rotation.z = a; }
  for (const sx of [-1, 1]) for (let i = 0; i < 4; i++) box(g, [0.56, 0.86, 0.5], [dx + sx * 1.55, 0.35 + i * 0.9, z1 + 0.06], stone);
  box(g, [3.6, 0.36, 1.7], [dx, 0, z1 + 0.8], stone); ball(g, 0.13, [dx + 0.8, 2.3, z1 + 0.24], surface("metal", "#d8a850", { snow: 0 }), 2);
  const on = () => r() > (c.dark ?? 0.25), night = c.night !== false;
  if (night) { box(g, [0.12, 0.12, 0.8], [dx + 2.2, 5.0, z1 + 0.4], iron); box(g, [0.44, 0.7, 0.44], [dx + 2.2, 4.2, z1 + 0.75], lit("#ffd28a", 1.7)); box(g, [0.6, 0.14, 0.6], [dx + 2.2, 4.9, z1 + 0.75], iron); pool(g, dx + 1, z1 + 2.8, 9, 7, 0.3); }
  const win = (x: number, y: number, open: boolean, box1 = true) => {
    const ww = 1.9, hh = 2.9; box(g, [ww + 0.7, hh + 0.7, 0.3], [x, y - 0.35, z1 + 0.02], stone);
    add(g, new THREE.PlaneGeometry(ww, hh), open && night ? new THREE.MeshBasicMaterial({ map: warmPane(c.seed + Math.round(x * 3 + y)), color: new THREE.Color().setScalar(1.25) }) : new THREE.MeshStandardMaterial({ color: night ? "#1c2438" : "#4a6a88", roughness: 0.12, metalness: 0.25 }), [x, y + hh / 2, z1 + 0.19], [0, 0, 0], false);
    box(g, [0.12, hh, 0.12], [x, y, z1 + 0.2], wood); box(g, [ww, 0.12, 0.12], [x, y + hh * 0.6, z1 + 0.2], wood);
    for (const k of [-1, 1]) { const s = box(g, [0.98, hh + 0.2, 0.16], [x + k * (ww / 2 + 0.74), y - 0.1, z1 + 0.22], sh); s.rotation.y = -k * (0.12 + r() * 0.3); for (let i = 0; i < 7; i++) { const q = box(g, [0.76, 0.1, 0.24], [x + k * (ww / 2 + 0.74), y + 0.12 + i * hh * 0.135, z1 + 0.24], sh); q.rotation.y = s.rotation.y; } }
    if (box1) { box(g, [2.3, 0.5, 0.66], [x, y - 0.75, z1 + 0.42], surface("plank", "#a85a3a", { zoom: 2, snow: 0 })); for (let i = 0; i < 9; i++) ball(g, 0.2 + r() * 0.13, [x - 1 + i * 0.25, y - 0.12 + r() * 0.2, z1 + 0.42 + (r() - 0.5) * 0.3], matte(["#e8485a", "#4a8a3a", "#f2a0b8", "#5a9a44"][(i + c.seed) % 4], 0.85), 1); }
    if (open && night) pool(g, x, z1 + 2.2, 5, 5.5, 0.16);
  };
  win(-dx * 1.2, 1.9, on(), false);
  if (h > 9) for (const s of [-1, 1]) { const x = s * w * 0.26, bal = c.balcony !== false && s === Math.sign(dx); win(x, h * 0.5 + 1.6, on(), !bal);
    if (bal) { box(g, [4.6, 0.3, 1.9], [x, h * 0.5 + 0.75, z1 + 0.95], stone); for (let i = 0; i <= 10; i++) box(g, [0.09, 1.5, 0.09], [x - 2.2 + i * 0.44, h * 0.5 + 1.05, z1 + 1.8], iron); box(g, [4.7, 0.14, 0.14], [x, h * 0.5 + 2.55, z1 + 1.8], iron); for (const q of [-1, 1]) box(g, [0.12, 0.14, 1.8], [x + q * 2.25, h * 0.5 + 2.55, z1 + 0.95], iron); } }
  for (const sx of [-1, 1]) { const y = h * 0.5 + 1.6, o = on() && night; box(g, [0.3, 3.5, 2.6], [sx * w / 2, y - 0.35, 0], stone); add(g, new THREE.PlaneGeometry(1.9, 2.8), o ? new THREE.MeshBasicMaterial({ map: warmPane(c.seed + 2), color: new THREE.Color().setScalar(1.2) }) : new THREE.MeshStandardMaterial({ color: night ? "#1c2438" : "#4a6a88", roughness: 0.12 }), [sx * (w / 2 + 0.17), y + 1.4, 0], [0, sx * Math.PI / 2, 0], false); }
  // the roof: low gable, rows of half-round tiles, ridge, eaves with a shadow under them, a chimney
  const rise = w * 0.24, half = w / 2 + 0.9, len = Math.hypot(rise, half), ang = Math.atan2(rise, half), dd = d + 1.8, n = c.far ? 9 : 15, col = new THREE.CylinderGeometry(dd / n * 0.56, dd / n * 0.56, len, 8, 1, false, 0, Math.PI);
  add(g, new THREE.ExtrudeGeometry(new THREE.Shape([new THREE.Vector2(-w / 2, 0), new THREE.Vector2(w / 2, 0), new THREE.Vector2(0, rise * (w / 2) / half)]), { depth: d - 0.1, bevelEnabled: false }), wall, [0, h, -d / 2 + 0.05]);
  for (const sx of [-1, 1]) {
    const s = new THREE.Group(); s.position.set(sx * half / 2, h + rise / 2, 0); s.rotation.z = -sx * ang; g.add(s); box(s, [len, 0.3, dd], [0, -0.15, 0], tile2);
    for (let i = 0; i < n; i++) { const m = add(s, col, i % 3 === 1 ? tile2 : tile, [0, 0.12, -dd / 2 + (i + 0.5) * dd / n]); m.rotation.set(0, 0, Math.PI / 2); m.rotateY(0); }
    if (!c.far) for (let q = 1; q < 5; q++) box(s, [0.14, 0.2, dd], [-len / 2 + q * len / 5, 0.24, 0], tile2);
    box(g, [0.5, 0.34, dd], [sx * (half - 0.1), h - 0.36, 0], wood);
  }
  const ridge = add(g, new THREE.CylinderGeometry(0.36, 0.36, dd + 0.1, 10), tile, [0, h + rise + 0.12, 0]); ridge.rotation.x = Math.PI / 2;
  const cx = -Math.sign(dx) * w * 0.26; box(g, [1.5, rise + 1.7, 1.5], [cx, h + rise * 0.3, -d * 0.15], plaster(c.wall ?? "#e0b27a", c.seed + 1)); box(g, [1.9, 0.3, 1.9], [cx, h + rise * 1.3 + 1.7, -d * 0.15], tile);
  return g;
};
/** a tall thin cypress */
const cypress = (g: THREE.Object3D, size: number, seed: number) => {
  g.userData.merge = true; cyl(g, 0.3 * size, 1.6 * size, [0, 0, 0], matte("#5a3e2a", 0.9), 8); const r = rng(seed);
  for (let i = 0; i < 9; i++) { const u = i / 8, R = (1.25 * Math.sin(Math.PI * Math.min(1, u * 0.82 + 0.16)) + 0.12) * size; ball(g, R, [(r() - 0.5) * 0.3, (1.6 + u * 8.4) * size, (r() - 0.5) * 0.3], matte(["#2c5a3c", "#35683f", "#264e36"][i % 3], 0.95), 2).scale.y = 1.35; }
};
const lantern = (g: THREE.Object3D, light: number, on: boolean) => {
  const iron = surface("metal", "#34323a", { snow: 0 }); g.userData.merge = true;
  cyl(g, 0.6, 0.6, [0, 0, 0], surface("rock", "#a8967e", { zoom: 2, snow: 0 }), 8, 0.45); cyl(g, 0.15, 6.4, [0, 0.6, 0], iron, 8, 0.11);
  const arc = add(g, new THREE.TorusGeometry(0.8, 0.08, 8, 18, Math.PI), iron, [0.8, 7.0, 0]); arc.castShadow = false; box(g, [0.5, 0.12, 0.5], [1.6, 6.75, 0], iron);
  const gl = cyl(g, 0.3, 0.9, [1.6, 5.85, 0], on ? lit("#ffd084", 2.1) : matte("#1a2236", 0.2), 6, 0.42); gl.castShadow = false; cyl(g, 0.5, 0.3, [1.6, 6.72, 0], iron, 6, 0.1);
  if (!on) return; pool(g, 1.4, 0, 12, 12, 0.34);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: (DISC ??= softDiscTexture(128, 0.02)), color: new THREE.Color("#ff9c4a").multiplyScalar(0.34), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); s.scale.setScalar(4.6); s.position.set(1.6, 6.3, 0); g.add(s);
  if (light) { const l = new THREE.PointLight("#ffa85a", light, 26, 1.7); l.position.set(1.6, 6.1, 0); g.add(l); }
};
/** the sea: swell and a road of light toward the moon (glitter = its x, z direction), with foam near the cliff */
const sea = (scene: THREE.Object3D, y: number, color: string, glit: [number, number] | null, k: number) => {
  const m = new THREE.ShaderMaterial({ fog: false, uniforms: { uT: { value: 0 }, uC: { value: new THREE.Color(color) }, uG: { value: new THREE.Vector2(...(glit ?? [0, -1])).normalize() }, uK: { value: glit ? k : 0 } },
    vertexShader: "varying vec3 vW; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }",
    fragmentShader: NOISE + `uniform float uT, uK; uniform vec3 uC; uniform vec2 uG; varying vec3 vW;
      void main() {
        vec3 v = vW - cameraPosition; float d = length(v.xz); vec2 p = vW.xz; float far = smoothstep(60.0, 900.0, d);
        float n = fbm(vec3(p * vec2(0.05, 0.16), uT * 0.02)), n2 = fbm(vec3(p * vec2(0.22, 0.7) + 7.0, uT * 0.05));
        vec3 c = uC * (0.45 + 0.75 * n + 0.35 * n2) * mix(1.0, 1.9, far);
        vec2 dir = normalize(v.xz); float side = abs(dir.x * uG.y - dir.y * uG.x), road = smoothstep(0.3, 0.0, side) * step(0.0, dot(dir, uG));
        float s = smoothstep(0.56 - 0.1 * road, 0.72, mix(n2, n, 0.35)); c += vec3(0.8, 0.88, 1.15) * road * (s * 1.7 + 0.14) * uK;
        c += vec3(0.6, 0.7, 0.8) * smoothstep(0.62, 0.8, n2) * smoothstep(170.0, 40.0, d) * 0.35;
        gl_FragColor = vec4(c, 1.0);
      }` });
  const o = new THREE.Mesh(new THREE.PlaneGeometry(5200, 2700).rotateX(-Math.PI / 2), m); o.position.set(0, y, -1330); o.frustumCulled = false; scene.add(o);
  return { object: o, update: (f: number) => { m.uniforms.uT.value = f; } };
};
const WALL = ["#e6b878", "#d98a62", "#efe0c2", "#c9786a", "#e8c89a", "#b8c4b0", "#dca068"], SHUT = ["#2f6f78", "#7a3a34", "#3a5a8a", "#4a7a4a"], ROOF = ["#b8583a", "#a84a34", "#c46a42"];
const home = (i: number, o: Partial<Villa> = {}): Villa => ({ seed: i, wall: WALL[i % 7], shutter: SHUT[(i * 3) % 4], roof: ROOF[i % 3], w: 11.5 + (i % 3), d: 11, h: 10.5 + ((i * 5) % 4) * 1.3, ...o });
/** a string of paper lanterns from a to b */
const bunting = (g: THREE.Object3D, a: V3, b: V3, night: boolean, seed: number) => {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), n = Math.round(A.distanceTo(B) / 2.1), mid = A.clone().lerp(B, 0.5).setY((a[1] + b[1]) / 2 - 2.6), c = new THREE.QuadraticBezierCurve3(A, mid, B);
  add(g, new THREE.TubeGeometry(c, 24, 0.035, 4), matte("#2a2230", 0.8), [0, 0, 0], [0, 0, 0], false);
  for (let i = 1; i < n; i++) { const p = c.getPoint(i / n), col = ["#ffb84a", "#ff6a4a", "#5ad0e0", "#c08aff"][(i + seed) % 4], m = ball(g, 0.36, [p.x, p.y - 0.42, p.z], night ? lit(col, 1.25) : matte(col, 0.7), 2); m.scale.y = 1.2; m.castShadow = false; }
};
const clockTower = (g: THREE.Object3D, night: boolean) => {
  const w = plaster("#e8d4b0", 2), s = surface("rock", "#b8a48c", { zoom: 1.6, snow: 0 }); g.userData.merge = true; box(g, [9, 26, 9], [0, 0, 0], w); for (const y of [0, 12, 25]) box(g, [9.8, 1, 9.8], [0, y, 0], s);
  add(g, new THREE.CylinderGeometry(2.7, 2.7, 0.4, 36), night ? lit("#ffe6b0", 1.2) : matte("#f6ecd6", 0.6), [0, 20.5, 4.6], [Math.PI / 2, 0, 0]); add(g, new THREE.TorusGeometry(2.8, 0.24, 8, 36), s, [0, 20.5, 4.8]); box(g, [0.24, 1.9, 0.12], [0, 20.5, 4.9], matte("#2a1a14")); const q = box(g, [0.2, 1.4, 0.12], [0.5, 20.4, 4.9], matte("#2a1a14")); q.rotation.z = -1.2;
  for (const x of [-1, 1]) for (const z of [-1, 1]) box(g, [1.2, 5, 1.2], [x * 3.6, 26, z * 3.6], s); add(g, new THREE.ConeGeometry(7.2, 6, 4), matte("#b8583a", 0.85), [0, 34, 0], [0, Math.PI / 4, 0]); const b = cyl(g, 1.5, 2, [0, 27.4, 0], surface("metal", "#c89a48", { snow: 0 }), 18, 0.8); b.castShadow = true;
};
/** the cliff coast on both sides, the lighthouse and its headland */
const coast = (scene: THREE.Object3D, night: boolean) => {
  const r = rng(12), rock = surface("rock", night ? "#4a4660" : "#a88a70", { zoom: 0.2, snow: 0 });
  for (let i = 0; i < 9; i++) { const s = i < 5 ? -1 : 1, R = 26 + r() * 34, H = 26 + r() * 40; add(scene, new THREE.ConeGeometry(R, H, 9, 3), rock, [s * (90 + r() * 200), H / 2 - 24, -70 - r() * 210], [0, r() * 6, 0], false); }
  const g = at(scene, 74, -150, 0, -4); g.userData.merge = true; add(g, new THREE.ConeGeometry(24, 30, 10, 3), rock, [0, -4, 0], [0, 1, 0], false); for (let i = 0; i < 5; i++) cyl(g, 3.4 - i * 0.35, 5, [0, 8 + i * 5, 0], matte(i % 2 ? "#c84a3a" : "#f0e8dc", 0.8), 20, 3.05 - i * 0.35); cyl(g, 1.9, 0.5, [0, 33, 0], matte("#2a2230"), 16); cyl(g, 1.2, 2.4, [0, 33.5, 0], lit("#ffe9b0", night ? 2.2 : 0.9), 12); add(g, new THREE.ConeGeometry(1.8, 1.8, 14), matte("#c84a3a", 0.8), [0, 36.8, 0]);
};

export const buildSeaTown = (scene: THREE.Scene, p: Any) => {
  const night = p.night !== false, on = night && p.lamps !== false; winterSky(scene, { ...p, mountains: false, moon: p.moon === undefined ? [-150, 300, -900] : p.moon, stars: night && p.stars !== false });
  const mp = p.moon === null ? null : ((p.moon ?? [-150, 300, -900]) as V3), W = sea(scene, -26, p.sea ?? (night ? "#0f2350" : "#2a7a9a"), p.glitter ?? (mp ? [mp[0], mp[2]] : null), night ? 1 : 0.8);
  // the square: cobbles in rings, a kerb, the low wall over the cliff
  const cob = surface("cobble", night ? "#8a7a78" : "#b8a48c", { snow: 0 }), st = surface("rock", "#b8a48c", { zoom: 2, snow: 0 }), g = at(scene, 0, 0); g.userData.merge = true;
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(74, 118).rotateX(-Math.PI / 2), cob); fl.position.set(0, 0, 32); fl.receiveShadow = true; scene.add(fl);
  box(g, [78, 30, 122], [0, -30.05, 32], surface("rock", night ? "#5a5264" : "#a08468", { zoom: 0.5, snow: 0 }));
  for (let x = -36, i = 0; x <= 36; x += 2.05, i++) { box(g, [1.98, 1.25 + hash01(i, 5) * 0.1, 1.2], [x, 0, -26], st); } box(g, [75, 0.34, 1.7], [0, 1.32, -26], st);
  for (const x of [-30, -18, -6, 6, 18, 30]) { box(g, [1.7, 2.5, 1.7], [x, 0, -26], st); box(g, [2.1, 0.35, 2.1], [x, 2.5, -26], st); ball(g, 0.62, [x, 3.35, -26], st, 2); }
  for (const R of [6, 6.6]) { const c = add(g, new THREE.TorusGeometry(R, 0.12, 4, 64), st, [0, 0.0, 0], [Math.PI / 2, 0, 0], false); c.receiveShadow = true; }
  const n = p.houses ?? 5;
  for (let i = 0; i < n; i++) for (const sx of [-1, 1]) { const k = i * 2 + (sx > 0 ? 1 : 0) + (p.seed ?? 0); villa(at(scene, sx * (22 + (k % 3) * 0.8), -15 + i * 14.5 + (sx > 0 ? 3 : 0), -sx * 90), home(k, { dark: p.dark ?? 0.2, far: i > 3, night })); }
  clockTower(at(scene, 0, 86, 180), night); for (const sx of [-1, 1]) villa(at(scene, sx * 14, 80, 180), home(8 + sx, { night, far: true }));
  for (const [i, [x, z, yaw]] of ([[-13, -20, 0], [13, -20, 180], [-13.5, 2, 0], [13.5, 6, 180], [-13.5, 24, 0], [13.5, 28, 180]] as V3[]).entries()) lantern(at(scene, x, z, yaw), on && i < 4 ? (p.lampLight ?? 26) : 0, on);
  const f = at(scene, 0, 0); f.userData.merge = true; if (p.bunting !== false) { bunting(f, [-16, 11, 8], [16, 12, 12], on, 1); bunting(f, [-16, 12, 24], [16, 11, 20], on, 2); }
  // life in the square: a stall, barrels, crates, a boat on trestles, pots
  const wood = surface("plank", "#8a6040", { zoom: 2, snow: 0 }), s = at(scene, -12, 12, 74); s.userData.merge = true; box(s, [6, 2.4, 2.4], [0, 0, 0], wood); for (const x of [-2.8, 2.8]) for (const z of [-1, 1.4]) box(s, [0.2, z < 0 ? 5.6 : 4.9, 0.2], [x, 0, z], wood); for (let i = 0; i < 8; i++) { const b = box(s, [0.8, 0.12, 3.4], [-2.8 + i * 0.8, 5.2, 0.3], matte(i % 2 ? "#e8503a" : "#f6ead0", 0.85)); b.rotation.x = 0.22; } for (let i = 0; i < 24; i++) ball(s, 0.26, [-2.5 + (i % 8) * 0.7, 2.6 + (i > 15 ? 0.3 : 0), -0.7 + Math.floor(i / 8) * 0.6], matte(["#f2902a", "#e8483a", "#e8c83a"][Math.floor((i % 8) / 3)], 0.6), 1);
  const barrel = (x: number, z: number, k = 1) => { const b = at(scene, x, z); b.userData.merge = true; const w = surface("plank", "#8a5a38", { turn: true, zoom: 2.4, snow: 0 }), m = surface("metal", "#4a4c56", { snow: 0 }); cyl(b, 0.75 * k, k, [0, 0, 0], w, 16, 0.95 * k); cyl(b, 0.95 * k, k, [0, k, 0], w, 16, 0.75 * k); for (const y of [0.25, 0.92, 1.6]) cyl(b, (y > 0.5 && y < 1.2 ? 0.98 : 0.86) * k, 0.14 * k, [0, y * k, 0], m, 16); };
  barrel(12.6, -10.5); barrel(14, -9.2, 0.85); barrel(-14, -8); const cr = at(scene, 12.4, 14, 18); cr.userData.merge = true; for (const [x, y, z, q] of [[0, 0, 0, 2], [1.9, 0, 0.6, 1.6], [0.3, 2, 0.1, 1.5]]) { box(cr, [q, q, q], [x, y, z], wood); for (const a of [-1, 1]) for (const b of [-1, 1]) box(cr, [0.18, q + 0.05, 0.18], [x + a * q / 2, y, z + b * q / 2], surface("plank", "#5e4028", { zoom: 2, snow: 0 })); }
  for (const [x, z, k] of [[-16, -22.6, 1.15], [16.4, -22.4, 1], [-34, -20, 1.3], [34, -19, 1.25]]) cypress(at(scene, x, z), k, x + 60);
  coast(scene, night);
  return [W];
};

/** paint on stone: rings of a target, worn by years of hits */
const target = (S = 1024) => {
  const { canvas, ctx } = makeCanvas(S), r = rng(31), R = S / 2; ctx.clearRect(0, 0, S, S);
  for (const [q, c] of [[0.96, "#e8452e"], [0.76, "#f6ecd6"], [0.56, "#e8452e"], [0.36, "#f6ecd6"], [0.17, "#e8452e"]] as const) { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(R, R, q * R, 0, 7); ctx.fill(); }
  ctx.globalCompositeOperation = "destination-out"; for (let i = 0; i < 520; i++) { ctx.globalAlpha = 0.25 + r() * 0.6; const a = r() * 6.283, q = Math.sqrt(r()) * R, s = 3 + r() * r() * 34; ctx.beginPath(); ctx.ellipse(R + Math.cos(a) * q, R + Math.sin(a) * q, s, s * (0.3 + r()), r() * 3, 0, 7); ctx.fill(); }
  return toTexture(canvas);
};
/** marks of years of practice on a wall: soot, frost, forked burns */
const scars = () => {
  const W = 1024, H = 384, { canvas, ctx } = makeCanvas(W, H), r = rng(77); ctx.clearRect(0, 0, W, H);
  for (let i = 0; i < 26; i++) {
    const x = r() * W, y = 60 + r() * (H - 100), k = i % 3, R = 30 + r() * 62;
    if (k === 0) { const g = ctx.createRadialGradient(x, y, 2, x, y, R); g.addColorStop(0, "rgba(16,8,6,0.9)"); g.addColorStop(0.5, "rgba(30,14,8,0.55)"); g.addColorStop(1, "rgba(30,14,8,0)"); ctx.fillStyle = g; ctx.fillRect(x - R, y - R, 2 * R, 2 * R); }
    else if (k === 1) { ctx.strokeStyle = "rgba(200,236,255,0.75)"; for (let j = 0; j < 22; j++) { const a = r() * 6.283, l = R * (0.4 + r() * 0.7); ctx.lineWidth = 2 + r() * 4; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); ctx.stroke(); } }
    else { ctx.strokeStyle = "rgba(20,10,26,0.85)"; for (let j = 0; j < 7; j++) { let a = r() * 6.283, px = x, py = y; ctx.lineWidth = 5; for (let q = 0; q < 6; q++) { ctx.beginPath(); ctx.moveTo(px, py); a += (r() - 0.5) * 1.3; px += Math.cos(a) * R * 0.24; py += Math.sin(a) * R * 0.24; ctx.lineTo(px, py); ctx.stroke(); ctx.lineWidth *= 0.75; } } }
  }
  return toTexture(canvas);
};
const flag = (g: THREE.Object3D, x: number, y: number, z: number, bg: string, ink: string, kind: "fire" | "ice" | "bolt", w = 3.4, h = 6) => {
  const { canvas, ctx } = makeCanvas(256, 452); ctx.fillStyle = bg; ctx.fillRect(0, 0, 256, 452); ctx.strokeStyle = ink; ctx.lineWidth = 12; ctx.strokeRect(14, 14, 228, 424); ctx.fillStyle = ink; ctx.translate(128, 210);
  if (kind === "fire") { ctx.beginPath(); ctx.moveTo(0, -110); ctx.bezierCurveTo(70, -40, 84, 10, 62, 60); ctx.bezierCurveTo(40, 104, -40, 104, -62, 60); ctx.bezierCurveTo(-84, 6, -40, -10, -34, -50); ctx.bezierCurveTo(-10, -30, 8, -60, 0, -110); ctx.fill(); ctx.fillStyle = bg; ctx.beginPath(); ctx.ellipse(0, 52, 24, 34, 0, 0, 7); ctx.fill(); }
  else if (kind === "bolt") { ctx.beginPath(); for (const [a, b] of [[24, -116], [-60, 14], [-8, 14], [-28, 112], [62, -28], [8, -28]]) ctx.lineTo(a, b); ctx.fill(); }
  else { ctx.lineWidth = 15; ctx.lineCap = "round"; for (let i = 0; i < 6; i++) { ctx.save(); ctx.rotate(i * Math.PI / 3); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -98); ctx.moveTo(0, -58); ctx.lineTo(-24, -82); ctx.moveTo(0, -58); ctx.lineTo(24, -82); ctx.stroke(); ctx.restore(); } }
  const geo = new THREE.PlaneGeometry(w, h, 10, 14), q = geo.getAttribute("position"); for (let i = 0; i < q.count; i++) q.setZ(i, Math.sin(q.getX(i) * 1.9 + q.getY(i) * 0.5) * 0.18); geo.computeVertexNormals();
  const m = add(g, geo, new THREE.MeshStandardMaterial({ map: toTexture(canvas), roughness: 0.85, side: THREE.DoubleSide }), [x, y, z]); m.userData.keep = true; const rod = cyl(g, 0.12, w + 0.9, [x, y + h / 2, z], surface("plank", "#6a4630", { snow: 0 }), 8); rod.rotation.z = Math.PI / 2; rod.position.set(x, y + h / 2 + 0.05, z);
};

export const buildThrowYard = (scene: THREE.Scene, p: Any) => {
  const night = p.night === true; if (night) winterSky(scene, { ...p, mountains: false });
  const st = surface("rock", "#b8a48c", { zoom: 1.4, snow: 0 }), fl = new THREE.Mesh(new THREE.PlaneGeometry(90, 90).rotateX(-Math.PI / 2), surface("cobble", "#c2ae92", { zoom: 0.55, snow: 0 })); fl.position.set(0, 0, 14); fl.receiveShadow = true; scene.add(fl);
  const decal = (geo: THREE.BufferGeometry, t: THREE.Texture, pos: V3, rx = 0) => { const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: 0.95, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3 })); m.position.set(...pos); m.rotation.x = rx; m.receiveShadow = true; m.renderOrder = 1; m.userData.keep = true; scene.add(m); };
  decal(new THREE.PlaneGeometry(10, 10), target(), [0, 0.07, 0], -Math.PI / 2);
  // the wall behind the target: big blocks, a coping, a painted target the height of a boy, scars, broken stones at its foot
  const g = at(scene, 0, -9); g.userData.merge = true; const r = rng(5);
  for (let y = 0, j = 0; y < 9.6; y += 1.6, j++) for (let x = -26 + (j % 2) * 1.6; x < 26; x += 3.2) { if (j === 5 && r() < 0.22) continue; box(g, [3.12, 1.54, 1.7 + r() * 0.2], [x, y, 0], st); }
  for (let x = -26; x < 26; x += 3) if (r() > 0.2) box(g, [2.9, 0.5, 2.3], [x, 9.6, 0], st);
  decal(new THREE.PlaneGeometry(9.4, 9.4), target(), [0, 4.9, -8.02]); decal(new THREE.PlaneGeometry(46, 9.2), scars(), [0, 4.8, -7.98]);
  for (let i = 0; i < 26; i++) { const x = (r() - 0.5) * 34, s = 0.3 + r() * 0.9; if (Math.abs(x) < 2.6) continue; const b = box(g, [s, s * 0.7, s], [x, 0, 1.5 + r() * 1.8], st); b.rotation.set(r(), r() * 3, r()); }
  for (const sx of [-1, 1]) { // sides: lower walls with houses and cypresses over them
    const w = at(scene, sx * 25, 12); w.userData.merge = true; for (let j = 0; j < 4; j++) for (let z = -22 + (j % 2) * 1.6; z < 24; z += 3.2) box(w, [1.6, 1.54, 3.12], [0, j * 1.6, z], st); box(w, [2.2, 0.45, 47], [0, 6.4, 0], st);
    for (let i = 0; i < 3; i++) villa(at(scene, sx * 36, -4 + i * 15, -sx * 90), home(i * 2 + (sx > 0 ? 1 : 0) + 3, { night, h: 14 })); cypress(at(scene, sx * 28.5, -4), 1.2, sx + 3); cypress(at(scene, sx * 28.5, 20), 1.35, sx + 7);
  }
  for (const [x, i] of [[-22, 1], [-8, 4], [7, 2], [21, 5]] as const) villa(at(scene, x, -22, 0), home(i, { h: 13 + (i % 3) * 1.6, night }));
  // the school: two floors of arches, flags of the three powers, a clock gable
  const s = at(scene, 0, 34, 180), pl = plaster("#e8d0a4", 1), dark = matte("#3a2c34", 0.95), tile = matte("#b8583a", 0.85); s.userData.merge = true;
  box(s, [48, 17, 8], [0, 0, -4.4], pl); for (const y of [0, 8.2, 16.6]) box(s, [49, 0.8, 9.4], [0, y, -4], st);
  for (let i = 0; i < 9; i++) for (const y of [0.8, 9]) { const x = -20 + i * 5; if (y > 5 && (i === 2 || i === 4 || i === 6)) continue; box(s, [2.9, 4.4, 0.4], [x, y, 0], dark); add(s, new THREE.CylinderGeometry(1.45, 1.45, 0.4, 20, 1, false, -Math.PI / 2, Math.PI), dark, [x, y + 4.4, 0], [Math.PI / 2, 0, 0]); for (let k = 0; k <= 8; k++) { const a = k / 8 * Math.PI, b = box(s, [0.5, 0.6, 0.7], [0, 0, 0], st); b.position.set(x + Math.cos(a) * 1.7, y + 4.4 + Math.sin(a) * 1.7, 0.1); b.rotation.z = a; } }
  for (let i = 0; i < 10; i++) box(s, [0.8, 16.6, 1], [-22.5 + i * 5, 0, 0], st);
  flag(s, -10, 12.2, 0.9, "#c8341e", "#ffd86a", "fire"); flag(s, 0, 12.2, 0.9, "#1f6a9a", "#dff6ff", "ice"); flag(s, 10, 12.2, 0.9, "#5a2f9a", "#ffe95a", "bolt");
  for (const sx of [-1, 1]) { const q = box(s, [25.6, 0.6, 11], [sx * 12, 19.4, -4.2], tile); q.rotation.z = -sx * 0.2; }
  add(s, new THREE.ExtrudeGeometry(new THREE.Shape([new THREE.Vector2(-24, 0), new THREE.Vector2(24, 0), new THREE.Vector2(0, 5)]), { depth: 7.6, bevelEnabled: false }), pl, [0, 17.2, -8.2]);
  // practice things: a rack of dented shields, buckets, straw dummies
  for (const [x, z, y] of [[-15, 4, 30], [16, 2, -40], [-18, -3, 15]]) { const d = at(scene, x, z, y); d.userData.merge = true; const w = surface("plank", "#7a5434", { snow: 0 }), sack = matte("#c8a46a", 0.98); cyl(d, 0.16, 4.6, [0, 0, 0], w, 8); const a = cyl(d, 0.13, 3.4, [0, 3.0, 0], w, 8); a.rotation.z = Math.PI / 2; a.position.y = 3.1; cyl(d, 0.75, 1.9, [0, 1.7, 0], sack, 12, 0.6); ball(d, 0.62, [0, 4.4, 0], sack, 2); for (const y1 of [1.9, 2.6, 3.4]) add(d, new THREE.TorusGeometry(0.72, 0.06, 6, 18), matte("#5a3a24"), [0, y1, 0], [Math.PI / 2, 0, 0]); }
  for (const [x, z] of [[-12.4, 6.6], [13, 5.6], [14.2, 6.4]]) { const b = at(scene, x, z); b.userData.merge = true; cyl(b, 0.6, 1.2, [0, 0, 0], surface("metal", "#8a8e9a", { snow: 0 }), 16, 0.78); cyl(b, 0.7, 0.06, [0, 1.0, 0], matte("#3a7a9a", 0.2), 16); }
  return [];
};
