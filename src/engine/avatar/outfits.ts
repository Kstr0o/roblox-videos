// Clothing is flat print on the boxes: canvas textures for the torso front, torso sides/back, sleeves and legs.
import * as THREE from "three";
import { drawFace, EXPRESSIONS, faceKey, type FaceOpts } from "./faces";

export type TorsoPrint =
  | { kind: "plain"; color: string }
  | { kind: "varsity"; color: string; strip: string; trim?: string } // open jacket over a tee: strip = tee colour
  | { kind: "stripes"; color: string; color2: string; bands?: number }
  | { kind: "plaid"; color: string; color2: string }
  | { kind: "coat"; color: string; trim: string } // buttoned, belted coat with a collar and pockets: trim = buttons, belt, seams
  | { kind: "suit"; color: string; shirt: string; tie: string } // jacket with lapels over a shirt and tie
  | { kind: "hoodie"; color: string; trim?: string } // hood edge, drawstrings and a front pocket: trim = strings
  // monsters and costumes (10/12, second batch)
  | { kind: "vampire"; color: string; shirt: string; collar: string } // dark jacket, white shirt with a jabot, tall red collar
  | { kind: "ribs"; color: string; bone: string } // skeleton: rib cage and spine on a dark body
  | { kind: "bandage"; color: string; color2: string } // mummy: wrapped bands, slightly crooked, darker gaps
  | { kind: "torn"; color: string; skin: string } // zombie: ragged shirt with holes showing skin and a torn hem
  | { kind: "fur"; color: string; color2: string } // werewolf: fur tufts with a lighter chest
  | { kind: "robe"; color: string; trim: string } // witch or wizard: robe with a V neck, rope belt and stars
  | { kind: "robot"; color: string; light: string } // metal plates with rivets and a glowing chest panel
  | { kind: "spacesuit"; color: string; trim: string } // astronaut suit with a chest control box and a flag patch
  | { kind: "uniform"; color: string; trim: string } // academy uniform (14/12): stand collar, trimmed placket, metal buttons, a star crest
  | { kind: "pirate"; color: string; shirt: string; belt: string }; // open vest over a white shirt, wide belt with a buckle

export type Outfit = {
  torso: TorsoPrint;
  sleeves?: { color: string; length?: number; cuff?: string }; // length 0..1 of the arm covered (default 1); cuff = varsity-style striped cuff colour
  legs: { color: string; length?: number; shoes?: string; socks?: [string, string] }; // length < 1 = shorts (rest is skin)
};

const cache = new Map<string, THREE.Texture>();
const tex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  let t = cache.get(key);
  if (!t) {
    const c = document.createElement("canvas");
    c.width = w; c.height = h;
    draw(c.getContext("2d")!);
    t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    cache.set(key, t);
  }
  return t;
};

/** tailoring drawn over any print (23/12): soft folds, side shading, collar and hem ribbing, stitches */
const tailor = (g: CanvasRenderingContext2D, w: number, h: number, part: "front" | "side" | "sleeve" | "leg", len = 1) => {
  const H = h * len, soft = (x: number, y: number, x2: number, y2: number, cx: number, cy: number, wide: number, a: number) => { // one fold: a shadow with a lit lip
    g.lineCap = "round"; g.filter = `blur(${w * wide * 0.7 * g.getTransform().a}px)`;
    g.strokeStyle = `rgba(20,8,24,${a * 1.5})`; g.lineWidth = w * wide; g.beginPath(); g.moveTo(x * w, y * H); g.quadraticCurveTo(cx * w, cy * H, x2 * w, y2 * H); g.stroke();
    g.strokeStyle = `rgba(255,255,255,${a * 0.9})`; g.lineWidth = w * wide * 0.6; g.beginPath(); g.moveTo(x * w, y * H + w * wide * 0.9); g.quadraticCurveTo(cx * w, cy * H + w * wide * 0.9, x2 * w, y2 * H + w * wide * 0.9); g.stroke();
    g.filter = "none";
  };
  g.save(); g.beginPath(); g.rect(0, 0, w, H); g.clip();
  const side = g.createLinearGradient(0, 0, w, 0); side.addColorStop(0, "rgba(20,8,24,0.16)"); side.addColorStop(0.16, "rgba(20,8,24,0)"); side.addColorStop(0.84, "rgba(20,8,24,0)"); side.addColorStop(1, "rgba(20,8,24,0.16)");
  g.fillStyle = side; g.fillRect(0, 0, w, H);
  const down = g.createLinearGradient(0, 0, 0, H); down.addColorStop(0, "rgba(255,255,255,0.07)"); down.addColorStop(0.5, "rgba(255,255,255,0)"); down.addColorStop(1, "rgba(20,8,24,0.15)");
  g.fillStyle = down; g.fillRect(0, 0, w, H);
  if (part === "front") {
    soft(0.0, 0.16, 0.3, 0.34, 0.12, 0.3, 0.022, 0.13); soft(1.0, 0.18, 0.72, 0.38, 0.88, 0.33, 0.022, 0.13);
    soft(0.04, 0.74, 0.42, 0.82, 0.2, 0.84, 0.02, 0.12); soft(0.97, 0.68, 0.6, 0.8, 0.8, 0.8, 0.02, 0.12); soft(0.2, 0.88, 0.66, 0.9, 0.42, 0.94, 0.018, 0.1);
  } else if (part === "side") soft(0.1, 0.3, 0.8, 0.42, 0.4, 0.44, 0.03, 0.1);
  else if (part === "sleeve") { soft(0.0, 0.5, 0.75, 0.56, 0.4, 0.62, 0.05, 0.14); soft(1.0, 0.42, 0.35, 0.47, 0.7, 0.5, 0.04, 0.12); soft(0.05, 0.76, 0.7, 0.8, 0.35, 0.84, 0.04, 0.1); }
  else { soft(0.0, 0.08, 0.6, 0.16, 0.25, 0.17, 0.045, 0.14); soft(0.06, 0.48, 0.92, 0.5, 0.5, 0.56, 0.05, 0.13); soft(1.0, 0.56, 0.3, 0.6, 0.65, 0.62, 0.04, 0.11); soft(0.0, 0.84, 0.85, 0.85, 0.45, 0.9, 0.045, 0.12); }
  g.restore();
};
/** knitted neck band, hem band and seams for plain tops */
const knitBands = (g: CanvasRenderingContext2D, S: number) => {
  const ribs = (x0: number, x1: number, y0: number, y1: number) => { g.fillStyle = "rgba(20,8,24,0.16)"; for (let x = x0; x < x1; x += S * 0.018) g.fillRect(x, y0, S * 0.007, y1 - y0); };
  g.fillStyle = "rgba(20,8,24,0.13)"; g.fillRect(0, S * 0.925, S, S * 0.075); ribs(0, S, S * 0.932, S); g.fillStyle = "rgba(20,8,24,0.3)"; g.fillRect(0, S * 0.92, S, S * 0.007);
  g.lineWidth = S * 0.05; g.strokeStyle = "rgba(20,8,24,0.17)"; g.beginPath(); g.ellipse(S * 0.5, -S * 0.02, S * 0.25, S * 0.12, 0, 0, Math.PI); g.stroke();
  g.lineWidth = S * 0.008; g.strokeStyle = "rgba(20,8,24,0.32)"; g.beginPath(); g.ellipse(S * 0.5, -S * 0.02, S * 0.275, S * 0.145, 0, 0, Math.PI); g.stroke();
};

const hem = (g: CanvasRenderingContext2D, S: number, trim: string, u0 = 0, u1 = 1) => {
  g.fillStyle = trim;
  g.fillRect(u0 * S, 0.935 * S, (u1 - u0) * S, 0.012 * S);
  g.fillRect(u0 * S, 0.968 * S, (u1 - u0) * S, 0.012 * S);
};

const body = (g: CanvasRenderingContext2D, S: number, p: TorsoPrint) => {
  g.fillStyle = p.color; g.fillRect(0, 0, S, S);
  monsterBody(g, S, p);
  if (p.kind === "stripes") {
    const n = p.bands ?? 7; g.fillStyle = p.color2;
    for (let i = 0; i < n; i++) g.fillRect(0, ((i * 2 + 1) / (n * 2)) * S, S, S / (n * 2));
  }
  if (p.kind === "plaid") {
    g.fillStyle = p.color2; g.globalAlpha = 0.55;
    for (let i = 0; i < 4; i++) { g.fillRect(((i * 2 + 1) / 8) * S, 0, S / 8, S); g.fillRect(0, ((i * 2 + 1) / 8) * S, S, S / 8); }
    g.globalAlpha = 1;
  }
};

/** torso front (2x2 studs). Varsity layout measured on the reference hero (report B 1.6). */
export const torsoFront = (p: TorsoPrint) =>
  tex("tf" + JSON.stringify(p), 1024, 1024, (g) => {
    const S = 1024;
    body(g, S, p);
    if (p.kind === "plain" || p.kind === "stripes" || p.kind === "plaid") knitBands(g, S);
    if (p.kind === "varsity") {
      const trim = p.trim ?? "#f2efec";
      g.fillStyle = p.strip; g.fillRect(0.38 * S, 0, 0.205 * S, S);
      g.fillStyle = trim;
      for (const v of [0.09, 0.27, 0.45, 0.62, 0.79, 0.96]) { g.beginPath(); g.arc(0.36 * S, v * S, 0.015 * S, 0, Math.PI * 2); g.fill(); }
      for (const [u, lean] of [[0.17, 1], [0.87, -1]] as const) {
        g.save(); g.translate(u * S, 0.72 * S); g.rotate((lean * 6 * Math.PI) / 180); g.fillRect(-0.01 * S, -0.15 * S, 0.02 * S, 0.3 * S); g.restore();
      }
      hem(g, S, trim, 0, 0.33); hem(g, S, trim, 0.64, 1);
    }
    if (p.kind === "coat") {
      const dark = "rgba(0,0,0,0.28)", light = "rgba(255,255,255,0.16)";
      g.fillStyle = light; g.beginPath(); g.moveTo(0.5 * S, 0.3 * S); g.lineTo(0.2 * S, 0); g.lineTo(0.5 * S, 0); g.closePath(); g.fill();        // collar, two lapels
      g.beginPath(); g.moveTo(0.5 * S, 0.3 * S); g.lineTo(0.8 * S, 0); g.lineTo(0.5 * S, 0); g.closePath(); g.fill();
      g.strokeStyle = dark; g.lineWidth = 0.014 * S; g.beginPath(); g.moveTo(0.2 * S, 0); g.lineTo(0.5 * S, 0.3 * S); g.lineTo(0.8 * S, 0); g.stroke();
      g.beginPath(); g.moveTo(0.5 * S, 0.3 * S); g.lineTo(0.5 * S, S); g.stroke();                                                                   // front seam
      g.fillStyle = p.trim; for (const v of [0.4, 0.52, 0.76, 0.88]) { g.beginPath(); g.arc(0.56 * S, v * S, 0.024 * S, 0, Math.PI * 2); g.fill(); } // buttons
      g.fillStyle = dark; g.fillRect(0, 0.6 * S, S, 0.085 * S);                                                                                       // belt
      g.fillStyle = p.trim; g.fillRect(0.44 * S, 0.59 * S, 0.12 * S, 0.105 * S); g.fillStyle = p.color; g.fillRect(0.465 * S, 0.615 * S, 0.07 * S, 0.055 * S);
      g.strokeStyle = dark; for (const u of [0.1, 0.68]) g.strokeRect(u * S, 0.76 * S, 0.22 * S, 0.16 * S);                                           // pockets
      g.fillStyle = light; for (const u of [0.1, 0.68]) g.fillRect(u * S, 0.76 * S, 0.22 * S, 0.045 * S);
    }
    if (p.kind === "uniform") {
      const P = (u: number) => u * S;
      g.fillStyle = "rgba(255,255,255,0.06)"; g.fillRect(0, 0, S, P(0.5));                                     // soft sheen on the chest
      g.fillStyle = "rgba(0,0,0,0.35)"; g.fillRect(P(0.3), 0, P(0.4), P(0.075));                                 // stand collar
      g.fillStyle = p.trim; g.fillRect(P(0.3), P(0.075), P(0.4), P(0.014)); g.fillRect(P(0.485), 0, P(0.03), P(0.075));
      g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect(P(0.55), P(0.09), P(0.012), P(0.91));                          // placket seam
      g.fillStyle = p.trim; g.fillRect(P(0.435), P(0.09), P(0.012), P(0.91));                                    // placket trim
      for (const v of [0.19, 0.36, 0.53, 0.7, 0.87]) {                                                           // buttons with a rim and a shine
        g.fillStyle = "rgba(0,0,0,0.4)"; g.beginPath(); g.arc(P(0.5), P(v + 0.008), P(0.036), 0, Math.PI * 2); g.fill();
        g.fillStyle = p.trim; g.beginPath(); g.arc(P(0.5), P(v), P(0.034), 0, Math.PI * 2); g.fill();
        g.fillStyle = "rgba(255,255,255,0.55)"; g.beginPath(); g.arc(P(0.49), P(v - 0.01), P(0.012), 0, Math.PI * 2); g.fill();
      }
      const cx = 0.24, cy = 0.3;                                                                                 // crest: a ring with a star
      g.strokeStyle = p.trim; g.lineWidth = P(0.018); g.beginPath(); g.arc(P(cx), P(cy), P(0.085), 0, Math.PI * 2); g.stroke();
      g.fillStyle = p.trim; g.beginPath(); for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + (k * Math.PI) / 5, rr = k % 2 ? 0.026 : 0.06; g.lineTo(P(cx + Math.cos(a) * rr), P(cy + Math.sin(a) * rr)); } g.closePath(); g.fill();
      g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect(P(0.66), P(0.62), P(0.2), P(0.014));                           // pocket line
      g.fillStyle = p.trim; g.fillRect(0, P(0.93), S, P(0.014)); g.fillRect(0, P(0.965), S, P(0.014));           // hem
    }
    libraryFront(g, S, p);
    tailor(g, S, S, "front");
  });

/** library prints (10/12): suit and hoodie fronts */
const libraryFront = (g: CanvasRenderingContext2D, S: number, p: TorsoPrint) => {
  const dark = "rgba(0,0,0,0.3)", light = "rgba(255,255,255,0.18)";
  monsterFront(g, S, p);
  if (p.kind === "suit") {
    g.fillStyle = p.shirt; g.beginPath(); g.moveTo(0.3 * S, 0); g.lineTo(0.7 * S, 0); g.lineTo(0.5 * S, 0.55 * S); g.closePath(); g.fill();
    g.fillStyle = p.tie; g.beginPath(); g.moveTo(0.45 * S, 0.02 * S); g.lineTo(0.55 * S, 0.02 * S); g.lineTo(0.53 * S, 0.08 * S); g.lineTo(0.56 * S, 0.42 * S); g.lineTo(0.5 * S, 0.5 * S); g.lineTo(0.44 * S, 0.42 * S); g.lineTo(0.47 * S, 0.08 * S); g.closePath(); g.fill();
    g.strokeStyle = dark; g.lineWidth = 0.014 * S;
    for (const sx of [-1, 1]) { g.beginPath(); g.moveTo((0.5 + sx * 0.2) * S, 0); g.lineTo((0.5 + sx * 0.03) * S, 0.55 * S); g.stroke(); }
    g.fillStyle = light; for (const sx of [-1, 1]) { g.beginPath(); g.moveTo((0.5 + sx * 0.2) * S, 0); g.lineTo((0.5 + sx * 0.32) * S, 0.14 * S); g.lineTo((0.5 + sx * 0.08) * S, 0.42 * S); g.closePath(); g.fill(); }
    g.fillStyle = dark; for (const v of [0.66, 0.8]) { g.beginPath(); g.arc(0.5 * S, v * S, 0.022 * S, 0, Math.PI * 2); g.fill(); }
    g.fillRect(0.12 * S, 0.7 * S, 0.2 * S, 0.02 * S); g.fillRect(0.68 * S, 0.7 * S, 0.2 * S, 0.02 * S);
  }
  if (p.kind === "hoodie") {
    g.fillStyle = dark; g.fillRect(0, 0, S, 0.07 * S);
    g.beginPath(); g.ellipse(0.5 * S, 0, 0.2 * S, 0.12 * S, 0, 0, Math.PI); g.fill();
    g.strokeStyle = p.trim ?? "#f4f2ee"; g.lineWidth = 0.018 * S; g.lineCap = "round";
    for (const u of [0.42, 0.58]) { g.beginPath(); g.moveTo(u * S, 0.1 * S); g.lineTo(u * S, 0.34 * S); g.stroke(); }
    g.fillStyle = dark; g.beginPath(); g.roundRect(0.22 * S, 0.6 * S, 0.56 * S, 0.26 * S, 0.06 * S); g.fill();
    g.fillStyle = p.color; g.beginPath(); g.roundRect(0.24 * S, 0.62 * S, 0.52 * S, 0.22 * S, 0.05 * S); g.fill();
    g.fillStyle = dark; g.fillRect(0, 0.93 * S, S, 0.07 * S);
  }
};

export const torsoSide = (p: TorsoPrint) =>
  tex("ts" + JSON.stringify(p), 512, 512, (g) => {
    g.scale(2, 2);
    body(g, 256, p);
    if (p.kind === "varsity") hem(g, 256, p.trim ?? "#f2efec");
    if (p.kind === "coat") { g.fillStyle = "rgba(0,0,0,0.28)"; g.fillRect(0, 0.6 * 256, 256, 0.085 * 256); }
    if (p.kind === "uniform") { g.fillStyle = p.trim; g.fillRect(0, 0.93 * 256, 256, 0.014 * 256); g.fillRect(0, 0.965 * 256, 256, 0.014 * 256); }
    if (p.kind === "plain" || p.kind === "stripes" || p.kind === "plaid") { g.fillStyle = "rgba(20,8,24,0.13)"; g.fillRect(0, 0.925 * 256, 256, 0.075 * 256); }
    tailor(g, 256, 256, "side");
  });

/** one arm side face (1x2 studs, v = 0 at the shoulder) */
export const armSide = (o: Outfit, skin: string) => {
  const s = o.sleeves ?? { color: o.torso.color };
  return tex("as" + JSON.stringify(s) + skin, 512, 1024, (g) => {
    g.scale(4, 4);
    const len = s.length ?? 1;
    g.fillStyle = skin; g.fillRect(0, 0, 128, 256);
    g.fillStyle = s.color; g.fillRect(0, 0, 128, 256 * len);
    if (s.cuff) {
      g.fillStyle = s.cuff; g.fillRect(0, 256 * 0.87, 128, 256 * 0.13);
      g.fillStyle = s.color; g.fillRect(0, 256 * 0.905, 128, 4); g.fillRect(0, 256 * 0.95, 128, 4);
    } else if (len > 0.1) { g.fillStyle = "rgba(20,8,24,0.28)"; g.fillRect(0, 256 * len - 9, 128, 1.4); g.fillStyle = "rgba(20,8,24,0.3)"; if (len < 1) g.fillRect(0, 256 * len, 128, 4); }
    if (len > 0.1) tailor(g, 128, 256, "sleeve", len);
  });
};

/** one leg side face (1x2 studs, v = 0 at the hip) */
export const legSide = (o: Outfit, skin: string) =>
  tex("ls" + JSON.stringify(o.legs) + skin, 512, 1024, (g) => {
    g.scale(4, 4);
    const len = o.legs.length ?? 1;
    g.fillStyle = skin; g.fillRect(0, 0, 128, 256);
    g.fillStyle = o.legs.color; g.fillRect(0, 0, 128, 256 * len);
    g.fillStyle = "rgba(20,8,24,0.25)"; g.fillRect(0, 256 * len - 10, 128, 1.4); g.fillRect(0, 9, 128, 1.4); if (len < 1) g.fillRect(0, 256 * len, 128, 5); // hem and waistband stitches
    if (len > 0.1) tailor(g, 128, 256, "leg", len);
    g.fillStyle = o.legs.shoes ?? "#0c0a0e"; g.fillRect(0, 256 * 0.9, 128, 256 * 0.1);
    if (o.legs.socks) { // striped sock with a folded ribbed top
      const [a, b] = o.legs.socks, y0 = 256 * 0.6; g.fillStyle = a; g.fillRect(0, y0, 128, 256 - y0);
      g.fillStyle = b; for (let y = y0 + 20; y < 256; y += 24) g.fillRect(0, y, 128, 11);
      g.fillStyle = a; g.fillRect(0, y0, 128, 13); g.fillStyle = "rgba(20,8,24,0.22)"; g.fillRect(0, y0 + 13, 128, 2); g.fillRect(0, y0 - 3, 128, 3);
      for (let x = 3; x < 128; x += 7) g.fillRect(x, y0, 1.6, 13);
    }
  });

/**
 * Head texture: wraps the full 360 degrees (u = 0.5 is the front), skin colour with the face decal projected onto the
 * front half so that it looks like the flat drawing when seen from the front (x_projected = sin(angle)).
 */
export const headTexture = (skin: string, expression: string, opts?: FaceOpts) =>
  tex("hd" + skin + faceKey(expression, opts), 2048, 1024, (g) => {
    g.scale(2, 2);
    const spec = EXPRESSIONS[expression];
    if (!spec) throw new Error(`unknown expression "${expression}". Known: ${Object.keys(EXPRESSIONS).join(", ")}`);
    g.fillStyle = skin; g.fillRect(0, 0, 1024, 512);
    // depth painted into the skin: darker toward the sides and back, a shadow under the hairline and under the chin
    for (let x = 0; x < 1024; x += 4) { const ang = Math.abs((x / 1024 - 0.5) * Math.PI * 2), k = Math.min(1, Math.max(0, (ang - 0.75) / 1.3)); g.fillStyle = `rgba(70,30,22,${(0.3 * k * k).toFixed(3)})`; g.fillRect(x, 0, 4, 512); }
    const top = g.createLinearGradient(0, 0, 0, 150); top.addColorStop(0, "rgba(60,25,18,0.34)"); top.addColorStop(1, "rgba(60,25,18,0)"); g.fillStyle = top; g.fillRect(0, 0, 1024, 150);
    const chin = g.createLinearGradient(0, 430, 0, 512); chin.addColorStop(0, "rgba(60,25,18,0)"); chin.addColorStop(1, "rgba(60,25,18,0.36)"); g.fillStyle = chin; g.fillRect(0, 430, 1024, 82);
    const F = 1024, face = document.createElement("canvas");
    face.width = face.height = F;
    drawFace(face.getContext("2d")!, F, spec, opts);
    // columns covering angles -80..80 degrees around the front
    for (let x = 0; x < 1024; x += 0.5) {
      const ang = (x / 1024 - 0.5) * Math.PI * 2;
      if (Math.abs(ang) > 1.4) continue;
      const sx = (0.5 + Math.sin(ang) / 2) * F;
      g.drawImage(face, sx, 0, 1, F, x, 0, 0.5, 512);
    }
  });

// ---------- monsters and costumes (10/12, second batch) ----------
/** patterns that go all round the torso (front, sides and back) */
const monsterBody = (g: CanvasRenderingContext2D, S: number, p: TorsoPrint) => {
  const P = (u: number) => u * S;
  if (p.kind === "bandage") {
    for (let i = 0; i < 9; i++) {
      const y = P(i / 9 + 0.02), tilt = ((i % 3) - 1) * 0.05 * S;
      g.fillStyle = i % 2 ? p.color2 : "rgba(0,0,0,0.18)";
      g.beginPath(); g.moveTo(0, y); g.lineTo(S, y + tilt); g.lineTo(S, y + tilt + P(0.022)); g.lineTo(0, y + P(0.022)); g.closePath(); g.fill();
    }
  }
  if (p.kind === "fur") {
    g.strokeStyle = p.color2; g.lineWidth = P(0.016); g.lineCap = "round";
    for (let i = 0; i < 60; i++) {
      const x = P(((i * 37) % 100) / 100), y = P(((i * 61) % 100) / 100);
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + P(0.025), y + P(0.05)); g.stroke();
    }
  }
  if (p.kind === "robot") {
    g.strokeStyle = "rgba(0,0,0,0.35)"; g.lineWidth = P(0.012);
    for (const v of [0.33, 0.66]) { g.beginPath(); g.moveTo(0, P(v)); g.lineTo(S, P(v)); g.stroke(); }
    g.fillStyle = "rgba(255,255,255,0.45)";
    for (const u of [0.07, 0.93]) for (const v of [0.07, 0.4, 0.73, 0.93]) { g.beginPath(); g.arc(P(u), P(v), P(0.018), 0, Math.PI * 2); g.fill(); }
  }
  if (p.kind === "torn") {
    g.fillStyle = p.skin;
    for (const [u, v, r] of [[0.75, 0.3, 0.07], [0.2, 0.62, 0.05], [0.6, 0.8, 0.06]]) {
      g.beginPath(); for (let k = 0; k < 9; k++) { const a = (k / 9) * Math.PI * 2, rr = r * (k % 2 ? 0.6 : 1.1); g.lineTo(P(u + Math.cos(a) * rr), P(v + Math.sin(a) * rr)); } g.closePath(); g.fill();
    }
    g.beginPath(); g.moveTo(0, S); for (let k = 0; k <= 10; k++) g.lineTo(P(k / 10), P(k % 2 ? 0.9 : 0.97)); g.lineTo(S, S); g.closePath(); g.fill(); // ragged hem
    g.fillStyle = "rgba(60,40,20,0.35)"; for (const [u, v] of [[0.35, 0.2], [0.8, 0.6]]) { g.beginPath(); g.ellipse(P(u), P(v), P(0.08), P(0.05), 0.4, 0, Math.PI * 2); g.fill(); } // stains
  }
  if (p.kind === "spacesuit") {
    g.fillStyle = "rgba(0,0,0,0.12)"; for (const v of [0.12, 0.88]) g.fillRect(0, P(v), S, P(0.05));
  }
};

/** front-only details */
const monsterFront = (g: CanvasRenderingContext2D, S: number, p: TorsoPrint) => {
  const P = (u: number) => u * S, dark = "rgba(0,0,0,0.3)";
  if (p.kind === "vampire") {
    g.fillStyle = p.shirt; g.beginPath(); g.moveTo(P(0.32), 0); g.lineTo(P(0.68), 0); g.lineTo(P(0.5), P(0.62)); g.closePath(); g.fill();
    g.fillStyle = "#f4f2ee"; for (let k = 0; k < 4; k++) { g.beginPath(); g.ellipse(P(0.5), P(0.12 + k * 0.09), P(0.07 - k * 0.01), P(0.04), 0, 0, Math.PI * 2); g.fill(); } // jabot
    g.fillStyle = p.collar; for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(P(0.5 + sx * 0.2), 0); g.lineTo(P(0.5 + sx * 0.46), 0); g.lineTo(P(0.5 + sx * 0.3), P(0.22)); g.closePath(); g.fill(); }
    g.fillStyle = "#c81e2e"; g.beginPath(); g.arc(P(0.5), P(0.45), P(0.035), 0, Math.PI * 2); g.fill(); // brooch
  }
  if (p.kind === "ribs") {
    g.strokeStyle = p.bone; g.lineCap = "round"; g.lineWidth = P(0.05);
    g.beginPath(); g.moveTo(P(0.5), P(0.02)); g.lineTo(P(0.5), P(0.95)); g.stroke(); // spine
    g.lineWidth = P(0.04);
    for (let k = 0; k < 5; k++) {
      const y = P(0.14 + k * 0.11), w = 0.34 - k * 0.025;
      for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(P(0.5), y); g.quadraticCurveTo(P(0.5 + sx * w), y - P(0.04), P(0.5 + sx * (w - 0.04)), y + P(0.07)); g.stroke(); }
    }
    g.beginPath(); g.ellipse(P(0.5), P(0.9), P(0.2), P(0.07), 0, Math.PI, 0); g.stroke(); // pelvis
  }
  if (p.kind === "fur") {
    g.fillStyle = p.color2; g.beginPath(); g.ellipse(P(0.5), P(0.5), P(0.26), P(0.4), 0, 0, Math.PI * 2); g.fill();
    g.strokeStyle = p.color; g.lineWidth = P(0.014); for (let k = 0; k < 8; k++) { g.beginPath(); g.moveTo(P(0.36 + (k % 4) * 0.09), P(0.25 + Math.floor(k / 4) * 0.3)); g.lineTo(P(0.38 + (k % 4) * 0.09), P(0.31 + Math.floor(k / 4) * 0.3)); g.stroke(); }
  }
  if (p.kind === "robe") {
    g.fillStyle = dark; g.beginPath(); g.moveTo(P(0.3), 0); g.lineTo(P(0.7), 0); g.lineTo(P(0.5), P(0.35)); g.closePath(); g.fill();
    g.fillStyle = p.trim; g.fillRect(0, P(0.62), S, P(0.05));
    g.beginPath(); g.moveTo(P(0.55), P(0.66)); g.lineTo(P(0.5), P(0.95)); g.lineTo(P(0.58), P(0.95)); g.closePath(); g.fill(); // rope end
    const star = (u: number, v: number, r: number) => { g.beginPath(); for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + (k * Math.PI) / 5, rr = k % 2 ? r * 0.45 : r; g.lineTo(P(u + Math.cos(a) * rr), P(v + Math.sin(a) * rr)); } g.closePath(); g.fill(); };
    for (const [u, v] of [[0.18, 0.3], [0.8, 0.42], [0.25, 0.85], [0.78, 0.82]]) star(u, v, 0.05);
  }
  if (p.kind === "robot") {
    g.fillStyle = "#1a1e24"; g.beginPath(); g.roundRect(P(0.25), P(0.18), P(0.5), P(0.36), P(0.04)); g.fill();
    g.fillStyle = p.light; g.beginPath(); g.arc(P(0.5), P(0.36), P(0.1), 0, Math.PI * 2); g.fill();
    g.fillStyle = "rgba(255,255,255,0.7)"; g.beginPath(); g.arc(P(0.47), P(0.33), P(0.03), 0, Math.PI * 2); g.fill();
    for (const [u, c] of [[0.32, "#e04040"], [0.5, "#f2c230"], [0.68, "#40c060"]] as const) { g.fillStyle = c; g.beginPath(); g.arc(P(u), P(0.7), P(0.04), 0, Math.PI * 2); g.fill(); }
  }
  if (p.kind === "spacesuit") {
    g.fillStyle = p.trim; g.beginPath(); g.roundRect(P(0.3), P(0.3), P(0.4), P(0.3), P(0.04)); g.fill();
    for (const [u, c] of [[0.38, "#e04040"], [0.5, "#40a0ff"], [0.62, "#f2c230"]] as const) { g.fillStyle = c; g.fillRect(P(u - 0.035), P(0.38), P(0.07), P(0.07)); }
    g.fillStyle = "#1a1e24"; g.fillRect(P(0.34), P(0.5), P(0.32), P(0.05));
    g.fillStyle = "#3a6ab8"; g.fillRect(P(0.08), P(0.1), P(0.16), P(0.1)); g.fillStyle = "#f4f2ee"; g.fillRect(P(0.08), P(0.13), P(0.16), P(0.03)); // patch
    g.fillStyle = dark; g.fillRect(0, P(0.0), S, P(0.06)); // neck ring
  }
  if (p.kind === "pirate") {
    g.fillStyle = p.shirt; g.fillRect(P(0.3), 0, P(0.4), S);
    g.strokeStyle = dark; g.lineWidth = P(0.012); g.beginPath(); g.moveTo(P(0.5), 0); g.lineTo(P(0.5), P(0.25)); g.stroke();
    g.fillStyle = p.belt; g.fillRect(0, P(0.66), S, P(0.12));
    g.fillStyle = "#e8c040"; g.fillRect(P(0.43), P(0.64), P(0.14), P(0.16)); g.fillStyle = p.belt; g.fillRect(P(0.46), P(0.67), P(0.08), P(0.1));
  }
};

/** glowing text on a dark plate (wrist bands, 14/12) */
export const labelTexture = (text: string, color: string, w = 256, h = 96) =>
  tex("lb" + text + color + w + h, w, h, (g) => {
    g.fillStyle = "#0c0c12"; g.fillRect(0, 0, w, h);
    g.strokeStyle = color; g.globalAlpha = 0.5; g.lineWidth = h * 0.06; g.strokeRect(h * 0.05, h * 0.05, w - h * 0.1, h - h * 0.1); g.globalAlpha = 1;
    let fs = h * 0.62; g.font = `bold ${fs}px Poppins, "Arial Black", sans-serif`;
    const tw = g.measureText(text).width; if (tw > w * 0.86) { fs *= (w * 0.86) / tw; g.font = `bold ${fs}px Poppins, "Arial Black", sans-serif`; }
    g.textAlign = "center"; g.textBaseline = "middle"; g.shadowColor = color; g.shadowBlur = h * 0.18; g.fillStyle = color; g.fillText(text, w / 2, h * 0.54);
    g.shadowBlur = 0; g.fillStyle = "#ffffff"; g.globalAlpha = 0.75; g.fillText(text, w / 2, h * 0.54); g.globalAlpha = 1;
  });
/** round rank badge: a dark disc with a metal rim and a letter (14/12) */
export const badgeTexture = (text: string, color: string) =>
  tex("bd" + text + color, 128, 128, (g) => {
    g.clearRect(0, 0, 128, 128);
    g.fillStyle = "#101016"; g.beginPath(); g.arc(64, 64, 60, 0, Math.PI * 2); g.fill();
    g.strokeStyle = color; g.lineWidth = 9; g.beginPath(); g.arc(64, 64, 54, 0, Math.PI * 2); g.stroke();
    g.fillStyle = "#ffffff"; g.font = `bold ${text.length > 1 ? 46 : 66}px Poppins, "Arial Black", sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, 64, 68);
  });
