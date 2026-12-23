// Fine detail for every surface (23/12): fine relief, soft colour variation and a light edge are added to the standard
// materials by the shader, so all the sets, props and characters get them without touching their colours or shapes.
// The kind of surface comes from material.userData.kind: "cloth" | "denim" | "hair" | "skin" | "leaf"; anything else is "grain".
// Building surfaces with real relief (23/12, `surface()` in sets/kit.ts): "rock" | "brick" | "cobble" | "plank" | "shingle" |
// "snow" | "metal". They are lit stone by stone, dark in the joints, and wet stone and metal mirror the sky of the shot.
// scene.userData.snow (0..1) lays snow on everything that faces up, in the whole set.
import * as THREE from "three";
import { hash01, rng } from "../core/rng";
import { fbmField } from "../tex/textures";
import { coursedStones, stoneCells } from "../tex/relief";

type Soft = "grain" | "cloth" | "denim" | "hair";
type Hard = "rock" | "brick" | "cobble" | "plank" | "shingle" | "snow" | "metal";
type Kind = { map: Soft | Hard; scale: number; relief: number; tint: number; rough: number; mottle: number; rim: number; ground: number;
  /** hard surfaces: how dark the joints are, how wet the stone is (0..1), how much of the sky it mirrors, how much snow stays on it */
  cavity?: number; wet?: number; mirror?: number; snow?: number };
const KINDS: Record<string, Kind> = {
  grain: { map: "grain", scale: 0.42, relief: 0.2, tint: 0.16, rough: 0.12, mottle: 0.12, rim: 0.1, ground: 0.2 },
  cloth: { map: "cloth", scale: 0.95, relief: 0.4, tint: 0.12, rough: 0, mottle: 0.05, rim: 0.3, ground: 0 },
  denim: { map: "denim", scale: 1.1, relief: 0.3, tint: 0.2, rough: 0, mottle: 0.12, rim: 0.3, ground: 0 },
  hair: { map: "hair", scale: 1.0, relief: 0.34, tint: 0.2, rough: -0.24, mottle: 0.06, rim: 0.5, ground: 0 },
  skin: { map: "grain", scale: 1.6, relief: 0.05, tint: 0.02, rough: 0, mottle: 0.03, rim: 0.3, ground: 0 },
  leaf: { map: "grain", scale: 0.6, relief: 0.2, tint: 0.2, rough: 0, mottle: 0.16, rim: 0.16, ground: 0 },
  rock: { map: "rock", scale: 0.085, relief: 1.5, tint: 0.34, rough: 0.1, mottle: 0.2, rim: 0.2, ground: 0.25, cavity: 0.62, snow: 1 },
  brick: { map: "brick", scale: 0.2, relief: 1.0, tint: 0.34, rough: 0.1, mottle: 0.16, rim: 0.12, ground: 0.25, cavity: 0.5, snow: 0.8 },
  cobble: { map: "cobble", scale: 0.1, relief: 1.35, tint: 0.4, rough: 0, mottle: 0.2, rim: 0.1, ground: 0, cavity: 0.66, wet: 0.8, mirror: 0.7, snow: 0.36 },
  plank: { map: "plank", scale: 0.155, relief: 0.8, tint: 0.4, rough: 0.14, mottle: 0.14, rim: 0.14, ground: 0.2, cavity: 0.5, snow: 0.9 },
  shingle: { map: "shingle", scale: 0.14, relief: 1.1, tint: 0.36, rough: 0.1, mottle: 0.16, rim: 0.2, ground: 0, cavity: 0.5, snow: 1 },
  snow: { map: "snow", scale: 0.05, relief: 0.75, tint: 0.05, rough: 0, mottle: 0.05, rim: 0.22, ground: 0, snow: 0 },
  metal: { map: "metal", scale: 0.3, relief: 0.35, tint: 0.24, rough: 0.2, mottle: 0.2, rim: 0.3, ground: 0, mirror: 1, snow: 0.8 },
};
const BIG = 1024;

const sm = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** height (0..1) and shade (0..1) of a hard surface, tileable, 1024 px */
const hardField = (k: Hard) => {
  const S = BIG, h = new Float32Array(S * S), v = new Float32Array(S * S), fine = fbmField(S, 61, 64, 4, 0.62), slow = fbmField(S, 62, 6, 4);
  if (k === "cobble" || k === "brick" || k === "rock") {
    const c = k === "cobble" ? stoneCells(S, 17, 9, { joint: 0.2, dome: 0.62, jitter: 0.7 }) : k === "brick" ? coursedStones(S, 23, { rows: 10, width: [1.7, 2.3], rowVar: 0.04, joint: 0.18, round: 0.12, wobble: 0.05 })
      : stoneCells(S, 29, 6, { joint: 0.1, dome: 0.5, jitter: 1, aspect: 1.5 });
    const crack = k === "rock" ? stoneCells(S, 31, 17, { joint: 0.12, dome: 0.4, jitter: 1, aspect: 1.3 }) : null, r = Array.from({ length: c.count }, (_, i) => hash01(i * 7 + 3, 5));
    for (let i = 0; i < S * S; i++) {
      const e = c.height.data[i];
      if (k === "rock") { // broken faces: big blocks tilted each its own way, smaller cracks and ledges on top
        const x = (i % S) / S, y = Math.floor(i / S) / S, id = c.id[i], tilt = Math.sin(x * 6.283 + r[id] * 6.28) * 0.12 + Math.sin(y * 6.283 * 2 + r[id] * 9) * 0.1;
        h[i] = e * (0.5 + 0.2 * r[id] + tilt) + 0.22 * crack!.height.data[i] * e + (fine[i] - 0.5) * 0.24 + (Math.abs(slow[i] - 0.5) < 0.012 ? -0.14 : 0);
        v[i] = 0.32 * r[id] + 0.3 * fine[i] + 0.38 * slow[i];
      } else { h[i] = e * (0.82 + 0.18 * slow[i]) + (fine[i] - 0.5) * (k === "brick" ? 0.2 : 0.12) * e + (1 - e) * fine[i] * 0.1; v[i] = 0.62 * r[c.id[i]] + 0.38 * fine[i]; }
    }
  } else if (k === "plank") { // boards along u: a groove between them, long grain, a few knots
    const rows = 8, r = rng(37), shift = Array.from({ length: rows }, () => r()), tone = Array.from({ length: rows * 4 }, () => r()), grain = fbmField(S, 63, 8, 4);
    const at = (x: number, y: number) => grain[((Math.floor(y) % S + S) % S) * S + ((Math.floor(x) % S + S) % S)];
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      const i = y * S + x, q = (y / S) * rows, row = Math.floor(q), f = q - row, u = ((x / S) * 2 + shift[row]) % 2, cut = Math.min(u % 1, 1 - (u % 1)), edge = Math.min(f, 1 - f);
      const g = at(x * 0.12 + row * 171, y * 3.2 + Math.sin(x / S * 12.566 + row) * 14), lines = 0.5 + 0.5 * Math.sin((g * 9 + f * 2.2) * 6.283);
      h[i] = sm(0.0, 0.07, edge) * sm(0, 0.006, cut) * (0.78 + 0.16 * lines + 0.06 * fine[i]); v[i] = 0.5 * tone[row * 4 + Math.floor(u)] + 0.32 * lines + 0.18 * fine[i];
    }
  } else if (k === "shingle") { // rows of split wooden tiles: thick at the lower edge, thin where the next row covers them
    const rows = 8, cols = 11, r = rng(41), tone = Array.from({ length: rows * cols }, () => r()), low = Array.from({ length: rows * cols }, () => r());
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      const i = y * S + x, col0 = (x / S) * cols; let q = (y / S) * rows, row = Math.floor(q), c = Math.floor(col0 + (row % 2) * 0.5) % cols; q += (low[row * cols + c] - 0.5) * 0.22;
      row = ((Math.floor(q) % rows) + rows) % rows; const f = q - Math.floor(q), uc = col0 + (row % 2) * 0.5, u = uc - Math.floor(uc); c = Math.floor(uc) % cols;
      h[i] = sm(0, 0.06, Math.min(u, 1 - u)) * (0.25 + 0.7 * f) * sm(1, 0.94, f) + (fbmLine(fine, x, y, S) - 0.5) * 0.16; v[i] = 0.7 * tone[row * cols + c] + 0.3 * fine[i];
    }
  } else if (k === "snow") { // drifts, small lumps and a crisp grain
    const lump = fbmField(S, 64, 20, 3);
    for (let i = 0; i < S * S; i++) { h[i] = 0.62 * slow[i] + 0.28 * lump[i] + 0.1 * fine[i]; v[i] = 0.5 * slow[i] + 0.5 * fine[i]; }
  } else { // metal: hammered, scratched
    const d = stoneCells(S, 43, 26, { joint: 0.6, dome: 1, jitter: 1 });
    for (let i = 0; i < S * S; i++) { h[i] = 0.55 * d.height.data[i] + 0.45 * fbmLine(fine, (i % S) * 3, Math.floor(i / S), S); v[i] = 0.5 * slow[i] + 0.5 * fine[i]; }
  }
  return { h, v };
};
/** the noise dragged along one axis: fibres and scratches */
const fbmLine = (f: Float32Array, x: number, y: number, S: number) => (f[y * S + (x % S)] + f[((y + 9) % S) * S + (x % S)] + f[((y + 23) % S) * S + (x % S)] + f[((y + 41) % S) * S + (x % S)]) / 4;

const upload = (d: Uint8Array, S: number) => {
  const t = new THREE.DataTexture(d, S, S, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
  return t;
};
const SOFT = new Set(["grain", "cloth", "denim", "hair"]);

/** RG = slope of the height field, B = value (0.5 = no change), A = height (hard surfaces). Tileable. */
const maps: Partial<Record<Kind["map"], THREE.DataTexture>> = {};
const detailMap = (k: Kind["map"]) => {
  const done = maps[k];
  if (done) return done;
  if (!SOFT.has(k)) {
    const { h, v } = hardField(k as Hard), S = BIG, d = new Uint8Array(S * S * 4), b8 = (x: number) => Math.max(0, Math.min(255, x));
    let lo = Infinity, hi = -Infinity, mean = 0;
    for (let i = 0; i < h.length; i++) { lo = Math.min(lo, h[i]); hi = Math.max(hi, h[i]); mean += v[i] / h.length; }
    const at = (x: number, y: number) => (h[((y + S) % S) * S + ((x + S) % S)] - lo) / (hi - lo), G = k === "snow" ? 9 : 4.5;
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      const i = y * S + x;
      d[i * 4] = b8(127.5 + (at(x - 1, y) - at(x + 1, y)) * 127.5 * G); d[i * 4 + 1] = b8(127.5 + (at(x, y - 1) - at(x, y + 1)) * 127.5 * G);
      d[i * 4 + 2] = b8(127.5 + (v[i] - mean) * 255); d[i * 4 + 3] = at(x, y) * 255;
    }
    return (maps[k] = upload(d, S));
  }
  const S = 512, h = new Float32Array(S * S);
  if (k === "cloth") { // knit: columns of small slanted stitches
    const n = 28, soft = fbmField(S, 31, 8, 4);
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      const u = (x / S) * n, col = u - Math.floor(u), slant = Math.abs(col - 0.5) * 1.2, v = (y / S) * n * 1.25 + slant, row = v - Math.floor(v);
      h[y * S + x] = 0.62 * Math.sin(Math.PI * row) * Math.pow(Math.sin(Math.PI * ((col * 2) % 1)), 0.5) + 0.38 * soft[y * S + x];
    }
  } else if (k === "denim") { // fine diagonal twill with slubs
    const soft = fbmField(S, 53, 32, 4, 0.7);
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) h[y * S + x] = 0.45 * (0.5 + 0.5 * Math.sin(((x + y) / S) * 64 * Math.PI * 2)) + 0.55 * soft[y * S + x];
  } else {
    const a = fbmField(S, k === "hair" ? 47 : 23, k === "hair" ? 64 : 12, k === "hair" ? 3 : 4, k === "hair" ? 0.9 : 0.65), b = fbmField(S, 77, 128, 2, 0.6);
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) h[y * S + x] = k === "hair" ? a[y * S + x] : a[y * S + x] * 0.6 + b[y * S + x] * 0.4;
    if (k === "hair") { // strands: the noise is dragged along the vertical
      const out = new Float32Array(S * S), L = 200;
      for (let x = 0; x < S; x++) { let s = 0; for (let y = -L; y < 0; y++) s += h[((y + S) % S) * S + x]; for (let y = 0; y < S; y++) { out[y * S + x] = s / L; s += h[y * S + x] - h[((y - L + S) % S) * S + x]; } }
      h.set(out);
    }
  }
  let lo = Infinity, hi = -Infinity;
  for (const v of h) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
  const d = new Uint8Array(S * S * 4), at = (x: number, y: number) => (h[((y + S) % S) * S + ((x + S) % S)] - lo) / (hi - lo), G = k === "grain" ? 5 : 4;
  let mean = 0;
  for (let i = 0; i < h.length; i++) mean += (h[i] - lo) / (hi - lo) / h.length;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const i = (y * S + x) * 4;
    d[i] = Math.max(0, Math.min(255, 127.5 + (at(x - 1, y) - at(x + 1, y)) * 127.5 * G)); d[i + 1] = Math.max(0, Math.min(255, 127.5 + (at(x, y - 1) - at(x, y + 1)) * 127.5 * G));
    d[i + 2] = Math.max(0, Math.min(255, 127.5 + (at(x, y) - mean) * 255)); d[i + 3] = 255;
  }
  return (maps[k] = upload(d, S));
};

export type Air = { /** colour of the light edge */ rim: { value: THREE.Color }; /** how much snow lies on whatever faces up */ snow: { value: number }; /** the sky of the shot, for wet stone and metal */ sky?: () => THREE.Texture };

/** adds the detail to one material (once) */
export const addDetail = (m: THREE.MeshStandardMaterial, air: Air) => {
  if (m.userData.detailed) return;
  m.userData.detailed = true;
  const name = KINDS[m.userData.kind as string] ? (m.userData.kind as string) : "grain", k = KINDS[name], hard = !SOFT.has(k.map), turn = !!m.userData.turn;
  // characters keep the pattern stuck to the body when they grow or shrink; the world uses real size
  const body = name === "cloth" || name === "denim" || name === "hair" || name === "skin";
  const snowy = !body && air.snow.value > 0 && (k.snow ?? 1) > 0 && m.userData.snow !== 0, zoom = (m.userData.zoom as number) ?? 1;
  if (k.mirror && air.sky && !m.envMap) { m.envMap = air.sky(); m.envMapIntensity = k.mirror * ((m.userData.mirror as number) ?? 1); }
  m.onBeforeCompile = (s) => {
    s.uniforms.uDetail = { value: detailMap(k.map) }; s.uniforms.uRim = air.rim; s.uniforms.uZoom = { value: k.scale * zoom };
    if (hard) s.uniforms.uFine = { value: detailMap("grain") };
    if (snowy) s.uniforms.uSnow = { value: air.snow.value * (k.snow ?? 1) * ((m.userData.snow as number) ?? 1) };
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vDP; varying vec3 vDN; varying float vDY; varying vec3 vDW; varying float vDU;")
      .replace("#include <begin_vertex>", `#include <begin_vertex>
        vDN = normal; vDP = position${body ? "" : " * vec3(length(modelMatrix[0].xyz), length(modelMatrix[1].xyz), length(modelMatrix[2].xyz))"};
        vec4 dW = vec4(position, 1.0); vec3 dWN = normal;
        #ifdef USE_INSTANCING
          dW = instanceMatrix * dW; dWN = mat3(instanceMatrix) * dWN;
          ${hard ? "vDP *= vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz)); vDP += fract(instanceMatrix[3].xyz * 0.37) * 9.0;" : ""}
        #endif
        dW = modelMatrix * dW; vDY = dW.y; vDW = dW.xyz; vDU = normalize(mat3(modelMatrix) * dWN).y;`);
    const f = (x: number) => x.toFixed(4);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
        varying vec3 vDP; varying vec3 vDN; varying float vDY; varying vec3 vDW; varying float vDU; uniform sampler2D uDetail; uniform vec3 uRim; uniform mat3 normalMatrix; uniform float uZoom;
        ${hard ? "uniform sampler2D uFine;" : ""} ${snowy ? "uniform float uSnow;" : ""}`)
      .replace("#include <color_fragment>", `#include <color_fragment>
        vec3 dA = abs(vDN); int dAx = dA.x > max(dA.y, dA.z) ? 0 : dA.y > dA.z ? 1 : 2;
        vec2 dUv = (dAx == 0 ? vDP.zy : dAx == 1 ? vDP.xz : vDP.xy)${turn ? ".yx" : ""} * uZoom;
        vec4 dT = texture2D(uDetail, dUv); float dBig = texture2D(uDetail, dUv * 0.093 + 0.37).b - 0.5;
        ${hard ? "vec4 dF2 = texture2D(uFine, dUv * 7.3 + 0.21); dT.rg += (dF2.rg - 0.5) * 0.22; dT.b += (dF2.b - 0.5) * 0.3;" : ""}
        diffuseColor.rgb *= 1.0 + (dT.b - 0.5) * ${f(k.tint * 2)} + dBig * ${f(k.mottle * 2)};
        ${k.cavity ? `diffuseColor.rgb *= mix(${f(1 - k.cavity)}, 1.0, smoothstep(0.08, 0.6, dT.a));` : ""}
        ${k.ground ? `diffuseColor.rgb *= mix(${f(1 - k.ground)}, 1.0, abs(vDN.y) > 0.8 ? 1.0 : smoothstep(-0.2, 2.2, vDY));` : ""}
        ${snowy ? `float dSn = smoothstep(0.42, 0.72, vDU + (texture2D(uDetail, vDW.xz * 0.31 + 0.13).b - 0.5) * 0.5 + dBig * 0.3) * smoothstep(0.0, 0.25, uSnow - 0.22 * (0.5 + dBig * 3.0)${k.cavity ? " + (0.5 - dT.a) * 0.5" : ""});
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.80, 0.87, 0.98) * (1.0 + dBig * 0.1), dSn * 0.96);` : ""}`)
      .replace("#include <roughnessmap_fragment>", `#include <roughnessmap_fragment>
        roughnessFactor = clamp(roughnessFactor + ${f(k.rough)} * (dT.b - 0.5) * 2.0 ${k.rough < 0 ? `+ ${f(k.rough)}` : ""}, ${k.mirror ? "0.12" : "0.25"}, 1.0);
        ${k.wet ? `roughnessFactor = mix(roughnessFactor, mix(0.1, 0.46, smoothstep(0.15, 0.8, dT.a)), ${f(k.wet)});` : ""}
        ${snowy ? "roughnessFactor = mix(roughnessFactor, 0.92, dSn);" : ""}`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
        { vec2 dS = (dT.rg - 0.5) * ${f(k.relief * 2)} ${snowy ? "* (1.0 - 0.8 * dSn)" : ""}; ${turn ? "dS = dS.yx;" : ""}
          vec3 dL = dAx == 0 ? vec3(0.0, dS.y, dS.x) : dAx == 1 ? vec3(dS.x, 0.0, dS.y) : vec3(dS, 0.0);
          normal = normalize(normal + normalize(normalMatrix * dL + 1e-5) * length(dL)); }`)
      .replace("#include <opaque_fragment>", `{ float dF = pow(1.0 - saturate(dot(normal, normalize(vViewPosition))), 3.0);
          float dUp = smoothstep(-0.35, 0.7, dot(normal, normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz)));
          outgoingLight += uRim * dF * dUp * ${f(k.rim)} * (0.35 + diffuseColor.rgb);
          ${k.map === "snow" || snowy ? `{ vec3 sp = floor(vDW * 11.0); float hs = fract(sin(dot(sp, vec3(12.9898, 78.233, 37.719))) * 43758.5453);   // glints of the crystals
            float tw = fract(hs * 57.0 + dot(normalize(vViewPosition), vec3(3.1, 5.7, 2.3))); float near = smoothstep(34.0, 9.0, length(vViewPosition));
            vec3 fr = fract(vDW * 11.0) - 0.5; outgoingLight += (0.35 + outgoingLight) * step(0.955, hs) * smoothstep(0.75, 1.0, tw) * smoothstep(0.32, 0.08, length(fr)) * near * 1.5 ${snowy && k.map !== "snow" ? "* dSn" : ""}; }` : ""}
          outgoingLight = any(isnan(outgoingLight)) ? diffuseColor.rgb : min(outgoingLight, vec3(6.0)); } // one wild pixel would blow up the bloom
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => "detail-" + name + (turn ? "-t" : "") + (snowy ? "-s" : "");
  m.needsUpdate = true;
};
