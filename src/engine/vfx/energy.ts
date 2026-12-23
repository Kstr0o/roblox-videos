// Energy effects (23/12): the layered look of the power scenes the owner asked for. One moment of power is never one
// sprite: it is flowing flame sheets, rising streaks, sparks, floating rocks, a ring on the floor and light on the person.
//   power      an aura that builds up in steps          stream  a ribbon of light that flies along a path into something
//   shockwave  an impact with rings, rocks and cracks   beam    a column of light
//   motes      sparks and dust in the air of any shot   backlight  coloured rim light from behind
//   spirit     any giant or creature of the library made of living fire
// Pure functions of (frame, seed), like the rest of the library.
import * as THREE from "three";
import type { Registry } from "../core/registry";
import { hash01, rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import type { VfxBuilder } from "./index";

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const v3 = (a: number[] | undefined, d: [number, number, number]) => { const q = a ?? d; return new THREE.Vector3(q[0], q.length > 2 ? q[1] : d[1], q[q.length - 1]); };
let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.05));

export const NOISE = /* glsl */ `
  float h31(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
  float vn(vec3 p) {
    vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(h31(i), h31(i + vec3(1,0,0)), f.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), f.x), mix(h31(i + vec3(0,1,1)), h31(i + vec3(1,1,1)), f.x), f.y), f.z);
  }
  float fbm(vec3 p) { return vn(p) * 0.55 + vn(p * 2.03 + 7.1) * 0.29 + vn(p * 4.1 + 3.7) * 0.16; }
  // thin bright filaments where the noise crosses its middle value
  float veins(vec3 p, float w) { return 1.0 - smoothstep(0.0, w, abs(fbm(p) - 0.5)); }`;

type U = Record<string, THREE.IUniform>;
export const shader = (vertex: string, fragment: string, uniforms: U, extra: Partial<THREE.ShaderMaterialParameters> = {}) =>
  new THREE.ShaderMaterial({ uniforms, vertexShader: NOISE + vertex, fragmentShader: NOISE + fragment, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false, ...extra });

/** many soft or stretched sparks in one draw call: `place` fills position, size (w, h) and alpha of each at a frame */
type Spark = { x: number; y: number; z: number; w: number; h: number; a: number; dx?: number; dy?: number; dz?: number };
export class Sparks {
  readonly mesh: THREE.InstancedMesh;
  private alpha: THREE.InstancedBufferAttribute;
  private m = new THREE.Matrix4(); private X = new THREE.Vector3(); private Y = new THREE.Vector3(); private Z = new THREE.Vector3(); private P = new THREE.Vector3();
  private s: Spark = { x: 0, y: 0, z: 0, w: 0, h: 0, a: 0 };
  constructor(private n: number, color: string, gain: number) {
    const geo = new THREE.PlaneGeometry(1, 1);
    this.alpha = new THREE.InstancedBufferAttribute(new Float32Array(n), 1);
    geo.setAttribute("aA", this.alpha);
    const mat = shader(`attribute float aA; varying float vA; varying vec2 vUv2;
      void main() { vA = aA; vUv2 = uv; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0); }`,
      `uniform sampler2D map; uniform vec3 uColor; varying float vA; varying vec2 vUv2;
      void main() { float d = texture2D(map, vUv2).a * texture2D(map, vUv2).r; vec3 c = mix(uColor, vec3(max(max(uColor.r, uColor.g), uColor.b)), smoothstep(0.55, 1.0, d) * 0.75); gl_FragColor = vec4(c, d * vA); }`,
      { map: { value: disc() }, uColor: { value: new THREE.Color(color).multiplyScalar(gain) } });
    this.mesh = new THREE.InstancedMesh(geo, mat, n);
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 5;
  }
  update(camera: THREE.Camera, place: (i: number, s: Spark) => void) {
    const right = this.X.setFromMatrixColumn(camera.matrixWorld, 0).clone(), up = this.Y.setFromMatrixColumn(camera.matrixWorld, 1).clone(), back = this.Z.setFromMatrixColumn(camera.matrixWorld, 2).clone();
    for (let i = 0; i < this.n; i++) {
      const s = this.s; s.dx = s.dy = s.dz = undefined; s.a = 0; s.w = s.h = 0;
      place(i, s);
      let X = right, Y = up;
      if (s.dx !== undefined) {   // stretched along a direction, still facing the camera
        Y = this.Y.set(s.dx, s.dy!, s.dz!).normalize(); X = this.X.crossVectors(Y, back); if (X.lengthSq() < 1e-6) X.copy(right); X.normalize();
      }
      this.m.makeBasis(this.P.copy(X).multiplyScalar(s.w || 1e-5), new THREE.Vector3().copy(Y).multiplyScalar(s.h || 1e-5), back).setPosition(s.x, s.y, s.z);
      this.mesh.setMatrixAt(i, this.m); this.alpha.setX(i, s.a);
    }
    this.mesh.instanceMatrix.needsUpdate = true; this.alpha.needsUpdate = true;
  }
}

/** chunky stones, lit by the scene */
const rocks = (n: number, color: string) => {
  const m = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), new THREE.MeshStandardMaterial({ color, roughness: 0.9, flatShading: true }), n);
  m.castShadow = true; m.frustumCulled = false; return m;
};
const O = new THREE.Object3D();

/** a flat disc on the floor with running rings of energy */
const floorMat = (color: string, gain: number) => shader(
  `varying vec2 vP; void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  `uniform vec3 uColor; uniform float uT, uK, uSeed; varying vec2 vP;
   void main() {
     float r = length(vP), a = atan(vP.y, vP.x), n = fbm(vec3(cos(a) * 2.4, sin(a) * 2.4, uT * 0.05 + uSeed));
     float ring = smoothstep(0.07, 0.0, abs(r - 0.74 - (n - 0.5) * 0.09)) + 0.55 * smoothstep(0.03, 0.0, abs(r - 0.9 - (n - 0.5) * 0.05));
     float pool = pow(max(0.0, 1.0 - r), 1.6) * (0.35 + 0.5 * fbm(vec3(vP * 5.0, uT * 0.06)));
     gl_FragColor = vec4(uColor * (ring * 1.3 + pool), clamp(ring + pool, 0.0, 1.0) * uK * smoothstep(1.0, 0.92, r));
   }`, { uColor: { value: new THREE.Color(color).multiplyScalar(gain) }, uT: { value: 0 }, uK: { value: 1 }, uSeed: { value: 0 } });

/** the material of `spirit`: dark core, bright silhouette, flowing veins */
const spiritMat = (color: string, core: string, gain: number, shell: boolean) => shader(
  `uniform float uT, uGrow; varying vec3 vN, vW, vV;
   void main() {
     vec4 w = modelMatrix * vec4(position, 1.0); vec3 n = normalize(mat3(modelMatrix) * normal);
     float lick = fbm(vec3(w.xyz * 0.55) + vec3(0.0, -uT * 0.09, 0.0));
     w.xyz += n * uGrow * (0.25 + lick) + vec3(0.0, uGrow * lick * 1.3, 0.0);
     vN = n; vW = w.xyz; vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w;
   }`,
  `uniform vec3 uColor, uCore; uniform float uT, uK, uShell; varying vec3 vN, vW, vV;
   void main() {
     float rim = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 1.8);
     vec3 q = vW * 0.42 + vec3(0.0, -uT * 0.07, 0.0);
     float f = fbm(q), v = veins(q * 1.7 + 4.0, 0.045);
     if (uShell > 0.5) { float a = smoothstep(0.5, 0.78, f) * 0.55; gl_FragColor = vec4(uColor * 0.9, a * uK); }
     else gl_FragColor = vec4(mix(uCore, uColor * 0.55, smoothstep(0.35, 0.75, f)) + uColor * (rim * 0.95 + v * 0.8), 0.93 * uK);
   }`,
  { uColor: { value: new THREE.Color(color).multiplyScalar(gain) }, uCore: { value: new THREE.Color(core) }, uT: { value: 0 }, uK: { value: 1 }, uGrow: { value: shell ? 0.75 : 0 }, uShell: { value: shell ? 1 : 0 } },
  shell ? {} : { blending: THREE.NormalBlending, depthWrite: true, side: THREE.FrontSide });

export const addEnergy = (vfx: Registry<VfxBuilder>) => {
  // ---------------------------------------------------------------- power
  // pos [x, z] (feet), color, levels [{ f, v }] strength 0..3 from frame f on (default [{ f: 0, v: 1 }]; every rise kicks a burst),
  // until (frame it goes out), radius (2.3), height (9.5), rocks (true), light (9), fill (10: soft light on the face)
  vfx.add("power", (p, seed) => {
    const g = new THREE.Group(), pos = v3(p.pos, [0, 0, 0]), color = p.color ?? "#3aa0ff", R = p.radius ?? 2.3, H = p.height ?? 9.5, r = rng(seed);
    g.position.copy(pos);
    const levels: { f: number; v: number }[] = p.levels ?? [{ f: p.start ?? 0, v: p.level ?? 1 }], until = p.until ?? Infinity;
    const sheets = [0, 1].map((k) => {
      const geo = new THREE.CylinderGeometry(1, 1, 1, 48, 24, true); geo.translate(0, 0.5, 0);
      const mat = shader(
        `uniform float uT, uSeed; varying vec2 vU; varying vec3 vN, vV;
         void main() {
           vU = uv; vec3 q = position; float y = q.y;
           float neck = mix(1.0, 0.16, pow(y, 0.75)) + 0.22 * smoothstep(0.25, 0.0, y);   // wide at the feet, closing over the head
           float w = fbm(vec3(q.x * 1.6, y * 2.4 - uT * 0.055, q.z * 1.6 + uSeed)), w2 = vn(vec3(q.x * 4.0, y * 6.0 - uT * 0.16, q.z * 4.0 + uSeed));
           q.xz *= neck * (0.62 + 0.62 * w + 0.22 * w2); q.xz += (w - 0.5) * 0.7 * y + (w2 - 0.5) * 0.16;
           vec4 m = modelViewMatrix * vec4(q, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-m.xyz); gl_Position = projectionMatrix * m;
         }`,
        `uniform vec3 uColor; uniform float uT, uK, uSeed; varying vec2 vU; varying vec3 vN, vV;
         void main() {
           float a = vU.x * 6.2832, y = vU.y; vec3 q = vec3(cos(a) * 1.5, y * 2.6 - uT * 0.075, sin(a) * 1.5 + uSeed);
           float f = fbm(q), v = veins(q * 1.25 + 9.0, 0.06), side = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 1.5);
           float body = smoothstep(0.42 + y * 0.18, 0.85, f + side * 0.28) * (0.25 + 0.75 * side);
           float tear = smoothstep(0.0, 0.22, fbm(vec3(cos(a) * 2.6, y * 3.4 - uT * 0.12, sin(a) * 2.6 + uSeed + 20.0)) - 0.24 - y * 0.34); float fade = smoothstep(0.0, 0.05, y) * pow(1.0 - y, 0.55) * tear;
           float A = (body * 0.8 + v * (0.12 + 0.55 * side)) * fade;
           gl_FragColor = vec4(mix(uColor, vec3(max(uColor.r, max(uColor.g, uColor.b))), v * side * 0.6), clamp(A, 0.0, 1.0) * uK);
         }`, { uColor: { value: new THREE.Color(color).multiplyScalar(1.5) }, uT: { value: 0 }, uK: { value: 1 }, uSeed: { value: k * 5.3 + (seed % 97) } });
      const m = new THREE.Mesh(geo, mat); m.renderOrder = 4 + k; m.frustumCulled = false; g.add(m); return { m, mat, k };
    });
    const floor = new THREE.Mesh(new THREE.CircleGeometry(1, 64), floorMat(color, 1.3)); floor.rotation.x = -Math.PI / 2; floor.position.y = 0.14; floor.renderOrder = 3; g.add(floor);
    const N = 130, streaks = new Sparks(N, color, 2.2), q = Array.from({ length: N }, () => ({ a: r() * 6.2832, d: Math.pow(r(), 0.6), sp: 0.16 + r() * 0.34, ph: r(), len: r(), on: r() }));
    const B = 70, burst = new Sparks(B, color, 2.4), bq = Array.from({ length: B }, () => ({ a: r() * 6.2832, up: r(), sp: 0.5 + r(), s: r() }));
    g.add(streaks.mesh, burst.mesh);
    const nr = 26, stones = p.rocks === false ? null : rocks(nr, p.rockColor ?? "#2a2c3a"), sq = Array.from({ length: nr }, () => ({ a: r() * 6.2832, d: 1 + r() * 1.4, y: r(), s: 0.08 + r() * 0.2, ph: r() * 6.28, on: r() }));
    if (stones) g.add(stones);
    const light = new THREE.PointLight(color, 0, 30, 1.4), under = new THREE.PointLight(color, 0, 14, 1.5); const face = new THREE.PointLight(new THREE.Color(color).lerp(new THREE.Color('#ffffff'), 0.72), 0, 16, 1.2); face.position.set(1.4, 5.4, 6.2); g.add(face); light.position.set(0, 6.5, -2.4); under.position.set(0, 0.7, 2.2); g.add(light, under);
    return { object: g, update: (f, camera) => {
      let lv = 0, last = -999, prev = 0;
      for (const L of levels) if (f >= L.f) { lv = prev + (L.v - prev) * smooth((f - L.f) / 7); if (L.v > prev) last = L.f; prev = L.v; }
      const out = 1 - smooth((f - until) / 12), k = clamp01(lv) * out, big = 1 + 0.16 * Math.max(0, lv - 1), pop = f - last >= 0 && f - last < 24 ? Math.pow(1 - (f - last) / 24, 2) : 0;
      g.visible = k > 0.002; if (!g.visible) return;
      const flick = 0.88 + 0.12 * hash01(Math.floor(f), seed);
      sheets.forEach(({ m, mat, k: i }) => { mat.uniforms.uT.value = f * (i ? 1.35 : 1); mat.uniforms.uK.value = k * flick * (i ? 0.55 : 0.8) * (0.75 + 0.18 * lv + pop * 0.5); m.scale.set(R * big * (i ? 1.35 : 1) * (1 + pop * 0.25), H * big * (i ? 0.72 : 1) * (0.35 + 0.65 * k), R * big * (i ? 1.35 : 1) * (1 + pop * 0.25)); m.rotation.y = f * (i ? -0.02 : 0.015); });
      const fm = floor.material as THREE.ShaderMaterial; fm.uniforms.uT.value = f; fm.uniforms.uK.value = k * (0.7 + pop); floor.scale.setScalar(R * big * (1.75 + pop * 0.8));
      const dens = 0.35 + 0.22 * lv;
      streaks.update(camera, (i, s) => {
        const e = q[i]; if (e.on > dens) return;
        const u = (e.ph + (f * e.sp) / (H * 1.3)) % 1, d = R * big * (0.5 + e.d * 1.9);
        s.x = Math.cos(e.a) * d; s.z = Math.sin(e.a) * d; s.y = u * H * 1.3; s.w = 0.05 + e.len * 0.05; s.h = 0.35 + e.len * 1.5; s.dx = 0; s.dy = 1; s.dz = 0; s.a = Math.sin(u * Math.PI) * 0.9 * k;
      });
      const bd = f - last;
      burst.update(camera, (i, s) => {
        if (bd < 0 || bd > 26 || last < 0 && levels[0].f <= 0 && bd > 26) return;
        const e = bq[i], u = bd / 26, x = 1 - Math.pow(1 - u, 2.6), d = (1.2 + e.sp * 5.5) * x;
        s.x = Math.cos(e.a) * d; s.z = Math.sin(e.a) * d; s.y = 3 + (e.up * 6 - 1.2) * x - u * u * 1.6; s.w = s.h = (0.16 + e.s * 0.3) * (1 - u); s.a = (1 - u) * k;
      });
      stones?.count && sq.forEach((e, i) => {
        const on = e.on < 0.3 + lv * 0.25 ? 1 : 0, d = R * big * e.d * (1 + pop * 0.35), up = smooth((f - levels[0].f) / 40);
        const front = smooth(Math.sin(e.a + f * 0.006) * 2);   // stones in front stay low: they never cover the face
        O.position.set(Math.cos(e.a + f * 0.006) * d, 0.2 + up * (1 - 0.72 * front) * (e.y * 3.4 * Math.max(0.5, lv * 0.6) + Math.sin(f * 0.07 + e.ph) * 0.22 + pop * 1.1), Math.sin(e.a + f * 0.006) * d);
        O.rotation.set(f * 0.03 + e.ph, f * 0.021, e.ph); O.scale.setScalar(Math.max(1e-4, e.s * on * k)); O.updateMatrix(); stones.setMatrixAt(i, O.matrix);
      });
      if (stones) stones.instanceMatrix.needsUpdate = true;
      light.intensity = (p.light ?? 9) * k * (0.7 + 0.35 * lv + pop * 2.2) * flick; under.intensity = light.intensity * 0.45; face.intensity = (p.fill ?? 10) * k;
    } };
  });

  // ---------------------------------------------------------------- stream
  // points [[x, y, z], ...] the path (2 or more), color, start (0), dur (frames the head takes to arrive, 26), width (0.42), tail (0.5 of the path)
  vfx.add("stream", (p, seed) => {
    const g = new THREE.Group(), color = p.color ?? "#7ad4ff", start = p.start ?? 0, dur = p.dur ?? 26, W = p.width ?? 0.42, tail = p.tail ?? 0.5, r = rng(seed);
    const pts = (p.points ?? [[0, 12, -8], [4, 6, 0], [0, 5, 2]]).map((a: number[]) => new THREE.Vector3(a[0], a[1], a[2])), curve = new THREE.CatmullRomCurve3(pts, false, "centripetal");
    const strands = Array.from({ length: 11 }, (_, i) => {
      const mat = shader(`varying vec2 vU; void main() { vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
        `uniform vec3 uColor; uniform float uHead, uTail, uT, uSeed; varying vec2 vU;
         void main() { float d = uHead - vU.x; if (d < 0.0 || d > uTail) discard; float k = pow(1.0 - d / uTail, 1.3), n = fbm(vec3(vU.x * 26.0 - uT * 0.3, vU.y * 5.0, uSeed));
           gl_FragColor = vec4(mix(uColor, vec3(max(uColor.r, max(uColor.g, uColor.b))), k * 0.7), k * (0.08 + 0.92 * smoothstep(0.38, 0.66, n))); }`,
        { uColor: { value: new THREE.Color(color).multiplyScalar(1.15) }, uHead: { value: 0 }, uTail: { value: tail }, uT: { value: 0 }, uSeed: { value: i * 3.7 } });
      const ph = r() * 6.28, turns = 1.5 + r() * 2, off = i ? W * (0.35 + r() * 1.5) : 0, n = 90, path: THREE.Vector3[] = [];
      const fr = curve.computeFrenetFrames(n, false);
      for (let j = 0; j <= n; j++) { const u = j / n, a = ph + u * turns * 6.28; path.push(curve.getPointAt(u).addScaledVector(fr.normals[j], Math.cos(a) * off * (1 - u * 0.75)).addScaledVector(fr.binormals[j], Math.sin(a) * off * (1 - u * 0.75))); }
      const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(path), 140, i ? W * (0.05 + r() * 0.07) : W * 0.16, 6, false), mat); m.renderOrder = 5; m.frustumCulled = false; g.add(m); return mat;
    });
    const N = 260, dust = new Sparks(N, color, 2), q = Array.from({ length: N }, () => ({ u: r(), a: r() * 6.28, d: r() * r(), s: r(), y: r() })); g.add(dust.mesh);
    const light = new THREE.PointLight(color, 0, 26, 1.4), at = new THREE.Vector3(); g.add(light);
    return { object: g, update: (f, camera) => {
      const d = (f - start) / dur, head = d < 1 ? smooth(d) * 0.35 + clamp01(d) * 0.65 : 1 + (d - 1) * 0.9;
      g.visible = d > 0 && head - tail < 1; if (!g.visible) return;
      strands.forEach((m) => { m.uniforms.uHead.value = head; m.uniforms.uT.value = f; });
      dust.update(camera, (i, s) => {
        const e = q[i], age = head - e.u; if (age < 0 || age > tail * 1.25) return;
        const k = age / (tail * 1.25), spread = W * (0.4 + e.d * 1.6 + k * 3.2); curve.getPointAt(e.u, at);
        s.x = at.x + Math.cos(e.a) * spread; s.y = at.y + (e.y - 0.5) * spread * 2 - k * k * 1.2; s.z = at.z + Math.sin(e.a) * spread; s.w = s.h = (0.1 + e.s * 0.2) * (1 - k); s.a = 1 - k;
      });
      curve.getPointAt(clamp01(head), light.position); light.intensity = (p.light ?? 8) * clamp01(1.4 - Math.max(0, head - 1) * 3);
    } };
  });

  // ---------------------------------------------------------------- shockwave
  // pos [x, y, z] or [x, z], color, at (0), size (1: about 9 studs of reach), rocks (34), cracks (true), sphere (true), rockColor
  vfx.add("shockwave", (p, seed) => {
    const g = new THREE.Group(), color = p.color ?? "#5ac8ff", at = p.at ?? 0, S = p.size ?? 1, r = rng(seed); g.position.copy(v3(p.pos, [0, 0, 0]));
    const waveMat = () => shader(`varying vec2 vP; void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      `uniform vec3 uColor; uniform float uT, uK; varying vec2 vP;
       void main() { float r = length(vP), a = atan(vP.y, vP.x), n = fbm(vec3(cos(a) * 3.0, sin(a) * 3.0, uT * 0.12)); float e = r - 0.86 - (n - 0.5) * 0.16;
         float b = smoothstep(0.035, 0.0, abs(e)) + 0.5 * smoothstep(-0.42, 0.0, e) * step(e, 0.0) * n; gl_FragColor = vec4(uColor, b * uK * smoothstep(1.0, 0.95, r)); }`,
      { uColor: { value: new THREE.Color(color).multiplyScalar(1.8) }, uT: { value: 0 }, uK: { value: 0 } });
    const flat = [0, 1].map(() => { const m = new THREE.Mesh(new THREE.CircleGeometry(1, 72), waveMat()); m.rotation.x = -Math.PI / 2; m.position.y = 0.16; m.renderOrder = 4; g.add(m); return m; });
    const dome = new THREE.Mesh(new THREE.CircleGeometry(1, 72), waveMat()); dome.position.y = 3; dome.renderOrder = 4; if (p.sphere !== false) g.add(dome);
    // glowing cracks that run outwards over the floor
    const verts: number[] = [], us: number[] = [];
    if (p.cracks !== false) for (let i = 0; i < 9; i++) {
      let a = (i / 9) * 6.2832 + r() * 0.5, x = Math.cos(a) * 0.6, z = Math.sin(a) * 0.6; const n = 8;
      for (let j = 0; j < n; j++) {
        a += (r() - 0.5) * 1.1; const len = (0.6 + r() * 0.9) * S, w0 = 0.13 * (1 - j / n) * S, w1 = 0.13 * (1 - (j + 1) / n) * S, nx = x + Math.cos(a) * len, nz = z + Math.sin(a) * len, px = -Math.sin(a), pz = Math.cos(a);
        const A = [x + px * w0, 0, z + pz * w0], B = [x - px * w0, 0, z - pz * w0], C = [nx + px * w1, 0, nz + pz * w1], D = [nx - px * w1, 0, nz - pz * w1];
        verts.push(...A, ...B, ...C, ...B, ...D, ...C); us.push(j, j, j + 1, j, j + 1, j + 1); x = nx; z = nz;
      }
    }
    const cg = new THREE.BufferGeometry(); cg.setAttribute("position", new THREE.Float32BufferAttribute(verts, 3)); cg.setAttribute("aU", new THREE.Float32BufferAttribute(us, 1));
    const cm = shader(`attribute float aU; varying float vU; void main() { vU = aU; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      `uniform vec3 uColor; uniform float uR, uK; varying float vU; void main() { if (vU > uR) discard; gl_FragColor = vec4(uColor, uK); }`,
      { uColor: { value: new THREE.Color(color).multiplyScalar(2) }, uR: { value: 0 }, uK: { value: 1 } });
    const cracks = new THREE.Mesh(cg, cm); cracks.position.y = 0.13; cracks.renderOrder = 3; cracks.frustumCulled = false; if (verts.length) g.add(cracks);
    const nr = p.rocks ?? 34, stones = rocks(Math.max(1, nr), p.rockColor ?? "#2c2e3c"), sq = Array.from({ length: nr }, () => ({ a: r() * 6.28, sp: (0.12 + r() * 0.34) * S, up: (0.3 + r() * 0.5) * Math.sqrt(S), s: (0.14 + Math.pow(r(), 3) * 0.75) * S, ph: r() * 6 })); g.add(stones);
    const N = 90, sp = new Sparks(N, color, 2.3), q = Array.from({ length: N }, () => ({ a: r() * 6.28, up: r(), v: 0.4 + r(), s: r() })); g.add(sp.mesh);
    const light = new THREE.PointLight(color, 0, 40 * S, 1.3); light.position.y = 3; g.add(light);
    return { object: g, update: (f, camera) => {
      const d = f - at, life = p.life ?? 60; g.visible = d >= 0 && d < life; if (!g.visible) return;
      flat.forEach((m, i) => { const u = clamp01((d - i * 5) / 24), e = 1 - Math.pow(1 - u, 2.6), M = m.material as THREE.ShaderMaterial; m.scale.setScalar(0.4 + e * (i ? 7 : 11) * S); M.uniforms.uT.value = d; M.uniforms.uK.value = d >= i * 5 ? (1 - u) * 0.95 : 0; });
      { const u = clamp01(d / 18), e = 1 - Math.pow(1 - u, 2.4), M = dome.material as THREE.ShaderMaterial; dome.quaternion.copy(camera.quaternion); dome.scale.setScalar(0.5 + e * 9 * S); M.uniforms.uT.value = d; M.uniforms.uK.value = Math.pow(1 - u, 1.4) * 0.8; }
      cm.uniforms.uR.value = d * 0.75; cm.uniforms.uK.value = Math.pow(1 - clamp01((d - 14) / (life - 14)), 1.5) * 0.95;
      sq.forEach((e, i) => { const y = 0.3 + e.up * d - 0.0135 * d * d, land = y < e.s * 0.5, t = land ? (e.up + Math.sqrt(e.up * e.up + 0.054 * 0.3)) / 0.027 : d; O.position.set(Math.cos(e.a) * (0.8 + e.sp * t), Math.max(y, e.s * 0.5), Math.sin(e.a) * (0.8 + e.sp * t)); O.rotation.set(t * 0.17 + e.ph, t * 0.11, e.ph); O.scale.setScalar(e.s * (1 - smooth((d - life + 8) / 8)) + 1e-4); O.updateMatrix(); stones.setMatrixAt(i, O.matrix); });
      stones.visible = nr > 0; stones.instanceMatrix.needsUpdate = true;
      sp.update(camera, (i, s) => { const e = q[i], u = d / 30; if (u > 1) return; const x = (1 - Math.pow(1 - u, 2.4)) * e.v * 8 * S, vy = e.up * 7 * S; s.dx = Math.cos(e.a) * 8; s.dy = vy - u * 8; s.dz = Math.sin(e.a) * 8; s.x = Math.cos(e.a) * x; s.z = Math.sin(e.a) * x; s.y = 1 + (vy * x) / (8 * S) - u * u * 4; s.w = 0.09 + e.s * 0.1; s.h = (0.3 + e.s * 1.1) * (1 - u); s.a = 1 - u; });
      light.intensity = (p.light ?? 34) * Math.pow(1 - clamp01(d / 26), 2);
    } };
  });

  // ---------------------------------------------------------------- beam
  // pos [x, z], color, start (0), until, radius (1.3), height (60): a column of light from the sky
  vfx.add("beam", (p, seed) => {
    const g = new THREE.Group(), color = p.color ?? "#9ad8ff", R = p.radius ?? 1.3, H = p.height ?? 60; g.position.copy(v3(p.pos, [0, 0, 0]));
    const mats = [1, 2.3].map((w, i) => {
      const geo = new THREE.PlaneGeometry(2 * R * w, H); geo.translate(0, H / 2, 0);
      const mat = shader(`varying vec2 vU; void main() { vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
        `uniform vec3 uColor; uniform float uT, uK, uW; varying vec2 vU; void main() { float x = abs(vU.x - 0.5) * 2.0 / uW, n = fbm(vec3(vU.x * 7.0, vU.y * 9.0 - uT * 0.16, 2.0)); float b = pow(max(0.0, 1.0 - x), 1.7) * (0.55 + 0.75 * n); gl_FragColor = vec4(mix(uColor, vec3(max(uColor.r, max(uColor.g, uColor.b))), pow(max(0.0, 1.0 - x), 3.0) * 0.7), b * uK * smoothstep(0.0, 0.015, vU.y)); }`,
        { uColor: { value: new THREE.Color(color).multiplyScalar(i ? 0.8 : 1.3) }, uT: { value: 0 }, uK: { value: 0 }, uW: { value: 1 } });
      const m = new THREE.Mesh(geo, mat); m.renderOrder = 3; m.frustumCulled = false; g.add(m); return mat;
    });
    const light = new THREE.PointLight(color, 0, 40, 1.3); light.position.set(0, 9, -1); g.add(light);
    return { object: g, update: (f, camera) => {
      const d = f - (p.start ?? 0), k = clamp01(d / 4) * (1 - smooth((f - (p.until ?? Infinity)) / 12)), open = 0.25 + 0.75 * (1 - Math.pow(1 - clamp01(d / 9), 3)) + 0.5 * Math.exp(-Math.max(0, d) / 5);
      g.visible = d >= 0 && k > 0; if (!g.visible) return;
      g.rotation.y = Math.atan2(camera.position.x - g.position.x, camera.position.z - g.position.z);
      mats.forEach((m, i) => { m.uniforms.uT.value = f; m.uniforms.uW.value = Math.min(1, open); m.uniforms.uK.value = k * (i ? 0.3 : 0.75) * (0.92 + 0.08 * hash01(Math.floor(f), seed)); });
      light.intensity = (p.light ?? 16) * k;
    } };
  });

  // ---------------------------------------------------------------- motes
  // Life in the air. color, count (90), centre [x, y, z], box [w, h, d], kind "sparks" (thin, drifting up with the wind) | "dust" (soft, slow), size (1), wind [x, y, z] studs per frame
  vfx.add("motes", (p, seed) => {
    const n = p.count ?? 90, c = p.centre ?? [0, 6, 0], b = p.box ?? [26, 14, 22], dust = p.kind === "dust", wind = p.wind ?? (dust ? [0.012, 0.004, 0.006] : [0.05, 0.045, 0.02]), size = p.size ?? 1, r = rng(seed);
    const s = new Sparks(n, p.color ?? "#ffb070", p.gain ?? (dust ? 0.9 : 1.9)), q = Array.from({ length: n }, () => ({ x: r(), y: r(), z: r(), v: 0.5 + r(), s: r(), ph: r() * 6.28 }));
    const wrap = (x: number) => x - Math.floor(x);
    return { object: s.mesh, update: (f, camera) => s.update(camera, (i, o) => {
      const e = q[i], u = wrap(e.x + (wind[0] * e.v * f) / b[0]), v = wrap(e.y + (wind[1] * e.v * f) / b[1]), w = wrap(e.z + (wind[2] * e.v * f) / b[2]);
      o.x = c[0] + (u - 0.5) * b[0] + Math.sin(f * 0.04 + e.ph) * 0.4; o.y = c[1] + (v - 0.5) * b[1] + Math.sin(f * 0.05 + e.ph * 2) * 0.3; o.z = c[2] + (w - 0.5) * b[2];
      if (!dust) { o.dx = wind[0] + Math.cos(f * 0.04 + e.ph) * 0.03; o.dy = wind[1] + Math.cos(f * 0.05 + e.ph) * 0.03; o.dz = wind[2]; }
      o.w = size * (dust ? 0.1 + e.s * 0.16 : 0.045 + e.s * 0.05); o.h = size * (dust ? o.w / size : 0.16 + e.s * 0.34);
      const edge = Math.min(u, 1 - u, v, 1 - v, w, 1 - w); o.a = clamp01(edge * 10) * (0.55 + 0.45 * Math.sin(f * (dust ? 0.05 : 0.22) + e.ph)) * (dust ? 0.5 : 1);
    }) };
  });

  // ---------------------------------------------------------------- backlight
  // color, intensity (2.2), from [x, y, z] direction in camera space (default: behind, above, to the right), keys [{ f, v }] strength over time
  vfx.add("backlight", (p) => {
    const g = new THREE.Group(), l = new THREE.DirectionalLight(p.color ?? "#5ab0ff", 0); g.add(l, l.target); const from = p.from ?? [0.6, 0.55, -1];
    return { object: g, update: (f, camera) => {
      const K: { f: number; v: number }[] = p.keys ?? [{ f: 0, v: 1 }]; let v = f < K[0].f ? 0 : K[0].v; for (let i = 1; i < K.length; i++) if (f >= K[i].f) v = K[i - 1].v + (K[i].v - K[i - 1].v) * smooth((f - K[i].f) / 6);
      const d = new THREE.Vector3(from[0], 0, from[2]).applyQuaternion(camera.quaternion); d.y = from[1]; l.position.copy(d.normalize().multiplyScalar(50)); l.intensity = (p.intensity ?? 2.2) * v;
    } };
  });

  // ---------------------------------------------------------------- spirit
  // of (name of a library giant or creature: "golem", "shade"...), color, core, appear (frame it rises, 0), rise (18), until, gain; every other
  // parameter goes to the creature itself (pos, size, yaw, acts...)
  vfx.add("spirit", (p, seed) => {
    const inner = vfx.get(p.of ?? "golem")({ ...p, type: p.of ?? "golem" }, seed), color = p.color ?? "#2f9bff", g = new THREE.Group();
    const body = spiritMat(color, p.core ?? "#04103a", p.gain ?? 1.15, false), shell = spiritMat(color, p.core ?? "#04103a", p.gain ?? 1.15, true), found: THREE.Mesh[] = [], marks: THREE.Mesh[] = [];
    inner.object.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) found.push(m); });
    for (const m of found) {
      const M = m.material as THREE.Material;
      if (Array.isArray(m.material) || (m as unknown as THREE.InstancedMesh).isInstancedMesh) continue;
      if ((M as THREE.MeshBasicMaterial).isMeshBasicMaterial) { if (M.transparent) m.visible = false; else marks.push(m); continue; }   // eyes stay as they are; the contact shadow goes
      m.material = body; m.castShadow = false; m.receiveShadow = false;
      const s = new THREE.Mesh(m.geometry, shell); s.renderOrder = 4; m.add(s);
    }
    const P = v3(p.pos, [0, 0, 0]), light = new THREE.PointLight(color, 0, 60, 1.2); light.position.set(P.x, 9, P.z + 6); g.add(inner.object, light);
    return { object: g, update: (f, camera) => {
      const d = f - (p.appear ?? 0), k = smooth(d / (p.rise ?? 18)) * (1 - smooth((f - (p.until ?? Infinity)) / 14)); g.visible = d >= 0 && k > 0.002; if (!g.visible) return;
      inner.update(f, camera); for (const m of marks) m.visible = k > 0.7; inner.object.position.y = (k - 1) * 7;
      for (const m of [body, shell]) { m.uniforms.uT.value = f; m.uniforms.uK.value = k; } shell.uniforms.uGrow.value = 0.75 + (1 - k) * 2.5; light.intensity = (p.light ?? 20) * k;
    } };
  });
};
