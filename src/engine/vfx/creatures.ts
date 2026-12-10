// Creatures (10/12, second batch): giant spider, slime, bats and glowing eyes in the dark. Stateless like every effect:
// what they show at frame f depends only on f, the parameters and the seed.
import * as THREE from "three";
import { rng } from "../core/rng";
import type { Registry } from "../core/registry";
import type { VfxBuilder } from "./index";

type V3 = [number, number, number];
const m = (color: string, rough = 0.6, extra: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({ color, roughness: rough, ...extra });
const glow = (color: string, k = 1.1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k) });
const mesh = (g: THREE.BufferGeometry, mat: THREE.Material, p: V3 = [0, 0, 0]) => {
  const o = new THREE.Mesh(g, mat);
  o.position.set(...p); o.castShadow = true; o.receiveShadow = true;
  return o;
};

export const addCreatures = (vfx: Registry<VfxBuilder>) => {
  /** giant spider: `pos` (feet on the ground), `size` (1 = about 4 studs across the legs), `yaw` degrees (0 faces +Z),
   *  `walk` studs per frame along its facing, `color`, `eyes` */
  vfx.add("spider", (p) => {
    const s = p.size ?? 1, root = new THREE.Group(), body = new THREE.Group();
    const skin = m(p.color ?? "#2a2228", 0.7), eye = glow(p.eyes ?? "#ff3030");
    root.add(body);
    const abd = mesh(new THREE.SphereGeometry(0.9, 16, 12), skin, [0, 0, -1.0]); abd.scale.set(1, 0.8, 1.2); body.add(abd);
    body.add(mesh(new THREE.SphereGeometry(0.55, 14, 10), skin, [0, -0.05, 0.25]));
    const mark = mesh(new THREE.SphereGeometry(0.3, 10, 8), m("#c81e2e", 0.5), [0, 0.62, -1.1]); mark.scale.set(0.8, 0.3, 1); body.add(mark);
    for (const [x, y] of [[-0.18, 0.15], [0.18, 0.15], [-0.32, 0.05], [0.32, 0.05]]) body.add(mesh(new THREE.SphereGeometry(0.08, 8, 6), eye, [x, y, 0.72]));
    for (const sx of [-1, 1]) body.add(mesh(new THREE.ConeGeometry(0.07, 0.35, 6), m("#e8e0d0"), [sx * 0.15, -0.35, 0.7]));
    const legs: { hip: THREE.Group; knee: THREE.Group; ph: number; sx: number }[] = [];
    const seg = new THREE.CylinderGeometry(0.07, 0.09, 1.4, 6);
    for (let i = 0; i < 8; i++) {
      const sx = i < 4 ? 1 : -1, k = i % 4;
      const hip = new THREE.Group(); hip.position.set(sx * 0.35, 0, 0.35 - k * 0.3); hip.rotation.y = sx * (0.9 - k * 0.55) - (sx < 0 ? Math.PI : 0);
      const up = new THREE.Group(); up.rotation.z = 0.7; hip.add(up);
      const a = mesh(seg, skin, [0.7, 0, 0]); a.rotation.z = Math.PI / 2; up.add(a);
      const knee = new THREE.Group(); knee.position.x = 1.4; knee.rotation.z = -1.9; up.add(knee);
      const b = mesh(new THREE.CylinderGeometry(0.04, 0.07, 1.7, 6), skin, [0.85, 0, 0]); b.rotation.z = Math.PI / 2; knee.add(b);
      body.add(hip);
      legs.push({ hip, knee, ph: (k % 2 ? Math.PI : 0) + (sx > 0 ? 0 : Math.PI), sx });
    }
    root.scale.setScalar(s);
    const yaw = THREE.MathUtils.degToRad(p.yaw ?? 0), [x0, y0, z0] = (p.pos ?? [0, 0, 0]) as V3, walk = p.walk ?? 0;
    root.rotation.y = yaw;
    const base = legs.map((l) => l.hip.rotation.y);
    return {
      object: root,
      update: (f) => {
        const d = walk * f, speed = walk ? 0.45 : 0.12;
        root.position.set(x0 + Math.sin(yaw) * d, y0 + 1.15 * s, z0 + Math.cos(yaw) * d);
        body.position.y = Math.sin(f * speed * 2) * 0.05;
        legs.forEach((l, i) => {
          const w = Math.sin(f * speed + l.ph);
          l.hip.rotation.y = base[i] + w * 0.25;
          l.knee.rotation.z = -1.9 + Math.max(0, w) * 0.35;
        });
      },
    };
  });

  /** slime: a wobbling see-through blob with eyes; `pos`, `size` (1 = 3 studs wide), `color`, `hop` (hops in place) */
  vfx.add("slime", (p) => {
    const s = p.size ?? 1, root = new THREE.Group(), blob = new THREE.Group();
    const color = p.color ?? "#6ae05a";
    const gel = new THREE.MeshStandardMaterial({ color, roughness: 0.15, metalness: 0, transparent: true, opacity: 0.78, emissive: color, emissiveIntensity: 0.15 });
    const b = mesh(new THREE.SphereGeometry(1.5, 28, 18, 0, Math.PI * 2, 0, Math.PI * 0.62), gel); b.scale.y = 1.0; blob.add(b);
    const core = mesh(new THREE.SphereGeometry(0.5, 12, 8), new THREE.MeshStandardMaterial({ color: new THREE.Color(color).multiplyScalar(0.6), roughness: 0.4 }), [0.2, 0.5, -0.2]); blob.add(core);
    for (const sx of [-1, 1]) {
      blob.add(mesh(new THREE.SphereGeometry(0.3, 14, 10), m("#ffffff", 0.3), [sx * 0.45, 0.85, 1.05]));
      blob.add(mesh(new THREE.SphereGeometry(0.15, 10, 8), m("#101014", 0.3), [sx * 0.47, 0.85, 1.3]));
    }
    blob.position.y = -0.55;
    root.add(blob);
    root.scale.setScalar(s);
    const [x0, y0, z0] = (p.pos ?? [0, 0, 0]) as V3, hop = p.hop ?? true;
    return {
      object: root,
      update: (f) => {
        const w = Math.sin(f * 0.22);
        const up = hop ? Math.max(0, Math.sin(f * 0.11)) * 1.2 : 0;
        blob.scale.set(1 - w * 0.08, 1 + w * 0.12, 1 - w * 0.08);
        root.position.set(x0, y0 + up * s, z0);
      },
    };
  });

  /** bats: `count` (8), flying round `centre` within `radius` (6) at `height` (+-1.5), `size` (1 = 1.4 studs wingspan), `color` */
  vfx.add("bats", (p, seed) => {
    const n = p.count ?? 8, R = p.radius ?? 6, s = p.size ?? 1, [cx, cy, cz] = (p.centre ?? [0, 8, -4]) as V3;
    const mat = new THREE.MeshStandardMaterial({ color: p.color ?? "#1a1620", roughness: 0.8, side: THREE.DoubleSide });
    const wingShape = new THREE.Shape(); wingShape.moveTo(0, 0); wingShape.lineTo(0.7, 0.25); wingShape.lineTo(0.62, -0.05); wingShape.lineTo(0.42, 0.02); wingShape.lineTo(0.3, -0.12); wingShape.lineTo(0, -0.08);
    const wingG = new THREE.ShapeGeometry(wingShape), r = rng(seed + 77), root = new THREE.Group();
    const bats = Array.from({ length: n }, () => {
      const g = new THREE.Group(), wings: THREE.Mesh[] = [];
      g.add(mesh(new THREE.SphereGeometry(0.14, 8, 6), mat));
      for (const sx of [-1, 1]) { const w = mesh(wingG, mat); w.scale.x = sx; g.add(w); wings.push(w); }
      for (const sx of [-1, 1]) g.add(mesh(new THREE.ConeGeometry(0.04, 0.12, 4), mat, [sx * 0.07, 0.16, 0.02]));
      g.scale.setScalar(s); root.add(g);
      return { g, wings, r: R * (0.5 + r() * 0.5), ph: r() * Math.PI * 2, sp: (0.025 + r() * 0.02) * (r() < 0.3 ? -1 : 1), h: (r() - 0.5) * 3, fl: 0.6 + r() * 0.3 };
    });
    return {
      object: root,
      update: (f) => {
        for (const b of bats) {
          const a = b.ph + f * b.sp;
          b.g.position.set(cx + Math.cos(a) * b.r, cy + b.h + Math.sin(f * 0.07 + b.ph) * 0.6, cz + Math.sin(a) * b.r);
          b.g.rotation.y = -a + (b.sp > 0 ? 0 : Math.PI);
          const flap = Math.sin(f * b.fl) * 0.9;
          b.wings[0].rotation.y = -flap; b.wings[1].rotation.y = flap;
        }
      },
    };
  });

  /** eyes in the dark: `count` pairs (6) inside `box` [w, h, d] around `centre`, `color`; they blink at random */
  vfx.add("eyes", (p, seed) => {
    const n = p.count ?? 6, [w, h, d] = (p.box ?? [20, 4, 4]) as V3, [cx, cy, cz] = (p.centre ?? [0, 3, -15]) as V3;
    const mat = glow(p.color ?? "#ffe040", 1.3), r = rng(seed + 5), root = new THREE.Group();
    const pairs = Array.from({ length: n }, () => {
      const g = new THREE.Group();
      for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.12, 10, 6), mat); e.position.x = sx * 0.22; e.scale.set(1.3, 0.7, 0.4); g.add(e); }
      g.position.set(cx + (r() - 0.5) * w, cy + (r() - 0.5) * h, cz + (r() - 0.5) * d);
      root.add(g);
      return { g, every: 50 + Math.floor(r() * 60), off: Math.floor(r() * 50) };
    });
    return { object: root, update: (f) => { for (const e of pairs) e.g.scale.y = (f + e.off) % e.every < 4 ? 0.1 : 1; } };
  });
};
