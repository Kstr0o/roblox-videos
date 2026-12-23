// Scene pass that keeps the depth, and a lens blur for what lies far behind the subject (23/12).
import * as THREE from "three";
import { FullScreenQuad, Pass } from "three/examples/jsm/postprocessing/Pass.js";

const VERT = /* glsl */ `varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 1.0, 1.0); }`;
const DEPTH = /* glsl */ `uniform sampler2D tDepth; uniform float uNear, uFar;
  float dist(vec2 p) { float d = texture2D(tDepth, p).x; return uNear * uFar / (uFar - d * (uFar - uNear)); }`;

/** draws the scene (MSAA x4) into its own target with a depth texture and copies the picture on.
 * One pixel that is not a number (a shader raising a negative to a power) becomes a black screen in the bloom for a frame, so a
 * broken pixel takes the colour of its neighbours here. */
export class ScenePass extends Pass {
  readonly target: THREE.WebGLRenderTarget;
  private quad: FullScreenQuad;
  private mat = new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null } }, vertexShader: VERT, fragmentShader: `uniform sampler2D tDiffuse; varying vec2 vUv;
    bool bad(vec4 c) { uvec4 b = floatBitsToUint(c) & uvec4(0x7f800000u); return any(equal(b, uvec4(0x7f800000u))); }
    void main() {
      vec4 c = texture2D(tDiffuse, vUv);
      if (bad(c)) {
        vec4 sum = vec4(0.0); float n = 0.0; vec2 px = 1.0 / vec2(textureSize(tDiffuse, 0));
        for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { vec4 q = texture2D(tDiffuse, vUv + vec2(x, y) * px); if (!bad(q)) { sum += q; n += 1.0; } }
        c = n > 0.0 ? sum / n : vec4(0.0, 0.0, 0.0, 1.0);
      }
      gl_FragColor = c;
    }`, depthTest: false, depthWrite: false });
  constructor(private scene: THREE.Scene, private camera: THREE.Camera, w: number, h: number) {
    super();
    this.target = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(w, h, THREE.UnsignedIntType) });
    this.mat.uniforms.tDiffuse.value = this.target.texture;
    this.quad = new FullScreenQuad(this.mat);
    this.needsSwap = false;
  }
  render(gl: THREE.WebGLRenderer, _write: THREE.WebGLRenderTarget, read: THREE.WebGLRenderTarget) {
    gl.setRenderTarget(this.target); gl.clear(); gl.render(this.scene, this.camera);
    gl.setRenderTarget(read); this.quad.render(gl);
  }
  dispose() { this.target.depthTexture?.dispose(); this.target.dispose(); this.mat.dispose(); this.quad.dispose(); }
}

/** blurs what is well behind `camera.userData.focus` (distance to the subject). Near subjects blur the background more, as a real lens does */
export class FocusPass extends Pass {
  private quad: FullScreenQuad;
  private mat: THREE.ShaderMaterial;
  constructor(depth: THREE.Texture, private camera: THREE.PerspectiveCamera, w: number, h: number) {
    super();
    this.mat = new THREE.ShaderMaterial({
      uniforms: { tDiffuse: { value: null }, tDepth: { value: depth }, uNear: { value: 0.3 }, uFar: { value: 1000 }, uFocus: { value: 10 }, uMax: { value: 0 }, uPx: { value: new THREE.Vector2(1 / w, 1 / h) } },
      vertexShader: VERT, depthTest: false, depthWrite: false,
      fragmentShader: `varying vec2 vUv; uniform sampler2D tDiffuse; uniform vec2 uPx; uniform float uFocus, uMax; ${DEPTH}
        float coc(float z) { return uMax * clamp((z - uFocus * 1.25) / z, 0.0, 1.0); }
        void main() {
          vec4 c = texture2D(tDiffuse, vUv); float z = dist(vUv), r = coc(z);
          if (r < 0.6) { gl_FragColor = c; return; }
          vec3 sum = min(c.rgb, vec3(3.0)); float n = 1.0;
          for (int i = 1; i <= 24; i++) {
            float a = float(i) * 2.39996, q = sqrt(float(i) / 24.0) * r; vec2 p = vUv + vec2(cos(a), sin(a)) * q * uPx;
            float w = smoothstep(q * 0.35, q * 0.75 + 0.01, coc(dist(p)));   // sharp things in front do not bleed into the blur
            sum += min(texture2D(tDiffuse, p).rgb, vec3(3.0)) * w; n += w;
          }
          gl_FragColor = vec4(sum / n, c.a);
        }`,
    });
    this.quad = new FullScreenQuad(this.mat);
    this.mat.userData.h = h;
  }
  render(gl: THREE.WebGLRenderer, write: THREE.WebGLRenderTarget, read: THREE.WebGLRenderTarget) {
    const u = this.mat.uniforms, f = (this.camera.userData.focus as number) ?? 20;
    u.tDiffuse.value = read.texture; u.uNear.value = this.camera.near; u.uFar.value = this.camera.far; u.uFocus.value = f;
    u.uMax.value = (Math.min(9, 78 / f) * (this.mat.userData.h as number)) / 1920;
    gl.setRenderTarget(this.renderToScreen ? null : write); this.quad.render(gl);
  }
  dispose() { this.mat.dispose(); this.quad.dispose(); }
}
