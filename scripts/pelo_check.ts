// Comprueba que el pelo / gorro de cada personaje tapa la coronilla y la nuca (16/12: en el estilo anime el moño de pip y la
// gorra se veían con manchas de piel porque las esquinas de la cabeza cuadrada los atravesaban). Sale con error si alguno falla.
//   npx tsx scripts/pelo_check.ts projects/<nombre> [projects/<otro> ...]
import fs from "node:fs";
import path from "node:path";
import * as THREE from "three";
import { castFile } from "../src/schema/cast";
import { headGeometry, squareHeadGeometry } from "../src/engine/avatar/build";
import { buildHair } from "../src/engine/avatar/hair";

const SIN_PELO = new Set(["bald", "spaceHelmet"]); // calvo, o casco de cristal: se ve la cabeza a propósito
let fallos = 0;
for (const dir of process.argv.slice(2)) {
  const cast = castFile.parse(JSON.parse(fs.readFileSync(path.join(dir, "cast.json"), "utf8")));
  for (const [id, def] of Object.entries(cast)) {
    // solo el estilo anime (el del canal desde el 14/12): los peinados viejos de cabeza redonda dejan ver piel a propósito (tufts, spikyTop)
    if (SIN_PELO.has(def.hair.style) || def.style !== "anime") continue;
    const anime = true;
    const head = (anime ? squareHeadGeometry() : headGeometry()).clone().toNonIndexed();
    head.computeVertexNormals();
    const hair = buildHair(def.hair.style, def.hair.color, anime);
    hair.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material | undefined; if (m) { const c = m.clone(); c.side = THREE.DoubleSide; (o as THREE.Mesh).material = c; } });
    hair.updateMatrixWorld(true);
    const pos = head.getAttribute("position"), nor = head.getAttribute("normal");
    const ray = new THREE.Raycaster(); ray.far = 0.8;
    let total = 0, piel = 0;
    const p = new THREE.Vector3(), n = new THREE.Vector3();
    for (let i = 0; i < pos.count; i++) {
      p.fromBufferAttribute(pos, i); n.fromBufferAttribute(nor, i);
      if (n.lengthSq() < 0.5) continue; // triángulos sin área en el polo de la cabeza
      // coronilla (por encima de la frente) y nuca; la cara queda libre a propósito
      if (!(p.y >= 1.0 || (p.y >= 0.9 && p.z < -0.2))) continue;
      total++;
      ray.set(p.clone().addScaledVector(n, 0.002), n);
      if (!ray.intersectObject(hair, true).length) piel++;
    }
    const pct = (100 * piel) / Math.max(1, total);
    const ok = pct <= 1;
    if (!ok) fallos++;
    console.log(`${ok ? "ok  " : "FALLO"} ${path.basename(dir)}/${id}: ${def.hair.style}${anime ? " (anime)" : ""}, piel a la vista en ${pct.toFixed(1)} % de la coronilla y nuca`);
  }
}
if (fallos) { console.error(`${fallos} personajes con la cabeza asomando por el pelo o el gorro: arreglarlo antes de pintar`); process.exit(1); }
