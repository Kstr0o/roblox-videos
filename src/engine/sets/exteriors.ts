// Library exteriors (10/12). Ground is y = 0; the camera looks toward -Z from +Z. Stand actors near the origin unless
// a set says otherwise. Positions and colours are parameters.
import * as THREE from "three";
import { rng } from "../core/rng";
import { vfx, type Vfx } from "../vfx";
import { at, ball, bench, box, car, cyl, facade, ground, house, lamppost, lit, matte, noisy, palm, pine, shiny, tree } from "./kit";

const P = <T extends object>(d: T, p: Record<string, unknown>) => ({ ...d, ...(p as Partial<T>) });
const GRASS = () => { const m = noisy("#5a8a3e", "#7aac52", [40, 40], 2, 0.95, 16); m.userData.grass = "#6a9b48"; return m; }; // polish() plants blades on it

// ---------- suburb street ----------
export const SUBURB = { walls: ["#f2e6c8", "#c8dcef", "#f2c8c0", "#d8ecd0", "#f4f2ee", "#e8d0f0"], roofs: ["#a84a3a", "#4a5a7a", "#6a4a3a", "#3a3a40"], cars: ["#c83a3a", "#3a6ab8", "#f4f2ee", "#2a2a30"], lamps: false, length: 160 };
export const buildSuburb = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(SUBURB, q), L = p.length;
  ground(scene, 400, L + 200, GRASS(), 0, -L / 2);
  ground(scene, 12, L + 120, noisy("#414147", "#505057", [3, 40], 3, 0.9, 30), 0, -L / 2 + 20, 0.02);
  for (let z = 10; z > -L; z -= 8) box(scene, [0.4, 0.03, 3.5], [0, 0.03, z], matte("#f2efe4", 0.6));
  const kerb = noisy("#a8a49c", "#c8c4bc", [2, 40], 4, 0.9, 20);
  const joint = matte("#8a867e", 0.95), edge = matte("#d4d0c8", 0.85);
  for (const sx of [-1, 1]) {
    box(scene, [4, 0.35, L + 120], [sx * 8, 0, -L / 2 + 20], kerb);
    box(scene, [0.5, 0.42, L + 120], [sx * 6.2, 0, -L / 2 + 20], edge); // kerb stone, then the paving slabs' joints
    for (let z = 26; z > -L; z -= 4) box(scene, [3.5, 0.02, 0.09], [sx * 8.2, 0.345, z], joint);
  }
  const r = rng(7);
  let k = 0;
  for (const sx of [-1, 1]) for (let z = -6; z > -L; z -= 24) {
    const h = at(scene, sx * 24, z, -sx * 90);
    house(h, 16, 12, r() < 0.4 ? 12.5 : 9, p.walls[k % p.walls.length], p.roofs[k % p.roofs.length], 10 + k);
    tree(at(scene, sx * 14, z - 12, 0), r() < 0.5 ? "#4a8a3a" : "#5a9a46", 20 + k);
    for (let i = 0; i < 6; i++) box(scene, [0.2, 1.6, 0.2], [sx * 13, 0, z + 6 - i * 2.4], matte("#f4f2ee", 0.6)); // picket fence
    box(scene, [0.15, 0.3, 14], [sx * 13, 1.1, z], matte("#f4f2ee", 0.6));
    if (k % 3 === 1) car(at(scene, sx * 4.5, z - 8, 0), p.cars[k % p.cars.length]);
    if (k % 2 === 0) lamppost(at(scene, sx * 9.6, z + 4, sx > 0 ? 180 : 0), p.lamps);
    k++;
  }
};

// ---------- park with fountain and playground ----------
export const PARK = { grass: "#6a9e48", path: "#d8c49a", leaves: ["#4a8a3a", "#5aa048", "#e0a03a"], lamps: false };
export const buildPark = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(PARK, q);
  ground(scene, 400, 400, GRASS(), 0, -80);
  const path = noisy("#c4ae84", p.path, [2, 20], 5, 1, 20);
  ground(scene, 7, 120, path, 0, -40, 0.02);
  const ring = new THREE.Mesh(new THREE.RingGeometry(7, 12, 40), path); ring.rotation.x = -Math.PI / 2; ring.position.set(0, 0.03, -22); scene.add(ring);
  // fountain
  const stone = noisy("#9a968e", "#c8c4bc", [3, 1], 6, 0.8, 12);
  cyl(scene, 6.2, 1.6, [0, 0, -22], stone, 32);
  cyl(scene, 5.6, 0.1, [0, 1.45, -22], shiny("#5aa8d8", 0.1), 32);
  cyl(scene, 0.8, 4, [0, 1.4, -22], stone, 12); cyl(scene, 2.2, 0.5, [0, 4.4, -22], stone, 20); cyl(scene, 0.4, 1.6, [0, 4.9, -22], shiny("#a8d8f0", 0.1), 8, 0.1);
  const r = rng(3);
  for (let i = 0; i < 26; i++) {
    const a = r() * Math.PI * 2, d = 18 + r() * 60, x = Math.cos(a) * d, z = -22 + Math.sin(a) * d;
    if (Math.abs(x) < 8 && z > -30) continue; // keep the path and the camera side clear
    tree(at(scene, x, z, 0), p.leaves[i % p.leaves.length], 30 + i, 0.9 + r() * 0.5);
  }
  const wood = matte("#a8743a", 0.7), iron = matte("#2a2c30", 0.5);
  for (const [x, z, yaw] of [[-6, 4, 90], [6, -6, -90], [-6, -14, 90]] as const) bench(at(scene, x, z, yaw), 6, wood, true, iron);
  for (const [x, z] of [[-4.5, -4], [4.5, 8]]) lamppost(at(scene, x, z, x > 0 ? 180 : 0), p.lamps);
  // playground to the right: swings and a slide
  const sw = at(scene, 18, -6, -20), red = shiny("#c83a3a", 0.2);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const leg = box(sw, [0.3, 8, 0.3], [sx * 4, 0, sz * 1.2], red); leg.rotation.x = -sz * 0.15; }
  box(sw, [8.6, 0.35, 0.35], [0, 7.6, 0], red);
  for (const x of [-1.6, 1.6]) { for (const dx of [-0.6, 0.6]) box(sw, [0.06, 5.2, 0.06], [x + dx, 2.4, 0], iron); box(sw, [1.6, 0.2, 0.8], [x, 2.2, 0], matte("#2a2a30")); }
  const sl = at(scene, 22, -18, -60), yel = shiny("#f2c230", 0.2);
  box(sl, [3, 6, 3], [0, 0, 0], shiny("#3a6ab8", 0.2));
  const chute = box(sl, [2.4, 0.3, 9], [0, 2.9, 5.2], yel); chute.rotation.x = 0.62;
  for (let i = 0; i < 40; i++) ball(scene, 0.25, [-12 - r() * 8, 0.3, -6 - r() * 10], matte(["#e05a6a", "#f2c230", "#f4f2ee", "#a85ac8"][i % 4], 0.6), 0);
};

// ---------- beach ----------
export const BEACH = { sand: "#ecd8a8", sea: "#4ab8d8", umbrellas: ["#e05a4a", "#f2c230", "#3a8ae0", "#4ab06a"], tower: true };
export const buildBeach = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(BEACH, q);
  const sand = noisy("#d4bc88", p.sand, [50, 12], 4, 1, 24), tint = new THREE.Color(p.sand);
  if (tint.g > tint.r * 1.15) sand.userData.grass = p.sand; // the set used as a green field (22/12)
  ground(scene, 500, 120, sand, 0, 10);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(600, 400), new THREE.MeshStandardMaterial({ color: p.sea, roughness: 0.35 }));
  sea.rotation.x = -Math.PI / 2; sea.position.set(0, 0.05, -250); scene.add(sea);
  box(scene, [600, 0.08, 2.2], [0, 0.02, -50], matte("#f4f8f8", 0.6)); // foam where the waves land
  ground(scene, 600, 6, noisy("#b89c68", "#cbb07c", [60, 1], 5, 0.6, 30), 0, -46, 0.03); // wet sand
  const r = rng(5);
  for (let i = 0; i < 7; i++) palm(at(scene, -26 - r() * 30, -8 - i * 9 + r() * 4, r() * 360), 60 + i);
  p.umbrellas.forEach((c, i) => {
    const u = at(scene, -12 + i * 9, -14 - (i % 2) * 8, r() * 360);
    cyl(u, 0.12, 6.5, [0, 0, 0], matte("#f4f2ee", 0.5), 6);
    const top = new THREE.Mesh(new THREE.ConeGeometry(3.6, 1.6, 10), matte(c, 0.7)); top.position.y = 6.6; top.castShadow = true; u.add(top);
    box(u, [2.4, 0.06, 5], [1.8, 0, 2], matte(i % 2 ? "#f4f2ee" : c, 0.9));
  });
  if (p.tower) {
    const t = at(scene, 22, -22, -30), wood = matte("#f4f2ee", 0.6);
    for (const [x, z] of [[-1.5, -1.5], [1.5, -1.5], [-1.5, 1.5], [1.5, 1.5]]) box(t, [0.4, 7, 0.4], [x, 0, z], wood);
    box(t, [4.4, 0.4, 4.4], [0, 7, 0], wood); box(t, [4, 3, 4], [0, 7.4, 0], matte("#e05a4a", 0.6)); box(t, [4.6, 0.4, 4.6], [0, 10.4, 0], wood);
  }
  if (p.umbrellas.length) ball(scene, 0.8, [5, 0.8, -4], matte("#f4f2ee", 0.4), 2); // no beach ball when the set is used as an open field (22/12)
};

// ---------- school front and yard ----------
export const SCHOOL = { wall: "#e0b48a", trim: "#f4f2ee", roof: "#5a5a66", yard: "#8a8a90", bus: true };
export const buildSchoolFront = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(SCHOOL, q), Z = -32;
  ground(scene, 400, 300, GRASS(), 0, -60);
  ground(scene, 90, 50, noisy("#6a6a70", p.yard, [10, 6], 6, 0.9, 30), 0, Z + 26, 0.02);
  const fac = facade(p.wall, "#3a4a5a", "#8ab0d0", 0.3, 12, 3, 4);
  box(scene, [80, 22, 16], [0, 0, Z - 8], [noisy("#c49a74", p.wall, [6, 2], 7), noisy("#c49a74", p.wall, [6, 2], 7), matte(p.roof), matte(p.roof), fac, fac]);
  box(scene, [82, 1, 17], [0, 22, Z - 8], matte(p.trim, 0.6));
  // entrance: steps, double door, canopy and a sign band
  for (let i = 0; i < 3; i++) box(scene, [16 - i * 2, 0.5 * (i + 1), 3 - i * 0.8], [0, 0, Z + 1.5 - i * 0.6], matte("#c8c4bc", 0.8));
  box(scene, [9, 8, 0.3], [0, 0, Z + 0.15], matte("#3a4a6a", 0.4));
  box(scene, [0.15, 8, 0.32], [0, 0, Z + 0.16], matte(p.trim));
  box(scene, [14, 0.6, 4], [0, 9, Z + 2], matte(p.trim, 0.6));
  box(scene, [22, 2.6, 0.3], [0, 12, Z + 0.2], matte("#3a5a9a", 0.6));
  for (let i = 0; i < 6; i++) box(scene, [1.6, 1.3, 0.1], [-6 + i * 2.4, 12.6, Z + 0.4], matte(p.trim, 0.6)); // sign letters as blocks (not readable)
  // flag pole
  cyl(scene, 0.15, 18, [-16, 0, Z + 6], shiny("#c8ccd0"), 8);
  box(scene, [4, 2.6, 0.08], [-14, 14.6, Z + 6], matte("#c83a3a", 0.8));
  // basketball hoop on a pole, painted court lines
  const h = at(scene, 26, Z + 18, -90);
  cyl(h, 0.25, 10, [0, 0, 0], matte("#2a2a30", 0.5), 8); box(h, [5, 3.4, 0.25], [0, 9, 0.6], matte("#f4f2ee", 0.3));
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.9, 0.08, 6, 18), shiny("#e0602a")); rim.rotation.x = Math.PI / 2; rim.position.set(0, 9.4, 1.6); h.add(rim);
  const line = matte("#f4f2ee", 0.6);
  box(scene, [0.25, 0.03, 30], [14, 0.04, Z + 26], line); box(scene, [24, 0.03, 0.25], [26, 0.04, Z + 11], line);
  for (const x of [-34, -24, 34]) tree(at(scene, x, Z + 4, 0), "#4a8a3a", Math.abs(x));
  if (p.bus) {
    const b = at(scene, -24, Z + 22, 90), yel = shiny("#f2b81a", 0.3);
    box(b, [6, 6, 22], [0, 1, 0], yel); box(b, [6.05, 1.8, 20], [0, 4.2, -0.5], matte("#2a3440", 0.2));
    box(b, [6.1, 0.3, 22], [0, 3.2, 0], matte("#1c1c22"));
    for (const z of [-7, 7]) for (const x of [-1, 1]) { const w = cyl(b, 1.1, 0.7, [x * 2.9, 0, z], matte("#141414", 0.9), 14); w.rotation.z = Math.PI / 2; w.position.y = 1.1; }
  }
};

// ---------- forest clearing (campfire optional) ----------
export const FOREST = { leaves: ["#2f5a32", "#3a6a3a", "#24482a"], ground: "#5a6a3a", campfire: false, tent: true };
export const buildForest = (scene: THREE.Scene, q: Record<string, unknown>, seed: number): Vfx[] | void => {
  const p = P(FOREST, q);
  ground(scene, 500, 500, noisy("#4a5230", p.ground, [50, 50], 8, 1, 20), 0, -100);
  ground(scene, 26, 26, noisy("#6a5a3e", "#8a7452", [4, 4], 9, 1, 14), 0, -6, 0.02);
  const r = rng(9), rock = new THREE.MeshStandardMaterial({ color: "#8a8a86", roughness: 0.9, flatShading: true });
  for (let i = 0; i < 90; i++) {
    const a = r() * Math.PI * 2, d = 16 + r() * 110, x = Math.cos(a) * d, z = -6 + Math.sin(a) * d;
    if (z > 6 && Math.abs(x) < 30) continue; // keep the camera side open
    pine(at(scene, x, z, r() * 360), p.leaves[i % p.leaves.length], 0.9 + r() * 0.8);
  }
  for (let i = 0; i < 8; i++) { const m = ball(scene, 0.8 + r() * 1.4, [(r() - 0.5) * 40, 0.3, -14 - r() * 20], rock, 0); m.scale.y = 0.6; }
  const log = cyl(scene, 0.6, 6, [0, 0, 0], matte("#6a4a32", 0.9), 10); log.rotation.z = Math.PI / 2; log.position.set(-5, 0.6, -2);
  if (p.tent) {
    const t = new THREE.Mesh(new THREE.ConeGeometry(4.2, 5.5, 4), matte("#e07a3a", 0.8)); t.position.set(7, 2.75, -10); t.rotation.y = Math.PI / 4 + 0.3; t.castShadow = true; scene.add(t);
    box(scene, [0.1, 3.2, 1.6], [7.8, 0, -7.6], matte("#3a2a20"));
  }
  for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2; const s = ball(scene, 0.45, [Math.cos(a) * 1.3, 0.25, -4 + Math.sin(a) * 1.3], rock, 0); s.scale.y = 0.6; }
  for (let i = 0; i < 3; i++) { const w = cyl(scene, 0.18, 2, [0, 0, 0], matte("#5a3e2a", 0.9), 6); w.rotation.set(Math.PI / 2, 0, i * 1.05); w.position.set(0, 0.3, -4); }
  if (!p.campfire) return;
  const f = vfx.get("flame")({ pos: [0, 0.4, -4], size: 1.6, light: 9 }, seed);
  scene.add(f.object);
  return [f];
};

// ---------- city rooftop (night) ----------
export const ROOFTOP = { floor: "#8a8a8e", wall: "#6a6a70", skyline: ["#2a3040", "#343a4c", "#20242e"], windowLit: "#f2d08a", litShare: 0.45, fairyLights: true };
export const buildRooftop = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(ROOFTOP, q);
  ground(scene, 60, 50, noisy("#6a6a6e", p.floor, [8, 8], 10, 0.95, 24), 0, -2);
  const wall = noisy("#56565c", p.wall, [10, 1], 11, 0.9, 20);
  box(scene, [60, 1.6, 0.8], [0, 0, -16], wall);
  for (const sx of [-1, 1]) box(scene, [0.8, 1.6, 50], [sx * 26, 0, 0], wall);
  // air units, a water tank on legs, an antenna
  for (const [x, z] of [[-14, -10], [-10, -11]]) { const u = at(scene, x, z, 0); box(u, [3, 2.6, 2.6], [0, 0, 0], shiny("#b8bcc4", 0.5)); cyl(u, 0.9, 0.1, [0, 2.6, 0], matte("#2a2a30"), 16); }
  const tank = at(scene, 16, -9, 0);
  for (const [x, z] of [[-1.4, -1.4], [1.4, -1.4], [-1.4, 1.4], [1.4, 1.4]]) box(tank, [0.3, 4, 0.3], [x, 0, z], matte("#3a3a40"));
  cyl(tank, 2.6, 4.6, [0, 4, 0], matte("#8a5a3a", 0.8), 16); const roof = new THREE.Mesh(new THREE.ConeGeometry(2.8, 1.4, 16), matte("#5a3a2a", 0.8)); roof.position.set(0, 9.3, 0); tank.add(roof);
  cyl(scene, 0.1, 10, [20, 0, -13], matte("#2a2a30"), 6);
  // skyline below and beyond the parapet: towers with lit windows
  const r = rng(12);
  for (let i = 0; i < 46; i++) {
    const w = 10 + r() * 14, h = 20 + r() * 70, x = -160 + i * 7 + (r() - 0.5) * 6, z = -50 - r() * 150;
    const m = facade(p.skyline[i % p.skyline.length], "#151820", p.windowLit, p.litShare, 6, 12, 100 + i);
    m.map!.repeat.set(Math.round(w / 10), Math.round(h / 20));
    box(scene, [w, h, w], [x, -40, z], m);
  }
  if (p.fairyLights) {
    const bulb = lit("#ffd88a", 1.25);
    for (let k = 0; k < 2; k++) for (let i = 0; i <= 20; i++) {
      const u = i / 20, x = -24 + u * 48, sag = Math.sin(u * Math.PI) * 1.6;
      ball(scene, 0.16, [x, 7.5 - sag - k * 0.6, -14 + k * 10], bulb, 0);
    }
    for (const x of [-24, 24]) cyl(scene, 0.12, 8, [x, 0, -14], matte("#2a2a30"), 6);
  }
};
