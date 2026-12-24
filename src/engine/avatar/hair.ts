// Hair and hats: separate faceted low-poly meshes sitting on the head (head: radius 0.6, height 1.2, origin at the chin).
import * as THREE from "three";
import { roundBox } from "../quality/polish";

export type HairStyle = "sidePart" | "bob" | "long" | "ponytail" | "tufts" | "bun" | "curly" | "spikyTop" | "bald" | "beanie" | "rainHat" | "cap" | "pigtails" | "afro" | "crown"
  | "blockSpiky" | "blockLong" | "blockSwept" | "blockFlameHat"
  | "witchHat" | "wolfEars" | "horns" | "antennae" | "mummyWrap" | "flatTop" | "slickBack" | "hood" | "spaceHelmet" | "pirateHat";

const capGeo = (r: number, h: number, seg = 9, rows = 4) => {
  // faceted dome covering the top of the head
  const g = new THREE.SphereGeometry(r, seg, rows, 0, Math.PI * 2, 0, Math.PI / 2);
  g.scale(1, h / r, 1);
  return g;
};
const add = (grp: THREE.Group, geo: THREE.BufferGeometry, mat: THREE.Material, p: [number, number, number], rot: [number, number, number] = [0, 0, 0], s: [number, number, number] = [1, 1, 1]) => {
  const round = roundBox(geo, new THREE.Vector3(...s)); // boxes are built at their real size, so the round edge is even
  const m = new THREE.Mesh(round ?? geo, mat);
  m.position.set(...p); m.rotation.set(...rot);
  if (!round) m.scale.set(...s);
  mat.userData.kind ??= "hair";
  m.castShadow = true;
  grp.add(m);
  return m;
};

/** pulls points round the head's axis onto a rounded square (superellipse): the anime head is built this way */
export const squareXZ = (pos: THREE.BufferAttribute | THREE.InterleavedBufferAttribute) => {
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i), r = Math.hypot(x, z);
    if (r < 1e-6) continue;
    const c = Math.abs(x / r), s = Math.abs(z / r), k = 1 / Math.pow(Math.pow(c, 5) + Math.pow(s, 5), 1 / 5);
    pos.setX(i, x * k); pos.setZ(i, z * k);
  }
};

/** a big soft hat of red felt with a gold band and a feather shaped like a flame (24/12). Origin: where it rests on the head */
export const buildFlameHat = (color = "#c22a2e", band = "#f0b83a") => {
  const g = new THREE.Group(), felt = new THREE.MeshStandardMaterial({ color, roughness: 0.92, side: THREE.DoubleSide }), gold = new THREE.MeshStandardMaterial({ color: band, roughness: 0.4, metalness: 0.35 }); felt.userData.kind = "cloth";
  const brim = new THREE.CylinderGeometry(1.52, 0.8, 0.12, 56, 6, false), p = brim.getAttribute("position"); for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), r = Math.hypot(x, z), a = Math.atan2(z, x), k = Math.max(0, (r - 0.72) / 0.8); p.setXYZ(i, x * (1 + 0.05 * Math.sin(a * 3) * k), p.getY(i) + k * k * (0.2 * Math.sin(a * 2 + 0.6) + 0.16 + 0.1 * Math.sin(a * 5)), z * (1 + 0.05 * Math.cos(a * 2) * k)); } brim.computeVertexNormals(); add(g, brim, felt, [0, 0.03, 0]);
  const pts = [[0.8, 0], [0.8, 0.28], [0.76, 0.56], [0.66, 0.84], [0.46, 1.02], [0.2, 1.05], [0.001, 0.97]].map(([x, y]) => new THREE.Vector2(x, y)), crown = new THREE.LatheGeometry(new THREE.SplineCurve(pts).getPoints(20), 40), q = crown.getAttribute("position"); for (let i = 0; i < q.count; i++) { const y = q.getY(i), t = Math.max(0, y - 0.4); q.setXYZ(i, q.getX(i) + t * 0.18, y - Math.exp(-Math.pow(q.getX(i) / 0.22, 2)) * t * 0.32, q.getZ(i) - t * 0.14); } crown.computeVertexNormals(); add(g, crown, felt, [0, 0.06, 0]);
  add(g, new THREE.CylinderGeometry(0.825, 0.835, 0.2, 40, 1, true), gold, [0, 0.2, 0]); add(g, new THREE.TorusGeometry(0.16, 0.05, 8, 20), gold, [0.5, 0.24, 0.66], [0, 0.6, 0]);
  const fl = (s: number, c: string, z: number) => { const h = new THREE.Shape(); h.moveTo(0, 0); h.bezierCurveTo(0.62, 0.35, 0.3, 0.95, 0.56, 1.55); h.bezierCurveTo(0.1, 1.35, 0.12, 1.0, -0.08, 1.2); h.bezierCurveTo(-0.5, 0.85, -0.42, 0.3, 0, 0); const m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, emissive: c, emissiveIntensity: 0.4, side: THREE.DoubleSide }); add(g, new THREE.ExtrudeGeometry(h, { depth: 0.05, bevelEnabled: false }), m, [0.62, 0.24, 0.44 + z], [-0.25, 0.7, -0.5], [s, s, 1]); }; fl(0.95, "#ff7a1e", 0); fl(0.62, "#ffc93a", 0.05);
  return g;
};

export const buildHair = (style: HairStyle, color: string, anime = false, streaks?: string): THREE.Group => {
  const grp = new THREE.Group();
  if (style === "bald") return grp;
  if (style === "blockFlameHat") { const h = buildHair("blockLong", color, anime, streaks), hat = buildFlameHat(); hat.position.set(0, 1.12, -0.04); hat.rotation.set(-0.1, 0, 0.06); h.add(hat); return h; }
  // anime heads are squared below: a dome with few faces would sag between its corners there, so give it more faces
  const cap = anime ? (r: number, h: number, _seg?: number) => capGeo(r, h, 32, 10) : capGeo;
  const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.75, flatShading: true });
  const R = 0.66;
  const spike = new THREE.ConeGeometry(0.16, 0.42, 4);
  const box = new THREE.BoxGeometry(1, 1, 1);
  switch (style) {
    case "sidePart": { // H01: smooth swept cap sitting low on the forehead, lower on one side, short pointed sideburns
      const smooth = new THREE.MeshStandardMaterial({ color, roughness: 0.75 });
      // hairline: high over the forehead (tilted back), lower at the back; tilted sideways so one side sits lower
      const dome = new THREE.SphereGeometry(0.71, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.5);
      add(grp, dome, smooth, [0, 0.8, -0.05], [-0.3, 0, -0.14], [1, 0.86, 1.03]);
      add(grp, new THREE.SphereGeometry(0.3, 10, 6), smooth, [0.22, 1.0, 0.34], [0, 0, -0.3], [1.25, 0.5, 1]); // the swept fringe bulge
      for (const sx of [-1, 1]) add(grp, spike, smooth, [sx * 0.59, 0.72, 0.1], [Math.PI, 0, 0], [0.3, 0.6, 0.8]);
      break;
    }
    case "bob": // H02: shoulder-length straight bob with a straight fringe
      add(grp, cap(R, 0.4), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.42, -0.34], [0, 0, 0], [1.34, 1.05, 0.66]);
      for (const sx of [-1, 1]) add(grp, box, mat, [sx * 0.6, 0.45, 0], [0, 0, 0], [0.16, 1.0, 0.9]);
      add(grp, box, mat, [0, 0.98, 0.52], [0, 0, 0], [1.1, 0.2, 0.16]);
      break;
    case "long": // H03: long layered hair, one thick lock in front of the shoulder
      add(grp, cap(R + 0.04, 0.48), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.1, -0.4], [0.08, 0, 0], [1.4, 1.9, 0.6]);
      add(grp, box, mat, [0.62, 0.0, 0.2], [0, 0, 0.08], [0.34, 1.8, 0.4]);
      add(grp, box, mat, [-0.62, 0.45, 0.05], [0, 0, 0], [0.18, 1.0, 0.8]);
      add(grp, spike, mat, [0.2, 0.98, 0.5], [1.75, 0, 0.9], [1.1, 1.1, 0.6]);
      break;
    case "ponytail": // H04
      add(grp, cap(R + 0.02, 0.46), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.65, -0.3], [0, 0, 0], [1.3, 0.6, 0.7]);
      add(grp, box, mat, [0.5, -0.1, -0.2], [0, 0, 0.12], [0.36, 1.7, 0.36]);
      break;
    // anime style (14/12): chunky tilted blocks around the bigger rounded-square head (half-width 0.62). The face stays clear below y 0.86
    case "blockSpiky": case "blockSwept": case "blockLong": {
      const m2 = new THREE.MeshStandardMaterial({ color, roughness: 0.7 });
      const dark = new THREE.MeshStandardMaterial({ color: streaks ? new THREE.Color(streaks) : new THREE.Color(color).multiplyScalar(0.72), roughness: 0.7 }); // shaded blocks, or streaks
      add(grp, box, m2, [0, 1.06, -0.04], [0, 0, 0], [1.36, 0.36, 1.36]);                          // skull cap
      add(grp, box, m2, [0, 0.62, -0.5], [0, 0, 0], [1.34, 0.9, 0.4]);                             // back of the head
      for (const sx of [-1, 1]) add(grp, box, m2, [sx * 0.64, 0.74, -0.12], [0, 0, 0], [0.14, 0.62, 0.86]); // sides
      if (style === "blockSpiky") {
        const tuft: [number, number, number, number, number, number, number][] = [   // x, y, z, tilt z, tilt x, size, shade
          [-0.42, 1.34, 0.2, 0.5, 0.25, 0.44, 0], [0.02, 1.42, 0.26, -0.15, 0.3, 0.5, 1], [0.44, 1.32, 0.16, -0.55, 0.2, 0.42, 0],
          [-0.3, 1.4, -0.26, 0.35, -0.3, 0.46, 1], [0.3, 1.42, -0.3, -0.3, -0.35, 0.46, 0], [0, 1.3, -0.52, 0.1, -0.6, 0.4, 1],
        ];
        for (const [x, y, z, rz, rx, sz, sh] of tuft) add(grp, box, sh ? dark : m2, [x, y, z], [rx, 0.4, rz], [sz, sz, sz]);
        for (const [x, rz, w] of [[-0.42, 0.22, 0.34], [-0.1, -0.12, 0.3], [0.2, 0.16, 0.32], [0.48, -0.25, 0.28]] as const) add(grp, box, x > 0 ? dark : m2, [x, 0.96, 0.62], [0.12, 0, rz], [w, 0.3, 0.16]); // fringe blocks
      } else if (style === "blockSwept") {
        for (const [x, y, z, rz] of [[-0.3, 1.3, 0.1, 0.25], [0.12, 1.36, 0.0, 0.2], [0.46, 1.3, -0.1, 0.1], [-0.1, 1.32, -0.4, 0.3]] as const) add(grp, box, x > 0 ? dark : m2, [x, y, z], [-0.25, 0.2, rz], [0.52, 0.3, 0.6]);
        add(grp, box, m2, [0.2, 1.0, 0.62], [0.1, 0, -0.2], [0.9, 0.2, 0.16]);
      } else {
        add(grp, box, m2, [0, 1.3, -0.05], [0, 0, 0], [1.2, 0.2, 1.1]);
        for (const [x, rz, w] of [[-0.44, 0.1, 0.36], [-0.08, -0.06, 0.36], [0.3, 0.08, 0.36], [0.56, -0.14, 0.2]] as const) add(grp, box, x > 0.2 ? dark : m2, [x, 0.98, 0.63], [0.1, 0, rz], [w, 0.34, 0.16]); // straight fringe
        add(grp, box, m2, [0, -0.25, -0.56], [0.06, 0, 0], [1.3, 1.5, 0.34]);                       // long back
        add(grp, box, dark, [0, -1.0, -0.6], [0.1, 0, 0], [1.1, 0.5, 0.3]);
        for (const sx of [-1, 1]) { add(grp, box, m2, [sx * 0.66, 0.1, 0.12], [0, 0, sx * 0.05], [0.2, 1.3, 0.34]); add(grp, box, dark, [sx * 0.68, -0.62, 0.14], [0, 0, sx * 0.1], [0.17, 0.4, 0.28]); } // side locks
        add(grp, box, new THREE.MeshStandardMaterial({ color: "#f2c230", roughness: 0.4, metalness: 0.4 }), [0.5, 1.18, 0.55], [0, 0, 0.5], [0.22, 0.1, 0.1]); // hair clip
      }
      break;
    }
    case "tufts": // H05
      add(grp, cap(R, 0.36), mat, [0, 0.92, 0]);
      for (let i = 0; i < 6; i++) add(grp, spike, mat, [Math.cos(i * 1.05) * 0.36, 1.2, Math.sin(i * 1.05) * 0.36], [Math.sin(i) * 0.5, 0, Math.cos(i * 2) * 0.5], [0.8, 0.7, 0.8]);
      break;
    case "bun": // H06
      add(grp, cap(R, 0.4), mat, [0, 0.9, 0]);
      add(grp, new THREE.IcosahedronGeometry(0.26, 0), mat, [0, 1.42, -0.1]);
      break;
    case "curly": // H07
      for (let i = 0; i < 9; i++) add(grp, new THREE.IcosahedronGeometry(0.3, 0), mat, [Math.cos(i * 0.7) * 0.42 * (i < 8 ? 1 : 0), 0.95 + (i % 3) * 0.13, Math.sin(i * 0.7) * 0.42 * (i < 8 ? 1 : 0) - 0.05]);
      break;
    case "spikyTop": // H08
      add(grp, cap(R, 0.3), mat, [0, 0.92, 0]);
      for (let i = 0; i < 7; i++) add(grp, spike, mat, [Math.cos(i * 0.9) * 0.3, 1.32, Math.sin(i * 0.9) * 0.3], [0, i, 0], [0.9, 1.3, 0.9]);
      break;
    case "rainHat": // a domed hat with a wide brim, lower at the back
      mat.flatShading = false;
      add(grp, cap(R + 0.04, 0.6, 20), mat, [0, 0.8, 0]);
      add(grp, new THREE.CylinderGeometry(R + 0.42, R + 0.5, 0.09, 24), mat, [0, 0.82, -0.06], [-0.12, 0, 0]);
      break;
    case "beanie": // H11
      mat.flatShading = false;
      add(grp, cap(R + 0.03, 0.62, 20), mat, [0, 0.78, 0]);
      add(grp, new THREE.CylinderGeometry(R + 0.06, R + 0.06, 0.2, 20), mat, [0, 0.82, 0]);
      break;
    // library styles (10/12)
    case "cap": // baseball cap with a brim over the forehead
      mat.flatShading = false;
      add(grp, cap(R + 0.04, 0.5, 20), mat, [0, 0.82, 0]);
      add(grp, new THREE.CylinderGeometry(0.52, 0.52, 0.07, 20, 1, false, -Math.PI / 2, Math.PI), mat, [0, 0.86, 0.5], [0.12, 0, 0], [1, 1, 1.3]);
      add(grp, new THREE.SphereGeometry(0.07, 8, 6), mat, [0, 1.32, 0]);
      break;
    case "pigtails": // fringe cap and two bunches tied at the sides
      add(grp, cap(R + 0.02, 0.42), mat, [0, 0.9, 0]);
      for (const sx of [-1, 1]) {
        add(grp, new THREE.IcosahedronGeometry(0.26, 0), mat, [sx * 0.72, 0.85, -0.12]);
        add(grp, box, mat, [sx * 0.82, 0.3, -0.12], [0, 0, sx * 0.15], [0.32, 0.95, 0.32]);
      }
      break;
    case "afro": // big round faceted volume, set back so the face stays clear
      add(grp, new THREE.IcosahedronGeometry(0.86, 1), mat, [0, 1.12, -0.2], [0, 0, 0], [1.05, 0.82, 1]);
      break;
    case "crown": { // short dark hair under a gold crown (the colour is the crown's)
      add(grp, cap(R + 0.01, 0.34), new THREE.MeshStandardMaterial({ color: "#3a2a20", roughness: 0.75, flatShading: true }), [0, 0.92, 0]);
      const gold = new THREE.MeshStandardMaterial({ color, roughness: 0.3, metalness: 0.7 });
      add(grp, new THREE.CylinderGeometry(0.5, 0.46, 0.28, 16, 1, true), gold, [0, 1.36, 0]);
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        add(grp, new THREE.ConeGeometry(0.11, 0.32, 4), gold, [Math.sin(a) * 0.48, 1.62, Math.cos(a) * 0.48]);
        add(grp, new THREE.SphereGeometry(0.06, 6, 4), new THREE.MeshStandardMaterial({ color: i % 2 ? "#3a6ae0" : "#d0203a", roughness: 0.2 }), [Math.sin(a) * 0.51, 1.36, Math.cos(a) * 0.51]);
      }
      break;
    }
    // monsters and costumes (10/12, second batch)
    case "witchHat": { // pointy hat with a wide brim and a band; dark hair hanging at the back (colour = the hat)
      const hairM = new THREE.MeshStandardMaterial({ color: "#2a2230", roughness: 0.8, flatShading: true });
      add(grp, cap(R + 0.02, 0.4), hairM, [0, 0.9, 0]);
      add(grp, box, hairM, [0, 0.2, -0.38], [0.08, 0, 0], [1.4, 1.6, 0.5]);
      add(grp, new THREE.CylinderGeometry(1.15, 1.2, 0.06, 20), mat, [0, 1.12, 0], [-0.08, 0, 0]);
      const tip = add(grp, new THREE.ConeGeometry(0.62, 1.7, 12), mat, [0, 1.95, -0.12], [-0.22, 0, 0.12]);
      tip.scale.set(1, 1, 1);
      add(grp, new THREE.CylinderGeometry(0.63, 0.65, 0.16, 16), new THREE.MeshStandardMaterial({ color: "#7a3ab8", roughness: 0.6 }), [0, 1.22, -0.02], [-0.1, 0, 0]);
      break;
    }
    case "wolfEars": { // furry cap, pointed ears with pink insides, tufts on the cheeks (colour = the fur)
      add(grp, cap(R + 0.04, 0.5), mat, [0, 0.88, 0]);
      for (const sx of [-1, 1]) {
        add(grp, new THREE.ConeGeometry(0.24, 0.62, 4), mat, [sx * 0.36, 1.42, -0.05], [0, 0, -sx * 0.3]);
        add(grp, new THREE.ConeGeometry(0.12, 0.38, 4), new THREE.MeshStandardMaterial({ color: "#e89aa8", roughness: 0.8, flatShading: true }), [sx * 0.37, 1.38, 0.08], [0, 0, -sx * 0.3]);
        for (const y of [0.3, 0.55]) add(grp, spike, mat, [sx * 0.6, y, 0.05], [0, 0, sx * 2.0], [1, 0.9, 1]);
      }
      break;
    }
    case "horns": { // short dark hair with two curved horns (colour = the horns)
      add(grp, cap(R + 0.01, 0.34), new THREE.MeshStandardMaterial({ color: "#2a1a1a", roughness: 0.75, flatShading: true }), [0, 0.92, 0]);
      for (const sx of [-1, 1]) {
        add(grp, new THREE.ConeGeometry(0.15, 0.4, 6), mat, [sx * 0.36, 1.28, 0.12], [0.1, 0, -sx * 0.5]);
        add(grp, new THREE.ConeGeometry(0.09, 0.32, 6), mat, [sx * 0.5, 1.5, 0.1], [0.2, 0, -sx * 0.1]);
      }
      break;
    }
    case "antennae": { // bald with two thin antennae and glowing tips (colour = the tips)
      const stalk = new THREE.MeshStandardMaterial({ color: "#2a3a2a", roughness: 0.6 });
      const glow = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.8, roughness: 0.4 });
      for (const sx of [-1, 1]) {
        add(grp, new THREE.CylinderGeometry(0.035, 0.045, 0.7, 6), stalk, [sx * 0.28, 1.45, 0], [0, 0, -sx * 0.35]);
        add(grp, new THREE.SphereGeometry(0.12, 12, 8), glow, [sx * 0.42, 1.8, 0]);
      }
      break;
    }
    case "mummyWrap": { // bandages round the head with a gap for the eyes (colour = the bandage)
      mat.flatShading = false;
      const band = (y: number, tilt: number, r = 0.63) => add(grp, new THREE.CylinderGeometry(r, r, 0.14, 24, 1, true), mat, [0, y, 0], [tilt, 0, tilt * 0.6]);
      mat.side = THREE.DoubleSide;
      band(0.12, 0.05); band(0.3, -0.08); band(0.95, 0.1); band(1.08, -0.06, 0.58);
      add(grp, cap(0.6, 0.2, 16), mat, [0, 1.12, 0]);
      add(grp, box, mat, [0.32, 0.5, 0.56], [0, 0, 0.5], [0.12, 0.5, 0.05]); // a loose strip across one cheek
      break;
    }
    case "flatTop": { // flat-topped block of hair, a scar and bolts in the neck (colour = the hair)
      add(grp, box, mat, [0, 1.22, -0.02], [0, 0, 0], [1.3, 0.38, 1.3]);
      add(grp, box, mat, [0, 0.95, -0.35], [0, 0, 0], [1.3, 0.5, 0.6]);
      const bolt = new THREE.MeshStandardMaterial({ color: "#9aa0a8", roughness: 0.35, metalness: 0.7 });
      for (const sx of [-1, 1]) add(grp, new THREE.CylinderGeometry(0.09, 0.09, 0.3, 8), bolt, [sx * 0.66, 0.15, 0], [0, 0, Math.PI / 2]);
      const scar = new THREE.MeshStandardMaterial({ color: "#2a2a2a", roughness: 0.8 });
      add(grp, box, scar, [-0.18, 1.0, 0.585], [0, 0, 0], [0.34, 0.03, 0.02]);
      for (const k of [-0.3, -0.18, -0.06]) add(grp, box, scar, [k, 1.0, 0.59], [0, 0, 0], [0.025, 0.1, 0.02]);
      break;
    }
    case "slickBack": { // slicked-back hair with a widow's peak (colour = the hair)
      const smooth = new THREE.MeshStandardMaterial({ color, roughness: 0.35 });
      add(grp, new THREE.SphereGeometry(0.67, 18, 8, 0, Math.PI * 2, 0, Math.PI * 0.5), smooth, [0, 0.82, -0.06], [-0.35, 0, 0], [1, 0.8, 1.05]);
      add(grp, new THREE.ConeGeometry(0.13, 0.3, 3), smooth, [0, 1.0, 0.56], [Math.PI, 0, 0], [1, 1, 0.3]);
      break;
    }
    case "hood": { // deep hood that frames the face (colour = the cloth)
      mat.flatShading = false; mat.side = THREE.DoubleSide;
      add(grp, new THREE.SphereGeometry(0.84, 20, 12, Math.PI / 2 + 0.95, Math.PI * 2 - 1.9), mat, [0, 0.68, -0.04], [0, 0, 0], [1, 1.12, 1]);
      add(grp, new THREE.ConeGeometry(0.3, 0.6, 10), mat, [0, 1.35, -0.62], [-1.9, 0, 0]);
      break;
    }
    case "spaceHelmet": { // clear dome over the head on a coloured ring (colour = the ring)
      const glass = new THREE.MeshStandardMaterial({ color: "#cfe6ff", roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.22, depthWrite: false });
      const dome = add(grp, new THREE.SphereGeometry(0.98, 28, 16), glass, [0, 0.62, 0]);
      dome.castShadow = false;
      add(grp, new THREE.TorusGeometry(0.82, 0.12, 10, 28), new THREE.MeshStandardMaterial({ color, roughness: 0.4, metalness: 0.4 }), [0, -0.02, 0], [Math.PI / 2, 0, 0]);
      break;
    }
    case "pirateHat": { // three-cornered hat with a skull mark, dark hair under it (colour = the hat)
      add(grp, cap(R + 0.02, 0.36), new THREE.MeshStandardMaterial({ color: "#2a1a12", roughness: 0.75, flatShading: true }), [0, 0.9, 0]);
      add(grp, new THREE.CylinderGeometry(0.62, 0.66, 0.5, 14), mat, [0, 1.3, 0]);
      for (let i = 0; i < 3; i++) {
        const a = (i / 3) * Math.PI * 2;
        add(grp, box, mat, [Math.sin(a) * 0.62, 1.3, Math.cos(a) * 0.62], [-0.35, a, 0], [1.0, 0.5, 0.08]).rotation.order = "YXZ";
      }
      add(grp, new THREE.SphereGeometry(0.1, 10, 8), new THREE.MeshStandardMaterial({ color: "#f4f2ee", roughness: 0.6 }), [0, 1.36, 0.76]);
      break;
    }
  }
  // 16/12: the round hairs (bun, cap, beanie, crown...) were made for the round head; on the square anime head its corners
  // poked through as skin-coloured patches. Square them the same way, a little wider, so they cover it (block* are already square).
  if (anime && !style.startsWith("block")) {
    grp.updateMatrixWorld(true);
    for (const m of grp.children as THREE.Mesh[]) {
      const g = m.geometry.clone().applyMatrix4(m.matrix);
      g.scale(1.04, 1, 1.04);
      squareXZ(g.getAttribute("position"));
      g.computeVertexNormals();
      m.geometry = g; m.position.set(0, 0, 0); m.rotation.set(0, 0, 0); m.scale.set(1, 1, 1);
    }
  }
  return grp;
};
