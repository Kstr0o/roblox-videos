// The old chapel of candles (15/12, story "candle-wall"): stone hall, tall stained-glass windows on both sides, pews either
// side of an aisle, and a stepped candle wall at the back (three tiers of wax candles; flames are `flame` effects per shot).
// Candle rows at z -9.4 / -10.6 / -11.8, x from -10.4 to 10.4 every 1.6;
// candle i of tier t is 0.5 + 0.2 * ((i * 7 + t * 3) % 3) tall on a tier top at 1.6 / 3.0 / 4.4.
import * as THREE from "three";
import { at, bench, box, cyl, lit, matte, noisy, planks, room } from "./kit";

export const CHAPEL_DEFAULTS = { stone: "#8a8070", stoneDark: "#5e564c", floor: "#6a4a32", wax: "#f2e8d0", tier: "#3a2a22", glass: ["#c84a4a", "#3a6ac8", "#e8b84a", "#4aa86a"] };

export const buildChapel = (scene: THREE.Scene, q: Record<string, unknown>) => {
  const p = { ...CHAPEL_DEFAULTS, ...q } as typeof CHAPEL_DEFAULTS;
  room(scene, { width: 30, depth: 26, height: 18, wall: p.stone, wallDark: p.stoneDark, trim: "#3a2e24", floor: planks(p.floor, [6, 12], 5, 12), ceiling: null,
    sides: ["left", "right"], windows: [], sky: ["#0c1430", "#2a3460"] });
  // stained glass: tall pointed windows of coloured panes on both side walls
  for (const sx of [-1, 1]) for (const z of [-6, 2, 10]) {
    const g = at(scene, sx * 14.7, z, sx * -90);
    for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) box(g, [1.3, 2.1, 0.1], [-0.7 + j * 1.4, 5 + i * 2.2, 0], lit(p.glass[(i + j + (z > 0 ? 1 : 0)) % 4], 0.75));
    box(g, [3.2, 0.3, 0.3], [0, 4.8, 0.05], matte("#2a2420")); box(g, [3.2, 0.3, 0.3], [0, 13.8, 0.05], matte("#2a2420"));
    box(g, [2.0, 0.8, 0.1], [0, 14.1, 0], lit(p.glass[2], 0.7));
  }
  // rafters
  for (const z of [-8, -1, 6, 13]) box(scene, [30, 0.8, 0.8], [0, 16.4, z], matte("#3a2a1e"));
  // pews either side of the aisle, facing the candle wall
  const wood = matte("#5a3a24", 0.7);
  for (const z of [0, 4, 8, 12]) for (const sx of [-1, 1]) bench(at(scene, sx * 7.5, z, 180), 9, wood, true);
  // the candle wall: three dark tiers with rows of candles of slightly different heights
  const tierM = noisy("#2a1e18", p.tier, [4, 1], 3, 0.8, 6), wax = matte(p.wax, 0.6);
  for (let t = 0; t < 3; t++) {
    box(scene, [24, 1.4 * (t + 1) + 0.2, 1.2], [0, 0, -9.4 - t * 1.2], tierM);
    for (let i = 0; i < 14; i++) {
      const x = -10.4 + i * 1.6, h = 0.5 + 0.2 * ((i * 7 + t * 3) % 3);   // make_story.py places the flames with the same formula
      cyl(scene, 0.22, h, [x, 1.4 * (t + 1) + 0.2, -9.4 - t * 1.2], wax, 10);
    }
  }
  // brass rail in front of the candles
  box(scene, [24, 0.12, 0.12], [0, 2.6, -8.4], matte("#b8903a", 0.4));
  for (const x of [-12, -6, 0, 6, 12]) cyl(scene, 0.08, 2.6, [x, 0, -8.4], matte("#b8903a", 0.4), 6);
};
