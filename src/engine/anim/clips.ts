// Animation clips as keyframe data (degrees, frames at 30 fps) and a seekable evaluator.
// Conventions: shoulderPitch 0 = arm down, 90 = forward, 180 = up; shoulderRoll 0 = against body, 90 = straight out;
// hipPitch + = leg forward; headYaw + = to the left of the character; headPitch + = down; torsoPitch + = lean forward.
// Timings measured on the reference (reconstruction report D, section 8); rig-space angles are estimates.
import { evalTrack, Key } from "../core/ease";
import { Registry } from "../core/registry";

export type Pose = Record<string, number>;
export type Clip = { loop?: boolean; period?: number; tracks: Record<string, Key[]> };

export const clips = new Registry<Clip>("clip");
const both = (name: string, keys: Key[]) => ({ ["L." + name]: keys, ["R." + name]: keys });

clips.add("rest", { tracks: {} });
clips.add("shrugOut", { tracks: both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 40, ease: "backOut" }, { f: 3, v: 42 }, { f: 15, v: 35, ease: "settle" }]) });
clips.add("wave", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 165, ease: "snap" }, { f: 26, v: 165 }, { f: 28, v: 0, ease: "snap" }],
    "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 72, ease: "snap" }, { f: 8.75, v: 24, ease: "sine" }, { f: 14.5, v: 72, ease: "sine" }, { f: 20.25, v: 24, ease: "sine" }, { f: 26, v: 72, ease: "sine" }, { f: 28, v: 0, ease: "snap" }],
  },
});
clips.add("handUpQuick", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 2, v: 120, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 2, v: 15, ease: "snap" }] } });
// 17/12: the same with the LEFT hand, for whoever stands on the left of a high five (the right hand went between the camera and the face)
clips.add("handUpQuickL", { tracks: { "L.shoulderPitch": [{ f: 0, v: 0 }, { f: 2, v: 120, ease: "snap" }], "L.shoulderRoll": [{ f: 0, v: 0 }, { f: 2, v: 15, ease: "snap" }] } });
clips.add("pointUp", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 2, v: 135, ease: "snap" }, { f: 3, v: 145, ease: "backOut" }, { f: 5, v: 140 }, { f: 18, v: 140 }, { f: 20, v: 0, ease: "snap" }],
    "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 20, ease: "snap" }, { f: 18, v: 20 }, { f: 20, v: 0, ease: "snap" }],
  },
});
clips.add("armsUp", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 2, v: 160, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 20, ease: "snap" }]) } });
clips.add("castForward", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 7, v: 95, ease: "snap" }, { f: 9, v: 90 }], torsoPitch: [{ f: 0, v: 0 }, { f: 9, v: 0 }, { f: 11, v: -10, ease: "snap" }] } });
clips.add("castUpBoth", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 4, v: 150, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 4, v: 25, ease: "snap" }]) } });
clips.add("reachForward", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 62, ease: "snap" }] } }); // arm held forward and down, as in S24
clips.add("presentPlate", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 14, v: 80, ease: "smooth" }] } });
clips.add("cheerLoop", {
  loop: true, period: 12,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 150 }, { f: 6, v: 175, ease: "sine" }, { f: 12, v: 150, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 175 }, { f: 6, v: 150, ease: "sine" }, { f: 12, v: 175, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 20 }]),
    rootY: [{ f: 0, v: 0 }, { f: 3, v: 0.15, ease: "sine" }, { f: 6, v: 0, ease: "sine" }, { f: 9, v: 0.15, ease: "sine" }, { f: 12, v: 0, ease: "sine" }],
  },
});
clips.add("walk", {
  loop: true, period: 20,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: -30 }, { f: 10, v: 30, ease: "sine" }, { f: 20, v: -30, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 30 }, { f: 10, v: -30, ease: "sine" }, { f: 20, v: 30, ease: "sine" }],
    "L.hipPitch": [{ f: 0, v: 35 }, { f: 10, v: -35, ease: "sine" }, { f: 20, v: 35, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -35 }, { f: 10, v: 35, ease: "sine" }, { f: 20, v: -35, ease: "sine" }],
  },
});
clips.add("runLeaning", {
  loop: true, period: 14,
  tracks: {
    torsoPitch: [{ f: 0, v: 28 }], ...both("shoulderPitch", [{ f: 0, v: -40 }]), headPitch: [{ f: 0, v: -25 }],
    "L.hipPitch": [{ f: 0, v: 55 }, { f: 7, v: -55, ease: "sine" }, { f: 14, v: 55, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -55 }, { f: 7, v: 55, ease: "sine" }, { f: 14, v: -55, ease: "sine" }],
  },
});

// library poses (10/12), mostly for the narrator Pip. Same style: 2 to 4 frames to the pose, then held.
// shoulderYaw + swings a raised arm toward the body's centre line (crossed arms, hand to the face).
const hold = (tracks: Record<string, number>, n = 3, e: Key["ease"] = "backOut") =>
  Object.fromEntries(Object.entries(tracks).map(([k, v]) => [k, [{ f: 0, v: 0 }, { f: n, v, ease: e }]])) as Record<string, Key[]>;
clips.add("armsCrossed", { tracks: hold({ "L.shoulderPitch": 72, "R.shoulderPitch": 82, "L.shoulderYaw": 58, "R.shoulderYaw": 58, headPitch: -6 }) });
clips.add("facepalm", { tracks: hold({ "R.shoulderPitch": 152, "R.shoulderYaw": 34, headPitch: 18, headYaw: -8 }, 4) });
clips.add("thinking", { tracks: hold({ "R.shoulderPitch": 100, "R.shoulderYaw": 52, headRoll: -9, headYaw: 12 }, 4, "smooth") });
clips.add("shyBehind", { tracks: hold({ "L.shoulderPitch": -24, "R.shoulderPitch": -24, headPitch: 14, headYaw: 14 }, 4, "smooth") });
clips.add("sit", { tracks: hold({ "L.hipPitch": 90, "R.hipPitch": 90, "L.shoulderPitch": 22, "R.shoulderPitch": 22 }, 2, "snap") }); // on a seat 1.5 high
clips.add("sitFloor", { tracks: hold({ "L.hipPitch": 90, "R.hipPitch": 90, "L.shoulderPitch": 16, "R.shoulderPitch": 16, rootY: -1.5 }, 2, "snap") });
clips.add("sadSlump", { tracks: hold({ headPitch: 28, torsoPitch: 6, "L.shoulderPitch": 8, "R.shoulderPitch": 8 }, 8, "smooth") });
clips.add("hugOpen", { tracks: hold({ "L.shoulderPitch": 86, "R.shoulderPitch": 86, "L.shoulderRoll": 42, "R.shoulderRoll": 42 }) });
clips.add("hug", { tracks: hold({ "L.shoulderPitch": 84, "R.shoulderPitch": 88, "L.shoulderYaw": 38, "R.shoulderYaw": 38, headYaw: 15 }, 4, "smooth") });
clips.add("pointYou", { tracks: hold({ "R.shoulderPitch": 92, headPitch: -4 }, 2, "snap") });
clips.add("pointSide", { tracks: hold({ "R.shoulderRoll": 88, headYaw: -35 }, 2, "snap") });
clips.add("cryHands", { tracks: hold({ "L.shoulderPitch": 148, "R.shoulderPitch": 148, "L.shoulderYaw": 40, "R.shoulderYaw": 40, headPitch: 20 }, 4) });
clips.add("cower", { tracks: hold({ "L.shoulderPitch": 122, "R.shoulderPitch": 128, "L.shoulderYaw": 26, "R.shoulderYaw": 30, torsoPitch: -6, headPitch: 12 }, 2, "snap") });
clips.add("jumpJoy", {
  tracks: {
    rootY: [{ f: 0, v: 0 }, { f: 3, v: -0.3, ease: "smooth" }, { f: 9, v: 1.9, ease: "easeOutQuad" }, { f: 15, v: 0, ease: "easeInQuad" }, { f: 18, v: -0.2, ease: "smooth" }, { f: 21, v: 0, ease: "smooth" }],
    ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 5, v: 165, ease: "snap" }, { f: 22, v: 165 }]),
    ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 5, v: 22, ease: "snap" }]),
    ...both("hipPitch", [{ f: 4, v: 0 }, { f: 9, v: 18, ease: "smooth" }, { f: 15, v: 0, ease: "smooth" }]),
  },
});
clips.add("danceLoop", {
  loop: true, period: 16,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 160 }, { f: 4, v: 160 }, { f: 6, v: 40, ease: "snap" }, { f: 12, v: 40 }, { f: 14, v: 160, ease: "snap" }, { f: 16, v: 160 }],
    "R.shoulderPitch": [{ f: 0, v: 40 }, { f: 4, v: 40 }, { f: 6, v: 160, ease: "snap" }, { f: 12, v: 160 }, { f: 14, v: 40, ease: "snap" }, { f: 16, v: 40 }],
    ...both("shoulderRoll", [{ f: 0, v: 25 }]),
    headRoll: [{ f: 0, v: 10 }, { f: 8, v: -10, ease: "sine" }, { f: 16, v: 10, ease: "sine" }],
    rootY: [{ f: 0, v: 0 }, { f: 4, v: 0.35, ease: "sine" }, { f: 8, v: 0, ease: "sine" }, { f: 12, v: 0.35, ease: "sine" }, { f: 16, v: 0, ease: "sine" }],
    "L.hipPitch": [{ f: 0, v: 0 }, { f: 4, v: 25, ease: "sine" }, { f: 8, v: 0, ease: "sine" }, { f: 16, v: 0 }],
    "R.hipPitch": [{ f: 0, v: 0 }, { f: 8, v: 0 }, { f: 12, v: 25, ease: "sine" }, { f: 16, v: 0, ease: "sine" }],
  },
});
clips.add("clapLoop", {
  loop: true, period: 8,
  tracks: {
    ...both("shoulderPitch", [{ f: 0, v: 80 }]),
    ...both("shoulderYaw", [{ f: 0, v: 18 }, { f: 4, v: 44, ease: "snap" }, { f: 8, v: 18, ease: "smooth" }]),
  },
});

/** pose of a clip at local frame f (frames since the clip started). Pure and seekable. */
export const evalClip = (id: string, f: number): Pose => {
  const c = clips.get(id);
  const lf = c.loop && c.period ? ((f % c.period) + c.period) % c.period : f;
  const pose: Pose = {};
  for (const [name, keys] of Object.entries(c.tracks)) pose[name] = evalTrack(keys, lf);
  return pose;
};
// academy (14/12)
/** left forearm lifted across the chest so the wrist band faces the camera */
clips.add("showBand", { tracks: { "L.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 78, ease: "snap" }], "L.shoulderYaw": [{ f: 0, v: 0 }, { f: 3, v: 38, ease: "snap" }], headPitch: [{ f: 0, v: 0 }, { f: 4, v: 10, ease: "snap" }] } });
/** thrown backwards by a hit: arms fly up, body leans back */
clips.add("knockback", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 2, v: 120, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 35, ease: "snap" }]), torsoPitch: [{ f: 0, v: 0 }, { f: 2, v: -28, ease: "snap" }], "L.hipPitch": [{ f: 0, v: 0 }, { f: 2, v: 35, ease: "snap" }], "R.hipPitch": [{ f: 0, v: 0 }, { f: 2, v: 20, ease: "snap" }], rootY: [{ f: 0, v: 0 }, { f: 3, v: 0.8, ease: "snap" }] } });
/** hands trembling in front of the body */
clips.add("shakeHands", { loop: true, period: 4, tracks: { "L.shoulderPitch": [{ f: 0, v: 58 }, { f: 2, v: 63 }, { f: 4, v: 58 }], "R.shoulderPitch": [{ f: 0, v: 62 }, { f: 2, v: 57 }, { f: 4, v: 62 }], "L.shoulderYaw": [{ f: 0, v: 14 }, { f: 4, v: 14 }], "R.shoulderYaw": [{ f: 0, v: 14 }, { f: 4, v: 14 }] } });
