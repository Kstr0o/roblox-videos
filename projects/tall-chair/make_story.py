"""The school where your chair grows when somebody is scared of you, and the kid who is at forty feet and does not know why (29/12, ~100 s): Earl, nine locks and a monster that hides behind a cafeteria.
Run: python make_story.py, then scripts/build-video.ts. One foot of the story = 0.6 studs."""
import os, sys, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *
init(__file__)
shake = lambda f0, f1, a=0.5, d=0.9: [{"f0": max(0, f0), "f1": max(0, f0) + max(2, f1 - f0), "ampDeg": [a * 0.6, a], "mode": "alt", "decay": d}]
SH = lambda x=0, z=0, e=36: {"focus": [x, 0, z], "extent": e}
kk = lambda keys: [{"f": k[0], "pos": list(k[1]), **(k[2] if len(k) > 2 else {})} for k in keys]
snd = lambda t, at=0, gain=0, **kw: {"type": t, "at": at, "gain": gain, **kw}
# ---- the light: a bright school day, warm classrooms, a blue basement, a violet storm on Friday, a gold evening when it is over, and noon again
FURIA = {"sky": {"top": "#3c3a78", "horizon": "#f0946a", "haze": "#f4b48a", "gradientHeight": 0.55, "hazeHeight": 0.08, "cloudLight": "#f0a090", "cloudDark": "#3a3064", "cloudCover": 0.5, "cloudScale": 1.1, "cloudSeed": 6}, "fog": {"color": "#a88aa8", "density": 0.0022}, "lights": {"hemi": {"sky": "#b0a8e8", "ground": "#7a5a60", "intensity": 1.15}, "key": {"color": "#ffb888", "intensity": 3.2, "from": [0.55, 0.5, 0.65], "shadow": True}, "fill": {"color": "#8a9aff", "intensity": 0.8, "from": [-0.6, 0.35, 0.4]}}}
def luz(L, frm, fill=(-0.6, 0.35, -0.4)):
    return {**L, "lights": {**L["lights"], "key": {**L["lights"]["key"], "from": list(frm)}, "fill": {**L["lights"]["fill"], "from": list(fill)}}}
FURIA_B = luz(FURIA, (0.5, 0.5, -0.7))   # looking at +Z
FURIA_L = luz(FURIA, (0.75, 0.5, -0.1), (0.4, 0.3, 0.7))   # looking at -X
ORO = {"sky": {"top": "#5a86c8", "horizon": "#ffcf8a", "haze": "#ffe2ac", "gradientHeight": 0.5, "hazeHeight": 0.07, "cloudLight": "#fff0d4", "cloudDark": "#e8a894", "cloudCover": 0.36, "cloudScale": 1.1, "cloudSeed": 14}, "fog": {"color": "#e0c8a8", "density": 0.0018}, "lights": {"hemi": {"sky": "#d0d0ee", "ground": "#a88064", "intensity": 1.2}, "key": {"color": "#ffcc84", "intensity": 3.5, "from": [0.55, 0.5, 0.65], "shadow": True}, "fill": {"color": "#a8b8ff", "intensity": 0.7, "from": [-0.6, 0.35, 0.4]}}}
ORO_B = luz(ORO, (0.5, 0.5, -0.7))
patio = lambda look="VALLEY_DAY", ex=None, **p: dict(set="chairYard", lookName=look, setParams=p, **({"look_": ex} if ex else {}))
viernes = lambda ex=None, **p: patio("VALLEY_DUSK", ex or FURIA, **{"hole": True, "gymHole": True, "noCafe": True, "lamps": 0.8, **p})
aula = lambda **p: dict(set="chairHall", lookName="INSIDE_WARM", setParams=p)
sotano = lambda light=1, **p: dict(set="basementHall", lookName="NIGHT_ROOM", setParams={"light": light, **p})
# in the basement corridor, looking out from the stairs: the light comes from the camera
sotano_f = lambda light=1: {**sotano(light), "look_": {"lights": {"hemi": {"sky": "#e8ecff", "ground": "#a08a7c", "intensity": 1.5}, "key": {"color": "#ffe6c0", "intensity": 2.6, "from": [-0.45, 0.5, -0.8], "shadow": False}, "fill": {"color": "#a8c0ff", "intensity": 0.7, "from": [0.7, 0.3, -0.3]}}}}
gimnasio = lambda **p: dict(set="chairGym", lookName="INSIDE_WARM", setParams=p)

# ---- a chair, and whoever sits on it
def bez(t):  # the engine's "smooth"
    lo, hi = 0.0, 1.0
    for _ in range(24):
        m = (lo + hi) / 2; x = 3 * (1 - m) ** 2 * m * 0.4 + 3 * (1 - m) * m * m * 0.2 + m ** 3
        lo, hi = (m, hi) if x < t else (lo, m)
    m = (lo + hi) / 2
    return 3 * (1 - m) * m * m + m ** 3
def valor(keys, name, f, d):
    a = None
    for k in keys:
        if name not in k: continue
        if k["f"] <= f: a = k; continue
        if a is None: return k[name]
        t = (f - a["f"]) / (k["f"] - a["f"]); u = t if k.get("ease") == "linear" else bez(t)
        return [p + (q - p) * u for p, q in zip(a[name], k[name])] if name == "pos" else a[name] + (k[name] - a[name]) * u
    return a[name] if a else d
def en_silla(sk, local, f):
    """world position of a point given from the middle of the seat (x, up, forward) at frame f, and the pitch of the chair"""
    p, h, g = valor(sk, "pos", f, [0, 0, 0]), max(0.12, valor(sk, "h", f, 1.5)), math.radians(valor(sk, "yaw", f, 0)); q = math.radians(valor(sk, "pitch", f, 0))
    x, y, z = local[0], h + local[1], local[2]; y, z = y * math.cos(q) - z * math.sin(q), y * math.sin(q) + z * math.cos(q)
    return (p[0] + x * math.cos(g) + z * math.sin(g), p[1] + y, p[2] - x * math.sin(g) + z * math.cos(g)), valor(sk, "pitch", f, 0)
def silla(*keys, **kw):
    """Earl, or any chair with face=False: (frame, pos, h, extras)"""
    return {"type": "tallChair", "keys": [{"f": k[0], "pos": list(k[1]), "h": k[2], **(k[3] if len(k) > 3 else {})} for k in keys], **kw}
def sentado(ch, s, n=0, face="neutralTalk", giro=0, clips=None, **kw):
    """somebody sitting on the chair `s` (its effect), for n frames if it moves"""
    q = [(f, *en_silla(s["keys"], (0, -1.5, 0.1), f)) for f in range(0, n + 3, 3)] if n else [(0, *en_silla(s["keys"], (0, -1.5, 0.1), 0))]
    return A(ch, q[0][1][0], q[0][1][2], valor(s["keys"], "yaw", 0, 0) + giro, face, clips=[("sit", -9), *(clips or [])], path=[{"f": f, "pos": [p[0], p[2]]} for f, p, _ in q] if n else None, lift=[{"f": f, "y": p[1], "pitch": g} for f, p, g in q], **kw) if n else A(ch, q[0][1][0], q[0][1][2], valor(s["keys"], "yaw", 0, 0) + giro, face, clips=[("sit", -9), *(clips or [])], lift=[{"f": 0, "y": q[0][1][1], "pitch": q[0][2]}], **kw)
def orejas(s, n=0, droop=0):
    return {"type": "bunnyEars", "keys": [{"f": f, "pos": list(en_silla(s["keys"], (0, -1.5, 0.1), f)[0]), "yaw": valor(s["keys"], "yaw", 0, 0), "droop": droop, "ease": "linear"} for f in range(0, n + 3, 3)]}
def cerca(s, a, b=None, t=(0, -0.3, 0), fov=40, f=0, n=0, shake=None, ease="linear"):
    """camera given from the head of whoever sits on `s`: at frame f at the start, at frame n at the end"""
    h0 = en_silla(s["keys"], (0, 2.9, 0.1), f)[0]; h1 = en_silla(s["keys"], (0, 2.9, 0.1), n or f)[0]; m = lambda h, d: tuple(p + q for p, q in zip(h, d))
    return cam(m(h0, a), m(h0, t), m(h1, b or a), m(h1, t), fov, shake, ease)
_S = S
def S(id, cue, actors, camera, set, vfx=None, **kw):
    """what follows somebody is written relative to them"""
    for v in vfx or []:
        if "follow" in v:
            (x, z), g = actors[v["follow"]]["pos"], math.radians(actors[v["follow"]].get("yaw", 0))
            for k in v["keys"]:
                px, py, pz = k["pos"]; k["pos"] = [px * math.cos(g) + pz * math.sin(g) + x, py, pz * math.cos(g) - px * math.sin(g) + z]; k["yaw"] = k.get("yaw", 0) + actors[v["follow"]].get("yaw", 0)
    return _S(id, cue, actors, camera, set, vfx=vfx, **kw)
bestia = lambda *keys, **kw: {"type": "basementBeast", "scale": 1.5, "keys": kk(keys), **kw}
caja = lambda *keys, **kw: {"type": "cafeBox", "scale": 1.35, "keys": kk(keys), **kw}
puerta = lambda *keys, **kw: {"type": "lockDoor", "keys": kk(keys or [(0, (0, 0, -7))]), **kw}
galleta = lambda *keys, **kw: {"type": "cookies", "keys": kk(keys), **kw}
ojos = lambda *keys, **kw: {"type": "pairEyes", "keys": kk(keys), **kw}
golpe = lambda pos, at, size=1.0, kind="wood", n=40, power=1.0, dust=True, **kw: {"type": "smash", "kind": kind, "pos": list(pos), "at": at, "n": n, "size": size, "power": power, "dust": dust, **kw}
motas = lambda c="#fff4dc", centre=(0, 6, 4), box_=(28, 12, 24), n=60: polvo(c, centre=centre, box_=box_, count=n)
brillo = lambda c="#ffe0a8", centre=(0, 30, -18), box_=(24, 14, 22), n=70: chispas(c, centre=centre, box_=box_, count=n)
SHIRTS = ["#d8604a", "#5a9ad0", "#7ab86a", "#c87ab0", "#f0e8d8", "#6a6ab0", "#4aa8a0"]
gente = lambda n, area, facing=0, mood="calm", seed=3, **kw: {"palette": "water", "count": n, "area": area, "facing": facing, "cheer": kw.pop("cheer", 0), "mood": mood, "seed": seed, "shirts": SHIRTS, **kw}
T = (0, 0, -20.6)   # where Earl's legs stand under the hole in the roof
R = (-5.2, 0, -10)  # next to the ruler of the classroom
FT = 0.6

# ================================================================== the hook: a chair through a roof
c = W("My chair just went")
E0 = silla((0, T, 21), (7, T, 28.6), (15, T, 27))
S("00_roof", c, [sentado("pip", E0, 18, "scream", faces=[(W("roof"), "hollowShock")], look=(0, 0.02), clips=[("armsUp", -9), ("sit", at_frame(20))])],
  {"fov": 50, "keys": [{"f": 0, "pos": [3.4, 24.6, -6.4], "target": [0, 23.0, -20.6]}, {"f": 10, "pos": [3.2, 31.6, -7.2], "target": [0, 28.8, -20.6], "ease": "easeInOutSine"}, {"u": 1, "pos": [2.2, 31.0, -8.6], "target": [0, 28.7, -20.6]}], "shake": shake(0, 14, 1.0, 0.86)},
  vfx=[E0, golpe((0, 18.6, -20.4), -1, 1.5, n=70, power=1.3), motas("#ffe8c8", (0, 27, -18), (22, 14, 14), 50)], sfx=[snd("hit", 0, 5), snd("extra/creak", 1, 2), snd("whoosh_short", 0, 0), snd("riser", 0, -8)], shadow=SH(0, -22, 34), punch=[1], **patio(hole=True))
c = W("And I'm still")
E1 = silla((0, T, 27, {"lid": 0.6}))
S("01_still", c, [sentado("pip", E1, face="awkward", clips=[("wave", at_frame(4))]), A("kida", -4.6, 8.6, 190, "hollowShock", clips=[("pointUp", at_frame(0))]), A("janitor", 4.8, 9.4, 172, "blank", clips=[("lookUpAwe", at_frame(2))])], cam((-6, 1.6, 23), (0.4, 14, -20), (-5, 1.9, 21), (0.4, 15, -20), 62), vfx=[E1, {"type": "bits", "pos": [0, 19, -16], "at": 0, "count": 18, "colors": ["#3f7a80", "#a8744a", "#fbf4e2"], "speed": 0.2, "size": 0.5, "up": 0.1}, motas()], sfx=[snd("bell_pop", 6, -6), snd("extra/creak", 2, -3)], shadow=SH(0, -10, 50), **patio(hole=True))
# ================================================================== how the school works
c = W("At my school")
CH = [("kida", -8.4, 1.2, 1.5, "bigHappy"), ("dot", -3.2, 0.2, 1.5, "neutralTalk"), ("kidb", 2.6, 0.6, 3.4, "smug"), ("kidc", 8.0, 1.4, 1.5, "blank")]
CC = ["#5a9ac0", "#e8b04a", "#c86a5a", "#7ab07a"]
sill = [silla((0, (x, 0, z), h if i != 2 else 1.5, {}), *([(6, (x, 0, z), 1.5), (20, (x, 0, z), h)] if i == 2 else []), face=False, cushion=CC[i], color="#d8a468") for i, (ch, x, z, h, e) in enumerate(CH)]
S("02_school", c, [sentado(ch, s, 24 if i == 2 else 0, e, clips=[("armsUp", at_frame(9))] if i == 2 else []) for i, ((ch, x, z, h, e), s) in enumerate(zip(CH, sill))], cam((0.6, 13, 25), (0, 9, -8), (0.4, 6.6, 18.5), (0, 5.4, -4), 54, ease="easeInOutSine"), vfx=[*sill, motas()], sfx=[snd("bell", 0, -8), snd("extra/creak", 7, 0), snd("whoosh_short", 7, -5)], shadow=SH(0, 0, 44), **aula())
c = W("when somebody is scared")
K1 = silla((0, (-2.6, 0, 0), 1.5, {"yaw": 70}), (5, (-2.6, 0, 0), 1.5), (13, (-2.6, 0, 0), 4.2, {"yaw": 70}), face=False, cushion="#c86a5a", color="#d8a468")
S("03_scared", c, [sentado("kidb", K1, 16, "roar", clips=[("castUpBoth", at_frame(3))]), A("kida", 4.0, 1.0, -84, "scream", clips=[("cower", at_frame(4))])], cam((0.8, 3.4, 16.6), (0.3, 4.0, 0), (0.9, 3.8, 15.2), (0.4, 4.6, 0), 52, shake=shake(5, 16, 0.6)), vfx=[K1, motas()], sfx=[snd("extra/roar", 2, -6), snd("extra/creak", 6, 1)], shadow=SH(0, 0, 30), **aula())
c = W("The more scared")
ESC = [("kidc", 1.5, "worried"), ("kidb", 3.2, "smug"), ("dot", 1.5, "blank")]
K2 = silla((0, (1.2, 0, -2), 1.5), (40, (1.2, 0, -2), 13, {"ease": "linear"}), face=False, cushion="#7a5ab0", color="#d8a468")
S("04_higher", c, [sentado("kidc", K2, 57, "whoop", clips=[("armsUp", at_frame(4))])], cam((4.6, 4.6, 10), (1.2, 4.4, -2), (4.0, 15.4, 9), (1.0, 14.8, -2), 50), vfx=[K2, motas("#fff4dc", (0, 10, 2), (26, 22, 18), 80)], crowds=[gente(16, [-12, 3.5, 12, 9], 180, "panic", 4)], sfx=[snd("extra/creak", 0, 0), snd("whoosh_air", 2, -4), snd("riser", 0, -8)], shadow=SH(0, 0, 40), **aula())
c = W("Knox is at nine")
KN = silla((0, R, 9 * FT, {"lid": 0}), face=False, cushion="#4a3a6a", color="#8a5a3a")
S("05_knox", c, [sentado("knox", KN, face="smug", clips=[("armsCrossed", at_frame(0))])], cam((-1.8, 3.6, 5.6), (-6.0, 6.6, -10), (-2.4, 4.0, 3.6), (-6.0, 7.0, -10), 46), vfx=[KN, motas()], sfx=[snd("bell_pop", 1, -4)], shadow=SH(-4, -8, 30), **aula())
hud("nine feet", "Knox", "9 FT", HUD_INFO)
c = W("He growls at first")
KN2 = silla((0, (-1.6, 0, -2.4), 5.0, {"yaw": 24}), (8, (-1.6, 0, -2.4), 5.0), (14, (-1.6, 0, -2.4), 5.6, {"yaw": 24}), face=False, cushion="#4a3a6a", color="#8a5a3a")
S("06_growl", c, [sentado("knox", KN2, 18, "roar", faces=[(W("to keep it up"), "smug")], clips=[("castForward", at_frame(2))]), A("kida", 2.6, 3.0, 215, "crying", clips=[("cower", at_frame(3))], scale=[{"f": 0, "v": 0.72}]), A("kidb", 4.6, 2.2, 230, "scream", clips=[("cower", at_frame(5))], scale=[{"f": 0, "v": 0.72}])], cam((4.6, 2.6, 13.6), (0.2, 5.0, -1), (4.2, 2.8, 12.2), (0.2, 5.6, -1), 50, shake=shake(2, 14, 0.4)), vfx=[KN2, motas()], sfx=[snd("extra/roar", 1, -4), snd("extra/creak", 9, -1)], shadow=SH(0, 0, 30), **aula())
c = W("The lunch lady")
LU = silla((0, R, 11 * FT, {}), face=False, cushion="#f0a8b8", color="#b8b8c0")
S("07_lunch", c, [sentado("lunch", LU, face="deadpan", clips=[("holdUp", at_frame(0))])], cam((-8.8, 5.0, 3.4), (-5.0, 8.4, -10), (-7.8, 5.6, 1.8), (-5.0, 8.8, -10), 46), vfx=[LU, props(cyl((-3.6, 11.0, -9.2), (0.16, 3.0), "#c8ccd4"), {"shape": "sphere", "pos": [-3.6, 12.8, -9.0], "size": [1.1, 0.9, 1.1], "color": "#c8ccd4"}), motas()], sfx=[snd("bell_pop", 1, -5)], shadow=SH(-4, -8, 30), **aula())
hud("eleven", "Lunch lady", "11 FT", HUD_INFO)
c = W("Nobody asks")
S("08_nobody", c, [A("kidc", -2.4, 6, 8, "nervous", look=(-0.1, 0)), A("dot", 0.6, 5.4, 0, "awkward"), A("kidb", 3.4, 6.2, -8, "nervous", look=(0.1, 0))], cam((0.4, 4.4, 15.6), (0.5, 3.9, 5.6), (0.4, 4.4, 14.4), (0.5, 3.9, 5.6), 40), vfx=[silla((0, (-5.2, 0, -7), 6.6, {}), face=False, cushion="#f0a8b8", color="#b8b8c0"), motas()], sfx=[snd("extra/drip", 4, -4)], shadow=SH(0, 3, 26), **aula())
c = W("I'm at forty")
E9 = silla((0, R, 40 * FT, {"lid": 0.55}))
S("09_forty", c, [sentado("pip", E9, face="awkward")], cam((1.2, 2.2, 3.4), (-5.0, 5.0, -10), (-1.0, 28.6, 2.2), (-5.4, 27.0, -10), 52, ease="easeInOutSine"), vfx=[E9, motas("#fff4dc", (-3, 18, 0), (20, 30, 16), 90)], sfx=[snd("whoosh_air", 0, 0), snd("riser", 0, -5), snd("bell_pop", 22, -3)], shadow=SH(-4, -8, 40), **aula())
hud("forty", "Me", "40 FT", HUD_DANGER)
c = W("And I say sorry")
S("10_lamp", c, [A("pip", -10.0, 7.6, 206, "awkward", faces=[(W("lamp posts"), "blushing")], clips=[("clapHard", at_frame(4))])], cam((-15.4, 4.4, 1.4), (-10.8, 4.4, 7.0), (-14.8, 4.4, 2.0), (-10.8, 4.5, 7.0), 50), vfx=[motas("#fff4dc", (-10, 5, 6), (18, 10, 16))], sfx=[snd("hit", 0, -4), snd("pop_soft", 8, -4)], shadow=SH(-10, 6, 30), **patio("VALLEY_DAY", {"lights": {"hemi": {"sky": "#cfe4ff", "ground": "#8a9a6a", "intensity": 1.3}, "key": {"color": "#fff0d0", "intensity": 3.2, "from": [-0.5, 0.7, -0.5], "shadow": True}}}))
# ================================================================== Earl
c = W("Nice view")
E11 = silla((0, R, 24, {"lid": 0.55, "look": [-0.4, 0.1, 0]}), talkWords=[c, c + 1])
S("11_earl", c, [sentado("pip", E11, face="awkward", look=(0, 0.1))], cerca(E11, (2.6, 2.6, 9.6), (2.2, 2.4, 8.4), (0.1, 1.6, 0), 46, n=1), vfx=[E11, motas("#fff4dc", (-4, 28, -6), (18, 14, 12))], sfx=[snd("extra/creak", 0, -3)], shadow=SH(-5, -8, 40), **aula(rule=False))
c = W("His name is Earl")
E12 = silla((0, R, 24, {"lid": 0.55, "look": [0, 0, 0]}))
S("12_name", c, [], cam((-2.2, 32.2, -1.8), (-5.2, 29.8, -10.6), (-2.8, 31.6, -3.4), (-5.2, 29.8, -10.6), 34), vfx=[E12, motas("#fff4dc", (-4, 30, -6), (14, 10, 10), 40)], sfx=[snd("bell_pop", 2, -5)], shadow=SH(-5, -8, 40), **aula(rule=False))
c = W("Nothing surprises Earl"); k = fr(W("Earl", 0, c), c)
E13 = silla((0, R, 24, {"lid": 0.55, "look": [0.5, 0.2, 0]}), (12, R, 24, {"look": [-0.3, 0.5, 0]}))
S("13_nothing", c, [sentado("pip", E13, face="scream", clips=[("cower", at_frame(5))])], cerca(E13, (-3.0, 2.0, 9.4), (-2.6, 1.8, 8.6), (0.1, 1.3, 0), 48, n=1, shake=shake(6, 18, 0.7)), vfx=[E13, golpe((-3.6, 33.6, -11.6), 5, 0.7, "stone", 22, 0.7, False), motas("#fff4dc", (-4, 28, -6), (18, 14, 12), 40)], sfx=[snd("hit", 5, 1), snd("extra/creak", 14, -2)], shadow=SH(-5, -8, 40), **aula(rule=False))
# ================================================================== the rule
c = W("There's one rule")
S("14_rule", c, [A("dot", 3.0, -5.4, 180, "neutralTalk", clips=[("lookUpAwe", at_frame(0))]), A("kidb", 6.4, -5.0, 180, "neutralTalk", clips=[("lookUpAwe", at_frame(4))])], cam((6.0, 3.0, 12), (4.0, 12, -12), (5.6, 7.0, 13), (3.4, 21.5, -12), 62, ease="easeInOutSine"), vfx=[motas("#fff4dc", (2, 16, 0), (24, 28, 18), 90)], sfx=[snd("whoosh_air", 0, -5)], shadow=SH(0, -6, 40), **aula(ruleY=27))
c = W("Fifty feet, and")
S("15_fifty", c, [], cam((-1.2, 27.6, 9.6), (1.4, 28.6, -12.8), (0.0, 28.0, 6.4), (2.0, 28.8, -12.8), 54), vfx=[silla((0, R, 24, {"lid": 0.55, "look": [0.6, 0.6, 0]})), motas("#fff4dc", (0, 28, -5), (24, 14, 14))], sfx=[snd("hit", 0, 0), snd("bell", 1, -5)], shadow=SH(-2, -10, 40), **aula(ruleY=33))
hud("Fifty feet", "Limit", "50 FT", HUD_DANGER)
c = W("My best friend Dot")
S("16_dot", c, [A("dot", 1.4, 5, -10, "crying", clips=[("cryHands", at_frame(3))])], cam((-1.2, 4.6, 14.6), (1.3, 4.0, 5), (-0.6, 4.4, 13.2), (1.3, 4.0, 5), 40), vfx=[motas()], sfx=[snd("extra/drip", 4, -3)], shadow=SH(0, 3, 26), **aula(desks=False))
c = W("Twice. So I")
S("17_twice", c, [A("dot", -0.6, 5.4, 14, "crying", clips=[("cower", -6)])], cam((1.6, 3.2, 10.6), (-0.5, 3.3, 5.4), (1.4, 3.2, 10.0), (-0.5, 3.4, 5.4), 38), vfx=[motas()], sfx=[snd("extra/drip", 1, -1), snd("pop_soft", 0, -4)], shadow=SH(0, 3, 26), **aula(desks=False))
# ================================================================== less scary
c = W("So I tried")
S("18_tried", c, [A("pip", 0, 13, 0, "grittedAngry", clips=[("heroStance", at_frame(2))])], cam((-2.8, 2.0, 21), (0, 4.0, 13), (-2.4, 2.0, 20), (0, 4.1, 13), 42), vfx=[motas()], sfx=[snd("whoosh_short", 2, -5)], shadow=SH(0, 10, 30), **patio())
c = W("I wore a bunny")
S("19_bunny", c, [A("pipb", 0, 12, 8, "deadpan", faces=[(W("week"), "awkward")], clips=[("showBand", at_frame(14))])], cam((2.8, 4.8, 21.4), (0, 4.6, 12), (2.2, 4.8, 20), (0, 4.6, 12), 44), vfx=[{"type": "bunnyEars", "follow": 0, "keys": kk([(0, (0, 0, 0))])}, brillo("#ffd0e0", (0, 6, 12), (12, 8, 8), 40)], crowds=[gente(9, [-9, 2, 9, 6], 0, "stunned", 6)], sfx=[snd("pop_b", 0, -2), snd("bell_pop", 5, -6)], shadow=SH(0, 9, 30), **patio())
c = W("I baked three hundred")
S("20_cookies", c, [A("pipb", 0, -3.4, 0, "bigHappy", clips=[("armsUp", at_frame(3))])], cam((-3.6, 5.8, 13), (0, 3.4, -1), (-3.0, 5.4, 11.4), (0, 3.5, -1), 48), vfx=[{"type": "cookies", "heap": {"n": 300, "r": 5.2, "h": 4.0, "pos": [0, 0, 1.2]}}, {"type": "bunnyEars", "follow": 0, "keys": kk([(0, (0, 0, 0))])}, motas("#ffe8c0")], sfx=[snd("pop_soft", 1, -3), snd("pop_soft", 4, -4), snd("pop_soft", 7, -5)], shadow=SH(0, 0, 30), **aula(desks=False))
hud("three hundred", "Cookies", "300", HUD_OK)
c = W("I dropped one")
S("21_drop", c, [A("pipb", 1.6, -4.2, 200, "hollowShock", clips=[("reachForward", -4)])], cam((3.4, 9.6, 1.6), (0.3, 1.4, -9), (2.8, 9.0, 0.0), (0.2, -1.0, -12), 50), vfx=[{"type": "bunnyEars", "follow": 0, "keys": kk([(0, (0, 0, 0))])}, galleta((0, (0.6, 3.2, -6.6), {"spin": 0}), (8, (0.3, 0.4, -9), {"spin": 200}), (12, (0.2, 1.0, -10.2), {"spin": 300}), (18, (0, -2.6, -12.4), {"spin": 520}), (22, (0, -2.0, -13.6), {"spin": 640}), (30, (0, -6.5, -17), {"spin": 900}), (44, (0, -12, -24), {"spin": 1400}))], sfx=[snd("pop_soft", 8, -2), snd("pop_soft", 18, -4), snd("pop_soft", 27, -7)], shadow=SH(0, -8, 26), **sotano(1))
c = W("and something in the dark"); k = fr(W("ate"), c)
S("22_ate", c, [], cam((0, 0.6, -13), (0, -5.6, -27), (0, -1.0, -15.5), (0, -6.0, -27), 46), vfx=[ojos((0, (0, -5.4, -27), {"open": 0}), (4, (0, -5.4, -27), {"open": 0}), (8, (0, -5.4, -27), {"open": 1, "look": [0.2, 0.7, 0]}), (k, (0, -5.4, -27), {"open": 1, "look": [0, -0.5, 0]}), (k + 4, (0, -5.8, -26), {"open": 0.5, "look": [0, -0.5, 0]}), (k + 12, (0, -5.4, -27), {"open": 1, "look": [0, 0, 0]}), size=0.95), galleta((0, (0.3, 2.0, -20), {"spin": 0}), (k, (0, -7.6, -25), {"spin": 700}), eaten=k)], sfx=[snd("bell_pop", 8, -8), snd("clap_mitten", k, 4), snd("extra/rumble", 0, -4)], shadow=SH(0, -20, 26), **sotano(0.25))
c = W("You're welcome", 0)
S("23_welcome", c, [A("pipb", 0, -5.4, 180, "bigHappy", talk=[c, c + 1], clips=[("handUpQuick", at_frame(2))])], cam((1.8, 3.4, -13.6), (0, 4.4, -5.4), (1.5, 3.5, -12.8), (0, 4.4, -5.4), 42), vfx=[{"type": "bunnyEars", "follow": 0, "keys": kk([(0, (0, 0, 0))])}], sfx=[snd("bell_pop", 1, -4)], shadow=SH(0, -4, 22), **sotano_f(0.8))
c = W("I went up six")
E24 = silla((0, R, 24, {"lid": 0.5}), (3, R, 24), (10, R, 28.3), (16, R, 27.6, {"lid": 0.5}))
S("24_six", c, [sentado("pipb", E24, 18, "whoop", faces=[(W("six feet"), "scream")], clips=[("armsUp", at_frame(3))])], cam((-1.6, 24.4, 1.6), (-5.4, 26.6, -10), (-1.2, 27.0, 2.6), (-5.2, 30.4, -10), 50, ease="easeInOutSine", shake=shake(3, 14, 0.6)), vfx=[E24, orejas(E24, 18), motas("#fff4dc", (-4, 28, -6), (18, 14, 12))], sfx=[snd("extra/creak", 2, 3), snd("whoosh_short", 3, 0), snd("hit", 10, -4)], shadow=SH(-5, -8, 40), **aula(ruleY=33))
hud("six feet", "Me", "+6 FT", HUD_DANGER)
c = W("Four to go")
E25 = silla((0, R, 27.6, {"lid": 0.55, "look": [0.5, 0.5, 0]}), talkWords=[c, c + 2])
S("25_four", c, [sentado("pipb", E25, face="awkward", look=(0.05, 0.12))], cerca(E25, (-2.6, 1.2, 9.4), (-2.2, 1.2, 8.4), (0.2, 1.7, 0), 48, n=1), vfx=[E25, orejas(E25, droop=1), motas("#fff4dc", (-4, 32, -6), (18, 12, 12), 40)], sfx=[snd("extra/creak", 0, -3)], shadow=SH(-5, -8, 40), **aula(ruleY=33))
# ================================================================== so who was it
c = W("Then I asked")
S("26_asked", c, [A("pip", -2.0, 9.6, 70, "neutralTalk", clips=[("reachForward", at_frame(3))]), A("kidc", 2.6, 10.6, -96, "neutralTalk"), A("janitor", 5.2, 7.6, -80, "blank"), A("kidb", 7.6, 5.0, -70, "blank"), A("lunch", 10.0, 2.4, -66, "deadpan")], cam((-6.6, 5.4, 17.6), (1.6, 3.6, 7.4), (-5.4, 5.0, 17.0), (2.4, 3.8, 7.0), 50), vfx=[motas()], crowds=[gente(16, [11, -8, 20, 0], -70, "calm", 5)], sfx=[snd("pop_soft", 4, -4), snd("pop_soft", 16, -5)], shadow=SH(2, 6, 40), **patio())
c = W("Six hundred and twelve")
S("27_no", c, [A("kida", -3.6, 13, 6, "eyesClosedTalk", clips=[("shrugOut", at_frame(2))]), A("kidc", 0, 14, 0, "neutralTalk", clips=[("shrugOut", at_frame(5))]), A("kidb", 3.6, 13, -6, "bigHappy", clips=[("shrugOut", at_frame(8))])], cam((0.4, 6.8, 27), (0, 4.0, 10), (0.4, 7.8, 29.5), (0, 4.0, 6), 50), vfx=[motas()], crowds=[gente(150, [-24, -14, 24, 10], 0, "calm", 8)], sfx=[snd("crowd_cheer", 0, -12)], shadow=SH(0, 2, 60), **patio())
hud("Six hundred and twelve", "Scared of me?", "612 NO", HUD_OK)
c = W("Knox laughed so hard"); k = fr(W("fell"), c)
KN3 = silla((0, (0.6, 0, -3), 5.4, {"yaw": -8}), face=False, cushion="#4a3a6a", color="#8a5a3a")
S("28_laugh", c, [A("knox", 0.6, -2.9, -8, "laugh", faces=[(W("fell"), "hollowShock")], clips=[("sit", -9), ("laughHard", at_frame(1)), ("sit", at_frame(max(2, k - 2)))], path=[{"f": 0, "pos": [0.6, -2.9]}, {"f": k, "pos": [0.6, -2.9]}, {"f": k + 11, "pos": [3.0, 1.0]}], lift=[{"f": 0, "y": 3.9}, {"f": k, "y": 3.9, "pitch": 0}, {"f": k + 5, "y": 4.0, "pitch": 50, "roll": -20}, {"f": k + 11, "y": 0.7, "pitch": 92, "roll": -30}])], cam((4.6, 4.8, 11), (0.6, 6.2, -3), (5.0, 3.0, 11), (1.6, 3.4, -1), 52, shake=shake(k + 11, k + 22, 0.9), ease="easeInOutSine"), vfx=[KN3, {"type": "steamBurst", "pos": [3, 0.3, 2], "at": k + 11, "dur": 26, "size": 1.6, "rise": 1.4, "n": 12, "color": "#e8d8b8", "shade": "#b8a080"}, motas()], sfx=[snd("extra/crowd_cheer", 0, -10), snd("whoosh_short", k, -1), snd("hit", k + 11, 3)], shadow=SH(0, -1, 30), **aula())
c = W("So who was it")
E29 = silla((0, R, 27.6, {"lid": 0.55, "look": [0, -0.5, 0]}))
S("29_who", c, [sentado("pip", E29, face="worried", look=(-0.08, 0.02))], cerca(E29, (3.4, 1.0, 9.0), (3.0, 0.9, 8.0), (0, 0.8, 0), 46, n=1), vfx=[E29, motas("#fff4dc", (-4, 32, -6), (18, 12, 12), 40)], sfx=[snd("bell", 1, -6)], shadow=SH(-5, -8, 40), **aula(ruleY=33))
c = W("One weird thing")
S("30_weird", c, [A("pip", 0, 3, 170, "worried", clips=[("walk", -4)], path=[{"f": 0, "pos": [0, 4.4]}, {"u": 1, "pos": [0, 2.2]}])], cam((2.6, 4.0, 13.4), (0, 4.0, -4), (2.3, 4.2, 11.4), (0, 4.2, -6), 44), vfx=[puerta()], sfx=[snd("click", 4, -4), snd("extra/drip", 10, -5)], shadow=SH(0, -2, 26), **sotano(0.9))
c = W("The basement door had"); k = fr(W("nine new locks"), c)
S("31_locks", c, [], cam((-1.6, 3.6, 4.6), (0, 4.8, -7), (-0.6, 4.4, 2.0), (0, 5.0, -7), 48), vfx=[puerta(shuts=[max(1, k - 12) + i * 3 for i in range(9)])], sfx=[snd("click", max(1, k - 12) + i * 3, 0 - (i % 3)) for i in range(9)], shadow=SH(0, -6, 22), **sotano(1))
hud("nine new locks", "New locks", "9", HUD_INFO)
c = W("And the janitor")
S("32_janitor", c, [A("janitor", -0.9, 0.4, 10, "worried", clips=[("shrugOut", at_frame(4))])], cam((1.8, 4.2, 9.4), (-0.8, 4.0, 0.4), (1.4, 4.2, 8.6), (-0.8, 4.0, 0.4), 42), vfx=[puerta(shuts=[-20] * 9), props(cyl((-3.6, 3.2, 0.6), (0.16, 6.4), "#c89a5a"), box((-3.6, 0.35, 0.7), (1.8, 0.7, 0.6), "#e8e4d8"))], sfx=[snd("pop_soft", 5, -3)], shadow=SH(0, -2, 22), **sotano(1))
# ================================================================== Friday
c = W("On Friday"); k = fr(W("nine locks broke"), c)
S("33_friday", c, [], cam((1.0, 2.6, 4.6), (0, 4.9, -7), (0.6, 2.4, 6.2), (0, 4.7, -7), 52, shake=shake(max(0, k - 6), k + 40, 1.0, 0.97)), vfx=[puerta((0, (0, 0, -7), {"shake": 0.4}), (max(1, k - 4), (0, 0, -7), {"shake": 1.6}), (k + 30, (0, 0, -7), {"shake": 2}), shuts=[-20] * 9, pops=[max(2, k - 2) + i * 2 for i in range(9)]), {"type": "bits", "pos": [0, 5, -6], "at": k, "count": 26, "colors": ["#ffd060", "#ffffff", "#ff9a3a"], "speed": 0.4, "size": 0.14, "up": 0.2}], sfx=[snd("extra/rumble", 0, 3)] + [snd("hit" if i % 3 == 0 else "click", max(2, k - 2) + i * 2, 1) for i in range(9)], shadow=SH(0, -6, 22), punch=[k], **sotano(0.6))
c = W("It came up through"); k = 5
S("34_gym", c, [A("kida", -5.6, 9.6, 16, "scream", clips=[("runLeaning", -3)], path=[{"f": 0, "pos": [-5.6, 9]}, {"u": 1, "pos": [-8, 19]}]), A("dot", 5.4, 10, -14, "scream", clips=[("runLeaning", -3)], path=[{"f": 0, "pos": [5.4, 9.6]}, {"u": 1, "pos": [8, 19]}])], cam((3.6, 3.4, 26), (0, 8, -2), (3.0, 3.0, 27.5), (0, 11, -2), 58, shake=shake(k, k + 40, 1.6, 0.96)), vfx=[{"type": "basementBeast", "scale": 0.8, "keys": kk([(0, (0, -23, -3), {"jaw": 0.2, "brow": 0.6}), (k, (0, -22, -3), {}), (k + 14, (0, -6.5, -3), {"jaw": 0.7, "hl": [-13, 12, 6], "hr": [13, 12, 6], "brow": 1}), (k + 50, (0, -4, -3), {"jaw": 0.4, "hl": [-13, 11, 7], "hr": [13, 11, 7], "brow": 1})])}, golpe((0, 0.4, -2), k, 2.6, n=110, power=1.7, colors=["#d8a05c", "#b8803c", "#8a5a34", "#f0c890"]), motas("#ffe8c8", (0, 8, 2), (34, 16, 20), 80)], sfx=[snd("hit", k, 6), snd("extra/roar", k + 4, 2), snd("extra/rumble", 0, 4)], shadow=SH(0, 0, 50), punch=[k], **gimnasio(hole=True))
c = W("It was six stories")
S("35_six", c, [], cam((-9, 2.0, 46), (0, 17, 0), (-8, 2.0, 44), (0, 22, 0), 66, ease="easeInOutSine", shake=shake(0, 40, 0.5, 0.98)), vfx=[bestia((0, (2, 0, 0), {"jaw": 0.15, "brow": 0.9, "hl": [-12, 14, 4], "hr": [12, 14, 4]}), (50, (2, 0, 1.5), {"jaw": 0.3, "brow": 0.9, "hl": [-13, 16, 4], "hr": [13, 16, 4]})), motas("#ffd0a8", (0, 14, 14), (50, 28, 30), 90)], crowds=[gente(36, [-14, 14, 14, 30], 10, "panic", 4, run=True, walk=1)], sfx=[snd("extra/rumble", 0, 3), snd("hit", 2, 2), snd("hit", 22, 3)], shadow=SH(0, 6, 80), **viernes(noCafe=False, lamp=True))
hud("six stories", "Height", "6 STORIES", HUD_DANGER)
c = W("with teeth like")
S("36_teeth", c, [], cam((5.0, 20, 31), (0, 23.4, 6), (3.6, 20.6, 27), (0, 22.6, 6), 48, shake=shake(0, 30, 0.5, 0.98)), vfx=[bestia((0, (0, 0, 0), {"jaw": 0.35, "brow": 1}), (12, (0, 0, 0), {"jaw": 1, "brow": 1}), (40, (0, 0, 0), {"jaw": 0.8, "brow": 1})), {"type": "steamBurst", "pos": [0, 22, 12], "at": 8, "dur": 30, "size": 1.4, "rise": 1, "n": 8, "color": "#f4e8f0", "shade": "#a890b8"}], sfx=[snd("extra/roar", 2, 0)], shadow=SH(0, 6, 60), **viernes(noCafe=False))
c = W("Everybody ran")
S("37_ran", c, [A("lunch", -2.8, 14, 4, "scream", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [-2.8, 13]}, {"u": 1, "pos": [-3.4, 24]}]), A("kidb", 2.6, 12, -4, "scream", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [2.6, 11]}, {"u": 1, "pos": [3.4, 23]}])], cam((0.4, 2.4, 31), (0, 5.6, 12), (0.4, 2.4, 33), (0, 5.4, 16), 54, shake=shake(0, 30, 0.8, 0.98)), vfx=[bestia((0, (0, 0, -6), {"jaw": 0.7, "brow": 1}), (40, (0, 0, -3), {"jaw": 0.8, "brow": 1})), motas("#ffd0a8", (0, 6, 14), (30, 12, 20))], crowds=[gente(40, [-14, 0, 14, 12], 0, "panic", 6, run=True, walk=1)], sfx=[snd("extra/crowd_panic", 0, -2), snd("hit", 4, 0)], shadow=SH(0, 12, 60), **viernes(noCafe=False))
c = W("Knox ran first")
S("38_knox", c, [A("knox", 0, -4, 0, "scream", clips=[("runLeaning", -4), ("armsUp", -2)], path=[{"f": 0, "pos": [0.6, -4]}, {"u": 1, "pos": [-0.4, 9]}])], cam((2.0, 3.2, 9), (0.4, 3.8, -4), (1.4, 3.2, 21), (-0.3, 3.8, 9), 46, shake=shake(0, 26, 0.5, 0.98)), vfx=[motas()], crowds=[gente(14, [-10, -10, 10, -6], 0, "panic", 9, run=True, walk=1)], sfx=[snd("whoosh_quick", 1, 0), snd("extra/crowd_panic", 0, -6)], shadow=SH(0, 2, 40), **aula())
c = W("His chair was two")
KN4 = silla((0, (0, 0, 0), 5.4, {"yaw": 14}), (6, (0, 0, 0), 4.6), (30, (0, 0, 0), 0.2, {"yaw": 14}), face=False, cushion="#4a3a6a", color="#8a5a3a")
S("39_twoinch", c, [A("knox", 6.2, -9, 40, "scream", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [3.0, -7]}, {"u": 1, "pos": [15, -11]}])], cam((-2.4, 4.6, 11), (0.4, 5.0, 0), (-1.0, 1.2, 4.6), (0, 0.5, 0), 48, ease="easeInOutSine"), vfx=[KN4, motas()], sfx=[snd("whoosh_short", 2, 0), snd("extra/creak", 6, 0), snd("pop_soft", 30, 0)], shadow=SH(0, 0, 26), **aula())
hud("two inches tall", "Knox", "2 INCHES", HUD_INFO)
# ================================================================== up there, alone
E40 = silla((0, T, 27.6, {"lid": 0.5, "look": [0.2, 0.2, 0]}))
c = W("I didn't run")
S("40_didnt", c, [sentado("pip", E40, face="scream", clips=[("startle", at_frame(2))])], cerca(E40, (-3.0, -0.8, 9.0), (-2.6, -0.6, 8.0), (0, 0.6, 0), 46, n=1, shake=shake(0, 30, 0.4, 0.98)), vfx=[E40, motas("#ffd0a8", (0, 30, -18), (22, 14, 14))], sfx=[snd("extra/rumble", 0, -2)], shadow=SH(0, -22, 34), **viernes())
c = W("I was forty-six")
S("41_fortysix", c, [sentado("pip", E40, face="hollowShock", look=(0, -0.1))], cam((4.4, 40, -15.4), (0, 24, -19), (5.4, 47, -13.6), (0.4, 20, -17), 58, ease="easeInOutSine"), vfx=[E40, motas("#ffd0a8", (0, 26, -14), (30, 20, 20))], crowds=[gente(20, [-10, -6, 10, 6], 0, "panic", 4, run=True, walk=1)], sfx=[snd("whoosh_air", 0, -2)], shadow=SH(0, -16, 50), **viernes())
hud("forty-six feet up", "Me", "46 FT", HUD_DANGER)
c = W("It grabbed the whole"); k = fr(W("cafeteria"), c)
S("42_grab", c, [], cam((-12, 3.0, 40), (4, 14, 2), (-11, 3.0, 38), (4, 21, 2), 64, ease="easeInOutSine", shake=shake(8, 40, 1.0, 0.96)), vfx=[bestia((0, (5, 0, -4), {"box": [0, 1.0, 12], "jaw": 0.3, "brow": 1, "bow": 10}), (8, (5, 0, -4), {"box": [0, 1.0, 12], "bow": 10}), (26, (5, 0, -4), {"box": [0, 11, 12.4], "bow": 0, "jaw": 0.6, "brow": 1}), cafe=True), golpe((5, 1, 14), 8, 1.7, "stone", 60, 1.2), motas("#ffd0a8", (0, 12, 14), (44, 26, 30), 80)], sfx=[snd("hit", 8, 5), snd("extra/rumble", 4, 3), snd("extra/creak", 10, 2)], shadow=SH(4, 4, 70), **viernes())
c = W("with Dot still")
BD = bestia((0, (0, 0, 0), {"box": [0, 12, 12.4], "brow": 0.8, "shake": 0.4}), (40, (0, 0, 0), {"box": [0, 13, 12.4], "brow": 0.8, "shake": 0.4}), cafe=True)
S("43_dot", c, [A("dot", 1.5, 21.4, 4, "scream", clips=[("bangDoor", at_frame(0))], lift=[{"f": 0, "y": 18.0}, {"f": 40, "y": 19.5}])], cam((4.6, 25.0, 41), (1.6, 24.2, 20), (3.8, 25.6, 38), (1.6, 25.6, 20), 46, shake=shake(0, 30, 0.4, 0.98)), vfx=[BD], sfx=[snd("hit", 2, -3), snd("hit", 9, -3)], shadow=SH(0, 16, 50), **viernes())
c = W("It roared")
S("44_roar", c, [], cam((-4.4, 24, 31), (0, 26.4, 6), (-3.4, 24.4, 27), (0, 26.0, 6), 56, shake=shake(3, 36, 2.0, 0.97)), vfx=[bestia((0, (0, 0, 0), {"jaw": 0.2, "brow": 1, "hl": [-13, 9, 5], "hr": [13, 9, 5]}), (6, (0, 0, 0), {"jaw": 1, "hl": [-14, 14, 5], "hr": [14, 14, 5], "brow": 1}), (40, (0, 0, 0), {"jaw": 0.95, "hl": [-14, 14, 5], "hr": [14, 14, 5], "brow": 1})), {"type": "steamBurst", "pos": [0, 21, 14], "at": 5, "dur": 30, "size": 2, "rise": 1, "n": 12, "color": "#f4e8f0", "shade": "#a890b8"}], sfx=[snd("extra/roar", 3, 6), snd("extra/rumble", 3, 2)], shadow=SH(0, 6, 60), punch=[4], **viernes())
c = W("Then it turned"); k = fr(W("and there I was"), c)
S("45_turned", c, [sentado("pip", E40, face="scream")], cam((9.6, 32.4, -29), (0.9, 29.4, -8), (8.8, 32.0, -27.4), (0.6, 29.8, -8), 58), vfx=[E40, bestia((0, (0, 0, 9), {"yaw": 20, "jaw": 0.4, "brow": 1, "box": [0, 5, 12.4]}), (4, (0, 0, 9), {"yaw": 20}), (max(12, k), (0, 0, 9), {"yaw": 180, "jaw": 0.3, "brow": 1, "look": [0, 0, 0], "box": [0, 5, 12.4]}), cafe=True)], sfx=[snd("extra/creak", 4, 0), snd("whoosh_air", 4, 0), snd("hit", max(12, k), 1)], shadow=SH(0, -6, 60), **viernes(FURIA_B))
c = W("We were exactly")
S("46_same", c, [sentado("pip", E40, face="hollowShock")], cam((47, 32, -6.4), (0, 27.5, -6.8), (44, 31.6, -6.4), (0, 27.8, -6.8), 60), vfx=[E40, bestia((0, (0, 0, 10), {"yaw": 180, "jaw": 0.1, "brow": 0.4, "box": [0, 5, 12.4]}), cafe=True), motas("#ffd0a8", (0, 28, -8), (10, 14, 30))], sfx=[snd("click", 2, 0), snd("bell", 6, -7)], shadow=SH(0, -6, 60), **viernes(FURIA_L))
c = W("Hi, I said")
S("47_hi", c, [sentado("pip", E40, face="awkward", talk=[c, c], clips=[("wave", at_frame(0))])], cerca(E40, (1.6, 0.8, 8.6), (1.4, 0.7, 7.8), (0.1, 0.4, 0), 44, n=1), vfx=[E40, motas("#ffd0a8", (0, 30, -18), (22, 14, 14), 40)], sfx=[snd("pop_soft", 0, -2)], shadow=SH(0, -22, 34), **viernes())
c = W("And my chair went"); k = fr(W("went", 0, c), c)
E48 = silla((0, T, 27.6, {"lid": 0.4}), (k, T, 27.6, {"lid": 0.4}), (k + 7, T, 31), (k + 14, T, 30.3, {"lid": 0.1}))
S("48_up", c, [sentado("pip", E48, k + 18, "hollowShock", faces=[(W("went", 0, c), "scream")], clips=[("armsUp", at_frame(k))])], cam((5.6, 24, -7.4), (0.2, 28.6, -20.4), (5.2, 25, -7.8), (0.2, 31.2, -20.4), 54, shake=shake(k, k + 14, 1.1), ease="easeInOutSine"), vfx=[E48, golpe((0, 18.6, -20.4), k, 0.9, n=30, power=0.8), brillo("#ffe0a8", (0, 28, -18), (18, 16, 14), 80)], sfx=[snd("extra/creak", k, 5), snd("hit", k, 4), snd("whoosh_short", k, 2)], shadow=SH(0, -22, 34), punch=[k], **viernes())
c = W("Earl was surprised")
E49 = silla((0, T, 30.3, {"lid": 0.5, "wow": 0}), (3, T, 30.3, {"wow": 0}), (8, T, 30.3, {"wow": 1}))
S("49_earl", c, [], cam((-2.0, 36.8, -12.6), (0, 35.9, -21.6), (-1.6, 36.6, -13.8), (0, 35.9, -21.6), 38), vfx=[E49, brillo("#ffe0a8", (0, 34, -20), (14, 10, 10), 40)], sfx=[snd("pop_b", 4, 1), snd("extra/creak", 3, 0)], shadow=SH(0, -22, 34), punch=[4], **viernes())
# ================================================================== it is the one that is scared
c = W("I leaned in")
E50 = silla((0, T, 30.3, {"pitch": 0, "wow": 0.8}), (22, T, 30.3, {"pitch": 15, "wow": 0.8}))
S("50_leaned", c, [sentado("pip", E50, 60, "worried", clips=[("reachForward", at_frame(5))])], cam((30, 32, -7), (0, 29.6, -9.5), (26, 32, -7), (0, 29.6, -8.5), 52), vfx=[E50, bestia((0, (0, 0, 10), {"yaw": 180, "jaw": 0.12, "brow": 0, "box": [0, 5, 12.4]}), (24, (0, 0, 10.8), {"yaw": 180, "jaw": 0.05, "brow": -0.8, "box": [0, 6, 12]}), cafe=True), motas("#ffd0a8", (0, 28, -8), (10, 14, 30))], sfx=[snd("extra/creak", 2, 2)], shadow=SH(0, -6, 60), **viernes(FURIA_L))
c = W("Up ten feet")
E51 = silla((0, T, 30.3, {"pitch": 15, "wow": 1}), (8, T, 37.2, {"pitch": 15}), (14, T, 36.3, {"pitch": 15, "wow": 1}))
S("51_ten", c, [sentado("pip", E51, 18, "whoop", clips=[("armsUp", at_frame(1))])], cam((3.4, 26, 1.0), (0, 30, -13), (3.0, 29.0, 2.0), (0, 36.4, -11.4), 54, shake=shake(1, 14, 0.8), ease="easeInOutSine"), vfx=[E51, brillo("#ffe0a8", (0, 32, -12), (18, 18, 14), 80)], sfx=[snd("extra/creak", 0, 4), snd("whoosh_short", 1, 1), snd("bell_pop", 8, -3)], shadow=SH(0, -18, 40), **viernes())
hud("Up ten feet", "Me", "+10 FT", HUD_MAGIC)
c = W("It took one step"); k = 11
S("52_step", c, [], cam((15, 4.6, -14), (1.0, 17, 8), (14.4, 4.4, -13.2), (1.0, 17, 12), 70, shake=shake(k, k + 20, 1.6, 0.9)), vfx=[bestia((0, (0, 0, 9), {"yaw": 180, "lf": 3.4, "brow": -1, "shake": 1, "box": [6, 5, 9], "lid": 0, "jaw": 0.12}), (k, (0, 0, 16), {"yaw": 180, "lf": 0, "brow": -1, "shake": 1}), (60, (0, 0, 16), {"yaw": 180, "lf": 0, "brow": -1, "shake": 1}), cafe=True), {"type": "bentLamp", "keys": kk([(0, (11.2, 0, 4.6), {"yaw": 180, "bend": 0}), (k - 1, (11.2, 0, 4.6), {"yaw": 180, "bend": 0}), (k + 3, (11.2, 0, 4.6), {"yaw": 180, "bend": 1})])}, {"type": "steamBurst", "pos": [7, 0.4, 5], "at": k, "dur": 34, "size": 3, "rise": 2, "n": 18, "color": "#e8d0b8", "shade": "#a88a80"}], sfx=[snd("whoosh_air", 2, 0), snd("hit", k, 6), snd("extra/creak", k + 1, 2)], shadow=SH(6, 6, 44), **viernes(FURIA_B, lamp=False))
BZ = (0, 0, 16)
c = W("It held the cafeteria"); k = fr(W("in front of"), c)
S("53_held", c, [], cam((6.4, 31, -26), (0, 26.4, 6), (5.4, 31, -24), (0, 27.6, 6), 58), vfx=[bestia((0, BZ, {"yaw": 180, "box": [0, 7, 11], "brow": -1, "shake": 1, "lid": 0, "jaw": 0.12}), (max(1, k - 4), BZ, {"box": [0, 7, 11]}), (k + 12, BZ, {"box": [0, 17.2, 11], "yaw": 180, "brow": -1, "shake": 1.6, "lid": 0, "jaw": 0.12}), cafe=True), motas("#ffd0a8", (0, 28, 0), (24, 18, 16), 50)], sfx=[snd("extra/creak", k, 1), snd("whoosh_air", k, -2)], shadow=SH(0, 0, 60), **viernes(FURIA_B, lamp=False))
c = W("and all the forks")
S("54_forks", c, [], cam((1.6, 24.8, 3.2), (-0.2, 24.6, -4), (1.2, 24.6, 1.8), (-0.2, 24.6, -4), 52, shake=shake(0, 40, 0.25, 0.99)), vfx=[caja((0, (0, 20, 0), {"shake": 1})), {"type": "forkRack", "n": 9, "w": 5.2, "keys": kk([(0, (-0.3, 25.8, -3.7), {"shake": 1, "rattle": 1.3})])}], sfx=[snd("extra/creak", 0, 3), snd("click", 4, -3), snd("click", 9, -3), snd("click", 13, -3), snd("click", 18, -3)], shadow=SH(0, 0, 26), **viernes(lamp=False))
c = W("It wasn't stealing")
S("55_stealing", c, [A("dot", 2.6, -3.2, 184, "hollowShock", clips=[("shrugOut", at_frame(8))], lift=[{"f": 0, "y": 25.8}])], cam((-9, 30, -19), (0, 29.6, -1), (-7.6, 30, -17.4), (0, 29.8, -1), 54), vfx=[bestia((0, BZ, {"yaw": 180, "box": [0, 17.2, 11], "brow": -1, "shake": 1.2, "lid": 0}), cafe=True), motas("#ffd0a8", (0, 28, -4), (24, 18, 16), 50)], sfx=[snd("extra/creak", 0, -4), snd("extra/creak", 3, -1)], shadow=SH(0, 0, 60), **viernes(FURIA_B, lamp=False))
c = W("It was hiding"); k = fr(W("hiding"), c)
S("56_hiding", c, [], cam((4.6, 32.6, -24), (0, 28.4, 6), (3.6, 32.4, -21), (0, 28.8, 6), 54), vfx=[bestia((0, BZ, {"yaw": 180, "box": [0, 17.2, 11], "brow": -1, "shake": 1.4, "lid": 0}), (k, BZ, {"box": [0, 17.2, 11]}), (k + 6, BZ, {"yaw": 180, "box": [0, 11.6, 11.4], "brow": -1, "shake": 1.4, "lid": 0, "tears": 0.7}), cafe=True), motas("#ffd0a8", (0, 28, 0), (24, 18, 16), 50)], sfx=[snd("pop_soft", k + 4, -1), snd("extra/creak", k, -3)], shadow=SH(0, 0, 60), **viernes(FURIA_B, lamp=False))
E57 = silla((0, T, 36.3, {"pitch": 13, "lid": 0.2, "wow": 0.3}))
c = W("You're scared of me")
S("57_you", c, [sentado("pip", E57, face="hollowShock", talk=[c, c + 3], faces=[(W("me I said"), "worried")])], cerca(E57, (-1.6, 0.4, 8.4), (-1.3, 0.3, 7.2), (0.05, -0.1, 0), 40, n=1), vfx=[E57, brillo("#ffe0a8", (0, 34, -12), (16, 12, 12), 50)], sfx=[snd("bell", 2, -7)], shadow=SH(0, -18, 40), **viernes(lamp=False))
c = W("Everybody runs it")
S("58_runs", c, [], cam((-2.6, 28, -13), (0, 27.2, 6), (-2.0, 28, -10.4), (0, 27.4, 6), 50), vfx=[bestia((0, BZ, {"yaw": 180, "box": [0, 6.6, 12], "brow": -1, "shake": 0.4, "lid": 0.12, "tears": 1, "jaw": 0.05}), cafe=True, talkWords=[c, c + 1], voice=0.24), brillo("#ffe0a8", (0, 28, -2), (24, 18, 16), 50)], sfx=[snd("extra/drip", 3, -2), snd("extra/rumble", 0, -10)], shadow=SH(0, 0, 60), **patio("VALLEY_DUSK", ORO_B, hole=True, gymHole=True, noCafe=True, lamps=0.6, lamp=False))
oro = lambda b=False, **p: patio("VALLEY_DUSK", ORO_B if b else ORO, **{"hole": True, "gymHole": True, "noCafe": True, "lamps": 0.6, "lamp": False, **p})
c = W("For three hundred years")
S("59_years", c, [], cam((0, 2.0, -11), (0, -5.0, -27), (0, 0.8, -13), (0, -5.4, -27), 48), vfx=[ojos((0, (0, -5.6, -27), {"open": 0.6, "look": [-0.4, -0.2, 0]}), (20, (0, -5.6, -27), {"open": 0.6, "look": [0.4, -0.2, 0]}), (46, (0, -5.6, -27), {"open": 0.45, "look": [0, -0.7, 0]}), size=0.95), brillo("#8a9aff", (0, -3, -20), (7, 8, 14), 40)], sfx=[snd("extra/drip", 4, -2), snd("extra/drip", 22, -4)], shadow=SH(0, -20, 26), **sotano(0.25))
hud("three hundred years", "Alone down there", "300 YEARS", HUD_MAGIC)
c = W("You said, you're")
S("60_said", c, [], cam((0.4, -3.6, -19), (0, -6.2, -27), (0.3, -4.0, -20.4), (0, -5.9, -27), 46), vfx=[ojos((0, (0, -5.6, -27), {"open": 0.45, "look": [0, -0.5, 0]}), (5, (0, -5.6, -27), {"open": 0.6, "look": [0, 0.9, 0]}), (16, (0, -5.6, -27), {"open": 1.12, "look": [0, 0.1, 0]}), size=0.95), galleta((0, (0.3, -0.5, -23), {"spin": -420}), (16, (0, -7.8, -24.5), {"spin": 0}), (60, (0, -7.8, -24.5), {"spin": 6}), tilt=80), brillo("#ffd890", (0, -5, -24), (6, 7, 7), 60)], sfx=[snd("bell_pop", 14, -3), snd("bell", 16, -6)], shadow=SH(0, -20, 26), **sotano(0.5))
c = W("You want to know")
S("61_want", c, [sentado("pip", E57, face="smug", look=(0.04, 0))], cerca(E57, (2.6, 0.9, 8.6), (2.2, 0.8, 7.6), (0.05, 0.5, 0), 44, n=1), vfx=[E57, brillo("#ffe0a8", (0, 34, -12), (16, 12, 12), 60)], sfx=[snd("pop_soft", 1, -4)], shadow=SH(0, -18, 40), **oro())
c = W("One kid who isn't")
S("62_one", c, [sentado("pip", E57, face="bigHappy", clips=[("reachForward", at_frame(4))])], cam((19, 37, 13), (0, 31.4, -5), (17, 36.4, 11.6), (0, 31.6, -5), 54), vfx=[E57, bestia((0, BZ, {"yaw": 180, "box": [0, 6.6, 12], "brow": -1, "shake": 0.5, "lid": 0, "tears": 0.6}), cafe=True), brillo("#ffe0a8", (4, 32, -2), (20, 14, 22), 70)], sfx=[snd("bell", 1, -5)], shadow=SH(0, -4, 60), **oro())
c = W("Put my friend down")
E63 = silla((0, T, 36.3, {"pitch": 13, "lid": 0.5, "look": [0, -0.3, 0]}))
S("63_put", c, [sentado("pip", E63, face="neutralTalk", talk=[c, c + 4], clips=[("reachForward", at_frame(3))])], cerca(E63, (-3.2, -0.6, 9.2), (-2.8, -0.5, 8.4), (0, 0.7, 0), 48, n=1), vfx=[E63, brillo("#ffe0a8", (0, 34, -12), (16, 12, 12), 50)], sfx=[snd("extra/creak", 0, -5)], shadow=SH(0, -18, 40), **oro())
c = W("It put her down"); BY = [(0, 5.0), (15, 0.7), (60, 0.7)]
S("64_down", c, [A("dot", 1.8, -4.8, 184, "scream", faces=[(W("down Now say"), "bigHappy")], clips=[("shield", -4), ("wave", at_frame(16))], lift=[{"f": f, "y": y * 1.5 + 0.02} for f, y in BY])], cam((3.4, 5.4, -15.4), (1.4, 9.4, 0), (3.0, 5.0, -14.6), (1.6, 6.4, 0), 66, ease="easeInOutSine", shake=shake(15, 26, 0.9)), vfx=[bestia(*[(f, BZ, {"yaw": 180, "box": [0, y, 12], "brow": -0.8, "bow": 0, "look": [0, -0.8, 0], "shake": 0.3}) for f, y in BY], cafe=True), {"type": "steamBurst", "pos": [0, 0.3, -7], "at": 15, "dur": 30, "size": 2, "rise": 1.2, "n": 14, "color": "#f4e4c8", "shade": "#b8a080"}], sfx=[snd("extra/creak", 2, -2), snd("hit", 15, 1), snd("bell_pop", 18, -4)], shadow=SH(0, -4, 50), **oro(True))
c = W("Now say sorry")
S("65_now", c, [sentado("pip", E63, face="angryTalk", talk=[c, c + 6], clips=[("pointUp", at_frame(2))])], cerca(E63, (2.8, -1.4, 8.8), (2.5, -1.2, 8.0), (0, 0.7, 0), 48, n=1), vfx=[E63, brillo("#ffe0a8", (0, 34, -12), (16, 12, 12), 50)], sfx=[snd("click", 0, 0)], shadow=SH(0, -18, 40), **oro())
LAMP = {"type": "bentLamp", "keys": kk([(0, (11.2, 0, 4.6), {"yaw": 180, "bend": 1})])}
c = W("It looked at the")
S("66_looked", c, [], cam((16, 3.4, -13.4), (9.6, 14, 4), (15.6, 3.2, -12.8), (10.4, 12.4, 4), 72), vfx=[bestia((0, BZ, {"yaw": 180, "brow": -0.3, "look": [0, 0, 0], "bow": 4, "hl": [-10.5, 6, 6], "hr": [10.5, 6, 6]}), (14, BZ, {"yaw": 152, "brow": -1, "look": [-0.5, -1, 0], "bow": 20, "hl": [-10.5, 6, 6], "hr": [10.5, 6, 6]})), LAMP, brillo("#ffe0a8", (8, 8, 0), (20, 14, 16), 50)], sfx=[snd("extra/creak", 6, 0), snd("bell_pop", 16, -5)], shadow=SH(5, 4, 50), **oro(True))
c = W("Sorry it told")
S("67_sorry", c, [], cam((14.4, 11, -13.6), (7.6, 21.6, 1), (13.6, 11.6, -12.8), (7.8, 22, 1), 60), vfx=[bestia((0, BZ, {"yaw": 152, "brow": -1, "look": [-0.3, -0.9, 0], "bow": 20, "low": 0.2, "jaw": 0.05, "hl": [-6, 9, 9], "hr": [6, 9, 9]}), talkWords=[c, c], voice=0.22), {**LAMP}, brillo("#ffe0a8", (2, 18, -8), (20, 18, 14), 60)], sfx=[snd("extra/rumble", 0, -8), snd("bell", 6, -7)], shadow=SH(2, 0, 50), **oro(True))
# ================================================================== the door closes from the inside
MINI = lambda *keys, **kw: {"type": "basementBeast", "scale": 0.3, "keys": kk(keys), **kw}
c = W("Then it went back")
S("68_back", c, [A("pip", -2.6, -3.4, 200, "bigHappy", clips=[("wave", at_frame(3))]), A("dot", 2.8, -3.2, 160, "bigHappy", clips=[("wave", at_frame(7))])], cam((0.4, 6.4, 6.6), (0, 2.8, -9), (0.3, 6.0, 5.0), (0, 1.4, -11), 52), vfx=[MINI((0, (0, -1.2, -9.4), {"yaw": 180, "lf": 0}), (8, (0, -2.4, -11.4), {"yaw": 172, "lf": 2.4}), (16, (0, -3.9, -13.4), {"yaw": 188, "lf": 0, "rf": 2.4}), (24, (0, -5.3, -15.4), {"yaw": 172, "lf": 2.4, "rf": 0}), (32, (0, -6.7, -17.4), {"yaw": 188, "lf": 0, "rf": 2.4}), (44, (0, -8.6, -20.2), {"yaw": 180, "lf": 0, "rf": 0}))], sfx=[snd("hit", 8, -8), snd("hit", 16, -9), snd("hit", 24, -11)], shadow=SH(0, -6, 26), **sotano(1.2))
c = W("and it locked the"); k = fr(W("locked"), c)
S("69_locked", c, [], cam((-2.2, 4.4, 4.0), (0.2, 4.7, -7), (-1.8, 4.4, 3.0), (0.2, 4.7, -7), 50, shake=shake(k + 3, k + 14, 0.9)), vfx=[puerta((0, (0, 0, -7), {"yaw": 80}), (max(1, k - 5), (0, 0, -7), {"yaw": 70}), (k + 3, (0, 0, -7), {"yaw": 0}), back=True, shuts=[900] * 9)], sfx=[snd("extra/creak", 0, 0), snd("hit", k + 3, 4)], shadow=SH(0, -6, 22), **sotano(1.2))
c = W("All nine locks", 1)
S("70_nine", c, [], cam((-1.8, 1.0, -17.6), (0, 4.6, -7), (-1.2, 1.8, -16), (0, 4.8, -7), 50), vfx=[puerta(back=True, shuts=[1 + i * 3 for i in range(9)])], sfx=[snd("click", 1 + i * 3, 1) for i in range(9)], shadow=SH(0, -10, 22), **sotano(1.6))
hud("All nine locks", "Locks", "9 OF 9", HUD_OK, nth=1)
c = W("From the inside")
S("71_inside", c, [], cam((1.0, 0.8, -20.6), (0, 2.4, -11), (0.8, 1.0, -19.2), (0, 2.6, -11), 46), vfx=[puerta(back=True, shuts=[-20] * 9), MINI((0, (0, -2.0, -11.6), {"yaw": 180, "lid": 0.4, "brow": -0.4, "jaw": 0.08, "hl": [-4.4, 10, 8], "hr": [4.4, 10, 8]})), galleta((0, (0, 0.5, -14.8), {"scale": 0.72}), tilt=-78), brillo("#ffd890", (0, 2, -14), (6, 7, 6), 40)], sfx=[snd("clap_mitten", 6, -2), snd("bell", 1, -6)], shadow=SH(0, -10, 22), **sotano(1.6))
# ================================================================== the loop
c = W("Now there's no rule")
E72 = silla((0, R, 24, {"lid": 0.55}))
S("72_norule", c, [sentado("pip", E72, face="bigHappy", clips=[("wave", at_frame(3))]), A("knox", 3.4, -2.8, 200, "nervous"), A("kida", 6.0, -3.6, 190, "bigHappy", clips=[("wave", at_frame(6))])], cam((3.6, 24, 11), (1.4, 28.6, -12), (2.8, 22, 11), (-0.4, 27.4, -12), 60), vfx=[E72, motas("#fff4dc", (0, 26, -4), (24, 18, 16))], sfx=[snd("bell_pop", 2, -4), snd("extra/crowd_cheer", 4, -14)], shadow=SH(-2, -8, 44), **aula(rule=False))
c = W("And every day")
S("73_noon", c, [A("pip", 0, 8, 180, "bigHappy", clips=[("walk", -4), ("presentPlate", -9)], path=[{"f": 0, "pos": [0.4, 7.4]}, {"u": 1, "pos": [0.2, 0.6]}])], cam((3.8, 3.4, -3.4), (0.4, 3.8, 7.0), (3.2, 3.6, -5.6), (0.2, 4.0, 1.0), 50), vfx=[{"type": "cookies", "follow": 0, "keys": kk([(0, (0, 3.5, 1.9), {"scale": 1.1})])}, motas("#fff4dc", (0, 6, 2), (12, 9, 14))], sfx=[snd("bell", 0, -4), snd("click", 6, -4), snd("click", 16, -4)], shadow=SH(0, 3, 26), **sotano_f(0.8))
c = W("I drop a cookie")
S("74_drop", c, [A("pip", 0, -5.6, 180, "bigHappy", clips=[("reachForward", -6)])], cam((0.6, -6.4, -19.5), (0, 1.6, -8), (0.5, -7.4, -21), (0, 0.4, -9), 54), vfx=[galleta((0, (0, 3.4, -7.8), {"spin": 0}), (8, (0.1, 0.4, -9.8), {"spin": 200}), (12, (0.1, 1.0, -11), {"spin": 300}), (20, (0.3, -2.6, -13.4), {"spin": 560}), (24, (0.3, -1.9, -14.6), {"spin": 680}), (34, (0.5, -5.8, -18), {"spin": 1000}))], sfx=[snd("pop_soft", 8, -2), snd("pop_soft", 20, -3), snd("clap_mitten", 36, 0)], shadow=SH(0, -8, 26), **sotano(1.8))
c = W("You're welcome, I say")
S("75_say", c, [A("pip", 0, -5.4, 180, "bigHappy", talk=[c, c + 1], clips=[("handUpQuick", at_frame(3))])], cam((-1.8, 3.2, -13.4), (0, 4.2, -5.4), (-1.5, 3.3, -12.6), (0, 4.2, -5.4), 42), vfx=[motas("#fff4dc", (0, 5, -6), (8, 8, 8), 30)], sfx=[snd("bell_pop", 1, -4)], shadow=SH(0, -4, 22), **sotano_f(0.8))
c = W("And my chair goes")
nf = max(30, fr(len(TOK) - 1, c) + 16)
E76 = silla((0, T, 11, {"lid": 0.5}), (nf - 22, T, 11.5, {"lid": 0.5}), (nf - 4, T, 21, {"lid": 0.4, "ease": "linear"}))
S("76_loop", c, [sentado("pip", E76, nf, "whoop", clips=[("armsUp", -9)])], cam((4.6, 26.6, -3.6), (0, 20.0, -20.6), (3.4, 24.6, -6.4), (0, 23.0, -20.6), 50, ease="easeInOutSine"), vfx=[E76, brillo("#fff0c0", (0, 26, -16), (24, 14, 14), 70)], sfx=[snd("extra/creak", max(0, nf - 24), 2), snd("riser", 0, -5), snd("whoosh_short", nf - 20, -2)], shadow=SH(0, -22, 34), **patio(hole=True))

finish("narration", names=["Knox", "Earl", "Dot"], keys=["through the roof", "scared of you", "forty", "Fifty feet", "three hundred", "ate it", "six feet", "nine new locks", "all nine locks broke", "six stories", "forty-six", "exactly the same height", "my chair went up", "ten feet", "hiding behind it", "three hundred years", "isn't scared", "From the inside", "no rule"], endHold=9)
