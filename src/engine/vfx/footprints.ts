// The town where your footprints show up one day early (29/12, story "early-footprints"), reusable in any story:
//   footTrail    lines of glowing footprints. trails: [{ pts: [[x, z]...], color, size (1), step (1.5), hop (two feet together), deep (0..1, pressed into the ground), y (0.05), show: [f0, f1] (they appear one by one), hide: [f0, f1], lit: [f0, f1] (a wave of light runs along) }]. pos, pitch: the whole ground moved or tilted (90 = up a wall that faces +Z)
//   snailPal     Turbo: a snail with half-shut eyes. keys [{ f, pos, yaw, scale, lid, look, hide (0..1, into its shell), stretch }], talk. Use `follow` to ride on somebody
//   oldBridge    a wooden bridge along Z, deck top at y 0. half (40), wide (7.4), falls: [{ f, from, to, dur }] (planks drop between those z, in that order), gone: [[z0, z1]], boards: { n, at } (planks nailed across the entry), sides ([-1, 1]: which hand rails it has)
//   frogBoots    a pair of green frog boots at pos, or on somebody with `follow`
//   pickleJar, lunchBox   things held with both hands: keys [{ f, pos, yaw, pitch, roll, scale }]
//   cellDoor     an oak door 5 x 8.6 with iron bands: keys [{ f, pos, pitch, yaw, roll }], knocks: [f...], leak: [f0, f1] (water through the cracks)
// Pure functions of (frame, seed). Keys are lists of { f, ... } as in night.ts.
import * as THREE from "three";
import type { Registry } from "../core/registry";
import { hash01, rng } from "../core/rng";
import { ball, box, cyl, matte, shiny, surface } from "../sets/kit";
import { num, vec, type K } from "./night";
import type { VfxBuilder } from "./index";
import { blinkAt, cl, d2r, eye, free, grp, mesh, mouth, talkAt, type V3 } from "./pals";

/** a shoe print, white on nothing: heel, sole and its bars. deep = a dark wall round it, as if pressed in */
const print = (deep: boolean) => {
  const c = document.createElement("canvas"); c.width = 128; c.height = 256; const g = c.getContext("2d")!;
  const shape = (k: number) => { g.beginPath(); g.ellipse(64, 86, 38 * k, 66 * k, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(64, 202, 30 * k, 34 * k, 0, 0, 7); g.fill(); };
  if (deep) { g.fillStyle = "rgba(24,14,8,0.95)"; g.save(); g.translate(0, -3); shape(1.42); g.restore(); g.fillStyle = "rgba(90,56,30,0.9)"; g.save(); g.translate(0, 5); shape(1.26); g.restore(); }
  else { g.shadowColor = "#fff"; g.shadowBlur = 16; }
  g.fillStyle = "#fff"; shape(1); g.shadowBlur = 0; g.globalCompositeOperation = deep ? "source-atop" : "destination-out"; g.fillStyle = deep ? "rgba(0,0,0,0.35)" : "rgba(0,0,0,0.55)";
  for (const y of [44, 66, 88, 110, 192, 210]) g.fillRect(34, y, 60, 7);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const glowTex = () => { const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d")!, r = g.createRadialGradient(32, 32, 2, 32, 32, 32); r.addColorStop(0, "rgba(255,255,255,0.9)"); r.addColorStop(0.4, "rgba(255,255,255,0.35)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };

export const addFootprints = (vfx: Registry<VfxBuilder>) => {
  vfx.add("footTrail", (p) => {
    const g = new THREE.Group(), T = (p.trails ?? []) as Record<string, any>[], tex = [print(false), print(true)], halo = glowTex(), q = new THREE.Object3D(), C = new THREE.Color(), plane = new THREE.PlaneGeometry(1, 2).rotateX(-Math.PI / 2), disc = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
    const L = T.map((t) => {
      const pts = t.pts as [number, number][], step = t.step ?? 1.5, size = t.size ?? 1, feet: { x: number; z: number; a: number; k: number }[] = [], len: number[] = [0];
      for (let i = 1; i < pts.length; i++) len.push(len[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
      const total = len[len.length - 1]; let n = 0;
      for (let d = step * 0.5; d <= total + 0.01; d += step, n++) {
        let i = 1; while (i < pts.length - 1 && len[i] < d) i++;
        const u = (d - len[i - 1]) / Math.max(0.001, len[i] - len[i - 1]), dx = pts[i][0] - pts[i - 1][0], dz = pts[i][1] - pts[i - 1][1], a = Math.atan2(-dx, -dz), x = pts[i - 1][0] + dx * u, z = pts[i - 1][1] + dz * u;
        for (const s of t.hop ? [-1, 1] : [n % 2 ? 1 : -1]) feet.push({ x: x + Math.cos(a) * s * 0.46 * size, z: z - Math.sin(a) * s * 0.46 * size, a, k: d / total });
      }
      const deep = t.deep ?? 0, m = new THREE.MeshBasicMaterial({ map: tex[deep > 0.4 ? 1 : 0], color: "#ffffff", transparent: true, depthWrite: false, fog: false, toneMapped: false }), h = new THREE.MeshBasicMaterial({ map: halo, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
      const im = new THREE.InstancedMesh(plane, m, feet.length), ih = new THREE.InstancedMesh(disc, h, feet.length); im.renderOrder = 3; ih.renderOrder = 2; g.add(ih, im);
      return { t, feet, im, ih, size, deep, col: new THREE.Color(t.color ?? "#ffb03a") };
    });
    if (p.pos) g.position.set(...(p.pos as V3)); g.rotation.x = (p.pitch ?? 0) * d2r; const root = new THREE.Group(); root.add(g); free(root);
    return { object: root, update: (f) => {
      for (const { t, feet, im, ih, size, deep, col } of L) {
        feet.forEach((o, i) => {
          const at = t.show ? t.show[0] + (t.show[1] - t.show[0]) * o.k : -99, off = t.hide ? t.hide[0] + (t.hide[1] - t.hide[0]) * o.k : 1e9, a = cl((f - at) / 5) * cl((off - f) / 6), pop = 1 + 0.35 * Math.sin(Math.PI * cl((f - at) / 9)), w = t.lit ? cl(1 - Math.abs(f - (t.lit[0] + (t.lit[1] - t.lit[0]) * o.k)) / 7) : 0, br = 0.92 + 0.08 * Math.sin(f * 0.13 + i * 0.9), s = size * (1 + deep * 0.22) * pop * (1 + w * 0.25);
          q.position.set(o.x, (t.y ?? 0.05) + 0.004 * (i % 2), o.z); q.rotation.set(0, o.a, 0); q.scale.set(0.82 * s * (a > 0 ? 1 : 0.0001), 1, 0.82 * s * (a > 0 ? 1 : 0.0001)); q.updateMatrix(); im.setMatrixAt(i, q.matrix); im.setColorAt(i, C.copy(col).multiplyScalar(a * (br + w * 0.7)));
          q.position.y -= 0.01; q.scale.set(3.4 * s, 1, 3.4 * s); q.updateMatrix(); ih.setMatrixAt(i, q.matrix); ih.setColorAt(i, C.copy(col).multiplyScalar(a * (0.26 + w * 0.8 + deep * 0.3) * br));
        });
        im.instanceMatrix.needsUpdate = ih.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; if (ih.instanceColor) ih.instanceColor.needsUpdate = true;
      }
    } };
  });

  vfx.add("snailPal", (p, seed) => {
    const root = new THREE.Group(), g = grp(root), keys = (p.keys ?? [{ f: 0, pos: p.pos ?? [0, 0, 0] }]) as K[], skin = matte("#c8b45a", 0.55), belly = matte("#e8d890", 0.6), sh = [matte("#d8604a", 0.5), matte("#8a3a4a", 0.5), matte("#f0b070", 0.5)], lid = matte("#b09a48", 0.6);
    const foot = mesh(g, new THREE.CapsuleGeometry(0.34, 1.5, 8, 20).rotateX(Math.PI / 2), skin, [0, 0.2, 0]); foot.scale.set(1.15, 0.62, 1); const tail = mesh(g, new THREE.ConeGeometry(0.3, 0.8, 16).rotateX(-Math.PI / 2), skin, [0, 0.17, -1.25]); tail.scale.y = 0.55;
    const shell = grp(g, [0, 0.98, -0.35]); // a coil of balls that shrink towards the middle, on both sides
    for (let i = 0; i < 46; i++) { const a = i * 0.36, r = 0.8 * Math.exp(-i * 0.042), s = 0.34 * Math.exp(-i * 0.03); mesh(shell, new THREE.SphereGeometry(s + 0.02, 16, 12), sh[i % 6 < 3 ? 0 : i % 6 < 5 ? 1 : 2], [0, Math.sin(a + 2.6) * r * 0.86, Math.cos(a + 2.6) * r * 0.86]).scale.x = 1.35 + i * 0.012; }
    const head = grp(g, [0, 0.42, 0.95]); mesh(head, new THREE.SphereGeometry(0.42, 26, 20), skin).scale.set(1, 0.95, 1.05); mesh(head, new THREE.SphereGeometry(0.3, 20, 14), belly, [0, -0.12, 0.2]).scale.set(1, 0.7, 0.8);
    const stalks = [-1, 1].map((s) => { const k = grp(head, [s * 0.2, 0.28, 0.1]); mesh(k, new THREE.CylinderGeometry(0.07, 0.1, 0.62, 12), skin, [0, 0.3, 0]); const e = eye(k, 0.27, "#4a7a3a", lid, [0, 0.72, 0.02]); k.rotation.z = -s * 0.22; return { k, e, s }; }), mo = mouth(head, 0.36, [0, -0.12, 0.47]);
    free(root); const L = new THREE.Vector3();
    return { object: root, update: (f) => {
      vec(keys, "pos", f, [0, 0, 0], g.position); g.rotation.set(num(keys, "pitch", f, 0) * d2r, num(keys, "yaw", f, 0) * d2r, num(keys, "roll", f, 0) * d2r, "YXZ"); g.scale.setScalar(num(keys, "scale", f, p.scale ?? 1));
      const hide = num(keys, "hide", f, 0), say = Math.max(num(keys, "say", f, 0), talkAt(p.talk, f)), lidv = Math.max(num(keys, "lid", f, 0.42), blinkAt(f, hash01(seed, 3))); vec(keys, "look", f, [0, 0, 0], L);
      head.position.z = 0.95 - hide * 0.95; head.scale.setScalar(1 - hide * 0.6); head.rotation.x = -say * 0.14 + Math.sin(f * 0.07) * 0.04; foot.scale.z = (1 - hide * 0.35) * (1 + 0.03 * Math.sin(f * 0.16)); mo.set(say, num(keys, "smile", f, 0));
      for (const { k, e, s } of stalks) { k.rotation.x = Math.sin(f * 0.09 + s) * 0.07 + num(keys, "crane", f, 0) * 0.5; k.scale.y = 1 + 0.1 * Math.sin(f * 0.11 + s * 1.4) + num(keys, "tall", f, 0) * 0.6; e.set(L.x, L.y, lidv); }
    } };
  });

  vfx.add("oldBridge", (p, seed) => {
    const g = new THREE.Group(), H = p.half ?? 40, W = p.wide ?? 7.4, n = Math.round(H * 2 / 1), r = rng(77), wood = surface("plank", "#ffffff", { turn: true, zoom: 1.4 }), post = surface("plank", "#6a4a32", { turn: true }), rope = matte("#c8a870", 0.95), falls = (p.falls ?? []) as any[], gone = (p.gone ?? []) as [number, number][];
    const at = (z: number, id: number) => { if (gone.some(([a, b]) => z >= Math.min(a, b) && z <= Math.max(a, b))) return -999; for (const q of falls) { const u = (z - q.from) / (q.to - q.from); if (u >= 0 && u <= 1) return q.f + u * (q.dur ?? 30) + hash01(id, 9) * 3; } return 1e9; };
    const P = Array.from({ length: n }, (_, i) => { const z = -H + 0.5 + i; return { z, w: W + r() * 0.7, x: (r() - 0.5) * 0.3, y: r() * 0.05, a: (r() - 0.5) * 0.03, c: new THREE.Color(["#8a6040", "#7a5236", "#9a6e4a", "#6e4a34"][Math.floor(r() * 4)]).multiplyScalar(0.92 + r() * 0.16), at: at(z, i), s: r() }; });
    const im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.32, 0.92), wood, n), q = new THREE.Object3D(); im.castShadow = im.receiveShadow = true; P.forEach((o, i) => im.setColorAt(i, o.c)); g.add(im);
    const posts: { o: THREE.Object3D; at: number; z: number }[] = [], M = H / 5;
    for (let i = 0; i <= M * 2; i++) { const z = -H + i * 5, o = grp(g, [0, 0, z]); for (const s of (p.sides ?? [-1, 1]) as number[]) { cyl(o, 0.3, 4.4, [s * (W / 2 + 0.25), -0.8, 0], post, 10); ball(o, 0.36, [s * (W / 2 + 0.25), 3.7, 0], post, 2); if (i % 2 === 0) { const l = cyl(o, 0.42, 26, [s * (W / 2 - 0.4), -26.6, 0], post, 10); l.rotation.z = s * 0.06; } if (i < M * 2) for (const y of [2.2, 3.4]) { const c = new THREE.QuadraticBezierCurve3(new THREE.Vector3(s * (W / 2 + 0.25), y, 0), new THREE.Vector3(s * (W / 2 + 0.25), y - 0.7, 2.5), new THREE.Vector3(s * (W / 2 + 0.25), y, 5)); mesh(o, new THREE.TubeGeometry(c, 12, 0.1, 6), rope); } } if (i % 2 === 0) box(o, [W + 0.6, 0.6, 0.7], [0, -0.95, 0], post); posts.push({ o, at: at(Math.max(-H + 0.5, Math.min(H - 0.5, z)), 300 + i), z }); }
    const nb = p.boards?.n ?? 0, across = Array.from({ length: nb }, (_, i) => { const o = grp(g, [0, 0, 0]), row = i % 10, k = Math.floor(i / 10); box(o, [W + 1.6 + hash01(i, 1) * 1.4, 0.8, 0.28], [0, -0.4, 0], surface("plank", ["#d8a868", "#c8965a", "#e0b478"][i % 3], { zoom: 1.2 })); for (const s of [-1, 1]) for (const y of [-0.15, 0.15]) ball(o, 0.09, [s * (W / 2), y, 0.18], shiny("#8a909c", 0.6), 2); o.position.set((hash01(i, 5) - 0.5) * 0.6, 0.6 + row * 0.92, H - 1.5 + k * 0.34); o.rotation.z = (hash01(i, 3) - 0.5) * 0.16; return { o, i }; });
    free(g);
    return { object: g, update: (f) => {
      const drop = (t: number, s: number) => (t <= 0 ? 0 : 0.03 * t * t + 0.02 * t * s);
      P.forEach((o, i) => { const t = f - o.at, d = drop(t, o.s), k = t > 0 ? 1 : 0; q.position.set(o.x + k * Math.sin(o.s * 9) * 0.03 * t, -0.17 + o.y - d + (t > -8 && t <= 0 ? Math.sin(f * 2.4 + i) * 0.06 : 0), o.z + k * (o.s - 0.5) * 0.05 * t); q.rotation.set(k * t * 0.06 * (o.s - 0.4), o.a, k * t * 0.05 * (o.s - 0.5)); q.scale.set(o.w, 1, 1); q.updateMatrix(); im.setMatrixAt(i, q.matrix); }); im.instanceMatrix.needsUpdate = true;
      for (const o of posts) { const t = f - o.at - 4, d = drop(t, 0.5); o.o.position.y = -d; o.o.rotation.z = t > 0 ? Math.min(1.2, t * 0.02) * (o.z % 2 ? 1 : -1) : 0; o.o.visible = d < 60; }
      across.forEach(({ o, i }) => { const t0 = (p.boards?.at ?? -99) + i * (p.boards?.every ?? 0.8), u = cl((f - t0) / 5); o.visible = f >= t0; o.scale.setScalar(1.5 - 0.5 * u); });
    } };
  });

  vfx.add("frogBoots", (p) => {
    const g = new THREE.Group(), keys = (p.keys ?? [{ f: 0, pos: p.pos ?? [0, 0, 0] }]) as K[], c = matte("#4aa84a", 0.35), sole = matte("#2f7a3a", 0.5), k = p.scale ?? 1;
    for (const s of [-1, 1]) { const b = grp(g, [s * 0.62, 0, 0]); cyl(b, 0.56, 1.7, [0, 0.35, -0.12], c, 22, 0.64); mesh(b, new THREE.TorusGeometry(0.63, 0.1, 10, 26).rotateX(Math.PI / 2), sole, [0, 2.05, -0.12]); const t = mesh(b, new THREE.SphereGeometry(0.62, 26, 18), c, [0, 0.46, 0.42]); t.scale.set(0.95, 0.72, 1.25); box(b, [1.16, 0.22, 1.9], [0, 0, 0.2], sole); for (const e of [-1, 1]) { ball(b, 0.2, [e * 0.28, 0.98, 0.72], c, 3); ball(b, 0.15, [e * 0.28, 1.02, 0.83], matte("#f6f6ee", 0.4), 3); ball(b, 0.08, [e * 0.28, 1.03, 0.95], matte("#141414", 0.3), 2); } mesh(b, new THREE.TorusGeometry(0.26, 0.035, 8, 20, Math.PI).rotateZ(Math.PI), sole, [0, 0.62, 1.12]); }
    const root = new THREE.Group(); root.add(g); free(root);
    return { object: root, update: (f) => { vec(keys, "pos", f, [0, 0, 0], g.position); g.rotation.set(num(keys, "pitch", f, 0) * d2r, num(keys, "yaw", f, 0) * d2r, num(keys, "roll", f, 0) * d2r, "YXZ"); g.scale.setScalar(k * num(keys, "scale", f, 1)); } };
  });

  const held = (name: string, make: (g: THREE.Object3D) => void) => vfx.add(name, (p) => { const root = new THREE.Group(), g = grp(root), keys = (p.keys ?? [{ f: 0, pos: p.pos ?? [0, 3, 1] }]) as K[]; make(g); free(root); return { object: root, update: (f) => { vec(keys, "pos", f, [0, 3, 1], g.position); g.rotation.set(num(keys, "pitch", f, 0) * d2r, num(keys, "yaw", f, 0) * d2r, num(keys, "roll", f, 0) * d2r, "YXZ"); g.scale.setScalar(num(keys, "scale", f, p.scale ?? 1)); } }; });
  held("pickleJar", (g) => { const glass = new THREE.MeshStandardMaterial({ color: "#bfe8b0", transparent: true, opacity: 0.45, roughness: 0.08 }); cyl(g, 0.72, 1.5, [0, -0.75, 0], glass, 28); for (let i = 0; i < 7; i++) { const a = i * 0.9; mesh(g, new THREE.CapsuleGeometry(0.17, 0.72, 6, 12), matte(i % 2 ? "#5a8a34" : "#78a84a", 0.5), [Math.cos(a) * 0.42, -0.1, Math.sin(a) * 0.42], [0.1 * (i % 3), 0, 0.12 * ((i % 3) - 1)]); } cyl(g, 0.76, 0.34, [0, 0.72, 0], shiny("#d8a83a", 0.55), 28); box(g, [1.46, 0.6, 0.06], [0, -0.35, 0.72], matte("#fbf6e4", 0.7)); box(g, [0.9, 0.14, 0.07], [0, -0.12, 0.73], matte("#4a8a3a", 0.7)); });
  held("lunchBox", (g) => { const r = matte("#e05a3a", 0.4); box(g, [1.7, 1.1, 0.9], [0, -0.55, 0], r); box(g, [1.74, 0.12, 0.94], [0, 0.0, 0], matte("#fff0d0", 0.5)); mesh(g, new THREE.TorusGeometry(0.34, 0.08, 10, 24, Math.PI), matte("#3a3f4c", 0.5), [0, 0.56, 0]); box(g, [0.3, 0.26, 0.1], [0, -0.08, 0.47], shiny("#e8c060", 0.6)); });

  vfx.add("cellDoor", (p, seed) => {
    const root = new THREE.Group(), g = grp(root), keys = (p.keys ?? [{ f: 0, pos: p.pos ?? [0, 0, 0] }]) as K[], oak = surface("plank", "#7a4e30", { turn: true, zoom: 1.4 }), iron = shiny("#4a4f5a", 0.55), kn = (p.knocks ?? []) as number[], r = rng(seed + 3);
    for (let i = 0; i < 5; i++) box(g, [0.96, 8.6, 0.5], [(i - 2), 0, 0], oak); for (const y of [0.8, 3.9, 7]) { box(g, [5, 0.55, 0.62], [0, y, 0], iron); for (let i = 0; i < 6; i++) ball(g, 0.12, [-2.2 + i * 0.88, y + 0.28, 0.33], shiny("#787e8a", 0.6), 2); } box(g, [0.8, 1.1, 0.7], [1.9, 4.6, 0], iron); mesh(g, new THREE.TorusGeometry(0.42, 0.08, 10, 24), shiny("#c8a050", 0.6), [1.9, 4.2, 0.42]);
    const n = 90, w = new THREE.InstancedMesh(new THREE.SphereGeometry(0.12, 8, 6), new THREE.MeshStandardMaterial({ color: "#a8dcf0", roughness: 0.1, transparent: true, opacity: 0.8 }), n), q = new THREE.Object3D(), D = Array.from({ length: n }, () => ({ x: (r() - 0.5) * 5, y: r() * 7, v: 0.16 + r() * 0.2, o: r(), s: 0.6 + r() })); root.add(w); free(root);
    return { object: root, update: (f) => {
      vec(keys, "pos", f, [0, 0, 0], g.position); let hit = 0; for (const k of kn) { const t = f - k; if (t >= 0 && t < 10) hit = Math.max(hit, Math.exp(-t * 0.35) * Math.cos(t * 1.8)); }
      g.position.z += hit * 0.35; g.rotation.set(num(keys, "pitch", f, 0) * d2r + hit * 0.03, num(keys, "yaw", f, 0) * d2r, num(keys, "roll", f, 0) * d2r, "YXZ");
      const [a, b] = (p.leak ?? [1e9, 1e9]) as [number, number]; w.visible = f >= a && f <= b; D.forEach((o, i) => { const t = (f - a + o.o * 24) % 24; q.position.set(g.position.x + o.x, Math.max(0.05, o.y - 0.012 * t * t), g.position.z + 0.3 + t * o.v); q.scale.set(o.s * 0.5, o.s * (0.5 + t * 0.09), o.s * 0.5); q.updateMatrix(); w.setMatrixAt(i, q.matrix); }); w.instanceMatrix.needsUpdate = true;
    } };
  });
};
