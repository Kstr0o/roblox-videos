// Building kit for the library sets (10/12): materials drawn in code, simple solids and furniture at avatar scale.
// Avatar: 5.16 studs tall, hips at y 2. Seats are 1.5 high so the `sit` clip (legs straight forward) rests on them;
// tables and desks 2.6 to 3. Every helper adds to a parent and returns the mesh or group it made.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, noiseCanvas, toTexture } from "../tex/textures";

type V3 = [number, number, number];
const shade = (hex: string, k: number) => "#" + new THREE.Color(hex).multiplyScalar(k).getHexString();

// ---------- materials ----------
export const matte = (color: string, roughness = 0.8) => new THREE.MeshStandardMaterial({ color, roughness });
export const shiny = (color: string, metalness = 0.6) => new THREE.MeshStandardMaterial({ color, roughness: 0.3, metalness });
/** building surface with real relief (23/12): rock | brick | cobble | plank | shingle | snow | metal. turn = the pattern runs the
 *  other way, zoom > 1 = smaller stones, snow 0 = never snowed on, mirror = how much it reflects the sky */
export const surface = (kind: "rock" | "brick" | "cobble" | "plank" | "shingle" | "snow" | "metal", color: string, o: { turn?: boolean; zoom?: number; snow?: number; mirror?: number; roughness?: number } = {}) => {
  const m = new THREE.MeshStandardMaterial({ color, roughness: o.roughness ?? (kind === "metal" ? 0.35 : 0.88), metalness: kind === "metal" ? 0.85 : 0 });
  Object.assign(m.userData, { kind, turn: o.turn, zoom: o.zoom, snow: o.snow, mirror: o.mirror });
  return m;
};
/** for screens, lamps and lit panels: lit from inside, kept under bloom threshold unless `gain` > 1 */
export const lit = (color: string, gain = 0.85) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(gain) });
const fromCanvas = (c: HTMLCanvasElement, rep: [number, number], rough: number, bump = 0.5) =>
  new THREE.MeshStandardMaterial({ map: toTexture(c, rep), bumpMap: toTexture(c, rep), bumpScale: bump, roughness: rough });
/** soft two-tone noise: plaster, concrete, grass, sand, carpet */
export const noisy = (dark: string, light: string, rep: [number, number], seed = 1, rough = 0.85, cells = 10) =>
  fromCanvas(noiseCanvas({ size: 512, seed, dark, light, baseCells: cells, octaves: 4, contrast: 1.2, grain: 0.3 }), rep, rough);
/** wooden planks running along u, with joints and grain */
export const planks = (color: string, rep: [number, number], seed = 1, rows = 8) => {
  const S = 512, { canvas, ctx } = makeCanvas(S), r = rng(seed), h = S / rows;
  for (let i = 0; i < rows; i++) {
    let x = -r() * S * 0.5;
    while (x < S) {
      const w = S * (0.35 + r() * 0.4);
      ctx.fillStyle = shade(color, 0.82 + r() * 0.3); ctx.fillRect(x, i * h, w, h);
      ctx.globalAlpha = 0.12; ctx.fillStyle = "#000";
      for (let k = 0; k < 5; k++) ctx.fillRect(x, i * h + r() * h, w, 1.5);
      ctx.globalAlpha = 0.5; ctx.fillRect(x, i * h, 3, h);
      ctx.globalAlpha = 1; x += w;
    }
    ctx.fillStyle = shade(color, 0.45); ctx.fillRect(0, i * h, S, 3);
  }
  return fromCanvas(canvas, rep, 0.6, 0.4);
};
/** square tiles: checker of a and b with grout */
export const tiles = (a: string, b: string, rep: [number, number], grout = "#8a8884", n = 4, rough = 0.35) => {
  const S = 512, { canvas, ctx } = makeCanvas(S), t = S / n, r = rng(n * 7);
  ctx.fillStyle = grout; ctx.fillRect(0, 0, S, S);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    ctx.fillStyle = shade((i + j) % 2 ? a : b, 0.94 + r() * 0.1); ctx.fillRect(i * t + 3, j * t + 3, t - 6, t - 6);
  }
  return fromCanvas(canvas, rep, rough, 0.3);
};
/** grid of windows on a facade, a fraction of them lit (for distant buildings) */
export const facade = (wall: string, win: string, winLit: string, litShare: number, cols: number, rows: number, seed = 1) => {
  const S = 256, { canvas, ctx } = makeCanvas(S), r = rng(seed), cw = S / cols, rh = S / rows;
  ctx.fillStyle = wall; ctx.fillRect(0, 0, S, S);
  for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) {
    ctx.fillStyle = r() < litShare ? winLit : win; ctx.fillRect(i * cw + cw * 0.22, j * rh + rh * 0.25, cw * 0.56, rh * 0.5);
  }
  const t = toTexture(canvas); t.colorSpace = THREE.SRGBColorSpace;
  return new THREE.MeshStandardMaterial({ map: t, emissiveMap: t, emissive: new THREE.Color("#ffffff"), emissiveIntensity: 0.35, roughness: 0.9 });
};
/** sky seen through a window: gradient from top to a pale horizon */
export const skyPane = (top: string, horizon: string, ground = "#b8c4a8") => {
  const { canvas, ctx } = makeCanvas(64, 128), g = ctx.createLinearGradient(0, 0, 0, 128);
  g.addColorStop(0, top); g.addColorStop(0.7, horizon); g.addColorStop(0.72, ground); g.addColorStop(1, shade(ground, 0.8));
  ctx.fillStyle = g; ctx.fillRect(0, 0, 64, 128);
  return new THREE.MeshBasicMaterial({ map: toTexture(canvas), color: new THREE.Color().setScalar(0.95), fog: false });
};
/** a poster, picture or board: random bold shapes on a background (nothing readable) */
export const picture = (bg: string, inks: string[], seed: number, kind: "shapes" | "chalk" | "lines" = "shapes") => {
  const S = 256, { canvas, ctx } = makeCanvas(S), r = rng(seed);
  ctx.fillStyle = bg; ctx.fillRect(0, 0, S, S);
  if (kind === "shapes") for (let i = 0; i < 5; i++) {
    ctx.fillStyle = inks[i % inks.length]; ctx.beginPath();
    if (r() < 0.5) ctx.arc(r() * S, r() * S, 20 + r() * 60, 0, Math.PI * 2); else ctx.rect(r() * S * 0.7, r() * S * 0.7, 40 + r() * 90, 30 + r() * 70);
    ctx.fill();
  } else {
    ctx.strokeStyle = inks[0]; ctx.lineWidth = kind === "chalk" ? 5 : 8; ctx.lineCap = "round"; ctx.globalAlpha = kind === "chalk" ? 0.8 : 1;
    for (let j = 0; j < 6; j++) { const y = 30 + j * 36; ctx.beginPath(); ctx.moveTo(20, y); for (let x = 20; x < 20 + 60 + r() * 160; x += 12) ctx.lineTo(x, y + (r() - 0.5) * (kind === "chalk" ? 8 : 2)); ctx.stroke(); }
  }
  return new THREE.MeshStandardMaterial({ map: toTexture(canvas), roughness: 0.7 });
};

// ---------- solids ----------
const put = (parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], pos: V3, rotY = 0) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(...pos); m.rotation.y = rotY; m.castShadow = true; m.receiveShadow = true;
  parent.add(m);
  return m;
};
/** box by its size and the centre of its BOTTOM face (easy to stand things on the floor) */
export const box = (parent: THREE.Object3D, size: V3, base: V3, mat: THREE.Material | THREE.Material[], rotY = 0) =>
  put(parent, new THREE.BoxGeometry(...size), mat, [base[0], base[1] + size[1] / 2, base[2]], rotY);
export const cyl = (parent: THREE.Object3D, r: number, h: number, base: V3, mat: THREE.Material, seg = 16, rTop = r) =>
  put(parent, new THREE.CylinderGeometry(rTop, r, h, seg), mat, [base[0], base[1] + h / 2, base[2]]);
export const ball = (parent: THREE.Object3D, r: number, centre: V3, mat: THREE.Material, detail = 1) => {
  const m = put(parent, new THREE.IcosahedronGeometry(r, detail), mat, centre);
  return m;
};
/** a group placed at (x, z) facing yaw degrees (0 = its front looks toward +Z) */
export const at = (parent: THREE.Object3D, x: number, z: number, yaw = 0, y = 0) => {
  const g = new THREE.Group();
  g.position.set(x, y, z); g.rotation.y = THREE.MathUtils.degToRad(yaw);
  parent.add(g);
  return g;
};
/** flat ground (or floor) plane centred at (x, z) */
export const ground = (parent: THREE.Object3D, w: number, d: number, mat: THREE.Material, x = 0, z = 0, y = 0) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mat);
  m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.receiveShadow = true;
  parent.add(m);
  return m;
};

// ---------- rooms ----------
export type Window = { wall: "back" | "left" | "right"; at: number; w: number; y0: number; y1: number };
export type RoomParams = {
  width: number; depth: number; height: number;
  wall: string; wallDark: string; trim: string;
  floor: THREE.Material; ceiling: string | null;
  sides: ("left" | "right")[]; windows: Window[]; sky: [string, string];
};
/** back wall at z = -depth/2, side walls at x = +-width/2, floor from the back wall to +depth (open toward the camera) */
export const room = (scene: THREE.Object3D, p: RoomParams) => {
  const W = p.width, D = p.depth, H = p.height;
  ground(scene, W * 1.6, D * 2.2, p.floor, 0, D * 0.4);
  const wallMat = noisy(p.wallDark, p.wall, [W / 12, H / 12], 5, 0.9, 6);
  box(scene, [W, H, 0.5], [0, 0, -D / 2 - 0.25], wallMat);
  box(scene, [W, 0.5, 0.2], [0, 0, -D / 2 + 0.1], matte(p.trim)); // skirting board
  for (const s of p.sides) {
    const x = (s === "left" ? -1 : 1) * (W / 2 + 0.25);
    box(scene, [0.5, H, D * 1.6], [x, 0, D * 0.3], wallMat);
    box(scene, [0.2, 0.5, D * 1.6], [x - Math.sign(x) * 0.35, 0, D * 0.3], matte(p.trim));
  }
  if (p.ceiling) {
    const c = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.6, D * 2.2), new THREE.MeshStandardMaterial({ color: p.ceiling, emissive: p.ceiling, emissiveIntensity: 0.3, roughness: 0.9 }));
    c.rotation.x = Math.PI / 2; c.position.set(0, H, D * 0.4);
    scene.add(c);
  }
  const sky = skyPane(...p.sky), frame = matte(p.trim, 0.6);
  for (const w of p.windows) {
    const g = new THREE.Group(), hh = w.y1 - w.y0;
    put(g, new THREE.PlaneGeometry(w.w, hh), sky, [0, (w.y0 + w.y1) / 2, 0.02]);
    for (const [sx, sy, px, py] of [[w.w + 0.5, 0.3, 0, w.y0], [w.w + 0.5, 0.3, 0, w.y1], [0.3, hh, -w.w / 2, (w.y0 + w.y1) / 2], [0.3, hh, w.w / 2, (w.y0 + w.y1) / 2], [0.2, hh, 0, (w.y0 + w.y1) / 2]] as const)
      put(g, new THREE.BoxGeometry(sx, sy, 0.3), frame, [px, py, 0.1]);
    if (w.wall === "back") g.position.set(w.at, 0, -D / 2);
    else { g.position.set((w.wall === "left" ? -1 : 1) * W / 2, 0, w.at); g.rotation.y = (w.wall === "left" ? 1 : -1) * Math.PI / 2; }
    scene.add(g);
  }
};
/** something hung flat on the back wall (z = wallZ), centred at (x, y) */
export const onWall = (scene: THREE.Object3D, mat: THREE.Material, x: number, y: number, w: number, h: number, wallZ: number, frame?: string) => {
  if (frame) box(scene, [w + 0.4, h + 0.4, 0.15], [x, y - h / 2 - 0.2, wallZ + 0.08], matte(frame, 0.6));
  return put(scene, new THREE.PlaneGeometry(w, h), mat, [x, y, wallZ + 0.18]);
};
/** ceiling light panels in a grid (lit) */
export const ceilingLights = (scene: THREE.Object3D, y: number, xs: number[], zs: number[], size: [number, number] = [3, 1.2]) => {
  const m = lit("#fbf8ee", 0.95);
  for (const x of xs) for (const z of zs) { const p = new THREE.Mesh(new THREE.BoxGeometry(size[0], 0.1, size[1]), m); p.position.set(x, y - 0.06, z); scene.add(p); }
};

// ---------- furniture (each a group: place with `at`) ----------
export const table = (g: THREE.Object3D, len: number, wid: number, h: number, top: THREE.Material, legs: THREE.Material = top) => {
  box(g, [len, 0.25, wid], [0, h - 0.25, 0], top);
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) box(g, [0.3, h - 0.25, 0.3], [x * (len / 2 - 0.35), 0, z * (wid / 2 - 0.3)], legs);
  return g;
};
/** chair facing +Z: seat top at 1.5 */
export const chair = (g: THREE.Object3D, m: THREE.Material, back = true) => {
  box(g, [2.1, 0.2, 2], [0, 1.3, 0], m);
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) box(g, [0.2, 1.3, 0.2], [x * 0.9, 0, z * 0.85], m);
  if (back) box(g, [2.1, 2.2, 0.2], [0, 1.5, -0.95], m);
  return g;
};
/** bench facing +Z, seat top at 1.5 */
export const bench = (g: THREE.Object3D, len: number, m: THREE.Material, back = false, legs: THREE.Material = m) => {
  box(g, [len, 0.25, 1.8], [0, 1.25, 0], m);
  for (const x of [-1, 1]) box(g, [0.3, 1.25, 1.5], [x * (len / 2 - 0.5), 0, 0], legs);
  if (back) { box(g, [len, 1.2, 0.2], [0, 2.1, -0.85], m); for (const x of [-1, 1]) box(g, [0.25, 2.2, 0.25], [x * (len / 2 - 0.5), 1.3, -0.85], legs); }
  return g;
};
/** bed with its head against -Z */
export const bed = (g: THREE.Object3D, blanket: string, frame: string, w = 5, l = 8) => {
  const f = matte(frame, 0.6);
  box(g, [w, 1, l], [0, 0.4, 0], f);
  box(g, [w - 0.2, 0.7, l - 0.2], [0, 1.4, 0], matte("#f2f0ea", 0.9));
  box(g, [w, 0.3, l * 0.62], [0, 2.05, l * 0.18], matte(blanket, 0.9));
  box(g, [w * 0.7, 0.5, 1.3], [0, 2.1, -l / 2 + 1], matte("#ffffff", 0.9));
  box(g, [w + 0.3, 3.4, 0.4], [0, 0, -l / 2 - 0.2], f);
  return g;
};
/** sofa facing +Z, seat top at 1.5 */
export const sofa = (g: THREE.Object3D, color: string, len = 7) => {
  const m = noisy(shade(color, 0.75), color, [2, 1], 3, 0.95, 20);
  box(g, [len, 1.2, 2.8], [0, 0.3, 0], m);
  box(g, [len, 2.2, 0.8], [0, 0.3, -1.4], m);
  for (const x of [-1, 1]) box(g, [0.8, 1.9, 2.8], [x * (len / 2 + 0.2), 0.3, 0], m);
  for (const x of [-1, 1]) box(g, [0.3, 0.3, 0.3], [x * (len / 2), 0, 1.1], matte("#3a2a20"));
  return g;
};
/** shelf unit against -Z filled with blocks (books, boxes, products) */
export const shelf = (g: THREE.Object3D, w: number, h: number, frame: string, items: string[], seed: number, rows = 4, depth = 1.4) => {
  const f = matte(frame, 0.7), r = rng(seed);
  box(g, [w, h, 0.15], [0, 0, -depth / 2], f);
  for (const x of [-1, 1]) box(g, [0.2, h, depth], [x * (w / 2 - 0.1), 0, 0], f);
  for (let i = 0; i <= rows; i++) {
    const y = (i * (h - 0.2)) / rows;
    box(g, [w, 0.15, depth], [0, y, 0], f);
    if (i === rows) break;
    let x = -w / 2 + 0.35;
    while (x < w / 2 - 0.6) {
      const bw = 0.25 + r() * 0.5, bh = (h / rows) * (0.45 + r() * 0.4);
      box(g, [bw, bh, depth * 0.75], [x + bw / 2, y + 0.15, 0.05], matte(items[Math.floor(r() * items.length)], 0.7));
      x += bw + 0.05 + (r() < 0.15 ? 0.6 : 0);
    }
  }
  return g;
};
/** a leafy blob (radius 1): a bumpy core covered with leaves, lit at the top and dark underneath. Four shapes, shared by every tree */
const blobs: THREE.BufferGeometry[] = [];
const leafBlob = (seed: number) => {
  const n = seed % 4;
  if (blobs[n]) return blobs[n];
  const r = rng(900 + n), pos: number[] = [], nor: number[] = [], col: number[] = [], a = new THREE.Vector3(), t = new THREE.Vector3(), u = new THREE.Vector3(), v = new THREE.Vector3();
  const vert = (p: THREE.Vector3, d: THREE.Vector3, k: number) => { pos.push(p.x, p.y, p.z); nor.push(d.x, d.y, d.z); col.push(k, k, k); };
  const bump = (d: THREE.Vector3) => 0.86 + 0.08 * Math.sin(d.x * 5 + n) + 0.08 * Math.sin(d.y * 6 + n * 2) + 0.07 * Math.sin(d.z * 5.5 + n * 3);
  const core = new THREE.IcosahedronGeometry(1, 3).getAttribute("position");
  for (let i = 0; i < core.count; i++) { a.fromBufferAttribute(core, i).normalize(); vert(a.clone().multiplyScalar(bump(a) * 0.93), a, 0.5 + 0.22 * a.y); }
  for (let i = 0; i < 620; i++) { // leaves: small tilted diamonds standing off the surface
    const y = 1 - (2 * (i + 0.5)) / 620, w = Math.sqrt(1 - y * y), f = i * 2.39996;
    a.set(Math.cos(f) * w, y, Math.sin(f) * w); t.set(r() - 0.5, r() - 0.5, r() - 0.5).cross(a).normalize(); u.crossVectors(a, t);
    const s = 0.1 + r() * 0.07, tip = 0.5 + r() * 0.5, c = a.clone().multiplyScalar(bump(a) * (0.93 + r() * 0.08)), k = (0.82 + 0.26 * y) * (0.84 + r() * 0.34);
    const p0 = c.clone().addScaledVector(t, -s), p1 = c.clone().addScaledVector(u, s * 0.6).addScaledVector(a, s * 0.35), p2 = c.clone().addScaledVector(t, s).addScaledVector(a, s * tip), p3 = c.clone().addScaledVector(u, -s * 0.6).addScaledVector(a, s * 0.35);
    v.copy(a).addScaledVector(t, (r() - 0.5) * 0.7).normalize();
    for (const p of [p0, p1, p2, p0, p2, p3]) vert(p, v, p === p2 ? k * 1.18 : k);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  return (blobs[n] = g);
};
const leafMat = (leaf: string) => { const m = new THREE.MeshStandardMaterial({ color: new THREE.Color(leaf).multiplyScalar(1.15), roughness: 0.85, vertexColors: true, side: THREE.DoubleSide }); m.userData.kind = "leaf"; return m; };
/** tree: trunk with two branches and a crown of three to five leafy blobs (23/12: same size and place as the old low-poly one) */
export const tree = (g: THREE.Object3D, leaf: string, seed: number, size = 1) => {
  const r = rng(seed), lm = leafMat(leaf), bark = matte("#6a4a32", 0.9);
  cyl(g, 0.5 * size, 5 * size, [0, 0, 0], bark, 12, 0.3 * size);
  for (const sx of [-1, 1]) { const b = cyl(g, 0.2 * size, 2.4 * size, [sx * 0.7 * size, 3.2 * size, 0], bark, 8, 0.12 * size); b.rotation.z = -sx * 0.6; }
  for (let i = 0; i < 3; i++) {
    const R = (2.1 + r() * 0.9) * size, m = put(g, leafBlob(seed + i), lm, [(r() - 0.5) * 2 * size, (5.4 + r() * 1.6) * size, (r() - 0.5) * 2 * size]);
    m.scale.setScalar(R); m.rotation.y = seed + i * 2;
  }
  return g;
};
/** one skirt of pine branches (radius 1, height 1): drooping needled tips all round */
let SKIRT: THREE.BufferGeometry | null = null;
const pineSkirt = () => {
  if (SKIRT) return SKIRT;
  const pos: number[] = [], col: number[] = [], r = rng(41), N = 26;
  for (let ring = 0; ring < 3; ring++) for (let i = 0; i < N; i++) {
    const a = ((i + ring / 3) / N) * Math.PI * 2, w = Math.PI / N * 1.5, y1 = 1 - ring * 0.3, R = (0.42 + ring * 0.29) * (0.88 + r() * 0.24), y0 = y1 - 0.62, k = 0.72 + r() * 0.35;
    pos.push(0, y1, 0, Math.cos(a + w) * R * 0.72, y0 + 0.14, Math.sin(a + w) * R * 0.72, Math.cos(a) * R, y0, Math.sin(a) * R, 0, y1, 0, Math.cos(a) * R, y0, Math.sin(a) * R, Math.cos(a - w) * R * 0.72, y0 + 0.14, Math.sin(a - w) * R * 0.72);
    for (const q of [0.55, k, k * 1.35, 0.55, k * 1.35, k]) col.push(q, q, q);
  }
  SKIRT = new THREE.BufferGeometry();
  SKIRT.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); SKIRT.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  SKIRT.computeVertexNormals();
  return SKIRT;
};
export const pine = (g: THREE.Object3D, leaf: string, size = 1) => {
  const lm = leafMat(leaf);
  cyl(g, 0.4 * size, 5 * size, [0, 0, 0], matte("#5a3e2a", 0.9), 10, 0.25 * size);
  for (let i = 0; i < 5; i++) { const R = (3.4 - i * 0.62) * size, m = put(g, pineSkirt(), lm, [0, (1.9 + i * 1.65) * size, 0]); m.scale.set(R, 3.1 * size, R); m.rotation.y = i * 1.7; }
  return g;
};
export const palm = (g: THREE.Object3D, seed: number) => {
  const r = rng(seed), trunk = matte("#9a7a52", 0.9), leaf = new THREE.MeshStandardMaterial({ color: "#4a9a48", roughness: 0.8, side: THREE.DoubleSide, flatShading: true });
  const lean = (r() - 0.5) * 0.3;
  for (let i = 0; i < 9; i++) { const m = cyl(g, 0.42 - i * 0.02, 1.25, [lean * i * 1.2, i * 1.2, 0], trunk, 7); m.rotation.z = -lean * 0.8; }
  for (let i = 0; i < 7; i++) { // fronds: each one radiates from the crown and droops
    const arm = new THREE.Group(), tilt = new THREE.Group();
    arm.position.set(lean * 10.8, 10.8, 0); arm.rotation.y = (i / 7) * Math.PI * 2 + r(); tilt.rotation.z = -0.35 - r() * 0.3;
    const f = new THREE.Mesh(new THREE.PlaneGeometry(5.5, 1.3), leaf); f.rotation.x = -Math.PI / 2; f.position.x = 2.6; f.castShadow = true;
    tilt.add(f); arm.add(tilt); g.add(arm);
  }
  return g;
};
/** house: box, gable roof, door and windows on its +Z face */
export const house = (g: THREE.Object3D, w: number, d: number, h: number, wall: string, roof: string, seed: number, door = "#7a4a30") => {
  const r = rng(seed), wm = noisy(shade(wall, 0.88), wall, [w / 8, h / 8], seed, 0.9, 6);
  box(g, [w, h, d], [0, 0, 0], wm);
  const shape = new THREE.Shape([new THREE.Vector2(-w / 2 - 0.6, 0), new THREE.Vector2(w / 2 + 0.6, 0), new THREE.Vector2(0, h * 0.45)]);
  const roofGeo = new THREE.ExtrudeGeometry(shape, { depth: d + 1.2, bevelEnabled: false });
  const rm = new THREE.Mesh(roofGeo, noisy(shade(roof, 0.7), roof, [2, 2], seed + 1, 0.8, 8));
  rm.position.set(0, h, -d / 2 - 0.6); rm.castShadow = true; g.add(rm);
  const dx = w * (r() < 0.5 ? -0.22 : 0.22), frame = matte("#f2efe8", 0.6), dim = matte(shade(roof, 0.6), 0.8), glass = new THREE.MeshStandardMaterial({ map: paneMap(), roughness: 0.15, metalness: 0.1 });
  // door with frame, panels, knob, step and lamp (23/12: the same house with the details a close camera asks for)
  box(g, [2.8, 4.95, 0.22], [dx, 0, d / 2], frame); box(g, [2.2, 4.6, 0.34], [dx, 0, d / 2], matte(door, 0.5));
  for (const [px, py, ph] of [[-0.5, 0.5, 1.5], [0.5, 0.5, 1.5], [-0.5, 2.4, 1.7], [0.5, 2.4, 1.7]]) box(g, [0.72, ph, 0.42], [dx + px, py, d / 2], matte(shade(door, 0.86), 0.5));
  ball(g, 0.12, [dx + 0.85, 2.2, d / 2 + 0.28], shiny("#e0b85a", 0.7), 2);
  box(g, [3.6, 0.35, 1.6], [dx, 0, d / 2 + 0.7], matte("#b8b2a8", 0.9)); box(g, [3.4, 0.2, 1.3], [dx, 5.2, d / 2 + 0.5], dim);
  box(g, [0.35, 0.6, 0.35], [dx + 1.9, 3.7, d / 2 + 0.2], lit("#ffe6b0", 0.95));
  // base, corner boards, eaves and chimney
  box(g, [w + 0.3, 0.8, d + 0.3], [0, 0, 0], matte("#8e8880", 0.95));
  for (const sx of [-1, 1]) { box(g, [0.45, h, 0.45], [sx * (w / 2 - 0.1), 0, d / 2 - 0.1], frame); box(g, [0.4, 0.4, d + 1.4], [sx * (w / 2 + 0.5), h - 0.25, 0], frame); }
  const rise = Math.atan2(h * 0.45, w / 2 + 0.6), len = Math.hypot(h * 0.45, w / 2 + 0.6);
  for (const sx of [-1, 1]) {
    const b = put(g, new THREE.BoxGeometry(len, 0.4, 0.3), frame, [sx * (w / 4 + 0.3), h * 1.225 - 0.12, d / 2 + 0.62]); b.rotation.z = -sx * rise;
    for (let i = 0; i < 9; i++) { // rows of roof tiles
      const u = (i + 0.5) / 9, t = put(g, new THREE.BoxGeometry(len / 9 + 0.12, 0.16, d + 1.3), rm.material as THREE.Material, [sx * (w / 2 + 0.6) * (1 - u), h + h * 0.45 * u + 0.12, 0]); t.rotation.z = -sx * (rise - 0.1);
    }
  }
  box(g, [1.5, 3.4, 1.5], [w * 0.24, h + h * 0.18, -d * 0.12], noisy("#8a4a3a", "#a86450", [1, 1], 3)); box(g, [1.8, 0.35, 1.8], [w * 0.24, h + h * 0.18 + 3.4, -d * 0.12], matte("#c8c0b4", 0.9));
  for (const sx of [-1, 1]) for (const y of h > 11 ? [2.4, 7.6] : [2.6]) {
    const x = sx * w * 0.3; if (Math.abs(x - dx) < 2.9 && y < 5.4) continue; // no window behind the door
    box(g, [2.8, 2.6, 0.3], [x, y, d / 2], frame); put(g, new THREE.PlaneGeometry(2.3, 2.1), glass, [x, y + 1.3, d / 2 + 0.17]);
    box(g, [0.12, 2.1, 0.12], [x, y + 0.25, d / 2 + 0.17], frame); box(g, [2.3, 0.12, 0.12], [x, y + 1.24, d / 2 + 0.17], frame);
    box(g, [3.2, 0.25, 0.7], [x, y - 0.2, d / 2 + 0.25], frame);
    for (const k of [-1, 1]) box(g, [0.7, 2.7, 0.2], [x + k * 1.8, y - 0.05, d / 2 + 0.05], dim); // shutters
    if (y < 4) { box(g, [2.6, 0.55, 0.6], [x, y - 0.75, d / 2 + 0.4], matte("#7a5236", 0.9)); for (let i = 0; i < 6; i++) ball(g, 0.3, [x - 1.05 + i * 0.42, y - 0.08 + (i % 2) * 0.1, d / 2 + 0.45], matte(["#e85a6a", "#4a8a3a", "#f2c23a"][(i + seed) % 3], 0.8), 1); }
  }
  return g;
};
/** window glass: sky reflected at the top, curtains and a dark room behind */
let PANE: THREE.CanvasTexture | null = null;
const paneMap = () => {
  if (PANE) return PANE;
  const { canvas, ctx } = makeCanvas(256), g = ctx.createLinearGradient(0, 0, 90, 256);
  g.addColorStop(0, "#9cc4e8"); g.addColorStop(0.42, "#5f86ac"); g.addColorStop(0.46, "#34465c"); g.addColorStop(1, "#26303e");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 256, 256);
  for (const s of [0, 1]) for (let i = 0; i < 5; i++) { ctx.fillStyle = i % 2 ? "rgba(240,232,216,0.75)" : "rgba(214,204,188,0.75)"; ctx.fillRect(s ? 256 - (i + 1) * 13 : i * 13, 0, 13, 256); }
  ctx.fillStyle = "rgba(255,255,255,0.2)"; ctx.beginPath(); ctx.moveTo(120, 0); ctx.lineTo(170, 0); ctx.lineTo(70, 256); ctx.lineTo(20, 256); ctx.fill();
  return (PANE = toTexture(canvas));
};
export const car = (g: THREE.Object3D, color: string) => {
  const m = shiny(color, 0.3), glass = new THREE.MeshStandardMaterial({ color: "#24303c", roughness: 0.12, metalness: 0.2 }), tyre = matte("#141414", 0.9), chrome = shiny("#c8ccd4", 0.8), black = matte("#1a1a1e", 0.6);
  box(g, [4, 1.5, 8.5], [0, 0.7, 0], m); box(g, [3.8, 0.5, 8.1], [0, 1.9, 0], m); // body with a shoulder line
  box(g, [3.3, 1.35, 4.0], [0, 2.3, -0.4], glass); box(g, [3.4, 0.28, 3.7], [0, 3.5, -0.4], m);
  for (const x of [-1, 1]) for (const z of [-2.3, -0.4, 1.5]) box(g, [0.16, 1.3, 0.22], [x * 1.62, 2.3, z], m); // pillars
  for (const z of [-1, 1]) { box(g, [4.1, 0.5, 0.35], [0, 0.6, z * 4.25], black); box(g, [1.2, 0.35, 0.08], [0, 1.15, z * 4.28], matte("#f4f2ea", 0.5)); } // bumpers and plates
  box(g, [1.7, 0.4, 0.1], [0, 1.6, 4.24], black);
  for (const x of [-1, 1]) {
    box(g, [0.5, 0.3, 0.25], [x * 2.1, 2.3, 1.5], m); box(g, [0.08, 0.1, 0.5], [x * 2.02, 1.75, 0.3], chrome); box(g, [0.04, 1.1, 0.05], [x * 2.0, 0.9, 1.4], black); box(g, [0.04, 1.1, 0.05], [x * 2.0, 0.9, -1.2], black);
    box(g, [0.7, 0.35, 0.1], [x * 1.45, 1.55, -4.24], lit("#e03a30", 0.8));
  }
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
    const w = cyl(g, 0.85, 0.6, [x * 1.85, 0, z * 2.8], tyre, 28); w.rotation.z = Math.PI / 2; w.position.y = 0.85;
    const hub = cyl(g, 0.5, 0.64, [x * 1.85, 0, z * 2.8], chrome, 10); hub.rotation.z = Math.PI / 2; hub.position.y = 0.85;
  }
  for (const x of [-1, 1]) box(g, [0.7, 0.4, 0.1], [x * 1.4, 1.4, 4.26], lit("#fff4d0", 0.9));
  return g;
};
export const lamppost = (g: THREE.Object3D, on = false) => {
  cyl(g, 0.18, 8, [0, 0, 0], matte("#2a2c30", 0.5), 8);
  box(g, [1.6, 0.2, 0.3], [0.7, 8, 0], matte("#2a2c30", 0.5));
  box(g, [0.8, 0.35, 0.6], [1.3, 7.65, 0], on ? lit("#ffe2a8", 1.4) : matte("#e8e4da", 0.4));
  return g;
};
export const plant = (g: THREE.Object3D, size = 1) => {
  cyl(g, 0.6 * size, 1.2 * size, [0, 0, 0], matte("#b86a48", 0.8), 10, 0.75 * size);
  put(g, leafBlob(1), leafMat("#4a8a46"), [0, 2.0 * size, 0]).scale.setScalar(1.1 * size);
  return g;
};
