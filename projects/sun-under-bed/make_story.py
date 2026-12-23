"""The sun is hiding under my bed (23/12, 50 s version asked by the owner; the 1 min 40 s one is in commit 8915678): first story with the winter town, the living light (littleSun), the night creatures
(shades) and the Long Night. Run: python make_story.py, then scripts/build-video.ts."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *
init(__file__)

NIGHT = dict(lookName="WINTER_NIGHT")
ROOM, DARKROOM = dict(set="winterRoom", lookName="NIGHT_ROOM"), dict(set="winterRoom", lookName="NIGHT_ROOM", setParams={"lamp": False})
ROOF, ROOFX = dict(set="winterRoofs", **NIGHT), dict(set="winterRoofs", setParams={"moon": None, "lamps": False}, **NIGHT)
STREET = dict(set="winterStreet", **NIGHT)
GARDEN = dict(set="winterGarden", **NIGHT)
DAWNP = {"moon": None, "stars": False}
DAWN = dict(set="winterRoofs", lookName="WINTER_DAWN", setParams=DAWNP)
KID = [{"f": 0, "v": 0.72}]
OLD = [{"f": 0, "v": 0.94}]
SHIRTS = ["#6a8fd8", "#d86a6a", "#f2ead8", "#7ab88a", "#c88ad0", "#e8b45a", "#5a6aa8", "#e88aa0"]
nieve = lambda **kw: {"type": "snowfall", **kw}
roca = dict(rocks=0, cracks=False)
ROOFS = [(-20, -5, 13, 11, -1.6), (19, -8, 12, 11, -0.8), (-11, -24, 13, 10, -2.8), (8, -27, 14, 11, -1.8), (-31, -26, 13, 11, -3.4), (28, -30, 13, 11, -2.6), (-3, -46, 15, 11, -4.0), (-24, -48, 13, 10, -3.2), (20, -50, 14, 11, -3.6)]
w = lambda i, plus=0, **kw: {"word": i, "plus": plus, **kw}


_S = S
def S(*a, **k):
    """inside the house Pip wears no shoes: that is why the sun can see the socks"""
    if k.get("set") == "winterRoom":
        for q in a[2]:
            if q["character"] == "pip":
                q["character"] = "pip_socks"
    return _S(*a, **k)
def sol(keys, faces="smile", talk=None, **kw):
    """the little sun: keys [(frame or {"word"}, pos, size, extras)]; faces: one name or [(word, name)] after the first name"""
    ks = []
    for k in keys:
        t, pos, size = k[0], k[1], k[2]
        ks.append({**(t if isinstance(t, dict) else {"f": t}), "pos": list(pos), "size": size, **(k[3] if len(k) > 3 else {})})
    first, *rest = [faces] if isinstance(faces, str) else faces
    d = {"type": "littleSun", "keys": ks, "faces": [{"f": 0, "v": first}] + [{"word": a, "v": b} if not isinstance(a, tuple) else {"f": a[0], "v": b} for a, b in rest], **kw}
    if talk:
        d["talkWords"] = talk
    return d


def gente(n, which, seed=1, cheer=0.0, mood="worried", facing=0, **kw):
    """people standing on the roofs: n for each roof of `which`"""
    out = []
    for i in which:
        x, z, a, d, y = ROOFS[i]
        out.append({"palette": "water", "count": n, "area": [x - a / 2 + 1.4, z - d / 2 + 1.6, x + a / 2 - 1.4, z + d / 2 - 1.4], "y": y, "facing": facing, "cheer": cheer, "mood": mood, "seed": seed + i, "shirts": SHIRTS, **kw})
    return out


TECHOS = [[x, y + 0.2, z, a, d] for x, z, a, d, y in ROOFS] + [[0, 0.1, -5.6, 17, 3.5]]
BED = (2.5, 0.86, -4.2)     # under the bed, at the front
DEEP = (2.6, 0.8, -5.4)     # under the bed, against the wall
vaho = lambda *at, **kw: {"type": "breath", "at": [list(q) for q in at], **kw}
night = lambda keys, **kw: {"type": "longNight", "keys": keys, **kw}
shake = lambda f0, f1, a=0.5: {"f0": f0, "f1": f1, "ampDeg": [a * 0.6, a], "mode": "alt", "decay": 0.9}
ks = lambda *k: {"keys": [dict(zip(("f", "pos", "target", "ease"), q)) if not isinstance(q[0], dict) else {**q[0], **dict(zip(("pos", "target", "ease"), q[1:]))} for q in k]}

# ================================================================== the hook
S("00_bed", "The sun is hiding", [A("pip", -0.85, -0.5, 146, "hollowShock", clips=[("lookUnder", -20)])],
  {"fov": 44, **ks((0, (1.5, 1.5, 6.4), (1.7, 1.0, -4)), ({"u": 1}, (2.5, 1.0, 1.6), (2.4, 0.62, -4), "easeInOutSine"))},
  vfx=[sol([(0, BED, 0.8), (22, BED, 0.8, {"shake": 0.05})], ["worried", (W("under my bed"), "small")], shadow=True, light=26, looks=[{"f": 0, "v": [-0.6, 0]}, {"f": 26, "v": [0.6, 0.1]}]), chispas("#ffb050", (2, 2, -1), (12, 5, 9), 50)],
  sfx=[{"type": "pop_soft_in", "at": 2}], **DARKROOM)
c = W("And something huge")
S("01_huge", c, [], {"fov": 58, **ks((0, (-2.2, 2.0, 13), (1, 26, -60)), ({"u": 1}, (-1.6, 2.2, 9), (0.5, 24, -60)))
   , "shake": [shake(6, 16, 0.7), shake(30, 42, 0.9), shake(52, 64, 1.1)]},
  vfx=[night([{"f": 0, "pos": [4, -8, -128], "scale": 0.72, "lean": 14, "head": 26, "R": [-30, 26, 26], "L": [27, 36, 24], "pinchR": 0.25}, {"u": 1, "pos": [2, -8, -96], "scale": 0.72, "lean": 18, "head": 30, "R": [-24, 20, 34], "L": [30, 26, 20], "pinchR": 0.6}]),
       {"type": "lampLights", "lamps": [{"pos": [-7.5, 0, 1]}, {"pos": [7.5, 0, -12], "offWord": W("down my street")}, {"pos": [-7.5, 0, -25], "off": 14}, {"pos": [7.5, 0, -38], "off": 4, "light": 0}]}, nieve(count=1300)],
  setParams={"lamps": False, "moon": None}, sfx=[{"type": "riser_fear", "at": 0, "gain": -4}, {"type": "hit", "at": 8}, {"type": "hit", "at": 32}, {"type": "hit", "at": 54}], **STREET)
S("02_him", "to get him", [], cam((1.4, 1.0, 0.8), (2.4, 0.5, -4.4), (1.6, 0.95, 0.0), (2.4, 0.5, -4.4), 36),
  vfx=[sol([(0, BED, 0.8), (3, BED, 0.74, {"shake": 0.12}), (12, DEEP, 0.66, {"shake": 0.1})], ["shock"], shadow=True, squash=[1])], sfx=[{"type": "pop_b", "at": 0}], **DARKROOM)

# ================================================================== how he came
c = W("He came in")
S("03_window", c, [A("pip", -0.3, -0.9, -112, "eyesClosedTalk", clips=[("startle", W("window last night"))], faces=[(W("my window"), "hollowShock")])],
  cam((-0.6, 4.6, 11.4), (-2.7, 4.3, -5), (-0.8, 4.2, 10.2), (-2.5, 3.6, -5), 54),
  vfx=[sol([(0, (-11, 17, -34), 0.7), (w(W("window last night"), 2), (-6.2, 6.2, -7.6), 0.72, {"ease": "easeInQuad"}), (w(W("window last night"), 14), (-5.0, 0.72, -2.4), 0.72, {"ease": "easeInQuad"}), (w(W("window last night"), 28), (-3.6, 0.72, -0.6), 0.72, {"hop": 2.2})], ["shock"], shadow=True, light=30, squash=[]),
       chispas("#ffb050", (-3, 3, -2), (10, 7, 9), 60)], sfx=[{"type": "whoosh_air", "at": 0}, {"type": "bell_pop", "word": W("last night")}], punch=[W("window last night")], **ROOM)
c = W("Nice socks")
S("08_socks", c, [A("pip", 1.0, 0.2, -14, "deadpan")], cam((-0.5, 1.2, 10.4), (-0.15, 1.0, 0.6), (-0.4, 1.1, 9.2), (-0.1, 0.95, 0.6), 44),
  vfx=[sol([(0, (-1.5, 0.76, 0.6), 0.76, {"turn": 34}), (30, (-1.4, 0.76, 0.6), 0.76, {"turn": 24})], ["deadpan", (W("he said", 0), "smirk")], talk=[c, c + 1], shadow=True, light=13, looks=[{"f": 0, "v": [0.9, 0.7]}])], punch=[W("socks")], **ROOM)
c = W("and he rolled")
S("09_rolls", c, [A("pip", -1.3, 0.2, 144, "blank", clips=[("lookUnder", at_frame(14))])], cam((1.6, 1.3, 7.6), (1.4, 1.1, -3), (1.8, 1.1, 6.4), (1.7, 0.95, -4), 44),
  vfx=[sol([(0, (0.9, 0.76, 0.5), 0.76, {"tilt": 0}), (5, (0.6, 0.76, 0.6), 0.76, {"tilt": 25}), (24, (1.9, 0.76, -3.4), 0.76, {"tilt": -560, "ease": "easeInOutSine"}), (32, DEEP, 0.74, {"tilt": -720})], ["squeeze", ((26,), "small")], shadow=True)], sfx=[{"type": "whoosh_short", "at": 4}, {"type": "pop_soft", "at": 27}], **ROOM)

# ================================================================== no morning
c = W("So the sun didn't")
S("10_nomorning", c, [], {"fov": 54, **ks((0, (-16, 15, 26), (2, 0, -40)), ({"u": 0.7}, (-10, 11.5, 22.5), (2, 13, -40), "easeInOutSine"), ({"u": 1}, (-9, 11, 22), (2, 14, -40), "easeOutQuad"))}, vfx=[nieve(box=[70, 40, 60], centre=[-6, 14, 0], count=1200)], sound="whoosh", **{**ROOF, "setParams": {**ROOF.get("setParams", {}), "moon": [150, 250, -900], "moonSize": 78}})
hud("So the sun", "8:00 AM", "still night", HUD_INFO, 1.5)
c = W("By noon")
S("15_noon", c, [A("baker", 0.6, 2, None, "nervous", clips=[("freezing", -20), ("walk", -30)], path=[{"u": 0, "pos": [1.6, -5]}, {"u": 1, "pos": [0.4, 2.5]}])], cam((-2.6, 3.4, 13), (0.6, 4.4, -4), (-2.2, 3.2, 11.6), (0.6, 4.2, -3), 48),
  vfx=[nieve(count=2200, wind=[14, 3], size=0.16)], sfx=[{"type": "whoosh_air", "at": 0}], **STREET)
hud("it was minus thirty", "noon", "-30°", "#6AC8FF", 1.4)
c = W("My little sister Poppy")
S("16_poppy", c, [A("poppy", 0, 0, 0, "nervous", scale=KID, clips=[("freezing", -20), ("rest", W("stopped shivering"))], faces=[(W("stopped shivering"), "blank")])], close(0, 0, 0.7, y=2.9, dist=7.6, plano="tres_cuartos"),
  vfx=[{"type": "backlight", "color": "#6a9cff", "intensity": 1.6}, chispas("#cfe2ff", (0, 3, 2), (10, 6, 6), 36, kind="dust")], sfx=[{"type": "hit", "word": W("stopped shivering")}], punch=[W("stopped shivering")], **DARKROOM)
c = W("Nana said")
S("17_nana", c, [A("nana", 1.5, -0.5, -30, "worried", talk=[W("that's the bad"), W("bad part") + 1], scale=OLD, clips=[("reachForward", -10)]), A("poppy", -0.9, 0.8, 8, "blank", scale=KID)], cam((1.6, 3.9, 9.4), (0.4, 3.4, 0), (1.2, 3.8, 8.2), (0.4, 3.5, 0), 38), **DARKROOM)

# ================================================================== he won't go up
c = W("Please go up")
S("18_please", c, [A("pip", 2.7, 0.7, 184, "puppyEyes", talk=[c, c + 2], clips=[("lookUnder", -24)])], cam((1.6, 0.95, -7.5), (1.95, 0.62, -3), (1.7, 0.9, -7.3), (1.95, 0.62, -3), 56),
  vfx=[sol([(0, (1.35, 0.55, -4.7), 0.52, {"turn": 0}), ({"u": 1}, (1.35, 0.55, -4.7), 0.52, {"turn": 14})], ["sad"], shadow=True, looks=[{"f": 0, "v": [0.7, 0.6]}], light=9, rays=0.12)], **DARKROOM)
c = W("Is anybody awake")
S("19_asks", c, [], cam((2.0, 0.95, 1.2), (2.5, 0.42, -4.6), (2.2, 0.9, 0.2), (2.5, 0.42, -4.6), 34),
  vfx=[sol([(0, DEEP, 0.7), (3, DEEP, 0.7), (12, (2.4, 0.76, -4.6), 0.72)], ["small", ((3,), "sad")], talk=[c, c + 2], shadow=True, looks=[{"f": 0, "v": [-0.7, 0.4]}, {"f": 5, "v": [0, -0.3]}])], **DARKROOM)
c = W("I said no")
S("20_no", c, [A("pip", 0, 0, 0, "worried", faces=[(c + 2, "blank")], clips=[("sadSlump", c + 1)])], close(0, 0, 0.7, plano="detalle"), vfx=[{"type": "backlight", "color": "#ffb050", "intensity": 0.8}], **DARKROOM)
c = W("He turned his face")
S("21_wall", c, [], cam((1.4, 1.0, 0.6), (2.6, 0.5, -5), (1.2, 1.05, 1.6), (2.5, 0.6, -5), 36),
  vfx=[sol([(0, DEEP, 0.72, {"turn": 0, "power": 1}), (6, DEEP, 0.72, {"turn": 0, "power": 1}), (26, DEEP, 0.66, {"turn": 172, "power": 0.5})], ["cry"], shadow=True)], **DARKROOM)

# ================================================================== the throw
c = W("So I threw him")
T = 14
S("23_throw", c, [A("pip", 0, 2, 12, "grittedAngry", clips=[("throwUp", at_frame(0)), ("lookUpAwe", at_frame(40))], faces=[(c + 2, "scream"), (W("at the sky"), "bigHappy")])], {"fov": 50, **ks((0, (3.0, 1.6, 11.5), (0, 3.2, 1)), (12, (2.8, 1.4, 11), (0, 3.4, 1)), (26, (2.6, 1.4, 12.0), (0, 6.6, 0), "easeOutQuad"), ({"u": 1}, (2.5, 1.4, 12.2), (0, 7.0, 0))), "shake": [shake(13, 25, 0.9)]},
  vfx=[sol([(0, (0.1, 3.0, 3.9), 0.76), (9, (0.2, 1.7, 4.4), 0.72), (11, (0.2, 1.7, 4.4), 0.72), (13, (0, 7.2, 2.2), 0.8, {"ease": "easeInQuad"}), (46, (-1.2, 52, -6), 0.8, {"ease": "easeOutQuad"})], ["squeeze", ((12,), "shock")], squash=[13], light=18),
       onda(0, 2, "#ffb050", at=13, size=0.9, **roca), estela([(0, 7, 2.2), (-0.4, 22, -1), (-1.2, 50, -6)], "#ff9a3a", 13, 26), nieve()], sfx=[{"type": "whoosh_air", "at": 11}, {"type": "hit", "at": 13}], **ROOF)
c = W("He went up")
S("24_forty", c, [A("pip", 0, 1, 0, "bigHappy", clips=[("lookUpAwe", -30)])], cam((3.0, 34, 9), (0, 8, 0), (2.4, 35, 7.5), (0, 10, 0), 56),
  vfx=[sol([(0, (0.4, 8, 0), 0.8), (w(W("forty feet"), 4), (0.2, 25, 0.6), 0.8, {"ease": "easeOutQuad"}), (w(W("forty feet"), 12), (0.2, 24.6, 0.6), 0.8, {"ease": "easeInQuad"}), (w(W("forty feet"), 27), (0.6, 5, 0.6), 0.8, {"ease": "easeInQuad"})], ["squeeze", (W("forty feet"), "smile"), (W("forty feet") + 1, "worried")]), nieve(centre=[0, 20, 0])], **ROOF)
hud("He went up", "height", "40 ft", HUD_INFO, 1.2)
c = W("Good arm")
S("27_arm", c, [], cam((2.6, 1.7, 7.6), (2.4, 0.3, 1.8), (2.5, 1.6, 7.0), (2.4, 0.3, 1.8), 34), vfx=[sol([(0, (2.3, 2.6, 1.8), 0.78, {"tilt": 16}), (3, (2.4, 0.5, 1.8), 0.78, {"tilt": 16, "ease": "easeInQuad"})], ["squeeze", ((5,), "deadpan"), (c + 2, "smirk")], talk=[c, c + 1], light=4, squash=[3]), nieve()], punch=[c + 1], sfx=[{"type": "hit", "at": 2, "gain": -3}], **ROOF)

# ================================================================== the Long Night
c = W("Then the streetlights")
L1 = W("one by one")
S("33_lights", c, [], cam((0.6, 6.0, 29), (0, 8.2, -30), (0.2, 5.6, 25), (0, 8.2, -30), 54),
  vfx=[{"type": "lampLights", "halo": 1.5, "lamps": [{"pos": [-7.5, 0, 1], "offWord": L1 + 2, "light": 70}, {"pos": [7.5, 0, -12], "offWord": L1 + 1, "light": 60}, {"pos": [-7.5, 0, -25], "offWord": L1, "light": 60}, {"pos": [7.5, 0, -38], "offWord": c + 3, "light": 40}, {"pos": [-7.5, 0, -51], "offWord": c + 2, "light": 0}]}, nieve()],
  look_={"lights": {"hemi": {"sky": "#5f80d0", "ground": "#28345c", "intensity": 0.42}, "key": {"color": "#a8c0ff", "intensity": 0.9, "from": [-0.62, 0.72, -0.42], "shadow": True}}},
  setParams={"lamps": False, "moon": None, "dark": 0.8}, sfx=[{"type": "click", "word": c + 2}, {"type": "click", "word": c + 3}, {"type": "click", "word": L1}, {"type": "click", "word": L1 + 1}, {"type": "click", "word": L1 + 2}], **STREET)
c = W("The Long Night")
S("35_night", c, [A("pip", 0, 3, 180, "hollowShock")], {"fov": 58, **ks((0, (1.5, 2.4, 14), (0, 18, -40)), ({"u": 1}, (1.2, 1.8, 11.4), (0, 21, -40))), "shake": [shake(0, 18, 1.0)]},
  vfx=[night([{"f": 0, "pos": [0, -22, -118], "lean": 8, "head": 14, "eyes": 0, "R": [-26, 22, 24], "L": [28, 30, 22]}, {"f": 3, "eyes": 0}, {"f": 8, "eyes": 1, "ease": "backOut"}, {"u": 1, "pos": [0, -22, -112], "lean": 16, "head": 28, "R": [-24, 28, 32], "L": [28, 38, 28], "pinchR": 0.3}]), nieve()], sound="hit", sfx=[{"type": "thunder", "at": 0, "gain": -4}], **ROOFX)
c = W("taller than")
S("36_taller", c, [], {"fov": 62, **ks((0, (-3, 3, 14), (0, 6, -40)), ({"u": 1}, (-2.4, 2.6, 13), (0, 52, -60), "easeInOutSine"))},
  vfx=[night([{"f": 0, "pos": [0, -14, -100], "lean": 4, "head": 18, "R": [-24, 24, 26], "L": [25, 24, 26]}]), {"type": "nightClouds", "y": 40, "centre": [0, -92], "r": 60}, nieve()], sfx=[{"type": "riser", "at": 0, "gain": -5}], **{**STREET, "setParams": {"lamps": False, "moon": None, "dark": 0.8}})
c = W("and it wanted")
S("38_candle", c, [A("pip", -2.0, 0.4, 180, "grittedAngry", clips=[("shield", W("like a birthday"))])], cam((2.2, 3.6, 15), (0.2, 3.0, -10), (1.9, 3.4, 14), (0.2, 3.5, -10), 56),
  vfx=[sol([(0, (1.9, 1.0, -3.6), 1.0), (w(W("blow him out"), 0), (1.9, 1.0, -3.6), 1.0, {"power": 1}), (w(W("birthday candle"), 0), (2.1, 0.9, -3.2), 0.85, {"power": 0.45, "tilt": -16, "shake": 0.08}), ({"u": 1}, (2.1, 0.9, -3.2), 0.85, {"power": 0.7, "tilt": -10})], ["shock"], light=6, face=[2, 2, 14]),
       night([{"f": 0, "pos": [0, -34, -58], "scale": 0.62, "lean": 24, "head": 22, "R": [-24, 50, 26], "L": [24, 50, 26], "mouth": 0}, {"word": W("blow him out"), "mouth": 0.1}, {"word": W("birthday candle"), "pos": [0, -36, -52], "lean": 29, "head": 14, "mouth": 0.42}]), nieve(wind=[2, 7])], sfx=[{"type": "whoosh_air", "word": W("birthday candle")}], **ROOFX)

# ================================================================== why
c = W("Why won't you")
S("39_why", c, [A("pip", 0, 0, 24, "grittedAngry", faces=[(c + 1, "scream"), (c + 2, "grittedAngry"), (W("go home"), "scream"), (W("I yelled"), "worried")], clips=[("yell", at_frame(0)), ("yell", W("go home"))])], close(0, 0, 0.8, plano="tres_cuartos", dist=9), vfx=[contraluz("#6a8cff", 1.6), vaho((0.4, 3.65, 1.0), every=22), nieve()], punch=[W("go home")], **ROOFX)
SUNSET = dict(set="beach", lookName="GOLDEN_HOUR")
gold = [{"palette": "fire", "count": 46, "area": [-17, -34, 17, -18], "facing": 180, "cheer": 0.0, "seed": 4, "mood": "calm", "shirts": ["#e8604a", "#f2c230", "#4ab0b8", "#f2ead8", "#8a5ab0"]}]
c = W("People clap when")
S("43_clap", c, [A("anna", -1.7, -36, 176, "happyArcs", clips=[("sitFloor", -10), ("clapLoop", -8)]), A("tom", 1.7, -36.4, 184, "happyArcs", clips=[("sitFloor", -10), ("clapLoop", -3)])], cam((0, 3.4, -48), (0, 2.0, -32), (0, 2.3, -46.6), (0, 1.6, -34), 46),
  vfx=[chispas("#ffc060", (0, 4, -40), (16, 8, 10), 40)], crowds=[{**gold[0], "area": [-16, -31, 16, -20], "count": 48, "cheer": 0.45, "mood": "cheer"}], sfx=[{"type": "crowd_cheer", "at": 0, "dur": 1.6, "gain": -4}], lookName="GOLDEN_HOUR", set="beach", setParams={"umbrellas": []}, look_={"lights": {"hemi": {"sky": "#ffd0a0", "ground": "#a87850", "intensity": 1.3}, "key": {"color": "#ffb060", "intensity": 3.4, "from": [0.1, 0.3, -1], "shadow": True}}}, shadow={"focus": [0, 0, -32], "extent": 40})
c = W("leave he said")
S("42_leaving", c, [], cam((-2, 9.5, -4), (0, 9.4, -100), (-1.2, 9.0, -8), (0, 8.4, -100), 46), vfx=[sol([(0, (0, 15, -190), 21), ({"u": 1}, (0, 10, -190), 21)], ["sleepy"], light=0.0001, rays=0.5)], crowds=[{**gold[0], "area": [-15, -41, 15, -24], "count": 40, "cheer": 0.8}], **{**SUNSET, "setParams": {"umbrellas": []}})
c = W("Nobody's ever there")
S("45_nobody", c, [], cam((0, 5.4, 2), (0, 6, -100), (0, 6.6, 8), (0, 6, -100), 48),
  vfx=[sol([(0, (0, -14, -190), 20, {"power": 0.8}), (w(W("there when")), (0, 6, -190), 20, {"power": 0.9}), (w(W("I arrive")), (0, 12, -190), 20), ({"u": 1}, (0, 12, -190), 20)], ["laugh", (W("there when"), "smile"), (W("I arrive"), "small"), (W("arrive"), "sad")], light=0.0001, rays=0.4, looks=[{"f": 0, "v": [0, 0]}, {"word": W("there when"), "v": [-1, 0.4]}, {"word": W("I arrive"), "v": [1, 0.4]}, {"word": W("arrive"), "v": [0, 0.8]}])],
  set="beach", lookName="WINTER_DAWN", setParams={"umbrellas": [], "tower": True})

# ================================================================== everybody up
c = W("So I rang every")
S("48_rang", c, [A("pip", 3.0, -5.0, 132, "grittedAngry", clips=[("bangDoor", -8)])], cam((11.6, 3.5, -1.6), (3.2, 3.5, -6.4), (10.9, 3.5, -2.0), (3.2, 3.5, -6.4), 42), vfx=[nieve()], sfx=[{"type": "bell_pop", "at": 3}, {"type": "bell_pop", "at": 10}], **GARDEN)
c = W("doorbell in town")
S("49_doors", c, [A("pip", 0, 0, None, "scream", clips=[("runLeaning", -8)], path=[{"u": 0, "pos": [4.6, -16]}, {"u": 1, "pos": [-3.4, -3]}])], cam((-4.6, 5.8, 13), (0.6, 4.6, -16), (-4.2, 5.4, 11.8), (0.6, 4.4, -14), 50), vfx=[nieve()], sfx=[{"type": "bell_pop", "at": 0}, {"type": "bell_pop", "word": W("in town", 0), "gain": -3}], **{**STREET, "setParams": {"dark": 0}})
c = W("Four hundred people climbed")
ALL = range(9)
S("50_climb", c, [], cam((-3, 6.0, -8.4), (0, -2.0, -36), (3.4, 10.5, -8.4), (0, -4, -38), 56), vfx=[nieve(box=[90, 40, 80], centre=[0, 12, -15], count=1500)], crowds=gente(26, ALL, rise=[2, 58]), sound="whoosh", **ROOFX)
hud("Four hundred people climbed", "on the roofs", "400", HUD_OK, 1.4)
c = W("In pajamas")
S("52_pajamas", c, [A("baker", 0, 0, 0, "awkward", clips=[("freezing", -8)])], cam((0.8, 1.2, 9.6), (0, 2.6, 0), (0.6, 2.4, 9.2), (0, 3.6, 0), 40), vfx=[vaho((0, 3.65, 0.9)), nieve()], crowds=gente(26, [2, 3]), punch=[c + 1], **ROOFX)
c = W("At minus sixty")
S("53_sixty", c, [A("nana", 0, 0, 0, "blank", scale=OLD, faces=[(c + 1, "angryTalk"), (c + 2, "grittedAngry")], clips=[("freezing", -20), ("heroStance", c + 1)])], close(0, 0, 0.7, y=3.8, plano="contrapicado"), vfx=[vaho((0, 3.65, 0.9), every=30), nieve(count=2200, wind=[14, 3], size=0.15)], crowds=gente(26, [2, 3]), sfx=[{"type": "whoosh_air", "at": 0}], **ROOFX)
hud("At minus sixty", "outside", "-60°", "#6AC8FF", 1.0)
c = W("The Long Night took")
b = W("deep breath")
S("55_breath", c, [A("pip", -3.0, 2.0, 176, "scream", clips=[("shield", -10)])], {"fov": 52, **ks((0, (1.6, 2.6, 15), (0, 13, -40)), ({"u": 1}, (1.0, 2.4, 11.6), (0, 12.6, -40))), "shake": [{"f0": 10, "f1": 90, "ampDeg": [0.25, 0.5], "mode": "random"}]},
  vfx=[night([{"f": 0, "pos": [0, -48, -72], "scale": 0.86, "lean": 30, "head": 12, "R": [-34, 40, 30], "L": [34, 40, 30], "mouth": 0, "chest": 0}, {"word": W("very deep"), "mouth": 0.15}, {"word": b + 1, "plus": 8, "mouth": 1.0, "chest": 1.5, "lean": 22}]), {"type": "inhale", "to": [0, 12, -36], "at": 14, "dur": 200, "count": 300, "centre": [0, 0, -4], "box": [44, 8, 40]},
       sol([(0, (2.0, 0.55, 4.4), 0.5, {"power": 1}), (w(b), (2.0, 0.55, 4.4), 0.45, {"power": 0.4, "shake": 0.1})], ["shock"], light=6, face=[2, 1, 14]), nieve(up=20, rise=9)], crowds=gente(26, [2, 3], facing=180), sfx=[{"type": "riser_burst", "word": b + 1, "lead": 1.9}], **ROOFX)
# the clap: everything stops
c = W("Clap. It was")
S("56_clap", c, [A("poppy", 2.4, 1, 0, "grittedAngry", scale=KID, clips=[("oneClap", -8)])], cam((3.2, 2.9, 9.6), (2.4, 2.35, 1), (3.0, 2.8, 8.8), (2.4, 2.35, 1), 32),
  vfx=[{"type": "burst", "pos": [2.4, 2.35, 2.4], "color": "#ffd890", "at": 1, "gain": 0.25, "count": 14, "size": 0.22, "core": 2.2, "light": 2, "ringSize": 3.2, "life": 13}, nieve(count=300, fall=0.4, wind=[0.1, 0.1])], sfx=[{"type": "clap_mitten", "at": 1, "gain": 3}], **ROOFX)
c = W("It was Poppy")
S("57_poppy", c, [A("poppy", 0, 1, 0, "grittedAngry", scale=KID, clips=[("freezing", -20), ("oneClap", W("tiny mittens"))])], cam((3.0, 6.5, 17), (0, 2.6, -2), (2.0, 4.4, 11.5), (0, 2.6, 0), 44), vfx=[vaho((0, 2.45, 1.8), size=0.8), nieve(count=400, fall=0.6, wind=[0.2, 0.1])], crowds=gente(26, [0, 1, 2, 3, 6], facing=0, mood="stunned"), sfx=[{"type": "clap_mitten", "word": W("tiny mittens"), "gain": -1}], punch=[W("tiny mittens")], **ROOFX)
c = W("Then four hundred")
S("60_all", c, [A("tom", -3.4, -1.8, 14, "scream", clips=[("ovation", -9)]), A("anna", -1.4, 1.2, 4, "laugh", clips=[("ovation", -4)]), A("baker", 1.5, 1.0, -6, "scream", clips=[("ovation", -12)]), A("nana", 3.6, -1.6, -14, "bigHappy", scale=OLD, clips=[("ovation", -2)])],
  cam((-0.8, 2.0, 13.4), (0, 3.9, 0), (0.8, 2.6, 15), (0, 4.0, 0), 50, [shake(0, 60, 0.3)]), vfx=[nieve(up=0, rise=5), chispas("#ffd080", (0, 6, 1), (18, 10, 8), 70)], crowds=gente(26, ALL, cheer=1.0, mood="panic"), sfx=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": 10}], **ROOFX)
c = W("scored the winning goal")
S("61_goal", c, [], cam((5, 5.5, -5), (0, -2, -34), (-4, 8, -3), (0, -3, -34), 54), vfx=[nieve(up=0, rise=5, box=[90, 40, 80], centre=[0, 12, -15]), chispas("#ffd080", (0, 6, -10), (50, 16, 40), 160)], crowds=gente(28, ALL, cheer=1.0, mood="cheer"), sfx=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": 12}], **ROOFX)

# ================================================================== the sun stands up
c = W("And the sun stood")
S("62_stood", c, [A("pip", -3.4, 2.2, 70, "starStruck", clips=[("lookUpAwe", at_frame(14))])], cam((1.6, 1.8, 10), (1.0, 2.0, 0.6), (2.6, 2.4, 13.6), (0.8, 3.8, -0.6), 44),
  vfx=[sol([(0, (1.4, 0.45, 1.3), 0.45, {"nod": 30, "power": 0.7}), (w(c + 1), (1.4, 0.45, 1.3), 0.45, {"nod": 26, "power": 0.8}), (w(c + 3), (1.6, 2.2, 0.6), 1.4, {"nod": 0, "power": 1.1, "ease": "backOut"}), (w(c + 3, 20), (2.0, 4.0, -1.4), 3.0, {"power": 1.25, "ease": "backOut"})], ["sad", (c + 1, "shock"), (c + 3, "brave")], light=1.6, rays=0.6, squashWords=[c + 3]), onda(1.8, 0.4, "#ffb050", at=40, size=0.8, **roca), chispas("#ffb84a", (1, 4, 1), (14, 9, 8), 120), nieve()],
  crowds=gente(26, [2, 3], cheer=1.0, mood="cheer"), sfx=[{"type": "riser_burst", "at": 0}, {"type": "hit", "word": c + 3}], **ROOFX)
c = W("He hit the sky")
h = W("so hard")
S("63_hit", c, [A("pip", -1.2, 3, 180, "bigHappy", clips=[("armsUp", h)])], {"fov": 56, **ks((0, (2.4, 2.4, 15), (1, 6, -14)), ({"word": h}, (2.2, 2.2, 14.4), (1, 24, -50), "easeInQuad"), ({"u": 1}, (2.2, 2.2, 15.5), (1, 24, -50))) , "shake": [shake(4, 20, 0.7), shake(20, 48, 1.2)]},
  vfx=[sol([(0, (1.6, 3.6, -2), 2.6), (3, (1.6, 2.9, -2), 2.4), (w(h, 0), (4, 62, -150), 11, {"ease": "easeInQuad"}), ({"u": 1}, (4, 66, -160), 13)], ["squeeze", (h, "brave"), (h + 2, "laugh")], light=0.5, rays=0.7), {"type": "morning", "atWord": h, "dur": 34, "from": [0.03, 0.36, -1], "light": 1.3}, onda(1.6, -2, "#ffc060", at=3, size=1.4, **roca), estela([(1.6, 4, -2), (2.4, 24, -50), (4, 60, -148)], "#ffb040", 3, 22)],
  crowds=gente(26, [2, 3, 6], cheer=1.0, facing=180, mood="cheer"), sfx=[{"type": "whoosh_air", "at": 2}, {"type": "thunder", "word": h, "gain": 2}, {"type": "hit", "word": h}], **ROOFX)
c = W("that the snow jumped")
S("64_snow", c, [], cam((-5, 6.5, 9), (0, 1.5, -28), (-3, 8, 10), (0, 3.5, -28), 56, [shake(0, 16, 0.8)]), vfx=[{"type": "snowJump", "at": 2, "roofs": TECHOS, "count": 60, "power": 1.0}, sol([(0, (6, 74, -210), 17)], ["laugh"], light=0.0001, rays=0.7)], crowds=gente(26, ALL, cheer=0.9, mood="cheer"), sfx=[{"type": "hit", "at": 0}, {"type": "extra/splash", "at": 4, "gain": -3}, {"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": 6}], **DAWN)
c = W("The Long Night got")
s2 = W("And smaller")
S("66_smaller", c, [], cam((3, 7, 26), (0, 11, -40), (1, 6, 23), (0, 4, -36), 50),
  vfx=[night([{"f": 0, "pos": [0, -36, -104], "scale": 1.0, "head": 4, "mouth": 0.3, "R": [-14, 76, 22], "L": [14, 76, 22]}, {"word": c + 4, "pos": [0, -30, -100], "scale": 1.0}, {"word": c + 4, "plus": 9, "pos": [0, -16, -84], "scale": 0.5, "ease": "backOut"}, {"word": s2, "plus": 4, "pos": [0, -16, -84], "scale": 0.5}, {"word": s2, "plus": 14, "pos": [0, -3.4, -46], "scale": 0.16, "ease": "backOut"}], rim=0.7, haze="#c89a98", hazeTop=2, eyeColor="#fff0c0", wisp=1.6)], crowds=gente(24, [0, 1, 2, 3], cheer=0.8), sfx=[{"type": "extra/pop", "word": c + 4}, {"type": "pop_c", "word": s2 + 1}], **DAWN)
c = W("Small enough")
S("67_hide", c, [], {"fov": 36, **ks((0, (-0.6, 2.2, 8.4), (0.2, 1.6, 0)), ({"u": 1}, (-0.2, 1.9, 7.4), (0.6, 1.4, 0)))},
  vfx=[night([{"f": 0, "pos": [-0.8, 0, 0], "scale": 0.026, "head": 4, "turn": -50, "R": [-16, 40, 20], "L": [16, 40, 20]}, {"f": 7, "turn": -50}, {"f": 12, "turn": 48}, {"word": W("to hide"), "turn": 44, "pos": [-0.8, 0, 0]}, {"word": W("to hide"), "plus": 5, "pos": [-0.4, 0, 0.2], "turn": 10, "R": [-10, 74, 18], "L": [10, 74, 18]}, {"word": W("to hide"), "plus": 17, "pos": [9, 0, -2.6], "turn": 90, "ease": "easeInQuad"}], rim=0.8, haze="#1a2450", hazeTop=-5.9, wisp=1.2, eyeColor="#dfe8ff")], sfx=[{"type": "pop_soft", "at": 7}, {"type": "whoosh_quick", "word": W("to hide")}], set="winterStreet", lookName="WINTER_DAWN", setParams={**DAWNP, "lamps": False})

# ================================================================== now
c = W("Now my whole town")
S("68_now", c, [A("pip", -1.6, 2.4, 186, "bigHappy", clips=[("ovation", -6)]), A("poppy", 1.6, 2.8, 174, "bigHappy", scale=KID, clips=[("ovation", -12)])], cam((3.4, 7.4, 20), (0, 9, -40), (2.6, 6.6, 18), (0, 10, -40), 54),
  vfx=[sol([(0, (3, 14, -150), 13), ({"u": 1}, (3, 34, -150), 13)], ["happy", (c + 2, "laugh")], light=0.0001, rays=0.7)], crowds=gente(26, ALL, cheer=1.0, facing=180, mood="cheer"), sfx=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": 4}], sound="whoosh", **DAWN)
hud("Now my whole", "my town", "6:00 AM", HUD_INFO, 1.6)
c = W("claps every morning")
S("69_stand", c, [A("poppy", 0, 0, 0, "laugh", scale=KID, clips=[("ovation", -4)]), A("nana", 2.6, -2.0, -10, "bigHappy", scale=OLD, clips=[("clapHard", -8)]), A("baker", -2.7, -2.2, 10, "laugh", clips=[("ovation", -9)])], cam((-0.6, 2.4, 11.6), (0, 3.4, -0.6), (0.4, 2.6, 10.6), (0, 3.5, -0.6), 44), crowds=gente(26, [2, 3, 6], cheer=1.0, mood="cheer"), sfx=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": 4}], **DAWN)
c = W("And somebody new")
saluda = lambda at: [{**at(0), "R": [-24, 92, 10], "tilt": 0}] + [{**at(5 * i), "R": [-32 if i % 2 else -20, 90, 10], "tilt": 7} for i in range(1, 9)]
S("71_new", c, [], {"fov": 44, **ks((0, (1.95, 0.8, -1.2), (1.9, 0.6, -5.4)), ({"u": 1}, (1.95, 0.82, -0.7), (1.9, 0.62, -5.4), "easeInOutSine"))},
  vfx=[sol([(0, (1.32, 0.58, -5.0), 0.56, {"turn": 0}), (8, (1.32, 0.58, -5.0), 0.56, {"turn": 0}), (16, (1.36, 0.58, -5.0), 0.56, {"turn": 26}), (34, (1.36, 0.58, -5.0), 0.56, {"turn": 26}), (42, (1.36, 0.58, -5.0), 0.56, {"turn": 0, "tilt": -8})], ["small", (c + 2, "smirk")], light=3.5, gain=0.8, rays=0.05, shadow=True, looks=[{"f": 0, "v": [0, 0]}, {"f": 8, "v": [1, 0]}, {"f": 38, "v": [0, 0.1]}], face=[2.6, 0.9, 0]),
       night([{"f": 0, "pos": [2.5, 0, -5.2], "scale": 0.0145, "head": 0, "turn": -14, "eyes": 0, "R": [-13, 50, 18], "L": [13, 50, 18]}, {"word": c + 1, "eyes": 0}, {"word": c + 1, "plus": 6, "eyes": 1, "ease": "backOut", "R": [-13, 50, 18]}] + saluda(lambda n: w(c + 3, n)), rim=0.55, haze="#05070f", hazeTop=-5.9, wisp=0.25, handSize=6, pinchR=0)],
  sfx=[{"type": "pop_soft", "word": c + 1}, {"type": "bell_pop", "word": c + 3}], punch=[c + 1], set="winterRoom", lookName="NIGHT_ROOM", setParams={"lamp": False, "sky": DAWNP})
# the loop: the last frame has the framing, Pip and the sun of the first one, so the video starts again without a jump
c = W("under my bed", 2)
S("72_loop", c, [A("pip", -0.85, -0.5, 146, "bigHappy", clips=[("lookUnder", -20)])], cam((1.38, 1.66, 7.5), (1.7, 1.04, -4), (1.5, 1.5, 6.4), (1.7, 1.0, -4), 44),
  vfx=[sol([(0, BED, 0.8, {"tilt": -6})], ["smirk"], shadow=True, light=26, looks=[{"f": 0, "v": [0.8, 0]}]), chispas("#ffb050", (2, 2, -1), (12, 5, 9), 50),
       night([{"f": 0, "pos": [3.75, 0, -4.1], "scale": 0.0145, "turn": -14, "eyes": 1, "R": [-24, 92, 10], "L": [13, 50, 18]}] + saluda(lambda n: {"f": n + 1}), rim=0.55, haze="#05070f", hazeTop=-5.9, wisp=0.25, handSize=6, pinchR=0)], **DARKROOM)

finish("sun-under-bed", names=["Poppy", "Nana", "Long", "Night"], keys=["sun is hiding under my bed", "Nice socks", "minus thirty", "stopped shivering", "Is anybody awake", "forty feet", "Good arm", "The Long Night", "taller than the clouds", "birthday candle", "clap when I leave", "Nobody's ever there when I arrive", "every doorbell", "Four hundred people", "minus sixty", "Clap", "Two tiny mittens", "sun stood up", "hit the sky", "smaller", "every morning", "somebody new"], endHold=9)
