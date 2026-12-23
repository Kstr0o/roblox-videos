// An attic bedroom on a winter night (23/12): sloping boards, beams, a big window over the snowed roofs, and a bed high enough
// for something to hide under it. The bed stands along the back with its long side to the camera: the gap under it is
// x -1.6..6.6, y 0..1.9, z -7.4..-2.4 (BED_GAP). The window is at x -6.2, y 3.4..9.2. Actors stand around the origin.
import * as THREE from "three";
import { rng } from "../core/rng";
import { at, ball, box, cyl, ground, lit, matte, noisy, picture, surface } from "./kit";
import { cottage, snowM, winterSky } from "./winter";

type V3 = [number, number, number];
type Any = Record<string, any>;
const mesh = (g: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, p: V3, r: V3 = [0, 0, 0]) => { const o = new THREE.Mesh(geo, m); o.position.set(...p); o.rotation.set(...r); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
/** patchwork quilt: squares of different cloth with stitched seams */
const quilt = (seed: number) => {
  const S = 512, c = document.createElement("canvas"); c.width = c.height = S; const g = c.getContext("2d")!, r = rng(seed), cols = ["#c8443a", "#e8b04a", "#3a6a8a", "#e8dcc0", "#5a8a6a", "#8a4a6a"], n = 6, q = S / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    g.fillStyle = cols[(i * 2 + j * 3 + Math.floor(r() * 2)) % 6]; g.fillRect(i * q, j * q, q, q); g.fillStyle = "rgba(255,255,255,0.28)";
    const k = Math.floor(r() * 4); for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) { if (k === 0) { g.beginPath(); g.arc(i * q + 11 + a * 21, j * q + 11 + b * 21, 4, 0, 7); g.fill(); } if (k === 1 && b === 0) g.fillRect(i * q + 6 + a * 21, j * q, 5, q); if (k === 2 && a === 0) g.fillRect(i * q, j * q + 6 + b * 21, q, 5); }
    g.strokeStyle = "rgba(40,20,20,0.5)"; g.lineWidth = 3; g.setLineDash([7, 5]); g.strokeRect(i * q + 3, j * q + 3, q - 6, q - 6);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; const m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.95 }); m.userData.kind = "cloth"; return m;
};
const cloth = (c: string) => { const m = matte(c, 0.95); m.userData.kind = "cloth"; return m; };
/** a soft puffy slab (mattress, pillow, blanket): bulging faces and round edges */
const puffy = (w: number, h: number, d: number, bulge = 0.18) => { const g = new THREE.BoxGeometry(w, h, d, 14, 5, 12), p = g.getAttribute("position"); for (let i = 0; i < p.count; i++) { const u = (p.getX(i) / w) * 2, v = (p.getY(i) / h) * 2, q = (p.getZ(i) / d) * 2, k = (1 - Math.pow(Math.abs(u), 5)) * (1 - Math.pow(Math.abs(q), 5)), e = 1 - 0.1 * Math.pow(Math.abs(v), 3); p.setXYZ(i, p.getX(i) * e, p.getY(i) * (0.72 + 0.28 * k) + v * bulge * k + Math.sin(u * 5 + q * 3) * 0.03, p.getZ(i) * e); } g.computeVertexNormals(); return g; };

export const buildWinterRoom = (scene: THREE.Scene, p: Any) => {
  const W = 24, B = -8, H = 6.4, TOP = 13.2, g = at(scene, 0, 0); g.userData.merge = true; const r = rng(12);
  const floorM = surface("plank", p.floor ?? "#8a5a38", { zoom: 0.85 }), wallM = surface("plank", p.wall ?? "#35506e", { turn: true, zoom: 0.9 }), ceil = surface("plank", p.ceiling ?? "#5c4636", { zoom: 0.8 }), beam = surface("plank", "#4a3020", { zoom: 1.5 }), beamV = surface("plank", "#4a3020", { zoom: 1.5, turn: true }), trim = matte("#e9dfca", 0.7), brass = surface("metal", "#d8a850"), dark = matte("#241a18", 0.8);
  ground(g, W, 34, floorM, 0, B + 17);
  // back wall around the window hole, side walls, sloping ceiling, beams
  const wx = -6.2, ww = 5.4, y0 = 3.4, y1 = 9.2;
  box(g, [wx - ww / 2 + W / 2, TOP, 0.5], [(wx - ww / 2 - W / 2) / 2, 0, B - 0.25], wallM); box(g, [W / 2 - wx - ww / 2, TOP, 0.5], [(wx + ww / 2 + W / 2) / 2, 0, B - 0.25], wallM); box(g, [ww, y0, 0.5], [wx, 0, B - 0.25], wallM); box(g, [ww, TOP - y1, 0.5], [wx, y1, B - 0.25], wallM);
  for (const s of [-1, 1]) {
    box(g, [0.5, H, 32], [s * (W / 2 + 0.25), 0, B + 16], wallM); box(g, [0.25, 0.7, 32], [s * (W / 2 - 0.1), 0, B + 16], trim);
    const run = W / 2 - 3.2, rise = TOP - H, len = Math.hypot(run, rise), a = Math.atan2(rise, run), S = new THREE.Group(); S.position.set(s * (W / 2 - run / 2), H + rise / 2, B + 16); S.rotation.z = -s * a; g.add(S); box(S, [len, 0.3, 32], [0, 0, 0], ceil);
    for (let i = 0; i < 6; i++) { const b = new THREE.Group(); b.position.set(s * (W / 2 - run / 2), H + rise / 2 - 0.25, B + 0.5 + i * 5.2); b.rotation.z = -s * a; g.add(b); box(b, [len + 0.4, 0.55, 0.6], [0, -0.45, 0], beam); }
    box(g, [0.6, 0.6, 32], [s * (W / 2 - 0.3), H - 0.35, B + 16], beam);
  }
  box(g, [6.8, 0.3, 32], [0, TOP - 0.15, B + 16], ceil); box(g, [W, 0.75, 0.3], [0, 0, B + 0.1], trim);
  for (let i = 0; i < 6; i++) box(g, [15, 0.6, 0.6], [0, TOP - 3.1, B + 0.5 + i * 5.2], beam);
  for (const x of [-11.6, -2.6, 11.6]) box(g, [0.55, 11, 0.4], [x, 0, B + 0.15], beamV);
  // window: deep frame, cross bars, snow in the corners, sill with things on it, curtains, fairy lights
  for (const [w, h, x, y] of [[ww + 1, 0.4, wx, y1], [ww + 1.6, 0.35, wx, y0 - 0.35], [0.4, y1 - y0, wx - ww / 2 - 0.1, y0], [0.4, y1 - y0, wx + ww / 2 + 0.1, y0], [0.2, y1 - y0, wx, y0], [ww, 0.2, wx, 6.6]] as const) box(g, [w, h, w > 1.2 && h < 0.38 && y < 4 ? 1.5 : 0.45], [x, y, B + (y < 4 && w > 6 ? 0.55 : 0.05)], trim);
  const sn = snowM(); for (const [x, y] of [[wx - 1.35, y0], [wx + 1.35, y0], [wx - 1.35, 6.8], [wx + 1.35, 6.8]]) { const d = mesh(g, new THREE.SphereGeometry(1.3, 20, 10), sn, [x, y, B - 0.3]); d.scale.set(0.95, 0.42, 0.14); }
  const cur = cloth("#a83a34"), wave = (s: number) => { const q = new THREE.PlaneGeometry(1.9, 7.2, 26, 4), a = q.getAttribute("position"); for (let i = 0; i < a.count; i++) { const y = a.getY(i) / 7.2 + 0.5, x = a.getX(i) * (y > 0.45 ? 0.75 + 0.25 * y : 0.86); a.setXYZ(i, x + s * (y < 0.5 ? 0.12 : 0), a.getY(i), Math.sin(a.getX(i) * 9) * 0.16); } q.computeVertexNormals(); return q; }; cur.side = THREE.DoubleSide;
  for (const s of [-1, 1]) mesh(g, wave(s), cur, [wx + s * (ww / 2 + 0.55), 6.0, B + 0.75]); const rod = cyl(g, 0.09, ww + 3.4, [0, 0, 0], brass, 8); rod.rotation.z = Math.PI / 2; rod.position.set(wx, 9.75, B + 0.8);
  for (let i = 0; i <= 22; i++) ball(g, 0.13, [-11.4 + i * 1.04, 10.2 - Math.abs(Math.sin(i * Math.PI / 5.5)) * 0.8, B + 0.5], lit(["#ffc84a", "#ff7a4a", "#ffe6a0", "#7ac8ff"][i % 4], 1.4), 0);
  cyl(g, 0.34, 0.6, [wx - 1.6, y0, B + 0.75], matte("#b8603e", 0.9), 12, 0.42); for (let i = 0; i < 9; i++) { const l = mesh(g, new THREE.ConeGeometry(0.1, 0.95, 5), matte("#4a8a52", 0.9), [wx - 1.6 + Math.sin(i * 2.4) * 0.2, y0 + 0.95, B + 0.75 + Math.cos(i * 2.4) * 0.2], [Math.cos(i * 2.4) * 0.6, 0, -Math.sin(i * 2.4) * 0.6]); l.castShadow = false; }
  // the bed: turned legs, slats, mattress, quilt falling over the side, two pillows
  const X = 2.5, Z = -4.9, L = 8.6, D = 5, wood = surface("plank", "#a8683c", { zoom: 1.4 }), woodV = surface("plank", "#a8683c", { zoom: 1.4, turn: true });
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const x = X + sx * (L / 2 - 0.1), z = Z + sz * (D / 2 - 0.2), h = sx > 0 ? 5.6 : 4; box(g, [0.55, h, 0.55], [x, 0, z], woodV); ball(g, 0.38, [x, h + 0.25, z], wood, 2); }
  for (const sz of [-1, 1]) box(g, [L - 0.4, 0.7, 0.3], [X, 1.75, Z + sz * (D / 2 - 0.2)], wood); for (let i = 0; i < 9; i++) box(g, [0.55, 0.16, D - 0.5], [X - 3.7 + i * 0.92, 1.95, Z], wood);
  box(g, [0.3, 2.6, D - 0.6], [X + L / 2 - 0.1, 2.6, Z], woodV); box(g, [0.3, 1.2, D - 0.6], [X - L / 2 + 0.1, 2.5, Z], woodV);
  mesh(g, puffy(L - 0.7, 0.95, D - 0.5, 0.1), cloth("#efe8da"), [X, 2.65, Z]); const q = quilt(3); q.map!.repeat.set(1.3, 1); mesh(g, puffy(L * 0.64, 0.6, D + 0.05, 0.16), q, [X - 0.95, 3.2, Z]);
  const side = mesh(g, new THREE.BoxGeometry(L * 0.64, 1.0, 0.16), q, [X - 0.95, 2.72, Z + D / 2 + 0.06]); side.userData.sharp = false; for (const z of [-1.1, 1.1]) mesh(g, puffy(1.5, 0.75, 2.0, 0.22), cloth(z < 0 ? "#f4efe4" : "#dfe8f4"), [X + 3.0, 3.45, Z + z], [0, 0.1 * z, 0.28]);
  // under the bed, against the wall: boxes, a lost sock, a ball
  box(g, [2.1, 1.2, 1.6], [X + 2.6, 0, Z - 1.5], matte("#b08a5a", 0.9)); box(g, [2.2, 0.2, 1.7], [X + 2.6, 1.15, Z - 1.5], matte("#9a7448", 0.9)); box(g, [1.6, 0.8, 1.3], [X - 2.9, 0, Z - 1.6], matte("#7a8a9a", 0.9)); ball(g, 0.42, [X + 1.0, 0.42, Z - 1.7], matte("#d84a3a", 0.5), 3);
  const sock = cloth("#e8d24a"); mesh(g, puffy(0.42, 0.26, 1.1, 0.05), sock, [X - 1.7, 0.14, Z + 1.3], [0, 0.7, 0]); mesh(g, puffy(0.42, 0.26, 0.6, 0.05), sock, [X - 1.25, 0.14, Z + 1.75], [0, 2.0, 0]);
  // night table with a lamp, a book and an alarm clock
  const nt = at(g, 8.8, -6.3); box(nt, [2.4, 2.9, 2.2], [0, 0, 0], wood); for (const y of [0.4, 1.6]) { box(nt, [1.9, 0.95, 0.12], [0, y, 1.1], surface("plank", "#c08050", { zoom: 1.6 })); ball(nt, 0.13, [0, y + 0.48, 1.25], brass, 2); }
  box(nt, [2.7, 0.2, 2.5], [0, 2.9, 0], wood); cyl(nt, 0.42, 0.18, [0.45, 3.1, -0.2], brass, 16); cyl(nt, 0.1, 1.1, [0.45, 3.2, -0.2], brass, 8); const lampOn = p.lamp !== false; cyl(nt, 0.95, 1.2, [0.45, 4.2, -0.2], lampOn ? lit("#ffc070", 1.15) : cloth("#c8a878"), 20, 0.6); box(nt, [0.9, 0.2, 1.2], [-0.6, 3.1, 0.3], matte("#3a6a9a", 0.8), 0.3); box(nt, [0.86, 0.17, 1.1], [-0.58, 3.3, 0.28], matte("#c84a3a", 0.8), -0.1);
  if (lampOn) { const l = new THREE.PointLight("#ffb060", p.lampLight ?? 34, 26, 1.7); l.position.set(9.2, 5.4, -4.6); scene.add(l); }
  // shelves with books and toys on the right, desk under the slope on the left
  const sh = at(g, 11.0, 0.8, -90), books = ["#b84a3a", "#3a6ab8", "#e0b040", "#4a9a5a", "#7a4a9a", "#e8e2d4", "#2a2a34"].map((c) => matte(c, 0.75)); box(sh, [6.4, 5.8, 0.2], [0, 0, -0.7], wood); for (const x of [-3.1, 3.1]) box(sh, [0.25, 5.8, 1.5], [x, 0, 0], woodV);
  for (let i = 0; i < 4; i++) { const y = i * 1.85; box(sh, [6.4, 0.2, 1.5], [0, y, 0], wood); if (i === 3) break; let x = -2.8; while (x < 2.6) { const w = 0.2 + r() * 0.3, h = 0.95 + r() * 0.55; if (r() < 0.1) { ball(sh, 0.4, [x + 0.45, y + 0.6, 0.1], books[Math.floor(r() * 7)], 2); x += 1; continue; } const b = box(sh, [w, h, 1.0], [x + w / 2, y + 0.2, 0], books[Math.floor(r() * 7)]); if (r() < 0.12) b.rotation.z = 0.14; x += w + 0.04; } }
  const rocket = at(sh, -1.6, 0.1, 0, 5.75); cyl(rocket, 0.42, 1.5, [0, 0.3, 0], matte("#e8e4da", 0.5), 16, 0.36); mesh(rocket, new THREE.ConeGeometry(0.38, 0.75, 16), matte("#d83a30", 0.5), [0, 2.15, 0]); for (let i = 0; i < 3; i++) { const f = box(rocket, [0.1, 0.8, 0.5], [Math.sin(i * 2.09) * 0.5, 0, Math.cos(i * 2.09) * 0.5], matte("#d83a30", 0.5)); f.rotation.y = i * 2.09; } const globe = at(sh, 1.5, 0.1, 0, 5.75); cyl(globe, 0.4, 0.12, [0, 0, 0], brass, 14); ball(globe, 0.62, [0, 0.95, 0], noisy("#3a7ac8", "#5aa85a", [2, 1], 9, 0.5, 5), 3);
  // rug, floor things: a trunk, building blocks, a wooden train, slippers, a snow boot, drawings on the wall
  const rug = mesh(g, new THREE.CylinderGeometry(4.6, 4.6, 0.1, 48), cloth("#c85a44"), [-1.2, 0.05, 1.6]); rug.castShadow = false; for (const [R, c] of [[3.7, "#f0d8a8"], [2.8, "#3f6f8a"], [1.7, "#f0d8a8"], [0.9, "#c85a44"]] as const) { const k = mesh(g, new THREE.CylinderGeometry(R, R, 0.1, 48), cloth(c), [-1.2, 0.05 + (5 - R) * 0.006, 1.6]); k.castShadow = false; }
  const blocks = ["#d84a3a", "#f0b83a", "#4a9ad0", "#5aae62"].map((c) => matte(c, 0.6)); for (const [x, y, z, s, a, i] of [[-8.6, 0, -1.2, 0.95, 0.3, 0], [-7.5, 0, -0.8, 0.95, -0.2, 1], [-8.1, 0.95, -1.0, 0.95, 0.5, 2], [-6.3, 0, 0.6, 0.8, 0.9, 3], [-9.6, 0, 0.7, 0.8, 0.1, 1]] as const) box(g, [s, s, s], [x, y, z], blocks[i], a);
  const tr = at(g, 5.4, 2.6, -28); for (let i = 0; i < 3; i++) { box(tr, [0.95, 0.62, 1.5], [0, 0.32, -i * 1.75], blocks[i]); for (const x of [-1, 1]) for (const z of [-0.45, 0.45]) { const w = cyl(tr, 0.27, 0.16, [0, 0, 0], dark, 14); w.rotation.z = Math.PI / 2; w.position.set(x * 0.52, 0.27, -i * 1.75 + z); } } cyl(tr, 0.2, 0.55, [0, 0.94, 0.4], dark, 10); box(tr, [0.8, 0.75, 0.6], [0, 0.94, -0.35], blocks[0]);
  for (const x of [-0.5, 0.45]) { mesh(g, puffy(0.75, 0.45, 1.5, 0.1), cloth("#5a7ab8"), [X - 3.0 + x, 0.24, -1.1], [0, 0.2 - x * 0.3, 0]); mesh(g, new THREE.TorusGeometry(0.28, 0.13, 8, 14), cloth("#f4f0e6"), [X - 3.0 + x, 0.42, -1.35], [Math.PI / 2, 0, 0]); }
  const tk = at(g, -9.8, -5.9, 12); box(tk, [3.6, 1.7, 2.1], [0, 0, 0], surface("plank", "#6a4a34")); box(tk, [3.7, 0.4, 2.2], [0, 1.7, 0], surface("plank", "#7a5a40")); for (const x of [-1.2, 1.2]) box(tk, [0.25, 2.14, 2.3], [x, 0, 0], brass); mesh(tk, puffy(1.5, 1.3, 1.1, 0.12), cloth("#a8784a"), [-0.4, 2.75, 0]); ball(tk, 0.52, [-0.4, 3.75, 0.05], cloth("#a8784a"), 3); for (const s of [-1, 1]) { ball(tk, 0.2, [-0.4 + s * 0.4, 4.15, 0], cloth("#a8784a"), 2); ball(tk, 0.06, [-0.4 + s * 0.17, 3.85, 0.5], dark, 1); mesh(tk, puffy(0.4, 0.42, 1.0, 0.05), cloth("#a8784a"), [-0.4 + s * 0.45, 2.3, 0.8]); }
  const pics: [number, number, number, number, number, string[]][] = [[1.2, 7.2, 1.9, 2.4, 0.04, ["#ffc23a", "#e86a3a"]], [3.7, 8.2, 2.3, 1.7, -0.05, ["#4a9ad0", "#5aae62", "#e84a3a"]], [6.0, 6.9, 1.7, 2.2, 0.06, ["#7a4a9a", "#ffc23a"]], [8.4, 8.4, 2.0, 1.6, -0.03, ["#3a6a8a", "#e8a04a"]]];
  pics.forEach(([x, y, w, h, a, c], i) => { const m = mesh(g, new THREE.PlaneGeometry(w, h), picture("#f4ecd8", c, 31 + i), [x, y, B + 0.06], [0, 0, a]); m.castShadow = false; mesh(g, new THREE.CircleGeometry(0.1, 10), blocks[i % 4], [x, y + h / 2 - 0.12, B + 0.09]); });
  // outside: the snowed roofs below the window and the sky
  if (p.outside !== false) { winterSky(scene, { mountains: true, moon: [-330, 210, -900], moonSize: 48, ...p.sky }); const s = scene.userData.snow; for (const [x, z, y, i] of [[-15, -34, 20, 3], [-1, -40, -15, 4], [-30, -48, 30, 6], [14, -52, -10, 9]] as const) cottage(at(scene, x, z, y, -15), { seed: i, h: 11, w: 13, d: 11, wall: ["#9c5844", "#d9c7a6", "#54606e", "#7e4030"][i % 4], fairy: i % 2 === 0, far: true }); scene.userData.snow = s ?? 0; const gr = ground(scene, 400, 300, snowM(), 0, -170, -15); gr.castShadow = false; }
};
