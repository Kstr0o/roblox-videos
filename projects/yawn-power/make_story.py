"""The boy whose power is a yawn (24/12, about 54 s): the mountain that wakes up, the autumn vale, the owl Gus and Vega's fire.
Run: python make_story.py, then scripts/build-video.ts."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *
import historia_kit as H
init(__file__)
CAST = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cast.json"), encoding="utf-8"))

w = lambda i, plus=0, **kw: {"word": i, "plus": plus, **kw}
shake = lambda f0, f1, a=0.5, d=0.9: {"f0": f0, "f1": f1, "ampDeg": [a * 0.6, a], "mode": "alt", "decay": d}
ks = lambda *k: {"keys": [dict(zip(("f", "pos", "target", "ease"), q)) if not isinstance(q[0], dict) else {**q[0], **dict(zip(("pos", "target", "ease"), q[1:]))} for q in k]}
TOWN = dict(set="valleyTown", lookName="VALLEY_NIGHT")
DAY = dict(set="valleyTown", lookName="VALLEY_DAY", setParams={"night": False, "moon": None})
DAWN = lambda **p: dict(set="valleyTown", lookName="VALLEY_DAWN", setParams={"night": False, "moon": None, **p})
BACK = dict(set="valleyTown", lookName="VALLEY_NIGHT_BACK")   # for cameras that look toward +Z
town = lambda **p: dict(set="valleyTown", lookName="VALLEY_NIGHT", setParams=p)
FIELD = dict(set="valleyField", lookName="VALLEY_DAY")
ROOM = lambda look="VALLEY_NIGHT", **p: dict(set="valleyRoom", lookName=look, setParams=p)
SH = lambda x=0, z=0, e=40: {"focus": [x, 0, z], "extent": e}

# the mountain: far behind the town, near (it leans over the roofs) and under Pip's feet (he stands on its nose at 0, 0, 0)
FAR, NEAR, NOSE = [0, -6, -330], [0, -26, -215], [0, -123.4, -96]
def monte(faces="asleep", keys=None, pos=FAR, scale=2, **kw):
    """faces: a name, or [(frame or word dict, name)]"""
    F = [{"f": 0, "v": faces}] if isinstance(faces, str) else [{**(a if isinstance(a, dict) else {"f": a}), "v": b} for a, b in faces]
    k = keys or [{"f": 0}]
    k[0] = {"pos": pos, "scale": scale, **k[0]}
    return {"type": "mountain", "faces": F, "keys": k, **kw}
loc = lambda p, pos=NEAR, s=2: [round((p[i] - pos[i]) / s, 2) for i in range(3)]
buho = lambda keys, **kw: {"type": "owl", "keys": keys, **kw}
bostezo = lambda a, b, at=0, dur=26, **kw: {"type": "yawnWave", "from": list(a), "to": list(b), "at": at, "dur": dur, **kw}
fuego = lambda a, b, on=(0, 999), **kw: {"type": "fireBreath", "from": list(a), "to": list(b), "on": list(on), **kw}
volador = lambda who, keys, face="scream", clips=(), **kw: {"type": "flyer", "def": CAST[who] if isinstance(who, str) else who, "keys": keys, "faces": [{"f": 0, "v": face}] if isinstance(face, str) else face, "clips": [{"clip": c, "at": a} for c, a in clips], **kw}
zetas = lambda pos, size=0.9, **kw: {"type": "snore", "pos": list(pos), "size": size, **kw}
cristal = lambda items, **kw: {"type": "glassBurst", "items": items, **kw}
gente = lambda n, area, facing=0, mood="calm", seed=3, **kw: {"palette": "water", "count": n, "area": area, "facing": facing, "cheer": kw.pop("cheer", 0), "mood": mood, "seed": seed, "shirts": ["#d86a4a", "#4a8ab0", "#f2ead8", "#7ab88a", "#8a5ab0", "#c85a7a", "#5a6aa8"], **kw}
WORDS_ = H.WORDS or []
END = round(WORDS_[-1]["end"] * 30) + 9 if WORDS_ else 0
CASAS = {"izq": (-20, -22, 47, 1), "pip": (21, -23, -52, 0), "calle1": (-14.5, -38, 90, 9), "calle2": (14.5, -43, -90, 10)}
def ventanas(casa, t0=0, paso=2, power=0.6):
    """the real windows of a house of the square (the same sums as `cottage`), one after another from frame t0"""
    x, z, yaw, i = CASAS[casa]
    w_, d, h, par = (11, 10, 9.4, True) if casa == "pip" else (11 + i % 4, 10 + (i % 2) * 2, 8.4 + (i % 3) * 1.8, i % 2 == 0)
    r = math.radians(yaw); sn, cs = math.sin(r), math.cos(r); dx = (1 if par else -1) * w_ * 0.2
    out = [(-dx * 1.35, 3.7)] + ([(-w_ * 0.27, h / 2 + 2.8), (w_ * 0.27, h / 2 + 2.8)] if h > 9 else [])
    return [{"pos": [round(x + sn * (d / 2 + 0.3) + cs * a, 2), y, round(z + cs * (d / 2 + 0.3) - sn * a, 2)], "dir": [round(sn, 3), 0.1, round(cs, 3)], "at": t0 + k * paso, "power": power} for k, (a, y) in enumerate(out)]
# twelve heroes: the four of the cast in three sets of colours
def heroes():
    T = [("#e8782a", "#4a2a8a"), ("#2a9a8a", "#e8c03a"), ("#3a5ac8", "#c83a5a"), ("#6a3a9a", "#3ac88a"), ("#c83a4a", "#2a3a6a"), ("#4a9a3a", "#e8d8c0"), ("#d8a02a", "#5a2a6a"), ("#3a8ad0", "#f0f0f0"), ("#b03a8a", "#2ab0a0"), ("#5a5a6a", "#e8602a"), ("#e8d8c0", "#a82a3a"), ("#2a6a5a", "#d8682a")]
    out = []
    for i, (a, b) in enumerate(T):
        d = json.loads(json.dumps(CAST["hero" + "ABCD"[i % 4]]))
        d["outfit"]["torso"]["color"] = d["outfit"]["sleeves"]["color"] = a
        d["extraColor"] = b
        out.append((d, b))
    return out
DOCE = heroes()

# the first shot and the last one share this framing
CARA0 = cam((0.7, 4.5, 8.6), (0, 4.15, 0), (0.45, 4.5, 7.7), (0, 4.15, 0), 42)
VECINOS = lambda drop: gente(34, [-13, -26, 13, -4.2], 0, "asleep", 5, drop={"f": drop, "from": [0, 0]})

# ================================================================== the hook: you are about to yawn
c = W("You're about to yawn")
S("00_yawn", c, [A("pip", 0, 0, 0, "yawnBig", clips=[("yawnStretch", -9)]), A("kidA", -3.5, -4.4, 8, "drowsy", faces=[(W("to yawn"), "asleep")], clips=[("dropLeft", at_frame(7))]), A("kidC", 3.7, -4.8, -8, "drowsy", faces=[(W("to yawn"), "asleep")], clips=[("dropRight", at_frame(11))])], CARA0,
  vfx=[bostezo((0, 3.9, 0.9), (0.2, 4.2, 8.4), 0, 22, size=2.6, gain=0.7)], crowds=[VECINOS([8, 28])], sfx=[{"type": "extra/yawn", "at": 0, "gain": -1}, {"type": "hit", "at": 24, "gain": -8}], shadow=SH(0, -6, 40), **DAY)
c = W("Sorry That's my superpower")
S("01_sorry", c, [A("pip", 0, 0, 0, "awkward", faces=[(W("my superpower"), "neutralTalk")], clips=[("shrugOut", at_frame(3))]), A("kidA", -3.5, -4.4, 8, "drooling", clips=[("dropLeft", -40)]), A("kidC", 3.7, -4.8, -8, "asleepSmile", clips=[("dropRight", -40)]), A("kidB", -4.6, 1.2, 60, "asleep", clips=[("dropBack", -40)])],
  cam((2.4, 7.6, 14.6), (0, 2.9, -1.5), (2.0, 7.0, 12.8), (0, 3.1, -1.2), 46), vfx=[zetas((-3.8, 1.6, -4.4), 0.8), zetas((4.4, 1.6, -5), 0.7, start=-9), zetas((-7, 1.4, -10), 0.8, start=-20)], crowds=[VECINOS([-40, -30])], shadow=SH(0, -6, 40), **DAY)
hud("That's my superpower", "my superpower", "YAWNING", HUD_MAGIC, 1.0)

# ================================================================== everybody else got something good
c = W("Everyone at my school")
S("02_school", c, [A("kidIce", -4.4, 3.4, 24, "bigHappy", clips=[("castUpBoth", -8)]), A("kidStone", 0.2, 1.4, 4, "grittedAngry", clips=[("holdUp", -10)]), A("kidBolt", 4.6, 3.2, -18, "evilGrin", clips=[("castUpBoth", -3)])],
  cam((-4.0, 4.0, 15.6), (-0.5, 6.4, 0), (3.0, 4.2, 14.8), (0.4, 6.0, 0), 54, ease="easeInOutSine"),
  vfx=[monte("asleep", pos=[-78, -10, -330], scale=2.3, night=False), {"type": "elemental", "kind": "ice", "from": [-4.4, 8.4, 3.2], "to": [-4.4, 8.6, 3.2], "at": 0, "dur": 90, "size": 0.95, "end": "none", "light": 6}, {"type": "elemental", "kind": "stone", "from": [0.2, 8.4, 1.6], "to": [0.2, 8.7, 1.6], "at": 0, "dur": 90, "size": 1.5, "end": "none", "light": 0}, {"type": "elemental", "kind": "bolt", "from": [4.6, 8.4, 3.0], "to": [4.6, 8.6, 3.0], "at": 0, "dur": 90, "size": 0.95, "end": "none", "light": 6},
       volador("kidPlant", [{"f": 0, "pos": [-9, 9.6, -6], "ry": 70, "rx": 62, "rz": 0}, {"f": 60, "pos": [10, 13.4, -7], "ry": 76, "rx": 66}], "bigHappy", [("shoutFar", 0)], wind=0.5, trail={"color": "#7ae05a", "width": 1.0, "length": 16})],
  sfx=[{"type": "transition", "at": 0, "gain": -4}, {"type": "whoosh_air", "at": 8, "gain": -5}], shadow=SH(0, 0, 40), **FIELD)
c = W("Vega breathes fire")
S("03_vega", c, [A("vega", 0, 0, 78, "smug", faces=[(W("fire"), "yawnBig")], clips=[("yell", W("fire"))])], cam((7.6, 3.3, 7.4), (0.9, 4.5, 0), (7.0, 3.3, 6.2), (1.4, 4.4, 0), 42, [shake(fr(W("fire"), c), 34, 0.5)]),
  vfx=[fuego((1.0, 4.15, 0.2), (30, 4.6, 3.6), (fr(W("fire"), c) - 2, 99), width=2.6, grow=7), {"type": "elemental", "kind": "fire", "from": [1.15, 4.1, 0.25], "to": [1.2, 4.1, 0.25], "at": 0, "dur": fr(W("fire"), c) - 2, "size": 0.32, "end": "none", "light": 5}], sfx=[{"type": "riser", "word": W("fire"), "lead": 1.84, "gain": -8}, {"type": "extra/fire", "word": W("fire"), "dur": 0.8, "gain": 2}, {"type": "whoosh_air", "word": W("fire")}], shadow=SH(0, 0, 26), **FIELD)
c = W("Her record is ninety")
S("04_ninety", c, [A("vega", 0, 0, 90, "yawnBig", clips=[("yell", -8)])], {"fov": 50, **ks((0, (42.5, 4.6, 6.6), (14, 4.6, 0)), ({"u": 1}, (45, 5.6, 8.6), (15, 4.6, 0), "easeOutQuad")), "shake": [shake(0, 32, 0.45, 0.98)]},
  vfx=[fuego((1.0, 4.15, 0), (38.6, 4.4, -0.4), (-4, 99), width=3.0, grow=13)], crowds=[gente(16, [2, -12, 34, -7.5], 0, "cheer", 4, cheer=1)], sfx=[{"type": "extra/fire", "at": 0, "dur": 1.0, "gain": 1}, {"type": "crowd_cheer", "at": 6, "dur": 1.0, "gain": -7}], shadow=SH(18, 0, 60), **FIELD)
hud("record is ninety feet", "Vega's record", "90 FT", HUD_DANGER, 1.0)
c = W("I yawn and then")
S("05_iyawn", c, [A("pip", 0, 0, 0, "yawnBig", clips=[("yawnAt", -7)])], cam((-2.2, 3.6, 7.4), (0, 4.1, 0), (-1.7, 3.6, 6.6), (0, 4.1, 0), 40), vfx=[bostezo((0, 3.95, 0.9), (-1.4, 4, 9), -2, 20, size=2.4, gain=0.75)], sfx=[{"type": "extra/yawn", "at": 0, "gain": -3}], shadow=SH(0, 0, 22), **FIELD)
c = W("and then you yawn")
S("06_class", c, [A("teacher", 0.2, 0, 0, "drowsy", faces=[(W("you yawn"), "yawnBig")], clips=[("yawnStretch", at_frame(1))]), A("kidIce", -3.7, 1.6, 8, "yawnBig", clips=[("yawnAt", -8)]), A("kidBolt", 3.8, 1.4, -8, "drowsy", faces=[(W("then"), "yawnBig")], clips=[("yawnAt", at_frame(3))]), A("vega", 2.2, -3.4, 0, "fightYawn", faces=[(W("you yawn"), "yawnBig")], clips=[("holdYawn", -4)])],
  cam((-0.6, 4.4, 14.4), (0, 4.1, 0), (-0.3, 4.4, 12.6), (0, 4.1, 0), 46), vfx=[bostezo((-1.2, 4.2, 13), (0, 4.4, 0), -10, 24, size=5, start=2.4, gain=0.5)], crowds=[gente(18, [-9, -13, 9, -4.6], 0, "yawning", 7)], sfx=[{"type": "extra/yawn", "at": 2, "gain": -4}], shadow=SH(0, 0, 34), **FIELD)

# ================================================================== banned
c = W("I'm banned from the bus")
S("07_bus", c, [A("pip", 0.1, -0.9, 0, "awkward", clips=[("shrugOut", at_frame(6))]), A("kidA", -3.5, -2.4, 0, "drooling", clips=[("sleepSitL", -5)]), A("kidB", 3.5, -2.4, 0, "asleep", clips=[("sleepSitR", -30)]), A("kidC", -3.5, -6.5, 0, "asleepSmile", clips=[("sleepSitR", -50)]), A("kidStone", 3.5, -6.5, 0, "drooling", clips=[("sleepSitL", -20)])],
  cam((1.7, 5.9, 9.8), (-0.2, 3.9, -4), (1.3, 5.7, 8.8), (-0.2, 3.9, -4), 52), vfx=[zetas((-3.4, 5.6, -2.2), 0.62), zetas((3.4, 5.6, -2.2), 0.6, start=-12)], sfx=[{"type": "extra/snore", "at": 0, "gain": -3}, {"type": "pop_b", "word": W("banned"), "gain": -4}], set="napBus", lookName="INSIDE_WARM", shadow=SH(0, -4, 34))
hud("banned from the bus", "the bus", "BANNED", HUD_DANGER, 1.0)
c = W("the movies")
S("08_movies", c, [A("pip", 0, 0, 0, "awkward", clips=[("sit", -9)]), A("kidA", -2.75, 0, 0, "drooling", clips=[("sleepSitR", -5)]), A("kidB", 2.75, 0, 0, "asleep", clips=[("sleepSitL", -30)])], cam((0.5, 6.4, 10.4), (0, 5.5, -1), (0.4, 6.3, 9.8), (0, 5.5, -1), 34), crowds=[gente(22, [-9, -18, 9, -3.6], 0, "asleep", 3, sit=True, asleep=True)], sfx=[{"type": "pop_c", "at": 0, "gain": -4}], set="napCinema", setParams={"front": 3.0}, lookName="CINEMA_DARK", shadow=SH(0, -4, 30))
H.shots[-1]["lead"] = 5
c = W("and my own birthday party")
S("09_party", c, [A("pip", 3.2, 3.6, -14, "awkward", clips=[("shrugOut", at_frame(10))]), A("kidA", -3.6, -3.1, 0, "drooling", clips=[("sleepTable", -9)]), A("teacher", 0, -3.1, 0, "asleep", clips=[("sleepTable", -40)]), A("kidB", 3.6, -3.1, 0, "asleep", clips=[("sleepTable", -20)]), A("kidIce", -5.2, 2.6, 40, "asleepSmile", clips=[("dropBack", -40)])],
  cam((-1.6, 11.4, 14.6), (0.6, 4.2, -2.2), (-1.0, 10.8, 13.4), (0.7, 4.2, -2.2), 50), vfx=[zetas((-3.6, 5.2, -1.6), 0.8), zetas((0.3, 6.6, -1), 0.7, start=-14)], sfx=[{"type": "extra/snore", "at": 4, "gain": -4}, {"type": "pop_b", "at": 0, "gain": -4}], set="napParty", lookName="INSIDE_WARM", shadow=SH(0, 0, 34))

# ================================================================== Gus
OWL = [1.55, 3.76, -9.65]
BALCON = dict(look="VALLEY_DUSK", open=1, lampLight=30, night=False, moon=None)
c = W("It's a gift")
S("10_gift", c, [A("pip", -1.9, -9.0, 150, "worried", faces=[(W("says my owl"), "blank")])], cam((-0.9, 5.2, -19.4), (-0.1, 4.6, -9), (-0.7, 5.1, -18.0), (0, 4.7, -9), 42),
  vfx=[buho([{"f": 0, "pos": OWL, "yaw": 205, "lid": 0.3, "head": -14, "tilt": 6}, {"word": W("says my owl"), "lid": 0.55, "nod": 4}, {"word": W("Gus"), "plus": 4, "lid": 0.95, "nod": 22}], talk=[[0, fr(W("says my owl"), c)]], scale=0.95), polvo("#ffd8a0", centre=(0, 5, -8), box_=(8, 6, 4), count=40)], sfx=[{"type": "pop_soft_in", "at": 0}], shadow=SH(0, -9, 24), **ROOM(**BALCON))
c = W("Then he falls off")
k = fr(W("falls off"), c)
S("11_falls", c, [A("pip", -1.9, -9.0, 130, "blank", faces=[(W("his branch"), "awkward")])], {"fov": 44, **ks((0, (0.4, 5.0, -18.0), (0.3, 4.6, -9)), ({"word": W("falls off"), "plus": 4}, (0.4, 5.0, -17.6), (0.3, 4.6, -9)), ({"word": W("branch")}, (0.3, 4.9, -17.4), (-0.3, 4.1, -9), "easeInOutSine"))},
  vfx=[buho([{"f": 0, "pos": OWL, "yaw": 205, "lid": 1, "nod": 26, "roll": 0}, {"f": k, "pos": OWL, "roll": 9}, {"f": k + 7, "pos": [2.0, 3.6, -9.9], "roll": 68, "ease": "easeInQuad"}, {"f": k + 17, "pos": [2.5, -4.5, -10.6], "roll": 170, "ease": "easeInQuad"}], noBlink=True, scale=0.95),
       {"type": "feathers", "pos": [2.0, 4.4, -10], "at": k + 6}], sfx=[{"type": "whoosh_quick", "word": W("falls off"), "plus": 4}, {"type": "hit", "word": W("branch"), "plus": 6, "gain": -5}], shadow=SH(0, -9, 24), **ROOM(**BALCON))

# ================================================================== the mountain wakes up
c = W("One night the mountain")
S("12_mountain", c, [A("pip", -1.2, 9.5, 180, "neutralTalk", clips=[("walk", -4)], path=[{"f": 0, "pos": [-1.2, 11]}, {"f": 60, "pos": [-1.0, 6]}])], cam((3.0, 3.4, 24), (0, 30, -70), (2.4, 3.6, 21), (0, 42, -80), 54, ease="easeInOutSine"), vfx=[monte("asleep")], sfx=[{"type": "transition", "at": 0, "gain": -4}, {"type": "riser_fear", "at": 0, "gain": -5}], shadow=SH(0, 0, 46), **TOWN)
c = W("opened its eyes")
S("13_open", c, [], cam((0, 40, -40), (0, 122, -260), (0, 44, -60), (0, 128, -260), 46, [shake(4, 27, 0.35, 0.97)]), vfx=[monte([(0, "asleep"), (5, "stare")], [{"f": 0}, {"f": 5, "pitch": 0}, {"f": 20, "pitch": 7}], light=60)], sfx=[{"type": "extra/rumble", "at": 0, "gain": -2}], shadow=SH(0, 0, 40), **TOWN)
c = W("They were red")
S("14_red", c, [], cam((-20, 138, -214), (-27, 136, -270), (-22, 138, -222), (-27, 136, -270), 34, [shake(0, 6, 0.5)]), vfx=[monte("stare", [{"f": 0, "look": [0, 0]}, {"f": 5, "look": [0.1, -0.5]}], light=60)], sfx=[{"type": "hit", "at": 0, "gain": -3}], shadow=SH(0, 0, 40), **TOWN)
c = W("and they were furious")
S("15_furious", c, [], cam((10, 104, -150), (0, 120, -270), (6, 108, -166), (0, 124, -270), 50, [shake(fr(W("furious"), c), 30, 0.55)]), vfx=[monte([(0, "stare"), (fr(W("furious"), c) - 3, "furious")], [{"f": 0, "pitch": 2, "look": [0, -0.3]}, {"f": 14, "pitch": 9}], light=60)], sfx=[{"type": "hit", "word": W("furious"), "gain": -2}], shadow=SH(0, 0, 40), **TOWN)
c = W("It roared")
S("16_roar", c, [], {"fov": 56, **ks((0, (1.4, 3.0, 14), (0, 58, -120)), ({"u": 1}, (0.8, 3.0, 17), (0, 56, -120), "easeOutQuad")), "shake": [shake(2, 24, 0.9, 0.95)]},
  vfx=[monte([(0, "furious"), (1, "roar")], [{"f": 0, "pitch": 4}, {"f": 5, "pitch": 12, "wob": 0.6}], NEAR, light=60, throatK=1), onda(0, -20, "#ff8a5a", at=3, size=2.4, rocks=0, cracks=False)], crowds=[gente(18, [-9, -14, 9, -1], 0, "panic", 6)], sfx=[{"type": "extra/roar", "at": 0, "gain": 3}], shadow=SH(0, 0, 40), **TOWN)
c = W("and every window")
S("17_windows", c, [A("kidA", -9.4, -12.6, 60, "scream", clips=[("cower", at_frame(3))]), A("kidC", -6.4, -9.4, 100, "scream", clips=[("cower", at_frame(6))])], cam((2.0, 2.6, -4.2), (-13.6, 6.6, -18), (0.6, 2.8, -5.0), (-13.6, 6.2, -18), 56, [shake(1, 24, 0.9, 0.93)]),
  vfx=[cristal(ventanas("izq", 1, 3, 0.75), n=110, size=1.5), monte("roar", [{"f": 0, "pitch": 10, "wob": 0.6}], NEAR, light=60, throatK=1)], sfx=[{"type": "extra/glass", "at": 1, "gain": 1}, {"type": "extra/crowd_panic", "at": 3, "dur": 1.4, "gain": -7}], shadow=SH(-8, -10, 40), **TOWN)
c = W("my street exploded")
S("18_street", c, [A("pip", 8.6, -15.6, -30, "scream", clips=[("cower", at_frame(3))])], cam((2.2, 3.0, -7.2), (14.6, 5.8, -19.4), (3.0, 3.0, -8.0), (14.4, 5.4, -19.4), 56, [shake(0, 26, 0.8, 0.93)]),
  vfx=[cristal(ventanas("pip", -1, 4, 0.8), n=120, size=1.5), {"type": "lamp", "pos": [2, 9, -4], "color": "#ff7a4a", "v": 90}], sfx=[{"type": "extra/glass", "at": 0}], shadow=SH(12, -14, 34), **TOWN)

# ================================================================== everybody fights it
c = W("Vega hit it with")
S("19_vega", c, [A("vega", 0, 0, 158, "grittedAngry", faces=[(c + 1, "yawnBig")], clips=[("yell", at_frame(3))])], cam((5.2, 1.5, -7.6), (0.2, 5.0, 0), (6.4, 1.4, -6.4), (0.8, 5.8, -1), 48, [shake(6, 25, 0.6, 0.98)]),
  vfx=[fuego((0.4, 4.3, -0.9), (9, 34, -40), (5, 99), width=5.2, mouth=0.3, grow=8), onda(0, 0, "#ff7a2a", at=5, size=0.9, rocks=0, cracks=False)], sfx=[{"type": "extra/fire", "at": 4, "dur": 1.0, "gain": 3}, {"type": "whoosh_air", "at": 4}], shadow=SH(0, 0, 30), **BACK)
c = W("three hundred feet")
S("20_hit", c, [], {"fov": 58, **ks((0, (-7, 4, 16), (2, 62, -120)), ({"u": 1}, (-6, 4, 20), (0, 62, -120), "easeOutQuad")), "shake": [shake(4, 40, 0.6, 0.98)]},
  vfx=[monte([(0, "furious"), (8, "stare")], [{"f": 0, "pitch": 8}, {"f": 10, "pitch": 1}], NEAR, light=30), fuego((8, 3, 4), (5, 98, -122), (-7, 34), width=19, mouth=0.5, grow=11, gain=0.9, light=60, sparks=160)], sfx=[{"type": "extra/fire", "at": 0, "dur": 1.2, "gain": 3}, {"type": "hit", "at": 8}], shadow=SH(0, 0, 40), **TOWN)
hud("three hundred feet of fire", "Vega's new record", "300 FT", HUD_DANGER, 1.1)
c = W("It got louder")
S("21_louder", c, [], {"fov": 52, **ks((0, (2, 44, -30), (0, 80, -150)), ({"u": 1}, (0, 44, -50), (0, 78, -150))), "shake": [shake(2, 24, 1.0, 0.97)]}, vfx=[monte([(0, "furious"), (2, "roar")], [{"f": 0, "pitch": 2, "open": 0.4}, {"f": 8, "pitch": 13, "open": 1.1, "wob": 0.8}], NEAR, light=70, throatK=1.15), chispas("#ff8a4a", (0, 40, -100), (60, 50, 50), 120)], sfx=[{"type": "extra/roar", "at": 0, "gain": 4}], shadow=SH(0, 0, 40), **TOWN)
c = W("Twelve more heroes")
rnd = random.Random(8)
sube = [volador(d, [{"f": -8 + i * 1.6, "pos": [-5 + (i * 5) % 11, -5, 5 - (i % 4) * 2.4], "rx": 6, "ry": 180, "rz": rnd.uniform(-8, 8)}, {"f": 12 + i * 1.6, "pos": [-6 + (i * 5) % 13, 9 + (i % 3) * 3, -4 - (i % 4) * 3], "rx": 22}, {"f": 46 + i * 1.6, "pos": [-15 + (i * 5) % 31, 60 + (i % 3) * 9, -78 - (i % 4) * 8], "rx": 44, "ease": "easeInQuad"}], "grittedAngry", [("shoutFar", 0)], trail={"color": b, "width": 0.9, "length": 13}) for i, (d, b) in enumerate(DOCE)]
S("22_up", c, [], {"fov": 60, **ks((0, (1.5, 2.4, 15), (0, 12, -20)), ({"u": 1}, (1.0, 2.0, 16), (0, 54, -80), "easeInOutSine"))}, vfx=sube + [monte("furious", [{"f": 0, "pitch": 9}], NEAR, light=50)], crowds=[gente(16, [-10, -16, 10, -8], 180, "cheer", 6, cheer=1)], sfx=[{"type": "whoosh_air", "at": 0}, {"type": "whoosh_quick", "at": 10}, {"type": "crowd_cheer", "at": 2, "dur": 1.2, "gain": -5}], shadow=SH(0, 0, 40), **TOWN)
hud("Twelve more heroes", "heroes", "12", HUD_OK, 1.1)
c = W("Twelve came back")
baja = [volador(d, [{"f": i * 2.4 - 8, "pos": [(-1 if i % 2 else 1) * (0.8 + (i * 1.3) % 4.2), 38, -26 + (i % 4) * 5], "rx": rnd.uniform(-40, 60), "ry": rnd.uniform(-50, 50), "rz": rnd.uniform(-40, 40)}, {"f": i * 2.4 + 20, "pos": [(-1 if i % 2 else 1) * (0.9 + (i * 1.3) % 4.4), -6, -2 + (i % 4) * 2.6], "rx": rnd.uniform(-30, 200), "rz": rnd.uniform(-140, 140), "ease": "easeInQuad"}], "scream", [("yell", 0)], wind=2.2, trail={"color": "#8a90c8", "width": 0.5, "length": 7}) for i, (d, b) in enumerate(DOCE)]
S("23_down", c, [], {"fov": 58, **ks((0, (0.6, 2.6, 16), (0, 30, -40)), ({"u": 1}, (0.6, 2.4, 17), (0, 22, -40), "easeInOutSine")), "shake": [shake(14 + i * 5, 18 + i * 5, 0.5) for i in range(5)]},
  vfx=baja + [monte("furious", [{"f": 0, "pitch": 12, "look": [0, -0.6]}], NEAR, light=50)], sfx=[{"type": "extra/crowd_panic", "at": 0, "dur": 1.4, "gain": -3}] + [{"type": "hit", "at": 17 + i * 6, "gain": -5} for i in range(4)], shadow=SH(0, 0, 40), **TOWN)
hud("Twelve came back down", "heroes", "0", HUD_DANGER, 1.2)

# ================================================================== it takes the house
HOLE = town(pip="hole")
def mano(house, s=3.7, back=0):
    """the hand that holds the house at `house` (world) from behind: the wrist above, the fingers down its back wall and curled under it"""
    W0 = [house[0] + 0.6, house[1] + 26.5, house[2] - 10.4 - back]
    return {"R": loc(W0), "dirR": [-0.04, -1, 0.1], "palmR": [0, 0.1, 1], "curlR": 0.34 if not back else 0.05, "handSize": s}
MAMA = [{"def": CAST["mom"], "pos": [2.6, 5.4, 6.4], "yaw": 0, "clip": "yell", "faces": [{"f": 0, "v": "scream"}]}]
c = W("Then it picked up")
h0, h1 = (21, 0.4, -23), (13, 27, -44)
S("24_house", c, [A("pip", 2.4, -6.5, 150, "scream", clips=[("reachForward", at_frame(6))])], {"fov": 56, **ks((0, (-5.5, 3.0, 9), (13, 9, -24)), ({"u": 1}, (-4.5, 3.0, 8), (9.5, 33, -46), "easeInOutSine")), "shake": [shake(0, 30, 0.6, 0.98)]},
  vfx=[monte("furious", [{"f": 0, "pitch": 14, "look": [0.4, -0.6], **mano(h0)}, {"f": 5, **mano(h0)}, {"f": 40, **mano(h1), "ease": "easeInOutSine"}], NEAR, light=50),
       {"type": "heldHouse", "balcony": True, "people": MAMA, "keys": [{"f": 0, "pos": list(h0), "ry": -52}, {"f": 5, "pos": list(h0)}, {"f": 40, "pos": list(h1), "ry": -30, "rz": -7, "rx": 4, "ease": "easeInOutSine"}]}, {"type": "bits", "pos": [21, 6, -23], "at": 4}], sfx=[{"type": "extra/rumble", "at": 0}, {"type": "hit", "at": 5, "gain": -2}], shadow=SH(10, -14, 60), **HOLE)
c = W("My mom was still inside")
S("25_mom", c, [], cam((-3.4, 11.6, 21), (2.2, 8.0, 5), (-1.6, 10.4, 17.4), (2.4, 8.2, 5), 40, [shake(0, 38, 0.35, 0.99)]), vfx=[{"type": "heldHouse", "balcony": True, "people": [{**MAMA[0], "talk": [[4, 34]]}], "keys": [{"f": 0, "pos": [0, 0, 0], "ry": -6, "rz": -6, "rx": 2}, {"f": 40, "pos": [0.4, 1.0, 0], "ry": 2, "rz": 6, "rx": 4, "ease": "easeInOutSine"}]}, {"type": "lamp", "pos": [-3, 16, 18], "color": "#ff8a5a", "v": 110}], sfx=[{"type": "extra/crowd_panic", "at": 0, "dur": 0.9, "gain": -8}], shadow=SH(0, 0, 40), **town(y=-60, pip="hole"))

# ================================================================== the clue
c = W("Look at its eyes")
S("26_look", c, [A("pip", 0, 0, 168, "worried", faces=[(W("said Gus"), "blank")])], cam((2.6, 5.3, -9.0), (0.75, 4.5, 0), (2.2, 5.2, -8.0), (0.75, 4.6, 0), 40),
  vfx=[buho([{"f": 0, "pos": [1.8, 3.95, 0], "yaw": 160, "lid": 0.15, "head": -20, "wing": 0.1}, {"f": 5, "wing": 0.7, "head": 6}, {"word": W("said Gus"), "wing": 0.35, "lid": 0.3}], talk=[[0, fr(W("said Gus"), c)]], scale=0.62), contraluz("#ff5a3a", 1.4)], sfx=[{"type": "pop_soft_in", "at": 0}], shadow=SH(0, 0, 24), **BACK)
c = W("Under each one there")
EYE = [27, 134.8, -266]
S("27_bag", c, [], cam((10, 128, -190), (20, 128, -262), (18, 126, -206), (25, 121, -262), 48, ease="easeInOutSine"), vfx=[monte("tired", [{"f": 0, "look": [0, -0.2], "pitch": 2}], light=30)], sfx=[{"type": "riser", "at": 0, "gain": -6}], shadow=SH(0, 0, 40), **TOWN)
c = W("the size of a swimming")
S("28_pool", c, [], cam((16, 138, -204), (26, 118, -256), (18, 137, -210), (26, 118, -256), 46), vfx=[monte("tired", [{"f": 0, "look": [0, -0.9], "pitch": 2}], light=30), {"type": "eyePool", "pos": [26, 117, -242], "size": 1.6, "at": fr(W("swimming"), c) - 6, "people": [CAST["kidA"], CAST["kidStone"], CAST["kidIce"]]}], sfx=[{"type": "bell_pop", "word": W("swimming"), "plus": -6}, {"type": "extra/splash", "word": W("pool"), "gain": -4}], shadow=SH(0, 0, 40), **TOWN)
c = W("It wasn't angry")
S("29_notangry", c, [], cam((-14, 92, -120), (0, 114, -270), (-9, 96, -132), (0, 116, -270), 50), vfx=[monte([(0, "stare"), (4, "tired")], [{"f": 0, "pitch": 5}, {"f": 26, "pitch": 9}], light=26)], sfx=[{"type": "pop_soft", "at": 4}], shadow=SH(0, 0, 40), **TOWN)
c = W("It hadn't slept in")
S("30_thousand", c, [], cam((0, 114, -106), (0, 122, -270), (0, 118, -126), (0, 124, -270), 48), vfx=[monte("tired", [{"f": 0, "pitch": 8, "look": [0, -0.3]}, {"f": 50, "pitch": 12, "lid": 0.62}], blink=[14, 30], light=26)], sfx=[{"type": "clock_tick", "at": 0, "dur": 1.5, "gain": -4}], shadow=SH(0, 0, 40), **TOWN)
hud("a thousand years", "awake for", "1,000 YEARS", HUD_INFO, 1.2)

# ================================================================== the hero does the thing
CIMA = town(y=-117.4, z=234, pip="hole")
CIMA_ = {**CIMA, "lookName": "VALLEY_NIGHT_BACK"}
c = W("So I climbed up")
S("31_climb", c, [], cam((25, 3, 40), (2, -4, 0), (21, 8, 35), (0, 1, 0), 46, ease="easeInOutSine"), vfx=[monte("puzzled", [{"f": 0, "breath": 0, "look": [0, -0.9], "cross": 0.6}], NOSE, light=16), volador("pip", [{"f": 0, "pos": [0.6, -11, 13.4], "ry": 180, "rx": 10}, {"word": W("its nose"), "pos": [0.2, -1.6, 12.2], "rx": 14}, {"f": 40, "pos": [0, 2.6, 9.2], "rx": 26}], "grittedAngry", [("climbUp", 0)])], sfx=[{"type": "whoosh_quick", "at": 4, "gain": -4}, {"type": "whoosh_quick", "at": 18, "gain": -4}], shadow=SH(0, 0, 60), **CIMA)
c = W("It looked at me")
S("32_itlooked", c, [A("pip", 0, 0, 180, "blank")], cam((5, 5, 74), (0, 12, -20), (3, 6, 62), (0, 11, -20), 60), vfx=[monte([(0, "puzzled")], [{"f": 0, "breath": 0, "look": [0, -0.35], "cross": 0.35}, {"f": 10, "look": [0, -0.75], "cross": 1}], NOSE, light=16)], sfx=[{"type": "pop_b", "at": 6}], shadow=SH(0, 0, 60), **CIMA)
c = W("I looked at it")
S("33_ilooked", c, [A("pip", 0, 0, 180, "blank")], cam((1.6, 4.0, -8.6), (0, 3.9, 0), (1.3, 4.0, -7.8), (0, 3.9, 0), 40), vfx=[monte("puzzled", [{"f": 0, "breath": 0}], NOSE, light=0), {"type": "lamp", "pos": [-5, 8, -10], "color": "#fff0dc", "v": 170}, polvo("#c0c8ff", centre=(0, 6, 8), box_=(30, 20, 30), count=50)], sfx=[{"type": "pop_soft", "at": 0}], shadow=SH(0, 0, 40), **CIMA_)
c = W("And I opened my mouth")
S("34_pipyawn", c, [A("pip", 0, 0, 180, "drowsy", faces=[(W("opened"), "yawnStart"), (W("my mouth"), "yawnBig")], clips=[("yawnStretch", at_frame(4))])], cam((-1.8, 3.7, -9.6), (0, 4.4, 0), (-1.4, 3.7, -8.0), (0, 4.3, 0), 44), vfx=[monte("puzzled", [{"f": 0, "breath": 0}], NOSE, light=0), {"type": "lamp", "pos": [-5, 8, -10], "color": "#fff0dc", "v": 170}, bostezo((0, 3.95, -0.9), (-1.2, 4.6, -11), fr(W("my mouth"), c) - 2, 22, size=3, gain=0.8)], sfx=[{"type": "extra/yawn", "word": W("opened"), "gain": 1}], shadow=SH(0, 0, 40), **CIMA_)

c = W("The mountain blinked")
S("35_blinked", c, [A("pip", 0, 0, 180, "blank", clips=[("yawnAt", -20)])], cam((-4, 8, 66), (0, 13, -20), (-3, 8, 60), (0, 13, -20), 58), vfx=[monte("puzzled", [{"f": 0, "breath": 0, "look": [0, -0.7], "cross": 0.9}], NOSE, blink=[fr(W("blinked"), c) - 2, fr(W("blinked"), c) + 8], light=16), bostezo((0, 4, -2), (0, 16, -26), -8, 26, size=15, start=2, gain=0.6, star=0.6)], sfx=[{"type": "pop_soft", "word": W("blinked")}, {"type": "pop_soft", "word": W("blinked"), "plus": 10}], shadow=SH(0, 0, 60), **CIMA)
c = W("Its lip started")
S("36_lip", c, [], cam((16, -48, 48), (0, -38, -20), (11, -46, 38), (0, -39, -20), 50, [shake(6, 34, 0.35, 0.99)]), vfx=[monte("puzzled", [{"f": 0, "breath": 0, "wob": 0, "open": 0.02, "wide": 0.7, "curve": -0.5}, {"f": 6, "wob": 0.4}, {"f": 34, "wob": 1.7, "open": 0.05, "curve": -0.9}], NOSE, light=16), {"type": "lamp", "pos": [-26, -44, 34], "color": "#b8a8ff", "v": 1500}], sfx=[{"type": "extra/rumble", "at": 0, "gain": -3}], shadow=SH(0, 0, 60), **CIMA)
c = W("It fought so hard")
S("37_fought", c, [], cam((0, -4, 92), (0, -2, -20), (0, -3, 80), (0, -1, -20), 56, [shake(0, 30, 0.6, 0.99)]), vfx=[monte("fight", [{"f": 0, "breath": 0, "wob": 1.0, "roll": -2}, {"f": 5, "roll": 2.4}, {"f": 10, "roll": -2.4}, {"f": 15, "roll": 2.6}, {"f": 20, "roll": -2.4}, {"f": 26, "roll": 2.0, "wob": 1.6}], NOSE, light=16)], sfx=[{"type": "extra/rumble", "at": 0}, {"type": "riser", "at": 0, "gain": -4}], shadow=SH(0, 0, 60), **CIMA)
c = W("But nobody wins")
S("38_nobody", c, [A("pip", 2.6, 0.6, -8, "smug", clips=[("armsCrossed", -12)])], cam((7.4, 3.2, 13), (-4.6, 7.4, -6), (6.6, 3.4, 11.6), (-4.4, 7.4, -6), 50), vfx=[monte([(0, "fight"), (fr(W("wins"), c), "sleepy")], [{"f": 0, "breath": 0, "wob": 1.4, "look": [0, -0.4]}, {"f": 42, "wob": 1.8, "lid": 0.95}], NOSE, light=16)], sfx=[{"type": "pop_soft", "word": W("wins")}], shadow=SH(0, 0, 60), **CIMA)
c = W("Its yawn swallowed")
def nube(a, t0, s, k): return {"seed": k, "keys": [{"f": 0, "pos": a, "size": s}, {"f": t0, "pos": a, "size": s, "stretch": 0}, {"f": t0 + 14, "pos": [a[0] * 0.2, -34, 16], "size": s * 0.55, "stretch": 1.0, "show": 1, "ease": "easeInQuad"}, {"f": t0 + 18, "pos": [0, -44, -40], "size": 0.4, "stretch": 1.4, "show": 0}]}
S("39_clouds", c, [A("pip", 0, 0, 180, "bigHappy", clips=[("armsUp", at_frame(6))])], cam((8, -14, 116), (0, -14, -20), (5, -16, 104), (0, -16, -20), 60, [shake(4, 44, 0.45, 0.99)]), vfx=[monte([(0, "fight"), (1, "yawn")], [{"f": 0, "breath": 0, "pitch": 0}], NOSE, light=16), {"type": "skyPuffs", "items": [nube([-19, 24, 34], 5, 7, 1), nube([20, 16, 36], 12, 7.5, 2), nube([-18, -24, 48], 19, 6, 3), nube([19, -44, 44], 26, 6, 4)]}, bostezo((0, -36, 4), (0, -24, 104), 0, 30, size=26, start=9, gain=0.4, star=0.45)], sfx=[{"type": "extra/bigyawn", "at": 0, "gain": 3}] + [{"type": "pop_b" if i % 2 else "pop_c", "at": 18 + i * 7} for i in range(4)], shadow=SH(0, 0, 60), **CIMA)
hud("four clouds", "clouds", "0 LEFT", HUD_INFO, 1.0)
c = W("and Vega's hat")
S("40_hat", c, [A("vegaBare", 0, 0, 10, "nervous", faces=[(W("hat"), "scream")], clips=[("armsUp", W("hat"))])], {"fov": 50, **ks((0, (-1.8, 3.4, 12.6), (0, 5.8, 0)), ({"u": 1}, (-1.8, 2.8, 13.6), (0, 11, -10), "easeInOutSine"))}, vfx=[monte("yawn", [{"f": 0, "pitch": 2}], [0, -4, -240]), {"type": "flameHat", "keys": [{"f": 0, "pos": [0, 5.02, -0.04], "rx": -6, "rz": 3}, {"word": W("hat"), "plus": -5, "pos": [0, 5.02, -0.04], "rx": -6, "rz": 3}, {"word": W("hat"), "plus": 1, "pos": [0.5, 7.4, -2], "rx": -40, "ry": 60, "rz": 20}, {"word": W("hat"), "plus": 13, "pos": [0, 62, -150], "rx": -200, "ry": 500, "scale": 1.6, "ease": "easeInQuad"}]}], sfx=[{"type": "whoosh_air", "word": W("hat"), "plus": -4}], shadow=SH(0, 0, 40), **town(pip="hole"))

# ================================================================== it goes to bed
c = W("Then it put my house down")
g = fr(W("very gently"), c)
S("41_down", c, [A("pip", 3.6, -7.5, 140, "worried", faces=[(W("very gently"), "bigHappy")]), A("mom", 14.6, -15.4, -52, "blank", faces=[(W("gently"), "bigHappy")], clips=[("wave", W("gently"))], scale=[{"f": 0, "v": 0.01}, {"f": g + 5, "v": 0.01}, {"f": g + 6, "v": 1.0}])], {"fov": 54, **ks((0, (-4.0, 3.4, 9), (12, 16, -30)), ({"word": W("very gently")}, (-3.6, 3.4, 8), (12, 9, -24), "easeInOutSine"), ({"u": 1}, (-2.6, 3.4, 5), (13, 6.4, -24)))},
  vfx=[monte("sleepy", [{"f": 0, "pitch": 14, "look": [0.4, -0.6], **mano((16, 17, -34))}, {"f": g, **mano((21, 0.3, -23)), "ease": "easeOutQuad"}, {"f": g + 5, **mano((21, 0.3, -23))}, {"f": g + 24, **mano((24, 16, -40), back=14), "ease": "easeInOutSine"}], NEAR, light=12),
       {"type": "heldHouse", "balcony": True, "people": MAMA, "keys": [{"f": 0, "pos": [16, 17, -34], "ry": -40, "rz": -3}, {"f": g, "pos": [21, 0.1, -23], "ry": -52, "rz": 0, "ease": "easeOutQuad"}], "earth": True}], sfx=[{"type": "hit", "word": W("very gently"), "gain": -9}], shadow=SH(10, -14, 60), **DAWN(pip="hole"))
OVILLO = lambda **kw: [{"type": "ridgeRing", "pos": [0, -4, -14], "radius": 92, "from": 66, "to": 372, "height": 40, "width": 40, "pines": 420, **kw}, monte("content", [{"f": 0, "pos": [62, -30, 62], "scale": 1.0, "turn": -14, "pitch": 14, "roll": 8, "breath": 1.4}], pines=40)]
c = W("and curled up around")
S("42_curled", c, [], cam((56, 186, 208), (22, 8, 14), (14, 172, 200), (20, 10, 14), 50, ease="easeInOutSine"), vfx=OVILLO() + [zetas((70, 52, 100), 12, every=20, drift=[6, 34, 4])], sfx=[{"type": "extra/snore", "word": W("like a cat"), "gain": -1}], shadow=SH(0, 0, 200), **DAWN())
c = W("Now it snores")
S("43_snores", c, [], cam((34, 22, 212), (58, 34, 90), (36, 22, 200), (58, 36, 90), 46), vfx=OVILLO() + [zetas((55, 27, 122), 7, every=18, drift=[9, 28, 2], bubble=8)], sfx=[{"type": "extra/snore", "at": 0, "gain": 2}], shadow=SH(30, 60, 160), **TOWN)
c = W("and even Vega knocks")
S("44_knock", c, [A("vegaNight", 1.2, -8.3, -8, "drowsy", clips=[("knockSoft", W("knocks"))]), A("pip", -2.5, -3.4, 150, "blank", faces=[(W("at nine"), "smug")])], {"fov": 48, **ks((0, (-0.9, 4.9, 2.6), (0.7, 4.1, -8)), ({"u": 1}, (-0.4, 4.8, 0.2), (0.9, 4.1, -8), "easeInOutSine"))}, vfx=[], sfx=[{"type": "hit", "word": W("knocks"), "plus": 6, "gain": -9}, {"type": "hit", "word": W("knocks"), "plus": 12, "gain": -9}, {"type": "hit", "word": W("knocks"), "plus": 18, "gain": -9}], shadow=SH(0, -6, 26), **ROOM(open=0, branch=False, lampLight=60))
c = W("Do the thing")
S("45_thing", c, [A("vegaNight", 1.0, -8.0, 0, "drowsy", talk=[c, c + 3], faces=[(W("she says"), "worried")])], cam((-0.6, 4.2, -0.4), (0.9, 4.0, -8), (-0.3, 4.2, -1.4), (0.9, 4.0, -8), 40), sfx=[{"type": "pop_soft", "at": 0}], shadow=SH(0, -6, 22), **ROOM(open=1, branch=False, lampLight=60))

# ================================================================== your turn
c = W("And that yawn")
S("46_you", c, [A("pip", 0, 0, 0, "smug", faces=[(W("since I started"), "evilGrin")], clips=[("armsCrossed", W("you've been"))])], cam((-1.6, 4.4, 10.6), (0, 4.1, 0), (0.2, 4.5, 7.9), (0, 4.15, 0), 42, ease="easeInOutSine"), vfx=[polvo("#c8b8ff", centre=(0, 5, 2), box_=(14, 10, 10), count=50)], crowds=[gente(34, [-13, -26, 13, -4.2], 0, "yawning", 5)], sfx=[{"type": "riser", "at": 14, "gain": -7}], shadow=SH(0, -6, 40), **DAY)
c = W("Let it out")
S("47_out", c, [A("pip", 0, 0, 0, "yawnBig", clips=[("yawnStretch", -6)])], cam((0.75, 4.5, 8.8), (0, 4.15, 0), (0.7, 4.5, 8.6), (0, 4.15, 0), 42), vfx=[bostezo((0, 3.9, 0.9), (0.2, 4.2, 8.4), -2, 22, size=2.6, gain=0.7)], crowds=[gente(34, [-13, -26, 13, -4.2], 0, "yawning", 5)], sfx=[{"type": "extra/yawn", "at": 0}], shadow=SH(0, -6, 40), **DAY)

finish("narration", names=["Vega", "Gus"], keys=["superpower", "breathes fire", "ninety feet", "banned", "falls off", "opened its eyes", "furious", "exploded", "three hundred feet", "louder", "screaming", "picked up my house", "swimming pool", "thousand years", "climbed up its nose", "opened my mouth", "nobody wins", "four clouds", "very gently", "like a cat", "Do the thing", "Let it out"], endHold=9)
