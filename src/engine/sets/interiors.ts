// Library interiors (10/12): rooms open toward +Z, back wall at z = -depth/2. Stand actors near the origin and
// put the camera on +Z (about [0, 4.5, 13] looking at [0, 3.8, 0]). Positions and colours are parameters.
import * as THREE from "three";
import { rng } from "../core/rng";
import { at, ball, bed, bench, box, ceilingLights, chair, cyl, lit, matte, noisy, onWall, picture, planks, plant, room, shelf, shiny, sofa, table, tiles } from "./kit";

const BOOKS = ["#b84a3a", "#3a6ab8", "#e0b040", "#4a9a5a", "#7a4a9a", "#e8e2d4", "#2a2a34"];
const SKY_DAY: [string, string] = ["#7fa8e0", "#dbe8f6"];
const P = <T extends object>(d: T, p: Record<string, unknown>) => ({ ...d, ...(p as Partial<T>) });

// ---------- classroom ----------
export const CLASSROOM = { wall: "#cfdcc4", wallDark: "#b4c2a8", floorA: "#d8d0bc", floorB: "#c2b8a2", desk: "#c89a62", chair: "#3a6ab8", board: "#2f4a3a", rows: 3, cols: 4 };
export const buildClassroom = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(CLASSROOM, q), D = 24;
  room(scene, { width: 32, depth: D, height: 12, wall: p.wall, wallDark: p.wallDark, trim: "#7a5a3c", floor: tiles(p.floorA, p.floorB, [10, 10], "#9a9284"), ceiling: "#e8e6e0",
    sides: ["left", "right"], windows: [-7, 0, 7].map((z) => ({ wall: "left" as const, at: z, w: 4.5, y0: 4.5, y1: 9 })), sky: SKY_DAY });
  onWall(scene, picture(p.board, ["#e8efe8"], 3, "chalk"), 0, 7, 15, 4.6, -D / 2, "#7a5a3c");
  box(scene, [15, 0.25, 0.5], [0, 4.4, -D / 2 + 0.3], matte("#7a5a3c"));
  onWall(scene, picture("#f4efe4", ["#e05a4a", "#3a8ae0", "#f2c230"], 7), -12, 7, 3.5, 4.5, -D / 2);
  onWall(scene, picture("#f4efe4", ["#4ab06a", "#e08a3a", "#7a4a9a"], 9), 12, 7, 3.5, 4.5, -D / 2);
  const clock = cyl(scene, 0.9, 0.2, [0, 0, 0], matte("#f4f2ee", 0.5), 24); clock.rotation.x = Math.PI / 2; clock.position.set(0, 10.4, -D / 2 + 0.3);
  const desk = matte(p.desk, 0.6), seat = shiny(p.chair, 0.1);
  table(at(scene, -9, -7.5, 0), 6, 2.6, 3, desk, matte("#5a4a3a"));
  chair(at(scene, -9, -9.4, 0), seat);
  const xs = [-10.5, -5.5, 5.5, 10.5].slice(0, p.cols);
  for (let r = 0; r < p.rows; r++) for (const x of xs) {
    const z = -2.5 + r * 5;
    table(at(scene, x, z, 0), 3.2, 2, 2.6, desk, matte("#4a4a50", 0.5));
    chair(at(scene, x, z + 2, 180), seat);
  }
};

// ---------- school hallway with lockers ----------
export const HALLWAY = { wall: "#e8e2d2", wallDark: "#cfc8b6", lockers: ["#3a6ab8", "#3a6ab8", "#2f5a9e"], floorA: "#e8e4dc", floorB: "#8a2a2a", length: 70 };
export const buildHallway = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(HALLWAY, q), W = 16, D = p.length;
  room(scene, { width: W, depth: D, height: 11, wall: p.wall, wallDark: p.wallDark, trim: "#5a5a60", floor: tiles(p.floorA, p.floorB, [4, D / 4], "#9a968e", 4, 0.25),
    ceiling: "#f0eee8", sides: ["left", "right"], windows: [{ wall: "back", at: 0, w: 6, y0: 4, y1: 9 }], sky: SKY_DAY });
  // the room() back wall sits at -D/2; the corridor runs from there toward the camera
  ceilingLights(scene, 11, [0], Array.from({ length: Math.floor(D / 8) }, (_, i) => -D / 2 + 4 + i * 8), [2, 4]);
  const handle = matte("#c8c8cc", 0.3), gap = matte("#1c2430", 0.6);
  for (const sx of [-1, 1]) {
    let k = 0;
    for (let z = -D / 2 + 1.5; z < D / 2 + 8; z += 1.9) {
      k++;
      if (k % 9 === 0) { // a classroom door every few lockers
        box(scene, [0.3, 7.6, 4.4], [sx * (W / 2 - 0.15), 0, z + 1.2], matte("#5a5a60", 0.6));
        box(scene, [0.35, 7.2, 3.8], [sx * (W / 2 - 0.2), 0, z + 1.2], matte("#a87a4a", 0.6));
        box(scene, [0.4, 1.6, 1.0], [sx * (W / 2 - 0.25), 4.6, z + 1.2], matte("#8ab4d8", 0.2));
        z += 3.4; continue;
      }
      const col = p.lockers[k % p.lockers.length];
      box(scene, [1.4, 7.4, 1.8], [sx * (W / 2 - 0.7), 0, z], shiny(col, 0.35));
      box(scene, [1.42, 7.4, 0.08], [sx * (W / 2 - 0.7), 0, z + 0.92], gap);
      box(scene, [0.1, 0.5, 0.2], [sx * (W / 2 - 1.45), 3.6, z + 0.5], handle);
      for (const y of [6.2, 6.5, 6.8]) box(scene, [0.06, 0.08, 1.0], [sx * (W / 2 - 1.42), y, z], gap);
    }
  }
  onWall(scene, picture("#c8a46a", ["#f4f2ee", "#f2c230", "#e05a4a"], 13), -5, 6, 3.6, 2.6, -D / 2, "#7a5a3c");
};

// ---------- cafeteria ----------
export const CAFETERIA = { wall: "#f2deb0", wallDark: "#dcc494", band: "#e07a4a", floorA: "#eeeae2", floorB: "#b8c8d8", table: "#e8e4dc", bench: "#4a8ac8" };
export const buildCafeteria = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(CAFETERIA, q), D = 26;
  room(scene, { width: 36, depth: D, height: 12, wall: p.wall, wallDark: p.wallDark, trim: "#6a5a4a", floor: tiles(p.floorA, p.floorB, [9, 9], "#a8a49c"), ceiling: "#f0eee8",
    sides: ["left", "right"], windows: [-6, 2].map((z) => ({ wall: "left" as const, at: z, w: 5, y0: 4.5, y1: 9 })), sky: SKY_DAY });
  box(scene, [36, 1.2, 0.2], [0, 2.4, -D / 2 + 0.05], matte(p.band));
  ceilingLights(scene, 12, [-10, 0, 10], [-8, 0, 8]);
  // serving counter with food trays along the back wall and a menu board above it
  box(scene, [20, 3, 2.4], [2, 0, -D / 2 + 1.6], shiny("#b8bcc4", 0.7));
  const r = rng(4), food = ["#e0b040", "#c84a3a", "#6aa848", "#f2e8c8", "#a86a3a"];
  for (let i = 0; i < 8; i++) box(scene, [1.8, 0.4, 1.2], [-6.5 + i * 2.3, 3, -D / 2 + 1.6], matte(food[Math.floor(r() * food.length)], 0.6));
  const glass = new THREE.MeshStandardMaterial({ color: "#d8eef8", transparent: true, opacity: 0.35, roughness: 0.1 });
  box(scene, [20, 1.6, 0.1], [2, 3.8, -D / 2 + 2.6], glass);
  onWall(scene, picture("#2a2a30", ["#f4e8c8"], 5, "lines"), 2, 9, 12, 3.2, -D / 2, "#6a5a4a");
  // vending machine on the right
  const vm = at(scene, 16, -8, -90);
  box(vm, [3, 7.5, 2.4], [0, 0, 0], shiny("#c83a3a", 0.3));
  box(vm, [2, 5, 0.1], [-0.3, 1.8, 1.2], lit("#cfe4f0", 0.8));
  // long tables with benches either side
  const top = matte(p.table, 0.4), legs = matte("#6a6a70", 0.5), seat = matte(p.bench, 0.5);
  for (const x of [-9, 8]) for (const z of [-3, 4.5]) {
    const g = at(scene, x, z, 0);
    table(g, 10, 3, 2.7, top, legs);
    bench(at(g, 0, -2.6, 0), 10, seat, false, legs);
    bench(at(g, 0, 2.6, 180), 10, seat, false, legs);
  }
};

// ---------- bedroom ----------
export const BEDROOM = { wall: "#a8c8e8", wallDark: "#8cb0d4", floor: "#c8965a", blanket: "#e05a6a", desk: "#f2efe8", rug: "#f2d0a0", screen: "#6ab0f0" };
export const buildBedroom = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(BEDROOM, q), D = 20;
  room(scene, { width: 26, depth: D, height: 10.5, wall: p.wall, wallDark: p.wallDark, trim: "#f4f2ee", floor: planks(p.floor, [6, 10], 2), ceiling: "#f2f0ec",
    sides: ["left", "right"], windows: [{ wall: "back", at: -2, w: 5, y0: 4.5, y1: 8.8 }], sky: SKY_DAY });
  bed(at(scene, -8, -5.5, 0), p.blanket, "#f4f2ee");
  const ns = at(scene, -3.8, -9.2, 0);
  box(ns, [1.8, 2.2, 1.6], [0, 0, 0], matte("#f4f2ee", 0.6));
  cyl(ns, 0.3, 1.2, [0, 2.2, 0], matte("#e0b040", 0.4), 10); cyl(ns, 0.7, 0.8, [0, 3.4, 0], lit("#fff0c8", 0.95), 12, 0.45);
  const d = at(scene, 6.5, -8.8, 0);
  table(d, 6, 2.4, 2.8, matte(p.desk, 0.4));
  box(d, [3, 2, 0.2], [0, 2.9, -0.6], matte("#1c1c22", 0.4)); box(d, [2.7, 1.7, 0.05], [0, 3.05, -0.48], lit(p.screen, 0.8));
  box(d, [0.3, 0.4, 0.3], [0, 2.8, -0.7], matte("#1c1c22")); box(d, [2.4, 0.1, 0.8], [0, 2.8, 0.4], matte("#2a2a30"));
  chair(at(scene, 6.5, -6.3, 180), shiny("#2a2a30", 0.2));
  onWall(scene, picture("#2a2a40", ["#f2c230", "#e05a4a", "#6ab0f0"], 21), 6.5, 7.6, 3.4, 4.4, -D / 2, "#f4f2ee");
  box(scene, [8, 0.06, 5.5], [0, 0, 1], noisy("#d8b080", p.rug, [2, 2], 6, 1, 30));
  const w = at(scene, 12, 1, -90);
  box(w, [6, 8.5, 2.4], [0, 0, 0], matte("#f4f2ee", 0.6)); box(w, [0.06, 8, 0.05], [0, 0.2, 1.21], matte("#a8a49c"));
  for (const x of [-0.4, 0.4]) box(w, [0.15, 0.8, 0.15], [x, 4, 1.25], matte("#c8c8cc", 0.3));
  plant(at(scene, -12, 3, 0));
};

// ---------- living room ----------
export const LIVING = { wall: "#e8dcc4", wallDark: "#d4c4a8", floor: "#a87a52", sofa: "#5a7aa8", rug: "#c86a4a", screen: "#3a5a8a" };
export const buildLivingRoom = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(LIVING, q), D = 22;
  room(scene, { width: 30, depth: D, height: 11, wall: p.wall, wallDark: p.wallDark, trim: "#f4f2ee", floor: planks(p.floor, [7, 11], 5), ceiling: "#f2f0ec",
    sides: ["left", "right"], windows: [{ wall: "back", at: -6, w: 6, y0: 4, y1: 9 }], sky: SKY_DAY });
  sofa(at(scene, -9.5, -2, 90), p.sofa, 8);
  table(at(scene, -4, -2, 90), 4.5, 2.4, 1.4, matte("#6a4a30", 0.5));
  box(scene, [10, 0.06, 8], [-4.5, 0, -2], noisy("#9a4a3a", p.rug, [3, 3], 8, 1, 30));
  const tv = at(scene, 13.2, -2, -90);
  box(tv, [6, 2, 2], [0, 0, 0], matte("#3a2a20", 0.6));
  box(tv, [6.4, 3.8, 0.3], [0, 3.6, -0.4], matte("#101014", 0.3)); box(tv, [6.1, 3.5, 0.05], [0, 3.75, -0.23], lit(p.screen, 0.75));
  shelf(at(scene, 5, -D / 2 + 0.8, 0), 6, 8, "#7a5a3c", BOOKS, 11, 4);
  onWall(scene, picture("#f4efe4", ["#3a6a9a", "#d8a040"], 23), 11, 6.5, 3, 2.4, -D / 2, "#3a2a20");
  plant(at(scene, -13, -9, 0), 1.2); plant(at(scene, 10, -9, 0));
  const lamp = at(scene, -13, 3, 0);
  cyl(lamp, 0.15, 6, [0, 0, 0], matte("#2a2a30", 0.4), 8); cyl(lamp, 1.1, 1.3, [0, 6, 0], lit("#fff2d0", 0.95), 14, 0.7);
};

// ---------- gym ----------
export const GYM = { wall: "#d8dce4", wallDark: "#bcc2cc", floor: "#d8a862", lines: "#f4f2ee", bleachers: "#3a6ab8", banner: ["#c83a3a", "#f2c230", "#3a6ab8"] };
export const buildGym = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(GYM, q), D = 40, W = 56;
  room(scene, { width: W, depth: D, height: 20, wall: p.wall, wallDark: p.wallDark, trim: "#5a5a60", floor: planks(p.floor, [W / 6, 24], 9, 12), ceiling: "#c8ccd4",
    sides: ["left", "right"], windows: [-12, 0, 12].map((x) => ({ wall: "back" as const, at: x, w: 7, y0: 14, y1: 18 })), sky: SKY_DAY });
  const line = matte(p.lines, 0.4);
  box(scene, [W - 6, 0.03, 0.3], [0, 0.01, 2], line);
  const circ = new THREE.Mesh(new THREE.TorusGeometry(5, 0.15, 4, 48), line); circ.rotation.x = Math.PI / 2; circ.position.set(0, 0.03, 2); scene.add(circ);
  const key = new THREE.Mesh(new THREE.TorusGeometry(5, 0.15, 4, 48, Math.PI), line); key.rotation.x = Math.PI / 2; key.position.set(0, 0.03, -D / 2 + 8); scene.add(key);
  ceilingLights(scene, 20, [-16, 0, 16], [-10, 2, 14], [4, 4]);
  // hoop on the back wall
  box(scene, [0.6, 9, 0.6], [0, 0, -D / 2 + 0.6], matte("#2a2a30", 0.5));
  box(scene, [7, 4.4, 0.3], [0, 10, -D / 2 + 1.4], matte("#f4f2ee", 0.3));
  box(scene, [2.6, 1.8, 0.32], [0, 10.4, -D / 2 + 1.42], matte("#c83a3a", 0.4));
  box(scene, [2.2, 1.4, 0.34], [0, 10.6, -D / 2 + 1.43], matte("#f4f2ee", 0.3));
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1, 0.08, 6, 20), shiny("#e0602a", 0.4)); rim.rotation.x = Math.PI / 2; rim.position.set(0, 10.4, -D / 2 + 2.6); scene.add(rim);
  const net = new THREE.Mesh(new THREE.CylinderGeometry(1, 0.6, 1.4, 12, 1, true), new THREE.MeshStandardMaterial({ color: "#f4f2ee", wireframe: true })); net.position.set(0, 9.7, -D / 2 + 2.6); scene.add(net);
  // bleachers along the right wall
  for (let i = 0; i < 5; i++) box(scene, [2.2, 1.3 + i * 1.3, 30], [W / 2 - 1.1 - (4 - i) * 2.2, 0, 0], i % 2 ? matte(p.bleachers, 0.5) : matte("#c8ccd4", 0.5));
  p.banner.forEach((c, i) => {
    const b = new THREE.Mesh(new THREE.PlaneGeometry(3, 5), matte(c, 0.8)); b.position.set(-W / 2 + 0.3, 13, -12 + i * 6); b.rotation.y = Math.PI / 2; scene.add(b);
  });
  ball(scene, 0.6, [-14, 0.6, -6], shiny("#e0702a", 0.1), 2);
};

// ---------- hospital room ----------
export const HOSPITAL = { wall: "#d4ece6", wallDark: "#b8d4cc", floorA: "#e4eae8", floorB: "#cdd8d4", blanket: "#8ab4d8", curtain: "#a8d0c8" };
export const buildHospitalRoom = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(HOSPITAL, q), D = 20;
  room(scene, { width: 28, depth: D, height: 10.5, wall: p.wall, wallDark: p.wallDark, trim: "#a8b8b4", floor: tiles(p.floorA, p.floorB, [8, 8], "#b4bcb8", 4, 0.3), ceiling: "#f2f4f2",
    sides: ["left", "right"], windows: [{ wall: "left", at: -2, w: 6, y0: 4, y1: 8.5 }], sky: SKY_DAY });
  ceilingLights(scene, 10.5, [-4, 6], [-3]);
  const b = at(scene, -2, -4.5, 0);
  bed(b, p.blanket, "#c8ccd0", 5, 8.5);
  for (const sx of [-1, 1]) box(b, [0.15, 0.9, 4], [sx * 2.7, 2.2, 0.5], shiny("#c8ccd0", 0.7));
  const mon = at(scene, 3.4, -8.5, -20);
  cyl(mon, 0.12, 5, [0, 0, 0], shiny("#9aa0a8"), 8); box(mon, [2.6, 2, 0.6], [0, 5, 0], matte("#e8eae8", 0.4));
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.5), picture("#0c1a14", ["#4cff8a"], 31, "lines")); scr.position.set(0, 6, 0.31); mon.add(scr);
  const iv = at(scene, -6.4, -7, 0);
  cyl(iv, 0.08, 7, [0, 0, 0], shiny("#c8ccd0"), 8); box(iv, [0.8, 1.2, 0.4], [0.4, 5.6, 0], new THREE.MeshStandardMaterial({ color: "#e8f4ff", transparent: true, opacity: 0.7 }));
  const cm = matte(p.curtain, 0.9);
  for (let i = 0; i < 9; i++) box(scene, [0.5, 8.5, 0.5], [9 + (i % 2) * 0.35, 0.4, -9 + i * 0.9], cm);
  box(scene, [0.15, 0.15, 10], [9.2, 9, -5], shiny("#c8ccd0"));
  chair(at(scene, 5, 0, -60), matte("#6a8aa8", 0.6));
  plant(at(scene, -12, -8, 0));
};

// ---------- shop / supermarket ----------
export const SHOP = { wall: "#f4f2ee", wallDark: "#dedad2", floorA: "#f2f2f0", floorB: "#d8dcdc", shelf: "#d8dce0", counter: "#c84a3a", products: ["#e05a4a", "#f2c230", "#3a8ae0", "#4ab06a", "#f4f2ee", "#e08a3a", "#a85ac8"] };
export const buildShop = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(SHOP, q), D = 30;
  room(scene, { width: 40, depth: D, height: 12, wall: p.wall, wallDark: p.wallDark, trim: "#8a8a90", floor: tiles(p.floorA, p.floorB, [10, 14], "#b4b8b8", 4, 0.2), ceiling: "#f4f4f2",
    sides: ["left", "right"], windows: [], sky: SKY_DAY });
  ceilingLights(scene, 12, [-10, 0, 10], [-10, -2, 6], [5, 1]);
  // fridges along the back wall: lit glass doors over coloured bottles
  for (let i = 0; i < 6; i++) {
    const f = at(scene, -12.5 + i * 5, -D / 2 + 1.4, 0);
    const body = shiny("#e8eaec", 0.3);
    box(f, [4.8, 1, 2.6], [0, 0, 0], body); box(f, [4.8, 0.8, 2.6], [0, 7.2, 0], body);
    for (const x of [-2.3, 2.3]) box(f, [0.2, 8, 2.6], [x, 0, 0], body);
    box(f, [4.4, 6.2, 0.1], [0, 1, -1.2], lit("#eaf4f8", 0.9)); // lit back of the cabinet
    shelf(at(f, 0, -0.3, 0, 1), 4.2, 6.2, "#d8dcdc", p.products, 40 + i, 4, 1.4);
    box(f, [4.4, 6.2, 0.06], [0, 1, 1.25], new THREE.MeshStandardMaterial({ color: "#dff0f8", transparent: true, opacity: 0.25, roughness: 0.05 }));
  }
  // two aisles of shelves either side of the centre, facing each other across it
  for (const [x, yaw] of [[-9, 90], [9, -90]] as const) for (const z of [-6, 3]) shelf(at(scene, x, z, yaw), 8, 6.5, p.shelf, p.products, Math.abs(x * 7 + z), 4, 1.6);
  const c = at(scene, 13.5, 9, -90);
  box(c, [7, 3, 2.6], [0, 0, 0], matte(p.counter, 0.5)); box(c, [7.2, 0.25, 2.8], [0, 3, 0], matte("#2a2a30", 0.4));
  box(c, [1.6, 1, 1.2], [1.5, 3.25, 0], matte("#3a3a40", 0.4)); box(c, [1.2, 0.8, 0.05], [1.5, 4.4, -0.2], lit("#4ae08a", 0.7));
  onWall(scene, picture(p.counter, ["#f4f2ee"], 41, "lines"), 0, 10.3, 12, 1.8, -D / 2);
};

// ---------- mansion hall ----------
export const MANSION = { wall: "#f2e8d4", wallDark: "#e0d2b8", gold: "#d8b04a", carpet: "#a8202a", marbleA: "#f4f2ee", marbleB: "#2a2a30" };
export const buildMansionHall = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = P(MANSION, q), D = 34, W = 48, H = 20;
  room(scene, { width: W, depth: D, height: H, wall: p.wall, wallDark: p.wallDark, trim: p.gold, floor: tiles(p.marbleA, p.marbleB, [12, 16], "#8a8070", 4, 0.12), ceiling: "#f4efe4",
    sides: ["left", "right"], windows: [-16, 16].map((x) => ({ wall: "back" as const, at: x, w: 5, y0: 6, y1: 15 })), sky: SKY_DAY });
  const gold = shiny(p.gold, 0.8), stone = matte("#f6f0e4", 0.4), carpet = matte(p.carpet, 0.9);
  // grand staircase rising toward the back wall, carpet down its middle and on to the camera
  for (let i = 0; i < 10; i++) {
    box(scene, [16, 0.8 * (i + 1), 1.4], [0, 0, -4 - i * 1.4], stone);
    box(scene, [6, 0.8 * (i + 1) + 0.04, 1.42], [0, 0, -4 - i * 1.4], carpet);
  }
  box(scene, [6, 0.04, 30], [0, 0, 11], carpet);
  for (const sx of [-1, 1]) {
    for (let i = 0; i < 10; i++) cyl(scene, 0.15, 1.6, [sx * 8.2, 0.8 * (i + 1), -4 - i * 1.4], gold, 8);
    const rail = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.3, 14.6), gold); rail.position.set(sx * 8.2, 1.6 + 4.6, -10.3); rail.rotation.x = Math.atan2(0.8, 1.4); scene.add(rail);
    for (const z of [-2, 8]) { cyl(scene, 1.1, H, [sx * 14, 0, z], stone, 20); cyl(scene, 1.5, 0.8, [sx * 14, 0, z], gold, 20); cyl(scene, 1.5, 0.8, [sx * 14, H - 0.8, z], gold, 20); }
  }
  onWall(scene, picture("#3a2a20", ["#a86a3a", "#d8b04a", "#4a6a5a"], 51), -9, 12, 4, 5, -D / 2, p.gold);
  onWall(scene, picture("#2a3a4a", ["#c8a46a", "#e8d8b8", "#5a3a2a"], 53), 9, 12, 4, 5, -D / 2, p.gold);
  // chandelier
  const ch = at(scene, 0, 4, 0, H - 6);
  cyl(ch, 0.1, 6, [0, 0, 0], gold, 6);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(2.4, 0.15, 8, 24), gold); ring.rotation.x = Math.PI / 2; ch.add(ring);
  for (let i = 0; i < 10; i++) ball(ch, 0.35, [Math.cos(i * 0.628) * 2.4, 0.45, Math.sin(i * 0.628) * 2.4], lit("#fff2c8", 1.3), 1);
  for (const sx of [-1, 1]) plant(at(scene, sx * 5, -2.4, 0), 1.3);
};
