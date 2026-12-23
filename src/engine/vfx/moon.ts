// The town that throws (24/12, story "moon-catch"), reusable in any story:
//   elemental   one throw of fire, ice, lightning (or water, wind, stone): it flies, leaves its own trail and bursts or is caught
//   bigMoon     a moon with real craters that falls, burns, stops, turns, and can carry somebody's shape stamped on it
//   skyGiant    a giant made of evening sky with a face that acts (bored, grin, laugh, puzzled, shock, gritted), hands included
//   bits        pieces that fly off: shoes, stones, tiles        crack   the ground splitting from a point, branch by branch
//   comet       the three powers wound round something that travels (the throw back)
// Pure functions of (frame, seed). Keys are lists of { f, ... } as in night.ts.
import * as THREE from "three";
import type { Registry } from "../core/registry";
import { hash01, rng } from "../core/rng";
import { fbmField } from "../tex/textures";
import { shader, Sparks } from "./energy";
import { glowQuad, Hand, Limb, nightMat, num, step, vec, wispMat, type K } from "./night";
import type { VfxBuilder } from "./index";

type V3 = [number, number, number];
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const sm = (a: number, b: number, x: number) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const ELEMENT: Record<string, { core: string; glow: string; spark: string }> = {
  fire: { core: "#ffd878", glow: "#ff6a1a", spark: "#ffb050" }, ice: { core: "#e8fbff", glow: "#4ac8ff", spark: "#b8f0ff" }, bolt: { core: "#fffbe0", glow: "#9a6aff", spark: "#e8d8ff" },
  water: { core: "#c8f0ff", glow: "#2a7aff", spark: "#8ad0ff" }, wind: { core: "#f0fff4", glow: "#6ae0a8", spark: "#d0ffe4" }, stone: { core: "#c8a888", glow: "#7a5a44", spark: "#e0c0a0" },
};
/** burning or flowing skin on a ball: hot inside, ragged tongues behind (uDir = where it flies to) */
const flameMat = (core: string, glow: string) => shader(
  `uniform float uT; uniform vec3 uDir; varying float vN; varying vec3 vNo, vVi; void main() { vec3 p = position; float back = max(0.0, -dot(normalize(p), uDir)); float n = fbm(p * 1.9 + uDir * uT * 0.22 + 3.0); vN = n; p += normal * (n - 0.35) * 0.55; p -= uDir * back * back * (0.9 + 1.9 * n); vec4 mv = modelViewMatrix * vec4(p, 1.0); vVi = -mv.xyz; vNo = normalMatrix * normal; gl_Position = projectionMatrix * mv; }`,
  `uniform vec3 uCore, uGlow; uniform float uK; varying float vN; varying vec3 vNo, vVi; void main() { float f = abs(dot(normalize(vNo), normalize(vVi))); float a = smoothstep(0.02, 0.62, f) * smoothstep(0.18, 0.5, vN + f * 0.35); vec3 c = mix(uGlow * 1.25, uCore * 1.3, smoothstep(0.55, 1.1, f * 0.75 + vN * 0.5)); gl_FragColor = vec4(c, a * min(1.0, uK * 1.6)); }`,
  { uT: { value: 0 }, uDir: { value: new THREE.Vector3(0, 0, 1) }, uK: { value: 1 }, uCore: { value: new THREE.Color(core) }, uGlow: { value: new THREE.Color(glow) } }, { blending: THREE.NormalBlending, transparent: true, depthWrite: false });

// ---------------------------------------------------------------- the giant's faces, drawn with light on the dark of his head
type Face = { lid: number; look?: [number, number]; pupil?: number; brow?: number; browY?: number; mouth: "flat" | "grin" | "laugh" | "small" | "o" | "gritted" | "smirk" };
export const GIANT_FACES: Record<string, Face> = {
  bored: { lid: 0.52, brow: 0, browY: 8, mouth: "flat", look: [0, 0.35] }, grin: { lid: 0.36, brow: -0.5, mouth: "grin", look: [0, 0.4] }, laugh: { lid: 0.86, brow: -0.2, browY: -14, mouth: "laugh" }, smirk: { lid: 0.45, brow: -0.5, mouth: "smirk", look: [0, 0.4] },
  puzzled: { lid: 0.14, brow: 0.5, browY: -12, mouth: "small", pupil: 0.8, look: [0, 0.4] }, shock: { lid: 0, brow: 0.7, browY: -26, mouth: "o", pupil: 0.45, look: [0, 0.3] }, gritted: { lid: 0.3, brow: -1, mouth: "gritted", look: [0, 0.4] }, pick: { lid: 0.5, brow: 0, mouth: "grin", look: [0.9, 0.7] },
};
const cache = new Map<string, THREE.CanvasTexture>();
const giantFace = (name: string, open: number, blink: boolean) => {
  const key = name + open + blink, hit = cache.get(key); if (hit) return hit;
  const F = GIANT_FACES[name]; if (!F) throw new Error(`skyGiant: unknown face "${name}". Known: ${Object.keys(GIANT_FACES).join(", ")}`);
  const S = 1024, c = document.createElement("canvas"); c.width = c.height = S; const g = c.getContext("2d")!, lid = blink ? 0.97 : F.lid; g.lineCap = g.lineJoin = "round";
  for (const s of [-1, 1]) {
    const x = S / 2 + s * 178, y = 360, rx = 104, ry = 112; g.save(); g.beginPath(); // the eye is cut by its lid
    g.moveTo(x - 150, y - ry + 2 * ry * lid + s * (F.brow ?? 0) * -26); g.lineTo(x + 150, y - ry + 2 * ry * lid + s * (F.brow ?? 0) * 26); g.lineTo(x + 150, y + 200); g.lineTo(x - 150, y + 200); g.closePath(); g.clip();
    const e = g.createRadialGradient(x, y + 20, 10, x, y, 120); e.addColorStop(0, "#fffdf0"); e.addColorStop(0.7, "#ffeec2"); e.addColorStop(1, "#ffb45a"); g.fillStyle = e; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill();
    const L = F.look ?? [0, 0], pr = 46 * (F.pupil ?? 1); g.fillStyle = "#160a2c"; g.beginPath(); g.arc(x + L[0] * 40, y + 8 + L[1] * 44, pr, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(x + L[0] * 40 - pr * 0.35, y + 8 + L[1] * 44 - pr * 0.4, pr * 0.28, 0, 7); g.fill(); g.restore();
    const by = y - ry - 34 + (F.browY ?? 0) + (F.lid > 0.5 ? 40 : 0), t = (F.brow ?? 0) * 34; g.strokeStyle = "#ffdca0"; g.lineWidth = 30; g.beginPath(); g.moveTo(x - s * 96, by - t); g.quadraticCurveTo(x, by - 26, x + s * 104, by + t); g.stroke();
  }
  const mx = S / 2, my = 690, mouth = open > 0 ? "talk" : F.mouth; g.strokeStyle = "#ffdca0"; g.fillStyle = "#1a0a30";
  const teeth = (path: () => void, y0: number, rows: number, h: number, x0: number, x1: number, n: number) => { g.save(); g.beginPath(); path(); g.fillStyle = "#1a0a30"; g.fill(); g.clip(); for (let j = 0; j < rows; j++) for (let i = 0; i < n; i++) { const w = (x1 - x0) / n, q = 0.86 + hash01(i * 3 + j, 9) * 0.14; g.fillStyle = `rgb(${Math.round(255 * q)},${Math.round(244 * q)},${Math.round(214 * q)})`; g.beginPath(); g.roundRect(x0 + i * w + 4, y0 + j * (h + 5), w - 8, h, 12); g.fill(); } g.restore(); g.lineWidth = 16; g.beginPath(); path(); g.stroke(); };
  if (mouth === "grin" || mouth === "smirk") { const k = mouth === "smirk" ? 46 : 0; teeth(() => { g.moveTo(mx - 236 + k, my - 60 + k); g.quadraticCurveTo(mx, my + 34, mx + 236, my - 66); g.quadraticCurveTo(mx + 150, my + 160 - k, mx, my + 162 - k); g.quadraticCurveTo(mx - 160, my + 156 - k, mx - 236 + k, my - 60 + k); g.closePath(); }, my - 62, 2, 104, mx - 260, mx + 260, 9); }
  else if (mouth === "laugh") teeth(() => { g.moveTo(mx - 230, my - 76); g.quadraticCurveTo(mx, my - 20, mx + 230, my - 76); g.quadraticCurveTo(mx + 170, my + 230, mx, my + 232); g.quadraticCurveTo(mx - 170, my + 230, mx - 230, my - 76); g.closePath(); }, my - 78, 1, 92, mx - 250, mx + 250, 9);
  else if (mouth === "gritted") teeth(() => { g.roundRect(mx - 200, my - 40, 400, 150, 54); }, my - 38, 2, 70, mx - 206, mx + 206, 8);
  else if (mouth === "talk") teeth(() => { const h = [0, 60, 120, 90][open], w = [0, 170, 180, 100][open]; g.ellipse(mx, my + 20, w, h, 0, 0, 7); }, my + 20 - [0, 60, 120, 90][open], 1, 44, mx - 200, mx + 200, 8);
  else if (mouth === "o") { g.lineWidth = 18; g.beginPath(); g.ellipse(mx, my + 40, 74, 96, 0, 0, 7); g.fill(); g.stroke(); }
  else { g.lineWidth = 24; g.beginPath(); if (mouth === "small") { g.moveTo(mx - 50, my + 26); g.quadraticCurveTo(mx + 10, my, mx + 58, my + 30); } else { g.moveTo(mx - 130, my + 12); g.quadraticCurveTo(mx, my + 2, mx + 130, my + 14); } g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true; if (cache.size > 60) cache.clear(); cache.set(key, t); return t;
};

export const addMoon = (vfx: Registry<VfxBuilder>) => {
  // ---------------------------------------------------------------- elemental
  // kind (fire | ice | bolt | water | wind | stone), from, to [x, y, z], at (frame it leaves, 0), dur (frames of flight, 12), arc (height, 0), size (radius, 0.6), end: "burst" (default) | "caught" (it sits in the hands, shrinks and
  // goes out over `hold` frames, 14) | "none", light (12), charge (frames it grows in the hand before leaving, 0)
  vfx.add("elemental", (p, seed) => {
    const E = ELEMENT[p.kind ?? "fire"], g = new THREE.Group(), A = new THREE.Vector3(...((p.from ?? [0, 3, 10]) as V3)), B = new THREE.Vector3(...((p.to ?? [0, 3, 1]) as V3)), at = p.at ?? 0, dur = p.dur ?? 12, arc = p.arc ?? 0, R = p.size ?? 0.6, end = p.end ?? "burst", hold = p.hold ?? 14, charge = p.charge ?? 0, kind = p.kind ?? "fire", r = rng(seed);
    const pos = (u: number, o: THREE.Vector3) => { o.lerpVectors(A, B, u); o.y += Math.sin(Math.PI * clamp01(u)) * arc; return o; }, body = new THREE.Group(), P = new THREE.Vector3(), Q = new THREE.Vector3(), D = new THREE.Vector3(); g.add(body);
    const fm = flameMat(E.core, E.glow), ball = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 5), fm); ball.frustumCulled = false; if (kind !== "stone") body.add(ball);
    const halo = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), glowQuad(E.glow, p.halo ?? 0.34, 2.6)); halo.renderOrder = 4; body.add(halo);
    const solid: THREE.Mesh[] = [];
    if (kind === "ice" || kind === "stone") {
      const m = kind === "ice" ? new THREE.MeshStandardMaterial({ color: "#d4f4ff", roughness: 0.08, metalness: 0.1, emissive: "#3aa8e8", emissiveIntensity: 0.75, flatShading: true }) : new THREE.MeshStandardMaterial({ color: "#8a705c", roughness: 0.95, flatShading: true });
      for (let i = 0; i < (kind === "ice" ? 15 : 1); i++) { const o = new THREE.Mesh(kind === "ice" ? new THREE.ConeGeometry(0.26 + r() * 0.12, 1.1 + r() * 0.8, 5) : new THREE.IcosahedronGeometry(0.95, 1), m); if (kind === "ice") { const y = 1 - (i / 14) * 2, a = i * 2.399, d = new THREE.Vector3(Math.cos(a) * Math.sqrt(1 - y * y), y, Math.sin(a) * Math.sqrt(1 - y * y)); o.position.copy(d).multiplyScalar(0.55); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); } solid.push(o); body.add(o); }
    }
    const arcs = kind === "bolt" ? Array.from({ length: 7 }, () => { const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: new THREE.Color("#fff6d8").multiplyScalar(2.2), side: THREE.DoubleSide, fog: false })); m.frustumCulled = false; body.add(m); return m; }) : [];
    const zig = (m: THREE.Mesh, k: number, cam: THREE.Camera) => { // a forked spark that crawls out of the ball
      const n = 7, v: number[] = [], th = hash01(k, seed) * 6.283, y = hash01(k + 9, seed) * 2 - 1, d = new THREE.Vector3(Math.cos(th) * Math.sqrt(1 - y * y), y, Math.sin(th) * Math.sqrt(1 - y * y)), pt = d.clone().multiplyScalar(0.5), prev = pt.clone(), w = new THREE.Vector3(), vd = cam.getWorldDirection(new THREE.Vector3());
      for (let i = 0; i < n; i++) { pt.addScaledVector(d, 0.3).add(new THREE.Vector3(hash01(k * 7 + i, seed) - 0.5, hash01(k * 11 + i, seed) - 0.5, hash01(k * 13 + i, seed) - 0.5).multiplyScalar(0.7)); w.copy(pt).sub(prev).cross(vd).normalize().multiplyScalar(0.075 * (1 - i / n) + 0.012); v.push(prev.x - w.x, prev.y - w.y, prev.z - w.z, prev.x + w.x, prev.y + w.y, prev.z + w.z, pt.x, pt.y, pt.z); prev.copy(pt); }
      m.geometry.dispose(); m.geometry = new THREE.BufferGeometry(); m.geometry.setAttribute("position", new THREE.Float32BufferAttribute(v, 3));
    };
    const N = 90, sp = new Sparks(N, E.spark, 2.1), M = 26, mist = new Sparks(M, E.glow, kind === "stone" ? 0.25 : 0.9); g.add(mist.mesh, sp.mesh);
    const burst = new Sparks(70, E.spark, 2.4), light = new THREE.PointLight(E.glow, 0, 30, 1.5); g.add(burst.mesh, light);
    const seeds = Array.from({ length: N }, () => ({ a: r() * 6.283, y: r() * 2 - 1, v: 0.3 + r(), s: r() }));
    return { object: g, update: (f, camera) => {
      const d = f - at, u = d / dur, grow = charge > 0 && d < 0 ? sm(-charge, -2, d) : d < 0 ? 0 : 1, after = d - dur, caught = end === "caught" && after >= 0 ? 1 - sm(hold * 0.35, hold, after) : 0, alive = d < 0 ? grow : after < 0 ? 1 : caught;
      pos(clamp01(u), P); pos(clamp01(u) + 0.02, Q); D.copy(Q).sub(P); if (u >= 1 || D.lengthSq() < 1e-6) D.copy(B).sub(A); D.normalize();
      body.visible = alive > 0.01; body.position.copy(P); const flick = 0.92 + 0.16 * hash01(Math.floor(f), seed), k = R * (0.35 + 0.65 * alive) * (after >= 0 && after < 4 ? 1.25 - after * 0.06 : 1);
      body.scale.setScalar(k * flick); body.rotation.set(0, 0, 0); fm.uniforms.uT.value = f; fm.uniforms.uK.value = alive * (kind === "ice" ? 0.55 : 1); fm.uniforms.uDir.value.copy(d < 0 || after >= 0 ? new THREE.Vector3(0, -0.55, 0) : D);
      for (const [i, o] of solid.entries()) { o.visible = alive > 0.05; if (kind === "stone") o.rotation.set(f * 0.2, f * 0.13, i); }
      halo.scale.setScalar(3.4); halo.quaternion.copy(camera.quaternion); (halo.material as THREE.ShaderMaterial).uniforms.uK.value = alive;
      arcs.forEach((m, i) => { m.visible = alive > 0.05; if (m.visible) zig(m, i + Math.floor(f / 2) * 17, camera); });
      light.position.copy(P); light.intensity = (p.light ?? 12) * alive * flick + (after >= 0 && after < 9 && end !== "none" ? (p.light ?? 12) * 2.2 * (1 - after / 9) : 0);
      sp.update(camera, (i, s) => { // what it leaves behind
        const q = seeds[i], life = 9 + q.s * 9, t0 = (i / N) * dur, age = d - t0; if (age < 0 || age > life || t0 > dur || d < 0) return;
        pos(t0 / dur, Q); const v = age / life; s.x = Q.x + Math.cos(q.a) * R * (0.4 + q.v * v * 1.3); s.y = Q.y + q.y * R * (0.4 + v) + (kind === "fire" ? v * v * 1.6 : -v * v * 1.2); s.z = Q.z + Math.sin(q.a) * R * (0.4 + q.v * v * 1.3); s.a = (1 - v) * (0.6 + 0.4 * hash01(i + Math.floor(f / 2), seed));
        s.w = R * 0.13 * (1 - v * 0.6); s.h = R * (kind === "ice" ? 0.22 : 0.5); s.dx = -D.x; s.dy = -D.y + (kind === "fire" ? 0.3 : 0); s.dz = -D.z;
      });
      mist.update(camera, (i, s) => { const t0 = (i / M) * dur, age = d - t0, life = 12; if (age < 0 || age > life || d < 0) return; pos(t0 / dur, Q); const v = age / life; s.x = Q.x; s.y = Q.y + v * (kind === "ice" ? -0.4 : 0.5); s.z = Q.z; s.w = s.h = R * (1.5 + v * 1.6); s.a = 0.2 * (1 - v) * (1 - v); });
      burst.update(camera, (i, s) => { const q = seeds[i]; if (after < 0 || after > 20 || end === "none") return; const v = after / (12 + q.s * 8); if (v > 1) return; const e = 1 - Math.pow(1 - v, 2.6), L = R * (end === "caught" ? 3.4 : 6) * q.v * e, h = Math.sqrt(1 - q.y * q.y); s.x = B.x + Math.cos(q.a) * h * L; s.y = B.y + q.y * L - v * v * 1.4; s.z = B.z + Math.sin(q.a) * h * L; s.dx = Math.cos(q.a) * h; s.dy = q.y - v; s.dz = Math.sin(q.a) * h; s.w = R * 0.13 * (1 - v); s.h = R * 0.75 * (1 - v); s.a = 1 - v; });
    } };
  });

  // ---------------------------------------------------------------- bigMoon
  // keys: [{ f, pos, size (radius), turn, roll, heat 0..1 (burning front), glow 0..2, crack 0..1 }], dir [x, y, z]: where it falls to (the burning side), light (0), stamp: 0..1 (a big figure pressed into it, arms open), tint, trail (0..1)
  vfx.add("bigMoon", (p, seed) => {
    const keys = (p.keys ?? [{ f: 0, pos: [0, 60, -120], size: 20 }]) as K[], g = new THREE.Group(), body = new THREE.Group(), geo = new THREE.SphereGeometry(1, p.detail ?? 260, Math.round((p.detail ?? 260) / 2)).rotateZ(1.2).rotateX(0.7), q = geo.getAttribute("position"), r = rng(17), v = new THREE.Vector3(), craters = Array.from({ length: 70 }, () => { const y = r() * 2 - 1, a = r() * 6.283, h = Math.sqrt(1 - y * y); return { c: new THREE.Vector3(Math.cos(a) * h, y, Math.sin(a) * h), R: 0.035 + Math.pow(r(), 3.2) * 0.3 }; });
    const col = new Float32Array(q.count * 3), n = fbmField(256, 12, 5, 5), stamp = p.stamp ?? 0;
    // the giant's shape, seen from the front (+Z): head, arms open, legs
    const seg = (x: number, y: number, a: [number, number], b: [number, number], R: number) => { const dx = b[0] - a[0], dy = b[1] - a[1], t = clamp01(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)); return Math.hypot(x - a[0] - dx * t, y - a[1] - dy * t) - R; };
    const figure = (x: number, y: number) => Math.min(Math.hypot(x, (y - 0.42) * 1.05) - 0.17, ...[-2, -1, 0, 1, 2].map((i) => Math.hypot(x - i * 0.085, y - 0.585 + i * i * 0.008) - 0.062), seg(x, y, [0, 0.13], [0, -0.14], 0.245), seg(x, y, [0.17, 0.16], [0.55, 0.36], 0.088), seg(x, y, [-0.17, 0.16], [-0.55, 0.36], 0.088), seg(x, y, [0.12, -0.24], [0.27, -0.6], 0.1), seg(x, y, [-0.12, -0.24], [-0.27, -0.6], 0.1), ...[-1, 1].flatMap((s) => [0, 1, 2].map((i) => seg(x, y, [s * 0.56, 0.37], [s * (0.6 + i * 0.05), 0.55 - i * 0.075], 0.03))));
    for (let i = 0; i < q.count; i++) {
      v.fromBufferAttribute(q, i).normalize(); let h = 0, c = 0.86; const e = n[((Math.floor((Math.atan2(v.z, v.x) / 6.2832 + 0.5) * 255) & 255) + (Math.floor((v.y * 0.5 + 0.5) * 255) & 255) * 256)]; const mare = sm(0.52, 0.66, 0.5 + 0.28 * Math.sin(v.x * 3.1 + 1) * Math.sin(v.y * 2.7 + 2) + 0.24 * Math.sin(v.z * 3.7 + v.x * 2) * Math.sin(v.y * 4.1) + (e - 0.5) * 0.35); c -= mare * 0.26; h -= mare * 0.006;
      for (const k of craters) { const d = v.distanceTo(k.c) / k.R; if (d > 1.7) continue; if (d < 1) { h -= (1 - d * d) * k.R * 0.22; c -= 0.13 * (1 - d * d); } const rim = Math.exp(-Math.pow((d - 1) / 0.16, 2)); h += rim * k.R * 0.09; c += rim * 0.16; if (d > 1) c += 0.05 * (1.7 - d) * (0.5 + 0.5 * Math.sin(Math.atan2(v.y - k.c.y, v.x - k.c.x) * 11)); }
      c += (e - 0.5) * 0.13; if (stamp && v.z > 0) { const d = figure(v.x, v.y), inn = sm(0.012, -0.012, d); c = c * (1 - inn * 0.8 * stamp) + 0.1 * Math.exp(-Math.pow(d / 0.02, 2)); h -= inn * 0.03 * stamp; }
      v.multiplyScalar(1 + h); q.setXYZ(i, v.x, v.y, v.z); col.set([c, c * 0.985, c * 0.95], i * 3);
    }
    geo.setAttribute("color", new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals(); g.add(body);
    const mat = new THREE.ShaderMaterial({ vertexColors: true, fog: false, uniforms: { uTint: { value: new THREE.Color(p.tint ?? "#f4f1ff") }, uSun: { value: new THREE.Vector3(...((p.sun ?? [-0.45, 0.5, 0.75]) as V3)).normalize() }, uDir: { value: new THREE.Vector3(...((p.dir ?? [0, -1, 0.4]) as V3)).normalize() }, uHeat: { value: 0 }, uGlow: { value: 1 }, uCrack: { value: 0 }, uT: { value: 0 }, uFill: { value: new THREE.Color(p.fill ?? "#4a5aa8") } },
      vertexShader: "varying vec3 vC, vN, vL, vD; void main() { vC = color; vL = position; vN = normalize(mat3(modelMatrix) * normal); vec4 w = modelMatrix * vec4(position, 1.0); vD = normalize(w.xyz - (modelMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz); gl_Position = projectionMatrix * viewMatrix * w; }",
      fragmentShader: `precision highp float; uniform vec3 uTint, uSun, uDir, uFill; uniform float uHeat, uGlow, uCrack, uT; varying vec3 vC, vN, vL, vD;
        float h31(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
        float vn(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h31(i), h31(i + vec3(1,0,0)), f.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), f.x), f.y), mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), f.x), mix(h31(i + vec3(0,1,1)), h31(i + vec3(1,1,1)), f.x), f.y), f.z); }
        float fbm(vec3 p) { return vn(p) * 0.55 + vn(p * 2.03 + 7.1) * 0.29 + vn(p * 4.1 + 3.7) * 0.16; }
        // small craters for when it is seen from right underneath: one bowl per cell, cut by the surface
        float pit(vec3 p) { vec3 i = floor(p), o = vec3(h31(i), h31(i + 17.0), h31(i + 31.0)) - 0.5; float R = 0.12 + 0.2 * h31(i + 47.0), d = length(fract(p) - 0.5 - o * 0.3) / R; return (d < 1.0 ? (d * d - 1.0) * R : 0.0) + R * 0.3 * exp(-pow((d - 1.0) / 0.22, 2.0)); }
        float relief(vec3 p) { return pit(p * 7.0) / 7.0 + pit(p * 15.0 + 3.0) / 15.0 + pit(p * 31.0 + 9.0) / 31.0 + fbm(p * 18.0) * 0.012; }
        void main() { vec3 n = normalize(vN); float h0 = relief(vL); vec3 gr = (vec3(relief(vL + vec3(0.003, 0.0, 0.0)), relief(vL + vec3(0.0, 0.003, 0.0)), relief(vL + vec3(0.0, 0.0, 0.003))) - h0) / 0.003; n = normalize(n - 0.6 * (gr - dot(gr, n) * n)); float s = max(0.0, dot(n, uSun)); float fine = (0.86 + 0.28 * fbm(vL * 26.0)) * (1.0 + clamp(h0 * 14.0, -0.34, 0.12)); vec3 c = uTint * vC * fine * (s * 1.15 + 0.06) * uGlow + uTint * vC * uFill * 0.55 * fine;
          float front = smoothstep(0.15, 0.95, dot(vD, uDir)); float fl = fbm(vL * 5.0 + uDir * uT * -0.12); c += (vec3(1.2, 0.24, 0.03) * front * (0.25 + 1.2 * fl) + vec3(1.2, 0.6, 0.14) * pow(front, 4.0) * fl) * uHeat;
          float under = smoothstep(-0.1, -0.95, vL.y), n0 = abs(fbm(vL * 5.2 + 2.0) - 0.5) + 0.35 * abs(fbm(vL * 13.0) - 0.5), wd = 0.03 * uCrack * (0.25 + under), cr = 1.0 - smoothstep(wd * 0.35, wd + 0.001, n0), hu = fbm(vL * 2.0 + uT * 0.01); vec3 tri = mix(vec3(2.4, 0.75, 0.15), mix(vec3(0.35, 1.3, 2.4), vec3(1.4, 0.7, 2.6), smoothstep(0.5, 0.56, hu)), smoothstep(0.44, 0.5, hu)); c = mix(c, tri * (0.8 + 0.3 * sin(uT * 0.5 + vL.x * 9.0)), cr * step(0.01, uCrack) * (0.35 + 0.65 * under)); c += tri * 0.1 * uCrack * under * (1.0 - smoothstep(0.0, 0.14, n0));
          gl_FragColor = vec4(c, 1.0); }` });
    const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; body.add(m);
    const halos = [[1.5, 0.75, 2.2], [3.2, 0.32, 2.6]].map(([k, a, e]) => { const h = new THREE.Mesh(new THREE.PlaneGeometry(2 * k, 2 * k), glowQuad(p.haloColor ?? "#9db8ff", a, e)); h.renderOrder = -1; h.frustumCulled = false; g.add(h); return h; });
    const flame = shader(`uniform float uT; uniform vec3 uDir; varying float vN, vB; varying vec3 vNo, vVi; void main() { vec3 p = position; float back = -dot(normalize(p), uDir); vB = back; float n = fbm(p * 2.6 + uDir * uT * 0.16); vN = n; p *= 1.004 + (0.02 + 0.09 * smoothstep(-0.7, 0.2, back)) * n; p -= uDir * smoothstep(-0.2, 1.0, back) * (0.5 + 2.6 * n); vec4 mv = modelViewMatrix * vec4(p, 1.0); vVi = -mv.xyz; vNo = normalMatrix * normal; gl_Position = projectionMatrix * mv; }`,
      `uniform float uK; varying float vN, vB; varying vec3 vNo, vVi; void main() { float f = 1.0 - abs(dot(normalize(vNo), normalize(vVi))); float a = smoothstep(0.36, 0.66, vN) * smoothstep(1.05, 0.0, vB) * smoothstep(-1.05, -0.3, vB + f * 0.7) * (0.25 + f); gl_FragColor = vec4(mix(vec3(1.25, 0.16, 0.02), vec3(1.5, 0.55, 0.1), smoothstep(0.45, 0.8, vN)) * uK, a); }`, { uT: { value: 0 }, uDir: { value: mat.uniforms.uDir.value }, uK: { value: 0 } });
    const fm = new THREE.Mesh(new THREE.SphereGeometry(1, 72, 48), flame); fm.frustumCulled = false; fm.renderOrder = 3; g.add(fm);
    const l = new THREE.PointLight(p.lightColor ?? "#cfdcff", 0, 0, 0.6); g.add(l);
    return { object: g, update: (f, camera) => {
      vec(keys, "pos", f, [0, 60, -120], g.position); const R = num(keys, "size", f, 20), heat = num(keys, "heat", f, 0), glow = num(keys, "glow", f, 1); body.scale.setScalar(R); body.rotation.set((num(keys, "tilt", f, 0) * Math.PI) / 180, (num(keys, "turn", f, 0) * Math.PI) / 180, (num(keys, "roll", f, 0) * Math.PI) / 180, "ZYX");
      mat.uniforms.uHeat.value = heat; mat.uniforms.uGlow.value = glow * (1 - 0.55 * heat); mat.uniforms.uCrack.value = num(keys, "crack", f, 0); mat.uniforms.uT.value = f; flame.uniforms.uT.value = f; flame.uniforms.uK.value = heat; fm.visible = heat > 0.02; fm.scale.setScalar(R);
      for (const h of halos) { h.scale.setScalar(R); h.quaternion.copy(camera.quaternion); (h.material as THREE.ShaderMaterial).uniforms.uK.value = glow * (1 - heat * 0.75) * (p.halo ?? 1); }
      l.position.set(0, -R * 1.2, R * 0.6); l.intensity = (p.light ?? 0) * glow;
    } };
  });

  // ---------------------------------------------------------------- skyGiant
  // keys: [{ f, pos (feet), scale, lean, head (deg down), tilt, turn, R, L (hands, body 100 tall facing +Z), pinchR, pinchL, chest }], faces: [{ f, v }], talk: [[f0, f1]], blink (true), dirR/dirL, handSize (6.4)
  vfx.add("skyGiant", (p, seed) => {
    const keys = (p.keys ?? [{ f: 0, pos: [0, -30, -160] }]) as K[], g = new THREE.Group(), up = new THREE.Group(), mat = nightMat(p.rim ?? 1.25, p.haze ?? "#2a2a5c", p.hazeTop ?? 10), wm = wispMat(), arms = [new Limb(30, 16), new Limb(30, 16)], hands = [new Hand(mat, 1, 1.55), new Hand(mat, -1, 1.55)]; mat.uniforms.uRim.value.set(p.rimColor ?? "#ff9a6a");
    const solid = (geo: THREE.BufferGeometry, wisp = true) => { const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; if (wisp) { const w = new THREE.Mesh(geo, wm); w.frustumCulled = false; w.renderOrder = 2; m.add(w); } return m; };
    const kick: THREE.Group[] = [];
    // a heavy body: hips, belly, a chest wider than any house, no neck
    const prof: [number, number][] = [[17, 0], [18, 10], [19, 24], [21, 38], [24, 50], [26, 60], [24.5, 68], [17, 74], [9, 77], [5, 78]], torso = new THREE.LatheGeometry(new THREE.SplineCurve(prof.map(([r, y]) => new THREE.Vector2(r, y))).getPoints(48), 56), q = torso.getAttribute("position");
    for (let i = 0; i < q.count; i++) { const x = q.getX(i), y = q.getY(i), z = q.getZ(i), chest = Math.exp(-Math.pow((y - 58) / 9, 2)), belly = Math.exp(-Math.pow((y - 32) / 15, 2)); q.setXYZ(i, x * 1.08, y, z * 0.66 + (z > 0 ? chest * 3.6 * (0.6 + 0.4 * Math.cos((x / 12) * 3.14)) + belly * 5 : 0)); } torso.computeVertexNormals(); up.add(solid(torso));
    if (p.legs) for (const s of [-1, 1]) { // only when he leaves the ground: two short legs that kick
      const leg = new THREE.Group(), th = new THREE.CapsuleGeometry(8.4, 20, 10, 24), ft = new THREE.SphereGeometry(8.6, 24, 16); th.translate(0, -13, 0); ft.scale(1, 0.62, 1.45); ft.translate(0, -30, 3.4); leg.add(solid(th), solid(ft)); leg.position.set(s * 9.6, 5, 0); up.add(leg); kick.push(leg);
    }
    const neck = new THREE.Group(), head = new THREE.Group(); neck.position.set(0, 74, 3); neck.add(head); up.add(neck);
    const skull = new THREE.SphereGeometry(1, 64, 48), k = skull.getAttribute("position"), hp = (x: number, y: number, z: number): V3 => { const jaw = 1 + 0.2 * Math.max(0, -y) - 0.1 * Math.max(0, y); const sq = (a: number) => Math.sign(a) * Math.pow(Math.abs(a), 0.86); return [sq(x) * 12.4 * jaw, sq(y) * 11.6 + 10.5, sq(z) * 10.4 * (1 - 0.06 * Math.max(0, y))]; };
    for (let i = 0; i < k.count; i++) k.setXYZ(i, ...hp(k.getX(i), k.getY(i), k.getZ(i))); skull.computeVertexNormals(); head.add(solid(skull));
    for (const s of [-1, 1]) { const e = new THREE.SphereGeometry(2.6, 20, 14); e.scale(0.6, 1, 0.8); e.translate(s * 13.2, 11, 0); head.add(solid(e, false)); }
    // his crown is weather: a ring of clouds round the head, lit from below
    const r = rng(seed + 5), cloudM = new THREE.MeshStandardMaterial({ color: "#8a78b8", roughness: 1, emissive: "#3a2a68", emissiveIntensity: 0.9, fog: false }), crown = new THREE.Group(); head.add(crown); if (p.crown !== false) for (let i = 0; i < 64; i++) { const a = (i / 32) * 6.283 + (i > 31 ? 0.1 : 0), up2 = i > 31 ? 1 : 0, o = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 2), cloudM); const front = Math.max(0, Math.sin(a)), k0 = (1 - 0.34 * front) * (up2 ? 0.82 : 1); o.position.set(Math.cos(a) * (up2 ? 9.5 + r() * 2.5 : 12.4 + r() * 2.2), 21.6 + (r() - 0.5) * 2 + front * 1.7 + up2 * (2.2 + r() * 1.6), Math.sin(a) * (up2 ? 7.5 + r() * 2 : 10.4 + r() * 1.8)); o.scale.set((2.4 + r() * 2.2) * k0, (1.7 + r() * 1.9) * k0, (2.2 + r() * 2) * k0); crown.add(o); }
    // the face lies on the front of the head
    const fg = new THREE.PlaneGeometry(2, 2, 40, 40), fp = fg.getAttribute("position"), v = new THREE.Vector3(); for (let i = 0; i < fp.count; i++) { const x = fp.getX(i) * 0.86, y = fp.getY(i) * 0.9 - 0.04, z = Math.sqrt(Math.max(0.02, 1 - Math.min(0.98, x * x * 0.9 + y * y * 0.8))); v.set(x, y, z).normalize(); const o = hp(v.x, v.y, v.z); fp.setXYZ(i, o[0] * 1.012, 10.5 + (o[1] - 10.5) * 1.012, o[2] * 1.03 + 0.12); } fg.computeVertexNormals();
    const faceM = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, fog: false, color: new THREE.Color().setScalar(p.gaze ?? 1.15) }), face = new THREE.Mesh(fg, faceM); face.renderOrder = 4; face.frustumCulled = false; head.add(face);
    for (const a of arms) up.add(solid(a.geo)); for (const h of hands) up.add(...h.parts); g.add(up); const A = new THREE.Vector3();
    return { object: g, update: (f) => {
      vec(keys, "pos", f, [0, -30, -160], g.position); const t = f / 30, br = num(keys, "chest", f, 0) + Math.sin(t * 1.4) * 0.04; g.scale.setScalar(num(keys, "scale", f, 1)); g.rotation.set((num(keys, "fall", f, 0) * Math.PI) / 180, (num(keys, "turn", f, p.yaw ?? 0) * Math.PI) / 180, (num(keys, "spin", f, 0) * Math.PI) / 180);
      up.rotation.x = ((num(keys, "lean", f, 0) + Math.sin(t * 0.9) * 0.6) * Math.PI) / 180; neck.rotation.set((num(keys, "head", f, 0) * Math.PI) / 180, (num(keys, "yawHead", f, 0) * Math.PI) / 180, (num(keys, "tilt", f, 0) * Math.PI) / 180); up.scale.set(1 + br * 0.1, 1 + br * 0.03, 1 + br * 0.14); crown.rotation.y = Math.sin(f * 0.02) * 0.05; kick.forEach((l, i) => l.rotation.set(-0.35 + Math.sin(f * 0.55 + i * 3.14) * 0.6, 0, (i ? 1 : -1) * 0.16));
      const fr = Math.floor(f), say = ((p.talk ?? []) as [number, number][]).find(([a, b]) => fr >= a && fr < b), open = say ? [2, 1, 3, 1][Math.floor((fr - say[0]) / 3) % 4] : 0, blink = p.blink !== false && (fr + 31) % 96 < 4;
      const tex = giantFace(step(p.faces, fr, "bored"), open, blink); if (faceM.map !== tex) { faceM.map = tex; faceM.needsUpdate = true; }
      mat.uniforms.uT.value = wm.uniforms.uT.value = f; wm.uniforms.uOut.value = p.wisp ?? 1.7; wm.uniforms.uK.value = p.wispK ?? 0.5; mat.uniforms.uTop.value = p.hazeTop ?? 10;
      for (const [i, n] of [[0, "R"], [1, "L"]] as const) { // his right hand is on the viewer's left
        const sd = i ? 1 : -1, H = vec(keys, n, f, [sd * 33, 18 + Math.sin(t * 0.8 + i) * 0.8, 8], A).clone(), S0 = new THREE.Vector3(sd * 24, 64, 1), mid = S0.clone().lerp(H, 0.5).add(new THREE.Vector3(sd * 9, -4, -3)), pin = num(keys, "pinch" + n, f, 0.15), fore = H.clone().sub(mid).normalize();
        arms[i].set([S0.clone().add(new THREE.Vector3(-sd * 9, 1, 0)), S0, mid, H.clone(), H.clone().addScaledVector(fore, 3)], (u) => 9.2 - 4.6 * u + Math.sin(u * 8 + 1) * 0.5);
        const dk = vec(keys, "dir" + n, f, [0, 0, 0], new THREE.Vector3()), dir = dk.lengthSq() > 0.01 ? dk : fore.clone().lerp(new THREE.Vector3(0, -0.4, 0.5), 0.35), lk = vec(keys, "palm" + n, f, [-sd * 0.8, -0.25, 0.55], new THREE.Vector3()); hands[i].set(H, dir, lk, p.handSize ?? 6.4, pin);
      }
    } };
  });

  // ---------------------------------------------------------------- bits: solid pieces that fly off. pos, at, count (18), colors, speed (0.5), size (0.35), up (0.6), floor (0), dir [x, y, z] main push
  vfx.add("bits", (p, seed) => {
    const g = new THREE.Group(), r = rng(seed), at = p.at ?? 0, o = (p.pos ?? [0, 1, 0]) as V3, C = (p.colors ?? ["#8a7a6a"]) as string[], G = p.gravity ?? 0.035, push = (p.dir ?? [0, 0, 0]) as V3, floor = p.floor ?? 0;
    const M = C.map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85 })), L = Array.from({ length: p.count ?? 18 }, (_, i) => { const s = (p.size ?? 0.35) * (0.4 + r()), a = r() * 6.283, sp = (p.speed ?? 0.5) * (0.35 + r()), m = new THREE.Mesh(new THREE.BoxGeometry(s, s * (0.4 + r() * 0.5), s * (0.6 + r() * 0.6)), M[i % M.length]); m.castShadow = true; g.add(m); return { m, s, vx: Math.cos(a) * sp + push[0], vz: Math.sin(a) * sp + push[2], vy: (p.up ?? 0.6) * (0.4 + r()) + push[1], rx: (r() - 0.5) * 0.7, rz: (r() - 0.5) * 0.7 }; });
    return { object: g, update: (f) => { const d = f - at; g.visible = d >= 0; if (d < 0) return; for (const b of L) { const y0 = o[1], land = (b.vy + Math.sqrt(b.vy * b.vy + 2 * G * Math.max(0, y0 - floor - b.s * 0.3))) / G, t = Math.min(d, land), e = d > land ? 1 - Math.exp(-(d - land) / 5) : 0; b.m.position.set(o[0] + b.vx * (t + e * 4), Math.max(floor + b.s * 0.25, y0 + b.vy * t - 0.5 * G * t * t), o[2] + b.vz * (t + e * 4)); b.m.rotation.set(b.rx * t, 0, b.rz * t); } } };
  });

  // ---------------------------------------------------------------- crack: the ground splits from pos [x, z]. at (0), dur (14), size (14 studs), color of the light inside ("#9ab8ff"), glow (1), n (9 branches)
  vfx.add("crack", (p, seed) => {
    const g = new THREE.Group(), r = rng(seed + 3), S = p.size ?? 14, n = p.n ?? 9, o = (p.pos ?? [0, 0]) as number[], v: number[] = [], uv: number[] = [], w0 = p.width ?? 0.3; g.position.set(o[0], 0.13, o[o.length - 1]);
    const branch = (x: number, z: number, a: number, len: number, w: number, t0: number, deep: number) => { let px = x, pz = z; const N = Math.max(4, Math.round(len / 1.1)); for (let i = 0; i < N; i++) { const t = i / N, a2 = a + (r() - 0.5) * 1.1, l = len / N, qx = px + Math.cos(a2) * l, qz = pz + Math.sin(a2) * l, W = w * (1 - t) + 0.03, W2 = w * (1 - (i + 1) / N) + 0.02, nx = -Math.sin(a2), nz = Math.cos(a2), T = t0 + t * len / S, T2 = t0 + (i + 1) / N * len / S; v.push(px - nx * W, 0, pz - nz * W, px + nx * W, 0, pz + nz * W, qx + nx * W2, 0, qz + nz * W2, px - nx * W, 0, pz - nz * W, qx + nx * W2, 0, qz + nz * W2, qx - nx * W2, 0, qz - nz * W2); uv.push(0, T, 1, T, 1, T2, 0, T, 1, T2, 0, T2); if (deep && i > 0 && r() < 0.55) branch(qx, qz, a2 + (r() < 0.5 ? -1 : 1) * (0.5 + r() * 0.6), len * (0.25 + r() * 0.25) * (1 - t), W2 * 0.75, T2, deep - 1); px = qx; pz = qz; } };
    for (let i = 0; i < n; i++) branch(0, 0, (i / n) * 6.283 + r() * 0.4, S * (0.6 + r() * 0.5), w0, 0, 2);
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    const m = shader("varying vec2 q; void main() { q = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }", "uniform float uU, uK; uniform vec3 uC; varying vec2 q; void main() { if (q.y > uU) discard; float x = abs(q.x - 0.5) * 2.0, head = smoothstep(0.35, 0.0, uU - q.y); float hot = pow(max(0.0, 1.0 - x), 1.4); vec3 c = mix(vec3(0.02, 0.014, 0.03), uC * (0.7 + head * 1.2), smoothstep(0.0, 0.5, hot)); c += (uC + 0.35) * pow(hot, 3.0) * 2.2 * uK; gl_FragColor = vec4(c, 1.0); }", { uU: { value: 0 }, uK: { value: 1 }, uC: { value: new THREE.Color(p.color ?? "#9ab8ff") } }, { blending: THREE.NormalBlending, transparent: true, depthWrite: false }), o3 = new THREE.Mesh(geo, m); o3.renderOrder = 2; o3.frustumCulled = false; g.add(o3);
    return { object: g, update: (f) => { const d = f - (p.at ?? 0), u = clamp01(d / (p.dur ?? 14)); g.visible = d >= 0; m.uniforms.uU.value = (1 - Math.pow(1 - u, 2.2)) * 1.9; m.uniforms.uK.value = (p.glow ?? 1) * (0.35 + 1.3 * Math.exp(-Math.max(0, d) / 16)); } };
  });

  // ---------------------------------------------------------------- comet: fire, ice and lightning wound round a path. points, start, dur, radius of the spiral (6), turns (3), width (1), tail (0.6), light
  vfx.add("comet", (p, seed) => {
    const g = new THREE.Group(), pts = (p.points as V3[]).map((q) => new THREE.Vector3(...q)), c = new THREE.CatmullRomCurve3(pts, false, "centripetal"), R = p.radius ?? 6, start = p.start ?? 0, dur = p.dur ?? 20, turns = p.turns ?? 3, W = p.width ?? 1, tail = p.tail ?? 0.6, N = 120, kinds = ["fire", "ice", "bolt"];
    const T = new THREE.Vector3(), X = new THREE.Vector3(), Y = new THREE.Vector3(), P = new THREE.Vector3(), mats: THREE.ShaderMaterial[] = [];
    const point = (u: number, k: number, wob: number, o: THREE.Vector3) => { c.getPoint(clamp01(u), P); c.getTangent(clamp01(u), T); X.crossVectors(T, new THREE.Vector3(0.1, 0.3, 1)).normalize(); Y.crossVectors(T, X); const a = u * turns * 6.283 + (k / 3) * 6.283, q = R * (0.35 + 0.65 * Math.sin(Math.PI * clamp01(u * 0.9 + 0.08))) * (1 + wob); return o.copy(P).addScaledVector(X, Math.cos(a) * q).addScaledVector(Y, Math.sin(a) * q); };
    kinds.forEach((kind, k) => { for (let s = 0; s < 5; s++) { const wide = s === 0, line: THREE.Vector3[] = []; for (let i = 0; i <= N; i++) line.push(point(i / N, k, wide ? 0 : (hash01(s * 31 + (kind === "bolt" ? i : Math.floor(i / 9)), seed + k) - 0.5) * (kind === "bolt" ? 0.5 : 0.35), new THREE.Vector3()).clone()); const tube = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(line), N * 2, W * (wide ? 1.5 : 0.16 + 0.14 * hash01(s, k)), wide ? 10 : 5); const m = shader("varying vec2 q; varying vec3 vNo, vVi; void main() { q = uv; vec4 mv = modelViewMatrix * vec4(position, 1.0); vVi = -mv.xyz; vNo = normalMatrix * normal; gl_Position = projectionMatrix * mv; }", `uniform float uH, uT, uTail, uW; uniform vec3 uCore, uGlow; varying vec2 q; varying vec3 vNo, vVi; void main() { float d = uH - q.x; if (d < 0.0 || d > uTail) discard; float f = abs(dot(normalize(vNo), normalize(vVi))), k = pow(1.0 - d / uTail, 1.2), n = fbm(vec3(q.x * 60.0 - uT * 0.5, q.y * 4.0, 1.0)); float a = uW > 0.5 ? pow(f, 1.6) * k * smoothstep(0.25, 0.7, n + 0.2 * k) * 0.8 : k; gl_FragColor = vec4(mix(uGlow, uCore, uW > 0.5 ? n * k * 0.6 : 0.45) * 1.15, a); }`, { uH: { value: 0 }, uT: { value: 0 }, uTail: { value: tail }, uW: { value: wide ? 1 : 0 }, uCore: { value: new THREE.Color(ELEMENT[kind].core) }, uGlow: { value: new THREE.Color(ELEMENT[kind].glow) } }); mats.push(m); const o = new THREE.Mesh(tube, m); o.frustumCulled = false; o.renderOrder = 4; g.add(o); } });
    const l = new THREE.PointLight("#ffd8ff", 0, 120, 1.1); g.add(l);
    return { object: g, update: (f) => { const d = f - start, h = d / dur; g.visible = d >= 0 && h < 1 + tail + 0.05; if (!g.visible) return; for (const m of mats) { m.uniforms.uH.value = h; m.uniforms.uT.value = f; } c.getPoint(clamp01(h), l.position); l.intensity = (p.light ?? 40) * clamp01(1.5 - h); } };
  });
};
