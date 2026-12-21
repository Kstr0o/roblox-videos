// Power-academy effects (14/12): magic circles, lightning bolts, auras, impact bursts, a screen flash and the ranking bell.
// Like every effect, each one is a pure function of (frame, seed): nothing is integrated or remembered.
import * as THREE from "three";
import type { Registry } from "../core/registry";
import { hash01, rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import { labelTexture } from "../avatar/outfits";
import type { VfxBuilder } from "./index";

const hdr = (hex: string, k: number) => new THREE.Color(hex).multiplyScalar(k);
const v3 = (a: number[] | undefined, d: [number, number, number]) => new THREE.Vector3(...((a ?? d) as [number, number, number]));
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.05));

const circleTextures = new Map<number, THREE.Texture>();
/** a rune circle drawn in white on transparent: rings, ticks, a star polygon and small glyphs */
export const circleTexture = (variant: number) => {
  let t = circleTextures.get(variant);
  if (t) return t;
  const S = 1024, c = document.createElement("canvas"); c.width = c.height = S;
  const g = c.getContext("2d")!, r = rng(900 + variant * 31), R = S / 2;
  g.translate(R, R); g.strokeStyle = "#fff"; g.fillStyle = "#fff"; g.lineCap = "round";
  const ring = (rad: number, w: number) => { g.lineWidth = w; g.beginPath(); g.arc(0, 0, rad * R, 0, Math.PI * 2); g.stroke(); };
  if (variant % 2 === 0) {
    ring(0.96, 10); ring(0.86, 4); ring(0.6, 5);
    for (let k = 0; k < 48; k++) { const a = (k / 48) * Math.PI * 2, r0 = k % 4 ? 0.89 : 0.87, r1 = 0.94; g.lineWidth = k % 4 ? 3 : 7; g.beginPath(); g.moveTo(Math.cos(a) * r0 * R, Math.sin(a) * r0 * R); g.lineTo(Math.cos(a) * r1 * R, Math.sin(a) * r1 * R); g.stroke(); }
    for (let k = 0; k < 12; k++) {   // glyphs between the rings
      const a = (k / 12) * Math.PI * 2; g.save(); g.rotate(a); g.translate(0, -0.73 * R); g.lineWidth = 6;
      g.beginPath(); const n = 3 + Math.floor(r() * 3); for (let q = 0; q < n; q++) g.lineTo((r() - 0.5) * 0.11 * R, (r() - 0.5) * 0.13 * R); if (r() < 0.5) g.closePath(); g.stroke();
      if (r() < 0.6) { g.beginPath(); g.arc((r() - 0.5) * 0.06 * R, (r() - 0.5) * 0.06 * R, 0.014 * R, 0, Math.PI * 2); g.fill(); }
      g.restore();
    }
  } else {
    ring(0.92, 5); ring(0.3, 6); ring(0.2, 3);
    for (const [n, step, rad, w] of [[6, 2, 0.9, 6], [8, 3, 0.58, 4]] as const) {   // star polygons
      g.lineWidth = w; g.beginPath();
      for (let k = 0; k <= n; k++) { const a = ((k * step) / n) * Math.PI * 2 - Math.PI / 2; g.lineTo(Math.cos(a) * rad * R, Math.sin(a) * rad * R); }
      g.stroke();
    }
    for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2 - Math.PI / 2; g.lineWidth = 4; g.beginPath(); g.arc(Math.cos(a) * 0.9 * R, Math.sin(a) * 0.9 * R, 0.07 * R, 0, Math.PI * 2); g.stroke(); g.beginPath(); g.arc(Math.cos(a) * 0.9 * R, Math.sin(a) * 0.9 * R, 0.022 * R, 0, Math.PI * 2); g.fill(); }
  }
  t = new THREE.CanvasTexture(c); t.anisotropy = 8;
  circleTextures.set(variant, t);
  return t;
};

/** a jagged polyline between two points, different every `hold` frames */
const jagged = (a: THREE.Vector3, b: THREE.Vector3, n: number, amp: number, key: number, seed: number, out: THREE.Vector3[]) => {
  const d = new THREE.Vector3().subVectors(b, a), len = d.length() || 1, dir = d.clone().divideScalar(len);
  const u = new THREE.Vector3(0, 1, 0).cross(dir); if (u.lengthSq() < 1e-4) u.set(1, 0, 0); u.normalize();
  const w = new THREE.Vector3().crossVectors(dir, u);
  for (let i = 0; i <= n; i++) {
    const t = i / n, env = Math.sin(t * Math.PI) * amp;
    const ox = (hash01(i * 7 + key * 131, seed) - 0.5) * 2 * env, oy = (hash01(i * 13 + key * 97 + 5, seed) - 0.5) * 2 * env;
    (out[i] ??= new THREE.Vector3()).copy(a).addScaledVector(d, t).addScaledVector(u, ox).addScaledVector(w, oy);
  }
  return out;
};
const UNIT_CYL = new THREE.CylinderGeometry(1, 1, 1, 6, 1, true);
const Y = new THREE.Vector3(0, 1, 0), TMP = new THREE.Vector3();
class Chain {
  readonly group = new THREE.Group();
  private core: THREE.Mesh[] = [];
  private halo: THREE.Mesh[] = [];
  private pts: THREE.Vector3[] = [];
  constructor(private n: number, color: string, gain: number) {
    const cm = new THREE.MeshBasicMaterial({ color: hdr("#ffffff", gain), fog: false });
    const hm = new THREE.MeshBasicMaterial({ color: hdr(color, gain * 0.55), transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
    for (let i = 0; i < n; i++) { const c = new THREE.Mesh(UNIT_CYL, cm), h = new THREE.Mesh(UNIT_CYL, hm); this.core.push(c); this.halo.push(h); this.group.add(c, h); }
  }
  set(a: THREE.Vector3, b: THREE.Vector3, amp: number, width: number, key: number, seed: number, reveal = 1) {
    jagged(a, b, this.n, amp, key, seed, this.pts);
    for (let i = 0; i < this.n; i++) {
      const p = this.pts[i], q = this.pts[i + 1], show = i < Math.ceil(reveal * this.n);
      const len = TMP.subVectors(q, p).length();
      for (const [m, w] of [[this.core[i], width], [this.halo[i], width * 3.2]] as const) {
        m.visible = show; if (!show) continue;
        m.position.copy(p).add(q).multiplyScalar(0.5);
        m.quaternion.setFromUnitVectors(Y, TMP.subVectors(q, p).normalize());
        m.scale.set(w, len * 1.08, w);
      }
    }
  }
}

export const addAcademy = (vfx: Registry<VfxBuilder>) => {
  // ---------------------------------------------------------------- magicCircle
  // pos [x, y, z], radius (4), color, appear (frame it starts to open, 0), until (frame it fades, none), spin (deg per frame, 1.1),
  // tilt: 0 = flat on the ground (default), 90 = upright facing +Z (then `yaw` turns it), gain (2.2)
  vfx.add("magicCircle", (p) => {
    const g = new THREE.Group(), R = p.radius ?? 4, gain = p.gain ?? 1.35, appear = p.appear ?? 0, until = p.until ?? Infinity;
    g.position.copy(v3(p.pos, [0, 0.12, 0]));
    g.rotation.order = "YXZ"; g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0); g.rotation.x = THREE.MathUtils.degToRad((p.tilt ?? 0) - 90);
    const layers = [0, 1].map((k) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({ map: circleTexture(k + (p.variant ?? 0) * 2), color: hdr(p.color ?? "#ffd870", gain), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
      m.position.z = 0.02 + k * 0.04; m.renderOrder = 3;
      g.add(m);
      return m;
    });
    const light = new THREE.PointLight(p.color ?? "#ffd870", 0, R * 4, 1.5); light.position.set(0, 0, 1.5); g.add(light);
    return {
      object: g,
      update: (f) => {
        const d = f - appear, open = d < 0 ? 0 : 1 - Math.pow(1 - clamp01(d / 12), 3), fade = clamp01(1 - (f - until) / 10);
        g.visible = d >= 0 && fade > 0;
        const spin = THREE.MathUtils.degToRad((p.spin ?? 1.1) * f);
        layers.forEach((m, k) => {
          m.scale.setScalar(R * open * (k ? 0.74 : 1));
          m.rotation.z = k ? -spin * 1.6 : spin;
          (m.material as THREE.MeshBasicMaterial).opacity = fade * (0.82 + 0.18 * Math.sin(f * 0.4 + k));
        });
        light.intensity = (p.light ?? 8) * open * fade;
      },
    };
  });

  // ---------------------------------------------------------------- bolt
  // from, to [x, y, z], color, start (0), dur (frames, 9), width (0.14), jitter (1.3), forks (2), light (60), every (frames between re-shapes, 2)
  vfx.add("bolt", (p, seed) => {
    const g = new THREE.Group(), a = v3(p.from, [0, 5, 0]), b = v3(p.to, [0, 2, -10]), color = p.color ?? "#8ad8ff";
    const start = p.start ?? 0, dur = p.dur ?? 9, width = p.width ?? 0.14, amp = p.jitter ?? 1.3, nf = p.forks ?? 2, gain = p.gain ?? 1.8;
    const main = new Chain(14, color, gain); g.add(main.group);
    const forks = Array.from({ length: nf }, () => { const c = new Chain(6, color, gain * 0.8); g.add(c.group); return c; });
    const light = new THREE.PointLight(color, 0, 40, 1.4); g.add(light);
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: hdr(color, gain), blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true })); g.add(glow);
    const fa = new THREE.Vector3(), fb = new THREE.Vector3();
    return {
      object: g,
      update: (f) => {
        const d = f - start, on = d >= 0 && d < dur;
        g.visible = on; if (!on) return;
        const key = Math.floor(d / (p.every ?? 2)), reveal = clamp01((d + 1) / 3), k = 1 - Math.pow(clamp01(d / dur), 3);
        main.set(a, b, amp, width * (0.6 + 0.4 * k) * (key % 2 ? 1 : 0.8), key, seed, reveal);
        forks.forEach((c, i) => {
          const t = 0.25 + hash01(i * 17 + key * 3, seed) * 0.55;
          fa.lerpVectors(a, b, t);
          fb.copy(fa).add(TMP.set((hash01(i + key * 11, seed) - 0.5) * 9, (hash01(i + key * 19 + 2, seed) - 0.3) * 6, (hash01(i + key * 29 + 4, seed) - 0.5) * 9));
          c.set(fa, fb, amp * 0.6, width * 0.5, key + i * 7, seed + 3, reveal > t ? 1 : 0);
        });
        light.position.lerpVectors(a, b, reveal); light.intensity = (p.light ?? 22) * k;
        glow.position.copy(light.position); glow.scale.setScalar((p.glow ?? 4) * (0.7 + 0.3 * hash01(key, seed)) * k * reveal);
      },
    };
  });

  // ---------------------------------------------------------------- aura
  // pos [x, z] or [x, y, z] (feet), color, start (0), until (none), radius (1.9), height (9), count (26), sparks (40), light (5, a rim light above and behind)
  vfx.add("aura", (p, seed) => {
    const g = new THREE.Group(), pos = p.pos ?? [0, 0]; g.position.set(pos[0], pos.length > 2 ? pos[1] : 0, pos[pos.length - 1]);
    const color = p.color ?? "#ffd870", start = p.start ?? 0, until = p.until ?? Infinity, R = p.radius ?? 1.9, H = p.height ?? 9, r = rng(seed);
    const sm = new THREE.MeshBasicMaterial({ color: hdr(color, p.gain ?? 1.3), transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide });
    const streaks = Array.from({ length: p.count ?? 26 }, () => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), sm.clone());
      const q = { m, a: r() * Math.PI * 2, rad: R * (0.75 + r() * 0.5), sp: 0.12 + r() * 0.2, ph: r(), len: 1.2 + r() * 2.6, w: 0.05 + r() * 0.09 };
      g.add(m); return q;
    });
    const sp = new THREE.SpriteMaterial({ map: disc(), color: hdr(color, p.gain ?? 1.3), blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true });
    const sparks = Array.from({ length: p.sparks ?? 40 }, () => {
      const s = new THREE.Sprite(sp.clone()); g.add(s);
      return { s, a: r() * Math.PI * 2, rad: R * (0.3 + r() * 1.2), sp: 0.04 + r() * 0.1, ph: r(), size: 0.12 + r() * 0.22, sway: r() * 6 };
    });
    const light = new THREE.PointLight(color, 0, 22, 1.5); light.position.set(0, 6.5, -1.6); g.add(light);
    return {
      object: g,
      update: (f, camera) => {
        const k = clamp01((f - start) / 8) * clamp01(1 - (f - until) / 10);
        g.visible = k > 0; if (!g.visible) return;
        const camA = Math.atan2(camera.position.x - g.position.x, camera.position.z - g.position.z);
        for (const q of streaks) {
          const u = (q.ph + f * q.sp / H) % 1;
          q.m.position.set(Math.sin(q.a) * q.rad, u * H, Math.cos(q.a) * q.rad);
          q.m.rotation.y = camA; q.m.scale.set(q.w, q.len, 1);
          (q.m.material as THREE.MeshBasicMaterial).opacity = 0.5 * k * Math.sin(u * Math.PI);
        }
        for (const q of sparks) {
          const u = (q.ph + f * q.sp / H) % 1, a = q.a + Math.sin(f * 0.05 + q.sway) * 0.5;
          q.s.position.set(Math.sin(a) * q.rad, u * H * 0.9, Math.cos(a) * q.rad);
          q.s.scale.setScalar(q.size * (0.6 + 0.4 * Math.sin(f * 0.6 + q.sway)) * k);
          q.s.material.opacity = Math.sin(u * Math.PI);
        }
        light.intensity = (p.light ?? 5) * k * (0.85 + 0.15 * Math.sin(f * 0.5));
      },
    };
  });

  // ---------------------------------------------------------------- burst
  // pos [x, y, z], color, at (frame, 0), count (26), speed (0.55 studs per frame), size (0.5), ring (true): an impact
  vfx.add("burst", (p, seed) => {
    const g = new THREE.Group(), r = rng(seed), color = p.color ?? "#ffffff", at = p.at ?? 0;
    g.position.copy(v3(p.pos, [0, 3, 0]));
    const sm = new THREE.SpriteMaterial({ map: disc(), color: hdr(color, p.gain ?? 1.8), blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true });
    const bits = Array.from({ length: p.count ?? 26 }, () => {
      const s = new THREE.Sprite(sm.clone()); g.add(s);
      const th = r() * Math.PI * 2, ph = Math.acos(r() * 2 - 1);
      return { s, dir: new THREE.Vector3(Math.sin(ph) * Math.cos(th), Math.abs(Math.cos(ph)) * 0.9 + 0.1, Math.sin(ph) * Math.sin(th)), sp: (p.speed ?? 0.55) * (0.4 + r()), size: (p.size ?? 0.5) * (0.5 + r()) };
    });
    const core = new THREE.Sprite(sm.clone()); g.add(core);
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.86, 1, 48), new THREE.MeshBasicMaterial({ color: hdr(color, 2), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
    if (p.ring !== false) g.add(ring);
    const light = new THREE.PointLight(color, 0, 30, 1.5); g.add(light);
    return {
      object: g,
      update: (f, camera) => {
        const d = f - at, life = p.life ?? 22;
        g.visible = d >= 0 && d < life; if (!g.visible) return;
        const u = d / life, e = 1 - Math.pow(1 - u, 2.4);
        for (const b of bits) { b.s.position.copy(b.dir).multiplyScalar(b.sp * life * e); b.s.position.y -= u * u * 2.2; b.s.scale.setScalar(b.size * (1 - u)); }
        core.scale.setScalar((p.core ?? 7) * (1 - u) * (1 - u));
        ring.quaternion.copy(camera.quaternion); ring.scale.setScalar(0.5 + e * (p.ringSize ?? 6)); (ring.material as THREE.MeshBasicMaterial).opacity = (1 - u) * 0.9;
        light.intensity = (p.light ?? 28) * (1 - u) * (1 - u);
      },
    };
  });

  // ---------------------------------------------------------------- flash
  // a white-out over the whole picture: at (frame), dur (frames it takes to clear, 16), color, peak (1), hold (frames at full, 2)
  vfx.add("flash", (p) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({ color: p.color ?? "#ffffff", transparent: true, depthTest: false, depthWrite: false, fog: false }));
    m.renderOrder = 999; m.frustumCulled = false;
    return {
      object: m,
      update: (f, camera) => {
        const d = f - (p.at ?? 0), hold = p.hold ?? 2, dur = p.dur ?? 16, rise = p.rise ?? 2;
        const k = d < -rise ? 0 : d < 0 ? 1 + d / rise : d < hold ? 1 : Math.pow(clamp01(1 - (d - hold) / dur), 1.6);
        m.visible = k > 0.003; if (!m.visible) return;
        camera.getWorldDirection(TMP); m.position.copy(camera.position).addScaledVector(TMP, 1); m.quaternion.copy(camera.quaternion); m.scale.setScalar(4);
        (m.material as THREE.MeshBasicMaterial).opacity = k * (p.peak ?? 1);
      },
    };
  });

  // ---------------------------------------------------------------- bell
  // The ranking bell on its stone frame. pos [x, z] (ground under it), size (1 = bell 5 tall, hanging 4.5 above the ground),
  // rings: [{ f, loud (1) }] frames it is struck and rings (swing + shock rings), split: frame it breaks in two, name: text inside
  vfx.add("bell", (p) => {
    const g = new THREE.Group(), s = p.size ?? 1, pos = p.pos ?? [0, -18]; g.position.set(pos[0], 0, pos[1]); g.scale.setScalar(s);
    const stone = new THREE.MeshStandardMaterial({ color: p.stone ?? "#5a5668", roughness: 0.85 }), trim = new THREE.MeshStandardMaterial({ color: "#e8b84a", roughness: 0.35, metalness: 0.7 });
    const gold = new THREE.MeshStandardMaterial({ color: p.color ?? "#d9a53a", roughness: 0.3, metalness: 0.75, side: THREE.DoubleSide, emissive: new THREE.Color("#3a2606") });
    const sh = (m: THREE.Mesh) => { m.castShadow = true; m.receiveShadow = true; return m; };
    for (const sx of [-1, 1]) {
      const post = sh(new THREE.Mesh(new THREE.BoxGeometry(1.5, 12, 1.5), stone)); post.position.set(sx * 4.6, 6, 0); g.add(post);
      const cap = sh(new THREE.Mesh(new THREE.BoxGeometry(2, 0.5, 2), trim)); cap.position.set(sx * 4.6, 12.25, 0); g.add(cap);
      const foot = sh(new THREE.Mesh(new THREE.BoxGeometry(2.4, 1, 2.4), stone)); foot.position.set(sx * 4.6, 0.5, 0); g.add(foot);
    }
    const beam = sh(new THREE.Mesh(new THREE.BoxGeometry(11.6, 1.2, 1.3), stone)); beam.position.y = 11.2; g.add(beam);
    const plinth = sh(new THREE.Mesh(new THREE.CylinderGeometry(4.2, 4.6, 0.7, 28), stone)); plinth.position.y = 0.35; g.add(plinth);
    const rim = sh(new THREE.Mesh(new THREE.TorusGeometry(4.25, 0.14, 6, 40), trim)); rim.rotation.x = Math.PI / 2; rim.position.y = 0.72; g.add(rim);
    const pivot = new THREE.Group(); pivot.position.y = 10.6; g.add(pivot);
    const prof: [number, number][] = [[0.3, 0], [0.9, -0.25], [1.45, -0.9], [1.7, -2.2], [1.95, -3.6], [2.55, -4.6], [2.9, -5]];
    const halves = [0, 1].map((k) => {
      const h = new THREE.Group();
      const m = sh(new THREE.Mesh(new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), 18, k * Math.PI, Math.PI), gold));
      const lip = sh(new THREE.Mesh(new THREE.TorusGeometry(2.9, 0.2, 6, 18, Math.PI), trim)); lip.rotation.x = Math.PI / 2; lip.rotation.z = (k ? 1 : -1) * Math.PI / 2; lip.position.y = -5;
      const band = sh(new THREE.Mesh(new THREE.TorusGeometry(1.74, 0.1, 6, 18, Math.PI), trim)); band.rotation.x = Math.PI / 2; band.rotation.z = (k ? 1 : -1) * Math.PI / 2; band.position.y = -2.3;
      h.add(m, lip, band); pivot.add(h);
      return h;
    });
    const crown = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.5, 0.7, 10), trim)); crown.position.y = 0.3; pivot.add(crown);
    const clapper = sh(new THREE.Mesh(new THREE.SphereGeometry(0.55, 10, 8), trim)); clapper.position.y = -4.6; pivot.add(clapper);
    // the plate hidden inside: shown when the bell splits
    const plate = new THREE.Mesh(new THREE.BoxGeometry(4.4, 1.7, 0.3), [stone, stone, stone, stone, new THREE.MeshStandardMaterial({ color: "#000000", emissive: new THREE.Color("#ffffff"), emissiveMap: labelTexture(p.name ?? "", "#ffd870", 512, 192), emissiveIntensity: 1.25 }), stone]);
    plate.position.set(0, 6.6, 0.2); plate.visible = false; g.add(plate);
    const waves = Array.from({ length: 4 }, () => {
      const m = new THREE.Mesh(new THREE.RingGeometry(0.9, 1, 64), new THREE.MeshBasicMaterial({ color: hdr(p.waveColor ?? "#ffe9a8", 1.1), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
      m.position.y = 7; m.visible = false; g.add(m); return m;
    });
    const light = new THREE.PointLight("#ffd870", 0, 60, 1.4); light.position.set(0, 7, 3); g.add(light);
    const rings: { f: number; loud?: number }[] = p.rings ?? [], split: number = p.split ?? Infinity;
    return {
      object: g,
      update: (f, camera) => {
        let swing = 0, glow = 0;
        waves.forEach((w) => (w.visible = false));
        for (const r of rings) {
          const d = f - r.f; if (d < 0) continue;
          const loud = r.loud ?? 1;
          swing += Math.sin(d * 0.42) * 0.32 * loud * Math.exp(-d / 55);
          glow = Math.max(glow, loud * Math.exp(-d / 30));
          waves.forEach((w, i) => {
            const t = d - i * 7; if (t < 0 || t > 34) return;
            const u = t / 34;
            w.visible = true; w.quaternion.copy(camera.quaternion); w.scale.setScalar((3 + u * 26 * loud) / s);
            (w.material as THREE.MeshBasicMaterial).opacity = (1 - u) * 0.6 * Math.min(1, loud);
          });
        }
        pivot.rotation.z = swing; clapper.position.x = -Math.sin(swing * 2.2) * 1.2;
        gold.emissive.set("#3a2606").lerp(new THREE.Color("#ffd060"), clamp01(glow) * 0.45); gold.emissiveIntensity = 1 + glow * 0.5;
        light.intensity = glow * 30;
        const d = f - split;
        if (d >= 0) {
          const e = 1 - Math.pow(1 - clamp01(d / 26), 3);
          halves.forEach((h, k) => { const sx = k ? -1 : 1; h.position.set(sx * e * 2.6, -e * e * 0.6, 0); h.rotation.z = -sx * e * 0.5; });
          clapper.visible = false; plate.visible = true; plate.scale.setScalar(clamp01(d / 10)); light.intensity = Math.max(light.intensity, 18);
        } else { halves.forEach((h) => { h.position.set(0, 0, 0); h.rotation.z = 0; }); clapper.visible = true; plate.visible = false; }
      },
    };
  });
};
