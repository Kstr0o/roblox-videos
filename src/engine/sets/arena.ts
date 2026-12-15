// The academy arena (14/12): a sand floor with a painted duel circle, a low wall with gold trim, stepped stands at the
// back and at the front (fill them with crowds that use `slope`), side walls with banners, a tower behind the stands,
// floodlights and a starry sky. Fighters stand near the origin; the ranking bell (vfx `bell`) goes at about z = -18.
import * as THREE from "three";
import { rng } from "../core/rng";
import { box, cyl, ground, matte, noisy, shiny } from "./kit";

export const ARENA_DEFAULTS = {
  sand: "#b7a58c", sandDark: "#9a8a74", stone: "#4a465a", stoneDark: "#34313f", trim: "#e8b84a", banner: "#5a3aa8", emblem: "#ffd870",
  seats: "#2a2734", circle: "#2c2740", stars: true, tower: true, lights: true, frontStands: true, rows: 7,
};
export type ArenaParams = typeof ARENA_DEFAULTS;

const duelCircle = (p: ArenaParams) => {
  const S = 1024, c = document.createElement("canvas"); c.width = c.height = S;
  const g = c.getContext("2d")!, R = S / 2;
  g.translate(R, R);
  g.fillStyle = p.circle; g.beginPath(); g.arc(0, 0, R * 0.98, 0, Math.PI * 2); g.fill();
  g.strokeStyle = p.trim; g.lineWidth = 16; g.beginPath(); g.arc(0, 0, R * 0.94, 0, Math.PI * 2); g.stroke();
  g.lineWidth = 6; g.beginPath(); g.arc(0, 0, R * 0.8, 0, Math.PI * 2); g.stroke(); g.beginPath(); g.arc(0, 0, R * 0.42, 0, Math.PI * 2); g.stroke();
  for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; g.fillStyle = p.trim; g.beginPath(); g.arc(Math.cos(a) * R * 0.87, Math.sin(a) * R * 0.87, R * 0.035, 0, Math.PI * 2); g.fill(); }
  g.fillStyle = p.trim; g.beginPath();
  for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + (k * Math.PI) / 5, rr = (k % 2 ? 0.15 : 0.36) * R; g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
  g.closePath(); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: 0.7 });
};
const bannerMat = (p: ArenaParams) => {
  const c = document.createElement("canvas"); c.width = 128; c.height = 320;
  const g = c.getContext("2d")!;
  g.fillStyle = p.banner; g.beginPath(); g.moveTo(0, 0); g.lineTo(128, 0); g.lineTo(128, 320); g.lineTo(64, 272); g.lineTo(0, 320); g.closePath(); g.fill();
  g.strokeStyle = p.emblem; g.lineWidth = 6; g.strokeRect(8, 8, 112, 250);
  g.lineWidth = 9; g.beginPath(); g.arc(64, 110, 34, 0, Math.PI * 2); g.stroke();
  g.fillStyle = p.emblem; g.beginPath(); for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + (k * Math.PI) / 5, rr = k % 2 ? 10 : 24; g.lineTo(64 + Math.cos(a) * rr, 110 + Math.sin(a) * rr); } g.closePath(); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return new THREE.MeshStandardMaterial({ map: t, transparent: true, alphaTest: 0.5, roughness: 0.9, side: THREE.DoubleSide });
};

export const buildArena = (scene: THREE.Scene, q: Record<string, unknown>, seed: number) => {
  const p = { ...ARENA_DEFAULTS, ...(q as Partial<ArenaParams>) };
  const stone = noisy(p.stoneDark, p.stone, [6, 2], seed + 1, 0.85), seat = matte(p.seats), gold = shiny(p.trim, 0.7);
  ground(scene, 400, 400, noisy(p.sandDark, p.sand, [40, 40], seed + 2, 0.95, 14));
  const circ = new THREE.Mesh(new THREE.CircleGeometry(11, 64), duelCircle(p));
  circ.rotation.x = -Math.PI / 2; circ.position.y = 0.04; circ.receiveShadow = true; scene.add(circ);
  const HALF = 46, WALL = 5, rows = p.rows;
  const stand = (dir: 1 | -1) => {   // dir -1 = the back stand (toward -Z), +1 = the front stand behind the usual camera
    const z0 = dir * 34;
    box(scene, [HALF * 2, WALL, 2], [0, 0, z0 + dir * 1], stone);
    box(scene, [HALF * 2, 0.4, 2.3], [0, WALL, z0 + dir * 1], gold);
    for (let i = 0; i < rows; i++) box(scene, [HALF * 2, WALL + i * 2, 3], [0, 0, z0 + dir * (3.5 + i * 3)], i % 2 ? seat : stone);
    box(scene, [HALF * 2, WALL + rows * 2 + 5, 2], [0, 0, z0 + dir * (3 + rows * 3)], stone);            // rear wall of the stand
    box(scene, [HALF * 2, 0.5, 2.4], [0, WALL + rows * 2 + 5, z0 + dir * (3 + rows * 3)], gold);
  };
  stand(-1); if (p.frontStands) stand(1);
  const bm = bannerMat(p);
  for (const sx of [-1, 1]) {
    box(scene, [3, 22, 140], [sx * (HALF + 1.5), 0, 0], stone);
    box(scene, [3.4, 0.6, 140], [sx * (HALF + 1.5), 22, 0], gold);
    for (let z = -28; z <= 28; z += 14) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 11.5), bm); m.position.set(sx * (HALF - 0.1), 14, z); m.rotation.y = -sx * Math.PI / 2; scene.add(m);
      box(scene, [1.2, 22, 2.4], [sx * (HALF - 0.6), 0, z + 7], stone);                                   // buttresses
    }
  }
  for (const x of [-30, -15, 15, 30]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 4.2), bm); m.position.set(x, 2.7, -32.95); scene.add(m); }
  if (p.tower) {   // the headmaster's tower behind the back stand
    const tz = -34 - rows * 3 - 16;
    cyl(scene, 9, 58, [0, 0, tz], stone, 14);
    cyl(scene, 10, 2, [0, 58, tz], gold, 14);
    const roof = new THREE.Mesh(new THREE.ConeGeometry(11, 16, 14), matte("#2b2440")); roof.position.set(0, 68, tz); scene.add(roof);
    const win = new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffd98a").multiplyScalar(1.8) });
    for (const [y, w] of [[50, 3.2], [40, 2.2], [30, 2.2]] as const) for (const x of [-3.5, 3.5]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w * 1.5), win); m.position.set(x, y, tz + 9.05); scene.add(m); }
  }
  if (p.lights) for (const sx of [-1, 1]) for (const dir of [-1, 1]) {
    const x = sx * 38, z = dir * (34 + rows * 3 + 6);
    cyl(scene, 0.5, 40, [x, 0, z], matte("#22222a"), 8);
    const lamp = new THREE.Mesh(new THREE.BoxGeometry(7, 4, 0.6), new THREE.MeshBasicMaterial({ color: new THREE.Color("#fff4d6").multiplyScalar(2.6) }));
    lamp.position.set(x, 41, z); lamp.lookAt(0, 0, 0); scene.add(lamp);
  }
  if (p.stars) {
    const r = rng(seed + 9), n = 500, pos = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const a = r() * Math.PI * 2, e = 0.12 + r() * 1.3, R = 3000; pos.set([Math.cos(a) * Math.cos(e) * R, Math.sin(e) * R, Math.sin(a) * Math.cos(e) * R], i * 3); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    scene.add(new THREE.Points(geo, new THREE.PointsMaterial({ color: new THREE.Color("#ffffff").multiplyScalar(1.6), size: 2.2, sizeAttenuation: false, fog: false })));
  }
};
