"""The boy whose cloud only rains on him (24/12, 55 s): Gary, a fire on legs, and the water cycle.
Run: python make_story.py, then scripts/build-video.ts."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *
import historia_kit as H
init(__file__)
shake = lambda f0, f1, a=0.5, d=0.9: {"f0": max(0, f0), "f1": max(0, f0) + max(2, f1 - f0), "ampDeg": [a * 0.6, a], "mode": "alt", "decay": d}
SH = lambda x=0, z=0, e=36: {"focus": [x, 0, z], "extent": e}
town = lambda look="VALLEY_DAY", **p: dict(set="riverTown", lookName=look, setParams=p)
sala = lambda props: dict(set="rainRoom", lookName="INSIDE_WARM", setParams={"props": props})
FIRE = {"lights": {"hemi": {"sky": "#e8a8b0", "ground": "#b06a48", "intensity": 1.45}, "key": {"color": "#ffb070", "intensity": 3.4, "from": [-0.5, 0.55, 0.65], "shadow": True}, "fill": {"color": "#ff8a4a", "intensity": 0.8, "from": [0.5, 0.35, -0.6]}}}
DUSK = dict(look_=FIRE, **town("VALLEY_DUSK"))
BURNT = lambda **p: dict(look_=FIRE, **town("VALLEY_DUSK", scorch=True, **p))
kk = lambda keys: [{"f": k[0], "pos": list(k[1]), **(k[2] if len(k) > 2 else {})} for k in keys]
def gary(*keys, m="flat", **kw):
    """the cloud: keys = (frame, pos, {scale, dark, rain, lid, brow, look...}); m = mouth, or a list of (frame, mouth)"""
    return {"type": "cloudPal", "keys": kk(keys), "mouth": [{"f": 0, "v": m}] if isinstance(m, str) else [{"f": f, "v": v} for f, v in m], **kw}
HAT = dict(hat=[5.2, 1.3])
SOSO = {"rain": 1, "dark": 0.62, "lid": 0.4}
fuego = lambda *keys, **kw: {"type": "fireGiant", "keys": kk(keys), **kw}
charcos = lambda *items, **kw: {"type": "puddles", "items": [list(i) for i in items], **kw}
rio = lambda *keys: {"type": "riverWater", "pos": [0, -34], "size": [190, 14], "keys": [{"f": f, "y": y} for f, y in keys]}
vapor = lambda pos, at, size, dur=40, **kw: {"type": "steamBurst", "pos": list(pos), "at": at, "size": size, "dur": dur, **kw}
SHIRTS = ["#d86a4a", "#4a8ab0", "#f2ead8", "#7ab88a", "#8a5ab0", "#c85a7a", "#5a6aa8"]
gente = lambda n, area, facing=0, mood="calm", seed=3, **kw: {"palette": "water", "count": n, "area": area, "facing": facing, "cheer": kw.pop("cheer", 0), "mood": mood, "seed": seed, "shirts": SHIRTS, **kw}
snd = lambda t, at=0, gain=0, **kw: {"type": t, "at": at, "gain": gain, **kw}

# ================================================================== just me
c = W("My cloud only rains")
S("00_me", c, [A("pip", 0, 2, 0, "awkward", clips=[("armsCrossed", -20)])], cam((0.5, 5.6, 14.5), (0, 5.6, 2), (0.3, 5.5, 13), (0, 5.6, 2), 44), vfx=[gary((0, (0, 8.6, 2), SOSO), **HAT), charcos((0, 2.4, 2.4), keys=[{"f": 0, "level": 1}])], sfx=[snd("extra/rain_light", 0, -4, dur=1.5)], shadow=SH(0, 0, 30), **town())
c = W("Not on my sister"); k = fr(W("Not on the grass"), c); k2 = fr(W("Just me"), c)
S("01_sister", c, [A("pip", 1.7, 2, -14, "awkward"), A("sis", -1.9, 2, 14, "bigHappy", clips=[("wave", -4)])], cam((-0.6, 5.2, 14.5), (-0.4, 5.0, 2), (-0.4, 5.2, 13.6), (-0.2, 5.0, 2), 46), vfx=[gary((0, (1.7, 8.6, 2), SOSO), **HAT), charcos((1.7, 2.4, 1.9), keys=[{"f": 0, "level": 1}])], shadow=SH(0, 0, 30), **town())
c = W("Not on the grass")
S("02_grass", c, [A("pip", 0, 3, 180, "awkward", clips=[("walk", -4)], path=[{"f": 0, "pos": [0, 6]}, {"f": 60, "pos": [0, -1]}])], cam((-3.6, 11, 17), (0, 2.6, 0), (-3, 10, 14), (0, 2.6, -2), 46), vfx=[gary((0, (0, 8.6, 6), SOSO), (60, (0, 8.6, -1), SOSO), **HAT), charcos((0, 6, 1.6), (0, 3.2, 1.8), (0, 0.4, 1.7), keys=[{"f": 0, "level": 1}])], shadow=SH(0, 0, 34), **town())
c = W("Just me")
S("03_just", c, [A("pip", 0, 0, 0, "blank")], cam((0.4, 5.0, 8.6), (0, 5.2, 0), (0.3, 5.0, 7.6), (0, 5.2, 0), 44), vfx=[gary((0, (0, 7.9, 0), {**SOSO, "look": [0, -0.8]}), m="smirk", **HAT)], sfx=[snd("extra/drip", 4, 3)], shadow=SH(0, 0, 22), **town())

# ================================================================== everybody's weather
c = W("Everyone in my town")
S("04_town", c, [A("storm", -2.4, 3, 12, "bigHappy", clips=[("holdUp", -8)]), A("windy", 2.4, 3, -12, "smug", clips=[("holdUp", -4)]), A("bow", 0, 0.4, 0, "bigHappy", clips=[("wave", -8)])], cam((-5, 12, 30), (0, 6, -10), (-1, 5.6, 17), (0, 6, 0), 52, ease="easeInOutSine"), vfx=[{**gary((0, (-2.4, 9.2, 3), {"dark": 1, "rain": 1, "scale": 0.7}), fall="bolt"), "face": False}, {"type": "twister", "keys": [{"f": 0, "pos": [2.4, 7.4, 3], "scale": 0.7}]}, {"type": "rainbow", "pos": [0, 5.6, -0.4], "radius": 2.6, "keys": [{"f": 0, "grow": 0}, {"f": 22, "grow": 1}]}], sfx=[snd("transition", 0, -5)], shadow=SH(0, 0, 40), **town())
c = W("is born with some"); 
S("05_born", c, [A("snow", 0, 0, 0, "bigHappy", clips=[("holdUp", -6)]), A("sis", 3.4, -1.6, -20, "laugh")], cam((-1.6, 4.4, 12), (0.6, 5.6, 0), (-1.2, 4.4, 11), (0.6, 5.6, 0), 46), vfx=[{**gary((0, (0, 9.4, 0), {"rain": 1, "scale": 0.9}), fall="snow"), "face": False}], shadow=SH(0, 0, 26), **town())
c = W("Marlo got sunshine")
S("06_marlo", c, [A("marlo", 0, 0, 0, "smug", clips=[("presentPlate", at_frame(3))])], cam((-1.4, 4.0, 11), (0.2, 5.4, 0), (-1, 4.0, 9.8), (0.2, 5.4, 0), 46), vfx=[{"type": "miniSun", "keys": [{"f": 0, "pos": [0, 8.4, 0], "scale": 0.4}, {"f": 8, "pos": [0, 8.4, 0], "scale": 1.1}]}], sfx=[snd("bell_pop", 2, -4)], shadow=SH(0, 0, 24), **town())
c = W("He sells tans")
S("07_tans", c, [A("marlo", 7.6, 1.6, -40, "evilGrin", clips=[("presentPlate", -8)]), A("sis", 2.6, 4.4, 115, "bigHappy", clips=[("reachForward", at_frame(3))])], cam((-1.6, 5.4, 15), (4.6, 4.8, 2.6), (-1.0, 5.2, 13.8), (4.8, 4.8, 2.6), 48), vfx=[{"type": "miniSun", "keys": [{"f": 0, "pos": [7.2, 8.9, 1.2], "scale": 0.7}]}], sfx=[snd("money", 10, -3)], shadow=SH(4, 2, 26), **town())
hud("two dollars", "Marlo's tans", "$2", HUD_OK, 0.9)
c = W("I got Gary")
S("08_gary", c, [], cam((1.4, 5.4, 9), (0, 5.4, 0), (0.6, 5.4, 6.6), (0, 5.4, 0), 40), vfx=[gary((0, (0, 5.4, 0), {"dark": 0.6, "lid": 0.4}), (14, (0, 5.4, 0), {"dark": 0.6, "lid": 0.55, "look": [0.3, 0]}))], sfx=[snd("pop_b", 0, -3)], shadow=SH(0, 0, 20), **town())
hud("Gary", "My weather", "GARY", HUD_INFO, 0.9)

# ================================================================== what he has rained on
c = W("He has rained")
S("09_homework", c, [A("pip", 0, -1, 0, "crying", clips=[("armsUp", at_frame(8))])], cam((1.6, 6.6, 11), (0, 5.2, 0), (1.0, 6.4, 9.6), (0, 5.0, 0), 48), vfx=[gary((0, (0, 9.0, 0.6), {"rain": 1, "dark": 0.45, "lid": 0.4}), floor=3), charcos((0, 1.7, 1.3), keys=[{"f": 0, "level": 1}], y=3.05)], sfx=[snd("extra/rain_light", 0, -4, dur=1.2)], shadow=SH(0, 0, 22), **sala("desk"))
c = W("my haircut")
S("10_haircut", c, [A("pip", 0, 0, 0, "deadpan", clips=[("sit", -30)])], cam((-1.2, 5.0, 10), (0, 5.0, 0), (-0.8, 5.0, 9), (0, 5.0, 0), 46), vfx=[gary((0, (0, 8.2, 0), {**SOSO, "look": [0, -0.6]}), m="smirk", **HAT)], sfx=[snd("extra/drip", 6, 3)], shadow=SH(0, 0, 20), **sala("barber"))
c = W("and every birthday cake"); 
S("11_cake", c, [A("pip", 0, -1.6, 0, "bigHappy", faces=[(W("cake"), "crying")])], cam((1.4, 5.6, 12), (0, 4.8, 0), (0.9, 5.2, 9.6), (0, 4.8, 0), 46), vfx=[gary((0, (0, 11.4, 1.6), {"rain": 0, "dark": 0.4, "lid": 0.4}), (10, (0, 8.4, 1.6), {"rain": 0, "dark": 0.4, "lid": 0.4, "ease": "easeOutQuad"}), (14, (0, 8.4, 1.6), {"rain": 1, "dark": 0.5, "lid": 0.4}), floor=3.6), charcos((0, 1.8, 3.4), keys=[{"f": 14, "level": 0}, {"f": 40, "level": 1}], y=0.03)], sfx=[snd("extra/splash", 14, -8), snd("extra/hiss", 16, -8)], shadow=SH(0, 0, 22), **sala("cake"))
c = W("You're welcome")
S("12_welcome", c, [], cam((-1.0, 7.2, 7.0), (0, 7.2, 1), (-0.6, 7.2, 6.2), (0, 7.2, 1), 40), vfx=[gary((0, (0, 7.2, 1), {"dark": 0.62, "lid": 0.45}), m="smirk", talkWords=[c, c + 1])], shadow=SH(0, 0, 20), **sala("cake"))

# ================================================================== the fire
c = W("Then one summer"); k = fr(W("dried up"), c)
S("13_dried", c, [], cam((2.6, 8, -34), (30, -3, -34), (3.4, 6, -34), (26, -3.4, -34), 58, ease="easeInOutSine"), vfx=[rio((0, -0.9), (6, -1.1), (max(14, k + 2), -3.7))], sfx=[snd("transition", 0, -6), snd("extra/drip", k + 10, 3)], shadow=SH(0, -34, 50), **town())
c = W("and a fire came")
S("14_fire", c, [], {"fov": 52, "keys": [{"f": 0, "pos": [1, 5, -2], "target": [0, 8, -60]}, {"u": 1, "pos": [1, 4.4, -8], "target": [0, 13, -70]}], "shake": [shake(4, 60, 0.35, 0.995)]}, vfx=[fuego((0, (4, -30, -110)), (26, (4, 0, -104), {"ease": "easeOutQuad"})), chispas("#ff9a4a", centre=(0, 10, -30), box_=(50, 24, 40), count=110)], sfx=[snd("extra/fire", 0, 2), snd("riser_fear", 0, -8)], shadow=SH(0, -30, 60), **DUSK)
c = W("It had legs")
S("15_legs", c, [], cam((-1, 2.2, -40), (4, 5, -62), (-1, 2.0, -39), (4, 6.4, -60), 56, [shake(2, 14, 0.8), shake(18, 32, 0.8)]), vfx=[fuego((0, (4, 0, -72), {"walk": 0, "stride": 9}), (34, (4, 0, -58), {"walk": 2, "stride": 9})), onda(2, -60, "#ffb060", at=3, size=1.2, rocks=0)], sfx=[snd("hit", 2, 2), snd("hit", 18, 2)], shadow=SH(2, -60, 40), **DUSK)
c = W("and it was taller")
S("16_taller", c, [], cam((3, 3, -14), (-4, 14, -58), (2, 3, -10), (-3, 17, -58), 58, [shake(0, 60, 0.3, 0.995)]), vfx=[fuego((0, (4, 0, -56), {"open": 0.1, "look": [-0.5, -0.4]}), (24, (4, 0, -56), {"open": 1, "look": [0, -0.5]}))], sfx=[snd("extra/roar", 6, 0)], shadow=SH(0, -50, 60), **DUSK)
hud("taller than the church", "The fire", "BIGGER", HUD_DANGER, 1.1)
c = W("The storm kids went")
S("17_kids", c, [A("storm", 0, 6, 180, "grittedAngry", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [0, 8]}, {"f": 36, "pos": [0, -12]}]), A("snow", -3, 7, 180, "grittedAngry", clips=[("runLeaning", -9)], path=[{"f": 0, "pos": [-3, 9]}, {"f": 36, "pos": [-3, -10]}]), A("windy", 3, 7, 180, "grittedAngry", clips=[("runLeaning", -14)], path=[{"f": 0, "pos": [3, 9]}, {"f": 36, "pos": [3, -10]}])], cam((1.5, 5.4, 23), (0, 10, -30), (1.5, 5.0, 14), (0, 12, -44), 56), vfx=[fuego((0, (0, 0, -52))), {**gary((0, (0, 9, 8), {"dark": 1, "rain": 1, "scale": 0.8}), (36, (0, 9, -12), {"dark": 1, "rain": 1, "scale": 0.8}), fall="bolt"), "face": False}, {**gary((0, (-3, 8.6, 9), {"rain": 1, "scale": 0.7}), (36, (-3, 8.6, -10), {"rain": 1, "scale": 0.7}), fall="snow"), "face": False}, {"type": "twister", "keys": [{"f": 0, "pos": [3, 7, 9], "scale": 0.7}, {"f": 36, "pos": [3, 7, -10], "scale": 0.7}]}], sfx=[snd("whoosh_quick", 0), snd("extra/thunder", 8, -7)], shadow=SH(0, -4, 44), **DUSK)
c = W("Nine hundred gallons")
S("18_gallons", c, [A("storm", 0, -14, 180, "grittedAngry", clips=[("castUpBoth", -3)])], cam((7, 3, -3), (0, 11, -34), (6, 3, -4), (0, 13, -36), 58), vfx=[fuego((0, (0, 0, -54), {"look": [0, -0.6]})), {"type": "waterShot", "from": [0, 7, -15], "to": [0, 20, -46], "on": [0, 60], "width": 3.2, "bow": 5, "grow": 14}], sfx=[snd("extra/splash", 0, 2)], shadow=SH(0, -20, 50), **DUSK)
hud("Nine hundred gallons", "Storm kids", "900 GALLONS", HUD_INFO, 1.1)
c = W("and it turned to"); k = fr(W("before it touched"), c)
S("19_steam", c, [A("storm", 0, -14, 180, "hollowShock", clips=[("startle", W("before it touched"))])], cam((-5, 3, 0), (0, 14, -40), (-4, 3, 2), (0, 15, -40), 58), vfx=[fuego((0, (0, 0, -54), {"brow": -1}), (k + 10, (0, 0, -54), {"brow": -0.4, "open": 0.4})), {"type": "waterShot", "from": [0, 7, -15], "to": [0, 15, -36], "on": [-20, k + 6], "width": 3.0, "bow": 4, "grow": 4}, vapor((0, 15, -39), 0, 11, 60, rise=9, color="#fff0e4")], sfx=[snd("extra/hiss", 0, 3)], shadow=SH(0, -20, 50), **DUSK)
c = W("Marlo tried to help")
S("20_help", c, [A("marlo", 0, -12, 180, "grittedAngry", clips=[("castForward", at_frame(3))])], cam((4.6, 3.4, -2), (0, 9, -34), (4, 3.4, -3), (0, 11, -34), 56), vfx=[fuego((0, (0, 0, -54), {"look": [0, -0.6]})), {"type": "miniSun", "keys": [{"f": 0, "pos": [0, 8.4, -12], "scale": 1}, {"f": 12, "pos": [0, 9, -13], "scale": 2.2, "gain": 1.6}]}, haz(0, -50, "#ffd85a", start=60)], sfx=[snd("riser_burst", 2, -3)], shadow=SH(0, -20, 46), **DUSK)
c = W("That made it worse")
S("21_worse", c, [A("marlo", 0, -10, 0, "awkward", clips=[("shrugOut", at_frame(6))])], cam((0.6, 4.4, 1), (0, 11, -20), (0.4, 4.2, 2), (0, 13, -20), 58, [shake(2, 30, 0.8, 0.96)]), vfx=[fuego((0, (0, 0, -46), {"scale": 1.0, "grow": 1}), (12, (0, 0, -46), {"scale": 1.35, "grow": 1.2, "open": 0.9, "ease": "easeOutCubic"})), chispas("#ffb04a", centre=(0, 12, -20), box_=(30, 24, 30), count=130)], sfx=[snd("extra/fire", 0, 4), snd("extra/roar", 3, 0)], shadow=SH(0, -20, 46), **DUSK)

# ================================================================== on me
c = W("Do something")
S("22_do", c, [A("pip", 0, 0, 14, "scream", talk=[c, c + 1], clips=[("yell", -5)])], cam((-0.4, 4.6, 9.6), (0, 5.6, 0), (-0.3, 4.6, 8.6), (0, 5.6, 0), 46), vfx=[gary((0, (0, 8.4, 0), {**SOSO, "look": [0, -0.8]}), **HAT), chispas("#ff9a4a", centre=(0, 6, -4), box_=(18, 14, 14), count=70)], shadow=SH(0, 0, 24), **BURNT())
c = W("I only rain on")
S("23_only", c, [], cam((0.8, 6.2, 6.6), (0, 7.4, 0), (0.6, 6.2, 5.8), (0, 7.4, 0), 40), vfx=[gary((0, (0, 7.4, 0), {"dark": 0.4, "lid": 0.4, "look": [0.2, -0.6], "rain": 1}), talkWords=[c, c + 4]), chispas("#ff9a4a", centre=(0, 6, -4), box_=(18, 14, 14), count=70)], sfx=[snd("extra/drip", 24, 2)], shadow=SH(0, 0, 20), **BURNT())
c = W("I looked at the fire")
S("24_look", c, [A("pip", 1.6, 0, 180, "blank")], cam((3.6, 5.4, 8), (0, 9, -20), (3.2, 5.2, 6.6), (0, 11, -24), 54), vfx=[fuego((0, (-3, 0, -48), {"open": 0.2, "walk": 0, "stride": 6}), (60, (-3, 0, -44), {"open": 0.4, "walk": 1, "stride": 6})), gary((0, (1.6, 8.4, 0), {**SOSO}), **HAT)], sfx=[snd("riser", 0, -8)], shadow=SH(0, -6, 40), **BURNT())
c = W("Right I said")
S("25_right", c, [A("pip", 0, 0, 0, "blank", talk=[c, c], faces=[(W("On me", 1), "smug")])], cam((-0.6, 4.4, 7), (0, 4.4, 0), (-0.4, 4.4, 6), (0, 4.4, 0), 42), vfx=[gary((0, (0, 8.0, 0), {**SOSO}), **HAT), chispas("#ff9a4a", centre=(0, 6, -4), box_=(18, 14, 14), count=70)], shadow=SH(0, 0, 20), **BURNT())
c = W("On me", 1)
S("26_onme", c, [A("pip", 0, 0, 0, "evilGrin", talk=[c, c + 1], clips=[("heroStance", -3)])], cam((1.8, 2.6, 7.4), (0, 5.4, 0), (1.5, 2.6, 6.8), (0, 5.6, 0), 48), vfx=[gary((0, (0, 8.2, 0), {**SOSO, "look": [0, -0.8]}), (8, (0, 8.2, 0), {"rain": 1, "dark": 0.4, "lid": 0, "brow": 1, "look": [0, -0.9]}), m=[(0, "flat"), (8, "o")], **HAT)], sfx=[snd("hit", 2, -4)], shadow=SH(0, 0, 22), **BURNT())
c = W("So I ran"); k = fr(W("and I hugged"), c)
S("27_ran", c, [A("pip", 0, 10, 180, "grittedAngry", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [0, 12]}, {"f": 40, "pos": [0, -16]}])], {"fov": 58, "keys": [{"f": 0, "pos": [2.6, 4, 21], "target": [0, 10, -10]}, {"f": 40, "pos": [2.2, 3.6, -5], "target": [0, 13, -36]}], "shake": [shake(0, 40, 0.3, 0.995)]}, vfx=[fuego((0, (0, 0, -48), {"look": [0, -0.6], "open": 0.6}), (40, (0, 0, -44), {"look": [0, -0.9], "open": 1})), gary((0, (0, 9, 12.6), {**SOSO, "lid": 0, "brow": 1}), (40, (0, 9, -14.6), {**SOSO, "lid": 0, "brow": 1}), m="o", floor=0)], sfx=[snd("whoosh_quick", 0, 1), snd("extra/fire", 6, -2)], shadow=SH(0, -4, 44), **BURNT())
c = W("and I hugged its")
S("28_hug", c, [A("pip", 0, -40.6, 180, "grittedAngry", clips=[("hug", -4)])], cam((7, 3.4, -31), (0.6, 5, -43), (6, 3.2, -32), (0.6, 5, -43), 52, [shake(2, 14, 0.6)]), vfx=[fuego((0, (-3.4, 0, -44), {"look": [0.4, -1], "brow": 0.6})), vapor((-1.6, 2, -43), 3, 2.0, 40, opacity=0.55), gary((0, (0, 10.6, -40), {**SOSO, "lid": 0}), m="o", **HAT)], sfx=[snd("clap_mitten", 2, 2), snd("extra/hiss", 4, 0)], shadow=SH(0, -40, 34), set="riverTown", lookName="VALLEY_DUSK", look_=FIRE, setParams={"scorch": True})

# ================================================================== the whole sky
c = W("And Gary came with")
S("29_came", c, [], cam((-2.6, 9, -30), (0, 11, -40), (-2, 9.4, -31.6), (0, 11.2, -40), 46), vfx=[gary((0, (0, 11, -39), {"rain": 0.6, "dark": 0.5, "lid": 0.4}), (12, (0, 11, -39), {"rain": 1, "dark": 1, "lid": 0.15, "brow": -1, "scale": 1.3}), m=[(0, "flat"), (12, "grin")], floor=0), fuego((0, (-6, 0, -58)))], sfx=[snd("extra/thunder", 10, 0)], shadow=SH(0, -40, 34), **BURNT())
c = W("He rained like the")
S("30_rained", c, [A("pip", 0, -37, 180, "scream", clips=[("hug", -9)])], cam((3.4, 4, -15), (-1, 18.5, -42), (3, 3.4, -12), (-1, 19.5, -42), 64, [shake(0, 60, 0.4, 0.995)]), vfx=[fuego((0, (-3, 0, -44), {"brow": 1, "open": 0.9, "heat": 1}), (50, (-3, 0, -44), {"brow": 1, "open": 1, "heat": 0.7, "handL": [-9, 26, 6], "handR": [9, 26, 6]}), light=22), gary((0, (-1, 36, -40), {"rain": 1, "dark": 1, "scale": 5, "pitch": 32, "lid": 0.1, "brow": -1}), m="shout", drops=900, dropSize=2.4, fallSpeed=2, bolts=[6, 24], floor=0), vapor((-2, 10, -42), 4, 10, 60, loop=True)], sfx=[snd("extra/rain_heavy", 0, 3, dur=2), snd("extra/thunder", 6, 0)], shadow=SH(0, -36, 60), **BURNT())
hud("the whole sky was his", "Gary", "WHOLE SKY", HUD_MAGIC, 1.1)
c = W("The fire got smaller"); k = fr(W("and so did Gary"), c)
S("31_smaller", c, [A("pip", 2.9, -33, 200, "grittedAngry")], cam((2.4, 4.4, -18), (-0.6, 10, -42), (2.2, 4.2, -21), (-0.6, 7, -42), 56), vfx=[fuego((0, (-3, 0, -43), {"heat": 0.7, "scale": 0.8, "brow": 1}), (k + 6, (-3, 0, -43), {"heat": 0.5, "scale": 0.3, "brow": 1, "ease": "easeInOutSine"}), light=22), gary((0, (-1, 28, -42), {"rain": 1, "dark": 0.9, "scale": 4, "brow": -1}), (k + 6, (-1, 14, -42), {"rain": 1, "dark": 0.6, "scale": 1.7, "brow": 0.4}), m="flat", drops=500, dropSize=1.6, floor=0), vapor((-2, 5, -42), 0, 6, 50, loop=True)], sfx=[snd("extra/hiss", 0, 2), snd("extra/rain_light", 0, -2, dur=1.4)], shadow=SH(0, -36, 44), **BURNT())
c = W("and so did Gary")
S("32_didgary", c, [], cam((1.4, 7, -31), (0, 7.6, -40), (1, 7, -32.6), (0, 7.4, -40), 42), vfx=[gary((0, (0, 7.8, -40), {"rain": 0.8, "dark": 0.3, "scale": 1.1, "brow": 1, "lid": 0.2}), (34, (0, 7.4, -40), {"rain": 0.3, "dark": 0.1, "scale": 0.45, "brow": 1, "lid": 0.4}), m="wobble", floor=0)], sfx=[snd("extra/drip", 8, 2)], shadow=SH(0, -40, 26), **BURNT())
c = W("When the last flame"); k = fr(W("went out"), c)
S("33_last", c, [A("pip", 2.7, -41.6, 250, "blank")], cam((0.2, 3.0, -30.6), (0.6, 3.4, -41), (0.2, 2.8, -31.8), (0.6, 3.3, -41), 44), vfx=[fuego((0, (-0.6, 0, -41), {"heat": 0.6, "scale": 0.09, "brow": 1}), (k, (-0.6, 0, -41), {"heat": 0.3, "scale": 0.05, "brow": 1}), (k + 4, (-0.6, 0, -41), {"heat": 0, "scale": 0.001}), light=8), gary((0, (-0.6, 5.6, -41), {"rain": 0.5, "scale": 0.3, "lid": 0.3}), (k + 3, (-0.6, 5.4, -41), {"rain": 0.2, "scale": 0.14, "lid": 0.8}), (k + 9, (-0.6, 5.4, -41), {"rain": 0, "scale": 0.001}), m="smile", floor=0), vapor((-0.6, 0.6, -41), k, 1.3, 34)], sfx=[snd("extra/hiss", k, -2)], shadow=SH(0, -40, 24), **town("VALLEY_DAWN", scorch=True))
c = W("I looked up")
S("34_lookup", c, [A("pip", 0, -37, 0, "worried", clips=[("lookUpAwe", at_frame(0))])], cam((-0.8, 10.6, -31.4), (0, 4.4, -37), (-0.6, 10.2, -31.8), (0, 4.4, -37), 46), shadow=SH(0, -37, 24), **town("VALLEY_DAWN", scorch=True))
c = W("Nothing there")
S("35_nothing", c, [A("pip", 0, -20, 180, "worried", clips=[("lookUpAwe", -20)])], cam((0, 2.4, -8), (0, 14, -40), (0, 2.4, -6.6), (0, 16, -40), 58), shadow=SH(0, -20, 30), **town("VALLEY_DAWN", scorch=True))
c = W("I was dry"); k = fr(W("I hated it"), c)
S("36_dry", c, [A("pip", 0, 0, 0, "blank", clips=[("lookHands", at_frame(2))])], cam((1.8, 5.2, 12), (0, 4.8, 0), (0.6, 4.8, 8), (0, 4.4, 0), 44, ease="easeInOutSine"), shadow=SH(0, 0, 24), **town("VALLEY_DAWN", scorch=True))
c = W("I hated it")
S("37_hated", c, [A("pip", 0, 0, 0, "crying", clips=[("sadSlump", -9)])], cam((-0.4, 4.4, 7), (0, 4.0, 0), (-0.3, 4.3, 6.4), (0, 3.9, 0), 42), shadow=SH(0, 0, 22), **town("VALLEY_DAWN", scorch=True))

# ================================================================== the water cycle
PUD = [(-1.6, 3, 2.0), (2.2, 0.6, 1.7), (-0.6, -3, 1.9), (3, -7, 1.6), (-2.6, -8, 1.8), (0.6, 6.6, 1.5)]
c = W("The next morning"); k = fr(W("and every puddle"), c)
S("38_morning", c, [], cam((-4, 3.4, 13), (1, 3.4, -6), (-3, 2.6, 11), (1, 2.6, -6), 52), vfx=[charcos(*PUD, keys=[{"f": 0, "level": 1}]), chispas("#fff0c0", centre=(0, 4, 0), box_=(20, 8, 20), count=60)], sfx=[snd("extra/drip", 10, 2)], shadow=SH(0, 0, 34), **town("VALLEY_DAY", scorch=True, green=0.35))
c = W("and every puddle"); k = fr(W("began to rise"), c)
S("39_rise", c, [A("pip", 0, -1, 0, "blank", faces=[(W("began"), "starStruck")], clips=[("lookUpAwe", W("to rise"))])], cam((1.6, 2.6, 12), (0, 3.4, 0), (1.2, 3.2, 11), (0, 5.4, 0), 50, ease="easeInOutSine"), vfx=[charcos(*PUD, keys=[{"f": 0, "level": 1}, {"f": k, "level": 0.95}, {"f": k + 40, "level": 0.3}]), {"type": "risingDrops", "n": 420, "box": [12, 14], "centre": [0, 0, 0], "at": max(0, k - 14), "spread": 40, "speed": 0.17, "size": 0.1}], sfx=[snd("riser", 0, -6), snd("bell_pop", k, -6)], shadow=SH(0, 0, 30), **town("VALLEY_DAY", scorch=True, green=0.35))
c = W("Then something cold"); k = fr(W("on my nose"), c)
S("40_nose", c, [A("pip", 0, 0, 0, "blank", faces=[(W("on my nose"), "hollowShock")])], cam((0.6, 4.8, 5.6), (0, 4.5, 0), (0.4, 4.7, 4.6), (0, 4.4, 0), 40), vfx=[{"type": "luckProp", "kind": "drop", "keys": [{"f": 0, "pos": [0.06, 14, 0.95]}, {"f": max(2, k - 8), "pos": [0.06, 14, 0.95]}, {"f": k + 3, "pos": [0.06, 4.55, 0.95], "ease": "easeInQuad"}, {"f": k + 4, "pos": [0.06, 4.55, 0.95], "scale": 0.01}]}, {"type": "smash", "kind": "water", "pos": [0.06, 4.4, 0.9], "at": k + 3, "size": 0.3, "power": 0.25, "n": 6, "dust": False}], sfx=[snd("extra/drip", k + 3, 6)], shadow=SH(0, 0, 20), **town("VALLEY_DAY", scorch=True, green=0.5))
c = W("Miss me")
S("41_miss", c, [], cam((0.9, 5.4, 6.4), (0, 6.4, 0), (0.6, 5.4, 5.6), (0, 6.4, 0), 40), vfx=[gary((0, (0, 9.4, 0), {"dark": 0.5, "lid": 0.4, "scale": 0.7}), (6, (0, 6.3, 0), {"dark": 0.5, "lid": 0.35, "scale": 0.95, "look": [0, -0.3], "ease": "easeOutCubic"}), m="smirk", talkWords=[c, c + 1])], sfx=[snd("pop_b", 2, 0)], shadow=SH(0, 0, 20), **town("VALLEY_DAY", scorch=True, green=0.5))
c = W("Now he's a hundred")
S("42_hundred", c, [A("pip", 0, 3, 0, "laugh", clips=[("armsUp", -5)])], cam((0, 3, 16), (0, 8, -4), (0, 9, 40), (0, 17, -10), 58, ease="easeInOutSine"), vfx=[rio((0, -0.8)), gary((0, (0, 33, -14), {"scale": 11, "lid": 0.4, "dark": 0.5, "rain": 0.0}), m="smirk")], sfx=[snd("riser_burst", 0, -3), snd("extra/thunder", 10, -8)], shadow=SH(0, 0, 60), **town("VALLEY_DAY", green=0.9, tank="FULL"))
hud("a hundred feet wide", "Gary", "100 FEET", HUD_INFO, 1.3)
c = W("and I do my homework")
S("43_river", c, [A("pip", 0, -33.6, 0, "bigHappy", clips=[("sit", -30)])], cam((-3.4, 5.0, -21), (0, 2.6, -34), (-2.6, 4.6, -22.6), (0, 2.6, -34), 50), vfx=[rio((0, -0.75)), {"type": "luckProp", "kind": "deskBoat", "keys": [{"f": 0, "pos": [0, -0.75, -33], "roll": -2}, {"f": 30, "pos": [0, -0.65, -33], "roll": 2}, {"f": 60, "pos": [0, -0.75, -33], "roll": -2}]}, gary((0, (0, 13, -34), {"scale": 2.4, "rain": 1, "dark": 0.5, "lid": 0.4}), m="smirk", drops=300, floor=-0.7)], sfx=[snd("extra/splash", 0, -8), snd("extra/rain_light", 0, -6, dur=1.4)], shadow=SH(0, -33, 30), set="riverTown", lookName="VALLEY_DAY", setParams={"green": 0.9, "tank": "FULL", "noBridge": True})
c = W("so the river is")
S("44_back", c, [], cam((2.6, 7, -34), (30, 0, -36), (3.4, 5.6, -34), (30, 1, -36), 58, ease="easeInOutSine"), vfx=[rio((0, -1.8), (24, -0.7)), {"type": "rainbow", "pos": [95, -6, -36], "yaw": 90, "radius": 30, "width": 1.0, "keys": [{"f": 0, "grow": 0}, {"f": 24, "grow": 1}]}], sfx=[snd("extra/splash", 2, -2)], shadow=SH(0, -34, 60), **town("VALLEY_DAY", green=1, tank="FULL"))
c = W("Rain on my garden")
S("45_garden", c, [A("marlo", 0, 0, 0, "angryTalk", talk=[c, c + 3], clips=[("pointUp", at_frame(3))]), A("pip", -3.4, -1, 30, "bigHappy", clips=[("rest", -5)])], cam((0.4, 3.6, 13.4), (-1.2, 6.0, 0), (0.3, 3.6, 12.4), (-1.2, 6.2, 0), 50), vfx=[{"type": "miniSun", "keys": [{"f": 0, "pos": [0, 8.2, 0], "scale": 0.8}]}, gary((0, (-3.4, 10.6, -1), {"scale": 1.4, "rain": 1, "dark": 0.5, "lid": 0.4, "look": [0.6, -0.4]}), hat=[5.2, 1.3])], shadow=SH(0, 0, 26), **town("VALLEY_DAY", green=1, tank="FULL"))
c = W("Sorry says my cloud")
S("46_sorry", c, [A("pip", 0, 2, 0, "awkward", clips=[("armsCrossed", -20)])], cam((0.5, 5.7, 12.4), (0, 5.8, 2), (0.4, 5.6, 14.5), (0, 5.6, 2), 44), vfx=[gary((0, (0, 8.6, 2), {**SOSO, "rain": 0}), (9, (0, 8.6, 2), {**SOSO, "rain": 0, "look": [0.4, -0.2]}), (13, (0, 8.6, 2), SOSO), m="smirk", talkWords=[c, c], **HAT), charcos((0, 2.4, 2.4), keys=[{"f": 10, "level": 0.6}, {"f": 30, "level": 1}])], sfx=[snd("extra/rain_light", 13, -3, dur=1.0)], shadow=SH(0, 0, 30), **town("VALLEY_DAY", green=1, tank="FULL"))

finish("narration", names=["Gary", "Marlo"], keys=["rains on me", "Gary", "birthday cake", "a fire", "It had legs", "taller than the church", "steam", "made it worse", "hugged its leg", "whole sky was his", "Nothing there", "hated it", "began to rise", "Miss me", "hundred feet wide", "Sorry"], endHold=9)
