// Set library: a set builds static scenery into a scene from a params object (defaults merged with per-shot overrides).
import { buildRiverTown, buildRainRoom } from "./river";
import * as FL from "./float";
import { buildGateTown } from "./gateTown";
import { buildBasementHall, buildChairGym, buildChairHall, buildChairYard } from "./chairSchool";
import { buildLeanRock, buildLeanRoom, buildLeanStreet } from "./leanTown";
import { buildFootBridge, buildFootStreet, buildJailCell } from "./footTown";
import { buildLuckCity, buildLuckStadium, buildBowlingHall } from "./luckcity";
import type * as THREE from "three";
import plazaDefaults from "../../../params/plaza_defaults.json";
import { Registry } from "../core/registry";
import { buildTabletPlaza, type TabletPlazaParams } from "./tabletPlaza";
import aerialDefaults from "../../../params/aerial_defaults.json";
import { buildAerialKingdoms, type AerialParams } from "./aerialKingdoms";
import { buildTownStreet, FIRE_STREET, WATER_STREET, type TownStreetParams } from "./townStreet";
import { vfx, type Vfx } from "../vfx";
import { buildCourtyard, FIRE_COURTYARD, WATER_COURTYARD, type CourtyardParams } from "./courtyard";
import { buildVolcano, VOLCANO_DEFAULTS, type VolcanoParams } from "./volcano";
import { buildKitchen, KITCHEN_DEFAULTS, type KitchenParams } from "./kitchen";
import { buildNightField, NIGHT_FIELD_DEFAULTS, type NightFieldParams } from "./nightField";
import * as IN from "./interiors";
import * as EX from "./exteriors";
import * as WO from "./worlds";
import { buildWinterRoom } from "./winterRoom";
import { buildSeaTown, buildThrowYard } from "./seaTown";
import { buildWinterGarden, buildWinterRoofs, buildWinterStreet } from "./winter";
import { buildNapBus, buildNapCinema, buildNapParty, buildValleyField, buildValleyRoom, buildValleyTown } from "./valley";
import { buildArena } from "./arena";
import { buildChapel } from "./chapel";

/** a set may return effects it placed itself (e.g. flames on its fire bowls); the shot updates them every frame */
export type SetBuilder = (scene: THREE.Scene, params: Record<string, unknown>, seed: number) => void | Vfx[];
export const sets = new Registry<SetBuilder>("set");

sets.add("tabletPlaza", (scene, p) => buildTabletPlaza(scene, { ...(plazaDefaults as unknown as TabletPlazaParams), ...p }));
sets.add("nightField", (scene, p) => {
  const q = p as Partial<NightFieldParams>;
  buildNightField(scene, { ground: { ...NIGHT_FIELD_DEFAULTS.ground, ...q.ground }, houses: { ...NIGHT_FIELD_DEFAULTS.houses, ...q.houses }, canal: q.canal });
});
sets.add("aerialKingdoms", (scene, p) => buildAerialKingdoms(scene, { ...(aerialDefaults as unknown as AerialParams), ...p }));

const street = (base: TownStreetParams): SetBuilder => (scene, p, seed) => {
  const q = p as Partial<TownStreetParams> & { flames?: boolean };
  const params: TownStreetParams = {
    seed: q.seed ?? base.seed, ground: { ...base.ground, ...q.ground }, houses: { ...base.houses, ...q.houses },
    kerb: q.kerb === null ? null : base.kerb ? { ...base.kerb, ...q.kerb } : q.kerb ?? null,
    bowls: q.bowls === null ? null : base.bowls ? { ...base.bowls, ...q.bowls } : q.bowls ?? null,
  };
  const { bowlSpots } = buildTownStreet(scene, params);
  if (q.flames === false) return;
  return bowlSpots.map((pos, i) => {
    const f = vfx.get("flame")({ pos, size: 1.5 * (params.bowls?.scale ?? 1), light: i < 3 ? 9 : 0 }, seed + i * 17); // only the nearest bowls carry a light
    scene.add(f.object);
    return f;
  });
};
sets.add("fireStreet", street(FIRE_STREET));
sets.add("waterStreet", street(WATER_STREET));
sets.add("kitchen", (scene, p) => {
  const q = p as Partial<KitchenParams>;
  buildKitchen(scene, { ...KITCHEN_DEFAULTS, ...q, window: { ...KITCHEN_DEFAULTS.window, ...q.window }, table: q.table === null ? null : { ...KITCHEN_DEFAULTS.table!, ...q.table } });
});
sets.add("fireCourtyard", (scene, p, seed) => buildCourtyard(scene, { ...FIRE_COURTYARD, ...(p as Partial<CourtyardParams>) }, seed));
sets.add("waterCourtyard", (scene, p, seed) => buildCourtyard(scene, { ...WATER_COURTYARD, ...(p as Partial<CourtyardParams>) }, seed));
sets.add("volcano", (scene, p, seed) => {
  const q = p as Partial<VolcanoParams>;
  return buildVolcano(scene, { ...VOLCANO_DEFAULTS, ...q, houses: q.houses === null ? null : { ...VOLCANO_DEFAULTS.houses!, ...q.houses } }, seed);
});

// library sets (10/12): every colour and switch in their *_DEFAULTS can be overridden from setParams
sets.add("classroom", (scene, p) => IN.buildClassroom(scene, p));
sets.add("schoolHallway", (scene, p) => IN.buildHallway(scene, p));
sets.add("cafeteria", (scene, p) => IN.buildCafeteria(scene, p));
sets.add("bedroom", (scene, p) => IN.buildBedroom(scene, p));
sets.add("livingRoom", (scene, p) => IN.buildLivingRoom(scene, p));
sets.add("gym", (scene, p) => IN.buildGym(scene, p));
sets.add("hospitalRoom", (scene, p) => IN.buildHospitalRoom(scene, p));
sets.add("shop", (scene, p) => IN.buildShop(scene, p));
sets.add("mansionHall", (scene, p) => IN.buildMansionHall(scene, p));
sets.add("suburbStreet", (scene, p) => EX.buildSuburb(scene, p));
sets.add("park", (scene, p) => EX.buildPark(scene, p));
sets.add("beach", (scene, p) => EX.buildBeach(scene, p));
sets.add("schoolFront", (scene, p) => EX.buildSchoolFront(scene, p));
sets.add("forest", (scene, p, seed) => EX.buildForest(scene, p, seed));
sets.add("rooftop", (scene, p) => EX.buildRooftop(scene, p));

// monster and adventure sets (10/12, second batch)
sets.add("hauntedHall", (scene, p, seed) => WO.buildHauntedHall(scene, p, seed));
sets.add("graveyard", (scene, p) => WO.buildGraveyard(scene, p));
sets.add("cave", (scene, p, seed) => WO.buildCave(scene, p, seed));
sets.add("madLab", (scene, p) => WO.buildMadLab(scene, p));
sets.add("dungeon", (scene, p, seed) => WO.buildDungeon(scene, p, seed));
sets.add("spaceship", (scene, p) => WO.buildSpaceship(scene, p));
sets.add("snowVillage", (scene, p) => WO.buildSnowVillage(scene, p));
sets.add("desert", (scene, p) => WO.buildDesert(scene, p));
sets.add("pirateDeck", (scene, p) => WO.buildPirateDeck(scene, p));
sets.add("throneRoom", (scene, p, seed) => WO.buildThroneRoom(scene, p, seed));

// academy arena (14/12): stands for crowds with `slope`, a duel circle, banners, a tower and floodlights
sets.add("arena", (scene, p, seed) => buildArena(scene, p, seed));

// the old chapel of candles (15/12, story "candle-wall")
sets.add("chapel", (scene, p) => buildChapel(scene, p));

// the snowed-in town (23/12, story "sun-under-bed"): street, garden and rooftops of the same place
sets.add("winterStreet", (scene, p) => buildWinterStreet(scene, p));
sets.add("winterGarden", (scene, p) => buildWinterGarden(scene, p));
sets.add("winterRoom", (scene, p) => buildWinterRoom(scene, p));
sets.add("seaTown", (scene, p) => buildSeaTown(scene, p));
sets.add("throwYard", (scene, p) => buildThrowYard(scene, p));
for (const [n, b] of [["valleyTown", buildValleyTown], ["valleyField", buildValleyField], ["valleyRoom", buildValleyRoom], ["napBus", buildNapBus], ["napCinema", buildNapCinema], ["napParty", buildNapParty]] as const) sets.add(n, (scene, p) => { b(scene, p); });
sets.add("winterRoofs", (scene, p) => buildWinterRoofs(scene, p));

// the city where only one boy has accidents (24/12, story "bad-luck-long")
for (const [n, b] of [["luckCity", buildLuckCity], ["luckStadium", buildLuckStadium], ["bowlingHall", buildBowlingHall]] as const) sets.add(n, (scene, p) => { b(scene, p); });

// the summer town by the river (24/12, story "rain-on-me")
for (const [n, b] of [["riverTown", buildRiverTown], ["rainRoom", buildRainRoom]] as const) sets.add(n, (scene, p) => { b(scene, p); });

// the school where people float (24/12, story "rocks-backpack")
for (const [n, b] of [["danceHall", FL.buildDanceHall], ["floatHall", FL.buildFloatHall], ["dentist", FL.buildDentist], ["floatClass", FL.buildFloatClass], ["skyTown", FL.buildSkyTown], ["moveStreet", FL.buildMoveStreet]] as const) sets.add(n, (scene, p) => { b(scene, p); });

// the walled town with the talking gate (24/12, story "polite-gate")
sets.add("gateTown", (scene, p) => { buildGateTown(scene, p); });

// the river town where footprints come a day early (29/12, story "early-footprints")
for (const [n, b] of [["footStreet", buildFootStreet], ["footBridge", buildFootBridge], ["jailCell", buildJailCell]] as const) sets.add(n, (scene, p) => { b(scene, p); });

// the seaside street where houses lean toward whoever they miss (29/12, story "leaning-house")
for (const [n, b] of [["leanStreet", buildLeanStreet], ["leanRoom", buildLeanRoom], ["leanRock", buildLeanRock]] as const) sets.add(n, (scene, p) => { b(scene, p); });
sets.add("empty", () => {}); // nothing but sky: for scenes made only of effects (the open sea)

// the school where your chair grows when somebody is scared of you (29/12, story "tall-chair")
for (const [n, b] of [["chairYard", buildChairYard], ["chairHall", buildChairHall], ["basementHall", buildBasementHall], ["chairGym", buildChairGym]] as const) sets.add(n, (scene, p) => { b(scene, p); });
