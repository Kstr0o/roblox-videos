// Small things held in the right hand (10/12). They hang from the end of the arm, so with the arm down they are
// carried at the side and with the arm raised forward (reachForward, presentPlate, pointYou) they are held out.
// The hand anchor's -Y runs along the arm away from the shoulder.
import * as THREE from "three";

const m = (color: string, extra: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...extra });
const add = (g: THREE.Group, geo: THREE.BufferGeometry, mat: THREE.Material, p: [number, number, number]) => {
  const x = new THREE.Mesh(geo, mat); x.position.set(...p); x.castShadow = true; g.add(x); return x;
};

export const HELD = ["phone", "gift", "flowers", "letter", "cash"] as const;
export type Held = (typeof HELD)[number];

export const heldProp = (kind: Held, color?: string) => {
  const g = new THREE.Group();
  switch (kind) {
    case "phone": // dark slab with a lit screen on the face that looks forward when the arm hangs down
      add(g, new THREE.BoxGeometry(0.62, 1.1, 0.12), m(color ?? "#1c1c22", { roughness: 0.3 }), [0, -0.65, 0.2]);
      add(g, new THREE.PlaneGeometry(0.52, 0.95), new THREE.MeshBasicMaterial({ color: "#8ac4f0" }), [0, -0.65, 0.265]);
      break;
    case "gift": {
      add(g, new THREE.BoxGeometry(1.1, 1.1, 1.1), m(color ?? "#d0303a"), [0, -0.75, 0.2]);
      const rib = m("#f2c230", { roughness: 0.4 });
      add(g, new THREE.BoxGeometry(1.14, 1.14, 0.22), rib, [0, -0.75, 0.2]);
      add(g, new THREE.BoxGeometry(0.22, 1.14, 1.14), rib, [0, -0.75, 0.2]);
      break;
    }
    case "flowers": { // bouquet: green stems in a paper cone, blooms beyond the hand
      const cone = add(g, new THREE.ConeGeometry(0.42, 1.3, 8, 1, true), m("#f4efe4", { side: THREE.DoubleSide }), [0, -0.75, 0.2]);
      cone.rotation.x = Math.PI;
      const cols = [color ?? "#e03a5a", "#f2c230", "#f4f2ee", color ?? "#e03a5a", "#e87aa8"];
      cols.forEach((c, i) => { const a = (i / cols.length) * Math.PI * 2; add(g, new THREE.IcosahedronGeometry(0.2, 0), m(c, { flatShading: true }), [Math.cos(a) * 0.25, -1.5, 0.2 + Math.sin(a) * 0.25]); });
      add(g, new THREE.IcosahedronGeometry(0.22, 0), m("#4a9a48", { flatShading: true }), [0, -1.4, 0.2]);
      break;
    }
    case "letter": { // envelope with a heart seal
      add(g, new THREE.BoxGeometry(1.0, 0.7, 0.05), m(color ?? "#f4efe4"), [0, -0.5, 0.25]);
      add(g, new THREE.CircleGeometry(0.11, 12), m("#d0303a"), [0, -0.5, 0.28]);
      break;
    }
    case "cash": // a fat stack of green notes with a band
      add(g, new THREE.BoxGeometry(0.95, 0.45, 0.5), m(color ?? "#5aa85a"), [0, -0.4, 0.25]);
      add(g, new THREE.BoxGeometry(0.2, 0.47, 0.52), m("#f2e8c8"), [0, -0.4, 0.25]);
      break;
  }
  return g;
};
