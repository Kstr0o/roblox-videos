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
/** for screens, lamps and lit panels: lit from inside, kept under bloom threshold unless `gain` > 1 */
export const lit = (color: string, gain = 0.85) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(gain) });
const fromCanvas = (c: HTMLCanvasElement, rep: [number, number], rough: number, bump = 0.5) =>
  new THREE.MeshStandardMaterial({ map: toTexture(c, rep), bumpMap: toTexture(c, rep), bumpScale: bump, roughness: rough });
/** soft two-tone noise: plaster, concrete, grass, sand, carpet */
export const noisy = (dark: string, light: string, rep: [number, number], seed = 1, rough = 0.85, cells = 10) =>
  fromCanvas(noiseCanvas({ size: 256, seed, dark, light, baseCells: cells, octaves: 4, contrast: 1.2, grain: 0.3 }), rep, rough);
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
/** low-poly tree: trunk and two or three faceted blobs */
export const tree = (g: THREE.Object3D, leaf: string, seed: number, size = 1) => {
  const r = rng(seed), lm = new THREE.MeshStandardMaterial({ color: leaf, roughness: 0.9, flatShading: true });
  cyl(g, 0.45 * size, 5 * size, [0, 0, 0], matte("#6a4a32", 0.9), 7, 0.32 * size);
  for (let i = 0; i < 3; i++) ball(g, (2.1 + r() * 0.9) * size, [(r() - 0.5) * 2 * size, (5.4 + r() * 1.6) * size, (r() - 0.5) * 2 * size], lm, 0);
  return g;
};
export const pine = (g: THREE.Object3D, leaf: string, size = 1) => {
  const lm = new THREE.MeshStandardMaterial({ color: leaf, roughness: 0.9, flatShading: true });
  cyl(g, 0.4 * size, 3 * size, [0, 0, 0], matte("#5a3e2a", 0.9), 7);
  for (let i = 0; i < 3; i++) put(g, new THREE.ConeGeometry((3.2 - i * 0.8) * size, 4 * size, 8), lm, [0, (4 + i * 2.4) * size, 0]);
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
  box(g, [2.2, 4.6, 0.2], [w * (r() < 0.5 ? -0.22 : 0.22), 0, d / 2], matte(door, 0.6));
  const glass = matte("#3a4658", 0.3), frame = matte("#f2efe8", 0.6);
  for (const sx of [-1, 1]) for (const y of h > 11 ? [2.4, 7.6] : [2.6]) {
    box(g, [2.8, 2.6, 0.3], [sx * w * 0.3, y, d / 2], frame);
    box(g, [2.3, 2.1, 0.32], [sx * w * 0.3, y + 0.25, d / 2], glass);
  }
  return g;
};
export const car = (g: THREE.Object3D, color: string) => {
  const m = shiny(color, 0.3), glass = matte("#24303c", 0.2), tyre = matte("#141414", 0.9);
  box(g, [4, 1.6, 8.5], [0, 0.6, 0], m);
  box(g, [3.6, 1.4, 4.4], [0, 2.2, -0.4], m);
  box(g, [3.66, 1.0, 4.0], [0, 2.4, -0.4], glass);
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { const w = cyl(g, 0.8, 0.6, [x * 1.9, 0, z * 2.8], tyre, 12); w.rotation.z = Math.PI / 2; w.position.y = 0.8; }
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
  ball(g, 1.1 * size, [0, 2.0 * size, 0], new THREE.MeshStandardMaterial({ color: "#4a8a46", roughness: 0.9, flatShading: true }), 0);
  return g;
};
