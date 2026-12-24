"""The boy with bad luck, the long test (24/12, about 2:15): Pip, his rival Jett and his friend Dobbs, each with a voice.
Run: python make_story.py, then scripts/build-video.ts."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *
import historia_kit as H
init(__file__)
shake = lambda f0, f1, a=0.5, d=0.9: {"f0": max(0, f0), "f1": max(0, f0) + max(2, f1 - f0), "ampDeg": [a * 0.6, a], "mode": "alt", "decay": d}
SH = lambda x=0, z=0, e=36: {"focus": [x, 0, z], "extent": e}
STAD = dict(set="luckStadium", lookName="VALLEY_DAY")
stad = lambda **p: dict(set="luckStadium", lookName="VALLEY_DAY", setParams=p)
BOWL = dict(set="bowlingHall", lookName="INSIDE_WARM")
CIUDAD = dict(set="luckCity", lookName="VALLEY_DAY")
city = lambda look="VALLEY_DAY", **p: dict(set="luckCity", lookName=look, setParams=p)
def cosa(kind, *keys, **kw):
    """a thing of `luckProp`: keys = (frame, pos, {yaw, pitch, roll, scale, ease})"""
    return {"type": "luckProp", "kind": kind, "keys": [{"f": k[0], "pos": list(k[1]), **(k[2] if len(k) > 2 else {})} for k in keys], **kw}
BACK = {"lights": {"hemi": {"sky": "#c4e2ff", "ground": "#a89868", "intensity": 1.35}, "key": {"color": "#ffe6ba", "intensity": 3.6, "from": [-0.5, 0.75, -0.6], "shadow": True}, "fill": {"color": "#9ac4ff", "intensity": 0.5, "from": [0.6, 0.4, -0.4]}}}   # the same noon for a camera that looks away from the lake
TARDE = {"lights": {"hemi": {"sky": "#e0b8d8", "ground": "#a07060", "intensity": 1.55}, "key": {"color": "#ffc48a", "intensity": 3.6, "from": [-0.5, 0.55, 0.65], "shadow": True}, "fill": {"color": "#a890ff", "intensity": 0.7, "from": [0.6, 0.4, 0.5]}}}   # dusk that still lights the faces
RELOJ = cosa("clockTower", (0, (18, 0, -33)))
AZUL, HIELO, FUEGO, VERDE, ORO, LILA = "#3aa0ff", "#c8f4ff", "#ff7a2a", "#6ae04a", "#ffd23a", "#c07aff"
ONCE = [AZUL, HIELO, FUEGO, VERDE, ORO, LILA, "#ff5a8a", "#5affd0", "#ffffff", "#ff9ad0", "#8a9aff"]
def taker(*keys, gifts=11, at=None, **kw):
    G = [{"color": q, "f": (at[i] if at else -99)} for i, q in enumerate(ONCE[:gifts])]
    return {"type": "taker", "keys": [{"f": k[0], "pos": list(k[1]), **(k[2] if len(k) > 2 else {})} for k in keys], "gifts": G, **kw}
orbe = lambda color, *keys, **kw: {"type": "giftOrb", "color": color, "keys": [{"f": k[0], "pos": list(k[1]), **(k[2] if len(k) > 2 else {})} for k in keys], **kw}
SUERTE = dict(color="#9a4aff", core="#150820", crackle=True)
crash = lambda pos, at, kind="stone", **kw: {"type": "smash", "pos": list(pos), "at": at, "kind": kind, **kw}
SHIRTS = ["#d86a4a", "#4a8ab0", "#f2ead8", "#7ab88a", "#8a5ab0", "#c85a7a", "#5a6aa8"]
gente = lambda n, area, facing=0, mood="calm", seed=3, **kw: {"palette": "water", "count": n, "area": area, "facing": facing, "cheer": kw.pop("cheer", 0), "mood": mood, "seed": seed, "shirts": SHIRTS, **kw}
snd = lambda t, at=0, gain=0, **kw: {"type": t, "at": at, "gain": gain, **kw}
habla = lambda phrase, n, nth=0: [W(phrase, nth), W(phrase, nth) + n]
LLUEVE = lambda to, at=0, dur=60, r=(0.3, 3), **kw: {"type": "boltRain", "to": list(to), "at": at, "dur": dur, "rate": list(r), **kw}

# ================================================================== hook: one step back
c = W("Don't stand next"); k = fr(W("See That was"), c)
S("00_dont", c, [A("pip", 0, 0, 0, "nervous", faces=[(W("Seriously"), "worried")], clips=[("shield", -4)])], cam((0.5, 4.5, 8.2), (0, 4.1, 0), (0.4, 4.5, 7.6), (0, 4.1, 0), 40), vfx=[RELOJ], sfx=[snd("pop_soft_in")], shadow=SH(0, 0, 24), **CIUDAD)
c = W("One step back")
k = fr(W("See That was"), c)
S("01_piano", c, [A("pip", -1.9, 0, 8, "worried", faces=[(W("See"), "awkward")], clips=[("reachForward", at_frame(0)), ("shrugOut", W("See"))])], {"fov": 48, "keys": [{"f": 0, "pos": [0.8, 4.6, 9.2], "target": [0.2, 4.0, 0]}, {"f": max(4, k - 9), "pos": [1.0, 4.8, 12.4], "target": [0.8, 4.0, 0], "ease": "easeOutQuad"}, {"u": 1, "pos": [1.0, 5.0, 13.6], "target": [1.0, 3.6, 0]}], "shake": [shake(k - 5, k + 14, 0.6)]},
  vfx=[RELOJ, cosa("piano", (0, (3.6, 60, 1.0), {"yaw": 14, "roll": 8}), (k - 22, (3.6, 60, 1.0), {"yaw": 14, "roll": 8}), (k - 5, (3.6, 0, 1.0), {"yaw": 24, "roll": 0, "ease": "easeInQuad"}), (k - 2, (3.6, 0.5, 1.0), {"yaw": 24, "roll": -5}), (k + 2, (3.6, -0.2, 1.0), {"yaw": 24, "roll": -7, "pitch": 4})), crash((3.6, 0, 1), k - 5, "wood", size=1.3, n=80)],
  sfx=[snd("hit", k - 5, 3), snd("extra/glass", k - 4, -8), snd("whoosh_air", k - 18, -4)], shadow=SH(1, 0, 32), **CIUDAD)

# ================================================================== everybody's gift
c = W("In my city everybody")
S("02_city", c, [A("heroA", -5, -2, 20, "bigHappy", clips=[("castUpBoth", -8)]), A("nova", 0, -4, 0, "smug", clips=[("holdUp", -8)]), A("heroD", 5, -2, -20, "bigHappy", clips=[("castUpBoth", -4)])], cam((-9, 9, 20), (0, 6, -8), (-4, 5.2, 14.5), (0, 5.6, -8), 54, ease="easeInOutSine"),
  vfx=[RELOJ, orbe(FUEGO, (0, (-5, 8.6, -1.6), {"scale": 1.5})), orbe(HIELO, (0, (0, 8.8, -3.6), {"scale": 1.5})), orbe(VERDE, (0, (5, 8.6, -1.6), {"scale": 1.5}))], crowds=[gente(26, [-18, -13, 18, -7], 0, "cheer", 5, cheer=0.6)], sfx=[snd("transition", 0, -4), snd("crowd_cheer", 4, -9, dur=1.4)], shadow=SH(0, -4, 44), **CIUDAD)
c = W("when they turn ten")
S("03_ten", c, [A("kidA", 0, 0, 0, "blank", faces=[(W("ten"), "starStruck")], clips=[("holdUp", at_frame(4))])], cam((-1.6, 3.4, 8.6), (0, 5.2, 0), (-1.2, 3.4, 7.8), (0, 5.4, 0), 44), vfx=[orbe(ORO, (0, (0, 16, 0), {"scale": 0.7}), (12, (0, 8.0, 0.6), {"scale": 1.5, "ease": "easeOutQuad"}))], sfx=[snd("riser_burst", 0, -8)], shadow=SH(0, 0, 24), **stad(arch=False))
c = W("Jett got speed")
S("04_jett", c, [A("jett", -26, 2, 90, "smug", clips=[("runLeaning", at_frame(0))], path=[{"f": 0, "pos": [-30, 2]}, {"f": 9, "pos": [-1, 2]}, {"f": 11, "pos": [0, 2]}], glow=[{"f": 0, "v": 1}], glowColor=AZUL)], cam((3.6, 3.2, 14), (0.9, 3.8, 2), (2.4, 3.2, 12.6), (1.0, 3.8, 2), 46, [shake(8, 20, 0.4)]),
  vfx=[RELOJ, orbe(AZUL, (0, (-30, 4, 1), {"scale": 1.4}), (9, (-1.4, 4, 1), {"scale": 1.4}), (14, (-0.6, 4, 0.8), {"scale": 0.5}), tail=40), crash((0, 0, 2), 9, "stone", size=0.6, n=16)], sfx=[snd("whoosh_quick", 0, 2)], shadow=SH(0, 0, 30), **CIUDAD)
c = W("Nine hundred miles")
S("05_miles", c, [A("jett", 0, 0, 90, "evilGrin", clips=[("runLeaning", -12)], path=[{"f": 0, "pos": [-40, -23]}, {"f": 60, "pos": [70, -23]}], glow=[{"f": 0, "v": 1}], glowColor=AZUL)], {"fov": 52, "keys": [{"f": 0, "pos": [-30, 3.0, -15.6], "target": [-37, 4, -23]}, {"f": 60, "pos": [80, 3.0, -15.6], "target": [73, 4, -23]}]},
  vfx=[RELOJ, orbe(AZUL, (0, (-41, 4, -23), {"scale": 2.2}), (60, (69, 4, -23), {"scale": 2.2}), tail=60)], sfx=[snd("whoosh_air", 0, 1), snd("whoosh_quick", 10)], shadow=SH(0, -20, 90), **CIUDAD)
hud("Nine hundred miles", "Jett", "900 MPH", HUD_INFO, 1.1)
c = W("My best friend Dobbs"); k = fr(W("ducks"), c)
S("06_dobbs", c, [A("dobbs", 0, 0, 0, "bigHappy", clips=[("heroStance", -8), ("lookUnder", at_frame(k + 2))])], cam((-1.6, 3.6, 10.2), (0.4, 3.6, 0), (-0.8, 3.0, 8.8), (0.6, 2.9, 0), 44), vfx=[RELOJ, cosa("duck", (k - 14, (9, 0, 2.6), {"yaw": -90, "scale": 1.2}), (k, (2.6, 0, 2.6), {"yaw": -50, "scale": 1.2}), waddle=1, late=True)], sfx=[snd("extra/quack", k, 0)], shadow=SH(0, 0, 26), **CIUDAD)
c = W("Ducks like me")
S("07_likeme", c, [A("dobbs", 0, 0, 0, "smug", talk=habla("Ducks like me", 3), clips=[("armsCrossed", -9)])], cam((1.0, 3.8, 8.4), (0.6, 3.6, 0), (0.9, 3.8, 7.6), (0.6, 3.6, 0), 42), vfx=[RELOJ, cosa("duck", (0, (2.4, 0, 1.2), {"yaw": 10, "scale": 1.25}))], shadow=SH(0, 0, 22), **CIUDAD)
c = W("One duck likes you"); k = fr(W("It's a start"), c)
S("08_oneduck", c, [A("pip", -2.1, 0, 30, "neutralTalk", talk=habla("One duck likes you", 4), faces=[(W("It's a start"), "blank")]), A("dobbs", 1.7, 0, -20, "blank", talk=habla("It's a start", 3), faces=[(W("It's a start"), "bigHappy")], clips=[("shrugOut", W("It's a start"))])], cam((0.6, 4.3, 14.6), (0.5, 3.8, 0), (0.5, 4.2, 13.4), (0.5, 3.8, 0), 44), vfx=[RELOJ, cosa("duck", (0, (3.9, 0, 1.8), {"yaw": -25, "scale": 1.2}))], sfx=[snd("extra/quack", k + 18, -2)], shadow=SH(0, 0, 26), **CIUDAD)

# ================================================================== his
c = W("I'm Pip I got")
S("09_pip", c, [A("pip", 0, 0, 0, "awkward", clips=[("shrugOut", W("bad luck"))])], cam((-1.4, 4.4, 10.4), (0, 4.8, 0), (-0.8, 4.4, 9.2), (0, 4.8, 0), 42), vfx=[RELOJ, orbe(SUERTE["color"], (0, (1.25, 7.0, 0.8), {"scale": 1.3}), core=SUERTE["core"], crackle=True)], sfx=[snd("riser_fear", 0, -9)], shadow=SH(0, 0, 24), **CIUDAD)
hud("I got bad luck", "Pip's gift", "BAD LUCK", HUD_DANGER, 1.1)
c = W("Lightning has hit me")
S("10_nine", c, [A("pip", 0, 0, 10, "scream", clips=[("freezing", -4)], glow=[{"f": 0, "v": 1}], glowColor="#cfe2ff")], cam((4, 2.6, 13), (0, 6.4, 0), (3, 2.6, 11.4), (0, 6.0, 0), 50, [shake(1, 30, 0.5, 0.97)]), vfx=[RELOJ, LLUEVE((0, 5.4, 0), 0, 34, (0.4, 0.5), height=50, spread=14, width=0.28, light=30)], sfx=[snd("thunder", 0, 0), snd("extra/thunder", 10, -6)], shadow=SH(0, 0, 26), **city("SEA_NIGHT", storm=True))
hud("hit me nine times", "Lightning strikes", "9", HUD_DANGER, 1.2)
c = W("Twice indoors")
S("11_indoors", c, [A("pip", 0, 2, 0, "scream", clips=[("freezing", -4)], glow=[{"f": 0, "v": 1}], glowColor="#cfe2ff"), A("kidB", 4.4, 0.4, -40, "hollowShock", clips=[("startle", at_frame(3))])], cam((-1.5, 3.4, 13), (0.6, 5.4, 0), (-1, 3.4, 12), (0.6, 5.2, 0), 50, [shake(0, 16, 0.6)]), vfx=[LLUEVE((0, 5.4, 2), 0, 14, (0.6, 0.4), height=14, spread=3, width=0.2, light=24)], sfx=[snd("thunder", 0, -1)], shadow=SH(0, 0, 26), **BOWL)
c = W("My cat wears")
S("12_cat", c, [], cam((1.1, 2.0, 5.4), (0, 1.5, 0), (0.6, 1.9, 4.3), (0, 1.6, 0), 40), vfx=[RELOJ, cosa("catHelmet", (0, (0, 0, 0), {"yaw": 8})), cosa("brick", (6, (0.1, 14, 0.1), {"yaw": 20}), (15, (0.1, 2.75, 0.1), {"yaw": 40, "ease": "easeInQuad"}), (24, (2.4, 0, 1.4), {"yaw": 160, "roll": 180}), late=True)], sfx=[snd("clap_mitten", 15, 2)], shadow=SH(0, 0, 14), **CIUDAD)
c = W("And nobody else")
S("13_nobody", c, [A("lady", -4, 0, 60, "bigHappy", clips=[("walk", -6)], path=[{"f": 0, "pos": [-6, -1]}, {"f": 70, "pos": [4, -1]}]), A("kidC", 5, -4, -80, "laugh", clips=[("walk", -3)], path=[{"f": 0, "pos": [8, -4]}, {"f": 70, "pos": [-4, -4]}])], cam((-3, 5.4, 14), (0, 3.8, -3), (3, 5.2, 14), (0, 3.8, -3), 50), vfx=[RELOJ], crowds=[gente(22, [-18, -13, 18, -7], 0, "happy", 9, walk=0.7)], shadow=SH(0, -2, 40), **CIUDAD)
c = W("The hospital got so")
S("14_hospital", c, [], cam((-6, 5, 10), (-26, 9.5, -9), (-10, 6, 4), (-26, 10, -9), 54, ease="easeInOutSine"), vfx=[], sfx=[snd("pop_b", 0, -5)], shadow=SH(-20, -6, 50), **CIUDAD)
c = W("they turned it into"); k = fr(W("bowling alley"), c)
S("15_bowling", c, [A("kidA", -2.2, 3, 170, "laugh", clips=[("pitch", at_frame(4))]), A("kidB", 2.4, 2, 200, "bigHappy", clips=[("jumpJoy", at_frame(k + 10))])], cam((-1, 5.6, 15), (0, 4, -20), (0.4, 5.0, 12), (0, 3.4, -24), 54), vfx=[crash((0, 0.4, -40), k + 8, "wood", colors=["#f8f5ec", "#f8f5ec", "#d02a30"], size=1.2, n=30, dust=False), cosa("pin", (0, (9.5, 0, 3), {"scale": 1.4}))], sfx=[snd("click", k + 8, 0), snd("crowd_cheer", k + 10, -8, dur=0.9)], shadow=SH(0, 0, 30), **BOWL)

# ================================================================== Gift Day
c = W("On Gift Day the")
S("16_giftday", c, [], cam((0, 44, 66), (0, 3, -6), (0, 26, 48), (0, 5, -8), 58, ease="easeInOutSine"), vfx=[], sfx=[snd("crowd_cheer", 0, -4, dur=2.2), snd("transition", 0, -5)], shadow=SH(0, 0, 90), **STAD)
c = W("I walked in"); k = fr(W("Jett grabbed the"), c)
S("17_walkin", c, [A("pip", 0, 20, 180, "worried", clips=[("walk", -6)], path=[{"f": 0, "pos": [0, 22]}, {"f": 60, "pos": [0, 12]}])], cam((1.6, 5.8, 31), (0, 6.0, 0), (1.2, 5.4, 25), (0, 6.0, 0), 54), vfx=[], shadow=SH(0, 14, 40), **STAD)
c = W("Jett grabbed the microphone")
S("18_mic", c, [A("jett", 0, 0, 0, "evilGrin", clips=[("holdUp", -4)])], cam((-3.2, 2.6, 8.6), (0, 4.6, 0), (-2.4, 2.6, 7.8), (0, 4.6, 0), 44), vfx=[cosa("microphone", (0, (1.95, 6.9, 0.5), {"scale": 1.3}))], sfx=[snd("whoosh_short", 0, -4)], shadow=SH(0, 0, 24), **STAD)
c = W("Everybody One step back")
S("19_everybody", c, [A("jett", 0, 0, 0, "angryTalk", talk=[c, c + 4], clips=[("pointYou", -6)])], cam((1.6, 4.2, 7.6), (0, 4.2, 0), (1.2, 4.2, 6.2), (0, 4.2, 0), 42, [shake(0, 14, 0.3)]), vfx=[cosa("microphone", (0, (-0.35, 2.75, 1.3), {"scale": 1.2, "pitch": -25}))], shadow=SH(0, 0, 22), **STAD)
MASA = lambda f0, z0, z1: [gente(60, [-22, z0 - 12, 22, z0], 0, "angry", 4)]
c = W("Ten thousand people took"); k = fr(W("one step back Then"), c)
S("20_stepback", c, [A("pip", 0, 6, 180, "blank", clips=[("rest", -9)])], {"fov": 52, "keys": [{"f": 0, "pos": [0, 8, 24], "target": [0, 6.6, -10]}, {"f": k, "pos": [0, 8, 24], "target": [0, 6.6, -10]}, {"f": k + 7, "pos": [0, 9.6, 30], "target": [0, 7.6, -10], "ease": "easeOutQuad"}, {"u": 1, "pos": [0, 9.8, 31], "target": [0, 7.6, -10]}], "shake": [shake(k + 5, k + 18, 0.6)]}, vfx=[onda(0, -6, "#f4ead0", at=k + 5, size=1.6, rocks=0, cracks=False)], crowds=[gente(60, [-16, -12, 16, -3], 0, "angry", 4)], sfx=[snd("hit", k + 5, 2)], shadow=SH(0, 0, 46), **STAD)
hud("Ten thousand people took", "The whole city", "1 STEP BACK", HUD_DANGER, 1.2)
c = W("Then they sang it")
S("21_sang", c, [A("pip", 0, 0, 0, "worried", clips=[("rest", -9)])], cam((0.4, 4.5, 9.4), (0, 4.4, 0), (0.2, 4.5, 8.4), (0, 4.4, 0), 42), crowds=[gente(50, [-16, -16, 16, -6], 0, "laughing", 4)], shadow=SH(0, 0, 30), **STAD)
c = W("One step back", 3)
S("22_chant1", c, [], cam((-4, 4.8, 13), (0, 4.8, -6), (-1, 4.6, 11), (0, 4.8, -6), 50, [shake(0, 60, 0.35, 0.995)]), crowds=[gente(80, [-16, -14, 16, 0], 0, "angry", 8, cheer=0.8)], sfx=[snd("clap_mitten", 0), snd("clap_mitten", 12), snd("clap_mitten", 24)], shadow=SH(0, -4, 44), **STAD)
c = W("One step back", 4)
S("23_chant2", c, [A("jett", 0, 0, 0, "laugh", clips=[("cheerLoop", -6)])], cam((2.4, 3.2, 7.4), (0, 4.4, 0), (2.0, 3.2, 6.8), (0, 4.4, 0), 44, [shake(0, 60, 0.3, 0.995)]), crowds=[gente(50, [-16, -16, 16, -5], 0, "laughing", 6, cheer=0.6)], shadow=SH(0, 0, 26), **STAD)
c = W("One step back", 5)
S("24_chant3", c, [A("pip", 0, 0, 0, "worried", clips=[("sadSlump", -4)])], cam((0, 22, 9), (0, 2, 0), (0, 36, 14), (0, 1, 0), 50, ease="easeInOutSine"), crowds=[gente(40, [-20, -20, 20, -11], 0, "laughing", 4), gente(40, [-20, 11, 20, 20], 180, "laughing", 5)], shadow=SH(0, 0, 50), **STAD)
c = W("Only Dobbs stayed")
S("25_stayed", c, [A("pip", -1.9, 0, 20, "worried", faces=[(W("stayed"), "blank")]), A("dobbs", 5, 1, -90, "bigHappy", clips=[("walk", -4), ("wave", W("stayed"))], path=[{"f": 0, "pos": [6, 1]}, {"f": 16, "pos": [1.9, 0]}])], cam((0.4, 4.6, 12), (0, 4.0, 0), (0.2, 4.5, 11), (0, 4.0, 0), 44), vfx=[cosa("duck", (0, (8, 0, 2.6), {"yaw": -90, "scale": 1.1}), (22, (4.4, 0, 2.2), {"yaw": -60, "scale": 1.1}), waddle=1)], shadow=SH(0, 0, 28), **STAD)
c = W("A stadium light fell"); k = fr(W("missed him by"), c)
S("26_light", c, [A("pip", -1.9, 0, 0, "blank", faces=[(W("missed him"), "scream")]), A("dobbs", 1.9, 0, -10, "bigHappy", faces=[(W("missed him"), "blank")])], cam((0.6, 1.4, 12.4), (0, 7.4, 0), (0.4, 1.6, 11.4), (0, 5.8, 0), 54), vfx=[cosa("stageLight", (0, (1.6, 15, -0.4), {"roll": 0}), (6, (1.6, 14.8, -0.4), {"roll": 24}), (k + 6, (0.4, 7.4, 0.3), {"roll": 160, "ease": "easeInQuad"}))], sfx=[snd("whoosh_air", 6, -2)], shadow=SH(0, 0, 28), **stad(missing=4))
c = W("It hit me")
S("27_hitme", c, [A("pip", -1.9, 0, 0, "knockedOut", clips=[("dropBack", at_frame(1))]), A("dobbs", 1.9, 0, -30, "hollowShock", clips=[("startle", at_frame(2))])], cam((0.4, 3.4, 11), (-0.6, 3.4, 0), (0.2, 3.2, 10.4), (-0.6, 2.8, 0), 46, [shake(1, 18, 0.6)]), vfx=[cosa("stageLight", (0, (-1.6, 6.4, 0.3), {"roll": 170}), (3, (-1.8, 5.2, 0.3), {"roll": 180, "ease": "easeInQuad"}), (14, (-4.6, 0.2, 2.4), {"roll": 280, "yaw": 40})), crash((-1.9, 3.4, 0), 2, "glass", size=0.7, n=36, dust=False)], sfx=[snd("hit", 2, 2), snd("extra/glass", 3, -7)], shadow=SH(0, 0, 26), **stad(missing=4))
c = W("Weird It always misses")
S("28_weird", c, [A("dobbs", 0, 0, 0, "blank", talk=[c, c + 5], clips=[("shrugOut", at_frame(8))]), A("pip", -3.6, 0.4, 0, "dizzy", clips=[("sitFloor", -30)])], cam((-1.2, 3.8, 8.6), (-0.6, 3.8, 0), (-1.0, 3.8, 7.6), (-0.4, 3.9, 0), 44), vfx=[cosa("duck", (0, (2.8, 0, 1.2), {"yaw": -20, "scale": 1.1}))], sfx=[snd("extra/quack", 40, -4)], shadow=SH(0, 0, 24), **stad(missing=4))
hud("It always misses me", "Dobbs", "0 ACCIDENTS", HUD_OK, 1.2)

# ================================================================== the lake stands up
LAGO = (0, -1, -78)
c = W("Then the lake stood")
S("29_lake", c, [A("kidC", -4, -34, 180, "blank"), A("lady", 3, -35, 180, "blank")], cam((3, 4.4, -20), (0, 6, -60), (2, 4.2, -24), (0, 20, -70), 56, [shake(8, 60, 0.4, 0.99)], ease="easeInOutSine"), vfx=[RELOJ, taker((0, LAGO, {"rise": 0.0}), (12, LAGO, {"rise": 0.1}), (44, LAGO, {"rise": 1, "ease": "easeOutQuad"}), gifts=0, drip=160), crash((0, -1, -74), 8, "water", size=4.5, power=2.0, n=110)], sfx=[snd("extra/rumble", 0, 1), snd("extra/splash", 8, 2)], shadow=SH(0, -40, 60), **CIUDAD)
c = W("They call it the")
S("30_taker", c, [], cam((-6, 2.6, -38), (0, 22, -78), (-4, 2.6, -40), (0, 26, -78), 60), vfx=[taker((0, LAGO, {"lean": 0}), (60, (0, -1, -70), {"lean": 10}), gifts=0, drip=160)], sfx=[snd("extra/roar", 0, -1)], shadow=SH(0, -60, 60), **city("SEA_NIGHT", storm=True))
hud("the Taker", "From the lake", "THE TAKER", HUD_DANGER, 1.3)
c = W("Forty feet tall"); k = fr(W("and no face"), c)
S("31_noface", c, [], {"fov": 46, "keys": [{"f": 0, "pos": [10, 8, -34], "target": [0, 12, -70]}, {"f": k, "pos": [5, 34, -48], "target": [0, 37, -70], "ease": "easeInOutSine"}, {"u": 1, "pos": [2, 37, -54], "target": [0, 38.6, -70]}]}, vfx=[taker((0, (0, -1, -70), {"nod": 0}), (k + 20, (0, -1, -70), {"nod": 18, "look": 6}), gifts=0, drip=160)], sfx=[snd("hit", k, -3)], shadow=SH(0, -60, 60), **city("SEA_NIGHT", storm=True))
c = W("Whatever it touches it"); k = fr(W("it keeps"), c)
S("32_keeps", c, [A("heroB", 0, -12, 0, "scream", clips=[("yell", -4), ("sadSlump", at_frame(k + 4))], glow=[{"f": 0, "v": 1}, {"f": k, "v": 1}, {"f": k + 5, "v": 0}], glowColor=ORO)], cam((14, 4, 4), (-1, 10, -18), (12, 3.6, 2), (-1, 12, -18), 58), vfx=[RELOJ, taker((0, (-2, 0, -27), {"lean": 52, "handR": [3, 11, 14]}), (8, (-2, 0, -27), {"lean": 58, "handR": [2, 7.2, 14.6], "gripR": 0.5}), (k + 12, (-2, 0, -27), {"lean": 20, "handR": [4, 22, 9], "gripR": 1}), gifts=1, at=[k + 12]), orbe(ORO, (k, (0, 4.4, -12), {"scale": 1.4}), (k + 12, (1.6, 20, -18), {"scale": 1.6, "ease": "easeInQuad"}), late=True, until=k + 14)], sfx=[snd("whoosh_air", k, 0), snd("riser_burst", k, -6)], shadow=SH(0, -14, 50), **CIUDAD)

# ================================================================== everybody loses
T0 = (0, 0, -30)
c = W("Jett hit it first"); k = fr(W("full speed"), c)
S("33_jettrun", c, [A("jett", 0, 24, 180, "grittedAngry", clips=[("runLeaning", -6)], path=[{"f": 0, "pos": [0, 30]}, {"f": k + 14, "pos": [0, -22]}, {"f": k + 16, "pos": [0, -23]}], glow=[{"f": 0, "v": 1}], glowColor=AZUL)], {"fov": 58, "keys": [{"f": 0, "pos": [2.5, 5, 40], "target": [0, 8, 10]}, {"f": k + 14, "pos": [2.0, 4.4, -8], "target": [0, 13, -30]}, {"u": 1, "pos": [2.0, 4.4, -6], "target": [0, 14, -30]}], "shake": [shake(k + 13, k + 28, 0.8)]}, vfx=[RELOJ, taker((0, T0), gifts=1), orbe(AZUL, (0, (0, 4, 31), {"scale": 2}), (k + 14, (0, 4, -21), {"scale": 2}), tail=50), crash((0, 6, -26), k + 14, "water", size=2.4, power=1.4, n=80)], sfx=[snd("whoosh_quick", 0, 2), snd("extra/splash", k + 14, 2)], shadow=SH(0, -10, 60), **CIUDAD)
c = W("Now it was fast and Jett"); k = fr(W("and Jett couldn't"), c)
S("34_fast", c, [], cam((-6, 6, 12), (-8, 18, -23), (4, 5, 12), (18, 18, -23), 62, [shake(0, 40, 0.5, 0.99)]), vfx=[RELOJ, taker((0, (-20, 0, -23), {"yaw": 90, "walk": 0, "stride": 15, "lean": 18}), (42, (30, 0, -23), {"yaw": 90, "walk": 7, "stride": 15, "lean": 18}), gifts=2), orbe(AZUL, (0, (-24, 18, -23), {"scale": 5}), (42, (26, 18, -23), {"scale": 5}), tail=60)], sfx=[snd("whoosh_air", 4, 3), snd("extra/rumble", 0, -4)], shadow=SH(0, -20, 90), **CIUDAD)
c = W("and Jett couldn't outrun")
S("35_duckrace", c, [A("jett", -6, 0, 90, "scream", clips=[("runLeaning", -6)], path=[{"f": 0, "pos": [-4, 0]}, {"f": 70, "pos": [3, 0]}])], {"fov": 46, "keys": [{"f": 0, "pos": [-1, 3.6, 12], "target": [-0.6, 3.0, 0]}, {"f": 70, "pos": [5, 3.6, 12], "target": [5.6, 3.0, 0]}]}, vfx=[RELOJ, cosa("duck", (0, (-6, 0, 2.6), {"yaw": 90, "scale": 1.25}), (70, (12, 0, 2.6), {"yaw": 90, "scale": 1.25}), waddle=1.4, flap=0.5)], sfx=[snd("extra/quack", 14, 0), snd("extra/quack", 30, -3)], shadow=SH(0, 0, 34), **CIUDAD)
hud("couldn't outrun a duck", "Jett", "3 MPH", HUD_DANGER, 1.1)
c = W("Nova froze it"); k = 8
S("36_nova", c, [A("nova", 3, 4, 200, "grittedAngry", clips=[("castForward", at_frame(0))], glow=[{"f": 0, "v": 1}], glowColor=HIELO)], cam((7.6, 3.2, 14), (0, 13, -24), (6.6, 3.2, 12), (0, 14, -24), 58), vfx=[RELOJ, taker((0, T0), gifts=2, rim="#eafcff"), {"type": "waterShot", "from": [2.4, 4.6, 2.6], "to": [0, 24, -26], "on": [4, 60], "width": 1.3, "color": "#bff0ff", "bow": 1, "grow": 7}, crash((0, 24, -25), 11, "glass", size=2, power=1, n=60, dust=False)], sfx=[snd("extra/hiss", 4, 0)], shadow=SH(0, -6, 50), **CIUDAD)
c = W("Now it was fast and cold")
S("37_cold", c, [A("nova", 3, 4, 190, "hollowShock", clips=[("knockback", at_frame(8))])], cam((-5, 3, 14), (0, 16, -24), (-4, 3, 13), (0, 17, -24), 58, [shake(6, 24, 0.5)]), vfx=[RELOJ, taker((0, T0, {"swell": 1}), (8, T0, {"swell": 1.18, "handL": [-10, 26, 8], "handR": [10, 26, 8]}), (40, T0, {"swell": 1.12, "handL": [-10, 24, 8], "handR": [10, 24, 8]}), gifts=3, deep="#0a2a4a", water="#3a7aa8", rim="#ffffff"), {"type": "steamBurst", "pos": [0, 20, -22], "at": 3, "size": 9, "dur": 34, "color": "#f0fbff", "opacity": 0.4}], sfx=[snd("extra/roar", 2, 0)], shadow=SH(0, -6, 50), **CIUDAD)
c = W("Eleven heroes"); 
S("38_heroes", c, [A("heroA", -7, 2, 180, "grittedAngry", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [-7, 4]}, {"f": 24, "pos": [-5, -12]}]), A("heroB", -2.4, 0, 180, "grittedAngry", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [-2.4, 3]}, {"f": 24, "pos": [-2, -13]}]), A("heroC", 2.4, 2, 180, "grittedAngry", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [2.4, 5]}, {"f": 24, "pos": [2, -12]}]), A("heroD", 7, 0, 180, "grittedAngry", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [7, 3]}, {"f": 24, "pos": [5, -13]}])], cam((0, 3.0, 17), (0, 13, -24), (0, 3.0, 12), (0, 14, -24), 60), vfx=[RELOJ, taker((0, T0), gifts=3)] + [orbe(q, (0, (x, 5, 4), {"scale": 1.3}), (24, (x * 0.7, 5, -12), {"scale": 1.3})) for q, x in ((FUEGO, -7), (VERDE, -2.4), (ORO, 2.4), (LILA, 7))], sfx=[snd("crowd_cheer", 0, -8, dur=0.8)], shadow=SH(0, -4, 50), **CIUDAD)
hud("Eleven heroes", "Heroes", "11", HUD_INFO, 0.9)
c = W("Eleven gifts Gone"); k = fr(W("Gone"), c)
S("39_gone", c, [A("heroA", -7, 2, 10, "crying", clips=[("sadSlump", -9)]), A("heroD", 7, 1, -10, "crying", clips=[("sadSlump", -9)]), A("heroC", 3.4, -4, 0, "knockedOut", clips=[("dropBack", -30)]), A("heroB", -3.4, -4, 0, "knockedOut", clips=[("dropFront", -30)])], cam((1, 4, 16), (0, 15, -26), (0.6, 4, 14), (0, 17, -26), 58, [shake(k, k + 20, 0.5)]), vfx=[RELOJ, taker((0, T0, {"nod": 10}), (k + 4, T0, {"nod": -12, "swell": 1.15, "handL": [-13, 26, 5], "handR": [13, 26, 5]}), gifts=11, at=[-9, -9, -9] + [i * 2 for i in range(8)])] + [orbe(ONCE[3 + i], (i * 2 - 8, (-7 + i * 2, 5, 0), {"scale": 1.2}), (i * 2 + 2, (0, 27, -25), {"scale": 1.2, "ease": "easeInQuad"}), late=True, until=i * 2 + 3) for i in range(8)], sfx=[snd("whoosh_air", 0, 1), snd("extra/roar", k, 1)], shadow=SH(0, -4, 50), **CIUDAD)
hud("Eleven gifts", "Gifts taken", "11", HUD_DANGER, 0.9)

# ================================================================== Pip loses, three times
c = W("Run Pip")
S("40_run", c, [A("dobbs", 0, 0, 10, "scream", talk=[c, c + 2], clips=[("yell", -5)])], cam((-1.4, 4.0, 7.4), (0, 4.1, 0), (-1.1, 4.0, 6.6), (0, 4.1, 0), 44), vfx=[taker((0, T0, {"walk": 0, "stride": 8}), (40, (0, 0, -24), {"walk": 1.4, "stride": 8}), gifts=11)], shadow=SH(0, 0, 24), **CIUDAD)
c = W("I threw a rock")
S("41_rock", c, [A("pip", 0, 4, 180, "grittedAngry", clips=[("pitch", -6)])], cam((3.4, 3.4, 13), (0, 12, -20), (3.0, 3.4, 12), (0, 13, -20), 56), vfx=[RELOJ, taker((0, T0), gifts=11), cosa("rock", (4, (0.8, 6, 3), {"yaw": 0}), (17, (0, 24, -24), {"yaw": 400, "pitch": 300}), (26, (1, 0.3, -20), {"yaw": 500, "ease": "easeInQuad"}), late=True)], sfx=[snd("whoosh_short", 4), snd("pop_soft", 17, -2)], shadow=SH(0, 0, 40), **CIUDAD)
c = W("It threw a house"); k = 16
S("42_house", c, [A("pip", -1.5, 6, 0, "scream", clips=[("runLeaning", -3)], path=[{"f": 0, "pos": [0.4, 6]}, {"f": 30, "pos": [0, 15]}])], {"fov": 58, "keys": [{"f": 0, "pos": [5, 3, 22], "target": [0, 14, -10]}, {"f": 30, "pos": [4, 3, 26], "target": [0, 7, 4]}], "shake": [shake(k + 4, k + 26, 0.9)]}, vfx=[RELOJ, taker((0, T0, {"handR": [6, 38, 6], "handL": [-6, 38, 6]}), (7, T0, {"lean": 28, "handR": [5, 24, 15], "handL": [-5, 24, 15], "ease": "easeInQuad"}), gifts=11), cosa("miniHouse", (0, (0, 38, -24), {"roll": 0}), (6, (0, 32, -12), {"pitch": -40}), (k + 4, (3.5, 0, 1), {"pitch": 18, "roll": 24, "yaw": -14, "ease": "easeInQuad"}), (k + 6, (3.6, -1.6, 1.4), {"pitch": 24, "roll": 27, "yaw": -14})), crash((2, 0, 4), k + 4, "stone", size=3, power=1.5, n=110)], sfx=[snd("whoosh_air", 2, 2), snd("hit", k + 4, 4), snd("extra/glass", k + 5, -5)], shadow=SH(0, 2, 50), **CIUDAD)
c = W("I swung a stop sign"); k = fr(W("stop sign"), c) + 6
S("43_stop", c, [A("pip", 0, 0, 160, "grittedAngry", clips=[("heave", -4)])], cam((-6.4, 3.2, 8.4), (0.6, 5, -4), (-5.6, 3.2, 7.6), (0.6, 5, -4), 52, [shake(k, k + 14, 0.5)]), vfx=[taker((0, (3, 0, -10)), gifts=11), cosa("stopSign", (0, (-2.6, 5.5, 1.2), {"roll": 40, "yaw": -30}), (k - 5, (-3.2, 6.4, 1.6), {"roll": 50, "yaw": -30}), (k, (2.4, 3.6, -3.4), {"roll": -30, "yaw": -30, "ease": "easeInQuad"}), (k + 14, (-5, 1, 2), {"roll": -300, "yaw": -30})), crash((0.6, 4.4, -6), k, "water", size=0.8, n=30, dust=False)], sfx=[snd("whoosh_quick", k - 5), snd("bell", k, -4)], shadow=SH(0, 0, 30), **CIUDAD)
VUELA = lambda *keys, **kw: {"type": "flyer", "def": PIP, "keys": [{"f": q[0], "pos": list(q[1]), **(q[2] if len(q) > 2 else {})} for q in keys], "faces": [{"f": 0, "v": "scream"}], "clips": [{"clip": "armsUp", "at": -9}], **kw}
PIP = json.load(open(os.path.join(H.HERE, "cast.json"), encoding="utf-8"))["pip"]
c = W("It flicked me through"); k = fr(W("bowling alley", 1), c)
S("44_flick", c, [], cam((6, 7, 15), (0, 9, -12), (-4, 7, 10), (-24, 10, -9), 60, [shake(2, 14, 0.7), shake(k - 2, k + 14, 0.8)]), vfx=[taker((0, (12, 0, -20), {"yaw": -50, "lean": 40, "handL": [2, 9, 14], "gripL": 1}), (4, (12, 0, -20), {"yaw": -50, "lean": 40, "handL": [2, 11, 16], "gripL": 0}), gifts=11), VUELA((0, (4, 3, -7), {"rz": 20}), (3, (4, 3, -7), {"rz": 20}), (k - 2, (-25, 10, -9), {"rz": 380, "ry": 90}), wind=0.6, trail={"color": "#f2c230", "width": 1.2, "length": 18}), crash((-24.6, 9, -11), k - 2, "stone", size=1.8, power=1.0, n=80, colors=["#e8ece8", "#c8d4d0", "#8a9a98"])], sfx=[snd("whoosh_air", 3, 2), snd("hit", k - 2, 3)], shadow=SH(-8, -8, 60), **city(hole=False))
c = W("Strike")
S("45_strike", c, [], cam((1.4, 2.8, -26), (0, 2.4, -42), (1.0, 2.6, -28), (0, 2.4, -42), 50, [shake(3, 18, 0.7)]), vfx=[VUELA((0, (0, 1.6, -28), {"rx": 80}), (4, (0, 1.4, -40), {"rx": 85}), (16, (0, 1.2, -44), {"rx": 90})), crash((0, 0.3, -41), 3, "wood", colors=["#f8f5ec", "#fffdf4", "#d02a30"], size=1.5, power=1.1, n=34, dust=False)] + [cosa("pin", (3, (x, 0.2, -41), {}), (22, (x * 3.4, 5 + (i % 3) * 2, -38 + i), {"roll": 300 * (1 if x > 0 else -1), "pitch": 200}), (34, (x * 4.2, 0.4, -36 + i), {"roll": 460 * (1 if x > 0 else -1), "ease": "easeInQuad"}), late=True) for i, x in enumerate((-1.6, -0.8, -0.3, 0.4, 0.9, 1.7))], sfx=[snd("click", 3, 3), snd("clap_mitten", 3, 2), snd("crowd_cheer", 8, -7, dur=0.8)], shadow=SH(0, -38, 30), set="bowlingHall", lookName="INSIDE_WARM", setParams={"strike": True})
hud("Strike", "Lane 4", "STRIKE!", HUD_OK, 0.9)
c = W("I got up It stepped"); k = fr(W("It stepped on me"), c) + 8
S("46_stepped", c, [A("pip", 0, 0, 0, "grittedAngry", faces=[(W("It stepped"), "blank")], clips=[("heroStance", -4), ("lookUpAwe", W("It stepped"))])], {"fov": 54, "keys": [{"f": 0, "pos": [2, 3.4, 11], "target": [0, 4.4, 0]}, {"f": k - 5, "pos": [3, 3.0, 14], "target": [0, 7, 0], "ease": "easeOutQuad"}, {"u": 1, "pos": [3, 3.0, 15], "target": [0, 4, 0]}], "shake": [shake(k, k + 20, 1.0)]}, vfx=[taker((0, (3.2, 0, -8), {"footL": [-3.2, 22, 8]}), (k - 6, (3.2, 0, -8), {"footL": [-3.2, 20, 8]}), (k, (3.2, 0, -8), {"footL": [-3.2, 1.7, 8], "ease": "easeInQuad"}), gifts=11), crash((0, 0, 0), k, "stone", size=2.0, n=50), onda(0, 0, "#d8c8a8", at=k, size=1.4)], sfx=[snd("whoosh_air", k - 8), snd("hit", k, 5)], shadow=SH(0, 0, 36), **CIUDAD)
c = W("I got up again")
S("47_again", c, [A("pip", 0, 0, 0, "dizzy", faces=[(W("again"), "grittedAngry")], clips=[("heroStance", at_frame(4))])], cam((-1.6, 2.0, 7.6), (0, 3.6, 0), (-1.2, 2.2, 6.6), (0, 4.0, 0), 44), vfx=[RELOJ, polvo("#e8d8c0", centre=(0, 3, 0), box_=(10, 6, 6), count=60)], sfx=[snd("riser", 0, -9)], shadow=SH(0, 0, 22), **CIUDAD)
c = W("Dobbs sent in the duck")
S("48_sent", c, [A("dobbs", -1.7, 3, 170, "angryTalk", clips=[("castForward", at_frame(2))])], cam((1.0, 2.2, 13.5), (0.2, 7, -10), (0.9, 2.0, 12), (0.2, 8, -12), 56), vfx=[taker((0, T0), gifts=11), cosa("duck", (0, (1.2, 0, 5), {"yaw": 180, "scale": 1.3}), (40, (0.4, 0, -14), {"yaw": 180, "scale": 1.3}), waddle=1.5, flap=0.8, army=True)], sfx=[snd("extra/quack", 4, 1), snd("extra/quack", 14, 0)], shadow=SH(0, 0, 40), **CIUDAD)
c = W("It took the duck")
S("49_took", c, [], cam((6, 2.0, -1), (0, 5, -15), (6.4, 2.0, 0), (0, 9, -17), 56), vfx=[taker((0, (-2, 0, -29), {"lean": 60, "handR": [2.0, 4.5, 15.5], "gripR": 0}), (10, (-2, 0, -29), {"lean": 60, "handR": [2.0, 3.4, 15.5], "gripR": 0.7}), (30, (-2, 0, -29), {"lean": 20, "handR": [3, 15, 14], "gripR": 0.7}), gifts=11), cosa("duck", (0, (0, 0, -13.6), {"yaw": 180, "scale": 1.3}), (10, (0, 0, -13.6), {"yaw": 200, "scale": 1.3}), (30, (1, 12.6, -15), {"yaw": 330, "scale": 1.3}), flap=1.2, army=True)], sfx=[snd("whoosh_short", 8), snd("extra/quack", 14, 1)], shadow=SH(0, -12, 34), **CIUDAD)
c = W("Hey That's my whole")
S("50_army", c, [A("dobbs", 0, 0, 0, "crying", talk=[c, c + 5], clips=[("armsUp", -5)])], cam((1.2, 4.0, 8.2), (0, 4.1, 0), (0.9, 4.0, 7.2), (0, 4.1, 0), 44), vfx=[RELOJ], shadow=SH(0, 0, 22), **CIUDAD)

# ================================================================== Jett
AGARRA = {"lean": 8, "handR": [8, 27, 14], "gripR": 0.75}
JETT = json.load(open(os.path.join(H.HERE, "cast.json"), encoding="utf-8"))["jett"]
enmano = lambda **kw: {"type": "flyer", "def": JETT, "keys": [{"f": 0, "pos": [8, 23.4, -8.0], "rz": 6}, {"f": 30, "pos": [8.2, 23.4, -8.0], "rz": -8}, {"f": 60, "pos": [8, 23.4, -8.0], "rz": 6}], "faces": [{"f": 0, "v": "scream"}], "clips": [{"clip": "armsUp", "at": -9}], **kw}
c = W("Then it picked up"); k = fr(W("and it opened"), c)
S("51_picked", c, [], cam((-8, 6, 12), (4, 21, -18), (-6, 9, 8), (4, 25, -18), 58, [shake(k, k + 20, 0.4)]), vfx=[RELOJ, taker((0, (0, 0, -24), {**AGARRA}), (k, (0, 0, -24), {**AGARRA, "open": 0, "look": 0}), (k + 12, (0, 0, -24), {**AGARRA, "open": 1, "look": 24}), gifts=11), enmano()], sfx=[snd("whoosh_air", 0, 0), snd("extra/roar", k, 0)], shadow=SH(0, -14, 60), **CIUDAD)
c = W("Somebody Please")
S("52_please", c, [], cam((6, 30, 5), (8, 27, -9), (6.4, 29.8, 3.4), (8, 27.2, -9), 46), vfx=[taker((0, (0, 0, -24), {**AGARRA, "open": 1, "look": 30}), gifts=11), enmano(talkWords=[c, c + 1])], shadow=SH(8, -10, 30), **CIUDAD)
c = W("Everybody took one step"); k = fr(W("step back I"), c)
S("53_back", c, [], {"fov": 54, "keys": [{"f": 0, "pos": [-3, 4.6, -8], "target": [0, 4, 6]}, {"f": k, "pos": [-3, 4.6, -8], "target": [0, 4, 6]}, {"f": k + 6, "pos": [-3.2, 5.0, -12.5], "target": [0, 4, 6], "ease": "easeOutQuad"}, {"u": 1, "pos": [-3.2, 5.0, -13], "target": [0, 4, 6]}], "shake": [shake(k + 4, k + 14, 0.4)]}, crowds=[gente(46, [-14, -2, 14, 10], 180, "panic", 4)], sfx=[snd("hit", k + 4, 0)], shadow=SH(0, 6, 40), look_=BACK, **CIUDAD)
c = W("I took one step forward"); k = fr(W("forward You"), c)
S("54_forward", c, [A("pip", 0, 8, 180, "grittedAngry", clips=[("walk", -3)], path=[{"f": 0, "pos": [0, 9]}, {"f": k + 6, "pos": [0, 4]}])], cam((0.6, 1.6, 17), (0, 12, -20), (0.5, 1.8, 13.4), (0, 13, -20), 58, ease="easeInOutSine"), vfx=[taker((0, (0, 0, -24), {**AGARRA, "open": 1, "look": 20}), (k + 10, (0, 0, -24), {**AGARRA, "open": 0.2, "look": 0, "nod": 22}), gifts=11), enmano()], crowds=[gente(20, [-14, 7, -5, 9], 180, "panic", 4), gente(20, [5, 7, 14, 9], 180, "panic", 6)], sfx=[snd("riser", 0, -6), snd("hit", k + 4, -4)], shadow=SH(0, 4, 40), **CIUDAD)
c = W("You missed one")
S("55_missed", c, [A("pip", 0, 0, 0, "smug", talk=[c, c + 3])], cam((-1.6, 3.2, 7.4), (0, 4.2, 0), (-1.2, 3.2, 6.2), (0, 4.3, 0), 42), vfx=[RELOJ, orbe(SUERTE["color"], (0, (1.25, 6.5, 0.4), {"scale": 0.9}), core=SUERTE["core"], crackle=True)], sfx=[snd("pop_soft_in", 0)], shadow=SH(0, 0, 24), **CIUDAD)
c = W("And I held out"); 
S("56_held", c, [A("pip", 0, 4, 180, "blank", clips=[("catchBoth", at_frame(6))])], cam((-10, 4.6, 12), (2, 7.4, -1), (-8.6, 4.2, 10), (2, 7.4, -1), 58), vfx=[taker((0, (-1.5, 0, -17), {"lean": 30, "nod": 20, "handR": [4, 18, 12], "gripR": 0}), (34, (-1.5, 0, -17), {"lean": 56, "nod": 16, "handR": [2, 8.4, 15.4], "gripR": 0.1}), gifts=11)], sfx=[snd("riser_fear", 0, -6)], shadow=SH(0, 0, 36), **CIUDAD)
c = W("The Taker shook it"); k = fr(W("shook it"), c)
MANO = {"lean": 58, "nod": 16, "gripR": 0.55}
S("57_shook", c, [A("pip", 0, 2.6, 180, "blank", clips=[("catchBoth", -12)])], cam((-10.6, 4.4, 6), (0.4, 5.0, 0.7), (-9.6, 4.4, 5.6), (0.4, 5.0, 0.7), 50), vfx=[taker((0, (-1.8, 0, -17), {**MANO, "handR": [2, 6.4, 16.2]}), (k, (-1.8, 0, -17), {**MANO, "handR": [2, 6.4, 16.2]}), (k + 5, (-1.8, 0, -17), {**MANO, "handR": [2, 7.4, 16.2]}), (k + 10, (-1.8, 0, -17), {**MANO, "handR": [2, 5.6, 16.2]}), (k + 15, (-1.8, 0, -17), {**MANO, "handR": [2, 6.8, 16.2]}), gifts=11), orbe(SUERTE["color"], (k + 4, (0, 4.2, 1.4), {"scale": 0.8}), (k + 22, (0, 12, -4), {"scale": 1.4, "ease": "easeInQuad"}), core=SUERTE["core"], crackle=True, late=True)], sfx=[snd("clap_mitten", k, 0)], shadow=SH(0, 0, 30), **CIUDAD)

# ================================================================== the chain
c = W("One second Two"); k = fr(W("Two seconds"), c)
S("58_second", c, [], cam((3, 32, -4), (0, 35.5, -24), (2, 33, -8), (0, 36.5, -24), 44), vfx=[RELOJ, taker((0, (0, 0, -24), {"nod": 6}), (k, (0, 0, -24), {"nod": 6, "look": -16}), (k + 12, (0, 0, -24), {"nod": 6, "look": 16}), gifts=11), orbe(SUERTE["color"], (0, (0, 30, -19.6), {"scale": 3}), core=SUERTE["core"], crackle=True)], sfx=[snd("clock_tick", 0, 2), snd("clock_tick", k, 2)], shadow=SH(0, -20, 60), **CIUDAD)
c = W("A seagull dropped a fish"); k = fr(W("on its head"), c)
S("59_seagull", c, [], cam((-4, 40, -8), (0, 41, -24), (-3, 40, -9), (0, 41, -24), 46), vfx=[taker((0, (0, 0, -24)), (k, (0, 0, -24), {"nod": 0}), (k + 4, (0, 0, -24), {"nod": 16}), gifts=11), cosa("seagull", (0, (-14, 50, -22), {"yaw": 90, "scale": 2.4}), (k, (2, 50, -23), {"yaw": 90, "scale": 2.4}), (k + 30, (22, 54, -24), {"yaw": 90, "scale": 2.4})), cosa("fish", (0, (-13, 47.6, -21.6), {"yaw": 90, "scale": 2.4}), (k - 12, (-5, 47.6, -22.6), {"yaw": 90, "scale": 2.4}), (k, (0, 43.6, -23.4), {"yaw": 60, "scale": 2.4, "ease": "easeInQuad"}), (k + 20, (0.8, 43.3, -23.0), {"yaw": 50, "roll": 80, "scale": 2.4}))], sfx=[snd("clap_mitten", k, 3)], shadow=SH(0, -20, 60), **CIUDAD)
c = W("It stepped back onto"); k = fr(W("onto a skateboard"), c)
S("60_skate", c, [], cam((11, 2.2, -5), (-1, 5, -22), (10, 2.2, -4), (-1, 12, -28), 60, [shake(k + 4, k + 24, 0.5)]), vfx=[taker((0, (0, 0, -18), {"footL": [-3.2, 1.7, 0]}), (k - 6, (0, 0, -18), {"footL": [-3.2, 6, -3]}), (k + 2, (0, 0.6, -19), {"footL": [-3.2, 2.6, -5], "lean": -4}), (k + 26, (0, 0.6, -46), {"footL": [-3.2, 6, 3], "footR": [3.2, 9, 6], "lean": -34, "handL": [-13, 32, -4], "handR": [13, 32, -4]}), gifts=11), cosa("skateboard", (0, (-3.2, 0, -24.4), {"scale": 2.0}), (k + 2, (-3.2, 0, -24.4), {"scale": 2.0}), (k + 26, (-3.2, 0, -48), {"scale": 2.0}))], sfx=[snd("whoosh_quick", k + 2, 2)], shadow=SH(0, -22, 40), **CIUDAD)
c = W("It grabbed the clock"); k = fr(W("The clock tower came"), c)
PIE = (6, 0, -36)
S("61_clock", c, [], {"fov": 60, "keys": [{"f": 0, "pos": [-12, 5, 14], "target": [11, 18, -33]}, {"f": k, "pos": [-10, 5, 14], "target": [11, 18, -33]}, {"u": 1, "pos": [-9, 5, 17], "target": [6, 12, -33]}], "shake": [shake(k + 2, k + 30, 0.7, 0.97)]}, vfx=[taker((0, PIE, {"lean": -14, "roll": -8, "handR": [12, 25, 3], "handL": [-12, 32, 2], "gripR": 0.7}), (k, PIE, {"lean": -20, "roll": -10, "handR": [12, 25, 3], "handL": [-13, 34, 2], "gripR": 0.7}), (k + 20, (4, 0, -38), {"lean": -30, "roll": 20, "handR": [6, 27, 6], "handL": [-13, 28, 2], "gripR": 0.7}), gifts=11), cosa("clockTower", (0, (18, 0, -33), {"roll": 0}), (k, (18, 0, -33), {"roll": 2}), (k + 20, (17, 2, -31), {"roll": 34, "ease": "easeInQuad"}), (k + 40, (16, 1, -30), {"roll": 48})), crash((18, 0, -33), k + 2, "stone", size=2.6, n=80)], sfx=[snd("clap_mitten", 2, 0), snd("extra/rumble", k, 3), snd("bell", k + 12, 0)], shadow=SH(6, -26, 80), **city(tower=False))
c = W("Then came the lightning")
TB = (0, 0, -40)
S("62_lightning", c, [A("pip", -1.9, 8, 170, "blank", clips=[("lookUpAwe", -5)]), A("dobbs", 1.9, 8.6, 190, "starStruck", clips=[("lookUpAwe", -5)])], cam((0, 5.4, 24), (0, 19, -36), (0, 5.2, 22), (0, 21, -36), 58), vfx=[taker((0, TB, {"nod": -26, "lean": -6}), gifts=11), LLUEVE((0, 38, -40), 14, 60, (0.12, 0.3), spread=16, width=0.8)], sfx=[snd("thunder", 12, 3)], shadow=SH(0, 0, 50), **city("SEA_NIGHT", storm=True, tower=False))
c = W("Nine bolts Ninety"); k = fr(W("Nine hundred How"), c)
S("63_ninety", c, [], cam((-8, 4, -2), (0, 22, -40), (-6, 5, -6), (0, 24, -40), 62, [shake(0, 90, 0.55, 0.995)]), vfx=[taker((0, TB, {"sick": 0.2, "handL": [-13, 30, 4], "handR": [13, 30, 4], "lean": -8}), (20, TB, {"sick": 0.6, "handL": [-10, 34, 4], "handR": [12, 26, 4], "lean": 8}), (k + 20, TB, {"sick": 1, "handL": [-14, 28, 4], "handR": [10, 36, 4], "lean": -12}), gifts=11), LLUEVE((0, 32, -40), 0, 80, (0.3, 4.5), spread=60, width=0.7)], sfx=[snd("thunder", 0, 2), snd("extra/thunder", 16, 2), snd("thunder", k, 3), snd("extra/thunder", k + 8, 3)], shadow=SH(0, -20, 60), **city("SEA_NIGHT", storm=True, tower=False))
hud("Nine bolts", "Lightning", "9", HUD_MAGIC, 0.7)
hud("Ninety Nine hundred", "Lightning", "90", HUD_MAGIC, 0.6)
hud("Nine hundred How", "Lightning", "900", HUD_DANGER, 0.9)
c = W("How much bad luck")
S("64_howmuch", c, [A("jett", 2, 0, -20, "scream", talk=[c, c + 7], clips=[("yell", -4)]), A("pip", -2, 0.4, 20, "awkward", clips=[("shrugOut", at_frame(10))])], cam((0.2, 4.4, 10.4), (0, 4.0, 0), (0.1, 4.3, 9.2), (0, 4.0, 0), 44), vfx=[LLUEVE((0, 14, -90), 0, 70, (1, 2), spread=50, width=0.8, light=60)], sfx=[snd("extra/thunder", 4, -4)], shadow=SH(0, 0, 26), **city("SEA_NIGHT", storm=True, tower=False))

# ================================================================== whose bad luck
c = W("And then a brick"); k = fr(W("Not on me"), c)
S("65_brick", c, [A("pip", -2, 0.4, 30, "blank"), A("jett", 2, 0, -20, "neutralTalk")], cam((0.4, 3.0, 14), (0, 6.4, 0), (0.3, 3.0, 13), (0, 5.6, 0), 50), vfx=[cosa("brick", (0, (2, 22, 0.2), {"yaw": 0}), (k + 2, (2.0, 7.4, 0.2), {"yaw": 200, "roll": 60, "scale": 1.3}), (k + 40, (2.0, 6.6, 0.2), {"yaw": 215, "roll": 70, "scale": 1.3}))], sfx=[snd("whoosh_short", 2, -2)], shadow=SH(0, 0, 26), look_=TARDE, **city("VALLEY_DUSK", tower=False))
c = W("On Jett A")
S("66_onjett", c, [A("jett", 0.6, 0, -10, "knockedOut", clips=[("dropBack", at_frame(5))]), A("pip", -3, 0.6, 50, "hollowShock")], cam((-0.6, 3.6, 9), (0, 4.2, 0), (-0.5, 3.5, 8.4), (0, 3.6, 0), 46, [shake(2, 12, 0.4)]), vfx=[cosa("brick", (0, (0.6, 6.4, 0.2), {"yaw": 215, "roll": 70, "scale": 1.3}), (2, (0.6, 5.3, 0.2), {"yaw": 220, "roll": 90, "scale": 1.3}), (12, (3.4, 0, 2), {"yaw": 330, "roll": 180, "scale": 1.3}))], sfx=[snd("clap_mitten", 2, 4)], shadow=SH(0, 0, 24), look_=TARDE, **city("VALLEY_DUSK", tower=False))
c = W("A lady slipped")
S("67_lady", c, [A("lady", 0, 0, 30, "scream", clips=[("dropBack", at_frame(4))])], cam((-3, 3.0, 9.6), (0, 3.2, 0), (-2.6, 3.0, 9), (0, 2.6, 0), 46), sfx=[snd("whoosh_quick", 2), snd("hit", 14, -4)], shadow=SH(0, 0, 24), look_=TARDE, **city("VALLEY_DUSK", tower=False))
c = W("A kid dropped")
S("68_kid", c, [A("kidA", 0, 0, 0, "bigHappy", faces=[(W("ice cream"), "crying")], clips=[("reachForward", -12)])], cam((2.2, 3.0, 8.2), (0.2, 3.2, 0), (2.0, 2.8, 7.6), (0.2, 2.8, 0), 44), vfx=[cosa("iceCream", (0, (1.0, 3.5, 1.7), {"scale": 1.2}), (fr(W("dropped"), c) + 4, (1.0, 3.5, 1.7), {"scale": 1.2}), (fr(W("dropped"), c) + 14, (1.1, 0.5, 2.0), {"roll": 170, "scale": 1.2, "ease": "easeInQuad"}))], sfx=[snd("extra/drip", 16, 4)], shadow=SH(0, 0, 22), look_=TARDE, **city("VALLEY_DUSK", tower=False))
c = W("In ten years I had"); k = fr(W("fall down"), c)
S("69_tenyears", c, [A("pip", 0, 2, 0, "hollowShock", clips=[("lookHands", W("never seen"))])], cam((0.8, 4.8, 12.6), (0, 4.0, 0), (0.2, 4.4, 7.4), (0, 4.2, 1), 46, ease="easeInOutSine"), crowds=[gente(9, [-12, -9, -4, -2], 0, "panic", 4, drop={"f": [6, 40], "from": [-12, -4]}), gente(9, [4, -9, 12, -2], 0, "panic", 5, drop={"f": [16, 54], "from": [12, -4]})], sfx=[snd("hit", 20, -8), snd("hit", 34, -8)], shadow=SH(0, -2, 34), look_=TARDE, **city("VALLEY_DUSK", tower=False))
c = W("I looked at the bowling")
S("70_lookbowl", c, [A("pip", -14, -4, -105, "blank")], cam((-9.4, 5.6, 1.6), (-24, 8.6, -9), (-10.4, 5.6, 0.6), (-26, 9.6, -9), 54), sfx=[snd("riser", 0, -8)], shadow=SH(-18, -6, 40), look_=TARDE, **city("VALLEY_DUSK", tower=False, hole=True))
c = W("I looked at Dobbs")
S("71_lookdobbs", c, [A("dobbs", 0, 0, 0, "blank", clips=[("rest", -5)])], cam((-0.8, 4.2, 9), (0, 4.1, 0), (-0.4, 4.2, 6.8), (0, 4.2, 0), 40), shadow=SH(0, 0, 22), look_=TARDE, **city("VALLEY_DUSK", tower=False))
c = W("It always misses", 1)
S("72_flash", c, [A("pip", -1.9, 0, 0, "scream", clips=[("shield", -3)]), A("dobbs", 1.9, 0, -10, "blank", talk=[c, c + 4])], cam((0.5, 1.8, 11), (0, 5.8, 0), (0.4, 1.8, 10.4), (0, 5.4, 0), 52), vfx=[cosa("stageLight", (0, (1.0, 9.4, 0), {"roll": 110}), (60, (-1.0, 6.6, 0.3), {"roll": 160}))], sfx=[snd("whoosh_air", 0, -5)], shadow=SH(0, 0, 26), **stad(missing=4))
c = W("It was never my")
S("73_never", c, [A("pip", 0, 0, 0, "worried", faces=[(W("bad luck It"), "blank")])], cam((-0.9, 4.4, 7.4), (0, 4.2, 0), (-0.5, 4.4, 6.0), (0, 4.3, 0), 40), vfx=[polvo("#fff0d0", centre=(0, 4, 0), box_=(10, 8, 8), count=40)], shadow=SH(0, 0, 22), look_=TARDE, **city("VALLEY_DUSK", tower=False))
c = W("It was theirs"); k = fr(W("All of it"), c)
S("74_theirs", c, [], cam((0, 5, 6), (0, 4.2, -9), (0, 9, 14), (0, 4, -9), 52, ease="easeInOutSine"), crowds=[gente(44, [-13, -13, 13, -3], 0, "worried", 7)], sfx=[snd("riser", 0, -7)], shadow=SH(0, -8, 38), look_=TARDE, **city("VALLEY_DUSK", tower=False))
c = W("For ten years I was")
S("75_front", c, [A("pip", 0, 2, 0, "scream", clips=[("shield", -4)]), A("lady", -2.6, -2.6, 0, "bigHappy", clips=[("wave", -5)]), A("kidA", 0.4, -3.4, 0, "laugh"), A("dobbs", 3.0, -2.6, 0, "bigHappy")], cam((0, 3.6, 13), (0, 4.6, 0), (0, 3.6, 11.4), (0, 4.6, 0), 50, [shake(6, 60, 0.3, 0.99)]), vfx=[RELOJ, cosa("piano", (0, (-7, 22, 5), {"roll": 20}), (30, (-3.8, 8.6, 3), {"roll": 34, "yaw": 30}), (70, (-3.2, 7.2, 3), {"roll": 40, "yaw": 34})), cosa("stageLight", (0, (8, 20, 5), {"roll": 60}), (30, (3.6, 9.6, 3), {"roll": 130}), (70, (3.2, 8.6, 3), {"roll": 140})), cosa("shopSign", (0, (0, 24, 3), {"roll": 10}), (30, (0.2, 9.8, 3), {"roll": -14}), (70, (0.1, 9.0, 3), {"roll": -18})), LLUEVE((0, 6, 2), 14, 30, (0.2, 0.4), height=30, spread=8, width=0.2, light=20)], sfx=[snd("whoosh_air", 0, 0), snd("thunder", 16, -4)], crowds=[gente(24, [-13, -14, 13, -5], 0, "happy", 7)], shadow=SH(0, 0, 34), **CIUDAD)
hud("I was the one standing", "Ten years", "IN FRONT", HUD_MAGIC, 1.3)

# ================================================================== the end of the Taker
c = W("Take it back")
S("76_takeback", c, [], cam((3, 24, -18), (0, 35, -40), (2, 27, -22), (0, 36, -40), 52, [shake(0, 60, 0.6, 0.99)]), vfx=[taker((0, TB, {"open": 1, "sick": 0.6, "nod": 8, "handL": [-7, 34, 8], "handR": [7, 34, 8], "swell": 1.1}), (40, TB, {"open": 1, "sick": 0.6, "nod": 14, "handL": [-6, 36, 8], "handR": [6, 36, 8], "swell": 1.35}), gifts=11), LLUEVE((0, 28, -44), 0, 60, (0.4, 0.8), spread=50, width=0.6)], sfx=[snd("extra/roar", 0, 0)], shadow=SH(0, -30, 60), **city("SEA_NIGHT", storm=True, tower=False))
c = W("It's not mine")
S("77_notmine", c, [A("pip", 0, 0, 0, "smug", talk=[c, c + 3], clips=[("armsCrossed", -4)])], cam((1.5, 3.4, 7.4), (0, 4.2, 0), (1.1, 3.5, 6.0), (0, 4.3, 0), 42), vfx=[LLUEVE((0, 20, -70), 0, 60, (0.5, 1), spread=50, width=0.8, light=60)], shadow=SH(0, 0, 22), **city("SEA_NIGHT", storm=True, tower=False))
c = W("And ten years of everybody's"); k = fr(W("landed at once"), c)
import random
R = random.Random(5); LL = []
for i, kd in enumerate(["piano", "stageLight", "shopSign", "brick", "piano", "stopSign", "miniHouse", "stageLight", "piano", "brick", "shopSign", "skateboard", "piano", "fish"]):
    x, z = R.uniform(-13, 13), R.uniform(-44, -34); e = R.randint(0, 9)
    LL.append(cosa(kd, (0, (x * 2.4, 120 + e * 5, z), {"roll": R.uniform(-60, 60), "scale": 2.2 if kd != "miniHouse" else 1}), (k - 8 + e, (x * 0.5, 38 - abs(x), z), {"roll": R.uniform(100, 300), "yaw": R.uniform(0, 200), "scale": 2.2 if kd != "miniHouse" else 1, "ease": "easeInQuad"}), (k + 16 + e, (x * 1.7, 0.5, z + 9), {"roll": 400, "yaw": 300, "scale": 2.2 if kd != "miniHouse" else 1, "ease": "easeInQuad"})))
S("78_landed", c, [], cam((-7, 4, 6), (0, 44, -40), (-5, 4, 4), (0, 25, -40), 62, [shake(k - 6, k + 26, 1.0, 0.95)], ease="easeInQuad"), vfx=[taker((0, TB, {"sick": 1, "swell": 1.35, "nod": -30, "handL": [-10, 38, 6], "handR": [10, 38, 6]}), (k, TB, {"sick": 1, "swell": 1.5, "nod": 10, "lean": 24, "handL": [-10, 26, 10], "handR": [10, 26, 10]}), gifts=11), LLUEVE((0, 34, -40), k - 14, 50, (1, 5), spread=60, width=0.8)] + LL, sfx=[snd("whoosh_air", 0, 2), snd("thunder", k, 4), snd("hit", k - 2, 4), snd("extra/glass", k + 4, -2)], shadow=SH(0, -20, 70), **city("SEA_NIGHT", storm=True, tower=False))
c = W("It popped like"); k = fr(W("popped"), c) + 5
S("79_pop", c, [A("pip", -2.6, 12, 180, "blank", clips=[("shield", at_frame(k))]), A("dobbs", 2.6, 12.4, 180, "blank", clips=[("shield", at_frame(k + 2))])], cam((0, 6, 25), (0, 16, -30), (0, 6.4, 27), (0, 15, -30), 56, [shake(k, k + 30, 1.0, 0.94)]), vfx=[taker((0, TB, {"sick": 1, "swell": 1.5}), (k - 1, TB, {"sick": 1, "swell": 2.1}), (k, TB, {"scale": 0.001, "swell": 2.1}), gifts=0), crash((0, 18, -40), k, "water", size=6, power=3.0, n=200), onda(0, -30, "#bff0ff", at=k, size=3, rocks=0, cracks=False)] + [orbe(q, (k, (0, 24, -38), {"scale": 2.2}), (k + 30, (-26 + i * 5.2, 18 + (i % 4) * 5, -20 + (i % 3) * 5), {"scale": 2.0, "ease": "easeOutQuad"}), late=True) for i, q in enumerate(ONCE)], sfx=[snd("extra/pop", k, 6), snd("extra/splash", k + 2, 4)], shadow=SH(0, 0, 60), **city("VALLEY_DAWN", tower=False))
c = W("Every gift flew home")
S("80_home", c, [A("heroA", -5, -2, 10, "bigHappy", clips=[("armsUp", -4)]), A("heroD", 5, -2, -10, "bigHappy", clips=[("jumpJoy", at_frame(4))]), A("heroB", 0, -4, 0, "starStruck", clips=[("armsUp", at_frame(2))])], cam((-2, 3, 14), (0, 8, -6), (-1, 3, 12.6), (0, 6.6, -6), 54), vfx=[orbe(q, (0, (x * 3, 26, -30), {"scale": 1.7}), (16, (x, 7.6, z), {"scale": 1.5, "ease": "easeOutQuad"})) for q, x, z in ((FUEGO, -5, -1.6), (LILA, 5, -1.6), (VERDE, 0, -3.6))], crowds=[gente(26, [-16, -14, 16, -7], 0, "cheer", 5, cheer=1)], sfx=[snd("crowd_cheer", 2, -4, dur=1.6), snd("riser_burst", 0, -6)], shadow=SH(0, -4, 40), **city("VALLEY_DAWN", tower=False))
c = W("The speed The ice")
S("81_speed", c, [A("jett", -1.9, 0, 20, "blank", faces=[(c + 1, "bigHappy")], clips=[("lookHands", -5)], glow=[{"f": 0, "v": 0}, {"f": 8, "v": 1}], glowColor=AZUL), A("nova", 1.9, 0, -20, "blank", faces=[(W("The ice"), "bigHappy")], clips=[("lookHands", -5)], glow=[{"f": 0, "v": 0}, {"f": fr(W("The ice"), c) + 6, "v": 0}, {"f": fr(W("The ice"), c) + 10, "v": 1}], glowColor=HIELO)], cam((0.8, 4.2, 13), (0, 4.0, 0), (0.4, 4.2, 12), (0, 4.0, 0), 44), vfx=[orbe(AZUL, (0, (-10, 14, -8), {"scale": 1.4}), (8, (-1.9, 4, 0.9), {"scale": 0.9, "ease": "easeInQuad"}), (12, (-1.9, 4, 0.9), {"scale": 0})), orbe(HIELO, (0, (14, 18, -10), {"scale": 1.4}), (fr(W("The ice"), c) + 8, (1.9, 4, 0.9), {"scale": 0.9, "ease": "easeInQuad"}), (fr(W("The ice"), c) + 12, (1.9, 4, 0.9), {"scale": 0}))], sfx=[snd("pop_b", 8), snd("pop_b", fr(W("The ice"), c) + 8)], shadow=SH(0, 0, 26), **city("VALLEY_DAWN", tower=False))
c = W("The duck And"); 
S("82_duck", c, [A("dobbs", 0, 0, 0, "crying", faces=[(c + 1, "inLove")], clips=[("hugOpen", -4), ("hug", at_frame(13))])], cam((1.0, 3.8, 9), (0, 4.6, 0), (0.8, 3.8, 8), (0, 4.2, 0), 44), vfx=[cosa("duck", (0, (3, 18, 3), {"yaw": 200, "scale": 1.2}), (12, (0, 1.5, 1.8), {"yaw": 0, "scale": 1.2, "ease": "easeInQuad"}), (60, (0, 1.5, 1.8), {"yaw": 0, "scale": 1.2}), flap=1, army=True)], sfx=[snd("extra/quack", 10, 2)], shadow=SH(0, 0, 22), **city("VALLEY_DAWN", tower=False))
c = W("And mine stopped in front"); k = fr(W("and it waited"), c)
S("83_mine", c, [A("pip", 0, 0, 0, "blank", faces=[(W("and it waited"), "worried")])], cam((1.6, 4.6, 11), (-0.3, 4.6, 0.6), (0.8, 4.6, 9.2), (-0.4, 4.6, 0.8), 42, ease="easeInOutSine"), vfx=[orbe(SUERTE["color"], (0, (-8, 12, -8), {"scale": 1.4}), (16, (-1.3, 5.0, 2.0), {"scale": 1.4, "ease": "easeOutQuad"}), core=SUERTE["core"], crackle=True, light=14)], sfx=[snd("riser_fear", 0, -8)], shadow=SH(0, 0, 24), **city("VALLEY_DAWN", tower=False))
c = W("Don't You could be")
S("84_normal", c, [A("jett", 1.6, 0, -25, "worried", talk=[c, c + 5], clips=[("reachForward", at_frame(3))]), A("pip", -2.2, 0.2, 60, "worried")], cam((-0.6, 4.4, 12), (-0.1, 4.2, 0), (-0.4, 4.4, 10.8), (0, 4.2, 0), 42), vfx=[orbe(SUERTE["color"], (0, (-0.5, 5.4, 1.4), {"scale": 0.9}), core=SUERTE["core"], crackle=True)], shadow=SH(0, 0, 24), **city("VALLEY_DAWN", tower=False))
CARTEL = lambda *k: cosa("shopSign", *k)
POSTE = lambda x=0, z=-1: cosa("signPost", (0, (x, 0, z)))
c = W("Behind him a little"); k = fr(W("under a sign"), c)
S("85_girl", c, [A("kidA", 4, -1, -90, "bigHappy", clips=[("walk", -4)], path=[{"f": 0, "pos": [7, -1]}, {"f": k + 16, "pos": [0, -1]}], scale=[{"f": 0, "v": 0.8}])], cam((-2.6, 3.4, 12), (0.6, 5.4, 0), (-2, 3.2, 11), (0.4, 5.6, 0), 48), vfx=[POSTE(), CARTEL((0, (0, 9.4, -1), {"roll": 0}), (60, (0, 9.4, -1), {"roll": 3}))], shadow=SH(0, 0, 28), **city("VALLEY_DAWN", tower=False))
c = W("The sign creaked")
S("86_creak", c, [A("kidA", 0, -1, 0, "blank", scale=[{"f": 0, "v": 0.8}])], cam((1.4, 4.4, 8.4), (0, 7.4, -1), (1.2, 4.6, 7.8), (0, 7.6, -1), 48), vfx=[POSTE(), CARTEL((0, (0, 9.4, -1), {"roll": 0}), (8, (0, 9.3, -1), {"roll": -12}), (14, (0, 9.3, -1), {"roll": -8}), (22, (0, 9.2, -1), {"roll": -16}))], sfx=[snd("extra/creak", 0, 2)], shadow=SH(0, 0, 26), **city("VALLEY_DAWN", tower=False))
c = W("So I took it"); k = fr(W("took it back"), c) + 4
S("87_took", c, [A("pip", 0, 0, 0, "grittedAngry", clips=[("reachForward", at_frame(0))], glow=[{"f": 0, "v": 0}, {"f": k, "v": 0}, {"f": k + 4, "v": 1}], glowColor=SUERTE["color"])], cam((-2.4, 4.2, 8.4), (0, 4.2, 0.6), (-1.8, 4.2, 7.0), (0, 4.2, 0.6), 44, [shake(k, k + 14, 0.5)]), vfx=[orbe(SUERTE["color"], (0, (1.0, 4.4, 2.6), {"scale": 1.2}), (k, (0.9, 3.7, 1.7), {"scale": 1.0}), (k + 5, (0, 3.4, 0.4), {"scale": 0}), core=SUERTE["core"], crackle=True, light=14)], sfx=[snd("riser_burst", max(0, k - 4), 0)], shadow=SH(0, 0, 22), **city("VALLEY_DAWN", tower=False))
c = W("The sign missed her"); k = fr(W("missed her"), c) + 3
S("88_missed", c, [A("kidA", 2.0, -1, 0, "blank", faces=[(W("by an inch", 1), "hollowShock")], scale=[{"f": 0, "v": 0.8}]), A("pip", -2.2, 0, 20, "blank", faces=[(W("Ow"), "knockedOut")], clips=[("dropBack", W("Ow"))])], cam((0.2, 3.6, 11.4), (0, 4.6, 0), (0.1, 3.6, 10.4), (0, 4.0, 0), 48, [shake(k + 6, k + 20, 0.6)]), vfx=[POSTE(1.8, -0.8), CARTEL((0, (1.8, 9.4, -0.6), {"roll": -10}), (k, (0.9, 6.0, 0.2), {"roll": -50, "ease": "easeInQuad"}), (k + 6, (-2.0, 5.6, 0.3), {"roll": -160}), (k + 16, (-5.0, 0.9, 1.8), {"roll": -180, "yaw": 30, "ease": "easeInQuad"})), crash((-2.2, 4.6, 0.3), k + 6, "wood", colors=["#c8342e", "#fff2d0", "#5a2420"], size=0.6, n=24, dust=False)], sfx=[snd("whoosh_air", k - 3), snd("clap_mitten", k + 6, 4)], shadow=SH(0, 0, 28), **city("VALLEY_DAWN", tower=False))

# ================================================================== one step forward
c = W("The next Gift Day")
S("89_next", c, [A("pip", 0, 20, 180, "worried", clips=[("walk", -6)], path=[{"f": 0, "pos": [0, 22]}, {"f": 60, "pos": [0, 12]}])], cam((1.6, 5.8, 31), (0, 6.0, 0), (1.2, 5.4, 25), (0, 6.0, 0), 54), sfx=[snd("transition", 0, -6)], shadow=SH(0, 14, 40), **STAD)
c = W("Nobody sang Ten")
S("90_nobody", c, [A("pip", 0, 0, 0, "nervous")], cam((0.4, 4.5, 9.4), (0, 4.4, 0), (0.2, 4.5, 8.0), (0, 4.4, 0), 42), crowds=[gente(50, [-16, -18, 16, -8], 0, "calm", 4)], shadow=SH(0, 0, 30), **STAD)
c = W("Ten thousand people looked")
S("91_looked", c, [A("jett", -3.4, -3, 0, "blank"), A("dobbs", 3.4, -3, 0, "blank"), A("nova", 0, -4.4, 0, "blank")], cam((-3, 4.6, 9), (0, 5, -8), (3, 4.6, 9), (0, 5, -8), 52), crowds=[gente(70, [-18, -16, 18, -6.5], 0, "calm", 4)], shadow=SH(0, -4, 40), **STAD)
c = W("and they all took one"); k = fr(W("Forward That's"), c)
S("92_step", c, [A("pip", 0, 8, 180, "worried"), A("jett", -3.2, -4, 0, "neutralTalk", faces=[(W("Forward That's"), "bigHappy")], clips=[("walk", at_frame(k - 3))], path=[{"f": 0, "pos": [-3.2, -4]}, {"f": k - 3, "pos": [-3.2, -4]}, {"f": k + 7, "pos": [-2.8, 1.4]}]), A("dobbs", 3.2, -4, 0, "neutralTalk", faces=[(W("Forward That's"), "bigHappy")], clips=[("walk", at_frame(k - 3))], path=[{"f": 0, "pos": [3.2, -4]}, {"f": k - 3, "pos": [3.2, -4]}, {"f": k + 7, "pos": [2.8, 1.4]}])], {"fov": 52, "keys": [{"f": 0, "pos": [0, 8.6, 27], "target": [0, 6.6, -8]}, {"f": k, "pos": [0, 8.6, 27], "target": [0, 6.6, -8]}, {"f": k + 8, "pos": [0, 7, 20.4], "target": [0, 5.8, -8], "ease": "easeOutQuad"}, {"u": 1, "pos": [0, 6.8, 19.6], "target": [0, 5.6, -8]}], "shake": [shake(k + 6, k + 18, 0.6)]}, vfx=[onda(0, -2, "#ffe8a8", at=k + 6, size=1.6, rocks=0, cracks=False), cosa("duck", (0, (5.6, 0, -2), {"scale": 1.2}), (k + 7, (5.2, 0, 3), {"scale": 1.2}), army=True)], crowds=[gente(64, [-16, -16, 16, -6], 0, "happy", 4, cheer=0.3)], sfx=[snd("hit", k + 6, 2), snd("crowd_cheer", k + 8, -4, dur=1.2)], shadow=SH(0, 0, 46), **STAD)
hud("Forward That's", "The whole city", "1 STEP FORWARD", HUD_OK, 1.2)
c = W("That's really nice"); 
S("93_nice", c, [A("pip", 0, 0, 0, "crying", talk=[c, c + 3], faces=[(W("But seriously"), "worried")]), A("jett", -3.2, -1.4, 20, "bigHappy", clips=[("wave", -5)]), A("dobbs", 3.2, -1.4, -20, "laugh", clips=[("hugOpen", -5)])], cam((0.5, 4.6, 10), (0, 4.2, 0), (0.4, 4.5, 8.4), (0, 4.1, 0), 42), crowds=[gente(40, [-13, -13, 13, -4.5], 0, "happy", 4, cheer=0.5)], sfx=[snd("crowd_cheer", 0, -8, dur=1.0)], shadow=SH(0, 0, 30), **STAD)
c = W("Piano", 1)
S("94_piano", c, [A("pip", -1.6, 0, 8, "blank", clips=[("shrugOut", -3)]), A("jett", -5.0, -1.4, 20, "hollowShock", clips=[("lookUpAwe", -5)]), A("dobbs", 0.8, -2.4, -10, "hollowShock", clips=[("lookUpAwe", -5)])], cam((0.8, 4.0, 14.6), (0.8, 6.4, 0), (0.8, 4.0, 15), (0.8, 5.6, 0), 50), vfx=[cosa("piano", (0, (3.4, 26, 1), {"yaw": 14, "roll": 8}), (20, (3.4, 6.4, 1), {"yaw": 22, "roll": 5, "ease": "easeInQuad"}))], crowds=[gente(40, [-13, -13, 13, -4.5], 0, "panic", 4)], sfx=[snd("whoosh_air", 0, 2)], shadow=SH(0, 0, 30), **STAD)

finish("narration", names=["Jett", "Dobbs", "Pip", "Nova", "Taker"], keys=["piano", "Nine hundred miles", "bad luck", "nine times", "bowling alley", "One step back", "missed him by an inch", "no face", "it keeps", "outrun a duck", "Eleven gifts", "threw a house", "Strike", "whole army", "one step forward", "You missed one", "shook it", "skateboard", "clock tower came along", "Not on me", "It was theirs", "standing in front", "not mine", "landed at once", "popped", "Forward"], endHold=9)
