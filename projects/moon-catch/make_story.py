"""The boy who can only catch (24/12, hero with his own power, about 55 s): first story with the cliff town (seaTown, throwYard), the elemental throws, the
falling moon and the sky giant. Run: python make_story.py, then scripts/build-video.ts."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *
import historia_kit as H
init(__file__)

YARD = dict(set="throwYard", lookName="YARD_MORNING")
MOON, MR = (-150, 300, -900), 62
TOWN = dict(set="seaTown", lookName="SEA_NIGHT")
NOMOON = dict(set="seaTown", lookName="SEA_NIGHT", setParams={"moon": None, "bunting": False})
SWEET = {**NOMOON, "setParams": {"moon": None}}
R = 22          # the moon while Pip holds it: its bottom rests on his hands
HOLD = [0, 5.75 + R, 0]
KID = [{"f": 0, "v": 0.72}]
SHIRTS = ["#d86a4a", "#4a8ab0", "#f2ead8", "#7ab88a", "#8a5ab0", "#e8a05a", "#5a6aa8", "#c85a7a"]
FIRE, ICE, BOLT = "#ff7a2a", "#5ad0ff", "#a87aff"
TRIO = [FIRE, ICE, BOLT]
w = lambda i, plus=0, **kw: {"word": i, "plus": plus, **kw}
shake = lambda f0, f1, a=0.5: {"f0": f0, "f1": f1, "ampDeg": [a * 0.6, a], "mode": "alt", "decay": 0.9}
ks = lambda *k: {"keys": [dict(zip(("f", "pos", "target", "ease"), q)) if not isinstance(q[0], dict) else {**q[0], **dict(zip(("pos", "target", "ease"), q[1:]))} for q in k]}
tiro = lambda kind, a, b, at=0, dur=12, **kw: {"type": "elemental", "kind": kind, "from": list(a), "to": list(b), "at": at, "dur": dur, **kw}
luna = lambda keys, **kw: {"type": "bigMoon", "keys": keys, **kw}
gigante = lambda keys, faces="bored", talk=None, **kw: {"type": "skyGiant", "keys": keys, "faces": [{"f": 0, "v": faces}] if isinstance(faces, str) else [{"f": 0, "v": faces[0]}] + [{"word": a, "v": b} if not isinstance(a, tuple) else {"f": a[0], "v": b} for a, b in faces[1:]], **({"talkWords": talk} if talk else {}), **kw}
grieta = lambda x, z, at=0, size=14, **kw: {"type": "crack", "pos": [x, z], "at": at, "size": size, **kw}
trozos = lambda pos, at=0, **kw: {"type": "bits", "pos": list(pos), "at": at, **kw}
gente = lambda n, area, facing=180, mood="calm", seed=3, **kw: {"palette": "water", "count": n, "area": area, "facing": facing, "cheer": kw.pop("cheer", 0), "mood": mood, "seed": seed, "shirts": SHIRTS, **kw}
CLASE = gente(26, [-13, 20, 13, 27], 180, "cheer", cheer=0.3)
END = round(H.WORDS[-1]["end"] * 30) + 9 if H.WORDS else 0
def largo(cue, nxt=None):
    """frames of the shot that starts on word `cue` and lasts until word `nxt` (or the end)"""
    a = round(H.WORDS[cue]["t"] * 30)
    return (round(H.WORDS[nxt]["t"] * 30) if nxt is not None else END) - a

# the row of throwers, facing the target: the same places in the first shot and in the last
FILA = {"kai": (-3.4, 15.4), "brock": (0.5, 16.2), "mia": (4.0, 15.2), "tess": (-7.2, 17.0), "gus": (7.8, 16.8)}
PODER = {"kai": "fire", "brock": "bolt", "mia": "ice", "tess": "wind", "gus": "stone", "pip": "fire"}
mano = lambda x, z: (x + 1.5, 5.0, z - 2.0)
def salva(t0, carga=14):
    """everybody throws at whoever stands on the target; the first ball leaves at frame t0"""
    out = []
    for i, (who, dt, tgt) in enumerate([("kai", 0, (0.1, 3.9, 2.2)), ("mia", 9, (1.0, 4.4, 2.0)), ("brock", 17, (0, 3.8, 2.2)), ("gus", 24, (2.2, 3.4, 1)), ("tess", 30, (-2.0, 3.6, 1))]):
        x, z = FILA[who]
        out.append(tiro(PODER[who], mano(x, z), tgt, t0 + dt, 13, size=0.72 if who != "gus" else 0.6, charge=carga, end="caught", hold=7, light=14))
    return out
def fila(t0, swap=None, caras=None):
    """the row itself; swap = {name in the row: who stands there instead}"""
    out = []
    for who, dt in (("kai", 0), ("mia", 9), ("brock", 17), ("tess", 30), ("gus", 24)):
        x, z = FILA[who]
        out.append(A((swap or {}).get(who, who), x, z, 180, "grittedAngry" if not caras else caras, clips=[("pitch", at_frame(t0 + dt - 12) if t0 + dt - 12 >= 0 else t0 + dt - 12)]))
    return out
HOMBRO0 = cam((-2.5, 5.7, -5.9), (0.5, 3.7, 12), (-2.2, 5.5, -5.4), (0.5, 3.7, 12), 50)

# ================================================================== the hook: the whole class against one boy
c = W("Everyone in my town")
S("00_row", c, [A("pip", 0, 0, 0, "neutralTalk", clips=[("catchBoth", at_frame(4))], arms=[{"f": 0, "v": 0}, {"f": 7, "v": 0}, {"f": 10, "v": 0.9, "up": 0.3}, {"f": 20, "v": 0.6, "up": 0.8}, {"f": 27, "v": 0, "up": 1}])] + fila(-6), {**HOMBRO0, "shake": [shake(7, 14, 0.7)]},
  vfx=salva(-6) + [chispas("#ffd8a0", (0, 4, 6), (16, 8, 16), 50)], crowds=[CLASE], sfx=[{"type": "whoosh_quick", "at": 0}, {"type": "hit", "at": 7, "gain": -3}, {"type": "whoosh_short", "at": 12}], shadow={"focus": [0, 0, 8], "extent": 46}, **YARD)
c = W("Fire ice lightning")
S("01_fire", c, [A("kai", 0, 16, 194, "bigHappy", clips=[("castUpBoth", -4)])], cam((-2.0, 3.0, 7.2), (0, 5.3, 16), (-1.5, 3.0, 8.0), (0, 5.5, 16), 44), vfx=[poder(0, 16, "#ff7a2a", [(0, 1.1)], rocks=False), tiro("fire", (0, 8.1, 15.6), (0, 8.0, 15.6), 0, 60, size=0.95, end="none", light=9)], sfx=[{"type": "extra/fire", "at": 0, "dur": 0.7}], shadow={"focus": [0, 0, 16], "extent": 24}, **YARD)
S("02_ice", c + 1, [A("mia", 0, 16, 166, "smug", clips=[("castUpBoth", -4)])], cam((2.0, 3.0, 7.2), (0, 5.3, 16), (1.5, 3.0, 8.0), (0, 5.5, 16), 44), vfx=[poder(0, 16, "#4ac8ff", [(0, 1.1)], rocks=False), tiro("ice", (0, 8.1, 15.6), (0, 8.0, 15.6), 0, 60, size=0.95, end="none", light=9)], sfx=[{"type": "extra/hiss", "at": 0, "dur": 0.6}], shadow={"focus": [0, 0, 16], "extent": 24}, **YARD)
S("03_bolt", c + 2, [A("brock", 0, 16, 190, "evilGrin", clips=[("castUpBoth", -4)])], cam((-1.8, 2.4, 7.0), (0, 5.5, 16), (-1.4, 2.4, 8.2), (0, 5.8, 16), 46), vfx=[poder(0, 16, "#8a5aff", [(0, 1.4)]), {"type": "bolt", "from": [1.3, 40, 22], "to": [0, 8.1, 15.6], "color": "#c8a8ff", "start": 1, "dur": 10, "width": 0.13}, tiro("bolt", (0, 8.1, 15.6), (0, 8.0, 15.6), 0, 60, size=0.95, end="none", light=9)], sfx=[{"type": "thunder", "at": 1, "gain": -5}], shadow={"focus": [0, 0, 16], "extent": 24}, **YARD)
c = W("I can only catch")
S("04_catch", c, [A("pip", 0, 0, 0, "deadpan", faces=[(c + 3, "awkward")], clips=[("catchBoth", at_frame(3)), ("catchBoth", W("catch"))], arms=[{"f": 0, "v": 0, "up": 0}, {"f": 7, "v": 0.9, "up": 0.3}, {"f": 14, "v": 0.6, "up": 0.7}, {"f": 21, "v": 0, "up": 1}])], cam((2.4, 2.7, 11.0), (0, 3.7, 0), (2.0, 2.7, 9.6), (0, 3.7, 0), 42, [shake(6, 13, 0.7), shake(24, 34, 0.9)]),
  vfx=[tiro("ice", (8, 4.4, 9), (0.4, 3.6, 2.0), -6, 12, size=0.45, end="caught", hold=7, light=4, halo=0.2), tiro("fire", (-8, 4.4, 9), (0, 3.1, 2.2), fr(W("catch"), c) - 9, 12, size=0.55, end="caught", hold=9, light=6)], sfx=[{"type": "hit", "at": 6, "gain": -4}, {"type": "hit", "word": W("catch")}], **YARD)

# ================================================================== power day
c = W("On power day")
S("05_day", c, [A("brock", 0, 6, 0, "bigHappy", clips=[("armsUp", -6)], faces=[(W("Brock got"), "evilGrin")])], {"fov": 48, **ks((0, (-4.0, 1.4, 21), (0, 7.5, 4)), ({"u": 1}, (-3.0, 1.6, 18), (0, 6.2, 4)), ), "shake": [shake(2, 16, 0.9)]},
  vfx=[poder(0, 6, "#8a5aff", [(0, 2), (18, 3)], radius=2.6), haz(0, 6, "#7a50e8", 0, radius=1.1), {"type": "bolt", "from": [-6, 46, 0], "to": [0, 6.4, 6], "color": "#efe4ff", "start": 1, "dur": 10, "width": 0.16}, {"type": "bolt", "from": [8, 44, -2], "to": [0.6, 6.4, 6], "color": "#ffe95a", "start": 13, "dur": 10, "width": 0.14}, {"type": "bolt", "from": [2, 46, -6], "to": [0, 6.4, 6], "color": "#efe4ff", "start": 27, "dur": 12, "width": 0.16}],
  crowds=[gente(24, [-13, -6, -4.6, 5], 90, "cheer", 5, cheer=1), gente(24, [4.6, -6, 13, 5], -90, "cheer", 6, cheer=1)], sfx=[{"type": "thunder", "at": 0, "gain": -4}, {"type": "crowd_cheer", "at": 4, "dur": 1.6, "gain": -6}], look_=noche_de_poder("#7a4aff"), **YARD)
hud("Brock got lightning", "Brock's power", "LIGHTNING", HUD_INFO, 1.3)
c = W("I got a job")
S("06_job", c, [A("pip", 0, -5.6, 0, "deadpan", faces=[(W("as the target"), "awkward")])], cam((0.3, 4.1, 2.0), (0, 4.2, -9), (0.5, 4.7, 7.6), (0, 4.6, -9), 46, ease="easeInOutSine"), vfx=[polvo("#ffe8c0")], sfx=[{"type": "pop_soft", "word": W("target")}], **YARD)
hud("I got a job", "my power", "CATCHING", "#C8D0E0", 1.4)

# ================================================================== every morning
c = W("Every morning")
S("07_line", c, [A("pip", 0, 0, 0, "grittedAngry", clips=[("catchLeft", at_frame(5)), ("catchRight", at_frame(17)), ("catchLeft", at_frame(29)), ("catchBoth", at_frame(43)), ("catchBoth", at_frame(55))])] + [A(q, x, 15.4 + (i % 2) * 1.0, 180, "bigHappy", clips=[("pitch", at_frame(o) if o >= 0 else o)]) for i, (q, x, o) in enumerate((("kai", -3.4, -16), ("mia", 3.4, -4), ("brock", 0.2, 8), ("gus", 6.6, 22), ("tess", -6.6, 34)))],
  {"fov": 50, **ks((0, (4.4, 9.4, 29), (0.4, 4.6, 4)), ({"u": 1}, (1.4, 7.6, 26), (0, 4.6, 2), "easeInOutSine"))},
  vfx=[tiro(k, (x + 1.5, 5.0, 13.4), t, at, 12, end="caught", hold=7, size=0.8, light=8) for k, x, t, at in (("fire", -3.4, (2.6, 4.0, 0.8), -4), ("ice", 3.4, (-2.6, 4.0, 0.8), 8), ("bolt", 0.2, (2.6, 4.0, 0.8), 20), ("stone", 6.6, (0, 3.9, 2.0), 34), ("wind", -6.6, (0, 3.9, 2.0), 46), ("fire", -3.4, (0, 3.9, 2.0), 58))],
  sfx=[{"type": "whoosh_quick", "at": 0}, {"type": "whoosh_short", "at": 14}, {"type": "whoosh_quick", "at": 28}, {"type": "hit", "at": 46, "gain": -5}], shadow={"focus": [0, 0, 10], "extent": 46}, **YARD)
c = W("Think fast")
S("08_brock", c, [A("brock", 0, 16, 184, "smug", talk=[c, c + 2], faces=[(W("says Brock"), "evilGrin")], clips=[("pitch", W("says Brock"))])], cam((-1.6, 2.3, 6.4), (0, 4.0, 16), (-1.2, 2.3, 7.2), (0, 4.2, 16), 40), vfx=[poder(0, 16, "#8a5aff", [(0, 1.1), (fr(W("Goalie"), c), 1.6)], rocks=False), tiro("bolt", (1.6, 5.2, 15), (1.0, 5.0, 2), fr(W("says Brock"), c) + 12, 9, size=0.6, charge=40, end="none", light=8)], sfx=[{"type": "whoosh_quick", "word": W("Brock", 1)}], shadow={"focus": [0, 0, 16], "extent": 24}, **YARD)
c = W("I catch it")
S("09_catch", c, [A("pip", 0, 2, 0, "blank", clips=[("catchBoth", at_frame(1))], path=[{"f": 0, "pos": [0, 2]}, {"f": 4, "pos": [0, 2]}, {"f": 14, "pos": [0, -1.6]}, {"f": 60, "pos": [0, -1.8]}], arms=[{"f": 3, "v": 0, "up": 0}, {"f": 6, "v": 1.3, "up": 0.3}, {"f": 16, "v": 0.8, "up": 0.9}, {"f": 22, "v": 0, "up": 1}], armsColors=[BOLT, "#ffe95a", BOLT])], cam((-3.4, 1.5, 9), (0, 3.6, 0), (-3.0, 1.5, 8.2), (0, 3.4, -1), 48, [shake(4, 14, 0.6)]),
  vfx=[tiro("bolt", (2, 5, 26), (0, 3.9, 3.6), -6, 10, size=0.55, end="caught", hold=7, light=5, halo=0.2), onda(0, 2, "#a87aff", at=4, size=0.9, rocks=0, cracks=False)], sound="hit", sfx=[{"type": "thunder", "at": 4, "gain": -6}], **YARD)
c = W("I always catch it")
S("10_always", c, [A("pip", 0, 0, 0, "eyesClosedTalk", faces=[(c + 2, "smug")], clips=[("catchLeft", at_frame(4)), ("catchRight", at_frame(17))], arms=[{"f": 0, "v": 0, "up": 0}, {"f": 8, "v": 0.7, "up": 0.3}, {"f": 28, "v": 0.5, "up": 0.7}, {"f": 34, "v": 0, "up": 1}])], cam((0.6, 3.6, 8.6), (0, 4.0, 0), (0.4, 3.7, 7.8), (0, 4.1, 0), 40), vfx=[tiro("fire", (9, 6, 6), (2.7, 4.0, 0.7), -4, 11, end="caught", hold=8), tiro("ice", (-9, 6, 6), (-2.7, 4.0, 0.7), 9, 11, end="caught", hold=8)], sfx=[{"type": "hit", "at": 7, "gain": -6}, {"type": "hit", "at": 20, "gain": -6}], **YARD)

# ================================================================== the number, and the question nobody asked
c = W("Eleven years")
S("11_years", c, [A("pip", 0, 0, 0, "worried", scale=[{"f": 0, "v": 0.58}], clips=[("catchBoth", at_frame(2))])], cam((1.6, 1.4, 7.4), (0, 2.1, 0), (1.3, 1.4, 6.6), (0, 2.1, 0), 40, [shake(5, 10, 0.4)]), vfx=[tiro("fire", (-1, 4, 12), (0, 2.25, 1.35), -6, 11, size=0.28, end="caught", hold=7, light=4, halo=0.2)], sfx=[{"type": "pop_b", "at": 5}], look_={"sky": {"top": "#7ab0e0", "horizon": "#ffe6c0", "gradientHeight": 0.5, "haze": "#ffe6b8", "hazeHeight": 0.06, "cloudLight": "#fff6e6", "cloudDark": "#e8b49a", "cloudCover": 0.5, "cloudScale": 1.1, "cloudSeed": 3}}, **YARD)
c = W("four thousand shots")
S("12_shots", c, [A("pip", 0, 0, 0, "grittedAngry", clips=[("catchLeft", at_frame(0)), ("catchRight", at_frame(8)), ("catchBoth", at_frame(16)), ("catchLeft", at_frame(26)), ("catchRight", at_frame(34)), ("catchBoth", at_frame(43))], arms=[{"f": 0, "v": 0.35, "up": 0.5}, {"f": 60, "v": 0.7, "up": 0.7}])], cam((-1.0, 1.7, 10.4), (0, 3.9, 0), (1.4, 1.9, 9.2), (0, 3.9, 0), 46, [shake(3, 60, 0.35)]),
  vfx=[tiro(k, (x, y, 17), t, f, 9, size=0.7, end="caught", hold=5, light=8) for k, x, y, t, f in (("ice", 5, 7, (2.7, 4, 0.7), -6), ("bolt", -5, 6, (-2.7, 4, 0.7), 2), ("fire", 0, 7, (0, 3.9, 2), 10), ("water", 6, 6, (2.7, 4, 0.7), 20), ("fire", -6, 7, (-2.7, 4, 0.7), 28), ("bolt", 1, 6, (0, 3.9, 2), 37))], sfx=[{"type": "hit", "at": 3, "gain": -6}, {"type": "hit", "at": 11, "gain": -6}, {"type": "hit", "at": 19, "gain": -5}, {"type": "hit", "at": 29, "gain": -6}], look_=noche_de_poder("#ff8a4a"), **YARD)
hud("four thousand shots", "shots caught", "4,000", HUD_OK, 2.4, value2="dropped: 0", color2="#FFFFFF")
c = W("Nobody ever asked")
g = W("where they go")
S("14_where", c, [A("pip", 0, -1, 0, "blank", faces=[(g, "dotSmile")], clips=[("lookHands", -14)], arms=[{"f": 0, "v": 0.8, "up": 0.1}, {"word": g, "plus": -8, "v": 0.8, "up": 0.16}, {"word": g, "plus": 14, "v": 0.8, "up": 0.98}, {"word": g, "plus": 22, "v": 0, "up": 1}])], cam((2.0, 5.2, 7.2), (0, 3.5, 0.2), (1.5, 4.9, 6.2), (0, 3.6, 0), 40), vfx=[chispas("#ffb060", (0, 4, 1), (7, 5, 6), 40)], sfx=[{"type": "riser", "at": 6, "gain": -10}], lookName="GOLDEN_HOUR", set="throwYard")

# ================================================================== the sky stands up
G0 = dict(rimColor="#ff9a7a")
c = W("Then one night")
S("15_stood", c, [A("pip", 0, 2, 180, "blank", clips=[("lookUpAwe", W("stood up"))])], {"fov": 56, **ks((0, (2.6, 3.0, 15), (0, 9, -40)), ({"word": W("the sky stood")}, (2.4, 2.8, 14.2), (0, 12, -40)), ({"u": 1}, (2.2, 2.0, 13), (0, 30, -60), "easeInOutSine")), "shake": [{**shake(fr(W("stood up"), c) - 6, 90, 0.6), "decay": 0.99}]},
  vfx=[gigante([{"f": 0, "pos": [0, -215, -210], "scale": 1.45, "lean": 16, "head": 20, "R": [-36, 30, 20], "L": [36, 30, 20]}, {"word": W("the sky stood"), "pos": [0, -168, -210]}, {"u": 1, "f": 999, "pos": [0, -70, -210]}], "bored", **G0), chispas("#c0a0ff", (0, 8, -6), (40, 18, 30), 90)], sfx=[{"type": "riser_fear", "at": 0, "gain": -3}, {"type": "thunder", "word": W("stood up"), "gain": -4}], **NOMOON)
H.shots[-1]["vfx"][0]["keys"][2] = {**w(W("It was a giant"), 0), "pos": [0, -58, -190], "lean": 6, "head": 12, "ease": "easeOutQuad"}
c = W("It was a giant")
S("16_giant", c, [], {"fov": 60, **ks((0, (-3, 2.6, 16), (0, 7, -40)), ({"word": W("clouds")}, (-2.4, 2.2, 14.6), (0, 34, -40), "easeOutQuad"))},
  vfx=[gigante([{"f": 0, "pos": [0, -44, -150], "scale": 1.7, "lean": 4, "head": 14, "R": [-37, 18, 14], "L": [37, 18, 14]}, {"f": 60, "pos": [0, -36, -146], "lean": 8, "head": 24}], ["bored"], **G0), {"type": "nightClouds", "y": 66, "centre": [0, -140], "r": 90}], crowds=[gente(30, [-13, -20, 13, -4], 180, "stunned", 8)], sfx=[{"type": "hit", "at": 0}], **NOMOON)
hud("taller than the clouds", "height", "2,900 ft", HUD_DANGER, 1.2)

# ================================================================== everybody throws
c = W("The whole town threw")
import random
rnd = random.Random(4)
kinds = ["fire", "ice", "bolt", "fire", "water", "ice", "bolt", "wind"]
lluvia = [tiro(kinds[i % 8], (-12 + (i * 7) % 25, 5, -4 - (i * 5) % 14), (rnd.uniform(-32, 32), rnd.uniform(14, 84), -104), -8 + i * 3, 17, arc=6, size=1.15, light=4) for i in range(24)]
S("17_all", c, [A("mia", -4.6, 3, 180, "scream", clips=[("pitch", at_frame(2))]), A("kai", 4.4, 4, 180, "scream", clips=[("pitch", at_frame(12))]), A("gus", 8.4, 1, 180, "scream", clips=[("pitch", at_frame(22))]), A("tess", -8.8, 0, 180, "scream", clips=[("pitch", at_frame(30))])], {"fov": 58, **ks((0, (1.4, 4.4, 17), (0, 22, -60)), ({"u": 1}, (0.6, 4.8, 15), (0, 26, -60))), "shake": [shake(0, 60, 0.4)]},
  vfx=[gigante([{"f": 0, "pos": [0, -92, -134], "scale": 1.85, "lean": 6, "head": 18, "R": [-37, 18, 14], "L": [37, 18, 14]}], "bored", **G0)] + lluvia, crowds=[gente(44, [-14, -20, 14, -3], 180, "panic", 9, cheer=0.9)], sfx=[{"type": "whoosh_air", "at": 0}, {"type": "extra/fire", "at": 0, "dur": 1.6}, {"type": "hit", "at": 14, "gain": -4}, {"type": "hit", "at": 26, "gain": -4}, {"type": "thunder", "at": 34, "gain": -8}], **NOMOON)
c = W("and he didn't even")
CARA = dict(pos=[0, -58, -96], scale=1.0)   # his face is then at y 26, z -84: filmed from beyond the wall
S("18_blink", c, [], cam((-4, 22, -34), (0, 25.4, -84), (-3, 23, -40), (0, 25.8, -84), 46),
  vfx=[gigante([{"f": 0, **CARA, "lean": 0, "head": 6}], "bored", blink=False, hazeTop=-60, **G0)] + [tiro(kinds[i % 8], (rnd.uniform(-14, 14), 6, -30), (rnd.uniform(-10, 10), rnd.uniform(19, 33), -83 + abs(i % 3)), -10 + i * 5, 10, size=0.9, light=8) for i in range(11)], sfx=[{"type": "pop_soft", "at": 4}, {"type": "pop_soft", "at": 14}, {"type": "pop_soft", "at": 24}, {"type": "pop_soft", "at": 34}], punch=[W("blink")], **NOMOON)
c = W("Brock threw his biggest")
b = W("lightning ever")
S("19_brock", c, [A("brock", 0, 0, 166, "scream", clips=[("castUpBoth", -4), ("pitch", b)])], {"fov": 50, **ks((0, (3.4, 1.4, 8.6), (0, 6.6, -4)), ({"word": b}, (2.8, 1.4, 9.4), (0, 8, -4)), ({"u": 1}, (2.2, 1.6, 12), (0, 16, -30), "easeInOutSine")), "shake": [{**shake(0, 80, 0.5), "decay": 0.99}]},
  vfx=[poder(0, 0, "#8a5aff", [(0, 1.4), (14, 2)], radius=2.8), {"type": "bolt", "from": [-9, 50, -10], "to": [0, 8.4, 0], "color": "#efe4ff", "start": 1, "dur": 9, "width": 0.15}, {"type": "bolt", "from": [10, 50, -10], "to": [0, 8.4, 0], "color": "#ffe95a", "start": 11, "dur": 9, "width": 0.15}, tiro("bolt", (0, 8.6, 0), (4, 74, -130), fr(b, c) + 12, 12, size=2.3, charge=24, end="none", light=10, halo=0.22), {"type": "bolt", "from": [0, 8, -1], "to": [4, 74, -130], "color": "#fff6d8", "start": fr(b, c) + 13, "dur": 14, "width": 0.8, "jitter": 6}, gigante([{"f": 0, "pos": [0, -78, -150], "scale": 1.4, "lean": 6, "head": 16, "R": [-37, 18, 14], "L": [37, 18, 14]}], "bored", **G0)],
  sfx=[{"type": "riser_burst", "at": 0, "gain": -2}, {"type": "thunder", "word": b}, {"type": "hit", "word": b + 1}], **NOMOON)
hud("his biggest lightning", "Brock's best", "9,000,000 V", HUD_INFO, 1.3)
c = W("The giant picked his")
S("20_teeth", c, [], cam((4, 22, -34), (-1.0, 23.6, -84), (3, 22, -39), (-1.6, 22.8, -84), 46),
  vfx=[gigante([{"f": 0, **CARA, "lean": 0, "head": 4, "R": [-24, 54, 26], "pinchR": 0.85, "dirR": [0.55, 0.8, -0.1], "palmR": [0.6, -0.4, 0.7], "tilt": 0}, {"f": 8, "R": [-20, 58, 27], "tilt": 7}, {"f": 13, "R": [-21.5, 57, 27]}, {"f": 19, "R": [-20, 58.4, 27]}, {"f": 25, "R": [-21.5, 57, 27]}, {"f": 31, "R": [-20, 58.4, 27]}, {"f": 37, "R": [-22, 56.6, 27]}, {"f": 43, "R": [-20, 58.4, 27]}], "pick", hazeTop=-60, **G0), {"type": "bolt", "from": [-13, 10.5, -66], "to": [1.4, 19.8, -79], "color": "#ffe9a0", "start": -3, "dur": 400, "width": 0.4, "jitter": 1.0, "forks": 3, "light": 26, "glow": 2.4, "every": 3}], sfx=[{"type": "click", "at": 9}, {"type": "click", "at": 20}, {"type": "click", "at": 32}], **NOMOON)

# ================================================================== the moon
c = W("Then he reached up")
m = W("grabbed the moon")
S("21_grab", c, [], {"fov": 58, **ks((0, (5, 2.4, 14), (-8, 54, -90)), ({"word": m}, (4.6, 2.2, 13.6), (-14, 70, -90), "easeInOutSine"), ({"u": 1}, (4.4, 2.0, 13), (-14, 66, -90)))},
  vfx=[luna([{"f": 0, "pos": [-43, 108, -139], "size": 15}, {"word": m, "plus": 5, "pos": [-43, 108, -139], "size": 15}, {"word": W("the moon and"), "plus": 12, "pos": [-38.6, 83.4, -134.6], "roll": -16}], light=0),
       gigante([{"f": 0, "pos": [6, -72, -160], "scale": 1.45, "lean": 2, "head": -4, "yawHead": -20, "R": [-38, 40, 20], "L": [36, 18, 14], "pinchR": 0.05, "dirR": [0.05, 1, 0.1], "palmR": [0, 0.1, 1]}, {"word": m, "plus": -3, "R": [-34, 108, 2], "head": -22, "ease": "easeInOutSine"}, {"word": m, "plus": 5, "R": [-34, 110, 2], "pinchR": 0.6}, {"word": W("the moon and"), "plus": 12, "R": [-31, 93, 5], "pinchR": 0.62}], [("bored"), (m, "grin")], handSize=9, **G0)], sfx=[{"type": "whoosh_air", "at": 4}, {"type": "hit", "word": m + 2}], punch=[m + 2], **NOMOON)
c = W("and threw it at us")
S("22_throws", c, [], {"fov": 58, **ks((0, (0, 3, 14), (-4, 44, -90)), ({"u": 1}, (0, 2.6, 15), (0, 34, -90))), "shake": [{**shake(8, 60, 0.6), "decay": 0.96}]},
  vfx=[luna([{"f": 0, "pos": [-38.6, 81, -134], "size": 15}, {"f": 7, "pos": [-43, 99, -152], "size": 15}, {"f": 12, "pos": [-10, 62, -86], "size": 17, "ease": "easeInQuad"}, {"f": 34, "pos": [0, 38, -14], "size": 22, "heat": 1, "turn": 60, "ease": "easeInQuad"}, {"f": 9, "heat": 0}], dir=[0, -0.5, 0.86], light=30),
       gigante([{"f": 0, "pos": [6, -72, -160], "scale": 1.45, "lean": -4, "head": 4, "R": [-31, 92, 4], "L": [36, 26, 24], "pinchR": 0.66, "dirR": [0.05, 1, 0.1], "palmR": [0, 0.1, 1]}, {"f": 7, "lean": -12, "R": [-34, 104, -8]}, {"f": 12, "lean": 12, "R": [-14, 66, 44], "pinchR": 0.0, "dirR": [0.2, -0.3, 1], "palmR": [0, -1, -0.2], "ease": "easeInQuad"}, {"f": 22, "lean": 22, "R": [2, 30, 40], "head": 12}], ["gritted", ((13,), "grin")], handSize=9, **G0)], sfx=[{"type": "whoosh_air", "at": 8}, {"type": "riser_burst", "at": 6}], **NOMOON)
H.shots[-1]["vfx"][0]["keys"].sort(key=lambda k: k.get("f", 0))
hud("grabbed the moon", "the moon weighs", "73 QUINTILLION tons", HUD_DANGER, 1.3)

# ================================================================== everybody runs, except one
CAE = lambda a, b, n=60, s=34, **kw: luna([{"f": 0, "pos": a, "size": s, "heat": 1}, {"f": n, "pos": b, "turn": 25}], dir=[0, -0.8, 0.6], light=0, **kw)
c = W("Everybody ran")
S("23_run", c, [A("mia", -3.4, -6, 0, "scream", clips=[("runLeaning", -8)], path=[{"u": 0, "pos": [-3.4, -7]}, {"u": 1, "pos": [-3.8, 3]}]), A("gus", 3.2, -8, 0, "scream", clips=[("runLeaning", -3)], path=[{"u": 0, "pos": [3.2, -9]}, {"u": 1, "pos": [3.6, 2]}])], cam((0, 2.2, 15), (0, 12, -20), (0, 2.6, 17), (0, 13, -20), 58, [{**shake(0, 60, 0.45), "decay": 0.98}]),
  vfx=[CAE([0, 92, -170], [0, 84, -150], 40, 46), chispas("#ff9a50", (0, 10, 0), (30, 20, 24), 120)], crowds=[gente(50, [-12, -22, 12, 4], 0, "panic", 4, walk=1, run=True, walkDir=0, speed=8)], sfx=[{"type": "extra/crowd_panic", "at": 0, "dur": 1.8, "gain": -3}], **NOMOON)
c = W("Brock ran first")
S("24_brock", c, [A("brock", 0, 4, 0, "scream", clips=[("runLeaning", -8)], path=[{"u": 0, "pos": [0.6, 2]}, {"u": 1, "pos": [-0.8, 14.5]}])], cam((1.6, 1.5, 18.5), (0, 4.0, 4), (1.0, 1.5, 21), (-0.4, 4.2, 10), 50, [{**shake(0, 60, 0.4), "decay": 0.98}]), vfx=[CAE([4, 96, -150], [4, 88, -135], 40, 46), chispas("#ff9a50", (0, 6, 4), (18, 12, 20), 90)], crowds=[gente(34, [-12, -24, 12, -6], 0, "panic", 6, walk=1, run=True, walkDir=0, speed=7)], sfx=[{"type": "whoosh_quick", "at": 6}], **NOMOON)
c = W("But my little sister")
S("25_poppy", c, [A("poppy", 0.6, 0, -8, "blank", scale=KID)], cam((-1.0, 2.6, 9.4), (0.5, 2.9, 0), (-0.8, 2.6, 7.4), (0.5, 2.9, 0), 40), vfx=[contraluz("#ff8a4a", 2.6), chispas("#ff9a50", (0, 4, 1), (14, 8, 10), 60)], crowds=[gente(16, [-9, -14, -2.6, 5], 0, "panic", 3, walk=1, run=True, walkDir=0, speed=7), gente(16, [3.4, -14, 10, 5], 0, "panic", 5, walk=1, run=True, walkDir=0, speed=7)], **NOMOON)
c = W("You're the goalie")
S("26_goalie", c, [A("poppy", 1.9, 0.6, -62, "grittedAngry", scale=KID, talk=[c, c + 2], clips=[("pointYou", -6)]), A("pip", -1.7, 0, 58, "worried", faces=[(W("she said"), "grittedAngry")])], cam((-0.6, 3.0, 12.6), (0.1, 3.1, 0), (-0.3, 3.0, 11.2), (0.1, 3.2, 0), 44), vfx=[contraluz("#ff8a4a", 2.6), chispas("#ff9a50", (0, 4, 1), (14, 8, 10), 60)], **NOMOON)
c = W("So I put my hands")
S("27_hands", c, [A("pip", 0, 0, 180, "grittedAngry", clips=[("armsUp", W("hands up"))])], {"fov": 62, **ks((0, (1.6, 1.3, 9.6), (0, 12, -14)), ({"u": 1}, (1.2, 1.1, 8.4), (0, 16, -12))), "shake": [{**shake(0, 60, 0.55), "decay": 0.99}]},
  vfx=[luna([{"f": 0, "pos": [0, 74, -78], "size": R, "heat": 1}, {"f": largo(c, W("The street cracked")), "pos": [0, 33, -6], "size": R, "turn": 20, "ease": "easeInQuad"}], dir=[0, -0.8, 0.6], light=10), chispas("#ffb060", (0, 8, 0), (24, 16, 20), 160)], sfx=[{"type": "riser_burst", "at": 0, "gain": -2}], **NOMOON)
c = W("The street cracked")
S("28_crack", c, [A("pip", 0, 0, 0, "scream", clips=[("holdUp", at_frame(0))])], cam((4.6, 3.6, 9.6), (0, 1.6, 0), (4.2, 3.2, 8.6), (0, 1.4, 0), 46, [shake(5, 24, 1.8)]), vfx=[luna([{"f": 0, "pos": [0, HOLD[1] + 4, 0], "size": R, "heat": 0.8}, {"f": 6, "pos": [0, HOLD[1] + 0.35, 0]}, {"f": 10, "pos": HOLD}], dir=[0, -1, 0], light=0), grieta(0, 0, 5, 16, color="#ff9a50", glow=0.7), onda(0, 0, "#c87a40", at=5, size=1.2, rocks=12, cracks=False)], sound="hit", sfx=[{"type": "thunder", "at": 4}], **NOMOON)
c = W("my shoes exploded")
S("29_shoes", c, [A("pip_socks", 0, 0, 0, "scream", clips=[("holdUp", -14)])], cam((1.6, 0.9, 5.2), (0, 0.9, 0), (1.3, 0.8, 4.6), (0, 0.8, 0), 40, [shake(0, 12, 1.2)]), vfx=[grieta(0, 0, -20, 16, color="#ffb070"), trozos((-0.5, 0.4, 0.3), 1, colors=["#141826", "#e8e4dc", "#141826"], count=22, speed=0.12, size=0.3, up=0.26, gravity=0.02), trozos((0.5, 0.4, 0.3), 1, colors=["#141826", "#e8e4dc"], count=22, speed=0.12, size=0.3, up=0.26, gravity=0.02), {"type": "burst", "pos": [0, 0.5, 0.4], "color": "#ffd8a0", "at": 0, "size": 0.2, "core": 2.6, "ringSize": 2.6, "light": 6, "life": 12}], sfx=[{"type": "extra/pop", "at": 1, "gain": 4}, {"type": "hit", "at": 1, "gain": -3}], **NOMOON)
H.shots[-1]["detail"] = True     # the shoes, on purpose
c = W("and the moon stopped")
S("30_stop", c, [A("pip_socks", 0, 0, 0, "grittedAngry", clips=[("holdUp", -30)])], {"fov": 52, **ks((0, (7, 3.4, 42), (0, 7.4, 0)), ({"u": 1}, (6, 4.0, 60), (0, 9.4, 0), "easeOutQuad"))},
  vfx=[luna([{"f": 0, "pos": HOLD, "size": R, "heat": 0.35}, {"f": 14, "heat": 0}], dir=[0, -1, 0], light=0), grieta(0, 0, -30, 18, color="#cfd8ff"), polvo("#d8c8ff", count=60)], **SWEET)
H.shots[-1]["lead"] = 16     # he is already holding it when the sound drops out
hud("and the moon", "shots caught", "4,001", HUD_OK, 1.25, value2="dropped: 0", color2="#FFFFFF")

# ================================================================== nice catch
c = W("Nice catch")
CARA2 = dict(pos=[3, -58, -96], scale=1.0)
S("31_nice", c, [], cam((-5, 19, -34), (3, 22.4, -84), (-4, 19.6, -39), (3, 22.6, -84), 44), vfx=[gigante([{"f": 0, **CARA2, "lean": 6, "head": 10}], ["puzzled", (c + 1, "smirk")], talk=[c, c + 1], hazeTop=-60, **G0)], **NOMOON)
c = W("Too bad you can't")
S("32_bad", c, [A("pip_socks", 0, 0, -16, "grittedAngry", clips=[("holdUp", -40)])], cam((1.9, 2.8, 15.5), (1.7, 4.7, 0), (2.1, 2.6, 14.0), (2.0, 4.7, 0), 50), vfx=[luna([{"f": 0, "pos": HOLD, "size": R}], light=0, sun=[-0.88, -0.2, 0.42]), gigante([{"f": 0, "pos": [8.5, -45.6, -46], "scale": 0.62, "lean": 0, "head": 2, "turn": -8, "tilt": -7, "R": [-30, 20, 0], "L": [30, 20, 0]}], ["smirk", (c + 5, "laugh")], talk=[c, c + 5], hazeTop=-90, **G0), grieta(0, 0, -30, 18, color="#cfd8ff")], **NOMOON)

# ================================================================== where they go
c = W("He was right")
S("33_right", c, [A("pip_socks", 0, 0, 0, "worried", clips=[("holdUp", -40)])], close(0, 0, 0.6, plano="contrapicado", dist=9.0, y=4.6), vfx=[luna([{"f": 0, "pos": HOLD, "size": R, "glow": 0.66}], light=0, sun=[-0.66, -0.5, 0.56])], **NOMOON)
c = W("But I could feel")
q = W("still burning")
S("34_feel", c, [A("pip_socks", 0, 0, 0, "blank", faces=[(W("four thousand", 1), "hollowShock"), (q, "grittedAngry")], clips=[("holdUp", -40)], arms=[{"f": 0, "v": 0, "up": 0}, {"word": W("could feel"), "v": 0.35, "up": 1}, {"word": W("four thousand", 1), "v": 0.7, "up": 1}, {"word": q, "v": 0.8, "up": 1}, {"word": W("in my arms"), "v": 1.0, "up": 1}])], cam((2.6, 3.5, 9.8), (0, 4.5, 0), (1.8, 4.2, 7.4), (0, 4.3, 0), 42), vfx=[luna([{"f": 0, "pos": HOLD, "size": R, "glow": 0.66, "crack": 0}, {"word": W("four thousand", 1), "crack": 0}, {"word": W("in my arms"), "crack": 0.5}], light=0, sun=[-0.66, -0.5, 0.56]), chispas("#ffb060", (0, 5, 1), (6, 6, 5), 60), chispas("#8ad8ff", (0, 5, 1), (6, 6, 5), 40)], sfx=[{"type": "riser", "word": q, "gain": -4}], look_=None, **NOMOON)
c = W("I didn't just catch")
S("35_kept", c, [A("pip_socks", 0, 0, 0, "smug", faces=[(W("I kept them"), "evilGrin")], clips=[("holdUp", -40)], arms=[{"f": 0, "v": 0.42, "up": 1}, {"word": W("kept them"), "v": 0.7, "up": 1}])], cam((1.7, 3.7, 8.8), (0, 4.0, 0), (1.3, 3.9, 7.4), (0, 4.1, 0), 38), vfx=[luna([{"f": 0, "pos": HOLD, "size": R, "glow": 0.66, "crack": 0.5}], light=0, sun=[-0.66, -0.5, 0.56]), chispas("#c0a0ff", (0, 4.5, 1), (6, 5, 5), 60)], punch=[W("kept them")], sfx=[{"type": "hit", "word": W("kept them"), "gain": -2}], **NOMOON)
c = W("So I gave them")
S("36_gave", c, [A("pip_socks", 0, 0, 0, "scream", clips=[("holdUp", -40)], arms=[{"f": 0, "v": 1.25, "up": 1}])], {"fov": 50, **ks((0, (-2.6, 2.0, 9.4), (0, 4.4, 0)), ({"u": 1}, (-3.8, 1.6, 13.5), (0, 5.6, 0), "easeOutQuad")), "shake": [{**shake(2, 60, 0.7), "decay": 0.99}]},
  vfx=[poder(0, 0, "#ff7a2a", [(0, 0.9), (10, 1.3)], radius=2.4, light=4), poder(0, 0, "#3a8aff", [(6, 0.4), (16, 0.7)], radius=3.2, rocks=False, light=2), luna([{"f": 0, "pos": HOLD, "size": R, "crack": 0.5}, {"f": 34, "pos": [0, HOLD[1] + 0.8, 0], "crack": 1}], light=0, sun=[-0.88, -0.2, 0.42]), grieta(0, 0, -30, 20, color="#ffb070")], sfx=[{"type": "riser_burst", "at": 0}, {"type": "thunder", "at": 2, "gain": -4}], **NOMOON)
c = W("Eleven years of fire")
t = W("in one throw")
HV = fr(t, c) - 13      # the heave: winds up over the last thirteen frames of the shot and lets go in the next one
S("37_charge", c, [A("pip_socks", 0, 0, 0, "grittedAngry", faces=[(W("lightning in one"), "scream")], clips=[("holdUp", -40), ("heave", at_frame(HV))], arms=[{"f": 0, "v": 0.8, "up": 1}, {"word": W("lightning in one"), "v": 1.25, "up": 1}], armsColors=TRIO)], {"fov": 52, **ks((0, (7.4, 2.2, 23), (0, 6.4, 0)), ({"u": 1}, (4.6, 1.8, 16), (0, 5.6, 0), "easeInOutSine")), "shake": [{**shake(0, 80, 0.5), "decay": 0.99}]},
  vfx=[poder(0, 0, "#ff7a2a", [(0, 1.6)], radius=2.6, light=6), poder(0, 0, "#4ac8ff", [(0, 0.3), (fr(c + 5, c), 0.9)], radius=3.6, rocks=False, light=4), poder(0, 0, "#9a6aff", [(0, 0.2), (fr(c + 7, c), 1.1)], radius=4.6, rocks=False, light=4), grieta(0, 0, -30, 20, color="#ffb070"),
       tiro("fire", (-13, 5, 6), (0, 24, 1), fr(c + 3, c), 10, size=1.6, arc=3, end="burst", light=14), tiro("ice", (13, 5, 6), (1, 24, 1), fr(c + 4, c), 10, size=1.6, arc=3, end="burst", light=14),
       luna([{"f": 0, "pos": HOLD, "size": R, "crack": 0.8}, {"f": HV, "pos": HOLD, "crack": 1}, {"f": HV + 12, "pos": [0, HOLD[1] - 0.5, -3.6], "ease": "easeInOutSine"}], light=0, sun=[-0.88, -0.2, 0.42])], sfx=[{"type": "riser", "at": 0}, {"type": "extra/fire", "at": 0, "dur": 1.2}, {"type": "extra/hiss", "word": c + 5, "dur": 0.6}, {"type": "thunder", "word": c + 7, "gain": -5}], **NOMOON)
c = t
S("37_throw", c, [A("pip_socks", 0, 0, 180, "scream", clips=[("heave", -13)], arms=[{"f": 0, "v": 1.25, "up": 1}, {"f": 24, "v": 0.3, "up": 1}])], {"fov": 54, **ks((0, (5.0, 3.0, 44), (0, 14, -10)), ({"f": 8}, (4.0, 3.2, 38), (0, 20, -60), "easeOutQuad"), ({"u": 1}, (3.4, 3.4, 33), (0, 26, -90))), "shake": [shake(3, 24, 2.0)]},
  vfx=[luna([{"f": 0, "pos": [0, HOLD[1], 3.4], "size": R, "crack": 1}, {"f": 3, "pos": [0, HOLD[1] + 3, -6]}, {"f": 15, "pos": [0, 33, -112], "size": 19, "turn": 70, "ease": "easeOutQuad"}, {"f": 30, "pos": [0, 40, -120], "crack": 0.6}], light=0),
       {"type": "comet", "points": [[0, 10, 0], [0, 28, -30], [0, 34, -76], [0, 34, -104]], "start": 2, "dur": 13, "radius": 14, "turns": 1.5, "width": 0.8, "tail": 0.9, "light": 16}, grieta(0, 0, -30, 20, color="#ffb070"), onda(0, 0, "#c87a40", at=3, size=1.6, rocks=24, cracks=False),
       gigante([{"f": 0, "pos": [0, -46, -160], "scale": 1.35, "lean": 4, "head": 8, "R": [-37, 40, 20], "L": [37, 40, 20]}, {"f": 9, "R": [-34, 88, 26], "L": [34, 88, 26], "lean": -4}, {"f": 15, "pos": [0, -46, -160]}, {"f": 20, "pos": [0, -42, -168], "lean": 10}], "shock", **G0)], sfx=[{"type": "whoosh_air", "at": 0}, {"type": "hit", "at": 3}, {"type": "thunder", "at": 3, "gain": -3}], **NOMOON)
c = W("The moon went home")
S("38_home", c, [], {"fov": 52, **ks((0, (6, 20, 24), (0, 74, -130)), ({"u": 1}, (0, 20, 24), (-18, 132, -170), "easeInOutSine")), "shake": [shake(0, 18, 1.8)]},
  vfx=[luna([{"f": 0, "pos": [0, 38, -112], "size": 19, "turn": 70, "crack": 1}, {"f": 5, "pos": [0, 46, -126], "size": 19}, {"f": 34, "pos": [-40, 158, -250], "size": 21, "turn": 150, "crack": 0.4, "ease": "easeInQuad"}], light=0),
       gigante([{"f": 0, "pos": [0, -10, -156], "scale": 1.2, "lean": 0, "head": 10, "R": [-40, 78, 18], "L": [40, 78, 18]}, {"f": 5, "pos": [0, 4, -166], "lean": 12, "R": [-42, 92, 8], "L": [42, 92, 8]}, {"f": 34, "pos": [-40, 116, -290], "scale": 1.2, "lean": -4, "ease": "easeInQuad"}], "shock", legs=True, **{**G0, "hazeTop": -90}),
       {"type": "comet", "points": [[0, 40, -40], [0, 44, -112], [-14, 96, -170], [-44, 172, -260]], "start": -14, "dur": 44, "radius": 24, "turns": 2.0, "width": 0.9, "tail": 0.5, "light": 16}, {"type": "burst", "pos": [0, 42, -98], "color": "#ffd8a8", "at": 1, "count": 60, "speed": 3, "size": 2, "core": 26, "ringSize": 0.1, "light": 20}], sfx=[{"type": "hit", "at": 0}, {"type": "thunder", "at": 0, "gain": -2}], **NOMOON)
c = W("and the giant went")
S("39_with", c, [A("pip_socks", -1.6, 1, 168, "bigHappy", clips=[("lookUpAwe", -30)]), A("poppy", 1.4, 1.2, 190, "bigHappy", scale=KID, clips=[("lookUpAwe", -30), ("armsUp", W("with it"))])], cam((1.2, 1.8, 13), (-3, 14, -30), (0.8, 1.8, 11.6), (-4, 16, -30), 50),
  vfx=[luna([{"f": 0, "pos": [-90, 250, -560], "size": 84, "turn": 60}, {"f": 14, "pos": [-120, 330, -900], "size": 96, "turn": 0, "ease": "easeOutQuad"}], stamp=1, light=0, sun=[-0.2, 0.4, 0.9]), {"type": "burst", "pos": [-120, 330, -780], "color": "#ffe8ff", "at": 13, "count": 40, "speed": 6, "size": 7, "core": 60, "ringSize": 0.1, "light": 0, "life": 26}, {"type": "comet", "points": [[-20, 60, -160], [-60, 180, -400], [-90, 260, -620], [-116, 326, -860]], "start": -30, "dur": 40, "radius": 40, "turns": 2, "width": 2, "tail": 0.6, "light": 0}], sfx=[{"type": "hit", "at": 13}, {"type": "bell", "at": 14, "gain": -4}], **NOMOON)

# ================================================================== look up tonight
c = W("Look up tonight")
S("40_look", c, [], {"fov": 40, **ks((0, (0, 6, 10), (-104, 262, -900)), ({"word": W("See the dark")}, (0, 6, 10), (-110, 292, -900), "easeInOutSine"), ({"u": 1}, (-34, 92, -290), (-110, 300, -900), "easeInOutSine"))}, vfx=[luna([{"f": 0, "pos": [-110, 300, -900], "size": 150, "turn": -8}, {"f": 110, "turn": 4}], stamp=1, light=0, sun=[-0.2, 0.4, 0.9]), {"type": "nightClouds", "y": 120, "centre": [-60, -600], "r": 260}], sfx=[{"type": "bell_pop", "word": W("That's him")}], punch=[W("That's him")], **NOMOON)

# ================================================================== the new target
c = W("Now Brock wants")
S("41_wants", c, [A("brock", 0, -5.6, 0, "nervous", faces=[(W("learn how"), "awkward")], clips=[("wave", W("learn how"))])], cam((0.3, 4.1, 2.0), (0, 4.2, -9), (0.5, 4.7, 7.6), (0, 4.6, -9), 46, ease="easeInOutSine"), vfx=[polvo("#ffe8c0")], **YARD)
c = W("Easy I told him")
S("42_easy", c, [A("pip", 0, 0, 0, "smug", talk=[c, c], faces=[(c + 1, "evilGrin")], arms=[{"f": 0, "v": 0.5, "up": 0.3}, {"f": 30, "v": 0.8, "up": 0.5}])], close(0, 0, 0.9, plano="tres_cuartos", dist=9), vfx=[chispas("#ffb060", (0, 3, 1), (6, 5, 5), 40)], **YARD)
c = W("First everyone throws")
L = largo(c)
last = [A("brock", 0, 0, 0, "hollowShock", clips=[])] + fila(L - 6, {"brock": "pip"}, "bigHappy") + [A("poppy", -1.6, 14.4, 180, "bigHappy", scale=KID)]
S("43_loop", c, last, HOMBRO0, vfx=salva(L - 6, L - 8) + [chispas("#ffd8a0", (0, 4, 6), (16, 8, 16), 50)], crowds=[CLASE], sfx=[{"type": "riser", "at": 0, "gain": -6}, {"type": "whoosh_quick", "at": max(0, L - 6)}], shadow={"focus": [0, 0, 8], "extent": 46}, **YARD)

finish("narration", names=["Brock", "Goalie", "Poppy"], keys=["only catch", "lightning", "target", "always catch", "four thousand shots", "where they go", "stood up", "giant", "didn't even blink", "picked his teeth", "the moon and", "ran first", "You're the goalie", "shoes exploded", "moon stopped", "can't throw", "kept them", "one throw", "That's him", "throws something at you"], endHold=9)
