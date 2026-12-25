// Flat hand-drawn face decals. Coordinates are (u, v) in the head's front bounding square (0..1, origin top-left),
// measured on the reference: eye centres (0.33, 0.44) / (0.67, 0.44), eye radius 0.115, mouth centre (0.5, 0.85),
// line width 0.022. A face is a combination of eyes + brows + mouth; expressions are named combinations.
export type Eyes = "open" | "closedWavy" | "arcs" | "hollow" | "halfLid" | "chevron" | "dots" | "lines" | "hearts" | "stars" | "spiral" | "teary" | "sparkly" | "x"
  | "panic" | "fierce" | "shut" | "squeeze" | "zombie" | "sockets" | "almond" | "visor" | "slit" | "red";
export type Brows = "none" | "angry" | "worried" | "oneArch";
export type Mouth = "smallD" | "bigD" | "frown" | "dash" | "smirk" | "grit" | "teethGrid" | "zigzag" | "smileU" | "wideU" | "o" | "scream" | "wavy" | "tongue" | "cry"
  | "yawn" | "yawnHalf" | "drool" | "pressed" | "fangs" | "stitched" | "jaw" | "grille" | "snarl" | "ghostO";
/** bare: no painted blush or nose shadow (skulls, robots, aliens, ghosts) */
export type FaceSpec = { eyes: Eyes; brows?: Brows; mouth: Mouth; look?: [number, number]; cheeks?: boolean; blush?: boolean; sweat?: boolean; bare?: boolean };
/** per-frame changes laid over an expression: a talking mouth, a blink, where the eyes look */
/** iris: anime eyes (14/12) in that colour: tall eyes with a coloured iris, two highlights and a thick lash line; lashes: longer outer lashes; mustache: a drawn moustache in that colour */
export type FaceOpts = { mouth?: Mouth; blink?: boolean; look?: [number, number]; iris?: string; lashes?: boolean; mustache?: string };
const LOCKED_MOUTHS: Mouth[] = ["yawn", "yawnHalf", "drool", "pressed", "scream", "grit", "teethGrid", "zigzag", "stitched", "jaw", "grille", "snarl"]; // too specific to be replaced by a talking mouth
const BLINKABLE: Eyes[] = ["open", "fierce", "halfLid", "hollow", "dots", "sparkly", "zombie", "almond", "slit", "red"];
export const faceKey = (name: string, o?: FaceOpts) => name + (o?.mouth ?? "") + (o?.blink ? "b" : "") + (o?.look ? o.look.join(",") : "") + (o?.iris ? "i" + o.iris + (o.lashes ? "L" : "") : "") + (o?.mustache ? "m" + o.mustache : "");

export const EXPRESSIONS: Record<string, FaceSpec> = {
  neutralTalk: { eyes: "open", mouth: "smallD" }, // E01
  laugh: { eyes: "closedWavy", mouth: "bigD" }, // E02
  bigHappy: { eyes: "open", mouth: "bigD" }, // E03
  angryTalk: { eyes: "open", brows: "angry", mouth: "smallD" }, // E04
  angryFrown: { eyes: "open", brows: "angry", mouth: "frown" }, // E05
  smug: { eyes: "halfLid", brows: "oneArch", mouth: "smirk" }, // E06
  hollowShock: { eyes: "hollow", mouth: "grit" }, // E07
  deadpan: { eyes: "lines", mouth: "wavy" }, // E08
  blank: { eyes: "open", mouth: "dash" }, // E09
  worried: { eyes: "open", brows: "worried", mouth: "frown", look: [0.03, 0] }, // E10
  disgust: { eyes: "chevron", mouth: "o", cheeks: true }, // E11
  scream: { eyes: "panic", mouth: "scream" }, // E12: fear, huge whites and a tiny pupil (25/12)
  roar: { eyes: "fierce", brows: "angry", mouth: "scream" }, // the same mouth to attack or push with everything (25/12)
  whoop: { eyes: "sparkly", mouth: "scream" }, // ... and to cheer (25/12)
  nervous: { eyes: "open", brows: "worried", mouth: "zigzag" }, // E13
  grittedAngry: { eyes: "fierce", brows: "angry", mouth: "teethGrid" }, // E14
  happyArcs: { eyes: "arcs", mouth: "smileU" }, // E15
  dotSmile: { eyes: "dots", mouth: "wideU" }, // E16
  eyesClosedTalk: { eyes: "lines", mouth: "smallD" },
  mouthSmall: { eyes: "open", mouth: "o" },
  // library (10/12)
  inLove: { eyes: "hearts", mouth: "smileU", blush: true },
  starStruck: { eyes: "stars", mouth: "bigD" },
  crying: { eyes: "teary", brows: "worried", mouth: "cry" },
  dizzy: { eyes: "spiral", mouth: "wavy" },
  puppyEyes: { eyes: "sparkly", brows: "worried", mouth: "o" },
  awkward: { eyes: "open", brows: "worried", mouth: "smileU", sweat: true },
  blushing: { eyes: "arcs", mouth: "zigzag", blush: true },
  knockedOut: { eyes: "x", mouth: "o" },
  tongueOut: { eyes: "arcs", mouth: "tongue" },
  evilGrin: { eyes: "halfLid", brows: "angry", mouth: "wideU" },
  // sleep (24/12): a yawn in two sizes, the fight against it, and what comes after
  yawnStart: { eyes: "halfLid", brows: "worried", mouth: "yawnHalf" },
  yawnBig: { eyes: "squeeze", brows: "worried", mouth: "yawn" },
  yawnEnd: { eyes: "halfLid", brows: "worried", mouth: "o" },
  fightYawn: { eyes: "squeeze", brows: "worried", mouth: "pressed", sweat: true },
  drowsy: { eyes: "halfLid", brows: "worried", mouth: "dash" },
  asleep: { eyes: "shut", mouth: "o" },
  asleepSmile: { eyes: "shut", mouth: "smileU", blush: true },
  drooling: { eyes: "shut", mouth: "drool" },
  // monsters (10/12, second batch)
  zombieGroan: { eyes: "zombie", mouth: "stitched", bare: true },
  zombieGrowl: { eyes: "zombie", brows: "angry", mouth: "snarl", bare: true },
  vampireGrin: { eyes: "red", brows: "angry", mouth: "fangs", bare: true },
  vampireHiss: { eyes: "red", brows: "angry", mouth: "snarl", bare: true },
  skullGrin: { eyes: "sockets", mouth: "jaw", bare: true },
  alienStare: { eyes: "almond", mouth: "dash", bare: true },
  alienTalk: { eyes: "almond", mouth: "smallD", bare: true },
  robotIdle: { eyes: "visor", mouth: "grille", bare: true },
  robotAlarm: { eyes: "visor", brows: "angry", mouth: "grille", bare: true },
  wolfSnarl: { eyes: "slit", brows: "angry", mouth: "snarl" },
  wolfHowl: { eyes: "slit", brows: "worried", mouth: "ghostO" },
  ghostBoo: { eyes: "hollow", mouth: "ghostO", bare: true },
  ghostSad: { eyes: "hollow", brows: "worried", mouth: "frown", bare: true },
  mummyMoan: { eyes: "dots", brows: "worried", mouth: "wavy", bare: true },
  witchCackle: { eyes: "halfLid", brows: "angry", mouth: "bigD" },
};

const INK = "#0b0b0b";
/** anime eye (14/12): tall white, big coloured iris with a darker top, pupil, two highlights, thick upper lash */
const animeEye = (g: CanvasRenderingContext2D, S: number, cx: number, cy: number, side: number, kind: Eyes, iris: string, look: [number, number], lashes: boolean) => {
  const panic = kind === "panic", P = (u: number) => u * S, rx = panic ? 0.15 : 0.118, ry = kind === "sparkly" ? 0.165 : panic ? 0.16 : 0.15, half = kind === "halfLid", shock = kind === "hollow";
  g.save();
  g.beginPath(); g.ellipse(P(cx), P(cy), P(rx), P(ry), 0, 0, Math.PI * 2);
  if (half) { g.clip(); g.beginPath(); g.rect(P(cx - 0.2), P(cy - 0.035), P(0.4), P(0.3)); }
  // fierce (25/12): the lid cuts the eye on a slant, low by the nose
  const inner: [number, number] = [cx - side * (rx + 0.015), cy - 0.02], outer: [number, number] = [cx + side * (rx + 0.03), cy - 0.125], fierce = kind === "fierce";
  if (fierce) { g.clip(); g.beginPath(); g.moveTo(P(inner[0]), P(inner[1])); g.lineTo(P(outer[0]), P(outer[1])); g.lineTo(P(outer[0]), P(cy + 0.3)); g.lineTo(P(inner[0]), P(cy + 0.3)); g.closePath(); }
  g.clip();
  g.fillStyle = "#ffffff"; g.fillRect(P(cx - 0.2), P(cy - 0.2), P(0.4), P(0.4));
  const ir = panic ? 0.036 : fierce ? 0.072 : shock ? 0.055 : kind === "sparkly" ? 0.105 : 0.092, ix = cx + look[0] * 0.8, iy = cy + 0.02 + look[1] * 0.8;
  const grd = g.createLinearGradient(0, P(iy - ir * 1.3), 0, P(iy + ir * 1.3));
  grd.addColorStop(0, "#1a1420"); grd.addColorStop(0.45, iris); grd.addColorStop(1, "#ffffff");
  g.fillStyle = iris; g.beginPath(); g.ellipse(P(ix), P(iy), P(ir), P(ir * 1.28), 0, 0, Math.PI * 2); g.fill();
  g.globalAlpha = 0.55; g.fillStyle = grd; g.beginPath(); g.ellipse(P(ix), P(iy), P(ir), P(ir * 1.28), 0, 0, Math.PI * 2); g.fill(); g.globalAlpha = 1;
  g.strokeStyle = "#1a1420"; g.lineWidth = 0.014 * S; g.beginPath(); g.ellipse(P(ix), P(iy), P(ir), P(ir * 1.28), 0, 0, Math.PI * 2); g.stroke();
  g.fillStyle = "#120e18"; g.beginPath(); g.ellipse(P(ix), P(iy), P(ir * 0.42), P(ir * 0.6), 0, 0, Math.PI * 2); g.fill();
  g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(P(ix - ir * 0.42), P(iy - ir * 0.62), P(ir * 0.36), P(ir * 0.42), 0, 0, Math.PI * 2); g.fill();
  g.beginPath(); g.arc(P(ix + ir * 0.45), P(iy + ir * 0.62), P(ir * (kind === "sparkly" ? 0.3 : 0.17)), 0, Math.PI * 2); g.fill();
  const sh = g.createLinearGradient(0, P(cy - ry), 0, P(cy - ry * 0.35)); sh.addColorStop(0, "rgba(40,30,60,0.35)"); sh.addColorStop(1, "rgba(40,30,60,0)");
  if (!panic) { g.fillStyle = sh; g.fillRect(P(cx - 0.2), P(cy - ry), P(0.4), P(ry)); }   // lid shadow on the white
  g.restore();
  if (panic) { g.strokeStyle = INK; g.lineWidth = 0.026 * S; g.beginPath(); g.ellipse(P(cx), P(cy), P(rx), P(ry), 0, 0, Math.PI * 2); g.stroke(); return; } // no lid: the eye is round and open all the way
  g.strokeStyle = INK; g.lineCap = "round"; g.lineWidth = 0.034 * S;
  const top = half ? cy - 0.035 : cy - ry;
  g.beginPath();
  if (fierce) { g.lineWidth = 0.042 * S; g.moveTo(P(inner[0]), P(inner[1])); g.lineTo(P(outer[0]), P(outer[1])); }
  else if (half) { g.moveTo(P(cx - rx - 0.012), P(top)); g.lineTo(P(cx + rx + 0.012), P(top)); }
  else { g.moveTo(P(cx - rx - 0.012), P(cy - ry * 0.42)); g.quadraticCurveTo(P(cx), P(top - ry * 0.42), P(cx + rx + 0.012), P(cy - ry * 0.42)); }
  g.stroke();
  if (lashes) { g.lineWidth = 0.022 * S; g.beginPath(); g.moveTo(P(cx + side * (rx + 0.005)), P(cy - ry * 0.4)); g.lineTo(P(cx + side * (rx + 0.05)), P(cy - ry * 0.72)); g.stroke(); }
  g.lineWidth = 0.014 * S; g.beginPath(); g.ellipse(P(cx), P(cy), P(rx), P(ry), 0, Math.PI * 0.2, Math.PI * 0.8); g.stroke();
};
const ANIME_EYES: Eyes[] = ["open", "halfLid", "hollow", "sparkly", "panic", "fierce"];


/** draw a face on a square canvas of side S (transparent background) */
export const drawFace = (g: CanvasRenderingContext2D, S: number, base: FaceSpec, opts: FaceOpts = {}) => {
  const spec: FaceSpec = { ...base };
  if (opts.mouth && !LOCKED_MOUTHS.includes(spec.mouth)) spec.mouth = opts.mouth;
  if (opts.blink && BLINKABLE.includes(spec.eyes)) spec.eyes = "lines";
  if (opts.look) spec.look = opts.look;
  const P = (u: number) => u * S;
  // soft depth under the drawing: blush on the cheeks and a small nose shadow (round 3: faces read flat without them)
  if (!spec.bare) for (const cx of [0.2, 0.8]) { const bl = g.createRadialGradient(P(cx), P(0.68), 0, P(cx), P(0.68), P(0.12)); bl.addColorStop(0, "rgba(232,96,96,0.30)"); bl.addColorStop(1, "rgba(232,96,96,0)"); g.fillStyle = bl; g.fillRect(P(cx - 0.13), P(0.55), P(0.26), P(0.26)); }
  if (!spec.bare) { g.strokeStyle = "rgba(90,45,30,0.45)"; g.lineWidth = 0.02 * S; g.lineCap = "round"; g.beginPath(); g.moveTo(P(0.47), P(0.645)); g.quadraticCurveTo(P(0.5), P(0.67), P(0.53), P(0.645)); g.stroke(); }
  const lw = 0.03 * S; // bolder than the 0.022 first measured: thin lines vanished in medium and wide shots
  g.lineCap = "round"; g.lineJoin = "round"; g.lineWidth = lw; g.strokeStyle = INK; g.fillStyle = INK;
  const ex = [0.33, 0.67], ey = 0.44, er = 0.128;
  const [lx, ly] = spec.look ?? [0, 0];
  const line = (pts: [number, number][]) => { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(P(x), P(y)) : g.moveTo(P(x), P(y)))); g.stroke(); };

  ex.forEach((cx, i) => {
    const side = i === 0 ? -1 : 1; // -1 = viewer's left eye
    if (opts.iris && ANIME_EYES.includes(spec.eyes)) { animeEye(g, S, cx, ey + 0.025, side, spec.eyes, opts.iris, [lx, ly], !!opts.lashes); g.lineWidth = lw; g.strokeStyle = INK; g.fillStyle = INK; }
    else switch (spec.eyes) {
      case "open": case "fierce":
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx), P(ey), P(er), 0, Math.PI * 2); g.fill(); g.stroke();
        g.fillStyle = INK; g.beginPath(); g.arc(P(cx + lx), P(ey + ly), P(0.046), 0, Math.PI * 2); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx + lx - 0.016), P(ey + ly - 0.018), P(0.015), 0, Math.PI * 2); g.fill(); g.fillStyle = INK; // highlight
        break;
      case "panic":
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx), P(ey), P(0.155), 0, Math.PI * 2); g.fill(); g.stroke();
        g.fillStyle = INK; g.beginPath(); g.arc(P(cx + lx), P(ey + ly), P(0.026), 0, Math.PI * 2); g.fill();
        break;
      case "hollow":
        g.fillStyle = INK; g.beginPath(); g.arc(P(cx), P(ey), P(0.16), 0, Math.PI * 2); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx + 0.02), P(ey - 0.02), P(0.025), 0, Math.PI * 2); g.fill(); g.fillStyle = INK;
        break;
      case "halfLid":
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx), P(ey), P(er), -0.05 * Math.PI, 1.05 * Math.PI); g.closePath(); g.fill(); g.stroke();
        g.fillStyle = INK; g.beginPath(); g.arc(P(cx + lx), P(ey + 0.04), P(0.042), 0, Math.PI * 2); g.fill();
        break;
      case "closedWavy":
        g.beginPath(); g.moveTo(P(cx - 0.1), P(ey)); g.quadraticCurveTo(P(cx - 0.04), P(ey - 0.05), P(cx), P(ey - 0.015));
        g.quadraticCurveTo(P(cx + 0.05), P(ey + 0.02), P(cx + 0.1), P(ey + 0.02 * -side)); g.stroke();
        break;
      case "lines":
        g.beginPath(); g.moveTo(P(cx - 0.08), P(ey)); g.quadraticCurveTo(P(cx), P(ey + 0.012), P(cx + 0.08), P(ey - 0.004)); g.stroke();
        break;
      case "shut": // asleep: heavy lids resting, lashes down
        g.lineWidth = lw * 1.15; g.beginPath(); g.moveTo(P(cx - 0.115), P(ey - 0.005)); g.quadraticCurveTo(P(cx), P(ey + 0.095), P(cx + 0.115), P(ey - 0.005)); g.stroke(); g.lineWidth = lw * 0.6;
        for (const k of [-0.7, 0, 0.7]) line([[cx + k * 0.1, ey + 0.045 * (1 - k * k) + 0.012], [cx + k * 0.135, ey + 0.05 * (1 - k * k) + 0.055]]); g.lineWidth = lw; break;
      case "squeeze": // shut with force in the middle of a yawn, with a tear in the corner
        g.lineWidth = lw * 1.15; g.beginPath(); g.moveTo(P(cx - 0.12), P(ey + 0.05)); g.quadraticCurveTo(P(cx), P(ey - 0.035), P(cx + 0.12), P(ey + 0.05)); g.stroke(); g.lineWidth = lw * 0.55; line([[cx - side * 0.07, ey + 0.075], [cx + side * 0.06, ey + 0.075]]); line([[cx + side * 0.13, ey - 0.0], [cx + side * 0.17, ey - 0.03]]); line([[cx + side * 0.135, ey + 0.05], [cx + side * 0.18, ey + 0.045]]); g.lineWidth = lw;
        g.fillStyle = "#8ccaf4"; g.beginPath(); g.moveTo(P(cx + side * 0.125), P(ey + 0.07)); g.quadraticCurveTo(P(cx + side * 0.175), P(ey + 0.16), P(cx + side * 0.125), P(ey + 0.17)); g.quadraticCurveTo(P(cx + side * 0.075), P(ey + 0.16), P(cx + side * 0.125), P(ey + 0.07)); g.fill(); g.strokeStyle = "#3a7ab8"; g.lineWidth = 0.01 * S; g.stroke(); g.strokeStyle = INK; g.lineWidth = lw; g.fillStyle = INK; break;
      case "arcs":
        g.beginPath(); g.moveTo(P(cx - 0.1), P(ey + 0.03)); g.quadraticCurveTo(P(cx), P(ey - 0.1), P(cx + 0.1), P(ey + 0.03)); g.stroke();
        break;
      case "chevron": // viewer's left eye is "<", right eye is ">"  (points outward)
        g.strokeStyle = "#3a1f14";
        line([[cx - side * 0.08, ey - 0.07], [cx + side * 0.09, ey], [cx - side * 0.08, ey + 0.07]]);
        g.strokeStyle = INK;
        break;
      case "dots":
        g.beginPath(); g.ellipse(P(cx), P(ey), P(0.034), P(0.052), 0, 0, Math.PI * 2); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx - 0.01), P(ey - 0.02), P(0.011), 0, Math.PI * 2); g.fill(); g.fillStyle = INK;
        break;
      case "hearts": {
        const r = 0.11; g.fillStyle = "#e0303a"; g.beginPath(); g.moveTo(P(cx), P(ey + r));
        g.bezierCurveTo(P(cx - r * 1.6), P(ey - r * 0.1), P(cx - r * 0.7), P(ey - r * 1.2), P(cx), P(ey - r * 0.45));
        g.bezierCurveTo(P(cx + r * 0.7), P(ey - r * 1.2), P(cx + r * 1.6), P(ey - r * 0.1), P(cx), P(ey + r)); g.closePath(); g.fill(); g.stroke();
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx - 0.045), P(ey - 0.04), P(0.018), 0, Math.PI * 2); g.fill(); g.fillStyle = INK;
        break;
      }
      case "stars": {
        g.fillStyle = "#f2c230"; g.beginPath();
        for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + (k * Math.PI) / 5, rr = k % 2 ? 0.055 : 0.13; g.lineTo(P(cx + Math.cos(a) * rr), P(ey + Math.sin(a) * rr)); }
        g.closePath(); g.fill(); g.stroke(); g.fillStyle = INK;
        break;
      }
      case "spiral":
        g.beginPath();
        for (let t = 0; t < Math.PI * 5; t += 0.2) { const rr = 0.012 + t * 0.0068; g.lineTo(P(cx + side * Math.cos(t) * rr), P(ey + Math.sin(t) * rr)); }
        g.stroke();
        break;
      case "teary":
        g.fillStyle = "#6ab8f0"; g.beginPath(); g.roundRect(P(cx - 0.035), P(ey + 0.06), P(0.07), P(0.36), P(0.03)); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx), P(ey), P(er), 0, Math.PI * 2); g.fill(); g.stroke();
        g.fillStyle = INK; g.beginPath(); g.arc(P(cx), P(ey - 0.02), P(0.05), 0, Math.PI * 2); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx - 0.018), P(ey - 0.04), P(0.017), 0, Math.PI * 2); g.fill();
        g.fillStyle = "rgba(106,184,240,0.85)"; g.beginPath(); g.ellipse(P(cx), P(ey + 0.075), P(0.1), P(0.03), 0, 0, Math.PI * 2); g.fill(); g.fillStyle = INK;
        break;
      case "sparkly":
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx), P(ey), P(0.145), 0, Math.PI * 2); g.fill(); g.stroke();
        g.fillStyle = INK; g.beginPath(); g.arc(P(cx + lx), P(ey + ly + 0.01), P(0.09), 0, Math.PI * 2); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx + lx - 0.035), P(ey + ly - 0.03), P(0.034), 0, Math.PI * 2); g.fill();
        g.beginPath(); g.arc(P(cx + lx + 0.035), P(ey + ly + 0.045), P(0.016), 0, Math.PI * 2); g.fill(); g.fillStyle = INK;
        break;
      case "x":
        line([[cx - 0.07, ey - 0.07], [cx + 0.07, ey + 0.07]]); line([[cx - 0.07, ey + 0.07], [cx + 0.07, ey - 0.07]]);
        break;
      // monsters (10/12, second batch)
      case "zombie": { // one big eye and one small, tiny pupils, dark rings
        const r = er * (side < 0 ? 1.15 : 0.78);
        g.strokeStyle = "rgba(70,30,80,0.45)"; g.lineWidth = lw * 2.2; g.beginPath(); g.arc(P(cx), P(ey + 0.01), P(r + 0.03), 0.2, Math.PI - 0.2); g.stroke();
        g.strokeStyle = INK; g.lineWidth = lw;
        g.fillStyle = "#f2f0d8"; g.beginPath(); g.arc(P(cx), P(ey), P(r), 0, Math.PI * 2); g.fill(); g.stroke();
        g.fillStyle = INK; g.beginPath(); g.arc(P(cx + side * 0.03 + lx), P(ey + 0.025 + ly), P(0.026), 0, Math.PI * 2); g.fill();
        break;
      }
      case "sockets": // skull: uneven black hollows
        g.beginPath(); g.ellipse(P(cx), P(ey + 0.01), P(0.15), P(0.13), side * 0.25, 0, Math.PI * 2); g.fill();
        if (side > 0) { g.beginPath(); g.moveTo(P(0.5), P(0.6)); g.lineTo(P(0.46), P(0.68)); g.lineTo(P(0.54), P(0.68)); g.closePath(); g.fill(); } // nose hole
        break;
      case "almond": // alien: big black slanted eyes with a shine
        g.beginPath(); g.ellipse(P(cx + side * 0.02), P(ey), P(0.15), P(0.085), -side * 0.45, 0, Math.PI * 2); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.ellipse(P(cx - 0.03), P(ey - 0.03), P(0.03), P(0.018), -side * 0.45, 0, Math.PI * 2); g.fill(); g.fillStyle = INK;
        break;
      case "visor": // robot: glowing bars
        g.fillStyle = "#1a1e24"; g.beginPath(); g.roundRect(P(cx - 0.13), P(ey - 0.06), P(0.26), P(0.12), P(0.03)); g.fill();
        g.fillStyle = "#5ae8ff"; g.beginPath(); g.roundRect(P(cx - 0.1), P(ey - 0.035), P(0.2), P(0.07), P(0.02)); g.fill(); g.fillStyle = INK;
        break;
      case "slit": // wolf or beast: yellow eyes with a slit pupil
        g.fillStyle = "#f2c230"; g.beginPath(); g.ellipse(P(cx), P(ey), P(0.12), P(0.085), -side * 0.25, 0, Math.PI * 2); g.fill(); g.stroke();
        g.fillStyle = INK; g.beginPath(); g.ellipse(P(cx + lx), P(ey + ly), P(0.022), P(0.075), 0, 0, Math.PI * 2); g.fill();
        break;
      case "red": // vampire: red irises
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx), P(ey), P(er), 0, Math.PI * 2); g.fill(); g.stroke();
        g.fillStyle = "#c81e2e"; g.beginPath(); g.arc(P(cx + lx), P(ey + ly), P(0.06), 0, Math.PI * 2); g.fill();
        g.fillStyle = INK; g.beginPath(); g.arc(P(cx + lx), P(ey + ly), P(0.025), 0, Math.PI * 2); g.fill();
        break;
    }
    g.lineWidth = lw * 1.35;
    switch (spec.brows) {
      case "angry": line([[cx + side * 0.12, ey - er - 0.07], [cx - side * 0.09, ey - er + 0.035]]); break;
      case "worried": line([[cx + side * 0.11, ey - er - 0.005], [cx - side * 0.07, ey - er - 0.07]]); break;
      case "oneArch":
        if (i === 1) { g.beginPath(); g.moveTo(P(cx - 0.09), P(ey - er - 0.05)); g.quadraticCurveTo(P(cx), P(ey - er - 0.13), P(cx + 0.09), P(ey - er - 0.06)); g.stroke(); }
        break;
    }
    g.lineWidth = lw;
  });

  if (opts.mustache) { g.fillStyle = opts.mustache; for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(P(0.5), P(0.7)); g.quadraticCurveTo(P(0.5 + sx * 0.14), P(0.66), P(0.5 + sx * 0.24), P(0.79)); g.quadraticCurveTo(P(0.5 + sx * 0.12), P(0.76), P(0.5), P(0.77)); g.closePath(); g.fill(); } g.fillStyle = INK; }
  const mx = 0.5, my = opts.iris ? 0.87 : 0.85;
  const openD = (w: number, h: number) => {
    g.fillStyle = INK; g.beginPath(); g.moveTo(P(mx - w / 2), P(my - h / 2));
    g.lineTo(P(mx + w / 2), P(my - h / 2));
    g.quadraticCurveTo(P(mx + w / 2), P(my + h * 0.75), P(mx), P(my + h * 0.62));
    g.quadraticCurveTo(P(mx - w / 2), P(my + h * 0.75), P(mx - w / 2), P(my - h / 2)); g.closePath(); g.fill(); g.stroke();
    g.save(); g.clip();
    g.fillStyle = "#fff"; g.fillRect(P(mx - w / 2), P(my - h / 2), P(w), P(h * 0.33));
    g.fillStyle = "#e88aa0"; g.beginPath(); g.ellipse(P(mx), P(my + h * 0.62), P(w * 0.3), P(h * 0.3), 0, 0, Math.PI * 2); g.fill();
    g.restore(); g.fillStyle = INK;
  };
  switch (spec.mouth) {
    case "smallD": opts.iris ? openD(0.15, 0.1) : openD(0.24, 0.14); break;
    case "bigD": opts.iris ? openD(0.26, 0.17) : openD(0.38, 0.22); break;
    case "frown": g.beginPath(); g.moveTo(P(mx - 0.08), P(my + 0.03)); g.quadraticCurveTo(P(mx), P(my - 0.05), P(mx + 0.08), P(my + 0.03)); g.stroke(); break;
    case "dash": line([[mx - 0.05, my], [mx + 0.05, my]]); break;
    case "wavy": g.beginPath(); g.moveTo(P(mx), P(my)); g.quadraticCurveTo(P(mx + 0.03), P(my - 0.02), P(mx + 0.05), P(my)); g.quadraticCurveTo(P(mx + 0.08), P(my + 0.02), P(mx + 0.1), P(my)); g.stroke(); break;
    case "smirk": g.beginPath(); g.moveTo(P(mx - 0.07), P(my + 0.01)); g.quadraticCurveTo(P(mx + 0.02), P(my + 0.04), P(mx + 0.09), P(my - 0.035)); g.stroke(); break;
    case "grit":
      g.fillStyle = "#fff"; g.beginPath(); g.roundRect(P(mx - 0.07), P(my - 0.035), P(0.14), P(0.07), P(0.02)); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(P(mx - 0.06), P(my)); g.quadraticCurveTo(P(mx - 0.02), P(my - 0.015), P(mx + 0.02), P(my + 0.005)); g.quadraticCurveTo(P(mx + 0.045), P(my + 0.012), P(mx + 0.06), P(my)); g.stroke();
      g.fillStyle = INK; break;
    case "teethGrid":
      g.fillStyle = "#fff"; g.beginPath(); g.roundRect(P(mx - 0.1), P(my - 0.05), P(0.2), P(0.1), P(0.025)); g.fill(); g.stroke();
      line([[mx - 0.1, my], [mx + 0.1, my]]);
      for (let k = -1.5; k <= 1.5; k++) line([[mx + k * 0.04, my - 0.05], [mx + k * 0.04, my + 0.05]]);
      g.fillStyle = INK; break;
    case "zigzag": line([[mx - 0.06, my], [mx - 0.03, my - 0.025], [mx, my + 0.015], [mx + 0.03, my - 0.025], [mx + 0.06, my]]); break;
    case "smileU": g.beginPath(); g.moveTo(P(mx - 0.07), P(my - 0.02)); g.quadraticCurveTo(P(mx), P(my + 0.06), P(mx + 0.07), P(my - 0.02)); g.stroke(); break;
    case "wideU": g.beginPath(); g.moveTo(P(mx - 0.12), P(my - 0.03)); g.quadraticCurveTo(P(mx), P(my + 0.09), P(mx + 0.12), P(my - 0.03)); g.stroke(); break;
    case "o": g.beginPath(); g.ellipse(P(mx), P(my), P(0.045), P(0.055), 0, 0, Math.PI * 2); g.fill(); g.fillStyle = "#e88aa0"; g.beginPath(); g.ellipse(P(mx), P(my + 0.02), P(0.025), P(0.022), 0, 0, Math.PI * 2); g.fill(); g.fillStyle = INK; break;
    case "scream": {
      const w = 0.5, h = 0.42, y0 = my - 0.22;
      g.fillStyle = INK; g.beginPath(); g.moveTo(P(mx - w * 0.36), P(y0)); g.lineTo(P(mx + w * 0.36), P(y0));
      g.quadraticCurveTo(P(mx + w * 0.56), P(y0 + h * 0.5), P(mx + w / 2), P(y0 + h)); g.lineTo(P(mx - w / 2), P(y0 + h));
      g.quadraticCurveTo(P(mx - w * 0.56), P(y0 + h * 0.5), P(mx - w * 0.36), P(y0)); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = "#e88aa0"; g.beginPath(); g.ellipse(P(mx), P(y0 + h * 0.86), P(w * 0.24), P(h * 0.16), 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#fff";
      for (let k = -2; k <= 2; k++) {
        g.fillRect(P(mx + k * 0.062 - 0.026), P(y0 + 0.012), P(0.052), P(0.06));
        g.fillRect(P(mx + k * 0.078 - 0.03), P(y0 + h - 0.062), P(0.06), P(0.05));
      }
      g.fillStyle = INK; break;
    }
    case "yawn": case "yawnHalf": { // the mouth of a yawn: tall and round, teeth on top, tongue at the bottom, a dark throat
      const big = spec.mouth === "yawn", w = big ? 0.185 : 0.1, h = big ? 0.2 : 0.1, y = big ? 0.775 : 0.83; g.fillStyle = "#3a0c14"; g.beginPath(); g.moveTo(P(mx - w * 0.72), P(y - h * 0.82)); g.quadraticCurveTo(P(mx), P(y - h * 1.24), P(mx + w * 0.72), P(y - h * 0.82)); g.bezierCurveTo(P(mx + w * 1.25), P(y - h * 0.2), P(mx + w * 1.05), P(y + h), P(mx), P(y + h)); g.bezierCurveTo(P(mx - w * 1.05), P(y + h), P(mx - w * 1.25), P(y - h * 0.2), P(mx - w * 0.72), P(y - h * 0.82)); g.closePath(); g.fill(); g.lineWidth = lw * 1.1; g.stroke();
      g.save(); g.clip(); g.fillStyle = "#14040a"; g.beginPath(); g.ellipse(P(mx), P(y + h * 0.05), P(w * 0.62), P(h * 0.6), 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.ellipse(P(mx), P(y - h * 1.12), P(w * 0.86), P(h * 0.42), 0, 0, 7); g.fill(); g.fillStyle = "#e8788e"; g.beginPath(); g.ellipse(P(mx), P(y + h * 0.98), P(w * 0.78), P(h * 0.56), 0, 0, 7); g.fill(); if (big) { g.strokeStyle = "rgba(150,40,64,0.8)"; g.lineWidth = lw * 0.5; line([[mx, y + h * 0.6], [mx, y + h]]); g.fillStyle = "#c84a62"; g.beginPath(); g.ellipse(P(mx), P(y - h * 0.42), P(0.016), P(0.034), 0, 0, 7); g.fill(); } g.restore(); g.strokeStyle = INK; g.lineWidth = lw; g.fillStyle = INK; break;
    }
    case "drool":
      g.fillStyle = "#8ccaf4"; g.beginPath(); g.moveTo(P(mx + 0.045), P(my + 0.01)); g.quadraticCurveTo(P(mx + 0.1), P(my + 0.1), P(mx + 0.062), P(my + 0.125)); g.quadraticCurveTo(P(mx + 0.02), P(my + 0.11), P(mx + 0.045), P(my + 0.01)); g.fill(); g.strokeStyle = "#3a7ab8"; g.lineWidth = 0.01 * S; g.stroke(); g.strokeStyle = INK; g.lineWidth = lw; g.fillStyle = "#3a0c14"; g.beginPath(); g.ellipse(P(mx), P(my - 0.005), P(0.07), P(0.045), 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = INK; break;
    case "pressed": // lips squeezed shut in a wobble, cheeks full of air
      g.beginPath(); g.moveTo(P(mx - 0.11), P(my + 0.02)); for (let k = 0; k < 5; k++) g.quadraticCurveTo(P(mx - 0.11 + (k + 0.5) * 0.044), P(my + (k % 2 ? 0.05 : -0.03)), P(mx - 0.11 + (k + 1) * 0.044), P(my + 0.01)); g.stroke(); g.lineWidth = lw * 0.7; for (const s of [-1, 1]) { g.beginPath(); g.arc(P(mx + s * 0.25), P(my - 0.03), P(0.085), s > 0 ? -0.35 * Math.PI : 0.65 * Math.PI, s > 0 ? 0.35 * Math.PI : 1.35 * Math.PI); g.stroke(); } g.lineWidth = lw; break;
    case "tongue":
      g.fillStyle = "#e86a80"; g.beginPath(); g.ellipse(P(mx + 0.02), P(my + 0.035), P(0.045), P(0.05), 0, 0, Math.PI); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(P(mx - 0.1), P(my - 0.03)); g.quadraticCurveTo(P(mx), P(my + 0.05), P(mx + 0.1), P(my - 0.03)); g.stroke();
      g.fillStyle = INK; break;
    case "cry":
      g.fillStyle = INK; g.beginPath(); g.moveTo(P(mx - 0.11), P(my + 0.06)); g.quadraticCurveTo(P(mx), P(my - 0.1), P(mx + 0.11), P(my + 0.06)); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = "#e88aa0"; g.beginPath(); g.ellipse(P(mx), P(my + 0.045), P(0.05), P(0.02), 0, 0, Math.PI * 2); g.fill(); g.fillStyle = INK;
      break;    // monsters (10/12, second batch)
    case "fangs": // a grin with two white fangs hanging from it
      g.beginPath(); g.moveTo(P(mx - 0.12), P(my - 0.03)); g.quadraticCurveTo(P(mx), P(my + 0.07), P(mx + 0.12), P(my - 0.03)); g.stroke();
      g.fillStyle = "#fff";
      for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(P(mx + sx * 0.075), P(my + 0.005)); g.lineTo(P(mx + sx * 0.04), P(my + 0.025)); g.lineTo(P(mx + sx * 0.06), P(my + 0.09)); g.closePath(); g.fill(); g.lineWidth = lw * 0.5; g.stroke(); g.lineWidth = lw; }
      g.fillStyle = INK; break;
    case "stitched": // a sewn line
      line([[mx - 0.13, my], [mx + 0.13, my + 0.01]]);
      g.lineWidth = lw * 0.6; for (let k = -2; k <= 2; k++) line([[mx + k * 0.05, my - 0.03], [mx + k * 0.05, my + 0.035]]); g.lineWidth = lw;
      break;
    case "jaw": { // skull teeth
      g.fillStyle = "#f4f0e0"; g.beginPath(); g.roundRect(P(mx - 0.15), P(my - 0.05), P(0.3), P(0.1), P(0.02)); g.fill(); g.stroke();
      g.lineWidth = lw * 0.6; for (let k = -2; k <= 2; k++) line([[mx + k * 0.05, my - 0.05], [mx + k * 0.05, my + 0.05]]); line([[mx - 0.15, my], [mx + 0.15, my]]); g.lineWidth = lw;
      g.fillStyle = INK; break;
    }
    case "grille": // robot speaker
      g.fillStyle = "#1a1e24"; g.beginPath(); g.roundRect(P(mx - 0.13), P(my - 0.05), P(0.26), P(0.1), P(0.03)); g.fill();
      g.strokeStyle = "#8a96a4"; g.lineWidth = lw * 0.45; for (const dy of [-0.025, 0, 0.025]) line([[mx - 0.1, my + dy], [mx + 0.1, my + dy]]);
      g.strokeStyle = INK; g.lineWidth = lw; g.fillStyle = INK; break;
    case "snarl": { // open mouth with sharp teeth top and bottom
      g.beginPath(); g.ellipse(P(mx), P(my), P(0.15), P(0.075), 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#fff";
      for (const [y0, dir] of [[my - 0.07, 1], [my + 0.07, -1]] as const) { g.beginPath(); g.moveTo(P(mx - 0.13), P(y0)); for (let k = 0; k < 6; k++) { g.lineTo(P(mx - 0.13 + (k + 0.5) * 0.0433), P(y0 + dir * 0.05)); g.lineTo(P(mx - 0.13 + (k + 1) * 0.0433), P(y0)); } g.closePath(); g.fill(); }
      g.fillStyle = INK; break;
    }
    case "ghostO": g.beginPath(); g.ellipse(P(mx), P(my - 0.01), P(0.075), P(0.11), 0, 0, Math.PI * 2); g.fill(); break;
  }
  if (spec.blush) {
    for (const cx of [0.2, 0.8]) {
      g.fillStyle = "rgba(240,80,110,0.55)"; g.beginPath(); g.ellipse(P(cx), P(0.66), P(0.09), P(0.05), 0, 0, Math.PI * 2); g.fill();
      g.strokeStyle = "rgba(200,40,70,0.7)"; g.lineWidth = 0.012 * S;
      for (let k = -1; k <= 1; k++) { g.beginPath(); g.moveTo(P(cx + k * 0.035 + 0.012), P(0.635)); g.lineTo(P(cx + k * 0.035 - 0.012), P(0.685)); g.stroke(); }
    }
    g.strokeStyle = INK; g.lineWidth = lw;
  }
  if (spec.sweat) {
    g.fillStyle = "#8ccaf4"; g.beginPath(); g.moveTo(P(0.9), P(0.12));
    g.quadraticCurveTo(P(0.96), P(0.24), P(0.9), P(0.27)); g.quadraticCurveTo(P(0.84), P(0.24), P(0.9), P(0.12)); g.fill();
    g.strokeStyle = "#3a7ab8"; g.lineWidth = 0.012 * S; g.stroke(); g.strokeStyle = INK; g.lineWidth = lw; g.fillStyle = INK;
  }
  if (spec.cheeks) {
    g.beginPath(); g.arc(P(0.3), P(0.8), P(0.035), Math.PI * 0.6, Math.PI * 1.4); g.stroke();
    g.beginPath(); g.arc(P(0.7), P(0.8), P(0.035), -Math.PI * 0.4, Math.PI * 0.4); g.stroke();
  }
};
