"""Builds story.json for "bell-zero" (test episode in the power-academy style, 14/12).
Cues are found by phrase in script.txt, so the script can be re-voiced without counting words."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
TOK = [norm(w) for w in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().split() if norm(w)]
WORDS = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"] if os.path.exists(os.path.join(HERE, "words.json")) else None


def W(phrase, nth=0, after=0):
    """index of the first word of `phrase` (its nth occurrence at or after word `after`)"""
    q = [norm(w) for w in phrase.split() if norm(w)]
    hits = [i for i in range(after, len(TOK) - len(q) + 1) if TOK[i:i + len(q)] == q]
    if len(hits) <= nth:
        raise SystemExit(f"phrase not found: {phrase!r} (nth={nth})")
    return hits[nth]


def fr(word, cue):
    """local frame of a word inside the shot that starts on word `cue`"""
    if not WORDS:
        return (word - cue) * 9
    return round(WORDS[word]["t"] * 30) - round(WORDS[cue]["t"] * 30)


# ------------------------------------------------------------------ looks and scenes
def look(key=(0.35, 0.7, 0.8), sky=("#0b0a1e", "#3a2a5e"), hemi=1.5, keyI=2.2, bloom=0.45, tint=(1, 0.98, 1.05), fog="#2a2244"):
    return {"sky": {"top": sky[0], "horizon": sky[1], "gradientHeight": 0.5, "haze": "#5a3a7a", "hazeHeight": 0.04, "cloudLight": "#4a3a6e", "cloudDark": "#15102a", "cloudCover": 0.1, "cloudScale": 1, "cloudSeed": 4},
            "fog": {"color": fog, "density": 0.0035},
            "lights": {"hemi": {"sky": "#b8b0e0", "ground": "#4a4058", "intensity": hemi}, "key": {"color": "#fff0dc", "intensity": keyI, "from": list(key), "shadow": True}},
            "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": bloom, "radius": 0.7, "threshold": 0.95}, "ao": {"radius": 1.5, "intensity": 1},
                     "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0, 0, 0], "gain": list(tint), "gamma": 1, "vignette": 0}}}


NIGHT = look()
ICE = look(tint=(0.94, 1.0, 1.12), hemi=1.6)
GOLD = look(tint=(1.1, 1.0, 0.9), hemi=1.6, bloom=0.5)
UNIFORMS = ["#1c1a24", "#23202e", "#2b2738", "#191722", "#322c44", "#3a2f5a"]


def stands(mood="calm", cheer=0.1, front=False, count=300):
    c = [{"palette": "water", "count": count, "area": [-44, -57, 44, -36], "facing": 0, "cheer": cheer, "mood": mood, "slope": [5, 17], "shirts": UNIFORMS, "seed": 5}]
    if front:
        c.append({"palette": "water", "count": count, "area": [-44, 36, 44, 57], "facing": 180, "cheer": cheer, "mood": mood, "slope": [17, 5], "shirts": UNIFORMS, "seed": 9})
    return c


BELL = (0, -18)
SIGN = {"type": "props", "items": [{"shape": "box", "pos": [7.6, 2.2, -17], "size": [4.2, 2.6, 0.3], "color": "#1a1626", "text": "RANK BELL\nF  E  D  C  B  A  S", "textColor": "#ffd870", "glow": 0.9, "trim": "#e8b84a"},
                                    {"shape": "box", "pos": [7.6, 0.5, -17], "size": [0.4, 1.0, 0.3], "color": "#4a465a"}]}


def bell(rings=(), split=None, name="TOM . F RANK"):
    b = {"type": "bell", "pos": list(BELL), "size": 1.25, "rings": [{"f": f, "loud": l} for f, l in rings], "name": name}
    if split is not None:
        b["split"] = split
    return b


# ------------------------------------------------------------------ actors
BANDS = {"pip": "#ffd870", "vera": "#8ad8ff", "janitor": "#ffd870"}


def A(ch, x, z, yaw=0, face="neutralTalk", faces=None, clips=None, band=None, **kw):
    """faces: [(word or None, expression)], clips: [(name, word or negative frame)], band: text or [(word, text)]"""
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}]}
    for w, v in faces or []:
        a["faces"].append({"word": w, "v": v})
    if clips:
        a["clips"] = [{"clip": c, **({"at": w} if w < 0 else {"word": w})} for c, w in clips]
    if ch in ("pip", "janitor"):
        a["badge"] = "F"
    if ch == "vera":
        a["badge"] = "S"; a["badgeColor"] = "#bfe0ff"
    if band is not None:
        a["band"] = [{"f": 0, "text": band}] if isinstance(band, str) else [({"f": 0, "text": t} if w is None else {"word": w, "text": t}) for w, t in band]
        a["bandColor"] = BANDS.get(ch, "#ffd870")
    a.update(kw)
    return a


# ------------------------------------------------------------------ cameras
def cam(p0, t0, p1=None, t1=None, fov=47, shake=None, ease="linear"):
    keys = [{"u": 0, "pos": list(p0), "target": list(t0)}, {"u": 1, "pos": list(p1 or p0), "target": list(t1 or t0), "ease": ease}]
    c = {"fov": fov, "keys": keys}
    if shake:
        c["shake"] = shake
    return c


def close(x, z, side=1.0, push=0.06, y=4.0, dist=8.6, fov=38, shake=None):
    p0 = (x + side, y + 0.25, z + dist)
    p1 = (x + side * 0.8, y + 0.25, z + dist * (1 - push))
    return cam(p0, (x, y, z), p1, (x, y, z), fov, shake)


def med(x, z, side=0.0, push=0.15, y=3.9, dist=13.5, fov=44, shake=None, tx=None):
    tx = x if tx is None else tx
    return cam((x + side, y + 0.8, z + dist), (tx, y, z), (x + side * 0.7, y + 0.8, z + dist * (1 - push)), (tx, y, z), fov, shake)


def bandcam(x, z, yaw=0, push=0.1):
    """close-up of the wrist band on the character's left arm (arm hanging). The band's front faces where the character faces"""
    import math
    r = math.radians(yaw)
    bx, bz = x + 1.5 * math.cos(r), z - 1.5 * math.sin(r)             # the left arm is at +X of a character facing +Z
    dx, dz = math.sin(r), math.cos(r)                                  # where the character faces
    p0 = (bx + dx * 4.4 + dz * 1.5, 3.1, bz + dz * 4.4 - dx * 1.5)
    p1 = (bx + dx * 4.4 * (1 - push) + dz * 1.2, 3.0, bz + dz * 4.4 * (1 - push) - dx * 1.2)
    return cam(p0, (bx, 2.5, bz), p1, (bx, 2.5, bz), 26)


SHAKE_HIT = lambda f: [{"f0": f, "f1": f + 14, "ampDeg": [0.5, 0.9], "mode": "alt", "decay": 0.74}]
shots = []


def S(id, phrase, actors, camera, vfx=None, crowds=None, lookv=None, set="arena", sound=None, sfx=None, punch=None, nth=0, setParams=None, lookName="NIGHT_BLUE", shadow=None, blur=None):
    cue = phrase if isinstance(phrase, int) else W(phrase, nth)
    s = {"id": id, "cue": cue, "set": set, "look": lookName, "actors": actors, "camera": camera,
         "shadow": shadow or {"focus": [0, 0, -4], "extent": 44}}
    if lookName == "NIGHT_BLUE":
        s["lookOverrides"] = lookv or NIGHT
    if setParams:
        s["setParams"] = setParams
    if vfx:
        s["vfx"] = vfx
    if crowds is None and set == "arena":
        crowds = stands()
    if crowds:
        s["crowds"] = crowds
    if sound:
        s["sound"] = sound
    if sfx:
        s["sfx"] = sfx
    if punch:
        s["punch"] = punch
    if blur is None and camera.get("shake"):
        # a shake blurs every frame it covers (8 renders per frame): keep the smear to the first frames of each hit
        blur = [[max(0, q["f0"]), max(0, q["f0"]) + 5] for q in camera["shake"]]
    if blur:
        s["motionBlur"] = blur
    shots.append(s)
    return cue


circle = lambda x, z, color, r=3.6, **kw: {"type": "magicCircle", "pos": [x, 0.12, z], "radius": r, "color": color, **kw}
aura = lambda x, z, color, **kw: {"type": "aura", "pos": [x, z], "color": color, **kw}
CY, GD = "#8ad8ff", "#ffd870"
PX, VX = -5.0, 5.0     # the duel: Pip on the left of the circle, Vera on the right

# ================================================================== the shots
# 0. the rule, with the hero big and the bell behind him
c = W("In this academy")
S("00_rule", c, [A("pip", -1.0, -8, 14, "worried", faces=[(W("ranks"), "neutralTalk")], band="F | 0", talk=True, look=[0.03, -0.02])],
  cam((1.6, 4.3, 1.5), (-0.6, 5.6, -12), (1.2, 4.3, 0.2), (-0.6, 5.8, -12), 46), vfx=[bell(), SIGN], sound="hit")
c = W("For me, it didn't")
S("01_noring", c, [A("pip", 0, 0, -8, "worried", faces=[(W("ring at all"), "deadpan")], clips=[("showBand", -10)], band="F | 0", talk=True)],
  close(0, 0, -1.0), sfx=[{"type": "pop_soft", "word": W("ring at all")}])
c = W("On ranking day")
S("02_day", c, [A("vera", 3.2, -11, 180, "happyArcs"), A("pip", 5.6, -9.5, 180, "neutralTalk")],
  cam((0, 9, 22), (0, 6, -14), (0, 8, 17), (0, 6, -14), 52), vfx=[bell([(fr(W("hits the bell"), c) + 6, 0.6)]), SIGN],
  crowds=stands("cheer", 0.35) + [{"palette": "water", "count": 9, "area": [-13, -13, -3, -9], "facing": 90, "shirts": UNIFORMS, "seed": 3}],
  sound="whoosh", sfx=[{"type": "crowd_cheer", "dur": "shot", "gain": -8}, {"type": "bell", "word": W("hits the bell"), "gain": -6}])
c = W("The louder it rings")
S("03_louder", c, [], cam((3.5, 3.2, -8), (0.6, 7.2, -18), (2.8, 3.2, -9.5), (0.6, 7.4, -18), 50), vfx=[bell([(4, 0.5), (fr(W("the higher"), c), 1.1)]), SIGN],
  sfx=[{"type": "bell", "at": 4, "gain": -8}, {"type": "bell", "word": W("the higher"), "gain": -3}], punch=[W("the higher")])
c = W("Vera hit it")
f = fr(W("frost"), c)
S("04_vera_hits", c, [A("vera", 2.2, -8.5, 165, "smug", clips=[("castForward", W("hit it"))], band="S | 0")],
  cam((7.5, 5.2, 0.5), (0.5, 6, -16), (6.5, 5.2, -1), (0.5, 6, -16), 48, SHAKE_HIT(f + 3)),
  vfx=[bell([(f + 3, 1.2)]), SIGN, circle(2.2, -8.5, CY, appear=2), {"type": "bolt", "from": [1.6, 3.6, -9.6], "to": [0.3, 6.2, -17], "color": CY, "start": f, "dur": 12, "jitter": 1.0},
       {"type": "burst", "pos": [0.3, 6.2, -16.6], "color": CY, "at": f + 3}],
  lookv=ICE, sound="whoosh", sfx=[{"type": "thunder", "word": W("frost"), "gain": -5}, {"type": "bell", "at": f + 3, "gain": -2}])
c = W("It rang for a whole")
S("05_rang", c, [], cam((0, 4.5, -2), (0, 8, -18), (0, 4.5, -4), (0, 8.2, -18), 50, [{"f0": 0, "f1": 40, "ampDeg": [0.12, 0.25], "mode": "alt", "bursts": 3}]),
  vfx=[bell([(-6, 1.5), (16, 1.3), (38, 1.1)])], crowds=stands("cheer", 0.6), sfx=[{"type": "bell", "at": 14, "gain": -4}, {"type": "crowd_cheer", "dur": "shot", "gain": -5}])
c = W("S rank")
S("06_srank", c, [A("vera", 0, 0, -10, "smug", faces=[(W("Her band"), "bigHappy")])], close(0, 0, 1.0),
  vfx=[{"type": "magicCircle", "pos": [0, 5.2, -2.6], "radius": 4.6, "color": CY, "tilt": 90, "appear": -4}, aura(0, 0, CY, sparks=24, count=14)], lookv=ICE, sound="hit", punch=[W("S rank")])
c = W("Her band said nine")
S("07_vera_band", c, [A("vera", 0, 0, 0, "smug", band=[(None, "S | 0"), (W("nine hundred"), "S | 900,000")])], bandcam(0, 0), lookv=ICE,
  sfx=[{"type": "money", "word": W("nine hundred")}], punch=[W("nine hundred")])
c = W("Then me. I hit")
f = fr(W("hard"), c)
S("08_pip_hits", c, [A("pip", -1.8, -9.5, 195, "angryTalk", clips=[("castForward", W("hit it as"))], band="F | 0")],
  cam((-7, 5.2, 0.5), (-0.4, 6, -16), (-6, 5.2, -1.2), (-0.4, 6, -16), 48),
  vfx=[bell(), SIGN, {"type": "burst", "pos": [-0.6, 5.4, -16.2], "color": "#ffffff", "at": f, "count": 8, "core": 2, "ringSize": 2, "light": 6}], sound="whoosh", sfx=[{"type": "pop_b", "at": f}])
c = W("Nothing. Not a sound")
S("09_nothing", c, [A("pip", -2.6, -9, 20, "blank", faces=[(W("Not a sound"), "hollowShock")], look=[0.04, -0.03])],
  cam((1.6, 4.3, 0.8), (-0.8, 5.6, -12), (1.3, 4.3, 0.0), (-0.8, 5.7, -12), 46), vfx=[bell(), SIGN], crowds=stands("stunned", 0), sfx=[{"type": "clock_tick", "at": 6, "gain": -6}])
c = W("The whole arena laughed")
S("10_laugh", c, [], cam((0, 9, -20), (0, 12.5, -46), (2, 9, -22), (2, 12.5, -46), 40), crowds=stands("cheer", 0.45, count=360), sound="hit", sfx=[{"type": "crowd_cheer", "dur": "shot", "gain": -3}])
c = W("F rank. My band")
S("11_zero_band", c, [A("pip", 0, 0, 0, "worried", band="F | 0")], bandcam(0, 0), sfx=[{"type": "click", "word": W("zero")}], punch=[W("zero")])
c = W("So that became")
S("12_name", c, [A("pip", 0, 0, 6, "worried", faces=[(W("Zero", 1), "deadpan")], clips=[("sadSlump", W("my name"))], band="F | 0", talk=True)], close(0, 0, 1.0, push=0.04),
  crowds=stands("cheer", 0.3))
c = W("Only the old janitor")
BROOM = {"type": "props", "follow": 0, "items": [{"shape": "cyl", "pos": [-22.6, 3.0, -24.6], "size": [0.09, 5.4, 0.09], "color": "#8a6a42", "rotZ": -8}, {"shape": "box", "pos": [-22.95, 0.35, -24.6], "size": [1.3, 0.7, 0.5], "color": "#d8c070"}]}
S("13_janitor", c, [A("janitor", -21, -25, 24, "dotSmile", faces=[(W("didn't laugh"), "happyArcs")], look=[0.04, 0])],
  med(-21, -25, side=3, push=0.2, dist=11.5), vfx=[BROOM], crowds=stands("cheer", 0.3), sound="whoosh")
c = W("He just kept sweeping")
S("14_sweeping", c, [A("janitor", -21, -25, None, "dotSmile", clips=[("walk", -100)], to=[-15.5, -24])],
  cam((-18, 5.5, -10), (-19.5, 3.4, -25), (-16.5, 5.5, -11), (-17.5, 3.4, -25), 44), vfx=[BROOM], crowds=stands("cheer", 0.2), sfx=[{"type": "whoosh_short", "at": 8, "gain": -6}])
shots[-1]["actors"][0].pop("yaw")
c = W("F ranks get one duel")
S("15_duel", c, [A("pip", PX, 0, 90, "worried", band="F | 0"), A("vera", VX, 0, -90, "smug", band="S | 900,000")],
  cam((0, 24, 17), (0, 0, -1), (0, 20, 14), (0, 0, -1), 46), vfx=[bell(), SIGN], crowds=stands("cheer", 0.3, front=True), sound="hit", sfx=[{"type": "transition", "at": 0}])
c = W("Lose, and you go")
S("16_lose", c, [A("pip", PX, 0, 28, "nervous", faces=[(W("go home"), "worried")], band="F | 0", talk=True, look=[0.04, 0])], close(PX, 0, -1.0), vfx=[bell()])
c = W("Grandma sold her garden")
S("17_grandma", c, [A("grandma", -1.5, 0, 10, "dotSmile", faces=[(W("to get me"), "happyArcs")], clips=[("wave", W("garden"))])],
  cam((1.5, 4.8, 12), (0.4, 4.2, 0), (1.2, 4.8, 10.4), (0.4, 4.2, 0), 44), set="park", lookName="GOLDEN_HOUR",
  vfx=[{"type": "props", "items": [{"shape": "box", "pos": [2.6, 4.2, -1.2], "size": [3.6, 2.0, 0.25], "color": "#f4efe2", "text": "GARDEN\nSOLD", "textColor": "#c8201c", "trim": "#c8201c"},
                                   {"shape": "box", "pos": [2.6, 1.6, -1.2], "size": [0.3, 3.2, 0.25], "color": "#8a6a42"}]}],
  shadow={"focus": [0, 0, 0], "extent": 30}, sound="whoosh", sfx=[{"type": "transition", "at": 0}, {"type": "money", "word": W("sold her")}])
c = W("Vera picked me")
S("18_picked", c, [A("vera", VX, 0, -22, "smug", clips=[("pointYou", W("picked me"))], band="S | 900,000")], med(VX, 0, side=-3, dist=12), vfx=[circle(VX, 0, CY, appear=4)], lookv=ICE, sound="hit")
c = W("Don't blink")
S("19_dontblink", c, [A("vera", VX, 0, -16, "evilGrin", faces=[(W("she said"), "smug")], talk=[W("Don't blink"), W("she said") - 1], band="S | 900,000")],
  close(VX, 0, -1.0), vfx=[circle(VX, 0, CY), aura(VX, 0, CY, sparks=20, count=12)], lookv=ICE)
c = W("Her first bolt")
f = fr(W("threw"), c)
S("20_bolt1", c, [A("pip", PX, 0, 90, "scream", clips=[("knockback", W("threw"))], band="F | 0", path=[{"word": W("threw"), "pos": [PX, 0]}, {"u": 1, "pos": [-15, 0]}]),
                  A("vera", VX, 0, -90, "angryTalk", clips=[("castForward", -8)], band="S | 900,000")],
  cam((0, 5.5, 21), (0, 3.6, 0), (-4, 5.5, 19), (-5, 3.6, 0), 50, SHAKE_HIT(f)),
  vfx=[circle(VX, 0, CY), {"type": "bolt", "from": [VX - 1.4, 3.6, 0], "to": [PX + 0.8, 3.4, 0], "color": CY, "start": f - 3, "dur": 14, "width": 0.2},
       {"type": "burst", "pos": [PX + 0.6, 3.4, 0.4], "color": CY, "at": f}, {"type": "flash", "at": f, "dur": 8, "peak": 0.55, "color": "#dff4ff"}],
  crowds=stands("cheer", 0.4), lookv=ICE, sound="whoosh", sfx=[{"type": "thunder", "at": max(0, f - 3), "gain": -2}], punch=[W("threw")])
c = W("It hurt")
S("21_hurt", c, [A("pip", -15, 0, 30, "dizzy", faces=[(W("Then my band"), "grittedAngry")], clips=[("sitFloor", -10)], band="F | 0")],
  cam((-13.6, 2.6, 7.2), (-15, 2.9, 0), (-13.8, 2.7, 6.6), (-15, 3.0, 0), 40), vfx=[{"type": "steam", "pos": [-15, 0.5, 0.5], "count": 10, "spread": 1.6, "rise": 0.05, "size": 1.2, "color": "#bfe6ff", "opacity": 0.35}], lookv=ICE, sound="hit")
c = W("Then my band ticked")
S("22_tick", c, [A("pip", 0, 0, 0, "blank", band=[(None, "F | 0"), (W("Fifty thousand"), "F | 50,000")], glow=[{"word": W("Fifty thousand"), "v": 0}, {"word": W("Fifty thousand") + 1, "v": 0.5}])],
  bandcam(0, 0), sfx=[{"type": "clock_tick", "at": 0, "gain": -3}, {"type": "money", "word": W("Fifty thousand")}], punch=[W("Fifty thousand")])
c = W("Second bolt")
f = 5
S("23_bolt2", c, [A("pip", PX, 0, 62, "grittedAngry", faces=[(W("Two hundred"), "angryFrown")], clips=[("cower", -10)], band=[(None, "F | 50,000"), (W("Two hundred"), "F | 200,000")], glow=[{"f": 0, "v": 0.2}])],
  med(PX, 0, side=-3.5, dist=11.5, push=0.12, shake=SHAKE_HIT(f)),
  vfx=[{"type": "bolt", "from": [14, 4.5, 1], "to": [PX + 0.8, 3.6, 0.3], "color": CY, "start": f - 3, "dur": 12, "width": 0.2}, {"type": "burst", "pos": [PX + 0.8, 3.6, 0.5], "color": CY, "at": f},
       {"type": "flash", "at": f, "dur": 7, "peak": 0.45, "color": "#dff4ff"}], lookv=ICE, sound="whoosh", sfx=[{"type": "thunder", "at": 2, "gain": -3}, {"type": "money", "word": W("Two hundred")}])
c = W("Third. Half a million")
S("24_bolt3", c, [A("pip", PX, 0, 50, "angryFrown", faces=[(W("Half a million"), "smug")], clips=[("showBand", W("Half a million"))], band=[(None, "F | 200,000"), (W("Half a million"), "F | 500,000")], glow=[{"f": 0, "v": 0.3}])],
  close(PX, 0, -1.2, y=3.8, dist=9.6, shake=SHAKE_HIT(4)),
  vfx=[{"type": "bolt", "from": [14, 5, 1], "to": [PX + 0.9, 3.4, 0.4], "color": CY, "start": 1, "dur": 12, "width": 0.22}, {"type": "burst", "pos": [PX + 0.9, 3.4, 0.6], "color": CY, "at": 4},
       {"type": "flash", "at": 4, "dur": 7, "peak": 0.45, "color": "#dff4ff"}, aura(PX, 0, GD, start=fr(W("Half a million"), c), sparks=20, count=10)],
  sound="whoosh", sfx=[{"type": "thunder", "at": 0, "gain": -3}, {"type": "money", "word": W("Half a million")}], punch=[W("Half a million")])
c = W("My power wasn't weak")
S("25_vault", c, [A("pip", PX, 0, 20, "angryTalk", faces=[(W("It was a vault"), "smug")], band="F | 500,000", talk=True, glow=[{"f": 0, "v": 0.35}])],
  close(PX, 0, 1.0), vfx=[circle(PX, 0, GD, appear=fr(W("It was a vault"), c)), aura(PX, 0, GD, sparks=30, count=16)], lookv=GOLD, sfx=[{"type": "riser", "word": W("It was a vault"), "lead": 1.2, "gain": -4}], punch=[W("vault")])
c = W("Every hit I took")
S("26_kept", c, [A("pip", PX, 0, 14, "smug", faces=[(W("I kept"), "angryFrown")], band="F | 500,000", glow=[{"f": 0, "v": 0.4}])],
  cam((PX + 2.5, 1.6, 9.5), (PX, 4.4, 0), (PX + 2.0, 1.6, 8.2), (PX, 4.6, 0), 46), vfx=[circle(PX, 0, GD, r=4.2), aura(PX, 0, GD)], lookv=GOLD, sound="hit")
c = W("She saw my number")
S("27_saw", c, [A("vera", VX, 0, -14, "blank", faces=[(W("my number"), "hollowShock")], band="S | 900,000", look=[-0.05, 0])], close(VX, 0, 1.0), vfx=[circle(VX, 0, CY)], lookv=ICE, sound="whoosh")
c = W("Her hands started shaking")
S("28_shaking", c, [A("vera", VX, 0, -26, "nervous", clips=[("shakeHands", -10)], band="S | 900,000")],
  med(VX, 0, side=-3, dist=10.5, push=0.1, y=3.6, shake=[{"f0": 0, "f1": 60, "ampDeg": [0.1, 0.16], "mode": "random"}]), vfx=[circle(VX, 0, CY)], lookv=ICE)
c = W("She threw everything")
f = fr(W("spear of frost"), c)
S("29_spear", c, [A("vera", VX, 0, -70, "grittedAngry", clips=[("castUpBoth", -6), ("castForward", W("giant spear"))], band="S | 900,000"), A("pip", PX, 0, 70, "angryFrown", band="F | 500,000", glow=[{"f": 0, "v": 0.3}])],
  cam((3, 4.5, 20), (1, 5, 0), (1.5, 4.5, 17), (0, 5, 0), 52, [{"f0": f, "f1": f + 30, "ampDeg": [0.3, 0.6], "mode": "alt", "bursts": 3}]),
  vfx=[circle(VX, 0, CY, r=5.5), {"type": "magicCircle", "pos": [VX - 2.4, 5.2, 0], "radius": 5.2, "color": CY, "tilt": 90, "yaw": -90, "appear": 6}, aura(VX, 0, CY, height=12),
       {"type": "bolt", "from": [VX - 2.6, 5.2, 0], "to": [PX + 0.9, 3.8, 0], "color": CY, "start": f, "dur": 40, "width": 0.5, "jitter": 1.8, "forks": 4, "glow": 9},
       circle(PX, 0, GD, r=3.2), aura(PX, 0, GD, sparks=14, count=8)],
  crowds=stands("stunned", 0), lookv=ICE, sound="hit", sfx=[{"type": "riser_burst", "at": f, "lead": 2.2}, {"type": "thunder", "at": f, "gain": 0}])
c = W("The whole arena went white")
S("30_white", c, [A("pip", PX, 0, 90, "angryFrown", band="F | 500,000"), A("vera", VX, 0, -90, "grittedAngry", clips=[("castForward", -20)], band="S | 900,000")],
  cam((0, 14, 34), (0, 6, -6), (0, 13, 31), (0, 6, -6), 52, [{"f0": 0, "f1": 40, "ampDeg": [0.3, 0.5], "mode": "alt", "decay": 0.9}]),
  vfx=[bell(), {"type": "bolt", "from": [VX - 1.4, 4, 0], "to": [PX + 0.9, 3.8, 0], "color": CY, "start": -4, "dur": 60, "width": 0.6, "jitter": 2, "forks": 5, "glow": 12},
       {"type": "flash", "at": fr(W("white"), c) - 4, "rise": 14, "hold": 60, "dur": 10}], crowds=stands("stunned", 0), lookv=ICE, sfx=[{"type": "thunder", "at": 0, "gain": 1}])
c = W("When it cleared")
S("31_standing", c, [A("pip", PX, 0, 24, "angryFrown", faces=[(W("still standing"), "smug")], band="F | 2,000,000", glow=[{"f": 0, "v": 0.5}])],
  med(PX, 0, side=3, dist=12.5, push=0.2), vfx=[{"type": "flash", "at": -2, "hold": 4, "dur": 34}, circle(PX, 0, GD, r=4.4), aura(PX, 0, GD),
       {"type": "steam", "pos": [PX, 0.5, 1], "count": 16, "spread": 4, "rise": 0.06, "size": 2.0, "color": "#dff4ff", "opacity": 0.3}], lookv=GOLD, sfx=[{"type": "whoosh_air", "at": 0}])
c = W("My band said two million")
S("32_two_million", c, [A("pip", 0, 0, 0, "smug", band=[(None, "F | 500,000"), (W("two million"), "F | 2,000,000")], glow=[{"f": 0, "v": 0.5}])], bandcam(0, 0), vfx=[aura(0, 0, GD, sparks=16, count=8)], lookv=GOLD,
  sfx=[{"type": "money", "word": W("two million")}], punch=[W("two million")])
c = W("Hers said nine")
S("33_hers", c, [A("vera", 0, 0, 0, "worried", clips=[("shakeHands", -10)], band="S | 900,000")],
  cam((2.2, 4.0, 5.4), (0.3, 3.3, 0.4), (2.0, 4.0, 4.9), (0.3, 3.3, 0.4), 30), lookv=ICE, sfx=[{"type": "click", "at": 2}])
c = W("I raised my hand")
S("34_raise", c, [A("pip", PX, 0, 40, "angryFrown", clips=[("handUpQuick", W("raised"))], band="F | 2,000,000", glow=[{"f": 0, "v": 0.5}])],
  med(PX, 0, side=3, dist=11.5, push=0.1, y=4.6), vfx=[circle(PX, 0, GD, r=4.4), aura(PX, 0, GD), {"type": "magicCircle", "pos": [PX + 0.5, 8.4, 0.6], "radius": 2.6, "color": GD, "tilt": 20, "appear": fr(W("raised"), c) + 3}],
  lookv=GOLD, sound="whoosh", sfx=[{"type": "riser", "at": 0, "gain": -3}])
c = W("Gold light filled")
S("35_gold", c, [A("pip", PX, 0, 90, "angryFrown", clips=[("handUpQuick", -20)], band="F | 2,000,000", glow=[{"f": 0, "v": 0.6}]), A("vera", VX, 0, -90, "hollowShock", clips=[("cower", 6)], band="S | 900,000")],
  cam((0, 16, 30), (0, 4, -4), (0, 12, 25), (0, 4, -4), 52), vfx=[bell(), circle(0, 0, GD, r=15, appear=0, spin=0.6), circle(PX, 0, GD, r=4.4), aura(PX, 0, GD, height=16, count=40, sparks=70, radius=2.6),
       {"type": "embers", "count": 500, "box": [70, 26, 50], "centre": [0, 12, -4], "size": 0.2, "gain": 1.4, "hot": "#fff3b4", "cool": "#ffd060"}],
  crowds=stands("stunned", 0, front=True), lookv=GOLD, sound="hit")
c = W("Vera closed her eyes")
S("36_closed", c, [A("vera", VX, 0, -18, "worried", faces=[(W("closed"), "deadpan")], clips=[("cower", W("closed"))], band="S | 900,000", blink=False)], close(VX, 0, -1.0, y=4.0),
  vfx=[{"type": "embers", "count": 160, "box": [20, 12, 14], "centre": [VX, 6, 0], "size": 0.16, "gain": 1.3, "hot": "#fff3b4", "cool": "#ffd060"}], lookv=GOLD)
c = W("I threw it all")
f = fr(W("at the bell"), c)
S("37_throw", c, [A("pip", PX, 0, 164, "grittedAngry", clips=[("handUpQuick", -20), ("castForward", W("threw it"))], band="F | 2,000,000", glow=[{"f": 0, "v": 0.6}, {"f": f + 6, "v": 0}])],
  cam((PX - 4, 6, 10), (-1, 6, -18), (PX - 3, 6, 7.5), (-1, 6.4, -18), 50, SHAKE_HIT(f + 4)),
  vfx=[bell([(f + 4, 2.0)]), SIGN, circle(PX, 0, GD, r=4.4, until=f + 8), aura(PX, 0, GD, until=f + 6),
       {"type": "bolt", "from": [PX + 0.4, 3.8, -1.4], "to": [0, 6.6, -17.4], "color": GD, "start": f, "dur": 16, "width": 0.5, "jitter": 1.4, "forks": 4, "glow": 9},
       {"type": "burst", "pos": [0, 6.6, -17], "color": GD, "at": f + 4, "count": 40, "ringSize": 10, "core": 10}],
  crowds=stands("stunned", 0), lookv=GOLD, sound="whoosh", sfx=[{"type": "thunder", "at": f, "gain": -2}, {"type": "bell", "at": f + 4, "gain": 2}], punch=[W("at the bell")])
c = W("It rang so loud")
S("38_loud", c, [], cam((2.5, 3.6, -5), (0.3, 8, -18), (1.8, 3.6, -7), (0.3, 8.2, -18), 52, [{"f0": 0, "f1": 70, "ampDeg": [0.5, 0.9], "mode": "alt", "bursts": 4}]),
  vfx=[bell([(-8, 2.2), (14, 2.0), (36, 1.8)]), {"type": "flash", "at": 0, "dur": 10, "peak": 0.5, "color": "#fff0c0"},
       {"type": "embers", "count": 260, "box": [40, 20, 30], "centre": [0, 9, -14], "size": 0.2, "gain": 1.4, "hot": "#fff3b4", "cool": "#ffd060"}],
  crowds=stands("stunned", 0), lookv=GOLD, sfx=[{"type": "bell", "at": 12, "gain": 2}, {"type": "bell", "at": 34, "gain": 0}])
c = W("For the first time")
S("39_for_an_f", c, [A("pip", PX, 0, 10, "blank", faces=[(W("it rang for"), "bigHappy")], band="F | 0", look=[0.05, -0.03])],
  close(PX, 0, 1.0, push=0.05), vfx=[bell([(-30, 1.6), (4, 1.4)])], crowds=stands("stunned", 0), lookv=GOLD, sfx=[{"type": "bell", "at": 4, "gain": -4}], punch=[W("an F")])
c = W("Then the bell split")
f = fr(W("split"), c)
S("40_split", c, [], cam((0, 6, 0), (0, 7.6, -18), (0, 6, -4), (0, 7.6, -18), 50, SHAKE_HIT(f)), vfx=[bell([(-40, 1.2)], split=f), {"type": "burst", "pos": [0, 7.5, -17], "color": GD, "at": f, "count": 34}],
  crowds=stands("stunned", 0), sound="hit", sfx=[{"type": "pop_c", "at": f}, {"type": "riser_fear", "at": 0, "gain": -6}])
c = W("Inside, a name")
S("41_name", c, [], cam((0.6, 7.4, -8.5), (0, 8.2, -18), (0.3, 7.8, -11.5), (0, 8.25, -18), 40), vfx=[bell(split=-40)], crowds=stands("stunned", 0), punch=[W("carved")])
c = W("Not the headmaster's")
S("42_tower", c, [], cam((0, 6, -10), (0, 44, -71), (0, 6, -14), (0, 47, -71), 50), crowds=stands("stunned", 0), sound="whoosh")
c = W("The janitor's")
S("43_janitors", c, [A("janitor", -15.5, -24, 16, "dotSmile", faces=[(W("He put down"), "happyArcs")], look=[0.04, 0])], close(-15.5, -24, 1.0, push=0.1), vfx=[BROOM | {"follow": -1, "items": [dict(i, pos=[i["pos"][0] + 5.5, i["pos"][1], i["pos"][2] + 1]) for i in BROOM["items"]]}],
  crowds=stands("stunned", 0), sound="hit", punch=[W("janitor's")])
c = W("He put down his broom")
S("44_broom", c, [A("janitor", -15.5, -24, None, "happyArcs", clips=[("walk", -100)], to=[-11.5, -18])],
  cam((-9, 4.6, -8), (-14, 3.4, -22), (-8, 4.6, -6.5), (-12, 3.4, -19), 46),
  vfx=[{"type": "props", "items": [{"shape": "cyl", "pos": [-18, 0.12, -24.5], "size": [0.09, 5.4, 0.09], "color": "#8a6a42", "rotZ": 90}, {"shape": "box", "pos": [-20.9, 0.3, -24.5], "size": [0.6, 0.5, 1.3], "color": "#d8c070"}]}],
  crowds=stands("stunned", 0), sfx=[{"type": "pop_soft", "at": 6}])
shots[-1]["actors"][0].pop("yaw")
c = W("Sixty years")
S("45_sixty", c, [A("janitor", -4, -6, 12, "dotSmile", faces=[(W("he said", 0, c), "halfTalk")], talk=[W("Sixty years"), W("Sixty years") + 1])], close(-4, -6, -1.0), vfx=[bell(split=-60)], crowds=stands("stunned", 0))
c = W("I was waiting")
S("46_waiting", c, [A("janitor", -1.5, -3, 60, "dotSmile", talk=True), A("pip", PX, 0, -110, "blank", faces=[(W("hit back"), "puppyEyes")], band="F | 0"), A("vera", 6.5, 2, -80, "worried", band="S | 900,000")],
  cam((-1, 5, 13), (-2.5, 4.2, -1), (-1.4, 5, 11), (-2.8, 4.2, -1), 46), vfx=[bell(split=-60)], crowds=stands("stunned", 0))
c = W("Then his band lit up")
f = fr(W("lit up"), c)
S("47_lit", c, [A("janitor", 0, 0, 0, "dotSmile", band=[(None, "F |"), (W("lit up"), "F | 9,999,999,999,999")], glow=[{"f": f, "v": 0}, {"f": f + 8, "v": 0.7}])],
  bandcam(0, 0), vfx=[aura(0, 0, GD, start=f, sparks=40, count=24), circle(0, 0, GD, r=5, appear=f)], crowds=[], lookv=GOLD,
  sound="hit", sfx=[{"type": "riser", "at": f, "lead": 1.6}, {"type": "bell_pop", "at": f}], punch=[W("lit up")])
c = W("It had more digits")
S("48_digits", c, [A("pip", PX, 0, 16, "blank", faces=[(W("than mine"), "hollowShock")], band="F | 0", look=[0.05, -0.02], blink=False)],
  close(PX, 0, 1.0, push=0.1), vfx=[{"type": "embers", "count": 200, "box": [24, 14, 16], "centre": [PX, 6, 0], "size": 0.16, "gain": 1.3, "hot": "#fff3b4", "cool": "#ffd060"}],
  crowds=stands("stunned", 0), lookv=GOLD, punch=[W("than mine")])

# words shown in white instead of yellow: the power, the numbers, the twist
KEY = []
for ph in ["bell ranks", "didn't ring", "S rank", "nine hundred thousand", "Nothing", "F rank", "zero", "Zero", "Fifty thousand", "Two hundred thousand", "Half a million", "vault", "two million", "split", "janitor's", "Sixty years", "more digits"]:
    i = W(ph)
    KEY += list(range(i, i + len(ph.split())))
for s in shots:   # the catalogue has no "halfTalk": use the calm talking face
    for a in s["actors"]:
        for fc in a["faces"]:
            if fc["v"] == "halfTalk":
                fc["v"] = "dotSmile"
story = {"audio": "audio/bell-zero.wav", "width": 720, "height": 1280, "captionStyle": "gold", "names": ["Vera", "Zero", "Grandma"], "sfx": [], "keywords": sorted(set(KEY)), "endHoldFrames": 40, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(len(shots), "shots,", len(TOK), "words")
