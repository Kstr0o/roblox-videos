"""The school where you float when your person walks in (24/12, 55 s): a heavy backpack, a dance, and a pair of boots full of rocks.
Run: python make_story.py, then scripts/build-video.ts."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *
import historia_kit as H
init(__file__)
CAST = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cast.json"), encoding="utf-8"))
shake = lambda f0, f1, a=0.5, d=0.9: {"f0": max(0, f0), "f1": max(0, f0) + max(2, f1 - f0), "ampDeg": [a * 0.6, a], "mode": "alt", "decay": d}
SH = lambda x=0, z=0, e=36: {"focus": [x, 0, z], "extent": e}
kk = lambda keys: [{"f": k[0], "pos": list(k[1]), **(k[2] if len(k) > 2 else {})} for k in keys]
FIESTA = {"lights": {"hemi": {"sky": "#c8a8f8", "ground": "#a0608a", "intensity": 1.5}, "key": {"color": "#ffd8c0", "intensity": 2.5, "from": [0.35, 0.75, 0.6], "shadow": True}, "fill": {"color": "#5ad0f0", "intensity": 0.9, "from": [-0.7, 0.3, 0.2]}}}
CIELO = {"lights": {"hemi": {"sky": "#e8c0e0", "ground": "#d09a8a", "intensity": 1.5}, "key": {"color": "#ffc890", "intensity": 3.0, "from": [-0.55, 0.5, 0.6], "shadow": True}, "fill": {"color": "#a890ff", "intensity": 0.8, "from": [0.6, 0.35, -0.5]}}}
baile = lambda **p: dict(set="danceHall", lookName="VALLEY_DUSK", look_=FIESTA, setParams=p)
cielo = lambda look="VALLEY_DUSK", **p: dict(set="skyTown", lookName=look, setParams=p, **({"look_": CIELO} if look == "VALLEY_DUSK" else {}))
pasillo = lambda **p: dict(set="floatHall", lookName="INSIDE_WARM", setParams=p)
def flota(who, *keys, face="neutralTalk", faces=(), clips=(), **kw):
    """somebody in the air: keys = (frame, centre [x, y, z], {rx, ry, rz}); y 3 = standing on the floor"""
    return {"type": "flyer", "def": CAST[who], "keys": kk(keys), "faces": [{"f": 0, "v": face}] + [{"f": f, "v": v} for f, v in faces], "clips": [{"clip": c, "at": a} for c, a in clips], **kw}
prop = lambda kind, *keys, **kw: {"type": "floatProp", "kind": kind, "keys": kk(keys), **kw}
mochila = lambda x=0, z=0, yaw=0, **kw: prop("backpack", (0, (x, 0, z), {"yaw": yaw}), **kw)
botas = lambda x=0, z=0, yaw=0: prop("boots", (0, (x, 0, z), {"yaw": yaw, "scale": 1.22}), gap=0.43, full=False, tall=0.62)
nubes = lambda *items, **kw: {"type": "skyPuffs", "items": [{"keys": kk(k), "seed": i} for i, k in enumerate(items)], "color": "#ffe4dc", "shade": "#c88aa8", "gain": 0.45, **kw}
brillo = lambda c="#ffe0a8", centre=(0, 8, 0), box_=(26, 14, 24), n=70: chispas(c, centre=centre, box_=box_, count=n)
SHIRTS = ["#e8608a", "#5ad0e8", "#a07aff", "#ff8a4a", "#7ee08a", "#f4f0ff", "#4a5ab8"]
gente = lambda n, area, facing=0, mood="calm", seed=3, **kw: {"palette": "water", "count": n, "area": area, "facing": facing, "cheer": kw.pop("cheer", 0), "mood": mood, "seed": seed, "shirts": SHIRTS, **kw}
snd = lambda t, at=0, gain=0, **kw: {"type": t, "at": at, "gain": gain, **kw}
FONDO = [gente(16, [-15, -14, -5, -6], 10, "cheer", 3), gente(16, [5, -14, 15, -6], -10, "cheer", 5)]

# ================================================================== the hook
c = W("My feet just"); k = fr(W("left the ground"), c)
S("00_feet", c, [], cam((2.4, 1.6, 8.6), (0, 1.6, 0), (2.0, 1.4, 7.6), (0, 3.0, 0), 46, ease="easeInOutSine"), vfx=[flota("pip", (0, (0, 3, 0)), (k, (0, 3, 0)), (k + 26, (0, 5.4, 0), {"rz": 5, "ease": "easeInOutSine"}), wind=0.3, face="hollowShock"), brillo()], sfx=[snd("riser", 0, -8), snd("pop_soft", k, 0)], crowds=FONDO, shadow=SH(0, 0, 26), **baile())
c = W("in front of the whole")
S("01_front", c, [], cam((-1.4, 4.4, 14), (0, 7.2, 0), (-0.8, 3.8, 12.4), (0, 8.4, 0), 52), vfx=[flota("pip", (0, (0, 6.4, 0), {"rz": -5}), (44, (0, 9.6, 0), {"rz": 6}), face="scream", clips=[("armsUp", -6)], wind=0.6), brillo()], sfx=[snd("extra/crowd_panic", 0, -10)], crowds=[gente(20, [-15, -14, -4, -4], 12, "panic", 3), gente(20, [4, -14, 15, -4], -12, "panic", 5)], shadow=SH(0, 0, 36), **baile())
c = W("And I don't know")
S("02_who", c, [], cam((0.4, 11.2, 7.4), (0, 11.4, 0), (0.2, 11.4, 6.2), (0, 11.6, 0), 42), vfx=[flota("pip", (0, (0, 10.4, 0), {"rz": 4}), (45, (0, 10.9, 0), {"rz": -5}), face="nervous", faces=[(20, "hollowShock")], wind=0.4), brillo("#ffe0a8", (0, 11, 0))], shadow=SH(0, 0, 26), **baile())

# ================================================================== the rule
c = W("At my school"); k = fr(W("when your person"), c)
S("03_school", c, [A("crush", -3, -14, 20, "bigHappy", clips=[("walk", -4)], path=[{"f": 0, "pos": [-3, -16]}, {"f": 64, "pos": [-2.4, -4]}])], cam((1.8, 3.4, 15), (0.6, 5.0, 0), (1.2, 3.2, 13), (0.8, 6.4, 0), 50, ease="easeInOutSine"), vfx=[flota("kid", (0, (2, 3, 1), {"ry": -160}), (k, (2, 3, 1), {"ry": -160}), (k + 26, (2, 7.6, 1), {"ry": -20, "rz": -8, "ease": "easeOutCubic"}), face="inLove", clips=[("shyBehind", -6)], wind=0.3)], sfx=[snd("bell", 0, -10), snd("bell_pop", k, -4)], crowds=[gente(8, [-7, -30, 7, -18], 0, "cheer", 6)], shadow=SH(0, 0, 34), **pasillo())
c = W("You can't hide it")
S("04_hide", c, [], cam((0.6, 2.8, 9), (0, 8.8, 0), (0.4, 2.8, 8.2), (0, 9.4, 0), 54), vfx=[flota("kid", (0, (0, 8.4, 0), {"rz": 10}), (24, (0, 9.6, 0), {"rz": -6}), face="blushing", clips=[("facepalm", -6)], wind=0.4)], sfx=[snd("pop_soft", 0, -2)], shadow=SH(0, 0, 24), **pasillo())
c = W("The principal floated")
S("05_principal", c, [A("dentist", -3.6, 0.6, 60, "blushing", clips=[("wave", -4)])], cam((3.4, 4.6, 14), (-0.6, 6.0, 0), (2.8, 4.4, 12.6), (-0.6, 6.6, 0), 50), vfx=[flota("principal", (0, (0.6, 4.6, 0), {"rx": -60}), (16, (0.6, 8.6, 0.4), {"rx": -30, "rz": 6, "ease": "easeOutCubic"}), (50, (0.6, 9.2, 0.4), {"rx": -24, "rz": -5}), face="inLove", wind=0.3)], sfx=[snd("bell_pop", 4, -4)], shadow=SH(0, 0, 26), set="dentist", lookName="INSIDE_WARM")
c = W("I never did")
S("06_never", c, [A("pip", 0, 0, 0, "deadpan", clips=[("armsCrossed", -20)])], cam((1.4, 4.0, 12.5), (0, 5.4, 0), (1.0, 4.0, 11.4), (0, 5.4, 0), 50), vfx=[mochila(), flota("ava", (0, (-4.4, 8.6, -3), {"rz": 8}), (60, (-4.4, 9.2, -3), {"rz": -6}), face="inLove", wind=0.3), flota("tess", (0, (4.2, 9.2, -5), {"rz": -8}), (60, (4.2, 8.7, -5), {"rz": 6}), face="inLove", wind=0.3)], shadow=SH(0, 0, 26), **pasillo())
c = W("Not one inch")
S("07_inch", c, [A("pip", 0, 0, 0, "blank")], cam((2.2, 1.0, 9.0), (0, 3.0, 0), (1.8, 0.8, 8.0), (0, 2.9, 0), 50), vfx=[mochila(), brillo("#fff0d0", (0, 2, 0), (10, 5, 8), 24)], sfx=[snd("clap_mitten", 18, -2)], shadow=SH(0, 0, 16), **pasillo())
hud("Not one inch", "Six years", "0 INCHES", HUD_DANGER, 1.1)

# ================================================================== June and the backpack
c = W("Maybe you're just heavy")
S("08_heavy", c, [A("june", -1.9, 0, 16, "smug", talk=[c, c + 3], clips=[("shrugOut", at_frame(4))]), A("pip", 1.9, 0, -16, "deadpan")], cam((0.4, 4.4, 14), (0, 4.4, 0), (0.3, 4.4, 13), (0, 4.4, 0), 44), vfx=[botas(-1.9, 0, 16), mochila(1.9, 0, -16)], shadow=SH(0, 0, 24), **pasillo())
c = W("said June my best")
S("09_june", c, [A("june", 0, 0, 0, "bigHappy", faces=[(W("best friend"), "worried")])], cam((-0.8, 4.8, 7.6), (0, 4.4, 0), (-0.5, 4.8, 6.8), (0, 4.4, 0), 42), shadow=SH(0, 0, 18), **pasillo())
c = W("My backpack was")
S("10_was", c, [A("pip", 0, 0, 180, "deadpan", clips=[("walk", -4)])], cam((3.2, 4.0, 8.4), (0, 3.2, 0), (2.4, 3.6, 7.0), (0, 3.2, 0), 44), vfx=[mochila(0, 0, 180)], sfx=[snd("extra/creak", 2, 0)], shadow=SH(0, 0, 18), **pasillo())
c = W("Forty pounds")
S("11_forty", c, [A("pip", -1.4, 0, 150, "grittedAngry", clips=[("runLeaning", -4)]), A("june", 2.0, -2.6, -20, "nervous")], cam((3.0, 4.6, 12.4), (0, 4.2, 0), (2.4, 4.4, 11.2), (0, 4.2, 0), 46), vfx=[mochila(-1.4, 0, 150)], sfx=[snd("extra/creak", 14, 0)], shadow=SH(0, 0, 22), **pasillo())
hud("Forty pounds", "Backpack", "40 LB", HUD_INFO, 1.2)
c = W("I blamed math")
S("12_math", c, [A("pip", 0, 0, 0, "deadpan", clips=[("shrugOut", at_frame(3))])], cam((0.6, 4.4, 9.4), (0, 4.4, 0), (0.4, 4.4, 8.6), (0, 4.4, 0), 44), vfx=[mochila()], sfx=[snd("pop_b", 4, -2)], shadow=SH(0, 0, 18), **pasillo())
c = W("June was moving")
S("13_moving", c, [A("june", -1.6, 2.4, 14, "worried", clips=[("carry", -9)])], cam((-4, 5.4, 20), (1.6, 4.8, 0), (-3, 4.8, 17), (1.4, 4.6, 0), 50), vfx=[botas(-1.6, 2.4, 14), {"type": "props", "items": [{"shape": "box", "pos": [-1.2, 3.3, 3.9], "size": [2, 1.7, 1.6], "color": "#c89a64", "rotY": 14}]}], sfx=[snd("transition", 0, -8)], shadow=SH(0, 0, 40), set="moveStreet", lookName="VALLEY_DAWN")
c = W("So Friday's dance")
S("14_friday", c, [A("pip", -1.9, 1, 14, "bigHappy", clips=[("wave", -6)]), A("june", 1.9, 1, -14, "bigHappy", clips=[("wave", -2)])], cam((0, 8, 26), (0, 8.6, -10), (0, 5.4, 16), (0, 6, -4), 54, ease="easeInOutSine"), vfx=[botas(1.9, 1, -14), brillo()], sfx=[snd("extra/crowd_cheer", 0, -10)], crowds=FONDO, shadow=SH(0, -2, 44), **baile())
c = W("And nobody brings")
S("15_nobody", c, [A("pip", 0, 0, 0, "smug", clips=[("heroStance", -2)])], cam((1.6, 3.4, 11), (0, 4.4, 0), (1.0, 3.8, 9.6), (0, 4.4, 0), 46), vfx=[prop("backpack", (0, (0, 0, 0)), (20, (0, 0, 0)), (28, (2.6, -1.8, -0.4), {"roll": -30, "ease": "easeInQuad"})), brillo()], sfx=[snd("hit", 28, -2)], crowds=FONDO, shadow=SH(0, 0, 24), **baile())

# ================================================================== who is it
c = W("Ava waved at me")
S("16_ava", c, [A("ava", 0, 0, 0, "bigHappy", clips=[("wave", -4)])], cam((-1.0, 4.6, 9.8), (0, 4.6, 0), (-0.7, 4.6, 9), (0, 4.6, 0), 44), vfx=[brillo()], crowds=FONDO, shadow=SH(0, 0, 20), **baile())
c = W("Nothing")
S("17_no1", c, [A("pip", 0, 0, 0, "blank", clips=[("rest", -5)])], cam((-1.6, 0.9, 8.6), (0, 3.0, 0), (-1.4, 0.8, 8.0), (0, 3.0, 0), 50), sfx=[snd("pop_soft", 1, -2)], crowds=FONDO, shadow=SH(0, 0, 16), **baile())
c = W("Tess smiled at me")
S("18_tess", c, [A("tess", 0, 0, 0, "laugh", clips=[("handUpQuick", -2)])], cam((1.0, 4.6, 9.8), (0, 4.6, 0), (0.7, 4.6, 9), (0, 4.6, 0), 44), vfx=[brillo()], crowds=FONDO, shadow=SH(0, 0, 20), **baile())
c = W("Nothing", 1)
S("19_no2", c, [A("pip", 0, 0, 0, "deadpan", clips=[("lookHands", -5)])], cam((-0.4, 4.4, 7.4), (0, 4.4, 0), (-0.3, 4.4, 7), (0, 4.4, 0), 44), sfx=[snd("pop_soft", 1, -2)], crowds=FONDO, shadow=SH(0, 0, 16), **baile())

# ================================================================== up
c = W("Then the doors"); k = fr(W("and I went up"), c)
S("20_doors", c, [A("pip", 0, 0, 180, "blank")], cam((2.4, 4.6, 10), (0, 5.6, -14), (2.0, 4.4, 8.8), (0, 5.8, -14), 50), vfx=[{"type": "backlight", "pos": [0, 6, -20], "size": 16, "color": "#ffe2a8"}, brillo("#ffe8b8", (0, 5, -10), (14, 10, 14), 60)], sfx=[snd("extra/creak", 0, 0), snd("riser_burst", 4, -4)], crowds=[gente(12, [-15, -14, -6, -7], 60, "calm", 3), gente(12, [6, -14, 15, -7], -60, "calm", 5)], shadow=SH(0, -4, 36), **baile(doors=1))
c = W("and I went up")
S("21_cork", c, [], {"fov": 56, "keys": [{"f": 0, "pos": [1.6, 2.2, 10], "target": [0, 4, 0]}, {"f": 12, "pos": [1.6, 2.2, 9], "target": [0, 9, 0]}, {"u": 1, "pos": [1.6, 2.2, 8.6], "target": [0, 15, 0]}], "shake": [shake(4, 24, 0.4)]}, vfx=[flota("pip", (0, (0, 3, 0)), (4, (0, 2.7, 0)), (26, (0, 13, 0), {"rz": 10, "ease": "easeOutQuad"}), (34, (0, 14.4, 0), {"rz": 14}), face="scream", clips=[("armsUp", -6)], wind=1, trail={"color": "#ffd8a0", "length": 12, "width": 1.6}), brillo()], sfx=[snd("extra/pop", 4, 3), snd("whoosh_air", 4, 2)], crowds=FONDO, shadow=SH(0, 0, 30), **baile(doors=1))
c = W("Through the balloons")
S("22_balloons", c, [], cam((3.4, 13.2, 8.2), (0, 14.6, 0), (3.0, 13.6, 7.6), (0, 16.4, 0), 56, [shake(6, 18, 0.5)]), vfx=[{"type": "popRise", "pos": [0, 16, 0], "at": 7, "n": 30, "radius": 3.6}, flota("pip", (0, (0, 9.4, 0)), (24, (0, 17.6, 0), {"rz": 12}), face="scream", clips=[("armsUp", -6)], wind=1)], sfx=[snd("extra/pop", 6, 2), snd("extra/pop", 10, 0), snd("extra/pop", 13, 2)], shadow=SH(0, 0, 30), **baile(doors=1))
c = W("Through the skylight")
S("23_skylight", c, [], cam((7, 27.5, 15), (0, 21, 0), (6.4, 28.5, 14), (0, 25, 0), 56, [shake(4, 18, 0.6)]), vfx=[flota("pip", (0, (0, 15, 0)), (5, (0, 18.6, 0)), (21, (0, 28.4, 0), {"rz": -10}), face="scream", clips=[("armsUp", -6)], wind=1), {"type": "glassBurst", "hole": False, "items": [{"pos": [x, 19.6, z], "dir": [x * 0.1, 1, z * 0.1], "at": 5, "w": 5, "h": 5, "power": 0.55} for x, z in ((-2.5, -2.5), (2.5, -2.5), (-2.5, 2.5), (2.5, 2.5))], "n": 40, "floor": 0}, brillo("#ffe0a8", (0, 24, 0), (16, 10, 16), 60)], sfx=[snd("extra/glass", 4, 3), snd("hit", 4, 0)], shadow=SH(0, 0, 44), **baile(broken=True, doors=1))
c = W("Nine hundred feet")
S("24_feet", c, [], {"fov": 60, "keys": [{"f": 0, "pos": [3, 26, 14], "target": [0, 17, 0]}, {"u": 1, "pos": [6, 82, 15], "target": [0, 68, 0], "ease": "linear"}], "shake": [shake(0, 40, 0.3, 0.995)]}, vfx=[flota("pip", (0, (0, 16, 0)), (37, (0, 71, 0), {"rz": 20, "ease": "linear"}), face="scream", clips=[("armsUp", -6)], wind=1, trail={"color": "#c8a070", "length": 7, "width": 1.0}), nubes([(0, (-16, 44, -14), {"size": 6})], [(0, (15, 52, -10), {"size": 7})], [(0, (-13, 62, 6), {"size": 5})], [(0, (16, 34, 8), {"size": 4})])], sfx=[snd("whoosh_air", 0, 3), snd("whoosh_quick", 12, 0)], shadow=SH(0, 0, 80), **cielo())
hud("Nine hundred feet", "Altitude", "900 FT", HUD_MAGIC, 1.2)
c = W("The fire truck's ladder")
S("25_ladder", c, [], cam((5.4, 31, 13), (0.4, 36, 0), (5, 31, 12), (0.6, 37.6, 0), 60), vfx=[prop("ladder", (0, (0, -4, -0.9), {"grow": 0.9, "yaw": 14}), (18, (0, 1.4, -0.9), {"grow": 1, "yaw": 14})), flota("fireman", (0, (0, 30.2, -0.1), {"ry": 14}), (18, (0, 35.6, -0.1), {"ry": 14}), (50, (0, 35.6, -0.1), {"ry": 14, "rz": 3}), face="nervous", clips=[("shrugOut", 14)]), flota("pip", (0, (-1.5, 62, -26)), (50, (-1.5, 65, -26), {"rz": 12}), face="scream", clips=[("armsUp", -6)], wind=1), nubes([(0, (-14, 58, -40), {"size": 7})], [(0, (15, 48, -44), {"size": 6})])], sfx=[snd("extra/creak", 6, 2)], shadow=SH(0, 0, 70), **cielo())
hud("The fire truck's ladder", "Ladder", "100 FT", HUD_DANGER, 1.2)
PIPCIELO = lambda *f, y=70, **kw: flota("pip", (0, (0, y, 0), {"rz": 3}), (30, (0, y + 0.5, 0), {"rz": -4}), (60, (0, y, 0), {"rz": 3}), (90, (0, y + 0.5, 0), {"rz": -3}), **{"wind": 0.35, **kw})
CIRROS = nubes([(0, (-20, 60, -26), {"size": 9})], [(0, (20, 66, -34), {"size": 10})], [(0, (4, 50, -40), {"size": 12})], [(0, (-34, 78, -60), {"size": 12})], [(0, (30, 88, -70), {"size": 11})])
c = W("First time")
S("26_pigeon", c, [], cam((-0.6, 71.4, 11.6), (0.6, 71.6, 0), (-0.4, 71.4, 10.8), (0.6, 71.6, 0), 46), vfx=[PIPCIELO(face="hollowShock", faces=[(12, "nervous")]), prop("pigeon", (0, (2.9, 72.4, 0.6), {"yaw": -34, "scale": 0.95, "turn": -20}), (60, (2.8, 72.6, 0.6), {"yaw": -34, "scale": 0.95, "turn": -20}), talkWords=[c, c + 1]), CIRROS], sfx=[snd("whoosh_short", 0, -4)], shadow=SH(0, 0, 80), **cielo())
c = W("asked a pigeon")
S("27_asked", c, [], cam((0.8, 72.4, 5.4), (0, 72.8, 0), (0.6, 72.4, 4.8), (0, 72.8, 0), 42), vfx=[prop("pigeon", (0, (0, 72.4, 0), {"yaw": 4, "scale": 1.0}), (12, (0, 72.4, 0), {"yaw": 4, "tilt": 0}), (17, (0, 72.4, 0), {"yaw": 4, "tilt": 24})), CIRROS], sfx=[snd("pop_soft", 14, -2)], shadow=SH(0, 0, 80), **cielo())

# ================================================================== June
c = W("I looked down")
S("28_down", c, [], cam((1.6, 77.5, 4.6), (0, 60, -1), (1.4, 77.2, 4.0), (0, 58, -1), 58), vfx=[PIPCIELO(face="worried", clips=[("lookHands", -9)])], sfx=[snd("riser_fear", 0, -10)], shadow=SH(0, 0, 90), **cielo())
c = W("June was standing"); 
S("29_standing", c, [A("june", 0, -13, 0, "worried", clips=[("rest", -9)])], cam((0.4, 15.4, 10), (0, 3.4, -13), (0.3, 7, 1), (0, 4.2, -14), 50, ease="easeInOutSine"), vfx=[botas(0, -13), brillo("#ffe8b8", (0, 5, -12), (12, 9, 10), 50)], shadow=SH(0, -10, 32), **baile(broken=True, doors=1, glow=0.5))
c = W("She untied"); k = fr(W("and stepped"), c)
S("30_untied", c, [A("june", 0, -8, 0, "eyesClosedTalk", clips=[("lookHands", -4)])], cam((2.0, 1.5, 0.6), (0, 2.8, -8), (1.6, 1.2, -0.4), (0, 2.6, -8), 48), vfx=[botas(0, -8), brillo("#ffe8b8", (0, 3, -9), (8, 6, 6), 30)], sfx=[snd("click", 6, 2), snd("click", 14, 2)], shadow=SH(0, -8, 16), **baile(broken=True, doors=1, glow=0.5))
c = W("and stepped out"); 
S("31_stepped", c, [], cam((-2.6, 1.8, -2.2), (0, 1.5, -8), (-2.2, 1.6, -2.8), (0, 1.8, -8), 46), vfx=[prop("boots", (0, (0, 0, -7.6)), tall=0.8), flota("junesocks", (0, (0, 3.3, -8)), (10, (0, 5.0, -8.4), {"ease": "easeOutCubic"}), (24, (0, 5.4, -8.6)), face="eyesClosedTalk"), brillo("#ffe8b8", (0, 3, -9), (8, 6, 6), 30)], sfx=[snd("pop_soft", 4, 2)], shadow=SH(0, -8, 18), **baile(broken=True, doors=1, glow=0.5))
c = W("and they cracked")
S("32_cracked", c, [], cam((2.4, 3.8, -0.6), (0, 0.8, -7.8), (2.0, 3.0, -2.0), (0, 0.7, -7.8), 48, [shake(7, 22, 0.9)]), vfx=[prop("boots", (0, (0, 0.5, -7.6)), (7, (0, -0.12, -7.6), {"ease": "easeInQuad"}), tall=0.8), {"type": "crack", "pos": [0, -7.6], "at": 7, "size": 6, "color": "#5a3a24", "glow": 0, "n": 11}, {"type": "bits", "pos": [0, 0.4, -7.6], "at": 7, "count": 22, "colors": ["#c8894e", "#a86a38", "#8a8a94"], "speed": 0.2, "size": 0.35}], sfx=[snd("hit", 6, 4), snd("extra/rumble", 7, 0)], shadow=SH(0, -8, 18), **baile(broken=True, doors=1, glow=0.5))
c = W("And June went up")
S("33_wentup", c, [], {"fov": 54, "keys": [{"f": 0, "pos": [2.6, 3, 1], "target": [0, 4.6, -7]}, {"u": 1, "pos": [2.4, 3, 3], "target": [0, 14, -3]}]}, vfx=[prop("boots", (0, (0, -0.12, -7.6)), tall=0.8), {"type": "crack", "pos": [0, -7.6], "at": -30, "size": 6, "color": "#5a3a24", "glow": 0, "n": 11}, flota("junesocks", (0, (0, 4.4, -8)), (30, (0, 15.4, -3), {"rz": -6, "ease": "easeInQuad"}), face="bigHappy", clips=[("armsUp", 6)], wind=0.4, trail={"color": "#a8f0e0", "length": 14, "width": 1.6}), brillo()], sfx=[snd("riser", 0, -4), snd("whoosh_air", 10, 0)], crowds=[gente(10, [-15, -14, -7, -4], 60, "stunned", 3), gente(10, [7, -14, 15, -4], -60, "stunned", 5)], shadow=SH(0, -4, 36), **baile(broken=True, doors=1, glow=0.5))
c = W("She came through"); k = fr(W("in her socks"), c)
S("34_clouds", c, [], cam((2.6, 72, 14), (0, 66, 0), (2.0, 73, 12.4), (0, 72, 0), 54, ease="easeInOutSine"), vfx=[flota("junesocks", (0, (0, 56, 0)), (24, (0, 70.6, 0), {"ease": "easeOutCubic", "rz": 6}), (56, (0, 71.4, 0), {"rz": -4}), face="bigHappy", clips=[("armsUp", -6)], wind=0.6, trail={"color": "#a8f0e0", "length": 14, "width": 1.6}), nubes([(0, (-3.2, 64, 1), {"size": 3.4}), (10, (-3.2, 64, 1), {"size": 3.4}), (40, (-7, 65, 1), {"size": 3.6})], [(0, (3.4, 63.6, 0), {"size": 3.4}), (10, (3.4, 63.6, 0), {"size": 3.4}), (40, (7, 64, 0), {"size": 3.6})], [(0, (0, 63, -4), {"size": 4.6})], [(0, (-22, 66, -30), {"size": 9})], [(0, (22, 74, -36), {"size": 10})])], sfx=[snd("whoosh_air", 0, 2), snd("bell_pop", 20, -4)], shadow=SH(0, 0, 80), **cielo())

# ================================================================== up there
DOS = lambda fp="hollowShock", fj="worried", pip={}, june={}: [flota("pip", (0, (-1.9, 70, 0), {"ry": 22, "rz": 3}), (40, (-1.9, 70.6, 0), {"ry": 22, "rz": -3}), (80, (-1.9, 70, 0), {"ry": 22, "rz": 3}), wind=0.3, **{"face": fp, **pip}), flota("junesocks", (0, (1.9, 70.6, 0), {"ry": -22, "rz": -3}), (40, (1.9, 70, 0), {"ry": -22, "rz": 3}), (80, (1.9, 70.6, 0), {"ry": -22, "rz": -3}), wind=0.3, **{"face": fj, **june}), CIRROS]
c = W("It was you")
S("35_you", c, [], cam((-0.4, 71.2, 14.6), (0, 71.2, 0), (-0.2, 71.2, 13.6), (0, 71.2, 0), 44), vfx=DOS(pip={"talkWords": [c, c + 2]}), shadow=SH(0, 0, 80), **cielo())
c = W("I put rocks")
S("36_rocks", c, [], cam((-1.0, 71.8, 7.4), (0, 71.6, 0), (-0.7, 71.8, 6.6), (0, 71.6, 0), 42), vfx=[flota("junesocks", (0, (0, 70.2, 0), {"ry": -8}), (40, (0, 70.6, 0), {"ry": -8}), face="awkward", wind=0.25, talkWords=[c, c + 5]), CIRROS], shadow=SH(0, 0, 80), **cielo())
c = W("said June", 1)
S("37_flash", c, [A("june", 2.0, 0.8, -75, "nervous", clips=[("reachForward", -6)]), A("pip", -0.6, 0, 180, "neutralTalk")], cam((0.6, 6.4, 10.4), (0.5, 3.7, 0.4), (0.6, 6.0, 9.6), (0.5, 3.7, 0.4), 44), vfx=[mochila(-0.6, 0, 180, full=True), botas(2.0, 0.8, -75)], sfx=[snd("pop_c", 6, -2)], shadow=SH(0, 0, 18), **pasillo())
c = W("I kept mine in")
S("38_mine", c, [], cam((1.4, 2.2, 5.4), (0, 1.1, 0), (1.0, 2.0, 4.6), (0, 1.1, 0), 40), vfx=[prop("boots", (0, (0, 0, 0)), tall=0.85), prop("rocks", (0, (2.2, 0, -1.6), {"scale": 0.7}))], sfx=[snd("click", 4, 0)], shadow=SH(0, 0, 14), **pasillo())
c = W("For six years")
S("39_six", c, [], cam((0.6, 71.8, 7.2), (0, 71.6, 0), (0.4, 71.8, 6.2), (0, 71.7, 0), 42), vfx=[flota("pip", (0, (0, 70.2, 0), {"ry": 8}), (40, (0, 70.6, 0), {"ry": 8}), face="worried", wind=0.25, talkWords=[c, c + 3]), CIRROS], shadow=SH(0, 0, 80), **cielo())
c = W("Because you're scared")
S("40_scared", c, [], cam((-0.6, 71.8, 6.8), (0, 71.6, 0), (-0.4, 71.8, 5.8), (0, 71.7, 0), 42), vfx=[flota("junesocks", (0, (0, 70.2, 0), {"ry": -6}), (45, (0, 70.5, 0), {"ry": -6}), face="puppyEyes", wind=0.2, talkWords=[c, c + 4]), CIRROS], shadow=SH(0, 0, 80), **cielo())
c = W("I looked down", 1)
S("41_down2", c, [], cam((0.2, 78, 8), (0, 68, 0), (0.1, 79, 6), (0, 66, 0), 54), vfx=DOS("worried", "worried", pip={"clips": [("lookHands", -9)]})[:2], shadow=SH(0, 0, 90), **cielo("VALLEY_DAWN"))
c = W("The whole town")
S("42_town", c, [], cam((2.4, 73.0, 4.2), (0.2, 68.6, -0.2), (2.2, 72.6, 3.6), (0.2, 68.3, -0.3), 52), vfx=[flota("pip", (0, (-0.4, 71.6, 0), {"rx": 8}), (30, (-0.4, 71.9, 0), {"rx": -4}), (60, (-0.4, 71.6, 0), {"rx": 8}), face="blank", wind=0.4)], shadow=SH(0, 0, 90), **cielo("VALLEY_DAWN"))
c = W("And I wasn't scared")
S("43_notscared", c, [], cam((-0.6, 70.4, 13), (0, 71.4, 0), (3.4, 70.8, 15), (0, 71.4, 0), 46, ease="easeInOutSine"), vfx=[flota("pip", (0, (-1.5, 70.2, 0), {"ry": 16, "rz": 8}), (40, (-1.5, 70.8, 0), {"ry": 10, "rz": -4}), face="bigHappy", faces=[(18, "happyArcs")], clips=[("armsUp", 10)], wind=0.4), flota("junesocks", (0, (1.5, 70.4, 0), {"ry": -16, "rz": -8}), (40, (1.5, 70.9, 0), {"ry": -10, "rz": 4}), face="laugh", clips=[("armsUp", 14)], wind=0.4), CIRROS, brillo("#ffe8b0", (0, 72, 0), (18, 14, 12), 60)], sfx=[snd("bell_pop", 8, -4)], shadow=SH(0, 0, 80), **cielo("VALLEY_DAWN"))

# ================================================================== every morning
c = W("June still moved"); k = fr(W("Two streets"), c)
S("44_moved", c, [A("june", -2.0, 2.4, 20, "worried", clips=[("wave", -4)])], cam((-4, 5.4, 20), (0.8, 5, 0), (-3, 5, 18.4), (0.8, 5, 0), 50), shadow=SH(0, 0, 40), set="moveStreet", lookName="VALLEY_DAY")
c = W("Two streets away")
S("45_two", c, [A("june", 1.9, 2.4, -14, "laugh", clips=[("shrugOut", at_frame(3))]), A("pip", -1.9, 2.4, 14, "deadpan", clips=[("facepalm", at_frame(8))])], cam((-0.4, 4.6, 16), (0, 4.6, 0), (-0.3, 4.6, 15), (0, 4.6, 0), 46), sfx=[snd("pop_b", 6, -2)], shadow=SH(0, 0, 30), set="moveStreet", lookName="VALLEY_DAY")
hud("Two streets away", "New house", "2 STREETS", HUD_OK, 0.9)
c = W("Now she walks"); k = fr(W("and somebody"), c)
S("46_walks", c, [A("june", 7, -5.6, -30, "bigHappy", clips=[("walk", -4)], path=[{"f": 0, "pos": [9, -7]}, {"f": 40, "pos": [4.6, -2.6]}])], cam((-1.6, 5.4, 15), (2.6, 5.4, -2), (-1.2, 5.2, 13.6), (1.8, 6.2, -1), 52), vfx=[flota("pip", (0, (-0.6, 3, 0), {"ry": 60}), (22, (-0.6, 3, 0), {"ry": 60}), (40, (-0.6, 7.8, 0), {"ry": 20, "rz": 8, "ease": "easeOutCubic"}), face="blank", faces=[(22, "blushing")], wind=0.3)], sfx=[snd("extra/pop", 22, 0)], shadow=SH(0, 0, 30), set="floatClass", lookName="INSIDE_WARM")
c = W("and somebody has")
S("47_hold", c, [A("kid", 0.1, 0.4, 180, "grittedAngry", clips=[("holdUp", -9)]), A("june", 4.4, -1.8, -30, "laugh")], cam((-1.8, 4.6, 14.6), (0.8, 6.0, 0), (-1.4, 4.2, 13.2), (0.8, 6.8, 0), 52), vfx=[flota("pip", (0, (0, 8.5, 0), {"rz": 6}), (20, (0.15, 8.75, 0), {"rz": -6}), (40, (0, 8.5, 0), {"rz": 6}), (60, (0.15, 8.75, 0), {"rz": -6}), face="inLove", faces=[(24, "awkward")], wind=0.4)], sfx=[snd("extra/creak", 8, -2)], shadow=SH(0, 0, 30), set="floatClass", lookName="INSIDE_WARM")

finish("narration", names=["June", "Ava", "Tess"], keys=["left the ground", "your person", "Not one inch", "Forty pounds", "like a cork", "Nine hundred feet", "First time", "cracked the floor", "June went up", "It was you", "rocks", "boots", "scared of heights", "my shoe", "wasn't scared", "Two streets", "my feet"], endHold=9)
