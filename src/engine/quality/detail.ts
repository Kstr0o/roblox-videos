// Fine detail for every surface (23/12): fine relief, soft colour variation and a light edge are added to the standard
// materials by the shader, so all the sets, props and characters get them without touching their colours or shapes.
// The kind of surface comes from material.userData.kind: "cloth" | "denim" | "hair" | "skin" | "leaf"; anything else is "grain".
import * as THREE from "three";
import { fbmField } from "../tex/textures";

type Kind = { map: "grain" | "cloth" | "denim" | "hair"; scale: number; relief: number; tint: number; rough: number; mottle: number; rim: number; ground: number };
const KINDS: Record<string, Kind> = {
  grain: { map: "grain", scale: 0.42, relief: 0.2, tint: 0.16, rough: 0.12, mottle: 0.12, rim: 0.1, ground: 0.2 },
  cloth: { map: "cloth", scale: 0.95, relief: 0.4, tint: 0.12, rough: 0, mottle: 0.05, rim: 0.3, ground: 0 },
  denim: { map: "denim", scale: 1.1, relief: 0.3, tint: 0.2, rough: 0, mottle: 0.12, rim: 0.3, ground: 0 },
  hair: { map: "hair", scale: 1.0, relief: 0.34, tint: 0.2, rough: -0.24, mottle: 0.06, rim: 0.5, ground: 0 },
  skin: { map: "grain", scale: 1.6, relief: 0.05, tint: 0.02, rough: 0, mottle: 0.03, rim: 0.3, ground: 0 },
  leaf: { map: "grain", scale: 0.6, relief: 0.2, tint: 0.2, rough: 0, mottle: 0.16, rim: 0.16, ground: 0 },
};

/** RG = slope of the height field, B = value (0.5 = no change). Tileable, 512 px. */
const maps: Partial<Record<Kind["map"], THREE.DataTexture>> = {};
const detailMap = (k: Kind["map"]) => {
  const done = maps[k];
  if (done) return done;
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
  const t = new THREE.DataTexture(d, S, S, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
  return (maps[k] = t);
};

/** adds the detail to one material (once) */
export const addDetail = (m: THREE.MeshStandardMaterial, rim: { value: THREE.Color }) => {
  if (m.userData.detailed) return;
  m.userData.detailed = true;
  const name = KINDS[m.userData.kind as string] ? (m.userData.kind as string) : "grain", k = KINDS[name];
  // characters keep the pattern stuck to the body when they grow or shrink; the world uses real size
  const body = name === "cloth" || name === "denim" || name === "hair" || name === "skin";
  m.onBeforeCompile = (s) => {
    s.uniforms.uDetail = { value: detailMap(k.map) }; s.uniforms.uRim = rim;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vDP; varying vec3 vDN; varying float vDY;")
      .replace("#include <begin_vertex>", `#include <begin_vertex>
        vDN = normal; vDP = position${body ? "" : " * vec3(length(modelMatrix[0].xyz), length(modelMatrix[1].xyz), length(modelMatrix[2].xyz))"};
        vec4 dW = vec4(position, 1.0);
        #ifdef USE_INSTANCING
          dW = instanceMatrix * dW;
        #endif
        vDY = (modelMatrix * dW).y;`);
    const f = (x: number) => x.toFixed(4);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
        varying vec3 vDP; varying vec3 vDN; varying float vDY; uniform sampler2D uDetail; uniform vec3 uRim; uniform mat3 normalMatrix;`)
      .replace("#include <color_fragment>", `#include <color_fragment>
        vec3 dA = abs(vDN); int dAx = dA.x > max(dA.y, dA.z) ? 0 : dA.y > dA.z ? 1 : 2;
        vec2 dUv = (dAx == 0 ? vDP.zy : dAx == 1 ? vDP.xz : vDP.xy) * ${f(k.scale)};
        vec4 dT = texture2D(uDetail, dUv); float dBig = texture2D(uDetail, dUv * 0.093 + 0.37).b - 0.5;
        diffuseColor.rgb *= 1.0 + (dT.b - 0.5) * ${f(k.tint * 2)} + dBig * ${f(k.mottle * 2)};
        ${k.ground ? `diffuseColor.rgb *= mix(${f(1 - k.ground)}, 1.0, abs(vDN.y) > 0.8 ? 1.0 : smoothstep(-0.2, 2.2, vDY));` : ""}`)
      .replace("#include <roughnessmap_fragment>", `#include <roughnessmap_fragment>
        roughnessFactor = clamp(roughnessFactor + ${f(k.rough)} * (dT.b - 0.5) * 2.0 ${k.rough < 0 ? `+ ${f(k.rough)}` : ""}, 0.25, 1.0);`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
        { vec2 dS = (dT.rg - 0.5) * ${f(k.relief * 2)};
          vec3 dL = dAx == 0 ? vec3(0.0, dS.y, dS.x) : dAx == 1 ? vec3(dS.x, 0.0, dS.y) : vec3(dS, 0.0);
          normal = normalize(normal + normalize(normalMatrix * dL + 1e-5) * length(dL)); }`)
      .replace("#include <opaque_fragment>", `{ float dF = pow(1.0 - saturate(dot(normal, normalize(vViewPosition))), 3.0);
          float dUp = smoothstep(-0.35, 0.7, dot(normal, normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz)));
          outgoingLight += uRim * dF * dUp * ${f(k.rim)} * (0.35 + diffuseColor.rgb);
          outgoingLight = any(isnan(outgoingLight)) ? diffuseColor.rgb : min(outgoingLight, vec3(6.0)); } // one wild pixel would blow up the bloom
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => "detail-" + name;
  m.needsUpdate = true;
};
