// Giant monsters (10/12): non-human creatures two to three times taller than a person (an avatar is 5.2 studs tall).
// Stateless like every effect: the pose at frame f comes from f and the parameters only. Common parameters:
//   pos [x, y, z] or [x, z]; path [{f, pos: [x, z]}] walks it like an actor (the steps follow the distance covered);
//   yaw degrees (0 faces +Z; default: the direction of travel); turns [{f, yaw}] turns on the spot;
//   acts [{f, v}] what it does from frame f on (default "idle"), blended over 8 frames; size (1 = default height);
//   color, eyes (glow colour).
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { rng } from "../core/rng";
import type { Registry } from "../core/registry";
import { contactShadow } from "../looks";
import type { VfxBuilder } from "./index";

type V3 = [number, number, number];
type Pose = Record<string, number>;
type Rig = {
  root: THREE.Group;                       // feet at y = 0, facing +Z
  joints: Record<string, THREE.Object3D>;  // pose keys are "<joint>.<rx|ry|rz|px|py|pz>", added to the rest pose
  stride: number;                          // studs travelled per walk cycle (size 1)
  shadow: number;                          // contact shadow width (size 1)
  gait: (ph: number, k: number, f: number) => Pose;   // k: 0 standing .. 1 walking
  acts: Record<string, (t: number, f: number) => Pose>;
  after?: (pose: Pose, ph: number, k: number, f: number) => void;   // custom parts (IK legs, tentacles) after the joints
};

const smooth = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const ramp = (t: number, t0: number, dur: number) => smooth((t - t0) / dur);
const mix = (a: Pose, b: Pose, w: number) => {
  const o: Pose = {};
  for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) o[k] = (a[k] ?? 0) * (1 - w) + (b[k] ?? 0) * w;
  return o;
};
const add = (a: Pose, b: Pose) => {
  const o: Pose = { ...a };
  for (const k in b) o[k] = (o[k] ?? 0) + b[k];
  return o;
};

const mat = (color: string | THREE.Color, rough = 0.8) => new THREE.MeshStandardMaterial({ color, roughness: rough, flatShading: true });
const glow = (color: string, k = 1.6) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k) });
const part = (parent: THREE.Object3D, g: THREE.BufferGeometry, m: THREE.Material, p: V3 = [0, 0, 0], r: V3 = [0, 0, 0]) => {
  const o = new THREE.Mesh(g, m);
  o.position.set(...p); o.rotation.set(...r);
  o.castShadow = true; o.receiveShadow = true;
  parent.add(o);
  return o;
};
const box = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d);
const joint = (joints: Record<string, THREE.Object3D>, name: string, parent: THREE.Object3D, p: V3, r: V3 = [0, 0, 0]) => {
  const g = new THREE.Group();
  g.position.set(...p); g.rotation.set(...r);
  parent.add(g); joints[name] = g;
  return g;
};

const giant = (vfx: Registry<VfxBuilder>, name: string, build: (p: Record<string, any>, seed: number) => Rig) =>
  vfx.add(name, (p, seed) => {
    const s = p.size ?? 1, rig = build(p, seed), group = new THREE.Group();
    rig.root.scale.setScalar(s);
    const blob = contactShadow(rig.shadow * s, 0.6);
    group.add(rig.root, blob);
    const rest = Object.values(rig.joints).map((j) => ({ j, r: j.rotation.clone(), p: j.position.clone(), s: j.scale.x }));
    const apply = (pose: Pose) => {
      for (const { j, r, p: q, s: k } of rest) { j.rotation.copy(r); j.position.copy(q); j.scale.setScalar(k); }
      for (const key in pose) {
        const dot = key.lastIndexOf(".");
        if (dot < 0) continue;                       // keys without a joint are read by rig.after
        const j = rig.joints[key.slice(0, dot)], v = pose[key], ch = key.slice(dot + 1);
        if (!j) continue;
        if (ch[0] === "r") j.rotation[ch[1] as "x" | "y" | "z"] += v;
        else if (ch[0] === "p") j.position[ch[1] as "x" | "y" | "z"] += v;
        else if (ch === "s") j.scale.setScalar(Math.max(0.0001, j.scale.x + v));
      }
    };
    const pos = (p.pos ?? [0, 0, 0]) as number[];
    const [x0, y0, z0] = pos.length === 2 ? [pos[0], 0, pos[1]] : pos;
    const path = Array.isArray(p.path) && p.path.length > 1 ? (p.path as { f: number; pos: [number, number] }[]) : null;
    const at = (f: number): [number, number, number, number] => {   // x, z, distance so far, heading of travel
      if (!path) return [x0, z0, 0, 0];
      let dist = 0, x = path[0].pos[0], z = path[0].pos[1], head = 0;
      for (let i = 1; i < path.length; i++) {
        const a = path[i - 1], b = path[i], dx = b.pos[0] - a.pos[0], dz = b.pos[1] - a.pos[1], len = Math.hypot(dx, dz);
        const u = b.f === a.f ? 1 : Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f)));
        if (len > 0.001 && (u > 0 || i === 1)) head = Math.atan2(dx, dz);
        x = a.pos[0] + dx * u; z = a.pos[1] + dz * u; dist += len * u;
        if (u < 1) break;
      }
      return [x, z, dist, head];
    };
    const turns = (p.turns ?? []) as { f: number; yaw: number }[];
    const yawAt = (f: number, head: number) => {
      if (turns.length) {
        let y = turns[0].yaw;
        for (let i = 1; i < turns.length; i++) if (f > turns[i - 1].f) y = turns[i - 1].yaw + (turns[i].yaw - turns[i - 1].yaw) * smooth((f - turns[i - 1].f) / Math.max(1, turns[i].f - turns[i - 1].f));
        return THREE.MathUtils.degToRad(y);
      }
      return p.yaw !== undefined ? THREE.MathUtils.degToRad(p.yaw) : head;
    };
    const acts = [...((p.acts ?? [{ f: 0, v: "idle" }]) as { f: number; v: string }[])].sort((a, b) => a.f - b.f);
    const actPose = (i: number, f: number) => (rig.acts[acts[i].v] ?? rig.acts.idle)(f - acts[i].f, f);
    return {
      object: group,
      update: (f) => {
        const [x, z, dist, head] = at(f), [xa, za] = at(f - 6), [xb, zb] = at(f + 6);
        const k = Math.min(1, Math.hypot(xb - xa, zb - za) / (0.5 * s));
        let i = 0;
        while (i + 1 < acts.length && acts[i + 1].f <= f) i++;
        let pose = actPose(i, f);
        if (i > 0 && f - acts[i].f < 8) pose = mix(actPose(i - 1, f), pose, smooth((f - acts[i].f) / 8));
        const ph = (dist / (rig.stride * s)) * Math.PI * 2;
        pose = add(pose, rig.gait(ph, k, f));
        apply(pose);
        rig.after?.(pose, ph, k, f);
        rig.root.position.set(x, y0, z);
        rig.root.rotation.y = yawAt(f, head);
        blob.position.set(x, y0 + 0.03, z);
      },
    };
  });

// ---------------------------------------------------------------- stalker
// Tall hunched creature, about 11.5 studs (2.2 people): thin body, arms that hang almost to the ground with three
// long claws, glowing eyes and a wide jagged grin. Acts: idle, roar, swipe, reach, tilt (creepy head tilt), crouch.
const stalker = (p: Record<string, any>): Rig => {
  const J: Record<string, THREE.Object3D> = {}, root = new THREE.Group();
  const skin = mat(p.color ?? "#463a5e"), dark = mat(new THREE.Color(p.color ?? "#463a5e").multiplyScalar(0.55));
  const bone = mat("#e9e2cf", 0.5), eye = glow(p.eyes ?? "#fff1a8"), mouth = mat("#120a0c", 1);
  const hips = joint(J, "hips", root, [0, 5.85, 0]);
  part(hips, box(1.6, 0.9, 0.9), skin);
  for (const [S, sx] of [["L", 1], ["R", -1]] as const) {
    const th = joint(J, `${S}thigh`, hips, [sx * 0.55, -0.1, 0], [-0.15, 0, 0]);
    part(th, box(0.55, 3.0, 0.6), skin, [0, -1.5, 0]);
    const kn = joint(J, `${S}knee`, th, [0, -3.0, 0], [0.3, 0, 0]);
    part(kn, box(0.42, 2.85, 0.45), skin, [0, -1.42, 0]);
    part(kn, box(0.6, 0.3, 1.1), dark, [0, -2.85, 0.3], [-0.15, 0, 0]);
  }
  const spine = joint(J, "spine", hips, [0, 0.4, 0], [0.45, 0, 0]);
  part(spine, box(1.9, 4.2, 1.1), skin, [0, 2.1, 0]);
  for (let r = 0; r < 4; r++) part(spine, box(1.5 - r * 0.12, 0.14, 0.1), dark, [0, 1.6 + r * 0.55, 0.56]);   // ribs
  part(spine, box(1.5, 1.6, 0.5), skin, [0, 3.2, -0.7]);                                                 // hunch
  for (let v = 0; v < 5; v++) part(spine, new THREE.ConeGeometry(0.16, 0.55, 4), bone, [0, 0.9 + v * 0.75, -0.62 - (v > 2 ? 0.45 : 0)], [-1.2, 0, 0]);   // spine spikes
  const neck = joint(J, "neck", spine, [0, 4.15, 0.1], [-0.3, 0, 0]);
  part(neck, box(1.7, 1.1, 1.5), skin, [0, 0.9, 0.35]);
  for (const sx of [-1, 1]) {
    part(neck, box(0.42, 0.24, 0.06), eye, [sx * 0.42, 1.12, 1.11], [0, 0, sx * 0.28]);
    part(neck, box(0.5, 0.12, 0.3), dark, [sx * 0.45, 1.33, 1.0], [0, 0, sx * 0.3]);    // brow
  }
  part(neck, box(1.5, 0.32, 0.08), mouth, [0, 0.52, 1.1]);
  for (let i = 0; i < 7; i++) part(neck, new THREE.ConeGeometry(0.09, 0.3, 4), bone, [-0.6 + i * 0.2, 0.52, 1.13], [Math.PI, 0, 0]);
  const jaw = joint(J, "jaw", neck, [0, 0.35, -0.3]);
  part(jaw, box(1.55, 0.32, 1.45), skin, [0, -0.16, 0.72]);
  part(jaw, box(1.4, 0.06, 0.1), mouth, [0, 0.01, 1.4]);
  for (let i = 0; i < 6; i++) part(jaw, new THREE.ConeGeometry(0.08, 0.26, 4), bone, [-0.5 + i * 0.2, 0.12, 1.38]);
  for (const [S, sx] of [["L", 1], ["R", -1]] as const) {
    const sh = joint(J, `${S}sh`, spine, [sx * 1.18, 3.85, 0], [-0.45, 0, sx * 0.12]);
    part(sh, box(0.75, 0.6, 0.8), dark, [sx * 0.05, 0.05, 0]);
    for (const z of [-0.2, 0.2]) part(sh, new THREE.ConeGeometry(0.12, 0.5, 4), bone, [sx * 0.2, 0.5, z], [0, 0, -sx * 0.4]);   // shoulder spikes
    part(sh, box(0.45, 3.4, 0.45), skin, [0, -1.7, 0]);
    const el = joint(J, `${S}el`, sh, [0, -3.4, 0], [-0.3, 0, 0]);
    part(el, box(0.4, 3.2, 0.4), skin, [0, -1.6, 0]);
    const hand = joint(J, `${S}hand`, el, [0, -3.2, 0]);
    part(hand, box(0.75, 0.55, 0.6), dark, [0, -0.25, 0]);
    for (const cx of [-0.24, 0, 0.24]) part(hand, new THREE.ConeGeometry(0.09, 1.25, 4), bone, [cx, -1.1, 0.08], [-0.15, 0, cx * 0.6]);
  }
  return {
    root, joints: J, stride: 11, shadow: 5,
    gait: (ph, k) => {
      const o: Pose = { "hips.py": -Math.abs(Math.sin(ph)) * 0.18 * k, "spine.rz": Math.sin(ph) * 0.05 * k, "neck.rz": -Math.sin(ph) * 0.04 * k };
      for (const [S, q] of [["L", ph], ["R", ph + Math.PI]] as const) {
        Object.assign(o, sided(S, {
          "thigh.rx": Math.sin(q) * 0.5 * k, "knee.rx": Math.max(0, -Math.cos(q)) * 0.9 * k,
          "sh.rx": -Math.sin(q) * 0.3 * k, "el.rx": -Math.max(0, Math.sin(q)) * 0.25 * k,
        }));
      }
      return o;
    },
    acts: {
      idle: (t) => ({
        "spine.rx": Math.sin(t * 0.06) * 0.03, "neck.rz": Math.sin(t * 0.023) * 0.1, "neck.ry": Math.sin(t * 0.017) * 0.15,
        "jaw.rx": 0.06 + Math.sin(t * 0.05) * 0.04, "Lsh.rz": Math.sin(t * 0.05) * 0.04, "Rsh.rz": -Math.sin(t * 0.05 + 1) * 0.04,
        "Lhand.rx": Math.sin(t * 0.21) * 0.15, "Rhand.rx": Math.sin(t * 0.19 + 2) * 0.15,
      }),
      roar: (t, f) => {
        const u = ramp(t, 0, 10), sh = Math.sin(f * 1.9) * 0.03 * u;
        return {
          "spine.rx": -0.4 * u, "neck.rx": -0.35 * u + sh, "jaw.rx": 0.75 * u,
          "Lsh.rz": 1.0 * u, "Rsh.rz": -1.0 * u, "Lsh.rx": 0.25 * u, "Rsh.rx": 0.25 * u, "Lel.rx": 0.2 * u, "Rel.rx": 0.2 * u,
          "Lhand.rz": 0.3 * u, "Rhand.rz": -0.3 * u,
        };
      },
      swipe: (t) => {
        const up = ramp(t, 0, 10), u = ramp(t, 12, 6);
        return {
          "spine.ry": -0.35 * up + 0.75 * u, "spine.rx": 0.15 * u, "neck.ry": 0.2 * up - 0.3 * u, "jaw.rx": 0.4 * up,
          "Rsh.rx": -1.5 * up + 0.4 * u, "Rsh.rz": -0.9 * up + 1.3 * u, "Rel.rx": -0.6 * up + 0.5 * u, "Lsh.rx": 0.2 * up,
        };
      },
      reach: (t, f) => {
        const u = ramp(t, 0, 14), w = Math.sin(f * 0.3) * 0.1 * u;
        return {
          "spine.rx": 0.25 * u, "neck.rx": -0.25 * u, "jaw.rx": 0.35 * u,
          "Lsh.rx": -1.15 * u + w, "Rsh.rx": -1.15 * u - w, "Lsh.rz": -0.15 * u, "Rsh.rz": 0.15 * u, "Lel.rx": 0.15 * u, "Rel.rx": 0.15 * u,
          "Lhand.rx": -0.4 * u, "Rhand.rx": -0.4 * u,
        };
      },
      tilt: (t) => {
        const u = ramp(t, 0, 12);
        return { "neck.rz": 0.6 * u, "neck.rx": 0.1 * u, "jaw.rx": 0.15 + Math.sin(t * 0.2) * 0.1, "spine.rx": 0.05 * u };
      },
      crouch: (t) => {
        const u = ramp(t, 0, 16);
        return {
          "hips.py": -2.2 * u, "Lthigh.rx": -1.0 * u, "Rthigh.rx": -1.0 * u, "Lknee.rx": 1.7 * u, "Rknee.rx": 1.7 * u,
          "spine.rx": 0.35 * u, "neck.rx": -0.45 * u, "Lsh.rx": -0.4 * u, "Rsh.rx": -0.4 * u,
        };
      },
    },
  };
};

// ---------------------------------------------------------------- shared helpers for the rest of the giants
const UP = new THREE.Vector3(0, 1, 0);
const LR = [["L", 1], ["R", -1]] as const;
const tone = (c: string | THREE.Color, k: number) => new THREE.Color(c).multiplyScalar(k);
const sided = (S: string, pose: Pose): Pose => Object.fromEntries(Object.entries(pose).map(([k, v]) => [`${S}${k}`, v]));
const cyl = (rTop: number, rBot: number, h: number, seg = 8) => new THREE.CylinderGeometry(rTop, rBot, h, seg);
const cone = (r: number, h: number, seg = 6) => new THREE.ConeGeometry(r, h, seg);
/** stretch a unit-height mesh (a cylinder along Y) from a to b */
const place = (o: THREE.Object3D, a: THREE.Vector3, b: THREE.Vector3) => {
  const d = b.clone().sub(a), len = d.length();
  o.position.copy(a).addScaledVector(d, 0.5);
  o.quaternion.setFromUnitVectors(UP, d.divideScalar(len || 1));
  o.scale.set(1, len, 1);
};
/** two-legged walk: thighs swing `a`, knees bend `knee` on the way forward, arms swing against the legs */
const bipedGait = (a: number, knee: number, bob: number, sway: number, arm: number) => (ph: number, k: number): Pose => {
  const o: Pose = { "hips.py": -Math.abs(Math.sin(ph)) * bob * k, "spine.rz": Math.sin(ph) * sway * k };
  for (const [S, q] of [["L", ph], ["R", ph + Math.PI]] as const)
    Object.assign(o, sided(S, { "thigh.rx": Math.sin(q) * a * k, "knee.rx": Math.max(0, -Math.cos(q)) * knee * k, "sh.rx": -Math.sin(q) * arm * k }));
  return o;
};
/** both arms up over the head, then down onto the ground in front (with a crouch) */
const slamPose = (t: number, crouch: number): Pose => {
  const up = ramp(t, 0, 14), dn = ramp(t, 16, 5);
  return {
    "Lsh.rx": -2.7 * up + 1.9 * dn, "Rsh.rx": -2.7 * up + 1.9 * dn, "Lel.rx": -0.3 * up, "Rel.rx": -0.3 * up,
    "spine.rx": -0.15 * up + 0.7 * dn, "neck.rx": 0.15 * dn, "jaw.rx": 0.4 * up, "hips.py": -crouch * dn,
    "Lthigh.rx": -0.5 * dn, "Rthigh.rx": -0.5 * dn, "Lknee.rx": 0.9 * dn, "Rknee.rx": 0.9 * dn,
  };
};
const roarPose = (t: number, f: number, out: number): Pose => {
  const u = ramp(t, 0, 12), sh = Math.sin(f * 2.1) * 0.025 * u;
  return {
    "spine.rx": -0.2 * u, "neck.rx": -0.35 * u + sh, "jaw.rx": 0.6 * u, "Lsh.rz": out * u, "Rsh.rz": -out * u,
    "Lsh.rx": -0.5 * u, "Rsh.rx": -0.5 * u, "Lel.rx": -0.6 * u, "Rel.rx": -0.6 * u,
  };
};
const grabPose = (t: number): Pose => {
  const u = ramp(t, 0, 12), c = ramp(t, 24, 8);
  return { "Rsh.rx": -1.5 * u + 0.9 * c, "Rel.rx": 0.2 * u - 1.0 * c, "spine.rx": 0.25 * u - 0.15 * c, "spine.ry": -0.25 * u, "neck.rx": -0.1 * u, "jaw.rx": 0.3 * u };
};

// ---------------------------------------------------------------- golem
// Stone giant, about 14 studs (2.7 people): blocks of rock with glowing cracks and a glowing core, fists like boulders.
// `glow` = crack colour. Acts: idle, roar, slam (fists on the ground, a dust ring spreads), punch.
const golem = (p: Record<string, any>, seed: number): Rig => {
  const J: Record<string, THREE.Object3D> = {}, root = new THREE.Group(), r = rng(seed + 31);
  const base = new THREE.Color(p.color ?? "#6b6e76");
  const stone = () => mat(tone(base, 0.82 + r() * 0.32), 0.95);
  const lava = glow(p.glow ?? "#ff7a2a", 1.8), eye = glow(p.eyes ?? p.glow ?? "#ffb347", 2);
  const hips = joint(J, "hips", root, [0, 6.6, 0]);
  part(hips, box(4.2, 1.6, 2.6), stone());
  for (const [S, sx] of LR) {
    const th = joint(J, `${S}thigh`, hips, [sx * 1.35, -0.4, 0], [-0.1, 0, 0]);
    part(th, box(2.0, 3.0, 2.0), stone(), [0, -1.5, 0]);
    const kn = joint(J, `${S}knee`, th, [0, -3.0, 0], [0.2, 0, 0]);
    part(kn, box(2.2, 2.6, 2.2), stone(), [0, -1.3, 0]);
    part(kn, box(2.6, 0.8, 3.2), stone(), [0, -2.85, 0.35], [-0.1, 0, 0]);
  }
  const spine = joint(J, "spine", hips, [0, 0.7, 0], [0.12, 0, 0]);
  part(spine, box(3.6, 1.3, 2.6), stone(), [0, 0.4, 0]);
  part(spine, box(6.0, 4.4, 3.6), stone(), [0, 2.9, 0]);
  part(spine, box(4.2, 1.2, 1.0), stone(), [0, 4.4, -1.9]);
  for (const [x, y, len, a] of [[-1.2, 3.9, 1.6, 0.5], [-0.5, 3.0, 1.4, -0.7], [0.6, 2.3, 1.5, 0.4], [1.5, 3.4, 1.2, -0.3], [0.2, 1.4, 1.2, 1.2]] as const)
    part(spine, box(len, 0.13, 0.06), lava, [x, y, 1.82], [0, 0, a]);
  part(spine, box(1.1, 1.1, 0.1), mat("#2a2a2e"), [0, 3.2, 1.81], [0, 0, Math.PI / 4]);
  part(spine, box(0.75, 0.75, 0.12), lava, [0, 3.2, 1.84], [0, 0, Math.PI / 4]);
  for (const sx of [-1, 1]) part(spine, box(2.7, 2.5, 2.9), stone(), [sx * 3.7, 4.4, 0], [0.1 * sx, 0.15, sx * 0.12]);
  const neck = joint(J, "neck", spine, [0, 5.0, 0.4], [-0.12, 0, 0]);
  part(neck, box(2.2, 1.9, 2.1), stone(), [0, 0.75, 0.35]);
  part(neck, box(2.5, 0.55, 0.7), stone(), [0, 1.45, 1.2]);
  for (const sx of [-1, 1]) part(neck, box(0.5, 0.26, 0.06), eye, [sx * 0.5, 0.98, 1.41]);
  const jaw = joint(J, "jaw", neck, [0, 0, -0.4]);
  part(jaw, box(2.0, 0.6, 2.1), stone(), [0, -0.1, 0.85]);
  part(jaw, box(1.6, 0.12, 0.06), lava, [0, 0.12, 1.91]);
  for (const [S, sx] of LR) {
    const sh = joint(J, `${S}sh`, spine, [sx * 3.7, 4.1, 0], [-0.12, 0, sx * 0.08]);
    part(sh, box(1.9, 3.4, 1.9), stone(), [0, -1.9, 0]);
    const el = joint(J, `${S}el`, sh, [0, -3.6, 0], [-0.25, 0, 0]);
    part(el, box(2.3, 3.2, 2.3), stone(), [0, -1.6, 0]);
    part(el, box(0.12, 1.8, 0.06), lava, [sx * 0.6, -1.5, 1.17], [0, 0, 0.3]);
    const hand = joint(J, `${S}hand`, el, [0, -3.2, 0]);
    part(hand, box(2.9, 2.6, 2.9), stone(), [0, -1.2, 0]);
  }
  const dust = joint(J, "dust", root, [0, 0.15, 4.5]);
  part(dust, new THREE.RingGeometry(0.6, 1, 40), new THREE.MeshBasicMaterial({ color: "#c8b8a0", transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide }), [0, 0, 0], [-Math.PI / 2, 0, 0]).castShadow = false;
  dust.scale.setScalar(0.0001);
  return {
    root, joints: J, stride: 7.5, shadow: 9,
    gait: (ph, k) => add(bipedGait(0.32, 0.5, 0.25, 0.07, 0.2)(ph, k), { "neck.rz": -Math.sin(ph) * 0.04 * k }),
    acts: {
      idle: (t) => ({ "spine.rx": Math.sin(t * 0.05) * 0.025, "neck.ry": Math.sin(t * 0.015) * 0.15, "Lsh.rz": Math.sin(t * 0.05) * 0.03, "Rsh.rz": -Math.sin(t * 0.05) * 0.03 }),
      roar: (t, f) => roarPose(t, f, 1.1),
      slam: (t) => {
        const d = t >= 21 && t < 36 ? (t - 21) / 15 : -1;
        return { ...slamPose(t, 1.0), "dust.s": d < 0 ? 0 : 1 + d * 11 };
      },
      punch: (t) => {
        const w = ramp(t, 0, 10), h = ramp(t, 12, 4);
        return { "Rsh.rx": 0.7 * w - 2.2 * h, "Rel.rx": -1.2 * w + 1.15 * h, "spine.ry": 0.4 * w - 0.75 * h, "Lsh.rx": -0.4 * w, "neck.ry": -0.2 * h };
      },
    },
  };
};

// ---------------------------------------------------------------- strider
// A small box body with red eyes, carried 12.5 studs up on four very long jointed legs (knees above the body, like a
// harvestman). Feet stay planted while it walks. Acts: idle, lower (bends down to look at someone), shriek, stomp.
const strider = (p: Record<string, any>): Rig => {
  const J: Record<string, THREE.Object3D> = {}, root = new THREE.Group();
  const skin = mat(p.color ?? "#7d8088", 0.7), dark = mat(tone(p.color ?? "#7d8088", 0.5)), eye = glow(p.eyes ?? "#ff3b30", 2);
  const body = joint(J, "body", root, [0, 12.5, 0]);
  part(body, box(2.6, 1.5, 3.0), skin);
  part(body, box(2.0, 0.5, 2.4), dark, [0, -0.95, 0]);
  part(body, box(2.2, 0.4, 2.0), dark, [0, 0.9, -0.3]);
  const head = joint(J, "head", body, [0, 0.1, 1.5]);
  part(head, box(1.5, 1.2, 1.3), skin, [0, 0, 0.6]);
  for (const sx of [-1, 1]) part(head, box(0.3, 0.3, 0.06), eye, [sx * 0.35, 0.15, 1.27]);
  part(head, box(0.9, 0.1, 0.06), mat("#14090a", 1), [0, -0.3, 1.27]);
  const A = 7.5, B = 13.5, beta = 0.75, sweep = 9 * beta;
  const legs = ([[1, 1, 0], [-1, -1, 0], [-1, 1, Math.PI], [1, -1, Math.PI]] as const).map(([sx, sz, off]) => ({
    hip: new THREE.Vector3(sx * 1.1, -0.2, sz * 1.2), rest: new THREE.Vector3(sx * 5.2, 0, sz * 4.8), off, lifted: sx > 0 && sz > 0,
    thigh: part(root, cyl(0.22, 0.32, 1), skin), shin: part(root, cyl(0.07, 0.26, 1), skin), knee: part(root, new THREE.SphereGeometry(0.4, 10, 8), dark),
  }));
  const hp = new THREE.Vector3(), ft = new THREE.Vector3(), kn = new THREE.Vector3(), d = new THREE.Vector3(), n = new THREE.Vector3();
  return {
    root, joints: J, stride: 9, shadow: 10,
    gait: (ph, k) => ({ "body.py": Math.sin(ph * 2) * 0.25 * k, "body.rz": Math.sin(ph) * 0.03 * k }),
    acts: {
      idle: (t) => ({ "body.ry": Math.sin(t * 0.02) * 0.1, "head.ry": Math.sin(t * 0.031) * 0.45, "head.rx": Math.sin(t * 0.05) * 0.08, "body.py": Math.sin(t * 0.05) * 0.15 }),
      lower: (t) => { const u = ramp(t, 0, 24); return { "body.py": -6 * u, "body.rx": 0.15 * u, "head.rx": 0.45 * u, "head.ry": Math.sin(t * 0.04) * 0.2 * u }; },
      shriek: (t, f) => { const u = ramp(t, 0, 8); return { "head.rx": -0.6 * u + Math.sin(f * 2.3) * 0.04 * u, "body.py": 0.8 * u, "body.rx": -0.12 * u }; },
      stomp: (t) => { const up = ramp(t, 0, 12), dn = ramp(t, 16, 4); return { stomp: up - dn, "body.rx": 0.1 * (up - dn), "head.rx": 0.2 * up }; },
    },
    after: (pose, ph, k) => {
      body.updateMatrix();
      for (const l of legs) {
        hp.copy(l.hip).applyMatrix4(body.matrix);
        const u = ((((ph + l.off) / (Math.PI * 2)) % 1) + 1) % 1;
        let z: number, y = 0;
        if (u < beta) z = sweep / 2 - sweep * (u / beta);
        else { const w = (u - beta) / (1 - beta); z = -sweep / 2 + sweep * w; y = Math.sin(Math.PI * w) * 2.2; }
        ft.copy(l.rest); ft.z += z * k; ft.y += y * k;
        if (l.lifted) { ft.y += (pose.stomp ?? 0) * 6; ft.z += (pose.stomp ?? 0) * 2.5; }
        d.subVectors(ft, hp);
        const L = THREE.MathUtils.clamp(d.length(), Math.abs(A - B) + 0.01, A + B - 0.01);
        d.normalize();
        n.set(hp.x, 0, hp.z).normalize(); n.y += 1.3;
        n.addScaledVector(d, -n.dot(d)).normalize();
        const x = (A * A - B * B + L * L) / (2 * L), yk = Math.sqrt(Math.max(0, A * A - x * x));
        kn.copy(hp).addScaledVector(d, x).addScaledVector(n, yk);
        place(l.thigh, hp, kn); place(l.shin, kn, ft); l.knee.position.copy(kn);
      }
    },
  };
};

// ---------------------------------------------------------------- brute
// One-eyed ogre, about 12.5 studs with horns (2.4 people): huge belly, short legs, long arms, tusks, loincloth.
// `look` [x, y] moves the pupil (-1..1). Acts: idle, roar, smash, grab, laugh.
const brute = (p: Record<string, any>): Rig => {
  const J: Record<string, THREE.Object3D> = {}, root = new THREE.Group(), col = p.color ?? "#6f8f3a";
  const skin = mat(col), dark = mat(tone(col, 0.7)), cloth = mat(p.cloth ?? "#6b4a2b", 0.9), bone = mat("#efe6cf", 0.5);
  const hips = joint(J, "hips", root, [0, 3.6, 0]);
  part(hips, box(4.9, 1.0, 3.9), cloth, [0, 0.2, 0.1]);
  for (const [S, sx] of LR) {
    const th = joint(J, `${S}thigh`, hips, [sx * 1.4, 0, 0]);
    part(th, box(1.6, 1.7, 1.6), skin, [0, -0.85, 0]);
    const kn = joint(J, `${S}knee`, th, [0, -1.7, 0]);
    part(kn, box(1.5, 1.4, 1.5), skin, [0, -0.7, 0]);
    part(kn, box(1.9, 0.5, 2.4), dark, [0, -1.65, 0.25]);
  }
  const spine = joint(J, "spine", hips, [0, 0.3, 0], [0.1, 0, 0]);
  part(spine, box(4.8, 3.6, 3.8), skin, [0, 1.8, 0.25]);
  part(spine, box(3.0, 2.0, 0.3), mat(tone(col, 1.2)), [0, 1.9, 2.2]);
  part(spine, box(5.4, 2.6, 3.2), skin, [0, 4.6, -0.1]);
  part(spine, box(4.95, 0.4, 3.95), mat("#3a2a1a"), [0, 0.5, 0.25]);
  const neck = joint(J, "neck", spine, [0, 5.8, 0.3], [-0.1, 0, 0]);
  part(neck, box(3.2, 2.6, 2.8), skin, [0, 1.1, 0.4]);
  part(neck, new THREE.SphereGeometry(0.75, 16, 12), mat("#f4f1e6", 0.4), [0, 1.5, 1.6]).scale.z = 0.6;
  const look = (p.look ?? [0, 0]) as [number, number];
  const pupil = joint(J, "pupil", neck, [look[0] * 0.3, 1.5 - look[1] * 0.25, 2.04]);
  part(pupil, new THREE.SphereGeometry(0.34, 12, 8), mat(p.eyes ?? "#c8302a", 0.4)).scale.z = 0.4;
  part(pupil, new THREE.SphereGeometry(0.17, 10, 8), mat("#0c0a0a", 0.3), [0, 0, 0.1]).scale.z = 0.4;
  part(neck, box(2.4, 0.45, 0.6), dark, [0, 2.35, 1.75], [0.2, 0, 0]);
  for (const sx of [-1, 1]) part(neck, cone(0.35, 1.5), bone, [sx * 1.25, 2.7, 0.2], [0, 0, -sx * 0.5]);
  part(neck, box(2.4, 0.3, 0.1), mat("#1a0c0a", 1), [0, 0.3, 1.81]);
  const jaw = joint(J, "jaw", neck, [0, 0.2, -0.2]);
  part(jaw, box(2.8, 0.8, 2.6), skin, [0, -0.35, 1.0]);
  for (const sx of [-1, 1]) part(jaw, cone(0.2, 0.8), bone, [sx * 0.9, 0.35, 2.15]);
  for (const [S, sx] of LR) {
    const sh = joint(J, `${S}sh`, spine, [sx * 3.0, 4.9, 0], [-0.1, 0, sx * 0.15]);
    part(sh, box(1.9, 1.6, 1.9), skin, [sx * 0.1, 0.1, 0]);
    part(sh, box(1.5, 2.8, 1.5), skin, [0, -1.4, 0]);
    const el = joint(J, `${S}el`, sh, [0, -2.8, 0], [-0.3, 0, 0]);
    part(el, box(1.7, 2.6, 1.7), skin, [0, -1.3, 0]);
    part(el, box(1.8, 0.5, 1.8), cloth, [0, -0.6, 0]);
    const hand = joint(J, `${S}hand`, el, [0, -2.6, 0]);
    part(hand, box(2.0, 1.6, 2.0), dark, [0, -0.8, 0]);
  }
  return {
    root, joints: J, stride: 5.6, shadow: 7,
    gait: bipedGait(0.4, 0.6, 0.2, 0.12, 0.3),
    acts: {
      idle: (t) => ({ "spine.rx": Math.sin(t * 0.06) * 0.03, "neck.ry": Math.sin(t * 0.02) * 0.2, "pupil.px": Math.sin(t * 0.03) * 0.12, "jaw.rx": 0.05 }),
      roar: (t, f) => roarPose(t, f, 0.9),
      smash: (t) => slamPose(t, 0.6),
      grab: (t) => grabPose(t),
      laugh: (t, f) => {
        const u = ramp(t, 0, 8), b = Math.sin(f * 0.9);
        return {
          "spine.rx": (-0.25 + b * 0.06) * u, "neck.rx": -0.35 * u, "jaw.rx": (0.35 + b * 0.2) * u, "hips.py": Math.abs(b) * 0.15 * u,
          "Lsh.rx": -0.6 * u, "Rsh.rx": -0.6 * u, "Lel.rx": -1.0 * u, "Rel.rx": -1.0 * u,
        };
      },
    },
  };
};

// ---------------------------------------------------------------- yeti
// Shaggy white beast of the snow, about 11 studs: hunched, long arms with claws, blue face, icy glowing eyes, horns.
// Acts: idle, roar, chest (pounds its chest), smash, grab.
const yeti = (p: Record<string, any>): Rig => {
  const J: Record<string, THREE.Object3D> = {}, root = new THREE.Group(), col = p.color ?? "#e8eef2";
  const fur = mat(col, 0.95), shag = mat(tone(col, 0.82), 0.95), face = mat(p.face ?? "#5b6b82", 0.6), eye = glow(p.eyes ?? "#7fe0ff", 2), bone = mat("#f4efe2", 0.5);
  const hips = joint(J, "hips", root, [0, 4.6, 0]);
  part(hips, box(3.6, 1.4, 2.6), fur);
  for (const [S, sx] of LR) {
    const th = joint(J, `${S}thigh`, hips, [sx * 1.15, -0.3, 0], [-0.1, 0, 0]);
    part(th, box(1.6, 2.2, 1.7), fur, [0, -1.1, 0]);
    const kn = joint(J, `${S}knee`, th, [0, -2.2, 0], [0.2, 0, 0]);
    part(kn, box(1.5, 1.8, 1.6), fur, [0, -0.9, 0]);
    part(kn, box(1.9, 0.5, 2.6), face, [0, -1.95, 0.35], [-0.1, 0, 0]);
  }
  const spine = joint(J, "spine", hips, [0, 0.6, 0], [0.3, 0, 0]);
  part(spine, box(4.6, 4.4, 3.0), fur, [0, 2.2, 0]);
  part(spine, box(2.8, 2.6, 0.2), shag, [0, 2.0, 1.55]);
  for (let i = 0; i < 6; i++) part(spine, box(0.9, 0.5, 0.9), shag, [-2 + i * 0.8, 4.4, -1.3], [0.4, 0, i % 2 ? 0.3 : -0.3]);
  const neck = joint(J, "neck", spine, [0, 4.2, 0.7], [-0.3, 0, 0]);
  part(neck, box(2.4, 2.2, 2.2), fur, [0, 0.9, 0.5]);
  part(neck, box(1.7, 1.4, 0.1), face, [0, 0.8, 1.62]);
  for (const sx of [-1, 1]) {
    part(neck, box(0.35, 0.18, 0.06), eye, [sx * 0.42, 1.05, 1.68], [0, 0, sx * 0.2]);
    part(neck, cone(0.3, 1.4), bone, [sx * 0.9, 2.1, 0.0], [-0.6, 0, -sx * 0.4]);
    part(neck, cone(0.1, 0.4), bone, [sx * 0.35, 0.2, 1.69], [Math.PI, 0, 0]);
  }
  part(neck, box(2.2, 0.45, 0.5), shag, [0, 1.6, 1.5]);
  part(neck, box(1.2, 0.25, 0.08), mat("#120c14", 1), [0, 0.4, 1.67]);
  const jaw = joint(J, "jaw", neck, [0, 0.35, 0.6]);
  part(jaw, box(1.5, 0.4, 1.0), face, [0, -0.15, 0.6]);
  for (const [S, sx] of LR) {
    const sh = joint(J, `${S}sh`, spine, [sx * 2.6, 3.9, 0], [-0.3, 0, sx * 0.12]);
    part(sh, box(1.9, 1.3, 1.9), shag, [sx * 0.1, 0.15, 0], [0, 0, sx * 0.2]);
    part(sh, box(1.5, 3.0, 1.6), fur, [0, -1.5, 0]);
    const el = joint(J, `${S}el`, sh, [0, -3.0, 0], [-0.3, 0, 0]);
    part(el, box(1.6, 2.8, 1.7), fur, [0, -1.4, 0]);
    const hand = joint(J, `${S}hand`, el, [0, -2.8, 0]);
    part(hand, box(1.8, 1.2, 1.8), face, [0, -0.6, 0]);
    for (const cx of [-0.5, 0, 0.5]) part(hand, cone(0.14, 0.7, 4), bone, [cx, -1.45, 0.3], [Math.PI - 0.3, 0, 0]);
  }
  return {
    root, joints: J, stride: 7, shadow: 7.5,
    gait: bipedGait(0.4, 0.6, 0.2, 0.08, 0.3),
    acts: {
      idle: (t) => ({ "spine.rx": Math.sin(t * 0.05) * 0.03, "neck.ry": Math.sin(t * 0.019) * 0.25, "jaw.rx": 0.05 + Math.sin(t * 0.07) * 0.03 }),
      roar: (t, f) => roarPose(t, f, 1.2),
      chest: (t, f) => {   // fists take turns hitting the middle of the chest; w = 1 is the hit
        const u = ramp(t, 0, 8), b = Math.sin(f * 0.7), o: Pose = { "spine.rx": -0.15 * u, "neck.rx": -0.25 * u, "jaw.rx": 0.5 * u };
        for (const [S, sx] of LR) {
          const w = 0.5 + 0.5 * b * sx;
          Object.assign(o, { [`${S}sh.rx`]: -0.2 * u, [`${S}sh.rz`]: sx * 0.25 * (1 - w) * u, [`${S}el.rx`]: -(1.6 + 0.4 * w) * u, [`${S}el.rz`]: -sx * (0.45 + 0.5 * w) * u });
        }
        return o;
      },
      smash: (t) => slamPose(t, 0.8),
      grab: (t) => grabPose(t),
    },
  };
};

// ---------------------------------------------------------------- hound
// Four-legged beast, 7.5 studs at the shoulder and 12 long (bigger than a car): bony spikes along the back, glowing
// eyes, a jaw full of teeth. Trots with diagonal legs. Acts: idle, growl, howl, bark, pounce (leaps 7 studs forward).
const hound = (p: Record<string, any>): Rig => {
  const J: Record<string, THREE.Object3D> = {}, root = new THREE.Group(), col = p.color ?? "#3d3236";
  const fur = mat(col), dark = mat(tone(col, 0.6)), eye = glow(p.eyes ?? "#ff5a1f", 2), bone = mat("#e9e2cf", 0.5), mouth = mat("#1a0808", 1);
  const body = joint(J, "body", root, [0, 0, 0]);
  const chest = joint(J, "chest", body, [0, 6.2, 1.4]);
  part(chest, box(3.2, 3.2, 3.8), fur);
  part(body, box(2.7, 2.6, 4.2), fur, [0, 6.0, -2.4]);
  for (let i = 0; i < 6; i++) part(body, cone(0.25, 1.0, 4), bone, [0, 7.65 - (i > 2 ? 0.3 : 0), 2.4 - i * 1.1], [-0.5, 0, 0]);
  const neck = joint(J, "neck", chest, [0, 1.2, 1.8], [0.2, 0, 0]);
  part(neck, box(1.8, 1.8, 1.8), fur, [0, 0.4, 0.6]);
  part(neck, box(2.3, 1.9, 2.4), fur, [0, 0.7, 1.8]);
  part(neck, box(1.6, 1.0, 1.9), fur, [0, 0.3, 3.6]);
  part(neck, box(0.6, 0.4, 0.3), dark, [0, 0.7, 4.55]);
  part(neck, box(1.5, 0.12, 1.6), mouth, [0, -0.18, 3.7]);
  for (const sx of [-1, 1]) {
    part(neck, box(0.36, 0.2, 0.06), eye, [sx * 0.62, 1.15, 3.01], [0, 0, sx * 0.25]);
    part(neck, cone(0.35, 1.0, 4), dark, [sx * 0.7, 2.0, 1.4], [0, 0, -sx * 0.2]);
  }
  for (let i = 0; i < 5; i++) part(neck, cone(0.08, 0.35, 4), bone, [-0.5 + i * 0.25, -0.3, 4.45], [Math.PI, 0, 0]);
  const jaw = joint(J, "jaw", neck, [0, -0.1, 2.0]);
  part(jaw, box(1.5, 0.45, 2.4), fur, [0, -0.25, 1.3]);
  for (let i = 0; i < 4; i++) part(jaw, cone(0.07, 0.3, 4), bone, [-0.4 + i * 0.27, 0.05, 2.3]);
  const LEGS = [["LF", 1.3, 5.6, 2.4], ["RF", -1.3, 5.6, 2.4], ["LB", 1.1, 5.4, -3.6], ["RB", -1.1, 5.4, -3.6]] as const;
  for (const [n, x, y, z] of LEGS) {
    const th = joint(J, `${n}thigh`, body, [x, y, z], [-0.05, 0, 0]);
    part(th, box(0.95, 3.0, 1.1), fur, [0, -1.5, 0]);
    const lo = joint(J, `${n}low`, th, [0, -3.0, 0], [0.1, 0, 0]);
    part(lo, box(0.75, 2.4, 0.85), fur, [0, -1.2, 0]);
    part(lo, box(1.2, 0.5, 1.4), dark, [0, -2.5, 0.3]);
    for (const cx of [-0.35, 0, 0.35]) part(lo, cone(0.08, 0.35, 4), bone, [cx, -2.55, 1.1], [Math.PI / 2, 0, 0]);
  }
  const tail = joint(J, "tail", body, [0, 6.6, -4.4], [-0.5, 0, 0]);
  part(tail, box(0.5, 0.5, 3.2), fur, [0, 0, -1.6]);
  part(tail, cone(0.25, 0.8, 4), bone, [0, 0, -3.5], [-Math.PI / 2, 0, 0]);
  const legs = (o: Pose, f: (n: string, front: boolean) => [number, number]) => {
    for (const [n] of LEGS) { const [a, b] = f(n, n[1] === "F"); o[`${n}thigh.rx`] = (o[`${n}thigh.rx`] ?? 0) + a; o[`${n}low.rx`] = (o[`${n}low.rx`] ?? 0) + b; }
    return o;
  };
  return {
    root, joints: J, stride: 11, shadow: 9,
    gait: (ph, k) => legs({ "body.py": -Math.abs(Math.sin(ph)) * 0.2 * k, "chest.rx": Math.sin(ph * 2) * 0.03 * k, "tail.ry": Math.sin(ph) * 0.3 * k, "neck.rx": Math.sin(ph * 2) * 0.05 * k },
      (n) => { const q = ph + (n === "LF" || n === "RB" ? 0 : Math.PI); return [Math.sin(q) * 0.5 * k, Math.max(0, -Math.cos(q)) * 0.9 * k]; }),
    acts: {
      idle: (t) => ({ "chest.py": Math.sin(t * 0.12) * 0.05, "neck.ry": Math.sin(t * 0.02) * 0.3, "tail.ry": Math.sin(t * 0.25) * 0.25, "jaw.rx": 0.08 + Math.sin(t * 0.4) * 0.05 }),
      growl: (t, f) => { const u = ramp(t, 0, 10); return legs({ "body.py": -0.6 * u, "chest.rx": 0.15 * u, "neck.rx": 0.35 * u, "jaw.rx": (0.25 + Math.sin(f * 1.5) * 0.03) * u, "tail.rx": 0.5 * u }, (n, fr) => [fr ? -0.2 * u : 0.15 * u, fr ? 0 : 0.2 * u]); },
      howl: (t) => { const u = ramp(t, 0, 14); return { "neck.rx": -1.1 * u, "jaw.rx": 0.5 * u, "chest.rx": -0.25 * u, "body.py": 0.2 * u, "tail.rx": -0.2 * u }; },
      bark: (t) => ({ "jaw.rx": t < 36 ? 0.45 * Math.abs(Math.sin(t * 0.35)) : 0.08, "neck.rx": t < 36 ? -0.15 * Math.abs(Math.sin(t * 0.35)) : 0, "chest.rx": 0.05 }),
      pounce: (t) => {
        const c = ramp(t, 0, 10) - ramp(t, 12, 3), s = THREE.MathUtils.clamp((t - 12) / 18, 0, 1), air = t > 12 && t < 30 ? Math.sin(Math.PI * s) : 0;
        return legs({ "body.py": -1.2 * c + 4 * air, "body.pz": 7 * smooth(s), "body.rx": -0.15 * air + 0.1 * c, "jaw.rx": 0.6 * air + 0.1, "neck.rx": -0.2 * air, "tail.rx": -0.4 * air },
          (n, fr) => [fr ? -0.3 * c - 1.0 * air : 0.4 * c + 0.8 * air, 0.6 * c]);
      },
    },
  };
};

// ---------------------------------------------------------------- treant
// Walking tree, about 16 studs with its crown (3 people): bark trunk with a face, branch arms with twig fingers,
// root feet. `leaves` = crown colour. Acts: idle, roar, slam, grab.
const treant = (p: Record<string, any>): Rig => {
  const J: Record<string, THREE.Object3D> = {}, root = new THREE.Group(), col = p.color ?? "#5d412c", lc = p.leaves ?? "#3f7f36";
  const bark = mat(col, 0.95), barkD = mat(tone(col, 0.65), 0.95), leaf = mat(lc, 0.9), leaf2 = mat(tone(lc, 0.75), 0.9), eye = glow(p.eyes ?? "#c8ff6a", 2), hollow = mat("#140c06", 1);
  const hips = joint(J, "hips", root, [0, 4.8, 0]);
  part(hips, cyl(1.6, 1.5, 1.4), bark);
  for (const [S, sx] of LR) {
    const th = joint(J, `${S}thigh`, hips, [sx * 1.0, -0.3, 0], [-0.05, 0, 0]);
    part(th, cyl(0.85, 0.8, 2.4), bark, [0, -1.2, 0]);
    const kn = joint(J, `${S}knee`, th, [0, -2.4, 0], [0.1, 0, 0]);
    part(kn, cyl(0.75, 0.95, 2.0), bark, [0, -1.0, 0]);
    for (const a of [-0.7, 0, 0.7]) part(kn, cone(0.35, 1.5), barkD, [Math.sin(a) * 0.9, -2.0, Math.cos(a) * 0.9], [Math.PI / 2 - 0.25, 0, -a]);
  }
  const spine = joint(J, "spine", hips, [0, 0.5, 0], [0.05, 0, 0]);
  part(spine, cyl(1.5, 1.9, 6.5), bark, [0, 3.25, 0]);
  for (let i = 0; i < 7; i++) { const a = (i / 7) * Math.PI * 2 + 0.4; part(spine, box(0.3, 5.5, 0.25), barkD, [Math.sin(a) * 1.68, 3.1, Math.cos(a) * 1.68], [0, a, 0]); }
  for (const sx of [-1, 1]) {
    part(spine, box(0.5, 0.25, 0.08), eye, [sx * 0.55, 5.0, 1.62], [0, 0, sx * 0.3]);
    part(spine, box(0.7, 0.3, 0.35), barkD, [sx * 0.55, 5.35, 1.55], [0, 0, sx * 0.35]);
  }
  part(spine, box(1.2, 0.5, 0.2), hollow, [0, 3.9, 1.66]);
  const jaw = joint(J, "jaw", spine, [0, 3.7, 1.4]);
  part(jaw, box(1.3, 0.35, 0.5), bark, [0, -0.15, 0.32]);
  const crown = joint(J, "crown", spine, [0, 6.6, 0]);
  for (const [x, y, z, r, k] of [[0, 1.6, 0, 2.6, 0], [1.8, 0.8, 0.4, 1.8, 1], [-1.8, 0.9, 0.2, 1.9, 1], [0.6, 2.8, -0.6, 1.8, 0], [-0.8, 0.6, -1.4, 1.7, 1], [0.2, 0.4, 1.4, 1.5, 0]] as const)
    part(crown, new THREE.IcosahedronGeometry(r, 0), k ? leaf2 : leaf, [x, y, z]);
  for (const [S, sx] of LR) {
    const sh = joint(J, `${S}sh`, spine, [sx * 1.9, 5.6, 0], [0, 0, sx * 0.35]);
    part(sh, cyl(0.45, 0.55, 3.6), bark, [0, -1.8, 0]);
    part(sh, new THREE.IcosahedronGeometry(0.9, 0), leaf, [sx * 0.3, 0.2, 0]);
    const el = joint(J, `${S}el`, sh, [0, -3.6, 0], [-0.3, 0, 0]);
    part(el, cyl(0.32, 0.42, 3.2), bark, [0, -1.6, 0]);
    const hand = joint(J, `${S}hand`, el, [0, -3.2, 0]);
    for (const [cx, a] of [[-0.25, 0.3], [-0.08, 0.1], [0.08, -0.1], [0.25, -0.3]] as const) part(hand, cyl(0.06, 0.13, 1.5, 5), barkD, [cx, -0.7, 0.1], [-0.2, 0, a]);
  }
  return {
    root, joints: J, stride: 5.5, shadow: 7,
    gait: (ph, k) => add(bipedGait(0.28, 0.4, 0.15, 0.05, 0.2)(ph, k), { "crown.rz": -Math.sin(ph) * 0.05 * k }),
    acts: {
      idle: (t) => ({ "crown.rz": Math.sin(t * 0.03) * 0.05, "crown.rx": Math.sin(t * 0.021) * 0.04, "Lsh.rz": Math.sin(t * 0.04) * 0.05, "Rsh.rz": -Math.sin(t * 0.04 + 1) * 0.05 }),
      roar: (t, f) => ({ ...roarPose(t, f, 0.8), "jaw.rx": 0.7 * ramp(t, 0, 10), "crown.rz": Math.sin(f * 1.3) * 0.06 * ramp(t, 0, 10) }),
      slam: (t) => slamPose(t, 0.6),
      grab: (t) => grabPose(t),
    },
  };
};

// ---------------------------------------------------------------- floater
// Giant floating eyeball (5 studs across) with eyelids, horns and hanging tentacles, hovering 9 studs up.
// `eyes` = iris colour, `beam` = laser colour. Acts: idle (looks around, blinks), stare, blink, angry, beam (laser from
// the pupil, tilted `aim` radians down: 0.4 hits a person 11 studs in front).
const floater = (p: Record<string, any>): Rig => {
  const J: Record<string, THREE.Object3D> = {}, root = new THREE.Group(), col = p.color ?? "#6a3a72", R = 2.6;
  const skin = new THREE.MeshStandardMaterial({ color: col, roughness: 0.7, flatShading: true, side: THREE.DoubleSide });
  const body = joint(J, "body", root, [0, 9, 0]);
  part(body, new THREE.SphereGeometry(R, 32, 24), mat("#f3efe4", 0.35));
  const look = joint(J, "look", body, [0, 0, 0]);
  const irisC = new THREE.Color(p.eyes ?? "#3fc86a");
  part(look, cyl(1.05, 1.05, 0.12, 32), new THREE.MeshStandardMaterial({ color: irisC, roughness: 0.4, emissive: irisC, emissiveIntensity: 0.35 }), [0, 0, R - 0.02], [Math.PI / 2, 0, 0]);
  const pupil = joint(J, "pupil", look, [0, 0, R + 0.05]);
  part(pupil, cyl(0.5, 0.5, 0.1, 24), mat("#0b0a0c", 0.3), [0, 0, 0], [Math.PI / 2, 0, 0]);
  const beam = part(look, cyl(0.3, 0.3, 1, 16), glow(p.beam ?? "#ff4040", 2.2), [0, 0, R], [Math.PI / 2, 0, 0]);
  beam.castShadow = false;
  joint(J, "lidU", body, [0, 0, 0], [-0.75, 0, 0]).add(new THREE.Mesh(new THREE.SphereGeometry(R * 1.06, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), skin));
  joint(J, "lidD", body, [0, 0, 0], [0.75, 0, 0]).add(new THREE.Mesh(new THREE.SphereGeometry(R * 1.06, 32, 16, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), skin));
  for (let i = 0; i < 6; i++) {
    const a = -1.2 + i * 0.48;
    part(body, cone(0.35, 1.6), skin, [Math.sin(a) * R * 0.75, Math.cos(a) * R * 0.75, -R * 0.62], [-0.9, 0, -a]);
  }
  const ten = Array.from({ length: 6 }, (_, j) => {
    const a = (j / 6) * Math.PI * 2;
    return { a, segs: Array.from({ length: 15 }, (_, i) => part(body, new THREE.SphereGeometry(0.46 - i * 0.017, 10, 8), skin)) };
  });
  const blinkAt = (t: number) => { const c = t % 110; return c < 3 ? c / 3 : c < 6 ? (6 - c) / 3 : 0; };
  return {
    root, joints: J, stride: 10, shadow: 5,
    gait: (_ph, k, f) => ({ "body.py": Math.sin(f * 0.05) * 0.4, "body.rx": 0.25 * k }),
    acts: {
      idle: (t) => { const b = blinkAt(t); return { "look.ry": Math.sin(t * 0.03) * 0.5, "look.rx": Math.sin(t * 0.041) * 0.25, "lidU.rx": 0.75 * b, "lidD.rx": -0.75 * b }; },
      stare: (t) => { const u = ramp(t, 0, 8); return { "pupil.s": -0.45 * u, "lidU.rx": -0.2 * u, "lidD.rx": 0.2 * u }; },
      blink: (t) => { const b = Math.sin(Math.PI * THREE.MathUtils.clamp(t / 14, 0, 1)); return { "lidU.rx": 0.75 * b, "lidD.rx": -0.75 * b }; },
      angry: (t, f) => { const u = ramp(t, 0, 8); return { "lidU.rx": 0.5 * u, "lidD.rx": -0.3 * u, "body.rz": Math.sin(f * 1.7) * 0.04 * u, "pupil.s": -0.3 * u }; },
      beam: (t) => { const u = ramp(t, 0, 8); return { "look.rx": (p.aim ?? 0.4) * u, "pupil.s": -0.4 * u, "lidU.rx": 0.3 * u, "lidD.rx": -0.2 * u, beam: ramp(t, 8, 4) }; },
    },
    after: (pose, _ph, _k, f) => {
      const w = pose.beam ?? 0;
      beam.visible = w > 0.01;
      beam.scale.set(w, 30, w); beam.position.z = R + 15;
      for (const [j, t] of ten.entries()) t.segs.forEach((s, i) => {
        const sw = Math.sin(f * 0.05 + i * 0.36 + j) * 0.072 * i;
        s.position.set(Math.cos(t.a) * 1.5 + sw, -2.0 - i * 0.44, Math.sin(t.a) * 1.5 + Math.cos(f * 0.04 + i * 0.3 + j * 2) * 0.06 * i);
      });
    },
  };
};

// ---------------------------------------------------------------- worm
// Giant worm bursting out of a hole in the ground: 17 studs of ringed body with back spikes and a round mouth lined
// with teeth. Acts: hidden (still underground), rise (bursts out, about 36 frames), idle, roar (bends its open mouth
// towards the way it faces), strike (lunges forward and down, then back), dive (sinks back in).
const worm = (p: Record<string, any>, seed: number): Rig => {
  const root = new THREE.Group(), col = p.color ?? "#b8875a", r = rng(seed + 7);
  const skin = mat(col, 0.85), band = mat(tone(col, 0.7), 0.85), bone = mat("#f2ead8", 0.45);
  const N = 16, L = 17, seg = L / N;
  const segs = Array.from({ length: N }, (_, i) => {
    const rad = 1.9 - 0.45 * (i / N), m = part(root, cyl(rad, rad, seg * 1.12, 12), i % 2 ? band : skin);
    if (i % 2 === 0 && i > 1) part(m, cone(0.25, 0.9, 4), bone, [0, 0, -rad - 0.25], [-Math.PI / 2, 0, 0]);
    return m;
  });
  const head = new THREE.Group(), mouth = new THREE.Group();
  root.add(head); head.add(mouth);
  part(head, cyl(1.5, 1.55, 1.0, 14), skin, [0, 0.1, 0]);
  part(head, new THREE.CircleGeometry(1.3, 24), mat("#2a0808", 1), [0, 0.62, 0], [-Math.PI / 2, 0, 0]);
  part(head, new THREE.CircleGeometry(0.55, 16), glow(p.eyes ?? "#ff6a2a", 1.4), [0, 0.64, 0], [-Math.PI / 2, 0, 0]);
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2, t = part(mouth, cone(0.16, 0.7, 4), bone, [Math.cos(a) * 1.2, 0.7, Math.sin(a) * 1.2]);
    t.quaternion.setFromUnitVectors(UP, new THREE.Vector3(-Math.cos(a), 1.1, -Math.sin(a)).normalize());
  }
  part(root, new THREE.CircleGeometry(3.2, 32), mat("#1a120c", 1), [0, 0.04, 0], [-Math.PI / 2, 0, 0]).castShadow = false;
  for (let i = 0; i < 11; i++) {
    const a = (i / 11) * Math.PI * 2 + r() * 0.3, d = 3.0 + r() * 0.8, s = 0.5 + r() * 0.7;
    part(root, box(s * 1.4, s, s * 1.2), mat("#6b5a48", 0.95), [Math.cos(a) * d, s * 0.35, Math.sin(a) * d], [r(), a, r() * 0.5]);
  }
  const pos = new THREE.Vector3(), dir = new THREE.Vector3();
  return {
    root, joints: {}, stride: 10, shadow: 6,
    gait: () => ({}),
    acts: {
      hidden: () => ({ e: 0 }),
      rise: (t) => { const o = ramp(t, 30, 8) - ramp(t, 50, 10); return { e: ramp(t, 0, 36), open: 0.6 * o, back: 0.5 * o }; },
      idle: () => ({ e: 1 }),
      roar: (t) => { const u = ramp(t, 0, 10); return { e: 1, open: u, bow: u }; },
      strike: (t) => ({ e: 1, lunge: ramp(t, 0, 7) - ramp(t, 14, 12), open: ramp(t, 0, 5) - ramp(t, 14, 8) }),
      dive: (t) => ({ e: 1 - ramp(t, 0, 30) }),
    },
    after: (pose, _ph, _k, f) => {
      const e = THREE.MathUtils.clamp(pose.e ?? 1, 0, 1), lunge = pose.lunge ?? 0, open = pose.open ?? 0, back = pose.back ?? 0, bow = pose.bow ?? 0;
      pos.set(0, -L * (1 - e) - 0.8, 0);
      for (let i = 0; i <= N; i++) {
        const u = i / N;
        const fwd = 0.35 * u * u + lunge * 1.9 * u * u * u - back * 0.5 * u * u + bow * 1.1 * u * u * u + Math.sin(f * 0.035 + u * 2.5) * 0.08 * u;
        const side = Math.sin(f * 0.04 + u * 3 + 1) * 0.18 * u * (1 - lunge * 0.7);
        dir.set(Math.sin(side), Math.cos(fwd) * Math.cos(side), Math.sin(fwd) * Math.cos(side)).normalize();
        if (i < N) { segs[i].position.copy(pos).addScaledVector(dir, seg / 2); segs[i].quaternion.setFromUnitVectors(UP, dir); }
        pos.addScaledVector(dir, i < N ? seg : 0);
      }
      head.position.copy(pos); head.quaternion.setFromUnitVectors(UP, dir);
      mouth.scale.set(1 + 0.35 * open, 1, 1 + 0.35 * open);
    },
  };
};

// ---------------------------------------------------------------- tentacles
// Sea-monster tentacles (14 studs) rising from the water or the ground in a fan in front of `pos`: `count` (4),
// `spread` (5), `color`, `suckers`. Acts: hidden, rise, idle, slam (rear back, then crash down forward), grab (tips
// curl), sink.
const tentacles = (p: Record<string, any>, seed: number): Rig => {
  const root = new THREE.Group(), n = p.count ?? 4, spread = p.spread ?? 5, r = rng(seed + 11), N = 18;
  const skin = mat(p.color ?? "#8a2f5e", 0.55), sucker = mat(p.suckers ?? "#f0b4c8", 0.5);
  const arms = Array.from({ length: n }, (_, j) => {
    const a = n === 1 ? 0 : -1.1 + (2.2 * j) / (n - 1), len = 14 * (0.85 + r() * 0.3);
    return {
      base: new THREE.Vector3(Math.sin(a) * spread, 0, Math.cos(a) * spread * 0.5 - (j % 2) * 1.5),
      out: new THREE.Vector3(Math.sin(a), 0, Math.cos(a) * 0.3).normalize(), ph: r() * 6.28, len,
      segs: Array.from({ length: N }, (_, i) => {   // tapered pieces of one smooth arm, a ball at each bend
        const rad = (u: number) => 1.05 * (1 - u) + 0.15, r0 = rad(i / N), s = part(root, cyl(rad((i + 1) / N), r0, 1, 12), skin);
        part(s, new THREE.SphereGeometry(r0, 12, 8), skin, [0, -0.5, 0]).scale.y = 1 / (len / N * 1.12);
        if (i % 2 === 0) part(s, new THREE.SphereGeometry(r0 * 0.32, 8, 6), sucker, [0, 0, r0 * 0.9]).scale.y = 1 / (len / N * 1.12);
        return s;
      }),
    };
  });
  const pos = new THREE.Vector3(), dir = new THREE.Vector3(), FWD = new THREE.Vector3(0, 0, 1);
  return {
    root, joints: {}, stride: 10, shadow: 0.01,
    gait: () => ({}),
    acts: {
      hidden: () => ({ e: 0 }),
      rise: (t) => ({ e: ramp(t, 0, 30) }),
      idle: () => ({ e: 1 }),
      slam: (t) => ({ e: 1, slam: -0.6 * ramp(t, 0, 10) + 1.6 * ramp(t, 12, 5) }),
      grab: (t) => ({ e: 1, curl: ramp(t, 0, 14) }),
      sink: (t) => ({ e: 1 - ramp(t, 0, 30) }),
    },
    after: (pose, _ph, _k, f) => {
      const e = THREE.MathUtils.clamp(pose.e ?? 1, 0, 1), slam = pose.slam ?? 0, curl = pose.curl ?? 0;
      for (const a of arms) {
        pos.copy(a.base); pos.y = -a.len * (1 - e) - 0.5;
        a.segs.forEach((s, i) => {
          const u = i / N, bo = 0.25 * u + Math.sin(f * 0.06 + u * 4 + a.ph) * 0.35 * u + curl * 2.4 * u * u * u, bf = slam * 2.2 * u * u - 0.15 * u;
          dir.copy(a.out).multiplyScalar(Math.sin(bo)).addScaledVector(UP, Math.cos(bo) * Math.cos(bf)).addScaledVector(FWD, Math.sin(bf)).normalize();
          s.position.copy(pos).addScaledVector(dir, a.len / N / 2);
          s.quaternion.setFromUnitVectors(UP, dir);
          s.scale.y = a.len / N * 1.12;
          pos.addScaledVector(dir, a.len / N);
        });
      }
    },
  };
};

// ---------------------------------------------------------------- shade
// Tall shadow people, 12.5 studs, pitch black with two glowing eyes: one, or a horde of up to 400 for the "hundreds of
// creatures" shot. `count` (1), `pos`, `area` [x0, z0, x1, z1] to scatter a horde, `yaw`, `walk` studs per frame
// toward their facing, `size`, `color`, `eyes`. They sway, and their eyes blink out now and then.
const addShade = (vfx: Registry<VfxBuilder>) => vfx.add("shade", (p, seed) => {
  const n = Math.min(p.count ?? 1, 400), s = p.size ?? 1, r = rng(seed + 5), walk = p.walk ?? 0;
  const P = (p.pos ?? [0, 0, 0]) as number[], [px, pz] = P.length === 2 ? [P[0], P[1]] : [P[0], P[2]];
  const parts: THREE.BufferGeometry[] = [], eyeParts: THREE.BufferGeometry[] = [];
  const add = (list: THREE.BufferGeometry[], w: number, h: number, d: number, x: number, y: number, z: number, rz = 0, rx = 0) => {
    const g = new THREE.BoxGeometry(w, h, d); g.rotateX(rx); g.rotateZ(rz); g.translate(x, y, z); list.push(g);
  };
  for (const sx of [-1, 1]) {
    add(parts, 0.45, 6.2, 0.45, sx * 0.45, 3.1, 0, sx * 0.03);
    add(parts, 0.32, 6.8, 0.32, sx * 1.2, 7.3, 0.35, sx * 0.06);
    for (const dx of [-0.12, 0, 0.12]) add(parts, 0.08, 1.0, 0.08, sx * 1.4 + dx, 3.6, 0.35);
    add(eyeParts, 0.22, 0.12, 0.05, sx * 0.22, 11.8, 0.93);
  }
  add(parts, 1.5, 4.6, 0.8, 0, 8.4, 0.1, 0, 0.12);
  for (let k = 0; k < 4; k++) add(parts, 0.35, 1.6, 0.2, -0.6 + k * 0.4, 5.6, k % 2 ? 0.25 : -0.15, (k - 1.5) * 0.08);
  add(parts, 2.3, 0.5, 0.7, 0, 10.6, 0.25);
  add(parts, 1.0, 1.5, 0.9, 0, 11.6, 0.45, 0, 0.15);
  const body = new THREE.InstancedMesh(mergeGeometries(parts), mat(p.color ?? "#0d0c14", 1), n);
  const eyes = new THREE.InstancedMesh(mergeGeometries(eyeParts), glow(p.eyes ?? "#e8f0ff", 2), n);
  body.castShadow = true; body.frustumCulled = false; eyes.frustumCulled = false;
  const area = p.area as [number, number, number, number] | undefined, yaw0 = THREE.MathUtils.degToRad(p.yaw ?? 0);
  const crowd = Array.from({ length: n }, (_, i) => ({
    x: area ? area[0] + r() * (area[2] - area[0]) : px + (i ? (r() - 0.5) * 8 : 0), z: area ? area[1] + r() * (area[3] - area[1]) : pz + (i ? (r() - 0.5) * 8 : 0),
    yaw: yaw0 + (r() - 0.5) * 0.3, sc: s * (0.85 + r() * 0.3), ph: r() * 6.28, every: 60 + Math.floor(r() * 80), off: Math.floor(r() * 60),
  }));
  const root = new THREE.Group(), o = new THREE.Object3D();
  root.add(body, eyes);
  return {
    object: root,
    update: (f) => {
      crowd.forEach((c, i) => {
        o.position.set(c.x + Math.sin(c.yaw) * walk * f, 0, c.z + Math.cos(c.yaw) * walk * f);
        o.rotation.set(Math.sin(f * 0.03 + c.ph) * 0.03, c.yaw, Math.sin(f * 0.025 + c.ph) * 0.04);
        o.scale.setScalar(c.sc); o.updateMatrix(); body.setMatrixAt(i, o.matrix);
        if ((f + c.off) % c.every < 4) o.scale.setScalar(0.0001);
        o.updateMatrix(); eyes.setMatrixAt(i, o.matrix);
      });
      body.instanceMatrix.needsUpdate = true; eyes.instanceMatrix.needsUpdate = true;
    },
  };
});

// ---------------------------------------------------------------- dragon
// Four-legged dragon, head 11 studs up and 22 studs of wingspan: horns, spikes, a long neck and tail, bat wings and
// fire breath. Acts: idle, roar (wings open), fire (breathes fire forward), flap (beats its wings on the ground),
// fly (rises 7 studs and hovers, wings beating; land with another act).
const dragon = (p: Record<string, any>): Rig => {
  const J: Record<string, THREE.Object3D> = {}, root = new THREE.Group(), col = p.color ?? "#a8322a";
  const skin = mat(col, 0.6), dark = mat(tone(col, 0.6), 0.7), belly = mat(p.belly ?? "#e0b25a", 0.6), bone = mat("#efe6cf", 0.45), eye = glow(p.eyes ?? "#ffd23a", 2);
  const wingM = new THREE.MeshStandardMaterial({ color: tone(col, 0.75), roughness: 0.7, side: THREE.DoubleSide, flatShading: true });
  const body = joint(J, "body", root, [0, 0, 0]);
  const chest = joint(J, "chest", body, [0, 6.8, 1.6]);
  part(chest, box(4.0, 3.6, 4.2), skin);
  part(chest, box(3.0, 0.5, 3.8), belly, [0, -1.85, 0]);
  part(body, box(3.6, 3.2, 4.6), skin, [0, 6.6, -2.6]);
  part(body, box(2.8, 0.5, 4.2), belly, [0, 4.95, -2.6]);
  for (let i = 0; i < 6; i++) part(body, cone(0.35, 1.2, 4), bone, [0, 8.6 - (i > 2 ? 0.4 : 0), 3.2 - i * 1.4], [-0.5, 0, 0]);
  let at: THREE.Object3D = chest;
  for (let i = 0; i < 3; i++) {
    at = joint(J, `n${i}`, at, i === 0 ? [0, 1.2, 1.9] : [0, 0, 1.9], [i === 0 ? -0.75 : 0.2, 0, 0]);
    part(at, box(1.7 - i * 0.15, 1.7 - i * 0.15, 2.3), skin, [0, 0, 1.0]);
    part(at, cone(0.25, 0.8, 4), bone, [0, 0.95, 0.9], [-0.4, 0, 0]);
  }
  const head = joint(J, "head", at, [0, 0, 2.0], [0.55, 0, 0]);
  part(head, box(2.0, 1.5, 2.4), skin, [0, 0.2, 1.0]);
  part(head, box(1.6, 0.9, 2.0), skin, [0, 0.05, 2.9]);
  for (const sx of [-1, 1]) {
    part(head, cone(0.25, 1.8), bone, [sx * 0.6, 1.0, 0.1], [-1.1, 0, -sx * 0.25]);
    part(head, box(0.4, 0.2, 0.06), eye, [sx * 0.62, 0.55, 2.21], [0, 0, sx * 0.25]);
    part(head, box(0.2, 0.15, 0.1), mat("#200a08", 1), [sx * 0.35, 0.4, 3.9]);
  }
  for (let i = 0; i < 5; i++) part(head, cone(0.08, 0.35, 4), bone, [-0.6 + i * 0.3, -0.45, 3.6], [Math.PI, 0, 0]);
  const jaw = joint(J, "jaw", head, [0, -0.45, 0.4]);
  part(jaw, box(1.5, 0.4, 3.3), dark, [0, -0.15, 1.9]);
  for (let i = 0; i < 4; i++) part(jaw, cone(0.07, 0.3, 4), bone, [-0.5 + i * 0.33, 0.1, 3.3]);
  const fireM = [glow("#ffe07a", 1.6), glow("#ff8a2a", 1.5), glow("#ff4a1a", 1.3)].map((m) => Object.assign(m, { transparent: true, opacity: 0.85, depthWrite: false, blending: THREE.AdditiveBlending }));
  const fire = Array.from({ length: 44 }, (_, i) => { const m = part(head, new THREE.IcosahedronGeometry(0.5, 0), fireM[i % 3]); m.castShadow = false; return m; });
  const LEGS = [["LF", 1.8, 6.0, 2.6], ["RF", -1.8, 6.0, 2.6], ["LB", 1.7, 5.8, -3.6], ["RB", -1.7, 5.8, -3.6]] as const;
  for (const [n, x, y, z] of LEGS) {
    const th = joint(J, `${n}thigh`, body, [x, y, z], [-0.05, 0, 0]);
    part(th, box(1.2, 3.2, 1.3), skin, [0, -1.6, 0]);
    const lo = joint(J, `${n}low`, th, [0, -3.2, 0], [0.1, 0, 0]);
    part(lo, box(1.0, 2.6, 1.1), skin, [0, -1.3, 0]);
    part(lo, box(1.5, 0.6, 1.8), dark, [0, -2.6, 0.3]);
    for (const cx of [-0.45, 0, 0.45]) part(lo, cone(0.1, 0.5, 4), bone, [cx, -2.7, 1.35], [Math.PI / 2, 0, 0]);
  }
  at = body;
  for (let i = 0; i < 5; i++) {
    at = joint(J, `t${i}`, at, i === 0 ? [0, 6.9, -4.9] : [0, 0, -2.1], [i === 0 ? 0.25 : 0.05, 0, 0]);
    part(at, box(1.3 - i * 0.2, 1.2 - i * 0.18, 2.3), skin, [0, 0, -1.05]);
    part(at, cone(0.22, 0.7, 4), bone, [0, 0.7 - i * 0.08, -1.0], [-0.5, 0, 0]);
  }
  part(at, cone(0.6, 1.4, 4), bone, [0, 0, -2.6], [-Math.PI / 2, 0, 0]);
  const shape = new THREE.Shape();
  shape.moveTo(0, 0); for (const [x, z] of [[6, 0.2], [9.5, -1.2], [8, -3.2], [5, -4.6], [1.5, -3.5]]) shape.lineTo(x, z); shape.closePath();
  const memb = new THREE.ShapeGeometry(shape); memb.rotateX(Math.PI / 2);
  for (const [S, sx] of LR) {
    // folded: swept back with the membrane hanging down the flank (rx twists it about the arm, so the order is ZYX)
    const w = joint(J, `${S}wing`, chest, [sx * 1.6, 1.5, -0.6], [-1.3, sx * 1.1, sx * 0.35]);
    w.rotation.order = "ZYX";
    w.scale.x = sx;
    part(w, box(6.2, 0.35, 0.35), dark, [3.1, 0, 0]);
    part(w, box(0.25, 0.25, 4.5), dark, [6.0, 0, -1.8], [0, -0.5, 0]);
    part(w, memb, wingM, [0, -0.05, 0]);
  }
  const legs = (o: Pose, f: (n: string, front: boolean) => [number, number]) => {
    for (const [n] of LEGS) { const [a, b] = f(n, n[1] === "F"); o[`${n}thigh.rx`] = (o[`${n}thigh.rx`] ?? 0) + a; o[`${n}low.rx`] = (o[`${n}low.rx`] ?? 0) + b; }
    return o;
  };
  const wings = (spread: number, flap: number): Pose => ({ "Lwing.rx": 1.3 * spread, "Rwing.rx": 1.3 * spread, "Lwing.ry": -1.1 * spread, "Rwing.ry": 1.1 * spread, "Lwing.rz": flap, "Rwing.rz": -flap });
  const tail = (t: number, a: number): Pose => Object.fromEntries([0, 1, 2, 3, 4].map((i) => [`t${i}.ry`, Math.sin(t * 0.05 - i * 0.6) * a]));
  return {
    root, joints: J, stride: 12, shadow: 11,
    gait: (ph, k) => legs({ "body.py": -Math.abs(Math.sin(ph)) * 0.25 * k, "chest.rx": Math.sin(ph * 2) * 0.03 * k, "t0.ry": Math.sin(ph) * 0.2 * k, "n0.rx": Math.sin(ph * 2) * 0.04 * k },
      (n) => { const q = ph + (n === "LF" || n === "RB" ? 0 : Math.PI); return [Math.sin(q) * 0.45 * k, Math.max(0, -Math.cos(q)) * 0.8 * k]; }),
    acts: {
      idle: (t) => ({ ...tail(t, 0.12), "chest.py": Math.sin(t * 0.08) * 0.06, "n0.ry": Math.sin(t * 0.017) * 0.2, "head.ry": Math.sin(t * 0.023) * 0.2, "Lwing.rz": Math.sin(t * 0.06) * 0.04, "Rwing.rz": -Math.sin(t * 0.06) * 0.04 }),
      roar: (t, f) => { const u = ramp(t, 0, 12); return { ...tail(t, 0.2), ...wings(u, 0.45 * u), "n0.rx": -0.35 * u, "head.rx": -0.4 * u + Math.sin(f * 2) * 0.03 * u, "jaw.rx": 0.7 * u, "chest.rx": -0.1 * u }; },
      fire: (t) => { const u = ramp(t, 0, 10); return { ...tail(t, 0.15), ...wings(0.5 * u, 0.1 * u), "n0.rx": 0.15 * u, "head.rx": 0.1 * u, "jaw.rx": 0.55 * u, fire: ramp(t, 8, 5) }; },
      flap: (t, f) => { const u = ramp(t, 0, 10); return { ...tail(t, 0.2), ...wings(u, (0.2 + Math.sin(f * 0.35) * 0.7) * u), "n0.rx": -0.15 * u, "jaw.rx": 0.3 * u }; },
      fly: (t, f) => {
        const u = ramp(t, 0, 20), b = Math.sin(f * 0.35);
        return legs({ ...tail(t, 0.25), ...wings(1, 0.2 + b * 0.75), "body.py": 7 * u + b * 0.4 * u, "body.rx": -0.1 * u, "n0.rx": -0.1 * u },
          (n, fr) => [fr ? -0.6 * u : 0.7 * u, 0.9 * u]);
      },
    },
    after: (pose, _ph, _k, f) => {
      const w = pose.fire ?? 0;
      fire.forEach((m, i) => {
        const u = (f * 0.07 + i / fire.length) % 1, d = 3.6 + u * 15, j = Math.sin(i * 12.9898 + f * 0.3) * u * 1.2;
        m.visible = w > 0.01;
        m.position.set(j, -0.3 - u * 1.5 + Math.cos(i * 4.1 + f * 0.27) * u * 0.8, d);
        m.scale.setScalar((0.5 + u * 3.4) * w);
        m.rotation.set(f * 0.1 + i, i, 0);
      });
    },
  };
};

export const addGiants = (vfx: Registry<VfxBuilder>) => {
  giant(vfx, "stalker", stalker);
  giant(vfx, "golem", golem);
  giant(vfx, "strider", strider);
  giant(vfx, "brute", brute);
  giant(vfx, "yeti", yeti);
  giant(vfx, "hound", hound);
  giant(vfx, "treant", treant);
  giant(vfx, "floater", floater);
  giant(vfx, "worm", worm);
  giant(vfx, "tentacles", tentacles);
  giant(vfx, "dragon", dragon);
  addShade(vfx);
};
