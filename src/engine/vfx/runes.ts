// Glowing runes and the rune portal (21/12, from the "cursed ring" reference): rune rows on walls or floors that wake one by one,
// carved obelisks whose runes climb to the top, and an upright portal that opens with a swirl.
// Like every effect, each one is a pure function of (frame, seed): nothing is integrated or remembered.
import * as THREE from "three";
import type { Registry } from "../core/registry";
import { hash01, rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import { circleTexture } from "./academy";
import type { VfxBuilder } from "./index";

const hdr = (hex: string, k: number) => new THREE.Color(hex).multiplyScalar(k);
const v3 = (a: number[] | undefined, d: [number, number, number]) => new THREE.Vector3(...((a ?? d) as [number, number, number]));
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const easeOut = (x: number) => 1 - Math.pow(1 - clamp01(x), 3);
let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.05));

const glyphTextures = new Map<number, THREE.Texture>();
/** one blocky rune in white with a baked halo: 3-5 strokes between the nodes of a 3x4 grid, sometimes a dot */
const glyphTexture = (k: number) => {
  let t = glyphTextures.get(k);
  if (t) return t;
  const S = 256, c = document.createElement("canvas"); c.width = c.height = S;
  const g = c.getContext("2d")!, r = rng(4100 + k * 53);
  const node = () => [S * (0.26 + 0.24 * Math.floor(r() * 3)), S * (0.16 + 0.226 * Math.floor(r() * 4))] as const;
  g.strokeStyle = g.fillStyle = "#fff"; g.lineCap = g.lineJoin = "round"; g.lineWidth = S * 0.075;
  g.shadowColor = "#fff"; g.shadowBlur = S * 0.07;
  const spine = r() < 0.6;   // most runes stand on a vertical stroke, like the reference
  g.beginPath();
  if (spine) { const x = S * (0.26 + 0.24 * Math.floor(r() * 3)); g.moveTo(x, S * 0.16); g.lineTo(x, S * 0.84); }
  const n = 2 + Math.floor(r() * 3);
  let [x, y] = node(); g.moveTo(x, y);
  for (let q = 0; q < n; q++) { [x, y] = node(); g.lineTo(x, y); if (r() < 0.3) { [x, y] = node(); g.moveTo(x, y); } }
  g.stroke(); g.stroke();   // twice: a brighter core over the halo
  if (r() < 0.45) { const [dx, dy] = node(); g.beginPath(); g.arc(dx, dy, S * 0.05, 0, Math.PI * 2); g.fill(); }
  t = new THREE.CanvasTexture(c); t.anisotropy = 8;
  glyphTextures.set(k, t);
  return t;
};

const GLYPH_GEO = new THREE.PlaneGeometry(1, 1);
/** glyph meshes that wake in turn: `at[i]` is the frame glyph i lights; a short over-bright flash, then a slow pulse */
class Glyphs {
  readonly lit: THREE.Mesh[] = [];
  readonly dark: THREE.Mesh[] = [];
  constructor(n: number, color: string, gain: number, carved: boolean, variant: number, private parent: THREE.Object3D) {
    for (let i = 0; i < n; i++) {
      const map = glyphTexture(variant * 97 + i);
      const m = new THREE.Mesh(GLYPH_GEO, new THREE.MeshBasicMaterial({ map, color: hdr(color, gain), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
      m.renderOrder = 3; this.lit.push(m); parent.add(m);
      if (carved) {   // the rune is there before it wakes: a dark cut in the stone
        const d = new THREE.Mesh(GLYPH_GEO, new THREE.MeshBasicMaterial({ map, color: "#000000", transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide }));
        d.renderOrder = 2; this.dark.push(d); parent.add(d);
      }
    }
  }
  place(i: number, x: number, y: number, z: number, size: number, rotX = 0) {
    for (const m of [this.lit[i], this.dark[i]]) { if (!m) continue; m.position.set(x, y, z); m.scale.setScalar(size); m.rotation.x = rotX; }
  }
  update(f: number, at: number[], until: number, flicker: boolean) {
    const fade = clamp01(1 - (f - until) / 10);
    let sum = 0;
    this.lit.forEach((m, i) => {
      const d = f - at[i];
      const on = d < 0 ? 0 : clamp01(d / 4) * (1 + 0.9 * Math.exp(-d / 5));
      const pulse = 0.82 + 0.18 * Math.sin(f * 0.17 + i * 1.7) + (flicker ? 0.12 * (hash01(Math.floor(f / 3) + i * 31, 7) - 0.5) : 0);
      const o = on * pulse * fade;
      m.visible = o > 0.01; (m.material as THREE.MeshBasicMaterial).opacity = Math.min(1, o);
      sum += Math.min(1, o);
    });
    return this.lit.length ? sum / this.lit.length : 0;
  }
}

/** frames at which n glyphs wake, from `appear` over `wake` frames, in order or shuffled by `seed` */
const wakeOrder = (n: number, appear: number, wake: number, order: string, seed: number) => {
  const idx = Array.from({ length: n }, (_, i) => i);
  if (order === "random") { const r = rng(seed * 13 + 5); for (let i = n - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [idx[i], idx[j]] = [idx[j], idx[i]]; } }
  const at = new Array<number>(n);
  idx.forEach((g, k) => (at[g] = appear + (n > 1 ? (wake * k) / (n - 1) : 0)));
  return at;
};

export const addRunes = (vfx: Registry<VfxBuilder>) => {
  // ---------------------------------------------------------------- runes
  // a block of runes on a wall or the floor. pos [x, y, z] (centre), cols (6), rows (1), size (glyph size, 1.1), gap (0.35),
  // tilt: 90 = upright facing +Z (default), 0 = flat on the floor; yaw turns it. color ("#6fe3ff"), gain (2), appear (0),
  // wake (frames from the first rune to the last, 18), order ("seq" left to right and top to bottom | "random"), until,
  // carved (true: the runes show as dark cuts before they wake), flicker (true), light (point light, 6), variant (which runes)
  vfx.add("runes", (p, seed) => {
    const g = new THREE.Group(), cols = p.cols ?? 6, rows = p.rows ?? 1, size = p.size ?? 1.1, gap = p.gap ?? 0.35, step = size + gap;
    g.position.copy(v3(p.pos, [0, 2, 0]));
    g.rotation.order = "YXZ"; g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0); g.rotation.x = THREE.MathUtils.degToRad((p.tilt ?? 90) - 90);
    const glyphs = new Glyphs(cols * rows, p.color ?? "#6fe3ff", p.gain ?? 2, p.carved ?? true, p.variant ?? seed % 7, g);
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) glyphs.place(j * cols + i, (i - (cols - 1) / 2) * step, ((rows - 1) / 2 - j) * step, 0.03, size);
    const at = wakeOrder(cols * rows, p.appear ?? 0, p.wake ?? 18, p.order ?? "seq", seed);
    const light = new THREE.PointLight(p.color ?? "#6fe3ff", 0, Math.max(cols, rows) * step * 2, 1.6); light.position.set(0, 0, 1.4); g.add(light);
    const until = p.until ?? Infinity, flicker = p.flicker ?? true;
    return { object: g, update: (f) => { light.intensity = (p.light ?? 6) * glyphs.update(f, at, until, flicker); } };
  });

  // ---------------------------------------------------------------- obelisk
  // a carved stone needle whose runes light from the bottom up and end in a glowing tip. pos [x, z], height (9), width (1.8 at the foot),
  // yaw, stone ("#3a3846"), color ("#6fe3ff"), gain (2.2), appear (0), wake (24), until, light (10), variant
  vfx.add("obelisk", (p, seed) => {
    const g = new THREE.Group(), H = p.height ?? 9, wb = (p.width ?? 1.8) / 2, wt = wb * 0.62, pos = p.pos ?? [0, 0];
    g.position.set(pos[0], 0, pos[1]); g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
    const stone = new THREE.MeshStandardMaterial({ color: p.stone ?? "#3a3846", roughness: 0.9, flatShading: true });
    const sh = (m: THREE.Mesh) => { m.castShadow = true; m.receiveShadow = true; return m; };
    const shaft = sh(new THREE.Mesh(new THREE.CylinderGeometry(wt * Math.SQRT2, wb * Math.SQRT2, H, 4, 1), stone)); shaft.rotation.y = Math.PI / 4; shaft.position.y = H / 2; g.add(shaft);
    const tipH = wt * 1.6, tip = sh(new THREE.Mesh(new THREE.ConeGeometry(wt * Math.SQRT2, tipH, 4), stone)); tip.rotation.y = Math.PI / 4; tip.position.y = H + tipH / 2; g.add(tip);
    const base = sh(new THREE.Mesh(new THREE.BoxGeometry(wb * 2.8, 0.7, wb * 2.8), stone)); base.position.y = 0.35; g.add(base);
    const rows = Math.max(2, Math.floor((H - 1.4) / (wb * 1.25))), size = wb * 0.95, lean = Math.atan((wb - wt) / H);
    const color = p.color ?? "#6fe3ff", glyphs = new Glyphs(rows * 4, color, p.gain ?? 2.2, true, p.variant ?? seed % 7, g);
    for (let side = 0; side < 4; side++) {
      const face = new THREE.Group(); face.rotation.y = (side * Math.PI) / 2; g.add(face);
      for (let j = 0; j < rows; j++) {
        const y = 1.2 + (j + 0.5) * ((H - 1.6) / rows), half = wb + (wt - wb) * (y / H), i = side * rows + j;
        glyphs.place(i, 0, y, half + 0.03, size, -lean);
        face.add(glyphs.lit[i], glyphs.dark[i]);
      }
    }
    const appear = p.appear ?? 0, wake = p.wake ?? 24;
    const at = glyphs.lit.map((_, i) => appear + (wake * (i % rows)) / Math.max(1, rows - 1));   // all four faces climb together
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: hdr(color, 2.4), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
    glow.position.y = H + tipH * 0.55; g.add(glow);
    const light = new THREE.PointLight(color, 0, H * 2.2, 1.6); light.position.y = H * 0.6; g.add(light);
    const until = p.until ?? Infinity;
    return {
      object: g,
      update: (f) => {
        const lit = glyphs.update(f, at, until, true), top = clamp01((f - appear - wake) / 6) * clamp01(1 - (f - until) / 10);
        glow.visible = top > 0; glow.scale.setScalar(wb * (3.2 + 0.4 * Math.sin(f * 0.2)) * top);
        light.intensity = (p.light ?? 10) * Math.max(lit, top);
      },
    };
  });

  // ---------------------------------------------------------------- portal
  // an upright portal: a ring of carved stones whose runes light, a rune circle and a swirl that opens from the centre, with sparks
  // pulled in. pos [x, y, z] (centre; y defaults to radius + 0.6), radius (3), yaw (faces +Z at 0), color ("#b06bff"),
  // core (colour of the eye, "#12041f"), appear (0: the stones start to light), open (frame the swirl starts to open, appear + 18),
  // grow (frames the swirl takes to open, 24), until, frame (true: the stone ring), sparks (70), light (24), gain (2)
  vfx.add("portal", (p, seed) => {
    const R = p.radius ?? 3, color = p.color ?? "#b06bff", gain = p.gain ?? 2, appear = p.appear ?? 0, open = p.open ?? appear + 18, grow = p.grow ?? 24, until = p.until ?? Infinity;
    const g = new THREE.Group(); g.position.copy(v3(p.pos, [0, R + 0.6, 0]));
    g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
    // the swirl: polar bands twisted towards the centre, bright rim, dark eye
    const swirl = new THREE.ShaderMaterial({
      uniforms: { uT: { value: 0 }, uOpen: { value: 0 }, uColor: { value: hdr(color, gain) }, uCore: { value: new THREE.Color(p.core ?? "#12041f") }, uSeed: { value: (seed % 97) * 0.37 } },
      vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform float uT, uOpen, uSeed; uniform vec3 uColor, uCore; varying vec2 vUv;
        void main(){
          vec2 q = vUv * 2.0 - 1.0; float r = length(q); if (r > 1.0) discard;
          float a = atan(q.y, q.x);
          float lr = log(r + 0.02), band = sin(a * 3.0 - lr * 5.0 + uT * 0.16 + uSeed) * 0.5 + 0.5;   // log spiral arms
          float fine = sin(a * 3.0 - lr * 5.0 + uT * 0.16 + uSeed + 0.9 + sin(r * 18.0 - uT * 0.2) * 0.25) * 0.5 + 0.5;
          float arms = smoothstep(0.55, 1.0, band) + 0.35 * smoothstep(0.8, 1.0, fine);
          float rim = smoothstep(0.78, 0.99, r), eye = smoothstep(0.3, 0.0, r);
          vec3 c = uCore + uColor * 0.5 * arms * (0.25 + 0.75 * r) + uColor * rim * 0.75 + uColor * eye * 0.12 * (0.6 + 0.4 * sin(uT * 0.3));
          gl_FragColor = vec4(c, smoothstep(1.0, 0.93, r) * uOpen);
          #include <colorspace_fragment>
        }`,
      transparent: true, depthWrite: false, side: THREE.DoubleSide,
    });
    const disk = new THREE.Mesh(new THREE.CircleGeometry(1, 72), swirl); disk.renderOrder = 2; g.add(disk);
    const halo = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: disc(), color: hdr(color, 1.2), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
    halo.position.z = -0.05; g.add(halo);
    const ring = [0, 1].map((k) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({ map: circleTexture(k), color: hdr(color, gain * 0.8), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
      m.position.z = 0.06 + k * 0.03; m.renderOrder = 3; g.add(m); return m;
    });
    // the stone ring: blocks around the hole, one rune each, lit in turn from the bottom up both sides
    const N = p.frame === false ? 0 : Math.max(10, Math.round(R * 4.4)), rf = R * 1.32;
    const stone = new THREE.MeshStandardMaterial({ color: p.stone ?? "#3a3846", roughness: 0.9, flatShading: true });
    const glyphs = new Glyphs(N, color, gain * 1.1, true, p.variant ?? seed % 7, g), at: number[] = [];
    for (let i = 0; i < N; i++) {
      const a = -Math.PI / 2 + ((i + 0.5) / N) * Math.PI * 2, blk = new THREE.Mesh(new THREE.BoxGeometry(R * 0.62, ((Math.PI * 2 * rf) / N) * 0.9, 0.9), stone);
      blk.position.set(Math.cos(a) * rf, Math.sin(a) * rf, 0); blk.rotation.z = a; blk.castShadow = blk.receiveShadow = true; g.add(blk);
      glyphs.place(i, Math.cos(a) * rf, Math.sin(a) * rf, 0.48, R * 0.32);
      const fromBottom = Math.min(i + 0.5, N - i - 0.5) / (N / 2);   // 0 at the bottom, 1 at the top
      at.push(appear + fromBottom * Math.max(6, open - appear - 2));
    }
    // sparks pulled into the eye along a spiral
    const S = p.sparks ?? 70, sp = new Float32Array(S * 3), sg = new THREE.BufferGeometry(); sg.setAttribute("position", new THREE.BufferAttribute(sp, 3));
    const sparks = new THREE.Points(sg, new THREE.PointsMaterial({ map: disc(), color: hdr(color, 2.2), size: R * 0.09, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
    sparks.position.z = 0.25; g.add(sparks);
    const light = new THREE.PointLight(color, 0, R * 9, 1.4); light.position.set(0, 0, R * 0.8); g.add(light);
    return {
      object: g,
      update: (f) => {
        const fade = clamp01(1 - (f - until) / 12), o = easeOut((f - open) / grow) * fade, pre = clamp01((f - appear) / 10) * fade;
        g.visible = f >= appear && fade > 0;
        swirl.uniforms.uT.value = f; swirl.uniforms.uOpen.value = clamp01(o * 1.3);
        disk.scale.setScalar(R * Math.max(0.001, o)); disk.visible = o > 0.001;
        halo.scale.setScalar(R * 3.4 * Math.max(0.15 * pre, o)); (halo.material as THREE.MeshBasicMaterial).opacity = 0.55 * Math.max(0.3 * pre, o);
        ring.forEach((m, k) => {
          m.scale.setScalar(R * (k ? 0.88 : 1.12) * (0.8 + 0.2 * pre));
          m.rotation.z = THREE.MathUtils.degToRad(f * (k ? -1.4 : 0.7));
          (m.material as THREE.MeshBasicMaterial).opacity = pre * (0.75 + 0.25 * Math.sin(f * 0.3 + k)) * (k ? 1 - 0.85 * o : 1);   // the inner circle gives way to the swirl
        });
        glyphs.update(f, at, until, true);
        sparks.visible = o > 0.05;
        for (let i = 0; i < S; i++) {
          const ph = (f / 40 + hash01(i, seed)) % 1, rad = R * (1.25 - 1.15 * ph), a = hash01(i + 300, seed) * Math.PI * 2 + ph * 4.5;
          sp[i * 3] = Math.cos(a) * rad; sp[i * 3 + 1] = Math.sin(a) * rad; sp[i * 3 + 2] = (1 - ph) * 0.4;
        }
        sg.attributes.position.needsUpdate = true;
        light.intensity = (p.light ?? 24) * Math.max(o, pre * 0.25);
      },
    };
  });
};
