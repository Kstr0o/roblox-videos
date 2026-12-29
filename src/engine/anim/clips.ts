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
    twist: [{ f: 0, v: -7 }, { f: 10, v: 7, ease: "sine" }, { f: 20, v: -7, ease: "sine" }], side: [{ f: 0, v: 0 }, { f: 5, v: 2.5, ease: "sine" }, { f: 15, v: -2.5, ease: "sine" }, { f: 20, v: 0, ease: "sine" }],
    rootY: [{ f: 0, v: -0.1 }, { f: 5, v: 0.06, ease: "sine" }, { f: 10, v: -0.1, ease: "sine" }, { f: 15, v: 0.06, ease: "sine" }, { f: 20, v: -0.1, ease: "sine" }],
  },
});
clips.add("runLeaning", {
  loop: true, period: 14,
  tracks: {
    torsoPitch: [{ f: 0, v: 28 }], ...both("shoulderPitch", [{ f: 0, v: -40 }]), headPitch: [{ f: 0, v: -25 }],
    "L.hipPitch": [{ f: 0, v: 55 }, { f: 7, v: -55, ease: "sine" }, { f: 14, v: 55, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -55 }, { f: 7, v: 55, ease: "sine" }, { f: 14, v: -55, ease: "sine" }],
    twist: [{ f: 0, v: -9 }, { f: 7, v: 9, ease: "sine" }, { f: 14, v: -9, ease: "sine" }],
    rootY: [{ f: 0, v: -0.16 }, { f: 3.5, v: 0.24, ease: "easeOutQuad" }, { f: 7, v: -0.16, ease: "easeInQuad" }, { f: 10.5, v: 0.24, ease: "easeOutQuad" }, { f: 14, v: -0.16, ease: "easeInQuad" }],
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

// 23/12: poses that act. Each one gathers first, hits, overshoots and settles; the waist, a twist and the head do as much as the arms.
const act = (tracks: Record<string, [number, number, string?][]>): Clip => ({ tracks: Object.fromEntries(Object.entries(tracks).flatMap(([k, v]) => { const keys: Key[] = v.map(([f, x, e]) => ({ f, v: x, ease: e ?? "smooth" })); return k.startsWith("*") ? Object.entries(both(k.slice(1), keys)) : [[k, keys]]; })) });
/** winds up and throws with both hands over the head: ready at 10, lets go at 14 */
clips.add("throwUp", act({ "*shoulderPitch": [[0, 0], [8, 48], [11, 52], [14, 178, "snap"], [17, 192], [30, 165]], "*shoulderRoll": [[0, 0], [8, 10], [14, 14, "snap"], [30, 22]], "*shoulderYaw": [[0, 0], [8, 16], [14, 4, "snap"]], bend: [[0, 0], [9, 34], [11, 36], [14, -14, "snap"], [18, -18], [30, -6]], headPitch: [[0, 0], [9, 8], [14, -34, "snap"], [30, -30]], rootY: [[0, 0], [9, -0.32], [11, -0.34], [15, 0.55, "easeOutQuad"], [21, 0, "easeInQuad"], [24, -0.08], [28, 0]], "*hipPitch": [[0, 0], [9, 0], [15, -10], [21, 0]], stretch: [[0, 0], [10, -0.09], [14, 0.1, "snap"], [21, -0.05], [27, 0]] }));
/** bends down to look under something */
clips.add("peekLow", act({ bend: [[0, 0], [3, -5], [10, 72, "backOut"], [14, 68]], headPitch: [[0, 0], [10, -46], [14, -44]], headRoll: [[0, 0], [10, 14], [16, 10]], "*shoulderPitch": [[0, 0], [9, 62], [13, 56]], "*shoulderRoll": [[0, 0], [9, 16]], rootY: [[0, 0], [10, -0.18]], rootZ: [[0, 0], [10, -0.7]] }));
/** jumps back in surprise, lands on wide feet, stays tense */
clips.add("startle", act({ rootY: [[0, 0], [2, -0.12], [6, 0.85, "easeOutQuad"], [11, 0, "easeInQuad"], [13, -0.14], [17, 0]], rootZ: [[0, 0], [2, 0], [11, -1.1]], bend: [[0, 0], [2, 10], [6, -20, "snap"], [16, -8]], "*shoulderPitch": [[0, 0], [5, 74, "snap"], [16, 54]], "*shoulderRoll": [[0, 0], [5, 44, "snap"], [16, 26]], "*shoulderYaw": [[0, 0], [16, 14]], headPitch: [[0, 0], [5, -10, "snap"], [16, 0]], stretch: [[0, 0], [2, -0.1], [6, 0.12, "snap"], [12, -0.09], [18, 0]] }));
/** arms wrapped round the body, shoulders up, trembling with cold */
clips.add("freezing", { loop: true, period: 4, tracks: { ...both("shoulderPitch", [{ f: 0, v: 52 }, { f: 2, v: 55 }, { f: 4, v: 52 }]), ...both("shoulderYaw", [{ f: 0, v: 56 }]), bend: [{ f: 0, v: 11 }], headPitch: [{ f: 0, v: 9 }, { f: 2, v: 10.5 }, { f: 4, v: 9 }], rootX: [{ f: 0, v: -0.025 }, { f: 2, v: 0.025 }, { f: 4, v: -0.025 }], headRoll: [{ f: 0, v: -1.5 }, { f: 2, v: 1.5 }, { f: 4, v: -1.5 }] } });
/** hands round the mouth, chest out: a shout that carries */
clips.add("shoutFar", act({ "*shoulderPitch": [[0, 0], [4, 96], [7, 122, "backOut"], [30, 122]], "*shoulderYaw": [[0, 0], [5, 26], [30, 26]], "*shoulderRoll": [[0, 0], [7, 8]], bend: [[0, 0], [4, -14], [8, 15, "snap"], [12, 11]], headPitch: [[0, 0], [4, -14], [8, -6, "snap"]], stretch: [[0, 0], [4, 0.05], [8, -0.03, "snap"], [13, 0]] }));
/** chest out, fists on the hips, chin up */
clips.add("heroStance", act({ "*shoulderPitch": [[0, 0], [5, -8], [9, -14]], "*shoulderRoll": [[0, 0], [3, 8], [8, 40, "backOut"]], "*shoulderYaw": [[0, 0], [8, 12]], bend: [[0, 0], [3, 8], [8, -9, "backOut"], [12, -7]], headPitch: [[0, 0], [3, 8], [9, -9, "backOut"]], stretch: [[0, 0], [3, -0.05], [8, 0.05, "snap"], [13, 0]] }));
/** head goes back slowly to look at something enormous; the arms drop open, one step back */
clips.add("lookUpAwe", act({ headPitch: [[0, 0], [4, 5], [20, -40], [26, -38]], bend: [[0, 0], [20, -13]], "*shoulderRoll": [[0, 0], [16, 16]], "*shoulderPitch": [[0, 0], [16, -10]], rootZ: [[0, 0], [8, 0], [20, -0.6]], "R.hipPitch": [[0, 0], [10, 0], [15, 18], [20, 0]], rootY: [[0, 0], [10, 0], [15, 0.08], [20, 0]] }));
/** arms thrown out, chest forward: stands between the danger and somebody */
clips.add("shield", act({ "*shoulderRoll": [[0, 0], [3, -4], [7, 88, "backOut"], [30, 85]], "*shoulderPitch": [[0, 0], [7, 6]], bend: [[0, 0], [3, 9], [7, -7, "snap"]], headPitch: [[0, 0], [7, -7, "snap"]], "L.hipPitch": [[0, 0], [7, 14]], "R.hipPitch": [[0, 0], [7, -14]], rootY: [[0, 0], [7, -0.07]], stretch: [[0, 0], [3, -0.06], [7, 0.05, "snap"], [12, 0]] }));
/** a doorbell or a door hit again and again with the right fist */
clips.add("bangDoor", { loop: true, period: 7, tracks: { "R.shoulderPitch": [{ f: 0, v: 122 }, { f: 3, v: 82, ease: "easeInQuad" }, { f: 7, v: 122, ease: "smooth" }], "R.shoulderYaw": [{ f: 0, v: 14 }], bend: [{ f: 0, v: 2 }, { f: 3, v: 13, ease: "easeInQuad" }, { f: 7, v: 2, ease: "smooth" }], twist: [{ f: 0, v: -14 }, { f: 3, v: 10, ease: "easeInQuad" }, { f: 7, v: -14, ease: "smooth" }], "L.shoulderPitch": [{ f: 0, v: -18 }], "L.shoulderRoll": [{ f: 0, v: 14 }] } });
/** one single clap with all the body: the hands meet at 9 */
clips.add("oneClap", act({ "*shoulderPitch": [[0, 0], [6, 70], [9, 62], [40, 58]], "*shoulderRoll": [[0, 0], [5, 34], [6, 34], [9, 0, "easeInQuad"]], "*shoulderYaw": [[0, 0], [6, -6], [9, 47, "easeInQuad"], [40, 46]], bend: [[0, 0], [6, -9], [9, 7, "snap"], [14, 3]], headPitch: [[0, 0], [6, -8], [9, -2, "snap"]], stretch: [[0, 0], [6, 0.04], [9, -0.06, "snap"], [14, 0]] }));
/** jumping and clapping without stopping */
clips.add("ovation", { loop: true, period: 14, tracks: { ...both("shoulderPitch", [{ f: 0, v: 128 }, { f: 7, v: 150, ease: "sine" }, { f: 14, v: 128, ease: "sine" }]), ...both("shoulderYaw", [{ f: 0, v: 8 }, { f: 3.5, v: 42, ease: "snap" }, { f: 7, v: 8 }, { f: 10.5, v: 42, ease: "snap" }, { f: 14, v: 8 }]), rootY: [{ f: 0, v: -0.08 }, { f: 7, v: 0.75, ease: "easeOutQuad" }, { f: 14, v: -0.08, ease: "easeInQuad" }], stretch: [{ f: 0, v: -0.07 }, { f: 3, v: 0.06, ease: "smooth" }, { f: 9, v: 0.02 }, { f: 14, v: -0.07, ease: "easeInQuad" }], bend: [{ f: 0, v: 6 }, { f: 7, v: -10, ease: "sine" }, { f: 14, v: 6, ease: "sine" }], headPitch: [{ f: 0, v: -6 }, { f: 7, v: -18, ease: "sine" }, { f: 14, v: -6, ease: "sine" }] } });
/** a big belly laugh */
clips.add("laughHard", { loop: true, period: 10, tracks: { bend: [{ f: 0, v: -6 }, { f: 5, v: 15, ease: "sine" }, { f: 10, v: -6, ease: "sine" }], headPitch: [{ f: 0, v: -20 }, { f: 5, v: -6, ease: "sine" }, { f: 10, v: -20, ease: "sine" }], ...both("shoulderPitch", [{ f: 0, v: 40 }, { f: 5, v: 52, ease: "sine" }, { f: 10, v: 40, ease: "sine" }]), ...both("shoulderYaw", [{ f: 0, v: 44 }]), rootY: [{ f: 0, v: 0 }, { f: 5, v: 0.09, ease: "sine" }, { f: 10, v: 0, ease: "sine" }], stretch: [{ f: 0, v: 0.02 }, { f: 5, v: -0.03, ease: "sine" }, { f: 10, v: 0.02, ease: "sine" }] } });
/** both arms carry something round against the chest */
clips.add("carry", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 5, v: 64, ease: "backOut" }]), ...both("shoulderYaw", [{ f: 0, v: 0 }, { f: 5, v: 20, ease: "smooth" }]), bend: [{ f: 0, v: 0 }, { f: 5, v: -8, ease: "smooth" }] } });

/** on hands and knees, cheek almost on the floor: looks under a bed (the head ends about 2.6 studs in front, at y 1) */
clips.add("lookUnder", act({ rootY: [[0, 0], [4, 0.1], [10, -1.62, "easeInQuad"], [13, -1.5], [16, -1.56]], "*hipPitch": [[0, 0], [10, -86, "easeInQuad"]], bend: [[0, 0], [4, 14], [11, 84, "easeInQuad"], [15, 80]], headPitch: [[0, 0], [11, -58], [15, -62]], headRoll: [[0, 0], [12, 12], [18, 9]], "*shoulderPitch": [[0, 0], [10, 84], [14, 80]], "*shoulderRoll": [[0, 0], [10, 14]] }));
/** a yell with all the body: arms thrown back, chest and chin forward */
clips.add("yell", act({ bend: [[0, 0], [4, -16], [7, 22, "snap"], [30, 18]], headPitch: [[0, 0], [4, -4], [7, -24, "snap"], [30, -20]], "*shoulderPitch": [[0, 0], [4, 20], [7, -46, "snap"], [30, -40]], "*shoulderRoll": [[0, 0], [7, 24, "snap"], [30, 20]], rootY: [[0, 0], [4, 0.05], [7, -0.1, "snap"]], stretch: [[0, 0], [4, 0.05], [7, -0.04, "snap"], [12, 0]] }));
/** strong claps in front of the chest that never hide the face */
clips.add("clapHard", { loop: true, period: 9, tracks: { ...both("shoulderPitch", [{ f: 0, v: 56 }, { f: 4, v: 62, ease: "smooth" }, { f: 9, v: 56, ease: "smooth" }]), ...both("shoulderYaw", [{ f: 0, v: 14 }, { f: 4, v: 48, ease: "easeInQuad" }, { f: 9, v: 14, ease: "smooth" }]), bend: [{ f: 0, v: -5 }, { f: 4, v: 5, ease: "easeInQuad" }, { f: 9, v: -5, ease: "smooth" }], rootY: [{ f: 0, v: 0.06 }, { f: 4, v: -0.05, ease: "easeInQuad" }, { f: 9, v: 0.06, ease: "smooth" }], headPitch: [{ f: 0, v: -7 }, { f: 4, v: -1, ease: "easeInQuad" }, { f: 9, v: -7, ease: "smooth" }] } });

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

// 24/12, the town that throws. The hit or the release always falls on the frame named in the comment.
/** both hands forward for something that comes fast: it lands on frame 3 and pushes the body back */
clips.add("catchBoth", act({ "*shoulderPitch": [[0, 40], [2, 92, "snap"], [3, 90], [6, 66, "snap"], [16, 78]], "*shoulderYaw": [[0, 10], [2, 24, "snap"], [16, 22]], bend: [[0, 4], [2, 10], [3, 8], [6, -13, "snap"], [16, 5]], headPitch: [[0, 0], [3, 2], [6, 13, "snap"], [16, 5]], rootZ: [[0, 0], [3, 0], [7, -0.75, "easeOutQuad"], [30, -0.8]], "L.hipPitch": [[0, 10], [6, 26, "snap"], [16, 18]], "R.hipPitch": [[0, -14], [6, -26, "snap"], [16, -20]], rootY: [[0, -0.05], [6, -0.17], [16, -0.1]], stretch: [[0, 0], [3, 0.03], [6, -0.07, "snap"], [14, 0]] }));
/** one hand out to the side without looking (lands on frame 3): the left one or the right one */
for (const [n, s, k] of [["catchLeft", "L", 1], ["catchRight", "R", -1]] as const) clips.add(n, act({ [`${s}.shoulderPitch`]: [[0, 20], [2, 88, "snap"], [3, 86], [6, 78, "snap"], [14, 82]], [`${s}.shoulderYaw`]: [[0, 0], [2, -66, "snap"], [14, -62]], side: [[0, 0], [3, -3 * k], [6, 6 * k, "snap"], [14, 2 * k]], headYaw: [[0, 0], [14, -8 * k]], rootX: [[0, 0], [3, 0], [6, -0.14 * k, "snap"], [14, -0.1 * k]] }));
/** arms straight up under something huge that comes down (it lands on frame 6): the body sinks, shakes and holds */
{ const tr = (a: number, v: number) => Array.from({ length: 80 }, (_, i) => [12 + i * 2, v + (i % 2 ? a : -a) * (0.6 + 0.4 * Math.sin(i * 1.7))] as [number, number]);
  clips.add("holdUp", act({ "*shoulderPitch": [[0, 150], [4, 176, "snap"], [6, 176], [10, 166, "snap"], ...tr(1.2, 168)], "*shoulderRoll": [[0, 10], [4, 12], [10, 17, "snap"], ...tr(0.5, 16)], headPitch: [[0, -26], [6, -28], [10, -4, "snap"], ...tr(1.2, -12)], bend: [[0, -6], [6, -8], [10, 7, "snap"], ...tr(0.9, 3)], rootY: [[0, 0], [6, 0.05], [10, -0.34, "snap"], ...tr(0.015, -0.24)], stretch: [[0, 0.03], [6, 0.05], [10, -0.14, "snap"], [18, -0.05]], "L.hipPitch": [[0, 6], [10, 24, "snap"], [20, 20]], "R.hipPitch": [[0, -6], [10, -24, "snap"], [20, -20]] })); }
/** what was held over the head goes back and then flies forward with the whole body: leaves on frame 16 */
clips.add("heave", act({ "*shoulderPitch": [[0, 168], [10, 196], [13, 200], [16, 104, "snap"], [20, 58], [36, 66]], "*shoulderRoll": [[0, 16], [10, 14], [16, 9, "snap"], [36, 16]], bend: [[0, 3], [10, -24], [13, -27], [16, 26, "snap"], [20, 44], [36, 30]], headPitch: [[0, -12], [10, -20], [16, -16, "snap"], [20, -34], [36, -26]], rootY: [[0, -0.24], [10, -0.4], [13, -0.42], [16, 0.42, "snap"], [22, 0, "easeInQuad"], [25, -0.12], [32, 0]], rootZ: [[0, 0], [10, -0.7], [16, 0.7, "snap"], [22, 1.5], [36, 1.5]], "L.hipPitch": [[0, 20], [10, 40], [16, 8, "snap"], [22, 32]], "R.hipPitch": [[0, -20], [10, -8], [16, -34, "snap"], [22, -26]], stretch: [[0, -0.05], [12, -0.12], [16, 0.14, "snap"], [22, -0.08], [30, 0]] }));
/** a pitcher's throw with the right arm: winds up, leaves the hand on frame 12 */
clips.add("pitch", act({ "R.shoulderPitch": [[0, 20], [6, 150], [9, 214], [12, 96, "snap"], [15, 42], [28, 24]], "R.shoulderRoll": [[0, 4], [9, 24], [12, 8, "snap"], [28, 6]], "R.shoulderYaw": [[0, 0], [9, -24], [12, 10, "snap"], [16, 36], [28, 12]], "L.shoulderPitch": [[0, 0], [7, 74], [12, 26, "snap"], [16, -26], [28, -8]], "L.shoulderRoll": [[0, 0], [7, 14], [28, 10]], twist: [[0, 0], [8, -36], [12, 24, "snap"], [16, 36], [28, 14]], bend: [[0, 0], [8, -11], [12, 14, "snap"], [16, 27], [28, 10]], headPitch: [[0, 0], [8, 2], [16, -14], [28, -4]], "L.hipPitch": [[0, 0], [6, 46], [11, 24], [28, 14]], "R.hipPitch": [[0, 0], [11, -20, "snap"], [16, -34], [28, -12]], rootZ: [[0, 0], [6, -0.15], [12, 0.55, "snap"], [28, 0.6]], rootY: [[0, 0], [6, 0.05], [12, -0.12, "snap"], [28, -0.05]], stretch: [[0, 0], [7, -0.04], [12, 0.07, "snap"], [18, 0]] }));
/** looks at the open palms held in front of the chest */
clips.add("lookHands", act({ "*shoulderPitch": [[0, 0], [8, 62, "backOut"], [20, 58]], "*shoulderYaw": [[0, 0], [8, 10]], headPitch: [[0, 0], [10, 27], [30, 24]], bend: [[0, 0], [10, 7]] }));

// 24/12, the boy who yawns. In every yawn the mouth is widest on the frame named in the comment.
/** a whole-body yawn: gathers, the arms open up in a long stretch, holds with a tremble (widest at 12) and drops */
clips.add("yawnStretch", act({ "*shoulderPitch": [[0, 0], [5, 40], [12, 158, "smooth"], [22, 166], [30, 150], [38, 12], [44, 0]], "*shoulderRoll": [[0, 0], [5, 26], [12, 44], [22, 50], [30, 40], [38, 8], [44, 0]], "*shoulderYaw": [[0, 0], [5, 30], [12, -8], [30, -6], [40, 0]], bend: [[0, 0], [4, 7], [12, -11], [22, -14], [30, -10], [38, 7], [46, 2]], headPitch: [[0, 0], [4, 8], [12, -13], [22, -17], [30, -12], [38, 9], [46, 3]], headRoll: [[0, 0], [12, 5], [24, -4], [38, 0]], stretch: [[0, 0], [4, -0.04], [12, 0.07], [22, 0.085], [30, 0.05], [38, -0.05], [46, 0]], rootY: [[0, 0], [12, 0.05], [24, 0.07], [36, -0.04], [44, 0]] }));
/** a yawn towards somebody: chin up, one hand that arrives late and never hides the mouth (widest at 9) */
clips.add("yawnAt", act({ headPitch: [[0, 0], [3, 7], [9, -15], [20, -18], [28, 3], [34, 0]], bend: [[0, 0], [3, 6], [9, -8], [20, -10], [28, 5], [34, 0]], "R.shoulderPitch": [[0, 0], [6, 20], [14, 104], [22, 108], [30, 20], [36, 0]], "R.shoulderYaw": [[0, 0], [14, -14], [22, -12], [32, 0]], "R.shoulderRoll": [[0, 0], [14, 12], [30, 0]], "L.shoulderRoll": [[0, 0], [10, 16], [24, 18], [34, 0]], stretch: [[0, 0], [3, -0.04], [10, 0.06], [20, 0.06], [28, -0.03], [34, 0]] }));
/** lips shut, shoulders up, the whole body fighting it; trembles without stopping */
clips.add("holdYawn", { loop: true, period: 6, tracks: { ...both("shoulderPitch", [{ f: 0, v: 34 }, { f: 3, v: 39 }, { f: 6, v: 34 }]), ...both("shoulderYaw", [{ f: 0, v: 22 }]), ...both("shoulderRoll", [{ f: 0, v: 16 }]), bend: [{ f: 0, v: 7 }, { f: 3, v: 9 }, { f: 6, v: 7 }], headPitch: [{ f: 0, v: 10 }, { f: 3, v: 13 }, { f: 6, v: 10 }], rootX: [{ f: 0, v: -0.02 }, { f: 3, v: 0.02 }, { f: 6, v: -0.02 }], stretch: [{ f: 0, v: -0.03 }, { f: 3, v: -0.05 }, { f: 6, v: -0.03 }] } });
/** asleep on their feet: head down, arms loose, a slow sway */
clips.add("dozeStand", { loop: true, period: 80, tracks: { headPitch: [{ f: 0, v: 30 }, { f: 40, v: 36, ease: "sine" }, { f: 80, v: 30, ease: "sine" }], headRoll: [{ f: 0, v: 8 }, { f: 40, v: 11, ease: "sine" }, { f: 80, v: 8, ease: "sine" }], bend: [{ f: 0, v: 9 }, { f: 40, v: 13, ease: "sine" }, { f: 80, v: 9, ease: "sine" }], side: [{ f: 0, v: -3 }, { f: 40, v: 3, ease: "sine" }, { f: 80, v: -3, ease: "sine" }], ...both("shoulderPitch", [{ f: 0, v: 10 }, { f: 40, v: 15, ease: "sine" }, { f: 80, v: 10, ease: "sine" }]) } });
/** asleep in a seat: the head hangs to one side and rises with each breath (two mirrored) */
for (const [n, s] of [["sleepSitL", 1], ["sleepSitR", -1]] as const) clips.add(n, { loop: true, period: 84, tracks: { "L.hipPitch": [{ f: 0, v: 88 }], "R.hipPitch": [{ f: 0, v: 88 }], ...both("shoulderPitch", [{ f: 0, v: 26 }, { f: 42, v: 30, ease: "sine" }, { f: 84, v: 26, ease: "sine" }]), ...both("shoulderYaw", [{ f: 0, v: 18 }]), headPitch: [{ f: 0, v: 20 }, { f: 42, v: 13, ease: "sine" }, { f: 84, v: 20, ease: "sine" }], headRoll: [{ f: 0, v: 24 * s }, { f: 42, v: 21 * s, ease: "sine" }, { f: 84, v: 24 * s, ease: "sine" }], side: [{ f: 0, v: -7 * s }], bend: [{ f: 0, v: 6 }, { f: 42, v: 3, ease: "sine" }, { f: 84, v: 6, ease: "sine" }] } });
/** asleep over a table: chest and cheek down on it */
clips.add("sleepTable", { loop: true, period: 84, tracks: { "L.hipPitch": [{ f: 0, v: 88 }], "R.hipPitch": [{ f: 0, v: 88 }], ...both("shoulderPitch", [{ f: 0, v: 96 }]), ...both("shoulderRoll", [{ f: 0, v: 14 }]), bend: [{ f: 0, v: 50 }, { f: 42, v: 48, ease: "sine" }, { f: 84, v: 50, ease: "sine" }], headPitch: [{ f: 0, v: -12 }], headRoll: [{ f: 0, v: 26 }] } });
/** sleep arrives standing: the eyes go, the knees go, and the whole body tips over: backwards, forwards or to a side (touches the ground on frame 17) */
for (const [n, ax, s] of [["dropBack", "torsoPitch", -1], ["dropFront", "torsoPitch", 1], ["dropLeft", "torsoRoll", -1], ["dropRight", "torsoRoll", 1]] as const) clips.add(n, act({ headPitch: [[0, 0], [5, 26], [12, 20], [17, ax === "torsoPitch" ? -6 * s : 8, "snap"]], [ax]: [[0, 0], [6, 3 * s], [17, 90 * s, "easeInQuad"], [20, 85 * s], [23, 88 * s]], rootY: [[0, 0], [6, -0.06], [17, ax === "torsoPitch" ? 0.52 : 1.0, "easeInQuad"], [20, ax === "torsoPitch" ? 0.72 : 1.16], [23, ax === "torsoPitch" ? 0.52 : 1.0]], "*shoulderPitch": [[0, 0], [8, 12], [17, 20], [21, 6]], "*shoulderRoll": [[0, 0], [8, 6], [17, 46], [22, 30]], stretch: [[0, 0], [17, 0.03], [19, -0.05, "snap"], [24, 0]] }));
/** climbing something steep with hands and feet */
clips.add("climbUp", { loop: true, period: 22, tracks: { "L.shoulderPitch": [{ f: 0, v: 165 }, { f: 11, v: 95, ease: "smooth" }, { f: 22, v: 165, ease: "smooth" }], "R.shoulderPitch": [{ f: 0, v: 95 }, { f: 11, v: 165, ease: "smooth" }, { f: 22, v: 95, ease: "smooth" }], "L.hipPitch": [{ f: 0, v: 12 }, { f: 11, v: 72, ease: "smooth" }, { f: 22, v: 12, ease: "smooth" }], "R.hipPitch": [{ f: 0, v: 72 }, { f: 11, v: 12, ease: "smooth" }, { f: 22, v: 72, ease: "smooth" }], torsoPitch: [{ f: 0, v: 16 }], headPitch: [{ f: 0, v: -28 }], side: [{ f: 0, v: 5 }, { f: 11, v: -5, ease: "sine" }, { f: 22, v: 5, ease: "sine" }], rootY: [{ f: 0, v: 0 }, { f: 5.5, v: 0.14, ease: "sine" }, { f: 11, v: 0, ease: "sine" }, { f: 16.5, v: 0.14, ease: "sine" }, { f: 22, v: 0, ease: "sine" }] } });
/** three soft knocks on a glass with the knuckles of the right hand, tired (hits on 6, 12 and 18) */
clips.add("knockSoft", act({ "R.shoulderPitch": [[0, 40], [3, 112], [6, 90, "easeInQuad"], [9, 108], [12, 90, "easeInQuad"], [15, 108], [18, 90, "easeInQuad"], [24, 96]], "R.shoulderYaw": [[0, 0], [3, 12], [24, 12]], headPitch: [[0, 6], [6, 12], [18, 14], [30, 8]], bend: [[0, 2], [6, 6], [30, 5]], "L.shoulderPitch": [[0, 0], [24, 4]] }));
// looks at the ground in front of the feet, face still visible from a low camera (29/12, story "early-footprints")
clips.add("lookDown", { tracks: hold({ headPitch: 24, torsoPitch: 5, "L.shoulderPitch": -6, "R.shoulderPitch": -6 }, 6, "smooth") });
