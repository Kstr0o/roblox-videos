"""The town where everyone can talk to something, and the boy who talks to doors (24/12, 56 s): a gate, thirty wolves and somebody very big outside.
Run: python make_story.py, then scripts/build-video.ts."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *
import historia_kit as H
init(__file__)
shake = lambda f0, f1, a=0.5, d=0.9: [{"f0": max(0, f0), "f1": max(0, f0) + max(2, f1 - f0), "ampDeg": [a * 0.6, a], "mode": "alt", "decay": d}]
SH = lambda x=0, z=0, e=36: {"focus": [x, 0, z], "extent": e}
kk = lambda keys: [{"f": k[0], "pos": list(k[1]), **(k[2] if len(k) > 2 else {})} for k in keys]
snd = lambda t, at=0, gain=0, **kw: {"type": t, "at": at, "gain": gain, **kw}
# the light tells the story: a calm day, a storm at the gate, gold when it opens, and lamps at dinner
dia = lambda **p: dict(set="gateTown", lookName="VALLEY_DAY", setParams=p)
TORMENTA = {"sky": {"top": "#2c3768", "horizon": "#8a86b8", "haze": "#a08ab0"}, "fog": {"color": "#6a70a0", "density": 0.0014}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.25, "radius": 0.6, "threshold": 0.98}, "ao": {"radius": 1.4, "intensity": 1}, "grade": {"saturation": 1.14, "contrast": 1.16, "lift": [-0.02, -0.02, -0.012], "gain": [0.96, 0.97, 1.06], "gamma": 0.94, "vignette": 0.12}},
            "lights": {"hemi": {"sky": "#9aa8e0", "ground": "#6a5a70", "intensity": 1.0}, "key": {"color": "#d8dcff", "intensity": 2.5, "from": [0.5, 0.7, 0.55], "shadow": True}, "fill": {"color": "#ffa860", "intensity": 0.9, "from": [-0.7, 0.2, 0.5]}}}
gris = lambda **p: dict(set="gateTown", lookName="RAIN_OVERCAST", look_=TORMENTA, setParams={"lamps": 1, **p})
oro = lambda **p: dict(set="gateTown", lookName="VALLEY_DAWN", setParams=p)
DORMIDO = {"lid": 1}
noche = lambda **p: dict(set="gateTown", lookName="VALLEY_DUSK", setParams={"feast": True, "lamps": 1, **p})
Z = -20
def porton(*keys, **kw):
    """the gate; keys = (frame, {open, dent, lean, lid, look, brow, say, smile, shake, z})"""
    ks = []
    for f, o in keys:
        o = dict(o); z = o.pop("z", 0); o["look"] = [*o.get("look", (0, 0)), 0]
        ks.append({"f": f, "pos": [0, 0, Z + z], **o})
    return {"type": "gatePal", "keys": ks, **kw}
def golpes(at, base=None, k=1.0, end=None):
    """gate keys for knocks from outside at the frames `at`"""
    b = {"lid": 0, "brow": 0.8, "dent": 0, "shake": 0, **(base or {})}; ks = [(0, b)]
    for a in at:
        ks += [(max(1, a), b), (max(1, a) + 2, {**b, "dent": k, "shake": 1, "lid": 0.7, "say": 0.5}), (a + 9, {**b, "dent": 0.15 * k, "shake": 0.3}), (a + 15, b)]
    return ks
gig = lambda *keys, **kw: {"type": "stoneGiant", "keys": kk(keys), **kw}
puerta = lambda color, trim, *keys, **kw: {"type": "gatePal", "small": True, "color": color, "trim": trim, "keys": kk(keys), **kw}
gato = lambda *keys, **kw: {"type": "fatCat", "keys": kk(keys), **kw}
lobos = lambda *keys, **kw: {"type": "wolfPack", "keys": kk(keys), **kw}
bolas = lambda pos, **kw: {"type": "lostBalls", "pos": list(pos), **kw}
cometas = lambda *keys, **kw: {"type": "kiteFlock", "keys": kk(keys), **kw}
nubes = lambda *items, **kw: {"type": "skyPuffs", "items": [{"keys": kk([(0, p, {"size": s})]), "seed": i} for i, (p, s) in enumerate(items)], "color": "#c4ccdc", "shade": "#7f8aa6", "gain": 0.3, **kw}
BANCO = nubes(((-16, 38, -52), 11), ((2, 41, -56), 13), ((18, 39, -52), 11), ((-32, 42, -60), 12), ((34, 43, -60), 12))
polvo_ = lambda at, pos=(0, 0.4, -18.4), size=4, n=22, c="#d8ccb8": {"type": "steamBurst", "pos": list(pos), "at": at, "dur": 34, "size": size, "rise": 3, "n": n, "color": c, "shade": "#9a8c7a", "opacity": 0.55}
brillo = lambda c="#ffe0a8", centre=(0, 7, -4), box_=(26, 13, 26), n=60: chispas(c, centre=centre, box_=box_, count=n)
SHIRTS = ["#d8604a", "#5a9ad0", "#e8b04a", "#7ab86a", "#c87ab0", "#f0e8d8", "#6a6ab0"]
gente = lambda n, area, facing=0, mood="calm", seed=3, **kw: {"palette": "water", "count": n, "area": area, "facing": facing, "cheer": kw.pop("cheer", 0), "mood": mood, "seed": seed, "shirts": SHIRTS, **kw}
MESA = [[x, 2.81, 4 + z] for x in (-5.6, -2.8, 0, 2.8, 5.6) for z in (-1.25, 1.25)]
platos = lambda *hops, power=1.0: {"type": "plateHop", "items": MESA, "hops": list(hops), "power": power}

# ================================================================== the hook
c = W("Something huge"); k = fr(W("knocking"), c)
S("00_knock", c, [], cam((0, 5.4, 4), (0, 9.4, Z), (0, 6.6, 0), (0, 9.8, Z), 54, shake=shake(2, 14, 0.6)), vfx=[porton(*golpes([2, k + 2], {"look": (0, -0.3)})), polvo_(3), polvo_(k + 3), BANCO], crowds=[gente(9, [-8, -15, -3, -10], 20, "panic", 3), gente(9, [3, -15, 8, -10], -20, "panic", 5)], sfx=[snd("extra/rumble", 1, 2), snd("extra/creak", 6, -2), snd("extra/rumble", k + 1, 3), snd("riser", 0, -10)], shadow=SH(0, -8, 34), **gris())
c = W("And I'm the only"); k = fr(W("the gate"), c)
S("01_only", c, [A("pip", 0.2, -6.4, 0, "nervous", clips=[("shrugOut", at_frame(4))])], cam((-1.2, 4.0, 5.4), (0, 7.4, -14), (-0.8, 3.8, 3.8), (0, 7.6, -14), 50, ease="easeInOutSine"), vfx=[porton((0, {"lid": 0.1, "brow": 0.5, "look": (0, -0.9)}), (20, {"lid": 0.1, "brow": 0.5, "look": (0, -0.9)}), (30, {"lid": 0, "brow": 0.9, "look": (0, -0.9), "say": 0.5})), BANCO], sfx=[snd("pop_b", 6, -6)], shadow=SH(0, -8, 34), **gris())

# ================================================================== what everyone talks to
c = W("Everyone here"); 
S("02_everyone", c, [A("nell", -2.3, 0, 26, "bigHappy", clips=[("holdUp", at_frame(4))]), A("baker", 2.5, -1.6, -20, "laugh", clips=[("handUpQuick", at_frame(6))])], cam((0.4, 5.0, 15), (0, 5.4, 0), (0.2, 4.8, 13.4), (0, 5.4, 0), 48), vfx=[{"type": "floatProp", "kind": "pigeon", "keys": kk([(0, (-0.7, 8.2, 0.6), {"yaw": -40, "scale": 0.7}), (50, (-0.9, 7.9, 0.6), {"yaw": -40, "scale": 0.7})])}, cometas((0, (3.4, 11, -2), {"scale": 0.8}), n=1, spread=0.5), porton((0, {"lid": 0.3, "smile": 0.7})), brillo()], sfx=[snd("bell_pop", 2, -6)], shadow=SH(0, 0, 30), **dia())
c = W("Rocco talks to")
S("03_rocco", c, [A("rocco", 0, 0, 0, "smug", clips=[("armsCrossed", -9)])], cam((0.8, 2.6, 11.4), (0, 5.2, 0), (0.5, 2.4, 10), (0, 5.4, 0), 48), vfx=[lobos((0, (-3.6, 0, -0.4)), n=2, cols=1, gap=3.4), lobos((0, (3.6, 0, -0.4)), n=2, cols=1, gap=3.4), porton((0, {"lid": 0.3})), brillo()], sfx=[snd("whoosh_short", 0, -4)], shadow=SH(0, 0, 26), **dia())
c = W("He has thirty")
S("04_thirty", c, [A("rocco", 0, 2.6, 0, "smug", clips=[("armsCrossed", -20)])], cam((0.4, 7.5, 13), (0, 4.6, 0), (0.6, 13.5, 20), (0, 3.4, -5), 50, ease="easeOutCubic"), vfx=[lobos((0, (0, 0, -1.6)), n=30, cols=6, gap=2.9), porton((0, {"lid": 0.4, "brow": 0.3}))], sfx=[snd("whoosh_air", 0, -5)], shadow=SH(0, -6, 34), **dia(flags=[]))
hud("He has thirty", "Wolves", "30", HUD_INFO, 0.7)
AZUL = ("#3a8a8a", "#2c6a70"); ROJA = ("#c8583a", "#8a3a2a"); VERDE = ("#5a9a4a", "#3f7038")
c = W("I talk to")
S("05_doors", c, [A("pip", -2.0, 0.4, 34, "awkward", clips=[("wave", at_frame(2))])], cam((0.2, 4.6, 13), (0.4, 4.5, 0), (0.2, 4.5, 11.8), (0.4, 4.5, 0), 48), vfx=[porton((0, DORMIDO)), puerta(*AZUL, (0, (2.6, 0, -0.6), {"yaw": -16, "lid": 0.4, "brow": -0.1, "look": [-0.7, 0, 0]}))], sfx=[snd("pop_soft", 4, -2)], shadow=SH(0, 0, 26), **dia())
c = W("Say hi to the doorknob"); k = fr(W("doorknob"), c)
S("05b_knob", c, [A("rocco", 0, 0, 14, "laugh", clips=[("pointYou", at_frame(0))])], cam((-0.6, 5.0, 10.4), (0, 5.0, 0), (-0.4, 5.0, 8.8), (0, 5.2, 0), 44), vfx=[lobos((0, (-3.4, 0, -2.4)), n=2, cols=1, gap=3.4), lobos((0, (3.4, 0, -2.4)), n=2, cols=1, gap=3.4), porton((0, {"lid": 0.5, "brow": -0.4, "smile": -0.6}))], sfx=[snd("whoosh_quick", 0, -3)], shadow=SH(0, 0, 26), **dia())
c = W("Everybody laughs")
S("05c_laughs", c, [A("pip", 0, 1.4, 0, "awkward", clips=[("sadSlump", at_frame(0))]), A("rocco", -3.4, -2.2, 24, "laugh", clips=[("laughHard", at_frame(0))]), A("nell", 3.4, -2.2, -24, "laugh", clips=[("laughHard", at_frame(2))])], cam((0.3, 5.2, 15.4), (0, 4.4, 0), (0.1, 4.8, 12.6), (0, 4.4, 0), 48), vfx=[porton((0, {"lid": 0.6, "brow": -0.8, "smile": -1, "look": (0, -0.8)}))], crowds=[gente(26, [-10, -13, 10, -5], 0, "cheer", 5, cheer=0.6)], sfx=[snd("extra/crowd_cheer", 0, -9)], shadow=SH(0, -2, 30), **dia())
c = W("Doors mostly"); 
S("06_complain", c, [A("pip", 0, 5.2, 180, "neutralTalk")], cam((0.3, 5.2, 16.4), (0, 4.6, 0), (-0.2, 5.0, 15), (0, 4.6, 0), 50), vfx=[porton((0, DORMIDO)), puerta(*ROJA, (0, (-4.7, 0, -1), {"yaw": 14, "lid": 0.5, "brow": -0.9, "smile": -1, "look": [0.5, 0, 0]}), seed=3, talk=[[4, 16], [26, 40]]), puerta(*AZUL, (0, (0, 0, -2.2), {"lid": 0.3, "brow": -1, "smile": -1})  , talk=[[0, 40]]), puerta(*VERDE, (0, (4.7, 0, -1), {"yaw": -14, "lid": 0.55, "brow": -0.8, "smile": -1, "look": [-0.5, 0, 0]}), talk=[[12, 30]])], sfx=[snd("extra/creak", 1, -3), snd("extra/creak", 16, -5)], shadow=SH(0, 0, 28), **dia())
c = W("Nobody ever"); e = W("they tell me")
S("07_nobody", c, [], cam((1.0, 5.2, 7.4), (0, 4.9, 0), (0.6, 5.1, 6.4), (0, 4.9, 0), 42), vfx=[porton((0, DORMIDO)), puerta(*ROJA, (0, (0, 0, 0), {"yaw": 6, "lid": 0.45, "brow": -0.7, "smile": -1, "look": [0.2, 0.1, 0]}), (22, (0, 0, 0), {"yaw": 2, "lid": 0.35, "brow": -1, "smile": -1, "look": [0.2, -0.3, 0]}), talkWords=[c, e])], sfx=[snd("extra/creak", 0, -5)], shadow=SH(0, 0, 24), **dia())
c = W("So I do")
S("08_so", c, [A("pip", -1.9, 0.8, 40, "bigHappy", clips=[("hug", at_frame(0))])], cam((-0.6, 4.4, 11), (0, 4.5, 0), (-0.3, 4.4, 10), (0, 4.5, 0), 46), vfx=[porton((0, DORMIDO)), puerta(*ROJA, (0, (1.6, 0, -0.4), {"yaw": -20, "lid": 0.2, "brow": 0.6, "smile": 0, "look": [-0.6, 0, 0]}), (12, (1.6, 0, -0.4), {"yaw": -20, "lid": 0.4, "brow": 0.7, "smile": 1, "look": [-0.6, 0, 0]}))], sfx=[snd("bell_pop", 6, -4)], shadow=SH(0, 0, 26), **dia())
c = W("Every time")
S("09_every", c, [A("pip", -7, 3.4, 60, "bigHappy", clips=[("walk", -4), ("wave", at_frame(8))], path=[{"f": 0, "pos": [-6, 3.2]}, {"f": 40, "pos": [4.2, 3.2]}])], cam((-3.6, 4.2, 15), (-3, 4.4, 0), (3.4, 4.2, 15), (3, 4.4, 0), 48), vfx=[porton((0, DORMIDO))] + [puerta(c1, c2, (0, (x, 0, -1.2), {"lid": 0.4, "brow": -0.4, "look": [-0.8, 0, 0]}), (f, (x, 0, -1.2), {"lid": 0.4, "brow": -0.4, "look": [0, 0, 0]}), (f + 7, (x, 0, -1.2), {"lid": 0.45, "brow": 0.6, "smile": 1, "look": [0.7, 0, 0]})) for x, f, (c1, c2) in ((-6.6, 1, ROJA), (-1.8, 10, AZUL), (3.0, 20, VERDE), (7.8, 30, ("#8a6ac0", "#5a4488")))], sfx=[snd("pop_soft", 4), snd("pop_soft", 13), snd("pop_soft", 23)], shadow=SH(0, 0, 32), **dia())
c = W("My cat used"); 
S("10_cat", c, [A("pip", -2.0, 0, 30, "happyArcs", clips=[("clapLoop", at_frame(0))])], cam((0, 3.8, 10.6), (0.3, 3.6, 0), (0, 3.6, 9.6), (0.3, 3.6, 0), 48), vfx=[gato((0, (2.0, 0, 0.6), {"yaw": -22, "lid": 0.5}), (30, (2.0, 0, 0.6), {"yaw": -22, "lid": 0.5, "tilt": 12})), porton((0, {"lid": 0.35, "smile": 0.8, "look": (0, -0.8)}))], sfx=[snd("pop_soft", 2, -2)], shadow=SH(0, 0, 24), **dia())
c = W("but he went"); k = fr(W("over the wall"), c)
S("11_wall", c, [A("pip", 0, -9, 180, "hollowShock", clips=[("armsUp", at_frame(14))])], cam((0.6, 4.6, 4), (0, 13, Z), (0.4, 4.2, 2), (0, 15, Z), 60), vfx=[porton((0, {"lid": 0, "brow": 0.8, "look": (0, 0.9)})), gato((0, (1.5, 16, -18.6), {"yaw": 170, "scale": 1.5, "squash": -0.15}), (10, (0.6, 22.4, -20.6), {"yaw": 180, "scale": 1.5, "squash": 0.2}), (20, (0.4, 22.2, -21), {"yaw": 0, "scale": 1.5}), (34, (0.4, 22.2, -21), {"yaw": 0, "scale": 1.5, "tilt": 10}), (42, (0, 25, -24), {"yaw": -60, "scale": 1.5, "roll": 30}), (52, (-0.4, 14, -28), {"yaw": -90, "scale": 1.5, "roll": 80}))], sfx=[snd("whoosh_air", 0, -4), snd("whoosh_air", 36, -3)], shadow=SH(0, -12, 34), **dia())

# ================================================================== the knock
c = W("Then came"); k = fr(W("knock"), c)
S("12_first", c, [], cam((0, 9, 9), (0, 10.4, Z), (0, 9, 3), (0, 10.4, Z), 52, shake=shake(k, k + 16, 0.6), ease="easeInQuad"), vfx=[porton(*golpes([k], {"lid": 0.2, "brow": 0.2}, 1.0)), polvo_(k + 1, size=5), BANCO], sfx=[snd("riser_fear", 0, -10), snd("extra/rumble", k, 4), snd("extra/creak", k + 6, -1)], shadow=SH(0, -10, 34), **gris())
c = W("Every plate in town jumped off")
k = fr(W("jumped off"), c)
S("13_plates", c, [A("gran", -2.6, -0.6, 10, "deadpan", faces=[(W("jumped off"), "hollowShock")], clips=[("startle", at_frame(k))]), A("baker", 2.7, -0.6, -10, "neutralTalk", faces=[(W("jumped off"), "scream")], clips=[("armsUp", at_frame(k + 1))])], cam((1.6, 6.0, 15), (0, 4.6, 3), (1.0, 5.6, 13.4), (0, 5.2, 3), 48, shake=shake(k - 1, k + 10, 0.5)), vfx=[platos(k - 1, power=1.7), porton((0, {"lid": 0, "brow": 0.8}))], sfx=[snd("extra/rumble", k - 2, 1), snd("extra/glass", k + 3, -8)], shadow=SH(0, 2, 28), **{**gris(feast=True)})
c = W("Rocco sent out"); k = fr(W("all thirty"), c)
S("14_sent", c, [A("rocco", -5.6, -9, 150, "angryTalk", clips=[("pointSide", at_frame(2))])], cam((-1.6, 6.2, 6), (0, 5.4, Z), (-0.8, 5.4, 3), (0, 6, Z - 6), 54), vfx=[porton((0, {"open": 0.62, "lid": 0.3, "brow": 0.6}), (50, {"open": 0.8, "lid": 0.2, "brow": 0.8})), lobos((0, (0, 0, -22), {"yaw": 180, "run": 1}), (54, (0, 0, -50), {"yaw": 180, "run": 1}), n=30, cols=4, gap=2.9), polvo_(4, (0, 0.6, -26), 7), BANCO], sfx=[snd("extra/roar", 0, -5), snd("extra/creak", 0, -4)], shadow=SH(0, -18, 44), **gris())
hud("all thirty wolves", "Wolves", "30", HUD_INFO, 0.9)
c = W("They were back"); k = fr(W("eleven"), c)
S("15_back", c, [A("rocco", -5.4, -10.5, 40, "smug", faces=[(W("eleven"), "hollowShock")])], cam((0.6, 3.6, 3), (0, 4, Z), (0.3, 3.4, 4.6), (0, 3.6, Z), 54, shake=shake(6, 26, 0.35)), vfx=[porton((0, {"open": 0.9, "lid": 0, "brow": 1})), lobos((0, (0.6, 0, -34), {"run": 1.2, "low": 0.5}), (38, (0.6, 0, 1), {"run": 1.2, "low": 0.5}), n=30, cols=4, gap=2.8), polvo_(8, (0, 0.6, -18), 7), BANCO], sfx=[snd("whoosh_air", 2, -2), snd("whoosh_air", 14, -3)], shadow=SH(0, -12, 40), **gris())
hud("eleven seconds", "Back in", "11 SEC", HUD_DANGER, 0.8)
c = W("hiding behind")
S("16_hiding", c, [A("rocco", 0, 3.6, 0, "awkward", clips=[("shrugOut", at_frame(8))])], cam((0.5, 4.6, 15), (0, 3.9, 0), (0.3, 4.4, 13.4), (0, 3.9, 0), 48), vfx=[lobos((0, (0, 0, 0.4), {"low": 1}), n=30, cols=5, gap=2.1), porton((0, {"lid": 0.55, "brow": -0.2}))], sfx=[snd("pop_b", 6, -3)], shadow=SH(0, -2, 28), **gris())
c = W("The second knock"); k = fr(W("bent"), c)
S("17_second", c, [], cam((4.4, 7.6, -5), (1.0, 9.4, Z), (3.6, 7.2, -7), (0.6, 9.4, Z), 50, shake=shake(k, k + 18, 0.6)), vfx=[porton(*golpes([k], {"lid": 0, "brow": 0.9}, 1.7), talk=[[k, k + 12]]), polvo_(k + 1, size=5), chispas("#ffb45a", centre=(0, 8, -17), box_=(10, 10, 6), count=70), BANCO], sfx=[snd("extra/rumble", k - 1, 5), snd("extra/thunder", k, -4), snd("extra/creak", k + 5, 0)], shadow=SH(0, -12, 34), **gris())
c = W("Four hundred people")
S("18_push", c, [A("rocco", -3.2, -13.4, 180, "grittedAngry", clips=[("reachForward", -9)]), A("baker", 3.2, -13.8, 180, "grittedAngry", clips=[("reachForward", -9)])], cam((2.4, 9.4, 11), (0, 5.6, Z), (1.4, 8.4, 7.6), (0, 6.4, Z), 54), vfx=[porton((0, {"lid": 0.6, "brow": -0.8, "shake": 0.5}), (60, {"lid": 0.75, "brow": -1, "shake": 0.8})), BANCO], crowds=[gente(70, [-9.5, -16, 9.5, 2], 180, "worried", 4)], sfx=[snd("extra/crowd_panic", 0, -10), snd("extra/creak", 14, -3)], shadow=SH(0, -8, 38), **gris())
hud("Four hundred people", "Pushing", "400", HUD_INFO, 1.0)
c = W("It slid back"); k = fr(W("four inches"), c)
S("19_slid", c, [A("rocco", -3.0, -16.0, 180, "grittedAngry", clips=[("reachForward", -9)]), A("baker", 3.0, -16.0, 180, "grittedAngry", clips=[("reachForward", -9)])], cam((8.4, 3.0, -8.4), (0.4, 3.4, -18), (7.8, 2.6, -8.8), (0.2, 3.2, -17.4), 50, shake=shake(k - 6, k + 14, 0.45)), vfx=[porton((0, {"lid": 0.6, "shake": 0.6}), (max(1, k - 6), {"lid": 0.6, "shake": 1}), (k + 8, {"z": 1.1, "lid": 0.8, "shake": 1})), polvo_(max(0, k - 4), (0, 0.2, -18.6), 2.4, 16), chispas("#ffb45a", centre=(0, 1, -18.4), box_=(16, 2, 2), count=70), BANCO], sfx=[snd("extra/creak", max(0, k - 6), 2), snd("extra/rumble", k - 2, -1)], shadow=SH(0, -14, 30), **gris())
hud("four inches", "Slid back", "4 INCHES", HUD_DANGER, 0.8)

# ================================================================== the question
c = W("Can you hold")
S("20_canyou", c, [A("pip", 0, -11.4, 180, "worried", clips=[("handUpQuickL", at_frame(3))])], cam((3.4, 3.4, -2.4), (0.2, 6.6, -17), (2.8, 3.2, -3.6), (0.2, 7.0, -17), 54), vfx=[porton((0, {"lid": 0.5, "brow": -0.6}), (10, {"lid": 0.15, "brow": 0.3, "look": (0, -0.9)})), BANCO], sfx=[snd("transition", 0, -10)], shadow=SH(0, -12, 30), **gris())
c = W("I've held for"); e = W("said the gate")
S("21_held", c, [], cam((0.6, 7.4, -4.4), (0, 9.8, Z), (0.4, 7.6, -6.2), (0, 9.8, Z), 50), vfx=[porton((0, {"lid": 0.35, "brow": -0.2, "look": (0, -0.8)}), (50, {"lid": 0.45, "brow": -0.4, "look": (0, -0.8)}), talkWords=[c, e]), BANCO], sfx=[snd("extra/creak", 0, -6)], shadow=SH(0, -12, 30), **gris())
hud("nine hundred years", "Holding for", "900 YEARS", HUD_MAGIC, 1.0)
c = W("And you're the first"); 
S("22_first", c, [A("pip", 0.4, -9, 24, "hollowShock", faces=[(W("who asked"), "puppyEyes")])], cam((1.8, 4.6, 0.6), (0.2, 6.2, -12), (1.4, 4.5, -0.6), (0.2, 6.3, -12), 46), vfx=[porton((0, {"lid": 0.35, "brow": 0.6, "smile": 1, "look": (0.1, -0.9)}), talkWords=[c, W("Then it bent")]), BANCO], sfx=[snd("bell_pop", 4, -8)], shadow=SH(0, -10, 30), **gris())
c = W("Then it bent"); k = fr(W("whispered"), c)
S("23_bent", c, [A("pip", 2.6, -13.6, 200, "blank", faces=[(W("whispered"), "hollowShock")])], cam((11, 5.4, -5.6), (1.2, 7, -17), (9.8, 5, -6.4), (1.4, 6.6, -16), 54, ease="easeInOutSine"), vfx=[porton((0, {"lean": 0, "lid": 0.4, "look": (0.3, -0.9)}), (k, {"lean": 17, "lid": 0.5, "look": (0.4, -1), "ease": "easeInOutSine"}), (k + 30, {"lean": 19, "lid": 0.5, "look": (0.4, -1)}), talkWords=[W("whispered"), W("Everybody move")]), BANCO], sfx=[snd("extra/creak", 0, 0), snd("extra/creak", 14, -3)], shadow=SH(0, -12, 32), **gris())
c = W("Everybody move")
S("24_move", c, [A("pip", 0, -10, 0, "angryTalk", clips=[("armsUp", at_frame(0))])], cam((-0.6, 3.4, 0.4), (0, 6, -10), (-0.4, 3.2, -0.8), (0, 6.2, -10), 50), vfx=[porton((0, {"lid": 0.25, "brow": 0.2, "look": (0, -0.6)})), BANCO], crowds=[gente(10, [-9, -7, -3.4, -3], 180, "stunned", 4), gente(10, [3.4, -7, 9, -3], 180, "stunned", 6)], sfx=[snd("whoosh_quick", 0, 0)], shadow=SH(0, -8, 30), **gris())
c = W("We have to")
S("25_open", c, [A("pip", 0, -10, 0, "nervous", clips=[("pointSide", at_frame(3))])], cam((1.4, 5.0, -2.2), (0.1, 5.4, -10), (1.1, 5.0, -3.0), (0.1, 5.4, -10), 42), vfx=[porton((0, {"lid": 0.25, "brow": 0.2, "look": (0, -0.6)}))], sfx=[snd("pop_b", 8, -5)], shadow=SH(0, -8, 26), **gris())
c = W("Stop him")
S("26_stop", c, [A("rocco", 0, 2, 0, "angryTalk", clips=[("shoutFar", at_frame(0))]), A("baker", -3.2, -1.2, 20, "scream", clips=[("cryHands", at_frame(0))]), A("gran", 3.2, -1.2, -20, "scream", clips=[("armsUp", at_frame(3))])], cam((0.6, 5.2, 14.6), (0, 4.8, 0), (0.3, 5.0, 11.6), (0, 4.9, 0), 48, shake=shake(0, 20, 0.35)), vfx=[porton((0, {"lid": 0.5}))], crowds=[gente(40, [-10, -14, 10, -4], 0, "panic", 7)], sfx=[snd("extra/crowd_panic", 0, -3)], shadow=SH(0, -3, 30), **gris())
c = W("I turned the key"); k = fr(W("the key anyway"), c)
S("27_key", c, [A("pip", 1.9, -14.2, 184, "grittedAngry", clips=[("reachForward", -9)])], cam((-5.4, 5.4, -9.6), (1.3, 4.5, -16), (-5.0, 5.2, -9.8), (1.3, 4.5, -16.2), 52), vfx=[porton((0, {"lid": 0.6, "brow": 0.4, "look": (0, -1)}), (k + 8, {"lid": 0, "brow": 0.9, "look": (0, -1)})), {"type": "bigKey", "keys": kk([(0, (0.55, 4.1, -16.8), {"roll": 0, "scale": 0.95}), (max(2, k), (0.55, 4.1, -16.8), {"roll": 0, "scale": 0.95}), (k + 8, (0.55, 4.1, -16.8), {"roll": 95, "scale": 0.95, "ease": "easeOutCubic"})])}, chispas("#ffd87a", centre=(0.5, 4.4, -17), box_=(5, 5, 3), count=50)], sfx=[snd("click", max(1, k + 5), 6), snd("extra/creak", k + 10, 0)], shadow=SH(0, -14, 26), **gris())

# ================================================================== who it was
GZ = -58
NUBES_ORO = nubes(((-12, 27, GZ + 9), 6.5), ((12, 28.5, GZ + 9), 6.5), ((-27, 34, GZ - 14), 12), ((27, 33, GZ - 12), 12), ((0, 27, GZ - 16), 9), color="#fff0dc", shade="#d8a88a")
c = W("He was taller"); k = fr(W("the clouds"), c)
S("28_taller", c, [A("pip", -0.6, -32, 180, "blank", clips=[("lookUpAwe", at_frame(3))])], cam((1.6, 3.0, -20), (0, 5, GZ), (1.8, 2.6, -21.5), (0, 33.5, GZ), 62, ease="easeInOutSine"), vfx=[gig((0, (0, 0, GZ), {"brow": 0.3, "look": [0, -0.7, 0], "nod": 14})), NUBES_ORO, brillo("#ffe0a8", (0, 12, -40), (40, 26, 26), 80)], sfx=[snd("extra/rumble", 2, -3), snd("riser", 0, -9)], shadow=SH(0, -48, 60), **oro())
c = W("the clouds")
S("29_stone", c, [], cam((9, 34, GZ + 25), (0, 36.6, GZ), (6, 35, GZ + 21), (0, 37, GZ), 50), vfx=[gig((0, (0, 0, GZ), {"brow": -0.2, "look": [0.2, 0, 0], "turn": -8}), (20, (0, 0, GZ), {"brow": -0.2, "look": [0.2, 0, 0], "turn": -8}), (30, (0, 0, GZ), {"brow": 0.6, "look": [0.4, -0.5, 0], "turn": 6, "nod": 12})), NUBES_ORO], sfx=[snd("extra/rumble", 4, -6)], shadow=SH(0, GZ, 60), **oro())
ABAJO = {"kneel": 1, "lean": 40, "nod": 4, "brow": 0.6, "look": [0.2, -0.6, 0]}; MANO = [3.5, 3.0, 18]; MX, MY, MZ = MANO[0], MANO[1] + 1.1, GZ + MANO[2]
c = W("He got down"); k = fr(W("one knee"), c)
S("30_knee", c, [A("pip", -5, -30, 190, "nervous", clips=[("lookUpAwe", at_frame(0))])], cam((-17, 6.4, -27.5), (0, 18, GZ + 4), (-16, 5.8, -28), (3.4, 14, GZ + 8), 66, shake=shake(k, k + 14, 0.55)), vfx=[gig((0, (0, 0, GZ), {"brow": 0.4, "look": [0, -0.6, 0], "handR": [11, 14, 4], "kneel": 0, "lean": 4}), (max(3, k), (0, 0, GZ), {**ABAJO, "handR": [8, 5, 14], "ease": "easeInQuad"}), (k + 30, (0, 0, GZ), {**ABAJO, "handR": [5, 3.2, 17]})), polvo_(max(0, k - 1), (3, 1, GZ + 4), 11, 30, "#e8d0a8"), brillo("#ffe0a8", (0, 10, -44), (36, 20, 26), 60)], sfx=[snd("extra/rumble", max(0, k - 2), 4)], shadow=SH(0, -46, 56), **oro())
c = W("and he opened"); k = fr(W("his hand"), c)
S("31_hand", c, [A("pip", MX - 3.4, MZ + 7.4, 180, "hollowShock")], cam((MX - 5, 10.6, MZ + 17), (MX, 4.6, MZ), (MX - 4, 10.4, MZ + 14.5), (MX, 4.4, MZ), 48), vfx=[gig((0, (0, 0, GZ), {**ABAJO, "handR": MANO, "palmR": 0.15}), (max(1, k - 4), (0, 0, GZ), {**ABAJO, "handR": MANO, "palmR": 0.15}), (k + 14, (0, 0, GZ), {**ABAJO, "handR": MANO, "palmR": 1, "ease": "easeOutCubic"})), {**bolas((MX, MY, MZ), r=2.5, n=90)}, brillo("#ffe8b0", (MX, 7, MZ), (12, 9, 12), 60)], sfx=[snd("extra/rumble", 0, -6), snd("bell", k + 4, -6)], shadow=SH(0, MZ, 36), **oro())
c = W("Two hundred lost"); 
S("32_balls", c, [A("pip", -3.0, MZ + 9, 200, "starStruck", clips=[("armsUp", at_frame(3))])], cam((-5, 5.4, MZ + 21), (MX - 2, 4.6, MZ), (-4.4, 4.8, MZ + 19), (MX - 2, 4.2, MZ + 2), 50), vfx=[gig((0, (0, 0, GZ), {**ABAJO, "handR": MANO, "palmR": 1, "smile": 1})), bolas((MX, MY + 0.4, MZ), r=3.4, n=200, spill=1, drop=MY + 0.4), brillo("#ffe8b0", (0, 7, MZ), (18, 10, 14), 50)], sfx=[snd("extra/pop", 4, -4), snd("pop_soft", 10), snd("pop_b", 15, -4), snd("pop_soft", 21), snd("pop_c", 27)], shadow=SH(0, MZ + 4, 40), **oro())
hud("Two hundred lost", "Lost balls", "200", HUD_OK, 0.9)
c = W("Nine kites")
S("33_kites", c, [A("nell", -2.0, -26, 160, "laugh", clips=[("jumpJoy", at_frame(0))]), A("pip", 1.8, -26, 200, "laugh", clips=[("armsUp", at_frame(0))])], cam((0.4, 3.4, -12), (0, 9.6, -30), (0.2, 3.2, -13), (0, 11.4, -30), 56), vfx=[cometas((0, (0, 9, -33)), (30, (0, 14.5, -33)), n=9, spread=7), gig((0, (0, 0, GZ), {**ABAJO, "smile": 1, "handR": MANO, "palmR": 1}))], sfx=[snd("whoosh_air", 0, -2)], shadow=SH(0, -30, 44), **oro())
hud("Nine kites", "Kites", "9", HUD_OK, 0.7)
c = W("One very fat"); k = fr(W("fat cat"), c)
S("34_cat", c, [], cam((MX - 1.4, 7.4, MZ + 9), (MX, 5.9, MZ), (MX - 1.1, 7.0, MZ + 8), (MX, 6.1, MZ), 46), vfx=[gig((0, (0, 0, GZ), {**ABAJO, "handR": MANO, "palmR": 1})), gato((0, (MX, MY + 0.05, MZ), {"scale": 1.5, "lid": 0.95, "yaw": -8}), (k, (MX, MY + 0.05, MZ), {"scale": 1.5, "lid": 0.95, "yaw": -8}), (k + 5, (MX, MY + 0.05, MZ), {"scale": 1.5, "lid": 0.35, "yaw": -8, "tilt": 10}))], sfx=[snd("pop_b", k, 0)], shadow=SH(MX, MZ, 24), **oro())
c = W("He wasn't breaking")
S("35_wasnt", c, [A("pip", -1.7, -27, 24, "awkward", faces=[(W("breaking in"), "bigHappy")]), A("rocco", 1.9, -27.6, -16, "hollowShock", clips=[("facepalm", at_frame(12))])], cam((-0.4, 4.6, -13), (0, 7, -30), (-0.2, 4.4, -14.4), (0, 7.4, -30), 52), vfx=[gig((0, (0, 0, GZ), {**ABAJO, "handR": MANO, "palmR": 1, "smile": 1}))], sfx=[snd("transition", 0, -10)], shadow=SH(0, -30, 40), **oro())
c = W("He was bringing"); 
S("36_bringing", c, [A("pip", -1.0, MZ + 8.6, 180, "crying", clips=[("hugOpen", at_frame(2))])], cam((-6.4, 4.8, MZ + 21), (1, 8.0, MZ), (-5.8, 4.6, MZ + 19.6), (0.6, 9.0, MZ), 56), vfx=[gig((0, (0, 0, GZ), {**ABAJO, "handR": MANO, "palmR": 1, "smile": 1}), (30, (0, 0, GZ), {**ABAJO, "handR": MANO, "palmR": 1, "smile": 1, "lid": 0.5})), gato((0, (MX, MY + 0.05, MZ), {"scale": 1.4, "yaw": 0}), (8, (MX, MY + 0.05, MZ), {"scale": 1.4, "yaw": -30}), (20, (0.4, 8.6, MZ + 4), {"scale": 1.4, "yaw": -30, "squash": -0.15}), (30, (-0.9, 5.4, MZ + 6.8), {"scale": 1.4, "yaw": -10, "squash": 0.2})), cometas((0, (2, 17, -44)), n=9, spread=9), brillo("#ffe8b0", (0, 8, MZ), (20, 12, 16), 70)], sfx=[snd("extra/crowd_cheer", 8, -6), snd("bell_pop", 22, -4)], shadow=SH(0, MZ, 44), **oro())

# ================================================================== what the gate said
c = W("You want to know")
S("37_told", c, [A("pip", 0, -7, 0, "smug", clips=[("shrugOut", at_frame(6))])], cam((-1.2, 4.6, 3.4), (0, 7, -12), (-0.8, 4.4, 2.0), (0, 7.2, -12), 48), vfx=[porton((0, {"lid": 0.35, "smile": 0.8, "look": (0, -0.8)})), brillo()], sfx=[snd("pop_soft", 4)], shadow=SH(0, -8, 30), **oro())
c = W("Monsters don't"); e = W("Now he comes"); k = fr(W("don't knock"), c)
S("38_monsters", c, [], cam((0.4, 7.6, -1.6), (0, 10, Z), (0.1, 8.0, -4), (0, 10, Z), 52), vfx=[porton((0, {"lid": 0.3, "brow": 0.2, "smile": 0.4, "look": (0, -0.3)}), (k, {"lid": 0.3, "brow": 0.2, "smile": 0.4, "look": (0, -0.3)}), (k + 8, {"lid": 0.45, "brow": 0.6, "smile": 1, "look": (0, -0.3)}), talkWords=[c, e])], sfx=[snd("extra/creak", 0, -5), snd("bell", k + 4, -5)], shadow=SH(0, -12, 30), **oro())

# ================================================================== every Friday
CENA = {"look": [0, -0.9, 0], "smile": 1, "brow": 0.4, "nod": 14}
GC = (0, 5, -37)
c = W("Now he comes"); k = fr(W("every Friday"), c)
S("39_dinner", c, [A("pip", -3.2, -1.0, 12, "laugh", clips=[("cheerLoop", at_frame(4))]), A("gran", 0, -1.2, 0, "bigHappy", clips=[("clapLoop", at_frame(0))]), A("nell", 3.2, -1.0, -12, "happyArcs", clips=[("wave", at_frame(4))])], cam((1.6, 5.8, 21), (0, 13.6, -8), (1.0, 5.4, 19), (0, 14.4, -8), 62, ease="easeInOutSine"), vfx=[porton((0, {"lid": 0.35, "smile": 0.9})), gig((0, GC, {**CENA, "handL": [-8.6, 19.4, 13.4], "handR": [8.6, 19.4, 13.4]}), (40, GC, {**CENA, "tilt": 6, "handL": [-8.6, 19.4, 13.4], "handR": [8.6, 19.4, 13.4]})), platos(), brillo("#ffd08a", (0, 7, 0), (26, 13, 22), 80)], sfx=[snd("extra/crowd_cheer", 0, -9)], shadow=SH(0, -4, 44), **noche(flags=[]))
hud("every Friday", "Dinner", "FRIDAY 6 PM", HUD_OK, 0.9)
c = W("Rocco hides"); 
S("40_hides", c, [A("rocco", 0, -3.2, 0, "nervous", clips=[("peekLow", at_frame(0))])], cam((0.6, 4.4, 9.4), (0, 3.8, 0), (0.3, 4.2, 8.2), (0, 3.8, 0), 48), vfx=[lobos((0, (0, 0, 0.4), {"low": 0}), n=5, cols=5, gap=2.2), porton((0, {"lid": 0.5, "smile": 0.5}))], sfx=[snd("pop_b", 4, -3)], shadow=SH(0, 0, 26), **noche(feast=False))
c = W("Say hi to the giant")
S("41_giant", c, [A("pip", 2.0, -2, -22, "smug", clips=[("pointUp", at_frame(4))]), A("rocco", -2.0, -2, 14, "hollowShock", clips=[("shrugOut", at_frame(14))])], cam((0.4, 3.2, 12.4), (0, 9.6, -6), (0.2, 3.0, 11.2), (0, 10.4, -6), 64), vfx=[porton((0, {"lid": 0.4, "smile": 1, "look": (0, -0.8)})), gig((0, GC, {**CENA, "tilt": 0, "handL": [-8.6, 19.4, 13.4], "handR": [8.6, 19.4, 13.4]}), (10, GC, {**CENA, "tilt": 0, "handL": [-8.6, 19.4, 13.4], "handR": [8.6, 19.4, 13.4]}), (20, GC, {**CENA, "tilt": 10, "handL": [-8.6, 19.4, 13.4], "handR": [11, 31, 14], "palmR": 0.6}), (34, GC, {**CENA, "tilt": -4, "handL": [-8.6, 19.4, 13.4], "handR": [7.5, 32, 14], "palmR": 0.6}), (48, GC, {**CENA, "tilt": 8, "handL": [-8.6, 19.4, 13.4], "handR": [11, 31, 14], "palmR": 0.6})), brillo("#ffd08a", (0, 7, -4), (22, 13, 16), 60)], sfx=[snd("bell_pop", 10, -3)], shadow=SH(0, -6, 38), **noche(flags=[], feast=False))
c = W("And at six"); k = fr(W("six o'clock"), c)
S("42_six", c, [A("pip", -3.2, -1.0, 12, "smug"), A("gran", 0, -1.2, 0, "deadpan"), A("nell", 3.2, -1.0, -12, "smug")], cam((-1.4, 5.4, 14.6), (0, 4.8, 2), (-0.9, 5.2, 13.4), (0, 4.8, 2), 48), vfx=[porton((0, {"lid": 0.35, "smile": 0.8})), platos(), brillo("#ffd08a", (0, 7, 0), (26, 13, 22), 60)], sfx=[snd("clock_tick", 0, -4)], shadow=SH(0, 0, 28), **noche())
c = W("something huge knocks"); k = fr(W("knocks on our"), c)
S("43_knocks", c, [A("pip", -3.2, -1.0, 12, "smug", faces=[(W("knocks on our"), "laugh")], clips=[("armsUp", at_frame(k + 4))]), A("gran", 0, -1.2, 0, "deadpan"), A("nell", 3.2, -1.0, -12, "laugh", clips=[("armsUp", at_frame(k + 6))])], cam((0.8, 5.8, 15), (0, 6, 0), (0, 6.6, 12), (0, 9.0, -10), 54, shake=shake(k, k + 14, 0.5)), vfx=[platos(k, k + 22, power=2), porton(*golpes([k, k + 22], {"lid": 0.4, "smile": 0.8, "brow": 0.4}, 0.8)), polvo_(k + 1, (0, 0.4, -18), 4, 12)], sfx=[snd("extra/rumble", k - 1, 3), snd("extra/glass", k + 6, -10), snd("extra/rumble", k + 21, 2)], shadow=SH(0, 0, 32), **noche())

finish("narration", names=["Rocco"], keys=["huge", "talk to the gate", "thirty", "to doors", "doorknob", "thank you", "over the wall", "first knock", "eleven seconds", "second knock", "Four hundred", "four inches", "nine hundred years", "first one who asked", "open it", "Stop him", "the key", "the clouds", "his hand", "fat cat", "everything back", "Monsters don't", "every Friday", "to the giant", "knocks on our gate"], endHold=9)
