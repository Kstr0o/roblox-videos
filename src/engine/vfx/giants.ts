// Giant monsters (10/12): non-human creatures two to three times taller than a person (an avatar is 5.2 studs tall).
// Stateless like every effect: the pose at frame f comes from f and the parameters only. Common parameters:
//   pos [x, y, z] or [x, z]; path [{f, pos: [x, z]}] walks it like an actor (the steps follow the distance covered);
//   yaw degrees (0 faces +Z; default: the direction of travel); turns [{f, yaw}] turns on the spot;
//   acts [{f, v}] what it does from frame f on (default "idle"), blended over 8 frames; size (1 = default height);
//   color, eyes (glow colour).
import * as THREE from "three";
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
    const rest = Object.values(rig.joints).map((j) => ({ j, r: j.rotation.clone(), p: j.position.clone() }));
    const apply = (pose: Pose) => {
      for (const { j, r, p: q } of rest) { j.rotation.copy(r); j.position.copy(q); }
      for (const key in pose) {
        const dot = key.lastIndexOf("."), j = rig.joints[key.slice(0, dot)], v = pose[key];
        if (!j) continue;
        const ch = key.slice(dot + 1);
        if (ch[0] === "r") j.rotation[ch[1] as "x" | "y" | "z"] += v;
        else if (ch[0] === "p") j.position[ch[1] as "x" | "y" | "z"] += v;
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
        apply(add(pose, rig.gait((dist / (rig.stride * s)) * Math.PI * 2, k, f)));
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
  const side = (S: "L" | "R", pose: Pose) => Object.fromEntries(Object.entries(pose).map(([k, v]) => [`${S}${k}`, v]));
  return {
    root, joints: J, stride: 11, shadow: 5,
    gait: (ph, k) => {
      const o: Pose = { "hips.py": -Math.abs(Math.sin(ph)) * 0.18 * k, "spine.rz": Math.sin(ph) * 0.05 * k, "neck.rz": -Math.sin(ph) * 0.04 * k };
      for (const [S, q] of [["L", ph], ["R", ph + Math.PI]] as const) {
        Object.assign(o, side(S, {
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

export const addGiants = (vfx: Registry<VfxBuilder>) => {
  giant(vfx, "stalker", stalker);
};
