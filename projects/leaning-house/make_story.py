"""The town where a house leans toward whoever it misses, and the one that leans the wrong way (29/12, ~100 s): forty ropes, a goldfish, two legs and a rock that is on no map.
Run: python make_story.py, then scripts/build-video.ts."""
import os, sys, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *
init(__file__)
CAST = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cast.json"), encoding="utf-8"))
shake = lambda f0, f1, a=0.5, d=0.9: [{"f0": max(0, f0), "f1": max(0, f0) + max(2, f1 - f0), "ampDeg": [a * 0.6, a], "mode": "alt", "decay": d}]
SH = lambda x=0, z=0, e=36: {"focus": [x, 0, z], "extent": e}
kk = lambda keys: [{"f": k[0], "pos": list(k[1]), **(k[2] if len(k) > 2 else {})} for k in keys]
snd = lambda t, at=0, gain=0, **kw: {"type": t, "at": at, "gain": gain, **kw}
cl = lambda x: min(1, max(0, x))
# ---- the light: a moonlit street, bright seaside day, a grey memory, night inside, moon on the open sea, a gold sunrise, and evening at the end
MAR_ORO = {"sky": {"top": "#4a78c8", "horizon": "#ffc07a", "haze": "#ffdca0", "gradientHeight": 0.5, "hazeHeight": 0.07, "cloudLight": "#ffe4c0", "cloudDark": "#e09a90", "cloudCover": 0.36, "cloudScale": 1.1, "cloudSeed": 14}, "lights": {"hemi": {"sky": "#c8c8f0", "ground": "#a87a60", "intensity": 1.2}, "key": {"color": "#ffc27a", "intensity": 3.6, "from": [0.62, 0.36, 0.55], "shadow": True}, "fill": {"color": "#a8b4ff", "intensity": 0.7, "from": [-0.6, 0.4, 0.4]}}}
LUNA = {"lights": {"hemi": {"sky": "#8a9ae8", "ground": "#4a4868", "intensity": 1.05}, "key": {"color": "#cad6ff", "intensity": 2.7, "from": [-0.4, 0.7, 0.6], "shadow": True}, "fill": {"color": "#ffc890", "intensity": 1.0, "from": [0.6, 0.25, 0.6]}}}
MEMORIA = {"sky": {"top": "#7a94b0", "horizon": "#e8d8c0", "haze": "#f0e4d0", "gradientHeight": 0.5, "hazeHeight": 0.06, "cloudLight": "#f4ece0", "cloudDark": "#a8b0b8", "cloudCover": 0.3, "cloudScale": 1.1, "cloudSeed": 9}, "fog": {"color": "#d8d0c4", "density": 0.005}, "lights": {"hemi": {"sky": "#d0dcec", "ground": "#a89a88", "intensity": 1.35}, "key": {"color": "#ffecc8", "intensity": 2.6, "from": [-0.5, 0.6, 0.6], "shadow": True}}}
CASAS = [dict(x=-28, lean=-20, i=1, shop="BAKERY"), dict(x=-44, lean=6, i=2), dict(x=-15.5, lean=4, i=4), dict(x=17, lean=-5, i=5), dict(x=31, lean=21, i=3), dict(x=46.5, lean=-3, i=0)]
calle = lambda look="YARD_MORNING", ex=None, **p: dict(set="leanStreet", lookName=look, setParams={"slots": CASAS, **p}, **({"look_": ex} if ex else {}))
noche = lambda **p: calle("VALLEY_NIGHT", LUNA, lamps=1.2, **p)
cuarto = lambda lean=36, night=False, **p: dict(set="leanRoom", lookName="NIGHT_ROOM" if night else "INSIDE_WARM", setParams={"lean": lean, "night": night, **p})
roca = lambda look="VALLEY_DAWN", ex=MAR_ORO, **p: dict(set="leanRock", lookName=look, setParams=p, **({"look_": ex} if ex else {}))
rueda = lambda c, r, to=None: {**c, "roll": r, **({"rollTo": to} if to is not None else {})}

# ---- the house, and whoever stands on its balcony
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
def en_casa(keys, local, f):
    """world position of a point of the house at frame f, and how far the house leans there"""
    v = lambda n, d=0: valor(keys, n, f, d); P = v("pos", [0, 0, 0]); lg, st, lean = v("legs"), v("steps"), v("lean")
    H = max(0, lg) * 11 * v("tall", 1) * (1 - 0.42 * v("bend")) - (abs(math.sin(math.pi * st)) * 0.5 if lg > 0.5 else 0)
    piv = (1 if lean > 0 else -1 if lean < 0 else 0) * 5.5 * (1 - cl(lg * 2)); rz = -math.radians(lean) + (math.sin(math.pi * st) * 0.05 if lg > 0.5 else 0); rx = math.radians(v("pitch")) + (math.sin(math.pi * st) * 0.03 if lg > 0.5 else 0)
    x, y, z = local[0] - piv, local[1], local[2]; x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz); y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx); x += piv
    g = math.radians(v("yaw")); return (P[0] + x * math.cos(g) + z * math.sin(g), P[1] + H + y, P[2] - x * math.sin(g) + z * math.cos(g)), lean
def casa(*keys, **kw):
    ks = [{"f": k[0], "pos": list(k[1]), **(k[2] if len(k) > 2 else {})} for k in keys]
    return {"type": "leanHouse", "keys": ks, **kw}
def a_bordo(ch, h, local, n, giro=0, face="neutralTalk", **kw):
    """somebody standing on the house `h` (its effect) for n frames"""
    q = [(f, *en_casa(h["keys"], local, f)) for f in range(0, n + 3, 3)]
    a = A(ch, q[0][1][0], q[0][1][2], valor(h["keys"], "yaw", 0, 0) + giro, face, path=[{"f": f, "pos": [p[0], p[2]]} for f, p, _ in q], lift=[{"f": f, "y": p[1], "roll": -l * 0.6} for f, p, l in q], **kw)
    return a
def pieza(type_, h, local, n, key=None, giro=0, **kw):
    q = [(f, *en_casa(h["keys"], local, f)) for f in range(0, n + 3, 3)]
    return {"type": type_, "keys": [{"f": f, "pos": list(p), "yaw": valor(h["keys"], "yaw", f, 0) + giro, "ease": "linear", **(key or {})} for f, p, _ in q], **kw}
H0 = (0, 0, -6)
QUIETA = lambda lean=36, sh=0, **kw: casa((0, H0, {"lean": lean, "shake": sh}), **kw)
CUERDAS = lambda left=40, **kw: {"n": 40, "left": left, **kw}
capitan = lambda *keys, **kw: {"type": "fishBowl", "keys": kk(keys), **kw}
mar = lambda **kw: {"type": "bigSea", "size": [900, 900], **kw}
OSCURO = dict(deep="#0c1c40", light="#28508a", foam="#c8d8f4", shine="#b8ccff", gain=0.9)
ORO = dict(deep="#1c5a80", light="#4aa8b8", foam="#fff4e0", shine="#ffc070", glitter=[0.6, -0.5])
polvo_ = lambda at, pos=(0, 0.4, -4), size=5, n=26, c="#e8d8b8", dur=36, rise=3, op=0.6: {"type": "steamBurst", "pos": list(pos), "at": at, "dur": dur, "size": size, "rise": rise, "n": n, "color": c, "shade": "#a89878", "opacity": op}
splash = lambda pos, at, size=6, n=28, rise=5, dur=34: {"type": "steamBurst", "pos": list(pos), "at": at, "dur": dur, "size": size, "rise": rise, "n": n, "color": "#e8f6fc", "shade": "#8ab0c4", "opacity": 0.75}
luces = lambda c="#ffe0a8", centre=(0, 7, 6), box_=(34, 13, 26), n=60: chispas(c, centre=centre, box_=box_, count=n)
motas = lambda centre=(0, 6, 6), box_=(34, 12, 26), n=70: polvo("#fff4dc", centre=centre, box_=box_, count=n)
SHIRTS = ["#d8704a", "#5a9ad0", "#e8b04a", "#7ab86a", "#c87ab0", "#f0e8d8", "#6a6ab0"]
gente = lambda n, area, facing=0, mood="calm", seed=3, **kw: {"palette": "water", "count": n, "area": area, "facing": facing, "cheer": kw.pop("cheer", 0), "mood": mood, "seed": seed, "shirts": SHIRTS, **kw}
cartel = lambda x, z, txt, dir_: [cyl((x, 2.2, z), (0.2, 4.4), "#8a5a38"), box((x + dir_ * 1.1, 4.4, z + 0.2), (4.6, 1.3, 0.25), "#fbf0d8", text=txt, textColor="#3a4a6a")]
cinto = lambda x: [box((x, 2.62, -1.32), (2.2, 0.34, 0.12), "#d8342e"), box((x + 0.2, 2.62, -1.24), (0.5, 0.5, 0.12), "#e8c050")]
SEGUROS = lambda *xs: props(*[i for x in xs for i in cinto(x)])

# ================================================================== the hook: a house on forty ropes
FINAL0 = ([0, 4.6, 30.5], [0.6, 7.2, 0])
c = W("My house is trying")
TIRA = [(0, -0.7, 16.2, 0), (4, -0.2, 14.9, 1.0), (11, -0.8, 15.5, 0), (20, -0.8, 15.6, 0), (26, -0.1, 14.0, 1.2), (34, -0.7, 14.6, 0)]   # Pip on the end of a rope: f, x, z, y
TIRON = casa((-5, (-2.4, 0, -6), {"lean": 24, "shake": 1}), (3, (2.2, 2.4, -6), {"lean": 43, "shake": 1.2}), (9, (1.2, 0, -6), {"lean": 38, "shake": 2.2}), (17, (-2.4, 0, -6), {"lean": 25, "shake": 1}), (24, (2.6, 2.8, -6), {"lean": 45, "shake": 1.2}), (30, (1.6, 0, -6), {"lean": 38, "shake": 2.2}), (46, (0, 0, -6), {"lean": 32, "shake": 1}), ropes=CUERDAS(40, hold={"h": [0.6, 5.2, 5.4], "keys": [{"f": f, "pos": [x + 1.15, y + 3.1, z + 1.45]} for f, x, z, y in TIRA]}))
S("00_leave", c, [A("pip", -0.7, 16.2, 14, "scream", clips=[("carry", -9)], path=[{"f": f, "pos": [x, z]} for f, x, z, y in TIRA], lift=[{"f": f, "y": y, "pitch": -8 if y else 12} for f, x, z, y in TIRA])],
  {**cam((0.2, 1.9, 25.4), (2.4, 6.4, 0), (0.6, 1.9, 24.4), (2.8, 6.6, 0), 56, shake=[*shake(8, 17, 1.4, 0.85), *shake(29, 42, 1.6, 0.85)]), "roll": -7, "rollTo": 5},
  vfx=[TIRON, polvo_(6, (5, 0.3, 0), 5, 26), polvo_(28, (5, 0.3, 0), 6, 28), motas()], sfx=[snd("whoosh_quick", 0, 1), snd("extra/creak", 0, 3), snd("hit", 8, 3), snd("extra/creak", 18, 2), snd("hit", 29, 4)], shadow=SH(0, 4, 44), **calle(noBack=True))
c = W("It's tied down")
S("01_tied", c, [], cam((-12, 4.4, 29), (-3.2, 6.8, -4), (-11, 3.8, 26), (-2.8, 7.0, -4), 56, shake=shake(2, 50, 0.5, 0.98)), vfx=[casa((0, (0, 0, -6), {"lean": 32, "shake": 1.6}), (10, (2.2, 0.9, -6), {"lean": 40, "shake": 1.6}), (20, (0.4, 0, -6), {"lean": 33, "shake": 1.6}), (32, (2.6, 1.1, -6), {"lean": 41, "shake": 1.6}), (44, (0.4, 0, -6), {"lean": 35, "shake": 1.4}), ropes=CUERDAS(40)), polvo_(18, (3, 0.3, 0), 4, 18), motas((-10, 6, 6))], sfx=[snd("extra/creak", 0, 3), snd("extra/creak", 14, 2), snd("hit", 19, 0), snd("extra/rumble", 0, -2)], shadow=SH(-8, 0, 50), **calle(noBack=True))
c = W("Last night"); k = fr(W("broke"), c)
S("01b_broke", c, [], cam((-19, 2.2, 13), (-6, 7.5, -4), (-17.6, 2.6, 11.4), (-5, 8, -4), 52, shake=shake(k, k + 40, 0.7, 0.95)), vfx=[QUIETA(36, 1.4, ropes=CUERDAS(40, snap=[{"f": 3, "n": 3, "every": 5}, {"f": k, "n": 6, "every": 3}]), lamps=1), polvo_(k, (-14, 0.3, -2), 3, 14)], sfx=[snd("whoosh_quick", 3, 0), snd("whoosh_quick", 8, 0), snd("hit", k, 0), snd("whoosh_quick", k + 4, 1), snd("extra/creak", k, 2)], shadow=SH(-8, 0, 44), **noche(noBack=True))
hud("broke nine", "Ropes", "40 > 31", HUD_DANGER)
# ================================================================== how the town works
c = W("In my town")
S("02_town", c, [A("otis", -4, 11, 30), A("pell", 9, 13, -40, "bigHappy")], cam((6, 27, 46), (2, 4, -2), (-6, 12, 38), (0, 7, -4), 52, ease="easeInOutSine"), vfx=[QUIETA(30), mar(y=-2.4, deep="#2a86a8", light="#6ad0dc"), motas(n=60)], crowds=[gente(8, [-40, 9, -14, 15], 90, "calm", 4, walk=0.6), gente(8, [14, 9, 40, 15], -90, "calm", 7, walk=0.6)], sfx=[snd("whoosh_air", 0, -4), snd("bell_pop", 20, -7)], shadow=SH(0, 0, 80), **calle(noBack=True))
c = W("You can't hide it")
S("03_hide", c, [A("otis", 24.4, -0.6, -90, "grittedAngry", clips=[("castForward", -9)], lift=[{"f": 0, "y": 0, "pitch": 24}])], cam((17.4, 3.0, 13), (26.5, 5.6, -3), (18.4, 3.0, 11.6), (26.4, 5.4, -3), 52, shake=shake(4, 26, 0.3, 0.98)), vfx=[motas((24, 6, 4))], sfx=[snd("extra/creak", 2, 0)], shadow=SH(26, 0, 36), **calle(noBack=True, slots=[*CASAS[:4], dict(x=31, lean=-16, i=3), CASAS[5]]))
c = W("The whole street")
S("04_street", c, [A("pell", -5.4, 7.4, 128, "hollowShock", clips=[("pointSide", at_frame(3))]), A("baker", -3.0, 9.4, 176, "hollowShock"), A("otis", 5.6, 8.4, 208, "worried")], cam((-1.4, 5.6, 27), (1.0, 7.0, -4), (-0.8, 5.0, 24.6), (1.2, 7.4, -4), 54), vfx=[QUIETA(34, 0.3), motas()], sfx=[snd("extra/creak", 0, -2), snd("pop_soft", 4, -5)], shadow=SH(0, 2, 40), **calle(noBack=True))
c = W("The baker's house")
S("05_baker", c, [A("baker", -29.4, 7.6, 24, "dotSmile", clips=[("holdUp", at_frame(2))])], cam((-20, 6.2, 27), (-36, 6.4, -4), (-24, 5.6, 24.5), (-38, 6.4, -4), 54), vfx=[motas((-32, 6, 6))], sfx=[snd("extra/creak", 0, -4), snd("bell", 10, -8)], shadow=SH(-34, 0, 60), **calle(noBack=True))
c = W("His wife is back")
S("06_wife", c, [A("baker", -29, 6.4, 14, "inLove", clips=[("reachForward", at_frame(2))], prop="flowers")], cam((-25.4, 3.6, 15.4), (-29.4, 4.6, 5.4), (-26.2, 3.6, 14.4), (-29.4, 4.7, 5.4), 42), vfx=[motas((-29, 6, 8))], sfx=[snd("bell_pop", 2, -5)], shadow=SH(-29, 2, 30), **calle(noBack=True))
c = W("Mrs. Pell's")
S("07_pell", c, [A("pell", 26.4, 5.4, 20, "awkward", clips=[("shyBehind", at_frame(3))]), A("otis", 46.4, 4.8, -40, "bigHappy", clips=[("wave", at_frame(6))])], cam((33, 5.6, 30), (38, 7.0, -4), (36, 5.2, 27.5), (39, 7.0, -4), 54), vfx=[motas((38, 6, 6))], sfx=[snd("extra/creak", 0, -3), snd("pop_soft", 7, -4)], shadow=SH(38, 0, 60), **calle(noBack=True, noSchool=True))
c = W("She says it's the wind")
S("08_wind", c, [A("pell", 30, 8, -16, "blushing", clips=[("shrugOut", at_frame(6))], look=(0.05, 0))], cam((27.8, 4.4, 16.4), (30.2, 4.3, 8), (28.4, 4.4, 15.6), (30.2, 4.3, 8), 38), vfx=[motas((30, 6, 8))], sfx=[snd("whoosh_air", 0, -8)], shadow=SH(30, 4, 26), **calle(noBack=True, noSchool=True))
c = W("Ours leans so far")
S("09_ours", c, [A("pip", -3.4, -1.9, 0, "awkward", clips=[("sit", -9)]), A("mom", 3.4, -1.9, 0, "dotSmile", clips=[("sit", -9)])], rueda(cam((-0.6, 5.6, 16.4), (0, 4.6, 0), (-0.2, 5.4, 14.6), (0, 4.6, 0), 52), 0, 36), vfx=[SEGUROS(-3.4, 3.4), capitan((0, (1.6, 4.4, 0.4), {"scale": 0.72, "level": 36, "tilt": 0, "lid": 0.5})), luces("#ffe0a8", (0, 6, 4), (20, 10, 16), 40)], sfx=[snd("extra/creak", 0, 2), snd("whoosh_short", 4, -6)], shadow=SH(0, 0, 30), **cuarto(36))
c = W("that we eat soup")
S("10_soup", c, [A("pip", -3.4, -1.9, 0, "smug", clips=[("sit", -9)]), A("mom", 0, -1.9, -20, "dotSmile", clips=[("sit", -9)])], rueda(cam((-4.2, 5.0, 7.6), (-2.6, 3.8, 0), (-3.8, 4.8, 6.6), (-2.7, 3.8, 0), 46), 36), vfx=[SEGUROS(-3.4, 0)], sfx=[snd("click", 6, 0), snd("extra/drip", 2, -4)], shadow=SH(0, 0, 24), **cuarto(36))
c = W("Thirty-six degrees")
S("11_captain", c, [], rueda(cam((0.5, 4.8, 6.0), (0.1, 4.25, 0.6), (0.4, 4.7, 5.2), (0.1, 4.28, 0.6), 42), 36), vfx=[capitan((0, (0, 4.42, 0.8), {"scale": 1.0, "level": 36, "tilt": 0, "lid": 0.5}), talkWords=[c, c + 1])], sfx=[snd("pop_b", 0, -4)], shadow=SH(0, 0, 18), **cuarto(36, bowls=[-3.4, 3.4], seats=[-3.4, 3.4]))
hud("Thirty-six degrees", "Lean", "36°", HUD_INFO)
c = W("Captain is my")
S("12_goldfish", c, [A("pip", 0, 11, 0, "bigHappy", clips=[("carry", -9)])], cam((-1.6, 4.4, 20.4), (0, 3.8, 11), (-1.2, 4.2, 18.6), (0, 3.8, 11), 42), vfx=[QUIETA(36), capitan((0, (0.1, 3.05, 12.8), {"scale": 0.8, "lid": 0.55, "smile": -0.5})), motas()], sfx=[snd("bell_pop", 2, -4)], shadow=SH(0, 8, 36), **calle(noBack=True))
c = W("Her water is")
S("13_flat", c, [A("mom", 4.6, -4.6, -10, "neutralTalk", clips=[("handUpQuick", -9)], lift=[{"f": 0, "y": 0, "roll": 30}])], rueda(cam((0.6, 4.0, 11.4), (0.2, 4.6, 0), (0.4, 4.2, 9.4), (0.2, 4.6, 0), 48), 36), vfx=[capitan((0, (0, 4.42, 0.8), {"scale": 1.1, "level": 36, "tilt": 0, "lid": 0.4, "smile": 1})), luces("#ffe0a8", (0, 6, 4), (20, 10, 16), 40)], sfx=[snd("extra/creak", 0, -2)], shadow=SH(0, 0, 26), **cuarto(36, bowls=[-3.4, 3.4], seats=[-3.4, 3.4]))
# ================================================================== dad
c = W("My dad went out")
S("14_dad", c, [A("dad", 200.9, 0.4, 26, "bigHappy", clips=[("wave", at_frame(2))], lift=[{"f": 0, "y": 2.4, "roll": -2}, {"f": 30, "y": 2.7, "roll": 3}, {"f": 60, "y": 2.4, "roll": -2}])], cam((204.6, 4.6, 13), (200.4, 4.6, 0), (203.8, 4.8, 14.4), (200, 4.6, 0), 46), vfx=[mar(y=0.4, amp=0.5, pos=[200, 0], rings=[[200, 0, 4.6]], deep="#4a7a90", light="#9ac8d0", foam="#fff8ec"), {"type": "redBoat", "keys": kk([(0, (200, 0.1, 0), {"roll": -2}), (30, (200, 0.4, 0), {"roll": 3}), (60, (200, 0.1, 0), {"roll": -2})])}, motas((200, 6, 4))], sfx=[snd("extra/splash", 0, -10), snd("bell", 6, -9)], shadow=SH(200, 0, 26), set="leanStreet", lookName="VALLEY_DAWN", look_=MEMORIA, setParams={"slots": [], "noBack": True})
AB = dict(set="leanStreet", lookName="VALLEY_DAWN", look_=MEMORIA, setParams={"slots": [], "noBack": True, "noStation": True})
c = W("and he didn't")
S("15_gone", c, [], cam((206, 5, 24), (194, 2.6, -40), (205, 5, 22), (190, 2.6, -46), 44), vfx=[mar(y=0, amp=0.6, pos=[200, -40], deep="#4a7a90", light="#9ac8d0", foam="#fff8ec"), {"type": "redBoat", "keys": kk([(0, (196, -0.4, -34), {"yaw": 160, "roll": 2, "scale": 1}), (40, (184, -0.6, -84), {"yaw": 160, "roll": -2, "scale": 0.7})])}, {"type": "skyPuffs", "items": [{"keys": kk([(0, (180 + i * 9, 1.5, -78 - (i % 2) * 6), {"size": 9}), (40, (181 + i * 9, 2.4, -70 - (i % 2) * 6), {"size": 13})]), "seed": i} for i in range(5)], "color": "#f0e8dc", "shade": "#c8c4bc", "gain": 0.5}], sfx=[snd("whoosh_air", 0, -7), snd("extra/creak", 8, -10)], shadow=SH(196, -30, 40), **AB)
c = W("He sailed north")
S("16_north", c, [A("pip", -0.6, 13, 200, "worried", clips=[("wave", at_frame(2))]), A("mom", 2.6, 13.4, 200, "worried")], cam((3.8, 6.6, 27.5), (-1.4, 4.8, 8), (3.0, 6.4, 26), (-1.6, 4.9, 8), 48), vfx=[props(*cartel(-6.4, 9.4, "< NORTH", -1), *cartel(5.4, 9, "SOUTH >", 1)), QUIETA(12), motas()], sfx=[snd("whoosh_short", 2, -5)], shadow=SH(0, 8, 36), **calle(noBack=True))
hud("He sailed north", "Dad's boat", "North", HUD_INFO)
c = W("They looked for him"); k = fr(W("sixty"), c)
BUSCA = lambda x, z, g=0: {"type": "redBoat", "keys": kk([(0, (x, -0.4, z), {"yaw": g, "roll": 2, "scale": 0.9}), (40, (x - 5, -0.2, z - 1), {"yaw": g + 8, "roll": -2, "scale": 0.9}), (80, (x - 10, -0.4, z - 2), {"yaw": g + 14, "roll": 2, "scale": 0.9})])}
S("17_sixty", c, [], cam((214, 12, 34), (196, 1, -10), (208, 9, 28), (194, 1, -12), 50), vfx=[mar(y=0, amp=0.9, pos=[200, 0], **OSCURO), BUSCA(202, 4, 170), BUSCA(190, -14, 200), BUSCA(214, -22, 150), luces("#ffe0a8", (200, 4, -4), (40, 8, 36), 40)], sfx=[snd("bell", 0, -6), snd("bell", 20, -8), snd("extra/splash", 6, -10)], shadow=SH(200, -6, 60), set="leanStreet", lookName="VALLEY_NIGHT", look_=LUNA, setParams={"slots": [], "noBack": True, "noStation": True, "noSchool": True})
hud("sixty days", "Days searching", "60", HUD_INFO)
c = W("and then they stopped")
S("18_stopped", c, [A("pip", 0, 11.5, 0, "crying", clips=[("sadSlump", at_frame(4))])], cam((0.4, 5.0, 25), (0, 4.6, 10), (0.2, 6.4, 28.5), (0, 5.4, 6), 46), vfx=[QUIETA(30, lamps=0.2), luces("#b8ccff", (0, 6, 8), (30, 10, 20), 40)], sfx=[snd("click", 2, 0), snd("extra/drip", 10, -5)], shadow=SH(0, 6, 36), **noche(noBack=True))
c = W("Mom says")
S("19_fine", c, [A("mom", 1.0, 1.2, -8, "awkward", clips=[("presentPlate", at_frame(0))], lift=[{"f": 0, "y": 0, "roll": 33}])], rueda(cam((-2.6, 4.8, 10.6), (-0.4, 4.2, 1), (-2.0, 4.7, 9.6), (-0.4, 4.2, 1), 42), 33), vfx=[luces("#ffe0a8", (0, 6, 4), (16, 9, 12), 30)], sfx=[snd("pop_soft", 1, -4)], shadow=SH(0, 0, 22), **cuarto(33, noTable=True))
c = W("The house says")
S("20_not", c, [A("pip", -5.0, 5.6, 40, "worried", look=(0.1, 0.12))], cam((-8, 1.8, 15.5), (0.6, 8.4, -4), (-7, 1.8, 14.6), (1.6, 8.2, -4), 58, shake=shake(3, 30, 0.6, 0.97)), vfx=[casa((0, H0, {"lean": 29}), (4, H0, {"lean": 29, "shake": 1}), (22, H0, {"lean": 36, "shake": 1}), (40, H0, {"lean": 36, "shake": 0})), motas()], sfx=[snd("extra/creak", 1, 4), snd("extra/rumble", 2, 0)], shadow=SH(0, 0, 40), **calle(noBack=True))
c = W("One weird thing")
S("21_weird", c, [A("pip", 0, 11, -10, "smug", look=(-0.06, 0.02))], cam((2.4, 4.2, 19.6), (0, 4.0, 11), (2.0, 4.2, 18.6), (0, 4.0, 11), 38), vfx=[QUIETA(36), motas()], sfx=[snd("bell_pop", 1, -4)], shadow=SH(0, 8, 30), **calle(noBack=True))
c = W("Our house leans south")
S("21b_south", c, [A("pip", -1.0, 11.5, 0, "awkward", clips=[("pointSide", at_frame(2))])], cam((0.2, 7.4, 38), (0.2, 7.0, 0), (0.2, 6.8, 34.5), (0.6, 7.0, 0), 50), vfx=[props(*cartel(-6.6, 9, "< NORTH", -1), *cartel(5.6, 9, "SOUTH >", 1)), QUIETA(36, 0.2), motas()], sfx=[snd("whoosh_short", 2, -4), snd("extra/creak", 6, 0)], shadow=SH(0, 2, 50), **calle(noBack=True))
hud("house leans south", "Dad went north", "Leans south", HUD_MAGIC)
# ================================================================== Mr. Plumb
c = W("It's broken")
S("22_plumb", c, [A("plumb", 0, 10, 8, "angryFrown", talk=[c, c + 1], clips=[("pointSide", at_frame(0))])], cam((-1.8, 3.8, 19.4), (0.2, 4.3, 10), (-1.4, 3.8, 18.4), (0.2, 4.4, 10), 44), vfx=[QUIETA(36), motas()], sfx=[snd("hit", 0, -8)], shadow=SH(0, 6, 34), **calle(noBack=True))
c = W("He painted"); k = fr(W("red X"), c)
S("23_x", c, [A("plumb", 3.4, 2.0, 200, "smug", clips=[("castForward", at_frame(max(1, k - 3)))])], cam((-0.4, 5.6, 13), (3.0, 5.6, -1), (0.2, 5.4, 11.6), (2.8, 5.4, -1), 46), vfx=[QUIETA(36, redX=max(0, k - 4))], sfx=[snd("whoosh_quick", k - 3, 0), snd("whoosh_quick", k + 4, 0), snd("hit", k + 5, -8)], shadow=SH(0, 0, 30), **calle(noBack=True))
RX = dict(redX=-40)
c = W("At forty degrees"); k = fr(W("comes down"), c)
S("24_forty", c, [A("plumb", -4.8, 11.5, 24, "angryTalk", clips=[("pointUp", at_frame(6))]), A("pip", -8.8, 9.4, 50, "worried")], cam((-7, 2.2, 22.5), (0.4, 7.6, -2), (-6, 2.2, 21), (1.2, 7.8, -2), 54, shake=shake(k, k + 16, 0.5)), vfx=[casa((0, H0, {"lean": 36, "shake": 0.4}), (k, H0, {"lean": 36, "shake": 0.6}), (k + 10, H0, {"lean": 38.5, "shake": 1.4}), (k + 40, H0, {"lean": 37, "shake": 0.4}), **RX), {"type": "bits", "pos": [7, 15, -2], "at": k, "count": 16, "colors": ["#c8553d", "#a8443a", "#fbf6ea"], "speed": 0.24, "size": 0.5, "up": 0.3}, motas()], sfx=[snd("extra/creak", 0, 0), snd("extra/creak", k, 4)], shadow=SH(0, 2, 44), **calle(noBack=True))
hud("At forty degrees", "Comes down at", "40°", HUD_DANGER)
c = W("So he brought")
S("25_ten", c, [A("plumb", 0, 13.4, 0, "smug", clips=[("walk", -4)], path=[{"f": 0, "pos": [0, 10.5]}, {"u": 1, "pos": [0, 15.5]}]), A("worker", -3.8, 11, 0, "neutralTalk", clips=[("walk", -4)], path=[{"f": 0, "pos": [-3.8, 8]}, {"u": 1, "pos": [-3.8, 13]}]), A("otis", 3.8, 11, 0, "neutralTalk", clips=[("walk", -4)], path=[{"f": 0, "pos": [3.8, 8]}, {"u": 1, "pos": [3.8, 13]}])], cam((2.4, 2.0, 24.5), (0, 4.4, 10), (1.8, 2.2, 26), (0, 4.6, 13), 50), vfx=[QUIETA(36, 0.3, **RX), {"type": "coils", "follow": 0, "keys": kk([(0, (1.25, 3.4, 10.5))])}, {"type": "coils", "follow": 1, "keys": kk([(0, (1.25, 3.4, 8))])}, {"type": "coils", "follow": 2, "keys": kk([(0, (-1.25, 3.4, 8))])}, motas()], crowds=[gente(8, [-9, 2, 9, 7], 0, "calm", 6, walk=1)], sfx=[snd("click", 3, -3), snd("click", 12, -3), snd("click", 21, -3), snd("click", 30, -3)], shadow=SH(0, 10, 36), **calle(noBack=True))
hud("ten men", "Mr. Plumb", "40 ropes", HUD_INFO)
c = W("and he pulled us")
TIRAN = [A("worker", -15, 6.6, -80, "grittedAngry", clips=[("heave", at_frame(0))], lift=[{"f": 0, "y": 0, "pitch": -24}]), A("plumb", -19.4, 9.6, -80, "grittedAngry", clips=[("heave", at_frame(2))], lift=[{"f": 0, "y": 0, "pitch": -24}])]
S("26_pulled", c, TIRAN, cam((-19.4, 3.4, 23.4), (-7, 6.6, -2), (-18.6, 3.6, 22), (-7, 7.0, -2), 54, shake=shake(2, 30, 0.35, 0.98)), vfx=[casa((0, H0, {"lean": 36, "shake": 0.8}), (6, H0, {"lean": 34, "shake": 1}), (30, H0, {"lean": 0, "shake": 0.2}), ropes=CUERDAS(40), **RX), motas((-10, 6, 6))], crowds=[gente(8, [-24, 1, -17, 5], -90, "panic", 6)], sfx=[snd("extra/creak", 0, 3), snd("extra/creak", 14, 3), snd("hit", 30, -3)], shadow=SH(-10, 2, 50), **calle(noBack=True))
c = W("It lasted eleven")
S("27_eleven", c, [A("pip", 9.4, 12, -40, "awkward")], cam((2.4, 3.2, 27), (-2.2, 7.4, -1), (1.8, 3.2, 25.5), (-1.2, 7.6, -1), 56, shake=shake(6, 30, 0.9, 0.95)), vfx=[casa((0, H0, {"lean": 0, "shake": 0.6}), (6, H0, {"lean": -2, "shake": 1}), (15, H0, {"lean": 41, "shake": 1}), (22, H0, {"lean": 34}), (30, H0, {"lean": 36}), ropes=CUERDAS(40), **RX)] + [{"type": "flyer", "def": CAST["worker" if i % 2 else "plumb"], "keys": [{"f": 0, "pos": [-7 - i * 2.4, 0, 8 + i], "rx": 0, "ry": 90, "rz": 0}, {"f": 7, "pos": [-7 - i * 2.4, 0, 8 + i], "rx": 0, "ry": 90, "rz": 0}, {"f": 34, "pos": [5 + i * 3, 8 + i * 2.4, 9 + i], "rx": 200 + i * 60, "ry": 90, "rz": 40, "hop": 5}], "clips": [{"clip": "armsUp", "at": 0}], "faces": [{"f": 0, "v": "scream"}]} for i in range(3)], sfx=[snd("whoosh_quick", 7, 3), snd("hit", 15, 2), snd("extra/crowd_panic", 8, -6)], shadow=SH(0, 2, 50), **calle(noBack=True))
hud("eleven minutes", "Straight for", "11 min", HUD_DANGER)
c = W("I'll be back")
S("28_back", c, [A("plumb", 0, 11, 6, "grittedAngry", talk=[c, c + 4], clips=[("shrugOut", at_frame(3))])], cam((2.6, 3.0, 19.8), (0, 4.2, 11), (2.0, 3.0, 18.6), (0, 4.3, 11), 40), vfx=[QUIETA(36, 0.3, ropes=CUERDAS(40), **RX), motas()], sfx=[snd("extra/creak", 2, -4)], shadow=SH(0, 6, 34), **calle(noBack=True))
c = W("With the big hammer")
S("29_hammer", c, [A("plumb", -1.6, 11, 14, "evilGrin", clips=[("heroStance", -9)])], cam((-2.6, 1.7, 18.6), (0, 3.4, 11), (-2.2, 1.8, 17.6), (0, 3.5, 11), 46, shake=shake(9, 18, 0.9)), vfx=[QUIETA(36, 0.3, ropes=CUERDAS(40), **RX), {"type": "sledge", "keys": kk([(0, (1.9, 7, 11.6), {"yaw": 20, "roll": 180}), (9, (1.9, 4.9, 11.6), {"yaw": 20, "roll": 180, "ease": "linear"})]) + [{"f": 60, "pos": [1.9, 4.9, 11.6], "yaw": 20, "roll": 180}]}, polvo_(9, (1.9, 0.2, 11.8), 2, 12, dur=22)], sfx=[snd("whoosh_short", 2, -2), snd("hit", 9, 4)], shadow=SH(0, 8, 30), **calle(noBack=True))
# ================================================================== the night it looks out of the window
c = W("Then on Friday")
S("30_friday", c, [A("pip", -5, -1.6, 0, "hollowShock", faces=[(W("everything"), "scream")], clips=[("startle", at_frame(4)), ("armsUp", at_frame(16))], path=[{"f": 0, "pos": [-6, -1.6]}, {"f": 14, "pos": [-6, -1.6]}, {"u": 1, "pos": [5, -1.2]}], lift=[{"f": 0, "y": 0, "roll": 34}, {"f": 14, "y": 0, "roll": 34}, {"f": 30, "y": 0, "roll": -14}])], rueda(cam((-2.0, 5.2, 14.8), (-1, 4.4, 0), (1.4, 5.0, 14), (2, 4.2, 0), 52, shake=shake(4, 50, 0.4, 0.98)), 30, 39), vfx=[{"type": "resbala", "keys": [{"f": 0, "x": -9}, {"f": 12, "x": -8}, {"f": 46, "x": 8}], "n": 26}, luces("#ffd8a0", (0, 6, 4), (22, 10, 14), 40)], sfx=[snd("extra/rumble", 0, 1), snd("extra/creak", 2, 3), snd("whoosh_air", 14, 0), snd("extra/glass", 30, -3)], shadow=SH(0, 0, 32), **cuarto(38, True, noTable=True))
c = W("slid into the kitchen")
S("31_slid", c, [], rueda(cam((3.4, 5.0, 14.2), (6.4, 3.6, 0), (4.0, 4.8, 12.8), (7.0, 3.4, 0), 50, shake=shake(4, 24, 0.9)), 39), vfx=[{"type": "resbala", "keys": [{"f": 0, "x": 0}, {"f": 12, "x": 9.5}], "n": 26}, polvo_(8, (10, 1.5, 1), 5, 22)], sfx=[snd("hit", 6, 2), snd("extra/glass", 8, 0), snd("hit", 13, 0)], shadow=SH(6, 0, 28), **cuarto(39, True, noTable=True, mess=True))
c = W("Me too")
S("32_metoo", c, [A("pip", 7.4, 2.6, -20, "blank", clips=[("sit", -9)], lift=[{"f": 0, "y": 1.5, "roll": 39}])], rueda(cam((4.6, 5.2, 12.4), (7.2, 4.9, 2.6), (4.9, 5.1, 11.4), (7.2, 4.9, 2.6), 40), 39), vfx=[props(cyl((6.35, 6.6, 2.9), (0.95, 0.5), "#a8b0bc"))], sfx=[snd("pop_b", 1, 0)], shadow=SH(7, 0, 22), **cuarto(39, True, noTable=True, mess=True))
c = W("Thirty-nine")
S("33_nine", c, [], rueda(cam((5.4, 4.9, 9.4), (7.6, 4.2, 3), (5.6, 4.8, 8.6), (7.6, 4.2, 3), 34), 39), vfx=[capitan((0, (7.6, 4.2, 3.2), {"scale": 1.05, "level": 39, "tilt": 20, "lid": 0.1, "yaw": -14}), talkWords=[c, c])], sfx=[snd("clock_tick", 0, 0), snd("clock_tick", 8, 0)], shadow=SH(7, 0, 20), **cuarto(39, True, noTable=True, mess=True))
hud("Thirty-nine", "Limit 40°", "39°", HUD_DANGER)
c = W("I climbed up")
S("34_climbed", c, [A("pip", 10.4, 0.6, 90, "grittedAngry", clips=[("climbUp", -4)], lift=[{"f": 0, "y": 1.6, "roll": 0}, {"f": 34, "y": 4.0, "roll": 0}])], rueda(cam((3.4, 5.4, 9.6), (10.6, 5.6, 0.4), (4.4, 5.8, 8.4), (10.8, 6.4, 0.3), 48), 39), vfx=[luces("#b8ccff", (9, 7, 2), (10, 8, 8), 30)], sfx=[snd("extra/creak", 2, -2), snd("extra/creak", 14, -3)], shadow=SH(8, 0, 24), **cuarto(39, True, noTable=True, mess=True))
c = W("and I looked where")
VENT = casa((0, H0, {"lean": 39, "shake": 0.2}), lamps=1, ropes=CUERDAS(31), **RX)
(px, py, pz), _ = en_casa(VENT["keys"], (5.9, 9.0, 0), 0); (fx, fy, fz), _ = en_casa(VENT["keys"], (3.7, 7.3, 0), 0)   # out of the window up to the neck
S("35_looked", c, [A("pip", fx, fz, 90, "worried", faces=[(W("looking", 0, c), "blank")], clips=[("lookUpAwe", -9)], lift=[{"f": 0, "y": fy, "pitch": 80}])], cam((px + 11, py - 1.0, pz + 7), (px + 1.2, py + 0.6, pz), (px + 9.6, py - 1.2, pz + 5.0), (px + 1.4, py + 0.5, pz), 42), vfx=[VENT, luces("#b8ccff", (px + 2, 8, 2), (16, 10, 16), 40)], sfx=[snd("whoosh_air", 0, -6)], shadow=SH(6, -4, 34), **noche(noBack=True, slots=CASAS[:3]))
c = W("There was nothing"); k = fr(W("Just dark"), c)
MAR_NEGRO = dict(set="leanStreet", lookName="VALLEY_NIGHT", look_=LUNA, setParams={"slots": [], "noBack": True, "noStation": True, "noSchool": True})
S("36_dark", c, [], cam((150, 9.6, 6), (240, -2, 2), (156, 9.0, 6), (240, 0, 0), 48), vfx=[mar(y=-1, amp=1.0, pos=[230, 0], **OSCURO), luces("#b8ccff", (176, 6, 2), (30, 10, 30), 30)], sfx=[snd("extra/splash", 0, -12), snd("whoosh_air", 4, -8)], shadow=SH(170, 0, 40), **MAR_NEGRO)
c = W("Everybody had looked north")
S("37_everybody", c, [A("plumb", -3.6, 13, 252, "neutralTalk", clips=[("reachForward", at_frame(2))]), A("baker", 0.4, 12, 256, "worried"), A("pell", 3.8, 13.4, 250, "worried")], cam((8.6, 5.4, 23.5), (-3, 4.6, 10), (7.4, 5.2, 22.5), (-3.6, 4.6, 10), 48), vfx=[props(*cartel(-9.4, 9.4, "< NORTH", -1)), motas()], crowds=[gente(14, [-3, 7, 10, 10.6], -100, "calm", 5)], sfx=[snd("whoosh_short", 0, -5)], shadow=SH(0, 10, 36), **calle(noBack=True))
c = W("because the boat")
S("38_boat", c, [], cam((212, 15, 26), (196, 1, -4), (208, 13, 24), (190, 1, -6), 46), vfx=[mar(y=0, amp=0.6, pos=[200, 0], rings=[], deep="#4a7a90", light="#9ac8d0", foam="#fff8ec"), {"type": "redBoat", "keys": kk([(0, (199, -0.3, -2), {"yaw": 180, "roll": 2}), (40, (188, -0.3, -4), {"yaw": 184, "roll": -2})])}], sfx=[snd("extra/splash", 0, -10)], shadow=SH(196, 0, 40), **AB)
c = W("Nobody asked")
S("39_asked", c, [A("pip", -10.0, 1.0, -48, "puppyEyes", clips=[("reachForward", at_frame(2))], lift=[{"f": 0, "y": 0, "roll": 26}])], rueda(cam((-8.6, 4.6, 10.4), (-10.0, 4.0, 1), (-8.8, 4.6, 9.4), (-10.2, 4.1, 1), 44), 30), vfx=[luces("#ffd8a0", (-9, 6, 2), (10, 8, 8), 40)], sfx=[snd("extra/creak", 6, -4)], shadow=SH(-9, 0, 24), **cuarto(30, True, noTable=True))
c = W("It wasn't broken")
S("40_broken", c, [A("pip", -4.4, 11, 170, "blank", clips=[("lookUpAwe", at_frame(0))])], cam((-6.4, 1.6, 18.4), (0.6, 8.0, -3), (-5.8, 1.5, 17.6), (1.4, 8.6, -3), 58), vfx=[casa((0, H0, {"lean": 38, "shake": 0.2}), lamps=1, ropes=CUERDAS(31), **RX), luces("#ffe0a8")], sfx=[snd("bell", 2, -6)], shadow=SH(0, 0, 40), **noche(noBack=True))
c = W("It was pointing")
S("41_pointing", c, [], cam((-20, 17, 19), (8, 12, -5), (-6, 19, 13), (70, 0, -4), 52, ease="easeInOutSine"), vfx=[casa((0, H0, {"lean": 38, "shake": 0.2}), lamps=1, ropes=CUERDAS(31), **RX), mar(y=-2.2, pos=[120, 0], amp=0.7, **OSCURO), {"type": "stream", "points": [[12, 15, -5], [50, 9, -5], [150, 2, -5]], "color": "#ffd890", "start": 2, "dur": 40}], sfx=[snd("riser_burst", 0, -4), snd("bell", 6, -4)], shadow=SH(0, 0, 60), **noche(noBack=True, noSchool=True))
# ================================================================== scissors
c = W("So I took")
S("42_scissors", c, [A("pip", -1.0, 11, 10, "grittedAngry", clips=[("carry", -9)])], cam((-1.8, 2.6, 19.4), (0, 3.9, 11), (-1.4, 2.6, 17.8), (0, 4.0, 11), 44), vfx=[QUIETA(38, 0.3, lamps=1, ropes=CUERDAS(31), **RX), {"type": "shears", "keys": kk([(0, (0.6, 2.5, 12.9), {"roll": 62, "yaw": 0, "open": 0.2, "scale": 0.62}), (10, (0.6, 2.7, 12.9), {"roll": 62, "yaw": 0, "open": 1}), (16, (0.6, 2.7, 12.9), {"roll": 62, "yaw": 0, "open": 0.05}), (24, (0.6, 2.7, 12.9), {"roll": 62, "yaw": 0, "open": 0.9})])}, luces()], sfx=[snd("click", 10, 2), snd("whoosh_quick", 14, 0)], shadow=SH(0, 8, 30), **noche(noBack=True))
c = W("and I cut")
S("43_cut", c, [A("pip", -15.2, 6.4, 60, "roar", clips=[("carry", -9)])], cam((-20.4, 2.4, 12.6), (-13.4, 3.0, 4.4), (-19.6, 2.4, 11.6), (-13, 3.4, 4), 48, shake=shake(5, 24, 0.5, 0.96)), vfx=[QUIETA(38, 1, lamps=1, ropes=CUERDAS(31, cut=[4, 70]), **RX), {"type": "shears", "keys": kk([(0, (-13.8, 3.2, 7.0), {"roll": 8, "yaw": 20, "open": 1}), (5, (-13.6, 3.2, 6.8), {"roll": 8, "yaw": 20, "open": 0}), (12, (-13.8, 3.2, 7.0), {"roll": 8, "yaw": 20, "open": 1}), (17, (-13.6, 3.2, 6.8), {"roll": 8, "yaw": 20, "open": 0}), (24, (-13.8, 3.2, 7.0), {"roll": 8, "yaw": 20, "open": 1})])}], sfx=[snd("whoosh_quick", 5, 1), snd("whoosh_quick", 17, 1), snd("extra/creak", 6, 1)], shadow=SH(-10, 2, 40), **noche(noBack=True))
c = W("All thirty-one")
S("44_all", c, [A("pip", -7.6, 12.6, 160, "hollowShock", clips=[("cower", at_frame(10))])], cam((-4, 5.4, 31), (-1.4, 7.4, 0), (-3, 5.0, 29), (-0.6, 7.4, 0), 54, shake=shake(0, 40, 0.6, 0.985)), vfx=[QUIETA(38, 1.5, lamps=1, ropes=CUERDAS(26, cut=[0, 22]), **RX), polvo_(6, (-12, 0.3, 2), 4, 18)], sfx=[snd("whoosh_quick", 0, 1), snd("whoosh_quick", 6, 1), snd("whoosh_quick", 12, 1), snd("whoosh_quick", 18, 2), snd("extra/rumble", 0, 2)], shadow=SH(0, 2, 50), **noche(noBack=True))
hud("All thirty-one", "Ropes", "31 > 0", HUD_OK)
SUELTA = lambda *keys, **kw: casa(*keys, lamps=1, redX=-40, **kw)
c = W("And my house stood"); k = fr(W("stood up"), c)
S("45_stood", c, [A("pip", -4.4, 15.5, 178, "hollowShock", clips=[("lookUpAwe", at_frame(k))])], cam((-6.2, 1.5, 24.5), (0, 9.0, -4), (-7.0, 1.7, 27.5), (0.4, 14.6, -4), 62, shake=shake(k, k + 30, 1.0, 0.95), ease="easeInOutSine"), vfx=[SUELTA((0, H0, {"lean": 38, "shake": 1.5, "legs": 0}), (max(1, k - 2), H0, {"lean": 30, "shake": 1.6, "legs": 0}), (k + 26, H0, {"lean": 0, "shake": 0, "legs": 1.06}), (k + 34, H0, {"lean": 0, "legs": 1})), polvo_(k, (-4, 0.4, -2), 7, 34, dur=50, rise=5), polvo_(k + 4, (5, 0.4, -2), 7, 34, dur=50, rise=5), {"type": "bits", "pos": [0, 1, -2], "at": k, "count": 50, "colors": ["#6a5238", "#8aba60", "#9a948c"], "speed": 0.5, "size": 0.5, "up": 0.8}], sfx=[snd("hit", k, 6), snd("extra/rumble", k, 4), snd("extra/creak", k + 8, 3)], shadow=SH(0, 0, 60), **noche(noBack=True))
c = W("It had legs")
S("46_legs", c, [A("pip", -7.4, 9.5, 130, "hollowShock")], cam((-7.6, 2.0, 16.8), (0.4, 3.6, -4), (-6.6, 1.6, 15.6), (0.6, 5.0, -4), 56, shake=shake(12, 20, 0.9)), vfx=[SUELTA((0, H0, {"legs": 1, "steps": 0}), (4, H0, {"legs": 1, "steps": 0.02}), (13, (0, 0, -5), {"legs": 1, "steps": 0.5}), (40, (0, 0, -5), {"legs": 1, "steps": 0.5})), polvo_(12, (3, 0.3, -1), 4, 18)], sfx=[snd("hit", 12, 3), snd("extra/creak", 2, 0)], shadow=SH(0, 0, 44), **noche(noBack=True))
c = W("I don't know how long")
S("47_howlong", c, [A("pip", 0, 13.5, 0, "blank", clips=[("carry", -9)], faces=[(W("legs", 0, c), "deadpan")])], cam((1.6, 4.2, 23.4), (0, 4.0, 13), (1.2, 4.2, 21.8), (0, 4.0, 13), 42), vfx=[SUELTA((0, H0, {"legs": 1, "bend": 0}), (20, H0, {"legs": 1, "bend": 0.12}), (40, H0, {"legs": 1, "bend": 0})), capitan((0, (0.1, 3.05, 15.2), {"scale": 0.8, "lid": 0.2, "look": [0, 0.6, 0]})), luces()], sfx=[snd("clock_tick", 2, -4)], shadow=SH(0, 6, 44), **noche(noBack=True))
def anda(x0, x1, z, n, tall=1, yaw=90, y=0, st0=0.5, **kw):
    """the house walking along the street: one step every 9 studs"""
    return SUELTA((0, (x0, y, z), {"yaw": yaw, "legs": 1, "tall": tall, "steps": st0}), (n, (x1, y, z), {"yaw": yaw, "legs": 1, "tall": tall, "steps": st0 + abs(x1 - x0) / 9, "ease": "linear"}), **kw)
BANERA = (-2.7, 7.62, 7.2); BARRA = (2.7, 7.62, 7.9)
def mama(h, n, face="neutralTalk", giro=0, **kw):
    return a_bordo("bathmom", h, (BANERA[0], BANERA[1] + 0.55, BANERA[2]), n, giro, face, clips=kw.pop("clips", [("sitFloor", -9)]), **kw)
tina = lambda h, n, giro=0: pieza("bathTub", h, BANERA, n, giro=giro)
pez_b = lambda h, n, key=None, **kw: pieza("fishBowl", h, (0.4, 10.95, 9.3), n, {"scale": 0.72, "lid": 0.4, **(key or {})}, **kw)
c = W("It walked down"); N = 62; h = anda(-52, -30, 12, N)
S("48_walked", c, [a_bordo("pip", h, BARRA, N, 0, "scream", clips=[("armsUp", -9)]), mama(h, N, "hollowShock"), A("baker", -22.6, 8.6, 70, "scream", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [-26, 8.6]}, {"u": 1, "pos": [-10, 8.0]}]), A("otis", -19, 15.4, 80, "scream", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [-22, 15.4]}, {"u": 1, "pos": [-7, 16]}])], cam((-3.4, 2.2, 12.6), (-34, 11, 12), (0.6, 2.4, 12.4), (-26, 12, 12), 58, shake=shake(8, 14, 0.8) + shake(32, 38, 0.8)), vfx=[h, tina(h, N), polvo_(9, (-42, 0.4, 12), 6, 24), polvo_(33, (-34, 0.4, 12), 6, 24)], sfx=[snd("hit", 8, 4), snd("hit", 32, 5), snd("extra/crowd_panic", 0, -7), snd("extra/rumble", 0, 0)], shadow=SH(-24, 10, 70), **noche(noBack=True))
c = W("with my mom"); N = 45; h = anda(-20, -4, 12, N, yaw=0, st0=0)
S("49_bathtub", c, [mama(h, N, "scream", 0, faces=[(W("bathtub", 0, c), "blank")], clips=[("sitFloor", -9), ("armsUp", at_frame(0))]), a_bordo("pip", h, BARRA, N, -10, "scream", clips=[("startle", -9)])], {"fov": 46, "keys": [{"f": 0, "pos": [-19, 22.5, 35], "target": [-20, 21.0, 20]}, {"f": N, "pos": [-5, 22.2, 33], "target": [-4.6, 21.0, 20]}]}, vfx=[h, tina(h, N), {"type": "steamBurst", "pos": [-14, 20.4, 17], "at": 4, "dur": 40, "size": 1.3, "rise": 2, "n": 14, "color": "#ffffff", "shade": "#dce8f0", "opacity": 0.6}, luces("#ffe0a8", (-12, 22, 20), (24, 10, 12), 40)], sfx=[snd("extra/splash", 2, 0), snd("extra/quack", 8, -6), snd("hit", 16, -2)], shadow=SH(-12, 12, 60), **noche(noBack=True))
c = W("It stepped over"); N = 50; h = SUELTA((0, (-46, 0, -6), {"yaw": 90, "legs": 1, "tall": 2.1, "steps": 0.0}), (N, (-14, 0, -6), {"yaw": 90, "legs": 1, "tall": 2.1, "steps": 1.0, "ease": "linear"}))
S("50_over", c, [A("baker", -21, 8.4, 200, "scream", clips=[("cower", at_frame(4))])], cam((-14, 2.6, 26), (-28, 13, -6), (-13, 2.6, 25), (-27, 15, -6), 62, shake=shake(26, 40, 0.9)), vfx=[h, polvo_(26, (-18, 0.4, -4), 6, 24)], sfx=[snd("whoosh_air", 2, 1), snd("hit", 26, 4)], shadow=SH(-26, 0, 70), **noche(noBack=True, slots=[dict(x=-28, lean=-6, i=1, shop="BAKERY", scale=0.62), *CASAS[1:]]))
c = W("It stepped on"); k = fr(W("car"), c); N = 48
h = SUELTA((0, (7, 0, 9), {"yaw": 90, "legs": 1, "steps": 0.0}), (N, (16, 0, 9), {"yaw": 90, "legs": 1, "steps": 1.0, "ease": "linear"}))
S("51_car", c, [A("plumb", 24.6, 13.4, -100, "scream", clips=[("armsUp", at_frame(4))])], cam((27.6, 2.4, 22.6), (17.4, 4.4, 9), (26.8, 2.4, 21.6), (17.8, 3.8, 9), 54, shake=shake(max(4, k - 2), k + 14, 1.2)), vfx=[h, {"type": "flatCar", "color": "#d8b83a", "keys": kk([(0, (20.4, 0, 12), {"yaw": 84, "squash": 0}), (max(3, k - 4), (20.4, 0, 12), {"yaw": 84, "squash": 0}), (k, (20.4, 0, 12), {"yaw": 84, "squash": 1})])}, {"type": "houseFoot", "keys": kk([(0, (18.8, 9, 12), {"yaw": 90}), (max(3, k - 4), (20.2, 5.4, 12), {"yaw": 90, "ease": "linear"}), (k, (20.4, 0.9, 12), {"yaw": 90, "ease": "linear"})])}, {"type": "bits", "pos": [20.4, 1.4, 12], "at": k - 1, "count": 40, "colors": ["#d8b83a", "#cfe8f4", "#3a3f4a"], "speed": 0.5, "size": 0.4, "up": 0.7}], sfx=[snd("hit", k, 6), snd("extra/glass", k, 2)], shadow=SH(18, 10, 44), punch=[k], **noche(noBack=True))
c = W("Sorry"); N = 30; h = anda(20, 32, 12, N, yaw=90)
P0, _ = en_casa(h["keys"], BARRA, 0)
S("52_sorry", c, [a_bordo("pip", h, (3.9, 7.62, 7.9), N, -60, "awkward", talk=[c, c], clips=[("wave", at_frame(0))])], {"fov": 42, "keys": [{"f": 0, "pos": [P0[0] + 9.4, P0[1] + 4.6, P0[2] + 5.6], "target": [P0[0] + 0.2, P0[1] + 3.8, P0[2] - 0.6]}, {"f": N, "pos": [P0[0] + 21, P0[1] + 4.6, P0[2] + 5.2], "target": [P0[0] + 12.2, P0[1] + 3.8, P0[2] - 0.6]}]}, vfx=[h, luces("#ffe0a8", (32, 22, 12), (24, 10, 14), 40)], sfx=[snd("whoosh_short", 0, -4), snd("hit", 14, -4)], shadow=SH(26, 12, 60), **noche(noBack=True))
c = W("He's not"); N = 34; h = anda(20, 32, 12, N, yaw=0, st0=0)
S("53_hesnot", c, [a_bordo("pip", h, (3.4, 7.62, 7.6), N, 0, "nervous")], {"fov": 34, "keys": [{"f": 0, "pos": [20.4, 23.6, 28.6], "target": [21.2, 22.1, 21]}, {"f": N, "pos": [32.4, 23.6, 28.0], "target": [33.2, 22.1, 21]}]}, vfx=[h, pez_b(h, N, {"lid": 0.62, "smile": 1, "scale": 0.86, "look": [-0.6, 0, 0]}, talkWords=[c, c + 1])], sfx=[snd("bell_pop", 0, -3)], shadow=SH(26, 14, 40), **noche(noBack=True))
c = W("Then it walked straight"); N = 62; h = SUELTA((0, (118, 0, 8), {"yaw": 90, "legs": 1, "steps": 0.5}), (N, (142, -5.5, 8), {"yaw": 90, "legs": 1, "steps": 3.17, "ease": "linear"}))
S("54_sea", c, [a_bordo("pip", h, BARRA, N, 0, "scream", clips=[("armsUp", -9)]), mama(h, N, "scream")], cam((112, 7, 40), (128, 10, 6), (124, 6, 42), (144, 9, 4), 54, shake=shake(24, 30, 0.7) + shake(44, 50, 0.7)), vfx=[h, tina(h, N), mar(y=-0.6, pos=[150, 0], amp=0.7, rings=[[134, 8, 5]], **OSCURO), splash((132, 0, 9), 22, 8), splash((138, 0, 8), 42, 9)], sfx=[snd("extra/splash", 22, 3), snd("extra/splash", 42, 4), snd("hit", 4, 0), snd("extra/rumble", 0, 0)], shadow=SH(130, 6, 70), set="leanStreet", lookName="VALLEY_NIGHT", look_=LUNA, setParams={"slots": [], "noBack": True, "noStation": True, "lamps": 1, "noSchool": True})
# ================================================================== the sea
def vadea(n, x0=0, x1=6, y=-9.4, yaw=90, z=0, **kw):
    """wading: only the house above the water, rocking"""
    ks = []
    for f in range(0, n + 10, 10):
        u = f / n
        ks.append((f, (x0 + (x1 - x0) * u, y + 0.35 * math.sin(f * 0.11), z), {"yaw": yaw, "legs": 1, "steps": 0.5 + 0.6 * u * n / 40, "lean": 3 * math.sin(f * 0.09), "ease": "linear"}))
    return SUELTA(*ks, **kw)
ABIERTO = dict(set="empty", lookName="VALLEY_NIGHT", look_=LUNA)
c = W("It walked all night"); N = 50; h = vadea(N, -6, 6, yaw=60)
S("55_allnight", c, [a_bordo("pip", h, BARRA, N, 0, "worried")], cam((26, 7.5, 34), (0, 8.4, 2), (24, 7.0, 31), (2, 8.6, 2), 52), vfx=[h, tina(h, N), mar(y=0, amp=1.0, rings=[[0, 0, 7]], **OSCURO), luces("#ffe0a8", (4, 8, 8), (30, 10, 24), 50)], sfx=[snd("extra/splash", 0, -6), snd("extra/creak", 10, -6)], shadow=SH(0, 0, 50), **ABIERTO)
c = W("with the waves"); N = 54; h = vadea(N, 0, 4, y=-12.6, yaw=0)
S("56_waves", c, [mama(h, N, "deadpan"), a_bordo("pip", h, BARRA, N, 0, "worried", clips=[("cower", at_frame(20))])], cam((3.2, 9.0, 23.5), (0.4, 7.6, 5), (4.6, 8.4, 21.8), (2.4, 7.6, 5), 48), vfx=[h, tina(h, N), pez_b(h, N, {"lid": 0.3}), mar(y=0, amp=1.3, rings=[[2, 2, 8]], **OSCURO), splash((-2, 3, 9.5), 18, 4, 20, 4)], sfx=[snd("extra/splash", 6, -1), snd("extra/splash", 26, -3)], shadow=SH(2, 4, 40), **ABIERTO)
c = W("And at sunrise"); N = 60; h = SUELTA((0, (-26, -9.4, 2), {"yaw": 70, "legs": 1, "steps": 0.5}), (30, (-20, -9.4, 2), {"yaw": 70, "legs": 1, "steps": 1.0}), (N, (-20, -9.4, 2), {"yaw": 60, "legs": 1, "steps": 1.0}))
DIA_ORO = dict(set="empty", lookName="VALLEY_DAWN", look_=MAR_ORO)
S("57_sunrise", c, [a_bordo("pip", h, BARRA, N, 0, "blank", faces=[(W("it stopped", 0, c), "hollowShock")]), mama(h, N, "blank")], cam((2, 10.4, 30), (-20, 9.0, 0), (-1, 9.6, 27), (-19, 8.8, 0), 50), vfx=[h, tina(h, N), mar(y=0, amp=0.6, rings=[[-20, 2, 7]], **ORO), luces("#ffe0a0", (-14, 9, 10), (34, 12, 24), 70)], sfx=[snd("bell", 4, -4), snd("extra/creak", 30, -2)], shadow=SH(-18, 2, 50), **DIA_ORO)
choza = lambda lean=-50, sh=0.4, *extra, **kw: {"type": "boatHut", "keys": kk([(0, (0.6, 3, 0), {"lean": lean, "shake": sh}), *extra]), **kw}
MARR = lambda **kw: mar(y=0, amp=0.5, rings=[[0.4, 0.4, 13]], **{**ORO, **kw})
c = W("In front of us")
S("58_rock", c, [], cam((-30, 9.5, 24), (0, 4.4, 0), (-23, 8.4, 20), (0, 4.8, 0), 44), vfx=[choza(), MARR(), luces("#ffe0a0", (-6, 7, 8), (30, 10, 22), 60)], sfx=[snd("whoosh_air", 0, -5), snd("bell", 6, -6)], shadow=SH(0, 0, 44), **roca())
c = W("On the rock")
S("59_hut", c, [], cam((-11, 5.6, 19), (-0.4, 5.6, 0), (-9.6, 5.4, 16.6), (-0.6, 5.6, 0), 46), vfx=[choza(), MARR(), luces("#ffe0a0", (-2, 6, 6), (20, 9, 14), 40)], sfx=[snd("extra/creak", 2, 0)], shadow=SH(0, 0, 32), **roca())
c = W("made out of")
S("60_madeof", c, [], cam((3.4, 7.2, 13.4), (-1.6, 6.0, 2), (1.0, 6.8, 12.2), (-3.2, 5.6, 2), 40), vfx=[choza(), MARR()], sfx=[snd("extra/creak", 4, -2)], shadow=SH(0, 0, 26), **roca())
c = W("And that hut was"); k = fr(W("almost"), c)
S("61_leaning", c, [], cam((0.4, 4.4, 20), (-1.4, 5.0, 0), (0, 4.2, 17.6), (-2.2, 4.8, 0), 48, shake=shake(k, k + 20, 0.4)), vfx=[choza(-46, 0.6, (k, (0.6, 3, 0), {"lean": -48, "shake": 1.2}), (k + 16, (0.6, 3, 0), {"lean": -62, "shake": 0.6})), MARR(), polvo_(k + 12, (-5.5, 3.2, 1), 2.4, 12)], sfx=[snd("extra/creak", 2, 2), snd("extra/creak", k, 4)], shadow=SH(0, 0, 32), **roca())
CASA_R = lambda *keys, **kw: SUELTA(*(keys or [(0, (-23, -8.6, -1), {"yaw": 30, "legs": 1, "lean": 6})]), **kw)
c = W("It was leaning north"); N = 40; h = CASA_R()
S("62_north", c, [a_bordo("pip", h, BARRA, N, 20, "blank")], cam((-6, 10.5, 40), (-10.5, 7.6, 0), (-7, 9.6, 36), (-10.5, 7.6, 0), 52), vfx=[h, tina(h, N), choza(-60, 0.5), mar(y=0, amp=0.5, rings=[[0.4, 0.4, 13], [-23, -1, 7]], **ORO), luces("#ffe0a0", (-10, 8, 8), (40, 12, 20), 70)], sfx=[snd("bell", 0, -5)], shadow=SH(-10, 0, 60), **roca())
hud("leaning north", "The hut leans", "North", HUD_MAGIC)
c = W("At us"); N = 30; h = CASA_R((0, (-23, -8.6, -1), {"yaw": 0, "legs": 1}))
P1, _ = en_casa(h["keys"], BARRA, 0)
S("63_atus", c, [a_bordo("pip", h, BARRA, N, 0, "blank", faces=[(c + 1, "puppyEyes")])], cam((P1[0] + 1.6, P1[1] + 4.6, P1[2] + 9), (P1[0], P1[1] + 4.2, P1[2]), (P1[0] + 1.2, P1[1] + 4.5, P1[2] + 7.4), (P1[0], P1[1] + 4.2, P1[2]), 38), vfx=[h, pez_b(h, N, {"lid": 0}), luces("#ffe0a0", (P1[0], P1[1] + 4, P1[2] + 2), (12, 8, 8), 30)], sfx=[snd("clock_tick", 2, -2)], shadow=SH(-22, 4, 30), **DIA_ORO)
barba = lambda i, yaw=0, L=3, **kw: {"type": "longBeard", "length": L, "color": "#6a4030", "color2": "#8a5a40", "follow": i, "rot": True, "keys": kk([(0, (0, 0, 0))]), **kw}
c = W("A man with")
def sube(a, y): a["lift"] = [{"f": 0, "y": y}]; return a
S("64_man", c, [sube(A("dad", -2.4, 5.4, -14, "worried", clips=[("walk", -3)], path=[{"f": 0, "pos": [-1.6, 3.6]}, {"u": 1, "pos": [-3.0, 6.6]}]), 3)], cam((-6.4, 6.0, 17.6), (-2.6, 6.2, 5), (-6.0, 5.8, 15.8), (-2.8, 6.0, 5.6), 44), vfx=[{"type": "longBeard", "length": 3.4, "color": "#6a4030", "color2": "#8a5a40", "follow": 0, "keys": kk([(0, (-2.4, 3, 5.4), {"yaw": -14})])}, choza(-56, 0.3), MARR(), luces("#ffe0a0", (-3, 7, 8), (18, 9, 12), 50)], sfx=[snd("extra/creak", 0, -2), snd("click", 8, -5)], shadow=SH(-2, 3, 28), **roca())
c = W("He looked up at"); N = 36
S("65_up", c, [sube(A("dad", -5, 5, -58, "blank", faces=[(W("house", 0, c), "crying")], clips=[("lookUpAwe", at_frame(4))]), 3)], cam((-12.4, 9.0, 11.4), (-4.9, 7.3, 4.8), (-11.4, 9.2, 10.4), (-4.9, 7.6, 4.8), 44), vfx=[{"type": "longBeard", "length": 3.4, "color": "#6a4030", "color2": "#8a5a40", "keys": kk([(0, (-5, 3, 5), {"yaw": -58}), (26, (-5, 3.1, 5), {"yaw": -58, "pitch": -12})])}, choza(-56, 0.3), MARR(), luces("#ffe0a0", (-5, 7, 6), (14, 9, 10), 40)], sfx=[snd("bell", 6, -5)], shadow=SH(-4, 3, 26), **roca())
c = W("You're late for"); N = 60; h = CASA_R((0, (-23, -8.6, -1), {"yaw": 0, "legs": 1})); P2, _ = en_casa(h["keys"], BANERA, 0)
S("66_late", c, [mama(h, N, "deadpan", 0, faces=[(W("bathtub", 1), "crying")], talk=[c, c + 3])], cam((P2[0] + 3.0, P2[1] + 5.2, P2[2] + 11), (P2[0], P2[1] + 3.0, P2[2]), (P2[0] + 2.2, P2[1] + 4.6, P2[2] + 8.6), (P2[0], P2[1] + 3.1, P2[2]), 40), vfx=[h, tina(h, N), pez_b(h, N, {"lid": 0.5}), luces("#ffe0a0", (P2[0], P2[1] + 4, P2[2] + 2), (14, 9, 9), 40)], sfx=[snd("extra/quack", 26, -7), snd("bell_pop", 0, -5)], shadow=SH(-24, 4, 30), **DIA_ORO)
c = W("Then our house bent"); N = 44; h = CASA_R((0, (-17.5, -4.5, -1), {"yaw": 0, "legs": 1, "bend": 0, "lean": 0}), (10, (-17.5, -4.5, -1), {"yaw": 0, "legs": 1, "bend": 0.05, "lean": 0}), (36, (-16.5, -4.5, -1), {"yaw": 0, "legs": 1, "bend": 1, "lean": 4}))
S("67_bent", c, [a_bordo("pip", h, BARRA, N, 20, "whoop", clips=[("armsUp", at_frame(18))]), sube(A("dad", -6.4, 6.4, -70, "crying", clips=[("hugOpen", at_frame(20))]), 3)], cam((0, 5.4, 34), (-11, 9.0, 0), (-1.4, 4.8, 31), (-10.4, 7.0, 0), 52), vfx=[h, tina(h, N), choza(-56, 0.3), {"type": "longBeard", "length": 3.4, "color": "#6a4030", "color2": "#8a5a40", "keys": kk([(0, (-6.4, 3, 6.4), {"yaw": -70})])}, mar(y=0, amp=0.4, rings=[[0.4, 0.4, 13], [-17, 0, 6]], **ORO), luces("#ffe0a0", (-10, 8, 8), (34, 12, 18), 70)], sfx=[snd("extra/creak", 8, 2), snd("extra/splash", 30, -4)], shadow=SH(-10, 0, 54), **roca())
c = W("And the two houses"); N = 60; h = CASA_R((0, (-13.6, -3.6, -1), {"yaw": 0, "legs": 1, "bend": 1, "lean": 4}), (24, (-13.0, -3.6, -1), {"yaw": 0, "legs": 1, "bend": 1, "lean": 21}), (N, (-13.0, -3.6, -1), {"yaw": 0, "legs": 1, "bend": 1, "lean": 20}))
S("68_two", c, [sube(A("dad", -3.0, 8.6, 60, "crying", clips=[("hug", -9)]), 3), sube(A("pip", -0.9, 9.4, -120, "bigHappy", clips=[("hug", -9)]), 3)], cam((-3.6, 6.4, 27.5), (-4.6, 8.4, 0), (-3.8, 8.0, 34), (-5.2, 9.6, 0), 52, ease="easeInOutSine"), vfx=[h, choza(-50, 0.3, (24, (0.6, 3, 0), {"lean": -26, "shake": 0}), (60, (0.6, 3, 0), {"lean": -25, "shake": 0})), {"type": "longBeard", "length": 3.4, "color": "#6a4030", "color2": "#8a5a40", "keys": kk([(0, (-3.0, 3, 8.6), {"yaw": 60})])}, mar(y=0, amp=0.4, rings=[[0.4, 0.4, 13], [-13, 0, 6]], **ORO), luces("#ffe0a0", (-6, 9, 8), (34, 14, 18), 110)], sfx=[snd("extra/creak", 6, 0), snd("hit", 22, -4), snd("bell", 24, -3)], shadow=SH(-6, 2, 50), **roca())
# ================================================================== zero, and the loop
c = W("Zero degrees")
S("69_zero", c, [A("pip", -3.2, -1.9, 20, "bigHappy", clips=[("sit", -9)]), A("dad", 3.2, -1.9, -20, "laugh", clips=[("sit", -9)])], cam((0.4, 5.6, 9.4), (0, 4.4, 0), (0.2, 5.2, 7.8), (0, 4.4, 0.2), 44), vfx=[capitan((0, (0, 4.42, 0.8), {"scale": 1.0, "lid": 0.4, "smile": 1}), talkWords=[c, c + 1]), {"type": "longBeard", "length": 1.6, "color": "#6a4030", "color2": "#8a5a40", "keys": kk([(0, (3.2, -0.1, -1.9), {"yaw": -20})])}, luces("#ffe0a8", (0, 6, 4), (18, 9, 12), 14)], sfx=[snd("bell_pop", 0, -3), snd("bell", 6, -6)], shadow=SH(0, 0, 26), **cuarto(0, bowls=[-3.2, 3.2], seats=[-3.2, 3.2]))
hud("Zero degrees", "Lean", "0°", HUD_OK)
c = W("Now we only"); k = fr(W("eight"), c)
S("70_eight", c, [A("mom", -5.4, 6.6, 60, "dotSmile"), A("dad", -9, 6.8, 60, "laugh", clips=[("wave", at_frame(8))])], cam((2, 6.4, 33), (0, 7.8, 0), (4, 6.0, 31), (2, 7.8, 0), 52), vfx=[casa((0, H0, {"lean": 0}), (max(4, k - 6), H0, {"lean": 0}), (k + 12, H0, {"lean": 24})), {"type": "longBeard", "length": 1.6, "color": "#6a4030", "color2": "#8a5a40", "keys": kk([(0, (-9, 0, 6.8), {"yaw": 60})])}, {"type": "boatHut", "keys": kk([(0, (-14, 0, -4), {"lean": 0}), (max(4, k - 6), (-14, 0, -4), {"lean": 0}), (k + 12, (-14, 0, -4), {"lean": 24})])}, motas()], sfx=[snd("bell", k - 4, -3), snd("extra/creak", k, 0)], shadow=SH(0, 2, 50), **calle(noBack=True, slots=[CASAS[0], CASAS[1], CASAS[3], CASAS[4], CASAS[5]]))
hud("eight to three", "Leaning hours", "8:00 - 3:00", HUD_INFO)
c = W("when I'm at school")
S("71_school", c, [A("pip", 62, 8.6, -10, "awkward", clips=[("shyBehind", at_frame(2))]), A("otis", 57.4, 6.4, 40, "laugh", clips=[("laughHard", at_frame(3))])], cam((65, 4.4, 24), (59.4, 5.4, 4), (64.4, 4.2, 22), (59.4, 5.4, 4), 50), vfx=[casa((0, (44, 0, -4), {"lean": 30}), (12, (44, 0, -4), {"lean": 38}), style=1), motas((58, 6, 8))], sfx=[snd("extra/creak", 4, 0), snd("bell_pop", 2, -4)], shadow=SH(58, 2, 46), **calle(noBack=True, slots=[CASAS[0]]))
c = W("And on Monday"); k = fr(W("camp"), c)
S("72_camp", c, [A("pip", -2.0, 12, 14, "bigHappy", faces=[(W("camp"), "nervous")], clips=[("wave", at_frame(3))])], cam((1.4, 3.8, 22.6), (-1.2, 4.6, 10), (1.0, 3.8, 21), (-1.0, 4.8, 10), 46, shake=shake(k, k + 16, 0.4)), vfx=[casa((0, H0, {"lean": 0}), (k - 3, H0, {"lean": 0, "shake": 0}), (k + 10, H0, {"lean": 14, "shake": 1.4}), lamps=0.8), {"type": "floatProp", "kind": "backpack", "color": "#3a8a6a", "keys": kk([(0, (-2.0, 0, 12), {"yaw": 14})])}, capitan((0, (1.6, 1.3, 13.2), {"scale": 0.8, "lid": 0.6, "look": [0.4, 0.5, 0]})), motas()], sfx=[snd("extra/creak", k, 3)], shadow=SH(0, 6, 40), set="leanStreet", lookName="VALLEY_DUSK", look_=MAR_ORO, setParams={"slots": CASAS, "noBack": True, "lamps": 0.7})
c = W("So Dad bought")
S("73_loop", c, [A("dad", -2.2, 14.5, 6, "nervous", clips=[("carry", -9)], look=(0.02, 0))], cam((0.4, 4.2, 26.4), (0.4, 6.8, 0), FINAL0[0], FINAL0[1], 56, shake=shake(2, 50, 0.22, 0.99)), vfx=[QUIETA(36, 1, ropes=CUERDAS(40), lamps=1), {"type": "longBeard", "length": 1.6, "color": "#6a4030", "color2": "#8a5a40", "keys": kk([(0, (-2.2, 0, 14.5), {"yaw": 6})])}, {"type": "coils", "keys": kk([(0, (-2.05, 3.0, 16.0), {"scale": 1.3})])}, luces()], sfx=[snd("extra/creak", 0, 2), snd("extra/rumble", 0, -3), snd("bell_pop", 8, -4)], shadow=SH(0, 2, 44), **noche(noBack=True))

finish("narration", names=["Captain", "Plumb", "Pell's"], keys=["broke nine", "whoever it misses", "can't hide", "didn't come back", "south", "red X", "forty degrees", "eleven minutes", "Thirty-nine", "dark water", "pointing", "All thirty-one", "stood up", "legs", "At us", "late for dinner", "leaned on each other", "Zero", "forty ropes"], endHold=9)
