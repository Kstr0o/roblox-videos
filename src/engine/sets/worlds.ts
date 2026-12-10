// Monster and adventure sets (10/12, second batch). Same rules as the library sets: interiors open toward +Z with the
// back wall at z = -depth/2, exteriors with the ground at y = 0 and the camera on +Z looking toward -Z. Stand actors near
// the origin. Every colour and switch in the *_DEFAULTS objects can be changed from setParams. Sets with fire return
// their flames so the shot animates them.
import * as THREE from "three";
import { rng } from "../core/rng";
import { vfx, type Vfx } from "../vfx";
import { at, ball, box, chair, cyl, ground, house, lit, matte, noisy, onWall, picture, pine, planks, room, shelf, shiny, table, tiles } from "./kit";

type V3 = [number, number, number];
const P = <T extends object>(d: T, p: Record<string, unknown>) => ({ ...d, ...(p as Partial<T>) });
const flames = (scene: THREE.Scene, spots: V3[], seed: number, size = 1.1, lights = 2): Vfx[] =>
  spots.map((pos, i) => {
    const f = vfx.get("flame")({ pos, size, light: i < lights ? 7 : 0 }, seed + i * 13);
    scene.add(f.object);
    return f;
  });
/** a torch on a wall: bracket and stick; returns where its flame goes */
const torch = (scene: THREE.Scene, x: number, y: number, z: number, wood = "#4a3020"): V3 => {
  const s = cyl(scene, 0.12, 1.2, [x, y, z], matte(wood, 0.9), 6, 0.18);
  s.rotation.x = 0.25;
  return [x, y + 1.25, z + 0.3];
};
const rockMat = (c: string) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.95, flatShading: true });
const SKY_NIGHT: [string, string] = ["#0c1430", "#2a3460"];

// ---------- haunted hall ----------
export const HAUNTED = { wall: "#4a3a52", wallDark: "#2e2436", floor: "#5a4030", sheet: "#d8d4cc", portrait: "#2a2420", candles: true };
export const buildHauntedHall = (scene: THREE.Scene, q: Record<string, unknown>, seed: number) => {
  const p = P(HAUNTED, q), D = 26;
  room(scene, { width: 34, depth: D, height: 16, wall: p.wall, wallDark: p.wallDark, trim: "#2a1e18", floor: planks(p.floor, [6, 10], 4, 10), ceiling: null,
    sides: ["left", "right"], windows: [{ wall: "left", at: -4, w: 4, y0: 5, y1: 12 }], sky: SKY_NIGHT });
  // crooked portraits
  for (const [x, tilt, s] of [[-9, 0.08, 31], [0, -0.05, 32], [9, 0.12, 33]] as const) {
    const m = onWall(scene, picture(p.portrait, ["#6a5a4a", "#8a7a5a", "#3a3a3a"], s), x, 9, 3.6, 4.6, -D / 2, "#8a6a2a");
    m.rotation.z = tilt;
  }
  // stairs up the right side, one step missing
  const step = planks("#4a3426", [1, 1], 6, 2);
  for (let i = 0; i < 9; i++) if (i !== 5) box(scene, [5, 0.5, 1.6], [12, i * 1.1, -D / 2 + 2 + i * 1.5], step);
  box(scene, [0.3, 10, 0.3], [9.4, 0, -D / 2 + 2], matte("#3a2a1e"));
  // furniture under dust sheets
  const sheet = new THREE.MeshStandardMaterial({ color: p.sheet, roughness: 0.95, flatShading: true });
  for (const [x, z, w, h] of [[-10, -6, 6, 3.4], [-4, -9, 3, 4.5], [6, -3, 3, 2.6]] as const) {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(w * 0.42, w * 0.55, h, 7), sheet);
    m.position.set(x, h / 2, z); m.rotation.y = x; m.castShadow = true; m.receiveShadow = true; scene.add(m);
  }
  // grandfather clock
  box(scene, [2.2, 8, 1.4], [-14, 0, -D / 2 + 1.2], matte("#3a2418", 0.6));
  const face = cyl(scene, 0.8, 0.1, [0, 0, 0], matte("#e8e0c8", 0.5), 20); face.rotation.x = Math.PI / 2; face.position.set(-14, 6.6, -D / 2 + 1.95);
  // cobwebs in the corners
  const web = new THREE.MeshBasicMaterial({ color: "#d8d8e0", transparent: true, opacity: 0.35, side: THREE.DoubleSide });
  for (const sx of [-1, 1]) {
    const w = new THREE.Mesh(new THREE.CircleGeometry(3.2, 6, 0, Math.PI / 2), web);
    w.position.set(sx * 16.8, 15.8, -D / 2 + 0.3); w.rotation.z = sx > 0 ? Math.PI : -Math.PI / 2; scene.add(w);
  }
  // chandelier with candles
  const ch = at(scene, 0, -4, 0, 12.5);
  const gold = shiny("#8a6a2a", 0.6);
  cyl(ch, 0.08, 3.5, [0, 0, 0], gold, 6);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(2, 0.1, 6, 24), gold); ring.rotation.x = Math.PI / 2; ch.add(ring);
  const spots: V3[] = [];
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2, x = Math.cos(a) * 2, z = Math.sin(a) * 2;
    cyl(ch, 0.1, 0.5, [x, 0, z], matte("#f2ead8", 0.7), 6);
    spots.push([x, 12.5 + 0.65, -4 + z]);
  }
  return p.candles ? flames(scene, spots, seed, 0.35, 2) : undefined;
};

// ---------- graveyard ----------
export const GRAVEYARD = { grass: "#2e3a2a", stone: "#8a8a90", moon: true, fence: "#1a1a1e" };
export const buildGraveyard = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(GRAVEYARD, q), r = rng(21);
  ground(scene, 400, 400, noisy("#1e281c", p.grass, [40, 40], 11, 1, 16), 0, -80);
  ground(scene, 4, 60, noisy("#4a4236", "#5e5446", [1, 15], 12, 1, 20), 0, -20, 0.02);
  const st = rockMat(p.stone);
  for (let i = 0; i < 22; i++) {
    const sx = i % 2 ? 1 : -1, x = sx * (4 + (i % 4) * 3.2 + r() * 0.8), z = -4 - Math.floor(i / 4) * 5 - r();
    const g = at(scene, x, z, (r() - 0.5) * 20);
    const h = 2 + r() * 1.4;
    box(g, [1.8, h, 0.5], [0, 0, 0], st);
    const top = cyl(g, 0.9, 0.5, [0, 0, 0], st, 12); top.rotation.x = Math.PI / 2; top.position.set(0, h, 0);
    g.rotation.z = (r() - 0.5) * 0.15;
    box(g, [2, 0.12, 3], [0, 0, 1.8], matte("#3a3020", 1)); // the mound
  }
  // crypt at the back
  const c = at(scene, 0, -36, 0);
  box(c, [12, 8, 9], [0, 0, 0], noisy("#5a5a60", "#7a7a80", [3, 2], 13, 0.95, 8));
  const roof = new THREE.Mesh(new THREE.ConeGeometry(8.5, 4, 4), rockMat("#4a4a50")); roof.position.set(0, 10, 0); roof.rotation.y = Math.PI / 4; roof.scale.z = 0.75; c.add(roof);
  for (const x of [-3.5, 3.5]) cyl(c, 0.5, 7, [x, 0, 5], st, 10);
  box(c, [4, 5.5, 0.3], [0, 0, 4.6], matte("#1a1418"));
  // iron fence
  const fm = matte(p.fence, 0.5);
  for (let x = -30; x <= 30; x += 1.2) if (Math.abs(x) > 3) { cyl(scene, 0.07, 3.2, [x, 0, -28], fm, 5); const s = new THREE.Mesh(new THREE.ConeGeometry(0.15, 0.4, 4), fm); s.position.set(x, 3.4, -28); scene.add(s); }
  for (const sx of [-1, 1]) for (const y of [0.6, 2.8]) box(scene, [27, 0.12, 0.12], [sx * 16.5, y, -28], fm);
  // dead trees
  const bark = matte("#2a2220", 0.95);
  for (const [x, z, s] of [[-16, -14, 1], [15, -22, 1.3], [-22, -30, 1.1]] as const) {
    const g = at(scene, x, z, x * 7);
    cyl(g, 0.5 * s, 9 * s, [0, 0, 0], bark, 6, 0.25 * s);
    for (let k = 0; k < 4; k++) { const b = cyl(g, 0.18 * s, 3.5 * s, [0, 0, 0], bark, 5, 0.06 * s); b.position.set(0, (5 + k * 1.1) * s, 0); b.rotation.set(0.3 * (k % 2 ? 1 : -1), k * 1.6, 0.9 * (k % 2 ? 1 : -1)); }
  }
  if (p.moon) { const m = new THREE.Mesh(new THREE.CircleGeometry(9, 32), lit("#f2ecd0", 1.0)); m.position.set(30, 55, -200); scene.add(m); }
};

// ---------- cave ----------
export const CAVE = { rock: "#5a5048", rockDark: "#3a342e", crystal: "#5ae0ff", crystal2: "#c060ff", pool: true, torches: true };
export const buildCave = (scene: THREE.Scene, q: Record<string, unknown>, seed: number) => {
  const p = P(CAVE, q), r = rng(31), rm = rockMat(p.rock), rd = rockMat(p.rockDark);
  ground(scene, 200, 200, noisy(p.rockDark, p.rock, [20, 20], 14, 1, 12), 0, -40);
  // walls: big faceted boulders in a horseshoe, and a ceiling
  for (let i = 0; i < 26; i++) {
    const a = Math.PI * (0.05 + 0.9 * (i / 25)), d = 17 + r() * 3;
    const b = ball(scene, 5 + r() * 3, [Math.cos(a) * d, 2 + r() * 6, -4 - Math.sin(a) * d], i % 2 ? rm : rd, 0);
    b.scale.y = 1.4;
  }
  const ceil = new THREE.Mesh(new THREE.SphereGeometry(24, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: p.rockDark, roughness: 1, flatShading: true, side: THREE.BackSide }));
  ceil.position.set(0, 6, -6); scene.add(ceil);
  // stalactites and stalagmites
  for (let i = 0; i < 26; i++) {
    const x = (r() - 0.5) * 36, z = -2 - r() * 20, h = 1.5 + r() * 3.5;
    const up = i % 2 === 0;
    const c = new THREE.Mesh(new THREE.ConeGeometry(0.4 + r() * 0.5, h, 6), up ? rm : rd);
    if (up) { if (Math.abs(x) < 6 && z > -8) continue; c.position.set(x, h / 2, z); } else { c.position.set(x, 15 - h / 2 - r() * 2, z); c.rotation.x = Math.PI; }
    c.castShadow = true; scene.add(c);
  }
  // glowing crystals
  for (let i = 0; i < 9; i++) {
    const g = at(scene, (i % 2 ? 1 : -1) * (7 + r() * 6), -6 - r() * 12, r() * 360);
    for (let k = 0; k < 3; k++) {
      const h = 1.2 + r() * 2;
      const c = new THREE.Mesh(new THREE.ConeGeometry(0.35, h, 5), lit(i % 3 ? p.crystal : p.crystal2, 0.9));
      c.position.set((k - 1) * 0.5, h / 2, 0); c.rotation.z = (k - 1) * 0.35; g.add(c);
    }
  }
  if (p.pool) { const w = new THREE.Mesh(new THREE.CircleGeometry(4, 20), new THREE.MeshStandardMaterial({ color: "#1a4a5a", roughness: 0.1, metalness: 0.3 })); w.rotation.x = -Math.PI / 2; w.position.set(6, 0.04, -10); scene.add(w); }
  if (!p.torches) return;
  return flames(scene, [torch(scene, -8, 2.5, -12), torch(scene, 9, 2.5, -14)], seed, 0.9, 2);
};

// ---------- mad scientist's lab ----------
export const LAB = { wall: "#3a4a4a", wallDark: "#2a3636", floorA: "#d8dcd8", floorB: "#3a4040", liquid: "#6aff7a", liquid2: "#c070ff", screen: "#4ae0ff" };
export const buildMadLab = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(LAB, q), D = 24;
  room(scene, { width: 34, depth: D, height: 13, wall: p.wall, wallDark: p.wallDark, trim: "#1a2020", floor: tiles(p.floorA, p.floorB, [10, 10], "#5a605c", 4, 0.3), ceiling: "#2a3030",
    sides: ["left", "right"], windows: [], sky: SKY_NIGHT });
  const steel = shiny("#9aa4ac", 0.6);
  for (const x of [-9, 9]) {
    const t = table(at(scene, x, -4, 0), 7, 3, 3, steel, matte("#3a4044", 0.5));
    for (let k = 0; k < 4; k++) {
      const f = cyl(t, 0.35, 0.9 + (k % 2) * 0.5, [-2.4 + k * 1.6, 3, 0], lit(k % 2 ? p.liquid : p.liquid2, 0.85), 10, k % 2 ? 0.12 : 0.35);
      f.castShadow = false;
    }
  }
  // growth tube with something inside
  const tube = at(scene, 0, -9, 0);
  cyl(tube, 1.9, 0.8, [0, 0, 0], steel, 20); cyl(tube, 1.9, 0.8, [0, 8.2, 0], steel, 20);
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 7.4, 24, 1, true), new THREE.MeshStandardMaterial({ color: p.liquid, emissive: p.liquid, emissiveIntensity: 0.35, transparent: true, opacity: 0.45, roughness: 0.1 }));
  glass.position.y = 4.5; tube.add(glass);
  for (let k = 0; k < 6; k++) ball(tube, 0.12 + (k % 3) * 0.05, [Math.sin(k) * 0.8, 1.5 + k * 1.0, Math.cos(k) * 0.6], lit("#e8ffe8", 0.9), 0);
  // tesla coil
  const tc = at(scene, -13, -8, 0);
  cyl(tc, 0.9, 1.2, [0, 0, 0], matte("#2a2a2e"), 12);
  cyl(tc, 0.4, 5, [0, 1.2, 0], shiny("#c87a3a", 0.7), 12);
  const torus = new THREE.Mesh(new THREE.TorusGeometry(1.1, 0.4, 10, 20), steel); torus.rotation.x = Math.PI / 2; torus.position.y = 6.6; tc.add(torus);
  ball(tc, 0.35, [0, 7.3, 0], lit("#bfe8ff", 1.2), 1);
  // monitors on the back wall
  for (const x of [8, 12]) { box(scene, [3.4, 2.4, 0.4], [x, 6, -D / 2 + 0.5], matte("#1a1e22", 0.4)); box(scene, [3, 2, 0.1], [x, 6.2, -D / 2 + 0.75], lit(p.screen, 0.7)); }
  // cables on the floor
  for (let k = 0; k < 3; k++) {
    const pts = [new THREE.Vector3(-13, 0.15, -8), new THREE.Vector3(-6, 0.15, -6 + k), new THREE.Vector3(0, 0.15, -9 + k * 0.3)];
    const c = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 20, 0.12, 6), matte(["#c83a3a", "#2a2a2e", "#f2c230"][k], 0.6)); scene.add(c);
  }
  shelf(at(scene, -12, -D / 2 + 1, 0), 6, 7, "#3a4044", ["#6aff7a", "#c070ff", "#f2c230", "#e8e8e8"], 41, 3);
};

// ---------- dungeon ----------
export const DUNGEON = { wall: "#5a5650", wallDark: "#3e3a36", floor: "#4a4640", bars: "#2a2a2e", torches: true };
export const buildDungeon = (scene: THREE.Scene, q: Record<string, unknown>, seed: number) => {
  const p = P(DUNGEON, q), D = 24;
  room(scene, { width: 30, depth: D, height: 12, wall: p.wall, wallDark: p.wallDark, trim: "#2a2824", floor: noisy("#34302c", p.floor, [10, 10], 15, 1, 24), ceiling: "#2a2824",
    sides: ["left", "right"], windows: [], sky: SKY_NIGHT });
  // stone blocks drawn on the back wall
  const joint = matte("#2a2622", 1);
  for (let y = 1.5; y < 12; y += 1.5) box(scene, [30, 0.08, 0.05], [0, y, -D / 2 + 0.03], joint);
  // two cells with bars on the back wall
  const bars = matte(p.bars, 0.4);
  for (const cx of [-8, 8]) {
    for (let k = -4; k <= 4; k++) cyl(scene, 0.09, 8, [cx + k * 0.55, 0, -D / 2 + 5], bars, 6);
    for (const y of [0.3, 7.8]) box(scene, [5.2, 0.25, 0.25], [cx, y, -D / 2 + 5], bars);
    for (const sx of [-1, 1]) box(scene, [0.4, 8, 5], [cx + sx * 2.8, 0, -D / 2 + 2.5], noisy(p.wallDark, p.wall, [1, 2], 16, 0.95, 6));
    // chain on the cell wall
    for (let k = 0; k < 5; k++) { const l = new THREE.Mesh(new THREE.TorusGeometry(0.18, 0.05, 6, 10), shiny("#5a5a60", 0.6)); l.position.set(cx, 6 - k * 0.32, -D / 2 + 0.3); l.rotation.y = k % 2 ? Math.PI / 2 : 0; scene.add(l); }
  }
  // barrel and a stool
  const bw = planks("#6a4a2e", [1, 1], 17, 6);
  cyl(scene, 1, 2.4, [12, 0, -2], bw, 14, 0.9); cyl(scene, 1.02, 0.12, [12, 0.5, -2], matte("#3a3a3e"), 14); cyl(scene, 1.02, 0.12, [12, 1.9, -2], matte("#3a3a3e"), 14);
  if (!p.torches) return;
  return flames(scene, [torch(scene, 0, 5.5, -D / 2 + 0.4), torch(scene, -14.5, 5.5, 0)], seed, 1.0, 2);
};

// ---------- spaceship bridge ----------
export const SPACESHIP = { wall: "#c8ccd4", wallDark: "#9aa0aa", floorA: "#5a606a", floorB: "#4a5058", accent: "#3a8ae0", screen: "#4ae0ff", planet: "#e0703a" };
export const buildSpaceship = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(SPACESHIP, q), D = 24;
  room(scene, { width: 32, depth: D, height: 12, wall: p.wall, wallDark: p.wallDark, trim: p.accent, floor: tiles(p.floorA, p.floorB, [8, 8], "#2a2e34", 4, 0.3), ceiling: "#e8eaf0",
    sides: ["left", "right"], windows: [], sky: SKY_NIGHT });
  // the big front window onto space: black glass with stars and a planet
  const win = new THREE.Mesh(new THREE.PlaneGeometry(22, 7), new THREE.MeshBasicMaterial({ color: "#04060e", fog: false }));
  win.position.set(0, 7, -D / 2 + 0.3); scene.add(win);
  const r = rng(51), starM = lit("#ffffff", 1.1);
  for (let i = 0; i < 90; i++) { const s = new THREE.Mesh(new THREE.PlaneGeometry(0.06 + r() * 0.06, 0.06 + r() * 0.06), starM); s.position.set((r() - 0.5) * 21, 3.7 + r() * 6.6, -D / 2 + 0.35); scene.add(s); }
  const planet = new THREE.Mesh(new THREE.CircleGeometry(2.2, 32), lit(p.planet, 0.8)); planet.position.set(6, 8.5, -D / 2 + 0.36); scene.add(planet);
  for (const x of [-11, 11]) box(scene, [0.6, 7.6, 0.5], [x, 3.2, -D / 2 + 0.5], matte(p.wallDark));
  box(scene, [23, 0.6, 0.6], [0, 10.5, -D / 2 + 0.5], matte(p.wallDark)); box(scene, [23, 0.6, 0.6], [0, 3.2, -D / 2 + 0.5], matte(p.wallDark));
  // consoles with screens and buttons
  for (const [x, z, yaw] of [[-8, -6, 20], [8, -6, -20], [0, -8, 0]] as const) {
    const g = at(scene, x, z, yaw);
    box(g, [5, 2.6, 2], [0, 0, 0], matte("#3a3e46", 0.5));
    const top = box(g, [5, 0.3, 2.4], [0, 2.6, 0.1], matte("#2a2e34", 0.5)); top.rotation.x = -0.3;
    box(g, [4.2, 0.1, 1.4], [0, 2.85, 0.15], lit(p.screen, 0.6)).rotation.x = -0.3;
    for (let k = 0; k < 5; k++) box(g, [0.3, 0.15, 0.3], [-1.6 + k * 0.8, 2.7, 1.05], lit(["#e04040", "#f2c230", "#40c060"][k % 3], 0.9));
  }
  // captain's chair
  const c = at(scene, -9, 1, 60);
  chair(c, shiny(p.accent, 0.2));
  box(c, [2.4, 0.3, 2.2], [0, 2.4, 0], matte("#2a2e34"));
};

// ---------- snowy village ----------
export const SNOW = { snow: "#eef2f8", snowShade: "#c8d4e4", walls: ["#a84a3a", "#6a4a3a", "#3a6a5a"], roof: "#f4f6fa", leaves: "#2e5a40", snowman: true };
export const buildSnowVillage = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(SNOW, q), r = rng(61);
  ground(scene, 500, 500, noisy(p.snowShade, p.snow, [40, 40], 18, 0.9, 10), 0, -100);
  const snowM = new THREE.MeshStandardMaterial({ color: p.snow, roughness: 0.9, flatShading: true });
  for (let i = 0; i < 5; i++) house(at(scene, (i % 2 ? 1 : -1) * (16 + i * 2), -14 - i * 10, (i % 2 ? -1 : 1) * 70), 12, 10, 8, p.walls[i % p.walls.length], p.roof, 70 + i);
  for (let i = 0; i < 40; i++) {
    const a = r() * Math.PI * 2, d = 25 + r() * 90, x = Math.cos(a) * d, z = -10 + Math.sin(a) * d;
    if (z > 5 && Math.abs(x) < 30) continue;
    const g = at(scene, x, z, r() * 360), s = 0.9 + r() * 0.7;
    pine(g, p.leaves, s);
    for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(new THREE.ConeGeometry((1.6 - k * 0.4) * s, 1.4 * s, 8), snowM); c.position.set(0, (5.4 + k * 2.4) * s, 0); g.add(c); }
  }
  for (let i = 0; i < 12; i++) { const m = ball(scene, 1 + r() * 2, [(r() - 0.5) * 60, -0.4, -6 - r() * 40], snowM, 1); m.scale.y = 0.4; }
  if (p.snowman) {
    const s = at(scene, 7, -6, -20);
    ball(s, 1.6, [0, 1.4, 0], snowM, 2); ball(s, 1.1, [0, 3.7, 0], snowM, 2); ball(s, 0.75, [0, 5.3, 0], snowM, 2);
    const nose = new THREE.Mesh(new THREE.ConeGeometry(0.15, 0.7, 8), matte("#e07a2a")); nose.rotation.x = Math.PI / 2; nose.position.set(0, 5.3, 1.0); s.add(nose);
    for (const x of [-0.25, 0.25]) ball(s, 0.09, [x, 5.55, 0.7], matte("#1a1a1a"), 0);
    cyl(s, 0.55, 0.9, [0, 5.95, 0], matte("#1a1a1e"), 14); cyl(s, 0.85, 0.08, [0, 5.95, 0], matte("#1a1a1e"), 14);
  }
};

// ---------- desert with a pyramid ----------
export const DESERT = { sand: "#e8c88a", sandDark: "#c8a46a", stone: "#d8b878", cactus: "#4a8a4a", pyramid: true };
export const buildDesert = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(DESERT, q), r = rng(71);
  ground(scene, 800, 800, noisy(p.sandDark, p.sand, [60, 60], 19, 1, 14), 0, -200);
  const sandM = new THREE.MeshStandardMaterial({ color: p.sand, roughness: 1, flatShading: true });
  for (let i = 0; i < 10; i++) { const d = ball(scene, 14 + r() * 16, [(r() - 0.5) * 300, -10, -60 - r() * 160], sandM, 1); d.scale.set(1.6, 0.45, 1); }
  if (p.pyramid) {
    const py = new THREE.Mesh(new THREE.ConeGeometry(48, 46, 4), new THREE.MeshStandardMaterial({ color: p.stone, roughness: 0.95, flatShading: true }));
    py.position.set(-20, 23, -160); py.rotation.y = Math.PI / 4 + 0.2; py.castShadow = true; scene.add(py);
  }
  const cm = matte(p.cactus, 0.8);
  for (const [x, z, s] of [[-7, -8, 1], [9, -12, 1.3], [-14, -22, 0.9], [16, -30, 1.1]] as const) {
    const g = at(scene, x, z, x * 10);
    cyl(g, 0.6 * s, 6 * s, [0, 0, 0], cm, 10);
    for (const sx of [-1, 1]) { const a = cyl(g, 0.4 * s, 2.2 * s, [sx * 1.2 * s, (2.5 + (sx > 0 ? 1 : 0)) * s, 0], cm, 8); const b = cyl(g, 0.4 * s, 1.2 * s, [sx * 0.7 * s, (2.3 + (sx > 0 ? 1 : 0)) * s, 0], cm, 8); b.rotation.z = Math.PI / 2; a.position.y += 0.5 * s; }
  }
  const rk = rockMat("#b08a5a");
  for (let i = 0; i < 8; i++) { const m = ball(scene, 0.8 + r() * 1.6, [(r() - 0.5) * 50, 0.2, -8 - r() * 30], rk, 0); m.scale.y = 0.55; }
  // bleached bones near the path
  for (let k = 0; k < 3; k++) { const b = cyl(scene, 0.12, 1.6, [0, 0, 0], matte("#f2ead8", 0.7), 6); b.rotation.set(Math.PI / 2, k, 0); b.position.set(3 + k * 0.5, 0.12, -3 - k * 0.4); }
};

// ---------- pirate ship deck ----------
export const PIRATE = { deck: "#9a6a42", hull: "#5a3a22", sail: "#f2ead2", flag: "#141418", sea: "#2a6a8a" };
export const buildPirateDeck = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(PIRATE, q);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(1200, 1200), new THREE.MeshStandardMaterial({ color: p.sea, roughness: 0.25, metalness: 0.2 }));
  sea.rotation.x = -Math.PI / 2; sea.position.y = -3; scene.add(sea);
  box(scene, [22, 0.6, 60], [0, -0.6, -16], planks(p.deck, [6, 16], 21, 10));
  const hull = matte(p.hull, 0.8);
  for (const sx of [-1, 1]) {
    box(scene, [0.6, 2, 60], [sx * 11, 0, -16], hull);
    for (let z = 10; z > -44; z -= 3) cyl(scene, 0.15, 2.4, [sx * 11, 0, z], matte("#3a2414"), 6);
    box(scene, [0.5, 0.3, 60], [sx * 11, 2.4, -16], matte("#3a2414"));
  }
  // mast, yard and sail
  cyl(scene, 0.8, 34, [0, 0, -14], matte("#6a4628", 0.85), 12, 0.5);
  const yard = cyl(scene, 0.35, 20, [0, 0, 0], matte("#6a4628", 0.85), 8); yard.rotation.z = Math.PI / 2; yard.position.set(0, 26, -13.4);
  const sail = new THREE.Mesh(new THREE.PlaneGeometry(18, 14, 8, 4), new THREE.MeshStandardMaterial({ color: p.sail, roughness: 0.9, side: THREE.DoubleSide }));
  const pos = sail.geometry.getAttribute("position");
  for (let i = 0; i < pos.count; i++) pos.setZ(i, Math.cos((pos.getX(i) / 18) * Math.PI) * 1.6); // billowing
  sail.geometry.computeVertexNormals(); sail.position.set(0, 18.5, -12.6); scene.add(sail);
  const flag = new THREE.Mesh(new THREE.PlaneGeometry(4, 2.6), new THREE.MeshStandardMaterial({ color: p.flag, side: THREE.DoubleSide })); flag.position.set(2, 33, -14); scene.add(flag);
  ball(scene, 0.45, [2, 33.2, -13.9], matte("#f4f2ee"), 1);
  // wheel, cannons, barrels, treasure chest
  const w = at(scene, 0, -26, 0);
  cyl(w, 0.25, 3.2, [0, 0, 0], matte("#5a3a22"), 8);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.4, 0.12, 6, 20), matte("#6a4628")); rim.position.set(0, 4.3, 0); w.add(rim);
  for (let k = 0; k < 8; k++) { const s = cyl(w, 0.06, 3.6, [0, 0, 0], matte("#6a4628"), 5); s.position.set(0, 4.3, 0); s.rotation.z = (k / 8) * Math.PI; }
  for (const sx of [-1, 1]) for (const z of [-4, -22]) {
    const c = cyl(scene, 0.5, 3.2, [0, 0, 0], matte("#1e1e22", 0.4), 12, 0.38); c.rotation.z = (sx * Math.PI) / 2; c.position.set(sx * 9.4, 1.6, z);
    for (const dz of [-0.9, 0.9]) { const wh = cyl(scene, 0.45, 0.3, [0, 0, 0], matte("#5a3a22"), 10); wh.rotation.z = Math.PI / 2; wh.position.set(sx * 9.0, 0.45, z + dz); }
  }
  const bw = planks("#7a5232", [1, 1], 22, 6);
  for (const [x, z] of [[-7, 2], [-8, 0], [7, -30]] as const) cyl(scene, 0.9, 2.2, [x, 0, z], bw, 14, 0.8);
  const ch = at(scene, 5, -2, -30);
  box(ch, [2.6, 1.6, 1.6], [0, 0, 0], matte("#6a4628")); box(ch, [2.7, 0.2, 1.7], [0, 1.0, 0], matte("#d8b04a"));
  for (let k = 0; k < 5; k++) ball(ch, 0.25, [-0.8 + k * 0.4, 1.7, 0], shiny("#f2c230", 0.8), 0);
};

// ---------- castle throne room ----------
export const THRONE = { wall: "#8a8690", wallDark: "#6a6670", floorA: "#c8c4bc", floorB: "#8a8680", carpet: "#a8202a", gold: "#d8b04a", banner: "#2a4aa8", torches: true };
export const buildThroneRoom = (scene: THREE.Scene, q: Record<string, unknown>, seed: number) => {
  const p = P(THRONE, q), D = 34;
  room(scene, { width: 36, depth: D, height: 20, wall: p.wall, wallDark: p.wallDark, trim: "#4a4650", floor: tiles(p.floorA, p.floorB, [8, 8], "#6a6660", 4, 0.4), ceiling: null,
    sides: ["left", "right"], windows: [{ wall: "back", at: -10, w: 3, y0: 9, y1: 16 }, { wall: "back", at: 10, w: 3, y0: 9, y1: 16 }], sky: ["#7fa8e0", "#dbe8f6"] });
  box(scene, [6, 0.05, D + 10], [0, 0, 0], matte(p.carpet, 0.95));
  const stone = noisy(p.wallDark, p.wall, [1, 4], 23, 0.9, 6);
  for (const sx of [-1, 1]) for (const z of [-10, -2, 6]) {
    cyl(scene, 1.1, 18, [sx * 9, 0, z], stone, 12);
    const ban = box(scene, [2.4, 6, 0.1], [sx * 9, 9, z + 1.2], matte(p.banner, 0.9));
    ban.castShadow = false;
    box(scene, [1, 1, 0.12], [sx * 9, 12, z + 1.25], matte(p.gold, 0.5));
  }
  // dais and throne
  const gold = shiny(p.gold, 0.7);
  box(scene, [12, 0.8, 6], [0, 0, -D / 2 + 4], stone); box(scene, [9, 0.8, 4.5], [0, 0.8, -D / 2 + 4], stone);
  const t = at(scene, 0, -D / 2 + 4.4, 0, 1.6);
  box(t, [4, 1.5, 3], [0, 0, 0], matte(p.carpet, 0.8));
  box(t, [4.4, 0.3, 3.2], [0, 1.4, 0], gold);
  box(t, [4.4, 7, 0.6], [0, 1.4, -1.5], gold);
  for (const sx of [-1, 1]) { box(t, [0.6, 2, 3], [sx * 2.1, 1.4, 0], gold); ball(t, 0.4, [sx * 2.1, 8.6, -1.5], gold, 1); }
  box(t, [3, 4.6, 0.2], [0, 2.4, -1.15], matte(p.carpet, 0.8));
  if (!p.torches) return;
  return flames(scene, [torch(scene, -16.5, 6, -6), torch(scene, 16.5, 6, -6), torch(scene, -5, 6, -D / 2 + 0.4), torch(scene, 5, 6, -D / 2 + 0.4)], seed, 1.0, 2);
};
