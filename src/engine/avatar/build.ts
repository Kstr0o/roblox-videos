// The blocky avatar: six rigid parts, measured on the reference (reconstruction report B, section 1).
// Units are studs. Feet at y = 0, facing +Z. "L" = the left of the character = +X.
//   legs 1x2x1 (y 0..2), torso 2x2x1 (y 2..4), arms 1x2x1 hanging from the torso top corners,
//   head = rounded cylinder r 0.6, 1.2 tall, sitting on the torso with no neck. Box edges are hard (no bevel).
import * as THREE from "three";
import type { CharacterDef } from "../../schema/cast";
import type { Pose } from "../anim/clips";
import { faceKey, type FaceOpts } from "./faces";
import { buildHair, squareXZ } from "./hair";
import { shader } from "../vfx/energy";
import { armSide, badgeTexture, headTexture, labelTexture, legSide, torsoFront, torsoSide } from "./outfits";

const HEAD_PROFILE: [number, number][] = [[0, 0], [0.36, 0], [0.52, 0.06], [0.59, 0.18], [0.6, 0.3], [0.6, 0.92], [0.57, 1.06], [0.48, 1.16], [0.32, 1.2], [0, 1.2]];
let HEAD: THREE.BufferGeometry | null = null;
export const headGeometry = () => {
  if (HEAD) return HEAD;
  // phiStart = -PI puts u = 0.5 at the front (+Z); v is remapped to be linear in height
  HEAD = new THREE.LatheGeometry(HEAD_PROFILE.map(([r, y]) => new THREE.Vector2(r, y)), 40, -Math.PI, Math.PI * 2);
  const pos = HEAD.getAttribute("position"), uv = HEAD.getAttribute("uv");
  for (let i = 0; i < uv.count; i++) uv.setY(i, pos.getY(i) / 1.2);
  HEAD.computeVertexNormals();
  return HEAD;
};
/** anime style (14/12): the same head pulled into a rounded square (superellipse), so the face sits on a flatter front */
let HEAD_SQ: THREE.BufferGeometry | null = null;
export const squareHeadGeometry = () => {
  if (HEAD_SQ) return HEAD_SQ;
  HEAD_SQ = headGeometry().clone();
  squareXZ(HEAD_SQ.getAttribute("position"));
  HEAD_SQ.computeVertexNormals();
  return HEAD_SQ;
};
const LIMB = new THREE.BoxGeometry(1, 2, 1);
const LEG = new THREE.BoxGeometry(0.975, 2, 1); // the two legs touch; a hairline gap reads as the seam
const SHOE = new THREE.BoxGeometry(1.0, 0.4, 1.16), SOLE = new THREE.BoxGeometry(1.03, 0.13, 1.22), LACE = new THREE.BoxGeometry(0.5, 0.05, 0.06);
const TORSO = new THREE.BoxGeometry(2, 2, 1);
const ROUGH = 0.85; // avatars are matte: no visible specular in the reference
const mat = (o: THREE.MeshStandardMaterialParameters) => { const m = new THREE.MeshStandardMaterial({ roughness: ROUGH, metalness: 0, ...o }); m.userData.kind = "cloth"; return m; };
const d2r = Math.PI / 180;
const UP = new THREE.Vector3(0, 1, 0), YAW = new THREE.Quaternion();

export class Avatar {
  readonly root = new THREE.Group(); // place and yaw this
  private lean = new THREE.Group(); // torsoPitch + rootY
  private waist = new THREE.Group(); // bend, twist and side at the hips (23/12)
  private upper = new THREE.Group(); // torso, arms and head, in the same coordinates as `lean`
  private head = new THREE.Group();
  private shoulder: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private hip: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private headMat: THREE.MeshStandardMaterial;
  private expression = "";
  private hover = 0; // ghosts float
  private faceOpts: FaceOpts = {};
  private bandMat: THREE.MeshStandardMaterial | null = null;
  private bandKey = "";
  private aura: THREE.PointLight | null = null;
  private veins: THREE.ShaderMaterial | null = null;
  private veinLight: THREE.PointLight[] = [];

  constructor(readonly def: CharacterDef, expression = "neutralTalk") {
    const { skin, outfit } = def;
    this.root.add(this.lean); this.waist.position.y = 2; this.upper.position.y = -2; this.waist.add(this.upper); this.lean.add(this.waist);
    const shadow = (m: THREE.Mesh) => { m.castShadow = true; m.receiveShadow = true; return m; };

    // torso material order: +x, -x, +y, -y, +z (front), -z
    const side = mat({ map: torsoSide(outfit.torso) }), top = mat({ color: outfit.torso.color });
    const torso = shadow(new THREE.Mesh(TORSO, [side, side, top, top, mat({ map: torsoFront(outfit.torso) }), side]));
    torso.position.y = 3;
    this.upper.add(torso);

    const armM = mat({ map: armSide(outfit, skin) }), armTop = mat({ color: outfit.sleeves?.color ?? outfit.torso.color }), hand = mat({ color: skin });
    hand.userData.kind = "skin";
    const legM = mat({ map: legSide(outfit, skin) }), legTop = mat({ color: outfit.legs.color }), sole = mat({ color: outfit.legs.shoes ?? "#0c0a0e" });
    legM.userData.kind = legTop.userData.kind = "denim";
    const socks = outfit.legs.socks, shoe = mat({ color: socks?.[0] ?? outfit.legs.shoes ?? "#1c1a22", roughness: socks ? 0.95 : 0.55 }), rubber = mat({ color: socks?.[1] ?? outfit.legs.sole ?? "#e8e4dc", roughness: socks ? 0.95 : 0.6 }); // a real shoe over the painted one (23/12)
    shoe.userData.kind = rubber.userData.kind = socks ? "denim" : "skin";
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      // shoulder pivot at the top corner of the torso; the arm box hangs outside it
      this.shoulder[s].position.set(sx * 1, 4, 0);
      this.shoulder[s].rotation.order = "ZXY";
      const arm = shadow(new THREE.Mesh(LIMB, [armM, armM, armTop, hand, armM, armM]));
      arm.position.set(sx * 0.5, -1, 0);
      this.shoulder[s].add(arm);
      this.upper.add(this.shoulder[s]);
      this.hip[s].position.set(sx * 0.5, 2, 0);
      const leg = shadow(new THREE.Mesh(LEG, [legM, legM, legTop, sole, legM, legM]));
      leg.position.y = -1;
      this.hip[s].add(leg);
      const upper = shadow(new THREE.Mesh(SHOE, shoe)), base = shadow(new THREE.Mesh(SOLE, rubber)), lace = new THREE.Mesh(LACE, rubber);
      upper.position.set(0, -1.77, 0.05); base.position.set(0, -1.945, 0.06); this.hip[s].add(upper, base);
      if (!socks) for (const z of [0.3, 0.44]) { const l = lace.clone(); l.position.set(0, -1.565, z); this.hip[s].add(l); }
      this.lean.add(this.hip[s]);
    }

    this.head.position.set(0, 3.96, 0);
    this.headMat = mat({ roughness: 0.7 });
    this.headMat.userData.kind = "skin";
    const anime = def.style === "anime";
    if (anime) { this.faceOpts = { iris: def.eyeColor ?? "#6a4a2a", lashes: def.lashes, mustache: def.mustache }; this.head.scale.set(1.3, 1.2, 1.22); this.headMat.roughness = 0.6; }
    else if (def.mustache) this.faceOpts = { mustache: def.mustache };
    this.head.add(shadow(new THREE.Mesh(anime ? squareHeadGeometry() : headGeometry(), this.headMat)));
    this.head.add(buildHair(def.hair.style, def.hair.color, anime, def.hair.streaks));
    this.upper.add(this.head);
    this.addExtras(def, shadow);
    this.setExpression(expression);
  }

  /** 3D add-ons for monsters and costumes (10/12): cape, tail, bat wings, ghost (no legs, floating, see-through) */
  private addExtras(def: CharacterDef, shadow: (m: THREE.Mesh) => THREE.Mesh) {
    const ex = def.extras ?? [];
    if (!ex.length) return;
    const c = def.extraColor ?? def.outfit.torso.color;
    const m = mat({ color: c, side: THREE.DoubleSide });
    if (ex.includes("cape")) {
      const cape = shadow(new THREE.Mesh(new THREE.BoxGeometry(2.4, 3.7, 0.08), m));
      cape.position.set(0, 2.25, -0.6); cape.rotation.x = 0.07;
      this.upper.add(cape);
      for (const sx of [-1, 1]) { // stiff collar standing up behind the head
        const col = shadow(new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.9, 0.06), m));
        col.position.set(sx * 0.55, 4.35, -0.45); col.rotation.set(-0.25, sx * 0.5, 0);
        this.upper.add(col);
      }
    }
    if (ex.includes("tail")) {
      let r = 0.2;
      const base = new THREE.Group(); base.position.set(0, 2.2, -0.5); base.rotation.x = -0.9; this.upper.add(base);
      let parent: THREE.Object3D = base;
      for (let i = 0; i < 4; i++) {
        const seg = shadow(new THREE.Mesh(new THREE.CylinderGeometry(r * 0.8, r, 0.55, 8), m));
        seg.position.y = 0.27; const j = new THREE.Group(); j.add(seg); j.rotation.x = i ? 0.35 : 0;
        if (i) j.position.y = 0.55;
        parent.add(j); parent = j; r *= 0.8;
      }
      const tip = shadow(new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.35, 8), m)); tip.position.y = 0.7; parent.add(tip);
    }
    if (ex.includes("wings")) {
      const sh = new THREE.Shape();
      sh.moveTo(0, 0); sh.lineTo(0.6, 0.9); sh.lineTo(2.4, 1.1); sh.quadraticCurveTo(2.0, 0.4, 2.2, -0.3); sh.quadraticCurveTo(1.6, -0.1, 1.4, -0.6);
      sh.quadraticCurveTo(1.0, -0.2, 0.6, -0.5); sh.lineTo(0, 0);
      const g = new THREE.ShapeGeometry(sh);
      for (const sx of [-1, 1]) {
        const w = shadow(new THREE.Mesh(g, m));
        w.position.set(sx * 0.3, 3.5, -0.55); w.scale.set(sx, 1, 1); w.rotation.y = sx * 0.45;
        this.upper.add(w);
      }
    }
    if (ex.includes("ghost")) {
      for (const s of ["L", "R"] as const) this.hip[s].visible = false;
      const tm = mat({ color: c });
      tm.side = THREE.DoubleSide;
      const skirt = shadow(new THREE.Mesh(new THREE.CylinderGeometry(1.12, 1.4, 1.8, 16, 1, true), tm));
      skirt.position.y = 1.15; skirt.scale.z = 0.62;
      this.lean.add(skirt);
      for (let i = 0; i < 8; i++) { // ragged hem
        const a = (i / 8) * Math.PI * 2, tip = shadow(new THREE.Mesh(new THREE.ConeGeometry(0.32, 0.5, 6), tm));
        tip.position.set(Math.sin(a) * 1.3, 0.05, Math.cos(a) * 1.3 * 0.62); tip.rotation.x = Math.PI;
        this.lean.add(tip);
      }
      this.hover = 0.7;
      this.root.traverse((o) => {
        const mm = (o as THREE.Mesh).material;
        for (const q of Array.isArray(mm) ? mm : mm ? [mm] : []) { (q as THREE.Material).transparent = true; (q as THREE.Material).opacity = 0.78; }
      });
    }
  }

  /** hide everything but the head (used by the expression sheet) */
  showOnlyHead() {
    for (const c of [...this.upper.children, ...this.lean.children]) c.visible = c === this.head || c === this.waist;
  }

  /** swap the whole face decal (instant, as in the reference) */
  setExpression(name: string, opts?: FaceOpts) {
    const o = this.faceOpts.iris || this.faceOpts.mustache ? { ...this.faceOpts, ...opts } : opts;
    const key = faceKey(name, o);
    if (key === this.expression) return;
    this.expression = key;
    this.headMat.map = headTexture(this.def.skin, name, o);
    this.headMat.needsUpdate = true;
  }

  /** apply a pose (degrees). Missing channels are 0 = rest. */
  setPose(p: Pose) {
    const v = (k: string) => p[k] ?? 0;
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      const pitch = v(`${s}.shoulderPitch`), roll = v(`${s}.shoulderRoll`);
      // roll always opens the arm outward, whether it hangs down or points up
      this.shoulder[s].rotation.set(-pitch * d2r, 0, sx * roll * d2r * (Math.cos(pitch * d2r) >= 0 ? 1 : -1));
      // shoulderYaw (10/12): swings the raised arm toward the body's centre line (+) or away from it (-); lets arms cross or reach the face
      const yaw = v(`${s}.shoulderYaw`);
      if (yaw) this.shoulder[s].quaternion.premultiply(YAW.setFromAxisAngle(UP, -sx * yaw * d2r));
      this.hip[s].rotation.set(-v(`${s}.hipPitch`) * d2r, 0, 0);
    }
    this.head.rotation.set(v("headPitch") * d2r, v("headYaw") * d2r, v("headRoll") * d2r, "YXZ");
    this.lean.rotation.set(v("torsoPitch") * d2r, v("torsoYaw") * d2r, v("torsoRoll") * d2r);
    this.lean.position.set(v("rootX"), v("rootY") + this.hover, v("rootZ"));
    // 23/12: the waist bends forward (+), twists to the left (+) and leans to a side; `stretch` squashes (-) or stretches (+) the whole body, volume kept
    this.waist.rotation.set(v("bend") * d2r, v("twist") * d2r, v("side") * d2r, "YXZ");
    const st = Math.max(0.6, 1 + v("stretch")), thin = 1 / Math.sqrt(st);
    this.lean.scale.set(thin, st, thin);
  }

  /** glowing wrist band on the left arm with a text (14/12). Call again to change the text */
  setBand(text: string, color = "#ffd870") {
    if (!this.bandMat) {
      const dark = mat({ color: "#14141c", roughness: 0.5 });
      this.bandMat = new THREE.MeshStandardMaterial({ color: "#000000", roughness: 0.5, emissive: new THREE.Color("#ffffff"), emissiveIntensity: 1.15 });
      const b = new THREE.Mesh(new THREE.BoxGeometry(1.12, 0.5, 1.12), [this.bandMat, dark, dark, dark, this.bandMat, dark]);
      b.position.set(0.5, -1.5, 0); b.castShadow = true;
      this.shoulder.L.add(b);
    }
    if (text + color === this.bandKey) return;
    this.bandKey = text + color;
    this.bandMat.emissiveMap = labelTexture(text, color); this.bandMat.needsUpdate = true;
  }

  /** round rank badge on the right upper arm, facing front and outward (14/12) */
  setBadge(text: string, color = "#e8b84a") {
    const m = new THREE.MeshStandardMaterial({ map: badgeTexture(text, color), transparent: true, alphaTest: 0.4, roughness: 0.5, emissive: new THREE.Color("#ffffff"), emissiveMap: badgeTexture(text, color), emissiveIntensity: 0.35 });
    const g = new THREE.PlaneGeometry(0.72, 0.72);
    const f = new THREE.Mesh(g, m); f.position.set(-0.5, -0.55, 0.515); this.shoulder.R.add(f);
    const o = new THREE.Mesh(g, m); o.position.set(-1.015, -0.55, 0); o.rotation.y = -Math.PI / 2; this.shoulder.R.add(o);
  }

  /** a coloured light wrapping the character: a power aura (14/12). k = 0 switches it off */
  setGlow(k: number, color = "#ffd870") {
    if (!this.aura) { if (k <= 0) return; this.aura = new THREE.PointLight(color, 0, 16, 1.6); this.aura.position.set(0, 3.2, 1.6); this.root.add(this.aura); }
    this.aura.color.set(color); this.aura.intensity = k * 3.5;
    const e = new THREE.Color(color).multiplyScalar(0.02 * k);
    this.lean.traverse((o) => { const mm = (o as THREE.Mesh).material; for (const q of Array.isArray(mm) ? mm : mm ? [mm] : []) { const s = q as THREE.MeshStandardMaterial; if (s.isMeshStandardMaterial && s !== this.bandMat && !s.emissiveMap) s.emissive.copy(e); } });
  }

  /** light running inside the arms (24/12): v = strength (0 off, 1 clear, 2 blazing), up = how far it has climbed from the hands (0) to the shoulders (1) */
  setArms(v: number, up: number, f: number, colors: string[]) {
    if (!this.veins) {
      if (v <= 0) return;
      this.veins = shader(`varying vec3 vP, vNo, vVi; void main() { vP = position; vec4 mv = modelViewMatrix * vec4(position, 1.0); vVi = -mv.xyz; vNo = normalMatrix * normal; gl_Position = projectionMatrix * mv; }`,
        `uniform float uV, uUp, uT; uniform vec3 uA, uB, uC; varying vec3 vP, vNo, vVi;
         void main() { float h = (vP.y + 1.0) * 0.5, reach = smoothstep(uUp + 0.02, uUp - 0.12, h), head = smoothstep(0.16, 0.0, abs(h - uUp)) * step(uUp, 0.995);
           vec3 q = vP * vec3(1.5, 1.1, 1.5) + vec3(0.0, -uT * 0.035, 0.0); float w = 0.05 + 0.05 * uV, v = veins(q, w) + 0.6 * veins(q * 2.1 + 5.0, w), n = fbm(vP * 0.9 + vec3(uT * 0.02, -uT * 0.03, 3.0)), rim = pow(1.0 - abs(dot(normalize(vNo), normalize(vVi))), 2.0);
           vec3 c = mix(uA, uB, smoothstep(0.4, 0.52, n)); c = mix(c, uC, smoothstep(0.52, 0.62, n)); vec3 hot = mix(c, vec3(1.0), 0.45);
           float vv = min(1.0, v), body = (0.2 + 0.5 * n + rim * 0.6) * uV; gl_FragColor = vec4(mix(c * 1.15, hot * (0.92 + 0.3 * uV), min(1.0, vv + head)), clamp(vv * min(1.0, uV * 1.6) + body * 0.8, 0.0, 1.0) * reach + min(1.0, head) * min(1.0, uV * 2.0)); }`,
        { uV: { value: 0 }, uUp: { value: 0 }, uT: { value: 0 }, uA: { value: new THREE.Color() }, uB: { value: new THREE.Color() }, uC: { value: new THREE.Color() } }, { side: THREE.FrontSide, blending: THREE.NormalBlending, transparent: true, depthWrite: false });
      for (const s of ["L", "R"] as const) { const m = new THREE.Mesh(new THREE.BoxGeometry(1.05, 2.05, 1.05), this.veins), l = new THREE.PointLight("#ffffff", 0, 9, 1.8); m.position.set((s === "L" ? 1 : -1) * 0.5, -1, 0); m.renderOrder = 3; l.position.set((s === "L" ? 1 : -1) * 0.5, -1.7, 0.9); this.shoulder[s].add(m, l); this.veinLight.push(l); }
    }
    const u = this.veins.uniforms; u.uV.value = v; u.uUp.value = up; u.uT.value = f; (["uA", "uB", "uC"] as const).forEach((k, i) => (u[k].value as THREE.Color).set(colors[i % colors.length])); this.veins.visible = v > 0.01;
    this.veinLight.forEach((l, i) => { l.color.set(colors[(Math.floor(f / 5) + i) % colors.length]); l.intensity = v * 1.7 * (0.85 + 0.15 * Math.sin(f * 0.9 + i)); });
  }

  /** attachment point at the end of an arm (for held props and hand VFX) */
  handAnchor(s: "L" | "R") {
    const a = new THREE.Object3D();
    a.position.set((s === "L" ? 1 : -1) * 0.5, -2, 0);
    this.shoulder[s].add(a);
    return a;
  }
}
