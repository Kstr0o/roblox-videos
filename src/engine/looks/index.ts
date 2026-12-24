// Look presets: sky + fog + light rig + post chain. One look per shot. Values are tuned by the comparison loop.
import * as THREE from "three";
import { Registry } from "../core/registry";
import type { PostParams } from "../post/pipeline";
import { buildSky, type SkyParams } from "./sky";

export type LookPreset = {
  sky: SkyParams;
  fog: { color: string; density: number };
  lights: {
    hemi: { sky: string; ground: string; intensity: number };
    /** direction the key light comes FROM */
    key: { color: string; intensity: number; from: [number, number, number]; shadow?: boolean };
    /** a soft second light without shadow, so faces stay readable when the key comes from behind (23/12) */
    fill?: { color: string; intensity: number; from: [number, number, number] };
  };
  post: PostParams;
};
export const looks = new Registry<LookPreset>("look");

/** DAY_COOL as calibrated on reference frame f00490 (overcast-cool variant: soft key, strong sky fill). */
looks.add("DAY_COOL", {
  sky: { top: "#cfdef7", horizon: "#c2d2ec", gradientHeight: 0.35, haze: "#c2d2ec", hazeHeight: 0.02, cloudLight: "#ffffff", cloudDark: "#c0c8d8", cloudCover: 0, cloudScale: 1, cloudSeed: 0 },
  fog: { color: "#c0cae4", density: 0.0045 },
  lights: { hemi: { sky: "#f1eef6", ground: "#9a959e", intensity: 1.42 }, key: { color: "#ffffff", intensity: 0.86, from: [-0.3, 1, 0.8], shadow: true } },
  post: { toneMapping: "none", exposure: 1, bloom: { strength: 0.25, radius: 0.6, threshold: 0.9 }, grade: { saturation: 1, contrast: 1, lift: [0, 0, 0], gain: [1, 1, 1], gamma: 1, vignette: 0 } },
});

/** NIGHT_EMBER as calibrated on reference frame f01779 (62.5 composite): warm key from the camera side, maroon sky, no tone curve. */
looks.add("NIGHT_EMBER", {"sky": {"top": "#241312", "horizon": "#6a372c", "gradientHeight": 0.5, "haze": "#70392c", "hazeHeight": 0.03, "cloudLight": "#6a372c", "cloudDark": "#2a1614", "cloudCover": 0.2, "cloudScale": 1, "cloudSeed": 3}, "fog": {"color": "#5a2a1e", "density": 0.004}, "lights": {"hemi": {"sky": "#8a5a50", "ground": "#2a1410", "intensity": 1.1}, "key": {"color": "#ffc49a", "intensity": 3.3, "from": [-0.35, 0.6, 0.8], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.6, "radius": 0.85, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 0.97, 0.9], "gamma": 1, "vignette": 0}}});

/** DAY_SUN: hard-sun daylight as calibrated on the aerial reference frame f00050 (strong key, very thin haze). */
looks.add("DAY_SUN", {"sky": {"top": "#9a9db4", "horizon": "#a7afc9", "gradientHeight": 0.25, "haze": "#d5dff1", "hazeHeight": 0.035, "cloudLight": "#c4c8d6", "cloudDark": "#8c8fa6", "cloudCover": 0.55, "cloudScale": 1.2, "cloudSeed": 3}, "fog": {"color": "#c5cee0", "density": 8e-05}, "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.9}, "key": {"color": "#fff4e6", "intensity": 3, "from": [-0.8, 0.75, 0.35], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.15, "radius": 0.6, "threshold": 0.95}, "grade": {"saturation": 1, "contrast": 1, "lift": [0, 0, 0], "gain": [1, 1, 1], "gamma": 1, "vignette": 0}}});

/** Starting values taken from the measured look data (reconstruction/data/lighting/looks.json). NOT yet calibrated
 *  against a reference frame: the two looks that were calibrated both needed large corrections from such values. */
looks.add("RAIN_OVERCAST", {"sky": {"top": "#868fa0", "horizon": "#9aa1b3", "gradientHeight": 0.5, "haze": "#9aa1b3", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#9aa1b3", "cloudCover": 0.0, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#8a93a4", "density": 0.02}, "lights": {"hemi": {"sky": "#aab4c6", "ground": "#70757f", "intensity": 1.6}, "key": {"color": "#dfe6f2", "intensity": 0.6, "from": [0.2, 1, 0.5], "shadow": false}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.1, "radius": 0.5, "threshold": 1.0}, "ao": {"radius": 1.0, "intensity": 0.8}, "grade": {"saturation": 0.85, "contrast": 0.8, "lift": [0, 0, 0], "gain": [1, 1, 1], "gamma": 1, "vignette": 0}}});
looks.add("FIRE_WARM", {"sky": {"top": "#e8a590", "horizon": "#f2c8a8", "gradientHeight": 0.5, "haze": "#f2c8a8", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#f2c8a8", "cloudCover": 0.2, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#c98a78", "density": 0.004}, "lights": {"hemi": {"sky": "#e8a590", "ground": "#5a2a26", "intensity": 0.55}, "key": {"color": "#ffd9b8", "intensity": 1.7, "from": [0.4, 0.77, 0.5], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.45, "radius": 0.7, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.15, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.12, 1.0, 0.88], "gamma": 1, "vignette": 0}}});
looks.add("PEACH_HIGHKEY", {"sky": {"top": "#f4c2a2", "horizon": "#fdeedd", "gradientHeight": 0.5, "haze": "#fdeedd", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#fbe2c5", "cloudCover": 0.15, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#f8dcc8", "density": 0.003}, "lights": {"hemi": {"sky": "#fff2e6", "ground": "#b89a8c", "intensity": 2.2}, "key": {"color": "#ffe2c4", "intensity": 3.0, "from": [-0.6, 0.5, 0.5], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.4, "radius": 0.9, "threshold": 0.92}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 0.92, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.04, 1.0, 0.95], "gamma": 1, "vignette": 0}}});
looks.add("DUSK_MAGENTA", {"sky": {"top": "#b784a3", "horizon": "#cd91aa", "gradientHeight": 0.5, "haze": "#cd91aa", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#cd91aa", "cloudCover": 0.15, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#b88aa2", "density": 0.003}, "lights": {"hemi": {"sky": "#b98aa8", "ground": "#3a1c22", "intensity": 0.8}, "key": {"color": "#ffb49a", "intensity": 1.2, "from": [0.6, 0.21, 0.6], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.3, "radius": 0.6, "threshold": 1.0}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.1, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.0, 0.95, 0.98], "gamma": 1, "vignette": 0}}});
looks.add("INTERIOR_NEUTRAL", {"sky": {"top": "#cfd9e6", "horizon": "#e6ecf2", "gradientHeight": 0.5, "haze": "#e6ecf2", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#e6ecf2", "cloudCover": 0.0, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#d8d0c8", "density": 0.0005}, "lights": {"hemi": {"sky": "#cfc6bc", "ground": "#6b5a4c", "intensity": 0.9}, "key": {"color": "#fff0dc", "intensity": 2.5, "from": [-0.8, 0.64, 0.25], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.25, "radius": 0.6, "threshold": 1.0}, "ao": {"radius": 1.2, "intensity": 1.2}, "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 1.0, 0.92], "gamma": 1, "vignette": 0}}});

// library looks (10/12), starting values checked on the library sets only (not scored against a reference)
/** INTERIOR_NEUTRAL with the brighter fill the catalogue recommends, baked in: rooms by day */
looks.add("INTERIOR_BRIGHT", { ...looks.get("INTERIOR_NEUTRAL"), lights: { hemi: { sky: "#e6ddd2", ground: "#8a7a6a", intensity: 1.9 }, key: { color: "#fff0dc", intensity: 1.8, from: [0.5, 0.8, 0.7], shadow: true } } });
/** cool blue night: rooftops, forests, streets after dark; lit windows and fairy lights glow */
looks.add("NIGHT_BLUE", {"sky": {"top": "#0a1226", "horizon": "#26365a", "gradientHeight": 0.5, "haze": "#2c3c62", "hazeHeight": 0.03, "cloudLight": "#3a4a6e", "cloudDark": "#141c30", "cloudCover": 0.15, "cloudScale": 1, "cloudSeed": 4}, "fog": {"color": "#1c2640", "density": 0.004}, "lights": {"hemi": {"sky": "#6a7cb0", "ground": "#161a28", "intensity": 1.1}, "key": {"color": "#c4d2ff", "intensity": 1.7, "from": [-0.35, 0.6, 0.8], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.6, "radius": 0.8, "threshold": 0.85}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0, 0, 0], "gain": [0.95, 0.98, 1.08], "gamma": 1, "vignette": 0}}});
/** golden hour: low warm sun from the side, for beaches, parks and the happy ending */
looks.add("GOLDEN_HOUR", {"sky": {"top": "#e8a07a", "horizon": "#f8d8a8", "gradientHeight": 0.45, "haze": "#f8dcb0", "hazeHeight": 0.035, "cloudLight": "#fff0d8", "cloudDark": "#e0a088", "cloudCover": 0.3, "cloudScale": 1.2, "cloudSeed": 5}, "fog": {"color": "#f0c8a0", "density": 0.002}, "lights": {"hemi": {"sky": "#ffe2c4", "ground": "#8a6a5a", "intensity": 1.3}, "key": {"color": "#ffc890", "intensity": 2.8, "from": [0.75, 0.35, 0.55], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.35, "radius": 0.8, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.1, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.06, 1.0, 0.92], "gamma": 1, "vignette": 0}}});

// light curve looks (21/12), from 8 reference stories measured second by second: their day shots sit at luma 115-150 under a
// deep blue sky with white clouds and a hard sun, the far set fades into pale blue haze, and the twist changes the light.
/** DAY_BLUE: the default outdoor look. Saturated blue sky, white clouds, hard warm sun with crisp shadows, pale blue haze. */
looks.add("DAY_BLUE", {"sky": {"top": "#2f78e0", "horizon": "#a9d2ff", "gradientHeight": 0.42, "haze": "#d6ebff", "hazeHeight": 0.05, "cloudLight": "#ffffff", "cloudDark": "#b8c8e4", "cloudCover": 0.42, "cloudScale": 1.1, "cloudSeed": 7}, "fog": {"color": "#bcd8f4", "density": 0.003}, "lights": {"hemi": {"sky": "#dbe9ff", "ground": "#a08f78", "intensity": 1.25}, "key": {"color": "#fff1dc", "intensity": 3.1, "from": [-0.7, 0.85, 0.55], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.3, "radius": 0.6, "threshold": 0.92}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.12, "contrast": 1.04, "lift": [0, 0, 0], "gain": [1.02, 1.0, 0.98], "gamma": 1, "vignette": 0}}});
/** PAST_GRAY: a memory or an old legend, almost without colour (the reference flashback is near black and white) */
looks.add("PAST_GRAY", { ...looks.get("DAY_COOL"), post: { toneMapping: "none", exposure: 1, bloom: { strength: 0.2, radius: 0.6, threshold: 0.9 }, grade: { saturation: 0.12, contrast: 1.12, lift: [0.03, 0.03, 0.03], gain: [1.0, 0.98, 0.94], gamma: 1, vignette: 0.35 } } });
/** BLACKOUT_RED: the lights go out at the twist; deep dark with red light from below and the glow of the power */
looks.add("BLACKOUT_RED", {"sky": {"top": "#050206", "horizon": "#2a0808", "gradientHeight": 0.5, "haze": "#3a0a0a", "hazeHeight": 0.03, "cloudLight": "#3a1010", "cloudDark": "#0a0406", "cloudCover": 0.1, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#1a0606", "density": 0.006}, "lights": {"hemi": {"sky": "#6a4a60", "ground": "#100406", "intensity": 0.8}, "key": {"color": "#ff5a4a", "intensity": 1.5, "from": [0.6, 0.15, 0.7], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.7, "radius": 0.8, "threshold": 0.85}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.1, "contrast": 1.08, "lift": [0, 0, 0], "gain": [1.1, 0.92, 0.92], "gamma": 1, "vignette": 0.25}}});

/** SKY_RED: the whole sky turns blood red with heavy clouds at the climax, the set still readable (reference: the system
 *  guardian story, where the blue day sky turns red when the forbidden level is detected) */
looks.add("SKY_RED", {"sky": {"top": "#7a0c0c", "horizon": "#e8462a", "gradientHeight": 0.45, "haze": "#ff7a4a", "hazeHeight": 0.05, "cloudLight": "#ff6a3a", "cloudDark": "#5a0808", "cloudCover": 0.7, "cloudScale": 1.3, "cloudSeed": 9}, "fog": {"color": "#a83020", "density": 0.004}, "lights": {"hemi": {"sky": "#ff9a7a", "ground": "#3a1010", "intensity": 1.2}, "key": {"color": "#ffb08a", "intensity": 2.2, "from": [-0.5, 0.7, 0.6], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.45, "radius": 0.7, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.15, "contrast": 1.06, "lift": [0, 0, 0], "gain": [1.08, 0.95, 0.92], "gamma": 1, "vignette": 0.15}}});

// winter looks (23/12): a blue night lit from behind by the moon, so snow and people get a cold edge and every window glows warm
const WINTER_POST: PostParams = { toneMapping: "aces", exposure: 1.12, bloom: { strength: 0.42, radius: 0.7, threshold: 0.95 }, ao: { radius: 1.6, intensity: 0.9 }, grade: { saturation: 1.12, contrast: 1.04, lift: [0.012, 0.018, 0.04], gain: [1, 1, 1.02], gamma: 1.04, vignette: 0.34 } };
looks.add("WINTER_NIGHT", {
  sky: { top: "#040817", horizon: "#1b3a78", gradientHeight: 0.55, haze: "#2c5296", hazeHeight: 0.05, cloudLight: "#3a5a98", cloudDark: "#0a1430", cloudCover: 0.28, cloudScale: 1.1, cloudSeed: 6 },
  fog: { color: "#1c3568", density: 0.0052 },
  lights: { hemi: { sky: "#6f92e0", ground: "#32406e", intensity: 1.0 }, key: { color: "#b4ccff", intensity: 2.7, from: [-0.62, 0.72, -0.42], shadow: true }, fill: { color: "#ffd9b0", intensity: 1.15, from: [0.5, 0.22, 1] } },
  post: WINTER_POST,
});
/** the first morning: low golden sun from the front, pink sky, long blue shadows on the snow */
looks.add("WINTER_DAWN", {
  sky: { top: "#4a86d8", horizon: "#ffc890", gradientHeight: 0.42, haze: "#ffe2b0", hazeHeight: 0.07, cloudLight: "#fff0dc", cloudDark: "#e8968a", cloudCover: 0.42, cloudScale: 1.2, cloudSeed: 8 },
  fog: { color: "#f6c8a0", density: 0.0028 },
  lights: { hemi: { sky: "#9cc0f8", ground: "#b08a80", intensity: 1.35 }, key: { color: "#ffcf90", intensity: 4.2, from: [0.55, 0.42, 0.62], shadow: true } },
  post: { ...WINTER_POST, exposure: 1.0, bloom: { strength: 0.3, radius: 0.7, threshold: 1.0 }, grade: { ...WINTER_POST.grade, lift: [0.015, 0.01, 0.012], vignette: 0.22 } },
});
/** the cliff town at night (24/12): plum sky over a dark sea, moonlight from the water, lanterns on the plaster */
looks.add("SEA_NIGHT", {
  sky: { top: "#0a0722", horizon: "#4a2f7e", gradientHeight: 0.5, haze: "#7a4a94", hazeHeight: 0.05, cloudLight: "#6a4a98", cloudDark: "#160f38", cloudCover: 0.34, cloudScale: 1.2, cloudSeed: 11 },
  fog: { color: "#35255e", density: 0.0032 },
  lights: { hemi: { sky: "#8f86e8", ground: "#5a3f5e", intensity: 1.05 }, key: { color: "#c4c8ff", intensity: 2.5, from: [-0.5, 0.7, -0.5], shadow: true }, fill: { color: "#ffcfa0", intensity: 1.25, from: [0.45, 0.3, 1] } },
  post: { ...WINTER_POST, exposure: 1.12, grade: { ...WINTER_POST.grade, lift: [0.018, 0.012, 0.04], gain: [1.03, 0.99, 1.02], vignette: 0.32 } },
});
/** an autumn night at the foot of a mountain (24/12): teal sky, moon from behind the camera so the mountain's face reads, amber lamps */
looks.add("VALLEY_NIGHT", {
  sky: { top: "#03101e", horizon: "#1d5a6c", gradientHeight: 0.55, haze: "#3f8a8a", hazeHeight: 0.05, cloudLight: "#3f7f8a", cloudDark: "#061824", cloudCover: 0.3, cloudScale: 1.2, cloudSeed: 21 },
  fog: { color: "#17404c", density: 0.0013 },
  lights: { hemi: { sky: "#7fb4c8", ground: "#4a4438", intensity: 1.0 }, key: { color: "#c8e4ff", intensity: 2.7, from: [-0.62, 0.62, 0.5], shadow: true }, fill: { color: "#ffc08a", intensity: 0.95, from: [0.6, 0.25, 0.8] } },
  post: { ...WINTER_POST, exposure: 1.12, grade: { ...WINTER_POST.grade, lift: [0.008, 0.018, 0.03], gain: [1.03, 1.0, 0.98], vignette: 0.32 } },
});
/** the same night for shots that look the other way (toward +Z), so faces keep the light */
looks.add("VALLEY_NIGHT_BACK", {
  sky: { top: "#03101e", horizon: "#1d5a6c", gradientHeight: 0.55, haze: "#3f8a8a", hazeHeight: 0.05, cloudLight: "#3f7f8a", cloudDark: "#061824", cloudCover: 0.3, cloudScale: 1.2, cloudSeed: 21 },
  fog: { color: "#17404c", density: 0.0013 },
  lights: { hemi: { sky: "#7fb4c8", ground: "#4a4438", intensity: 1.0 }, key: { color: "#c8e4ff", intensity: 2.7, from: [-0.5, 0.6, -0.65], shadow: true }, fill: { color: "#ffc08a", intensity: 0.95, from: [0.6, 0.25, -0.8] } },
  post: { ...WINTER_POST, exposure: 1.12, grade: { ...WINTER_POST.grade, lift: [0.008, 0.018, 0.03], gain: [1.03, 1.0, 0.98], vignette: 0.32 } },
});
/** a clear October noon in the same valley */
looks.add("VALLEY_DAY", {
  sky: { top: "#2a78cc", horizon: "#a8d8ea", gradientHeight: 0.5, haze: "#e8f0dc", hazeHeight: 0.05, cloudLight: "#ffffff", cloudDark: "#b8cce0", cloudCover: 0.34, cloudScale: 1.1, cloudSeed: 9 },
  fog: { color: "#bcdce4", density: 0.0014 },
  lights: { hemi: { sky: "#b8dcff", ground: "#9a8a5a", intensity: 1.2 }, key: { color: "#ffe6ba", intensity: 3.9, from: [-0.5, 0.75, 0.55], shadow: true }, fill: { color: "#9ac4ff", intensity: 0.45, from: [0.6, 0.4, 0.4] } },
  post: { ...WINTER_POST, exposure: 1.0, bloom: { strength: 0.32, radius: 0.7, threshold: 1.0 }, grade: { ...WINTER_POST.grade, lift: [0.01, 0.012, 0.012], vignette: 0.22 } },
});
/** a lit room full of people (bus, party) */
looks.add("INSIDE_WARM", {
  sky: { top: "#4a90c8", horizon: "#c8e4ee", gradientHeight: 0.5, haze: "#f0ecd8", hazeHeight: 0.04, cloudLight: "#ffffff", cloudDark: "#c0d0e0", cloudCover: 0.2, cloudScale: 1, cloudSeed: 6 },
  fog: { color: "#d8d0b8", density: 0.002 },
  lights: { hemi: { sky: "#fff2dc", ground: "#a07a5a", intensity: 1.5 }, key: { color: "#ffe8c4", intensity: 2.7, from: [-0.5, 0.75, 0.7], shadow: true }, fill: { color: "#a8d0ff", intensity: 0.5, from: [0.7, 0.4, 0.5] } },
  post: { ...WINTER_POST, exposure: 1.02, grade: { ...WINTER_POST.grade, lift: [0.01, 0.01, 0.01], vignette: 0.24 } },
});
/** the light of a film on the faces of the audience */
looks.add("CINEMA_DARK", {
  sky: { top: "#0a0610", horizon: "#1a0c14", gradientHeight: 0.5, haze: "#241018", hazeHeight: 0.04, cloudLight: "#241018", cloudDark: "#0a0610", cloudCover: 0, cloudScale: 1, cloudSeed: 6 },
  fog: { color: "#180a12", density: 0.006 },
  lights: { hemi: { sky: "#6a5a88", ground: "#3a1a20", intensity: 0.8 }, key: { color: "#a8d0ff", intensity: 2.6, from: [0.1, 0.5, 1], shadow: true }, fill: { color: "#ff9a5a", intensity: 0.5, from: [-0.8, 0.5, -0.2] } },
  post: { ...WINTER_POST, exposure: 1.1 },
});
/** practice time (24/12): a clear early morning, warm stone and long shadows across the yard */
looks.add("YARD_MORNING", {
  sky: { top: "#2f7fd8", horizon: "#ffd9a0", gradientHeight: 0.5, haze: "#ffe6b8", hazeHeight: 0.06, cloudLight: "#fff6e6", cloudDark: "#e8b49a", cloudCover: 0.36, cloudScale: 1.1, cloudSeed: 14 },
  fog: { color: "#f2d0a4", density: 0.0022 },
  lights: { hemi: { sky: "#a8ccff", ground: "#b8906a", intensity: 1.25 }, key: { color: "#ffd49a", intensity: 4.0, from: [0.62, 0.5, 0.42], shadow: true }, fill: { color: "#8ab4ff", intensity: 0.5, from: [-0.6, 0.4, 0.4] } },
  post: { ...WINTER_POST, exposure: 1.0, bloom: { strength: 0.34, radius: 0.7, threshold: 1.0 }, grade: { ...WINTER_POST.grade, lift: [0.012, 0.01, 0.014], vignette: 0.24 } },
});
/** a room at night: one warm lamp from the side, blue moonlight through the window */
looks.add("NIGHT_ROOM", {
  sky: { top: "#050a1c", horizon: "#1b3a78", gradientHeight: 0.5, haze: "#2c5296", hazeHeight: 0.04, cloudLight: "#3a5a98", cloudDark: "#0a1430", cloudCover: 0.2, cloudScale: 1, cloudSeed: 6 },
  fog: { color: "#1a2348", density: 0.004 },
  lights: { hemi: { sky: "#8a92c8", ground: "#5a4650", intensity: 1.45 }, key: { color: "#a8c0ff", intensity: 1.5, from: [-0.35, 0.75, -0.2], shadow: true }, fill: { color: "#ffcf9a", intensity: 1.3, from: [0.6, 0.5, 1] } },
  post: { ...WINTER_POST, exposure: 1.1 },
});

/** add sky, fog and lights to a scene. The shadow box is fitted once around `focus` (never per frame). */
export const applyLook = (scene: THREE.Scene, look: LookPreset, focus = new THREE.Vector3(0, 2, 0), shadowExtent = 14) => {
  scene.add(buildSky(look.sky));
  scene.fog = new THREE.FogExp2(look.fog.color, look.fog.density);
  const l = look.lights;
  scene.add(new THREE.HemisphereLight(l.hemi.sky, l.hemi.ground, l.hemi.intensity));
  const key = new THREE.DirectionalLight(l.key.color, l.key.intensity);
  key.position.copy(focus).addScaledVector(new THREE.Vector3(...l.key.from).normalize(), shadowExtent * 3);
  key.target.position.copy(focus);
  if (l.key.shadow !== false) {
    key.castShadow = true;
    key.shadow.mapSize.set(4096, 4096);
    Object.assign(key.shadow.camera, { left: -shadowExtent, right: shadowExtent, top: shadowExtent, bottom: -shadowExtent, near: 1, far: shadowExtent * 6 });
    key.shadow.bias = -0.0005;
    key.shadow.normalBias = shadowExtent * 0.002;
    key.shadow.radius = 4;
  }
  scene.add(key, key.target);
  if (l.fill) { const f = new THREE.DirectionalLight(l.fill.color, l.fill.intensity); f.position.set(...l.fill.from); scene.add(f); }
  return key;
};

/** soft dark blob under a character: the reference shows ground at luma ~9 directly under the feet */
export const contactShadow = (size = 3.2, opacity = 0.75) => {
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const g = c.getContext("2d")!;
  const grd = g.createRadialGradient(64, 64, 4, 64, 64, 64);
  grd.addColorStop(0, `rgba(0,0,0,${opacity})`);
  grd.addColorStop(0.55, `rgba(0,0,0,${opacity * 0.45})`);
  grd.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = grd;
  g.fillRect(0, 0, 128, 128);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size * 0.62), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2;
  m.position.y = 0.02;
  m.renderOrder = 1;
  return m;
};
/** the valley when the sun comes up after the worst night: rose sky, long gold light from the left */
looks.add("VALLEY_DAWN", {
  sky: { top: "#5a78c0", horizon: "#ffc49a", gradientHeight: 0.6, haze: "#ffe0b8", hazeHeight: 0.09, cloudLight: "#ffd8c0", cloudDark: "#b87a9a", cloudCover: 0.42, cloudScale: 1.1, cloudSeed: 14 },
  fog: { color: "#e8b8a8", density: 0.0007 },
  lights: { hemi: { sky: "#c8b8e8", ground: "#8a6a58", intensity: 1.15 }, key: { color: "#ffc07a", intensity: 3.6, from: [-0.66, 0.44, 0.5], shadow: true }, fill: { color: "#a8a0ff", intensity: 0.6, from: [0.6, 0.4, 0.5] } },
  post: { ...WINTER_POST, exposure: 1.02, bloom: { strength: 0.36, radius: 0.7, threshold: 1.0 }, grade: { ...WINTER_POST.grade, lift: [0.012, 0.01, 0.014], vignette: 0.24 } },
});
/** the last light of the afternoon, for shots that look toward +Z (the balcony seen from outside) */
looks.add("VALLEY_DUSK", {
  sky: { top: "#3a4a9a", horizon: "#ff9a5a", gradientHeight: 0.55, haze: "#ffc890", hazeHeight: 0.08, cloudLight: "#ffb890", cloudDark: "#7a4a7a", cloudCover: 0.4, cloudScale: 1.1, cloudSeed: 6 },
  fog: { color: "#d89a80", density: 0.0016 },
  lights: { hemi: { sky: "#c0a8d8", ground: "#8a7060", intensity: 1.35 }, key: { color: "#ffd2a4", intensity: 3.3, from: [-0.55, 0.5, -0.68], shadow: true }, fill: { color: "#9a90ff", intensity: 0.6, from: [0.6, 0.35, -0.6] } },
  post: { ...WINTER_POST, exposure: 1.02, bloom: { strength: 0.36, radius: 0.7, threshold: 1.0 }, grade: { ...WINTER_POST.grade, lift: [0.012, 0.01, 0.012], vignette: 0.24 } },
});
