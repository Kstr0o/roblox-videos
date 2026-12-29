// Data contract for a video's shots (shots.json). An agent authors this file; it never edits engine code.
// Frames inside a shot are local (0 = the shot's first frame). Camera keys may start before 0 so that a whip-in is
// already moving on the first frame.
import { z } from "zod";
import { castFile } from "./cast";

const v3 = z.tuple([z.number(), z.number(), z.number()]);
const camKey = z.object({ f: z.number(), pos: v3, target: v3, ease: z.string().optional() }).strict();
const shake = z.object({
  f0: z.number(), f1: z.number(), ampDeg: z.tuple([z.number(), z.number()]),
  mode: z.enum(["alt", "random"]).optional(), decay: z.number().optional(), bursts: z.number().optional(),
}).strict();

export const actorSpec = z.object({
  /** key in the cast file */
  character: z.string(),
  pos: z.tuple([z.number(), z.number()]), // x, z on the ground
  yaw: z.number().optional(), // degrees; 0 faces +Z
  /** clips layered in start order: a later clip overrides the channels it animates */
  clips: z.array(z.object({ clip: z.string(), at: z.number() }).strict()).optional(),
  /** face decal swaps: the expression shown from local frame f on */
  faces: z.array(z.object({ f: z.number(), v: z.string() }).strict()).optional(),
  /** travel across the ground: positions at local frames (linear in between). Walk and run clips step in time with the distance covered */
  path: z.array(z.object({ f: z.number(), pos: z.tuple([z.number(), z.number()]) }).strict()).optional(),
  /** local frame ranges in which this character is speaking: the mouth moves */
  talk: z.array(z.tuple([z.number(), z.number()])).optional(),
  /** where the eyes look, as an offset of the pupils (x: + = to the viewer's right, y: + = down; about -0.05..0.05) */
  look: z.tuple([z.number(), z.number()]).optional(),
  /** false = never blink (default: blinks every 2.5 to 4 seconds) */
  blink: z.boolean().optional(),
  contactShadow: z.number().min(0).max(1).optional(),
  /** item carried in the right hand */
  prop: z.enum(["spear", "phone", "gift", "flowers", "letter", "cash"]).optional(),
  propColor: z.string().optional(),
  /** white ring on the ground under the character the narration is about (4NQ1n) */
  ring: z.boolean().optional(),
  /** false = no idle breathing and sway (default on: nobody stands frozen) */
  idle: z.boolean().optional(),
  /** glowing wrist band on the left arm showing a text (a rank and a number); the text shown from local frame f on (14/12) */
  band: z.array(z.object({ f: z.number(), text: z.string() }).strict()).optional(),
  bandColor: z.string().optional(),
  /** round badge with a letter on the right upper arm (14/12) */
  badge: z.string().optional(),
  badgeColor: z.string().optional(),
  /** coloured light wrapping the character (a power aura): strength 0..1 from local frame f on (14/12) */
  glow: z.array(z.object({ f: z.number(), v: z.number() }).strict()).optional(),
  glowColor: z.string().optional(),
  /** light running inside the arms (24/12): v = strength 0..2, up = how far it has climbed from the hands (0) to the shoulders (1) */
  arms: z.array(z.object({ f: z.number(), v: z.number(), up: z.number().optional() }).strict()).min(1).optional(),
  armsColors: z.array(z.string()).min(1).optional(),
  /** size of the character over the shot: 1 = normal, linear between local frames (22/12: somebody who grows) */
  scale: z.array(z.object({ f: z.number(), v: z.number().positive() }).strict()).min(1).optional(),
  /** height of the feet above the ground over the shot, with the body's pitch and roll in degrees (29/12: on a chair, on somebody's back, on a walking house) */
  lift: z.array(z.object({ f: z.number(), y: z.number(), pitch: z.number().optional(), roll: z.number().optional() }).strict()).min(1).optional(),
}).strict();

export const shotSpec = z.object({
  id: z.string(),
  frames: z.number().int().positive(),
  set: z.string(),
  setParams: z.record(z.unknown()).optional(),
  look: z.string(),
  actors: z.array(actorSpec),
  camera: z.object({ fov: z.number().min(10).max(100).optional(), keys: z.array(camKey).min(1), shake: z.array(shake).optional(), roll: z.number().optional(), /** roll at the last key (29/12) */ rollTo: z.number().optional() }).strict(),
  /** where the sun's shadow box sits and how wide it is (studs). Default: around the first actor, 14 studs */
  shadow: z.object({ focus: v3, extent: z.number().positive() }).strict().optional(),
  /** effects: { type: "embers" | "flame" | "fireballs" | "rain" | "steam" | "water", ...parameters } */
  vfx: z.array(z.object({ type: z.string() }).passthrough()).optional(),
  crowds: z.array(z.object({
    palette: z.enum(["fire", "water"]), count: z.number().int().min(1).max(2000), area: z.tuple([z.number(), z.number(), z.number(), z.number()]),
    facing: z.number().optional(), cheer: z.number().min(0).max(1).optional(), spears: z.number().min(0).max(1).optional(), seed: z.number().optional(),
    mood: z.string().optional(), walk: z.number().min(0).max(1).optional(), walkDir: z.number().optional(), bothWays: z.boolean().optional(), speed: z.number().optional(), run: z.boolean().optional(),
    /** stands (14/12): height of the ground at the area's front edge (z1) and back edge (z0); members stand on the slope */
    slope: z.tuple([z.number(), z.number()]).optional(), shirts: z.array(z.string()).optional(), y: z.number().optional(), rise: z.tuple([z.number(), z.number()]).optional(),
    drop: z.object({ f: z.tuple([z.number(), z.number()]), from: z.tuple([z.number(), z.number()]).optional() }).strict().optional(), sit: z.boolean().optional(), asleep: z.boolean().optional(),
  }).strict()).optional(),
  /** per-shot overrides of the look preset (merged per top-level key: sky, fog, lights, post) */
  lookOverrides: z.record(z.unknown()).optional(),
  /** "auto" (default) blurs frames where the camera turns or travels fast; "off"; or explicit local frame ranges */
  motionBlur: z.union([z.literal("auto"), z.literal("off"), z.array(z.tuple([z.number(), z.number()]))]).optional(),
  /** local frame shown on the shot's first frame (default 0). Storyboards use it to show one chosen frame per shot */
  startAt: z.number().optional(),
  /** quick zoom-ins on action words: local frames where the field of view snaps about 12 % tighter and eases back */
  punch: z.array(z.number()).optional(),
}).strict();

export const shotsFile = z.object({ fps: z.literal(30), width: z.number().int(), height: z.number().int(), shots: z.array(shotSpec).min(1),
  /** the characters of this video (same format as cast.json); optional */
  cast: castFile.optional() }).strict();
export type ShotSpec = z.infer<typeof shotSpec>;
export type ShotsFile = z.infer<typeof shotsFile>;
