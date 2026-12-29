// Data contract for characters (cast.json). Shared by the browser engine and the Node validator.
import { z } from "zod";

const hex = z.string().regex(/^#[0-9a-fA-F]{6}$/, "expected a #rrggbb colour");
export const HAIR_STYLES = ["sidePart", "bob", "long", "ponytail", "tufts", "bun", "curly", "spikyTop", "bald", "beanie", "rainHat", "cap", "pigtails", "afro", "crown",
  // monsters and costumes (10/12, second batch)
  "witchHat", "wolfEars", "horns", "antennae", "mummyWrap", "flatTop", "slickBack", "hood", "spaceHelmet", "pirateHat",
  // anime style (14/12): chunky block hair made for the bigger square head
  "blockSpiky", "blockLong", "blockSwept", "blockFlameHat"] as const;
export const EXTRAS = ["cape", "tail", "wings", "ghost"] as const;

const torso = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal("plain"), color: hex }).strict(),
  z.object({ kind: z.literal("varsity"), color: hex, strip: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("stripes"), color: hex, color2: hex, bands: z.number().int().min(2).max(12).optional() }).strict(),
  z.object({ kind: z.literal("plaid"), color: hex, color2: hex }).strict(),
  z.object({ kind: z.literal("coat"), color: hex, trim: hex }).strict(),
  z.object({ kind: z.literal("suit"), color: hex, shirt: hex, tie: hex }).strict(),
  z.object({ kind: z.literal("hoodie"), color: hex, trim: hex.optional() }).strict(),
  // monsters and costumes (10/12, second batch)
  z.object({ kind: z.literal("vampire"), color: hex, shirt: hex, collar: hex }).strict(),
  z.object({ kind: z.literal("ribs"), color: hex, bone: hex }).strict(),
  z.object({ kind: z.literal("bandage"), color: hex, color2: hex }).strict(),
  z.object({ kind: z.literal("torn"), color: hex, skin: hex }).strict(),
  z.object({ kind: z.literal("fur"), color: hex, color2: hex }).strict(),
  z.object({ kind: z.literal("robe"), color: hex, trim: hex }).strict(),
  z.object({ kind: z.literal("robot"), color: hex, light: hex }).strict(),
  z.object({ kind: z.literal("spacesuit"), color: hex, trim: hex }).strict(),
  z.object({ kind: z.literal("uniform"), color: hex, trim: hex }).strict(),
  z.object({ kind: z.literal("pirate"), color: hex, shirt: hex, belt: hex }).strict(),
]);

export const characterDef = z.object({
  skin: hex,
  hair: z.object({ style: z.enum(HAIR_STYLES), color: hex, /** block styles only: colour of the streaks (the shaded blocks) */ streaks: hex.optional() }).strict(),
  outfit: z.object({
    torso,
    sleeves: z.object({ color: hex, length: z.number().min(0).max(1).optional(), cuff: hex.optional() }).strict().optional(),
    legs: z.object({ color: hex, length: z.number().min(0).max(1).optional(), shoes: hex.optional(), /** the rubber sole, off-white by default (29/12: somebody sitting on something high shows it to the camera) */ sole: hex.optional(), /** no shoes: striped socks up the shin, [colour, stripes] (23/12) */ socks: z.tuple([hex, hex]).optional() }).strict(),
  }).strict(),
  /** 3D add-ons: cape (behind, colour = extraColor), tail, wings (bat wings), ghost (no legs, floats, sheet hem, see-through) */
  extras: z.array(z.enum(EXTRAS)).optional(),
  extraColor: hex.optional(),
  /** "anime" (14/12): a bigger rounded-square head with large anime eyes in `eyeColor`; use the block hair styles with it */
  style: z.enum(["anime"]).optional(),
  eyeColor: hex.optional(),
  lashes: z.boolean().optional(),
  mustache: hex.optional(),
}).strict();

export const castFile = z.record(z.string().regex(/^[a-z][a-zA-Z0-9_]*$/), characterDef);
export type CharacterDef = z.infer<typeof characterDef>;
export type CastFile = z.infer<typeof castFile>;
