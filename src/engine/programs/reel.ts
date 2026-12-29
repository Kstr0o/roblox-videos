// The reel program: renders a list of shots (shots.json) back to back. Each shot gets its own stage (scene, camera,
// post chain), built the first time one of its frames is requested. Everything is a pure function of the frame.
import * as THREE from "three";
import cast from "../../../data/cast.json";
import { castFile } from "../../schema/cast";
import { shotsFile, type ShotSpec } from "../../schema/shots";
import { evalClip, clips, type Pose } from "../anim/clips";
import { Avatar } from "../avatar/build";
import { heldProp } from "../avatar/props";
import { EXPRESSIONS } from "../avatar/faces";
import { cameraSpeed, evalCamera } from "../camera/eval";
import { ease, evalStep } from "../core/ease";
import { programs, type Engine, type Stage } from "../Engine";
import { applyLook, contactShadow, looks } from "../looks";
import { sets } from "../sets";
import { buildCrowd } from "../avatar/crowd";
import { vfx } from "../vfx";
import { hash01 } from "../core/rng";
import { polish } from "../quality/polish";
import type { Mouth } from "../avatar/faces";

const STRIDE: Record<string, number> = { walk: 4.6, runLeaning: 6.5 }; // studs covered by one loop of the clip
const TALK: Mouth[] = ["bigD", "smallD", "o", "smallD"];                 // mouth shapes cycled while a word is spoken, 3 frames each

/** clips that start softly: no gathering before them */
const CALM = new Set(["rest", "walk", "runLeaning", "sit", "sitFloor", "sadSlump", "thinking", "shyBehind", "hug", "stunned", "lookUpAwe", "freezing", "carry", "presentPlate", "shakeHands", "clapLoop", "cheerLoop", "danceLoop", "dozeStand", "sleepSitL", "sleepSitR", "sleepTable", "holdYawn", "climbUp"]);

const SAMPLES = 8; // the reference smears into about 8 discrete ghost copies
const BLUR_DEG = 0.45, BLUR_MOVE = 0.35; // per-frame camera turn (deg) / travel (studs) above which a frame is blurred

type Built = { stage: Stage; spec: ShotSpec; start: number; update: (local: number) => void; seed: number };

const buildShot = (e: Engine, spec: ShotSpec, start: number, index: number, CAST: ReturnType<typeof castFile.parse>): Built => {
  const scene = new THREE.Scene();
  const camera = e.makeCamera(spec.camera.fov ?? 47);
  const look = { ...looks.get(spec.look), ...(spec.lookOverrides as object | undefined) } as ReturnType<typeof looks.get>;
  const focus = spec.actors[0] ? new THREE.Vector3(spec.actors[0].pos[0], 2, spec.actors[0].pos[1]) : new THREE.Vector3(0, 2, 0);
  applyLook(scene, look, spec.shadow ? new THREE.Vector3(...spec.shadow.focus) : focus, spec.shadow?.extent ?? 14);
  const setFx = sets.get(spec.set)(scene, spec.setParams ?? {}, index * 7919 + 13) ?? [];
  const actors = spec.actors.map((a) => {
    const def = CAST[a.character];
    if (!def) throw new Error(`shot ${spec.id}: unknown character "${a.character}". Known: ${Object.keys(CAST).join(", ")}`);
    for (const c of a.clips ?? []) clips.get(c.clip); // fail early on unknown clips
    for (const f of a.faces ?? []) if (!EXPRESSIONS[f.v]) throw new Error(`shot ${spec.id}: unknown expression "${f.v}"`);
    const av = new Avatar(def, a.faces?.[0]?.v ?? "neutralTalk");
    av.root.position.set(a.pos[0], 0, a.pos[1]);
    av.root.rotation.y = THREE.MathUtils.degToRad(a.yaw ?? 0);
    scene.add(av.root);
    if (a.prop === "spear") {
      // a pole standing on the ground beside the hand, with a small square flag (the arm stays down in the reference)
      const hand = av.handAnchor("R"), g = new THREE.Group();
      const wood = new THREE.MeshStandardMaterial({ color: "#6a4a32", roughness: 0.8 });
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 9, 8), wood);
      pole.position.y = 2.5;
      const tip = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.9, 6), new THREE.MeshStandardMaterial({ color: "#2a2422", roughness: 0.5 }));
      tip.position.y = 7.45;
      const flag = new THREE.Mesh(new THREE.BoxGeometry(0.45, 1.2, 0.05), new THREE.MeshStandardMaterial({ color: a.propColor ?? "#c8201c", roughness: 0.8 }));
      flag.position.set(-0.38, 5.4, 0); // small narrow flag below the tip, as on f01779
      g.add(pole, tip, flag);
      g.position.set(-0.05, 0, 0.66); // measured on f01779: the pole stands 1.55 studs from the body centre, in front of the arm
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    else if (a.prop) av.handAnchor("R").add(heldProp(a.prop, a.propColor)); // library props (10/12)
    if (a.badge) av.setBadge(a.badge, a.badgeColor);
    if (a.band?.length) av.setBand(a.band[0].text, a.bandColor);
    const blob = contactShadow(3.4, a.contactShadow ?? 0.7);
    blob.position.set(a.pos[0], 0.02, a.pos[1]);
    scene.add(blob);
    if (a.ring) {
      // white ring on the ground: says who the narration is about (it rides on the contact shadow, so it follows a walker)
      const ring = new THREE.Mesh(new THREE.RingGeometry(1.75, 2.05, 48), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.9, depthWrite: false, side: THREE.DoubleSide }));
      ring.rotation.x = -Math.PI / 2; ring.position.y = 0.22; ring.renderOrder = 2; // above the cobble relief
      blob.add(ring);
    }
    // where the actor is at local frame f, and how far they have travelled by then
    const path = a.path && a.path.length > 1 ? a.path : null;
    const at = (f: number): [number, number, number, number] => {   // x, z, distance so far, heading (radians)
      if (!path) return [a.pos[0], a.pos[1], 0, THREE.MathUtils.degToRad(a.yaw ?? 0)];
      let dist = 0, x = path[0].pos[0], z = path[0].pos[1], head = THREE.MathUtils.degToRad(a.yaw ?? 0);
      for (let i = 1; i < path.length; i++) {
        const p = path[i - 1], q = path[i], dx = q.pos[0] - p.pos[0], dz = q.pos[1] - p.pos[1], len = Math.hypot(dx, dz);
        const u = q.f === p.f ? 1 : Math.min(1, Math.max(0, (f - p.f) / (q.f - p.f)));
        if (len > 0.001 && (u > 0 || i === 1)) head = Math.atan2(dx, dz);
        x = p.pos[0] + dx * u; z = p.pos[1] + dz * u; dist += len * u;
        if (u < 1) break;
      }
      return [x, z, dist, a.yaw !== undefined ? THREE.MathUtils.degToRad(a.yaw) : head];
    };
    return { av, a, at, blob, path };
  });
  const seed = index * 7919 + 13;
  const fx = (spec.vfx ?? []).map((v, k) => {
    const built = vfx.get(v.type)(v as Record<string, any>, seed + k * 101);
    scene.add(built.object);
    const q = v as Record<string, any>;   // "follow": index of the actor this effect travels with, "lag": frames it trails behind
    return { ...built, follow: typeof q.follow === "number" ? (q.follow as number) : -1, lag: (q.lag as number) ?? 0 };
  });
  const crowds = (spec.crowds ?? []).map((c, k) => {
    const built = buildCrowd({ ...c, seed: c.seed ?? seed + k });
    scene.add(built.object);
    return built;
  });
  polish(scene, new THREE.Color(look.sky.haze).lerp(new THREE.Color(look.lights.key.color), 0.5), focus, look);
  const update = (local: number) => {
    actors.forEach(({ av, a, at, blob, path }, ai) => {
      const [x, z, dist, heading] = at(local);
      av.root.position.set(x, 0, z); av.root.rotation.y = heading; blob.position.set(x, 0.02, z);
      if (a.scale) {
        const q = a.scale, i = q.findIndex((k) => k.f > local);
        av.root.scale.setScalar(i === 0 ? q[0].v : i < 0 ? q[q.length - 1].v : THREE.MathUtils.mapLinear(local, q[i - 1].f, q[i].f, q[i - 1].v, q[i].v));
      }
      if (a.lift) {
        const q = a.lift, i = q.findIndex((k) => k.f > local), p0 = i === 0 ? q[0] : i < 0 ? q[q.length - 1] : q[i - 1], p1 = i < 0 ? p0 : q[i], u = p1.f > p0.f ? ease("smooth", Math.min(1, Math.max(0, (local - p0.f) / (p1.f - p0.f)))) : 0, mix = (m: number, n: number) => m + (n - m) * u;
        const y = mix(p0.y, p1.y); av.root.position.y = y; av.root.rotation.set(THREE.MathUtils.degToRad(mix(p0.pitch ?? 0, p1.pitch ?? 0)), heading, THREE.MathUtils.degToRad(mix(p0.roll ?? 0, p1.roll ?? 0)), "YXZ"); blob.visible = y < 0.4;
      }
      const pose: Pose = {};
      for (const c of [...(a.clips ?? [])].sort((p, q) => p.at - q.at)) if (local >= c.at) {
        // a walker's steps follow the ground: the loop advances with the distance covered, not with time
        const t = path && STRIDE[c.clip] ? (dist / STRIDE[c.clip]) * (clips.get(c.clip).period ?? 20) : local - c.at;
        // 23/12: a gesture grows out of the one before it instead of dropping the arms first
        const next = evalClip(c.clip, t), d = local - c.at, w = c.at > 0 && d < 6 ? 1 - ease("smooth", d / 6) : 0, tr = clips.get(c.clip).tracks;
        if (w > 0) for (const ch of Object.keys(next)) next[ch] = tr[ch][0].v === 0 ? next[ch] + (pose[ch] ?? 0) * w : next[ch] * (1 - w) + (pose[ch] ?? 0) * w;
        if (c.clip === "rest") for (const ch of Object.keys(pose)) if (!(ch in next)) next[ch] = pose[ch] * w;   // rest lets go of everything, not only the arms' pitch
        Object.assign(pose, next);
      }
      // anticipation and follow-through on every gesture that starts inside the shot: the body gathers for 4 frames, stretches on the hit and settles; the head arrives late
      for (const c of a.clips ?? []) if (c.at > 0 && !CALM.has(c.clip)) {
        const d = local - c.at; if (d < -4 || d > 16) continue;
        const own = clips.get(c.clip).tracks;
        const k = d < 0 ? -0.045 * Math.sin((Math.PI * (d + 4)) / 8) : -0.045 * Math.exp(-d / 1.2) + 0.05 * Math.exp(-d / 5) * Math.sin(d * 0.85);
        if (!own.stretch) pose.stretch = (pose.stretch ?? 0) + k;
        if (!own.bend) pose.bend = (pose.bend ?? 0) + (d < 0 ? 5 * Math.sin((Math.PI * (d + 4)) / 8) : -6 * Math.exp(-d / 4) * Math.sin(d * 0.7));
        if (d > 0) pose.headPitch = (pose.headPitch ?? 0) + 9 * Math.exp(-d / 4) * Math.sin(d * 0.62 + 0.4);
      }
      if (a.idle !== false) {
        // breathing and a slow weight shift, layered on top of any clip: nobody stands frozen
        const ph = hash01(ai * 41 + 7, seed) * Math.PI * 2, t = local / 30;
        pose.torsoPitch = (pose.torsoPitch ?? 0) + Math.sin(t * 2 * Math.PI * 0.28 + ph) * 1.2;
        pose.rootY = (pose.rootY ?? 0) + (Math.sin(t * 2 * Math.PI * 0.28 + ph) * 0.5 + 0.5) * 0.04;
        pose.headYaw = (pose.headYaw ?? 0) + Math.sin(t * 2 * Math.PI * 0.11 + ph * 1.7) * 2.5;
        pose.headRoll = (pose.headRoll ?? 0) + Math.sin(t * 2 * Math.PI * 0.07 + ph * 0.6) * 1.5;
        for (const s of ["L", "R"]) pose[`${s}.shoulderRoll`] = (pose[`${s}.shoulderRoll`] ?? 0) + 1.5 + Math.sin(t * 2 * Math.PI * 0.28 + ph + (s === "L" ? 0 : 0.5)) * 1.2;
      }
      const k = Math.ceil(local);                                   // faces change on whole frames
      const word = (a.talk ?? []).find(([f0, f1]) => k >= f0 && k < f1);
      const mouth = word ? TALK[(Math.floor((k - word[0]) / 3) + (word[1] - word[0] > 9 ? 0 : 1)) % TALK.length] : undefined;
      if (word && k - word[0] < 3) pose.headPitch = (pose.headPitch ?? 0) + 4;   // a small nod on each word
      const period = 78 + Math.floor(hash01(ai * 17 + 3, seed) * 44), off = Math.floor(hash01(ai * 29 + 11, seed) * period);
      const blink = a.blink !== false && ((k + off) % period) < 3;
      av.setPose(pose);
      if (a.band?.length) av.setBand(evalStep(a.band.map((b) => ({ f: b.f, v: b.text })), k), a.bandColor);
      if (a.glow?.length) { let g0 = a.glow[0], g1 = a.glow[0]; for (const q of a.glow) { if (q.f <= local) g0 = q; g1 = q; if (q.f > local) break; } av.setGlow(g1.f > g0.f && local > g0.f ? g0.v + (g1.v - g0.v) * Math.min(1, (local - g0.f) / (g1.f - g0.f)) : (local >= g1.f ? g1.v : g0.v), a.glowColor); }
      if (a.arms?.length) { const q = a.arms, i = q.findIndex((k) => k.f > local), p0 = i === 0 ? q[0] : i < 0 ? q[q.length - 1] : q[i - 1], p1 = i < 0 ? p0 : q[i], u = p1.f > p0.f ? ease("smooth", Math.max(0, local - p0.f) / (p1.f - p0.f)) : 0; av.setArms(p0.v + (p1.v - p0.v) * u, (p0.up ?? 1) + ((p1.up ?? 1) - (p0.up ?? 1)) * u, local, a.armsColors ?? ["#ff7a2a", "#5ad0ff", "#a87aff"]); }
      av.setExpression(a.faces?.length ? evalStep(a.faces, k) : "neutralTalk", mouth || blink || a.look ? { mouth, blink, look: a.look } : undefined);
    });
    evalCamera(camera, spec.camera, local, seed);
    // the lens focuses on the person nearest to where the camera looks; with nobody in the shot, on what it looks at
    const ks = spec.camera.keys, aim = new THREE.Vector3(...ks[ks.length - 1].target), view = camera.getWorldDirection(new THREE.Vector3());
    let far = Infinity;
    camera.userData.focus = Math.max(3, aim.sub(camera.position).dot(view));
    for (const { av } of actors) {
      const d = av.root.position.clone().sub(camera.position), along = d.dot(view), off = d.addScaledVector(view, -along).length();
      if (along > 1 && off < along * 0.6 && off < far) { far = off; camera.userData.focus = along; }
    }
    for (const { av } of actors) { const along = av.root.position.clone().sub(camera.position).dot(view); if (along > camera.userData.focus && along < camera.userData.focus * 1.6) camera.userData.focus = along; } // two people talking: both sharp
    if (spec.punch?.length) {
      // punch-in: the field of view snaps tighter over 3 frames on the action word, then eases back over about 20
      const base = (camera.userData.baseFov as number) ?? camera.fov;
      let z = 0;
      for (const p of spec.punch) { const d = local - p; if (d >= 0 && d < 24) z = Math.max(z, d < 3 ? d / 3 : Math.pow(1 - (d - 3) / 21, 2)); }
      camera.fov = base * (1 - 0.12 * z); camera.updateProjectionMatrix();
    }
    for (const c of crowds) c.update(local);
    for (const v of fx) {
      if (v.follow >= 0 && actors[v.follow]) {
        const who = actors[v.follow], [x, z] = who.at(local - v.lag);
        v.object.position.set(x - who.a.pos[0], 0, z - who.a.pos[1]);
      }
      v.update(local, camera);
    }
    for (const v of setFx) v.update(local, camera);
  };
  return { stage: { scene, camera, post: look.post }, spec, start, update, seed };
};

programs.add("reel", (e, props) => {
  const file = shotsFile.parse(props);
  const CAST = castFile.parse(file.cast ?? cast); // a video brings its own characters; data/cast.json is only the fallback
  const starts: number[] = [];
  let total = 0;
  for (const s of file.shots) { starts.push(total); total += s.frames; }
  const built = new Map<number, Built>();
  // a time t in (n-1, n] belongs to whole frame n, so sub-frame samples never cross a cut
  const at = (t: number) => {
    const n = Math.min(total - 1, Math.max(0, Math.ceil(t)));
    let i = starts.length - 1;
    while (i > 0 && starts[i] > n) i--;
    let b = built.get(i);
    if (!b) {
      // keep at most two shots alive (the one being drawn and its neighbour); a 100-shot video would otherwise exhaust the GPU
      for (const [k, old] of built) if (built.size >= 2 && k !== i) { e.release(old.stage); built.delete(k); }
      built.set(i, (b = buildShot(e, file.shots[i], starts[i], i, CAST)));
    }
    return b;
  };
  return {
    update: (t) => {
      const b = at(t);
      b.update(t - b.start + (b.spec.startAt ?? 0));
      e.setStage(b.stage);
    },
    samples: (frame) => {
      const b = at(frame), mb = b.spec.motionBlur ?? "auto", local = frame - b.start + (b.spec.startAt ?? 0);
      if (mb === "off") return 1;
      if (Array.isArray(mb)) return mb.some(([a, z]) => local >= a && local <= z) ? SAMPLES : 1;
      const sp = cameraSpeed(b.stage.camera, b.spec.camera, local, b.seed);
      return sp.deg > BLUR_DEG || sp.move > BLUR_MOVE ? SAMPLES : 1;
    },
  };
});
