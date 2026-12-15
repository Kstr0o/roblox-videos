"""Builds story.json for "candle-wall" (family story of the 15/12 batch): a chapel candle for everyone; grandpa's is the biggest."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
WARM = look(sky=("#0c0a14", "#2a1a24"), hemi=1.4, keyI=1.8, bloom=0.7, tint=(1.08, 1.0, 0.9), hemiSky="#e8c8a0", keyColor="#ffd0a0", fog="#2a1a14", ground="#3a2a20")
NIGHT = look(sky=("#0a1226", "#26365a"), hemi=1.5, keyI=1.9, bloom=0.6, tint=(0.97, 1.0, 1.08), hemiSky="#8a9cd0", keyColor="#c8d4ff", fog="#1c2640", haze="#2c3c62", ground="#202838")
CH = dict(set="chapel", lookName="NIGHT_BLUE", look_=WARM, shadow={"focus": [0, 0, -6], "extent": 34})
ST = dict(set="suburbStreet", lookName="NIGHT_BLUE", look_=NIGHT, setParams={"lamps": True})
PK = dict(set="park", lookName="NIGHT_BLUE", look_=NIGHT, setParams={"lamps": True})
DAY = dict(set="suburbStreet", lookName="DAY_SUN")
BOX = dict(prop="gift", propColor="#c0302a")      # grandpa's red toolbox


def wall_flames(size=0.32, every=1):
    """flames on the chapel's candle wall (same candle formula as src/engine/sets/chapel.ts)"""
    out = []
    for t in range(3):
        for i in range(0, 14, every):
            h = 0.5 + 0.2 * ((i * 7 + t * 3) % 3)
            out.append({"type": "flame", "pos": [round(-10.4 + i * 1.6, 2), round(1.4 * (t + 1) + 0.2 + h + 0.18, 2), round(-9.4 - t * 1.2, 2)], "size": size * (0.8 + 0.25 * ((i + t) % 3)), "light": 0})
    return out


def special(pip=0.3, grandpa=1.6, mayor=0.8):
    """the three candles on stands in front of the wall, with name plates"""
    items, fl = [], []
    for x, name, s, h in ((-3.0, "PIP", pip, 0.6), (1.6, "OTTO", grandpa, 1.6), (5.6, "MAYOR", mayor, 1.1)):
        items += [cyl((x, 1.2, -6.6), (0.5, 2.4), "#3a2a22"), cyl((x, 2.4 + h / 2, -6.6), (0.28, h), "#f2e8d0"),
                  box((x, 1.4, -5.65), (1.8, 0.6, 0.1), "#b8903a", text=name, textColor="#2a1a10")]
        fl.append({"type": "flame", "pos": [x, 2.4 + h + 0.1 + s * 0.3, -6.6], "size": s, "light": 6 if s > 1 else 0})
    return [props(*items)] + fl


CHAPEL = lambda **kw: wall_flames() + special(**kw)
SIGNB = props(box((-10, 6.5, -12), (6, 2.2, 0.3), "#3a2a1a", text="BAKERY", textColor="#f2d8a0", trim="#d8a83a"), cyl((-12.6, 3.8, -12), (0.12, 7.6), "#3a3a3a"), cyl((-7.4, 3.8, -12), (0.12, 7.6), "#3a3a3a"))
STOP = props(box((10.5, 7.2, -10), (3.4, 0.3, 7), "#4a5a6a"), box((11.8, 3.6, -10), (0.3, 7, 7), "#9ab0c8", glow=0.1), cyl((9.2, 3.6, -7), (0.12, 7.2), "#5a5a62"), cyl((9.2, 3.6, -13), (0.12, 7.2), "#5a5a62"),
             box((10.6, 7.2, -10), (1.4, 0.32, 1.6), "#141414"))
STOP_FIXED = props(box((10.5, 7.2, -10), (3.4, 0.3, 7), "#4a5a6a"), box((11.8, 3.6, -10), (0.3, 7, 7), "#9ab0c8", glow=0.1), cyl((9.2, 3.6, -7), (0.12, 7.2), "#5a5a62"), cyl((9.2, 3.6, -13), (0.12, 7.2), "#5a5a62"))
FLASH = lambda x, y, z: [props(cyl((x, y, z), (0.12, 0.6), "#2a2a2a", rotX=90)), {"type": "burst", "pos": [x, y, z + 0.4], "color": "#fff4c0", "at": 0, "count": 1, "core": 1, "ringSize": 0.1, "light": 7}]
HX, HZ = 6, -16                                              # grandpa's cottage in the park
HOUSE = lambda hole=True, ladder=False: props(
    box((HX, 3.5, HZ), (10, 7, 8), "#e8d8b8"), box((HX - 2.5, 8.8, HZ), (6.4, 0.6, 9), "#8a3a2a", rotZ=35), box((HX + 2.5, 8.8, HZ), (6.4, 0.6, 9), "#8a3a2a", rotZ=-35),
    box((HX, 2.2, HZ + 4.05), (2, 4.4, 0.2), "#6a4a30"), box((HX - 3, 3.4, HZ + 4.05), (2, 2, 0.2), "#3a4a6a", glow=0.15), box((HX + 3, 3.4, HZ + 4.05), (2, 2, 0.2), "#ffd890", glow=0.6),
    *([box((HX + 2.5, 9.0, HZ + 1), (1.8, 0.7, 2.2), "#141414", rotZ=-35)] if hole else [box((HX + 2.5, 9.0, HZ + 1), (1.9, 0.72, 2.3), "#c8a070", rotZ=-35)]),
    *([cyl((HX - 5.9, 4.6, HZ + 4.4), (0.12, 9.5), "#9a7a4a", rotZ=-12), cyl((HX - 4.5, 4.6, HZ + 4.4), (0.12, 9.5), "#9a7a4a", rotZ=-12)] +
      [box((HX - 6.0 + k * 0.25, 0.8 + k, HZ + 4.4), (1.6, 0.12, 0.12), "#9a7a4a") for k in range(8)] if ladder else []))

# ================================================================== shots
c = W("In this town")
S("00_rule", c, [A("pip", 0, -1, 8, "neutralTalk", faces=[(W("old chapel"), "starStruck")], talk=True, look=[0.03, -0.01])],
  cam((1.8, 4.6, 11), (-0.6, 4.4, -8), (1.4, 4.6, 9.6), (-0.6, 4.6, -8), 48), vfx=CHAPEL(), sound="hit", **CH)
c = W("The more people")
S("01_more", c, [], cam((-6, 4.2, -2), (-3, 3.4, -10), (-3, 4.0, -3), (0, 3.4, -10), 44), vfx=CHAPEL(), sfx=[{"type": "whoosh_air", "at": 0}], punch=[W("bigger")], **CH)
c = W("You see, mine")
S("02_spark", c, [], cam((-2.6, 3.9, -3.4), (-3.0, 3.5, -6.6), (-2.7, 3.8, -4.0), (-3.0, 3.5, -6.6), 34), vfx=CHAPEL(), sfx=[{"type": "pop_soft", "word": W("spark")}], punch=[W("spark")], **CH)
c = W("Smaller than a match")
S("03_match", c, [A("pip", -3.0, -2.6, 170, "deadpan", look=[0, 0.03])], close(-3.0, -2.6, -1.4, face=200), vfx=CHAPEL(), **CH)
c = W("My grandpa's was")
S("04_biggest", c, [], cam((1.6, 3.4, 1), (1.6, 5.6, -6.6), (1.6, 3.0, -0.6), (1.6, 6.0, -6.6), 46), vfx=CHAPEL() + [embers((1.6, 8, -7.5), (5, 6, 2), count=40, size=0.12)], sound="hit", punch=[W("biggest")], **CH)
c = W("Bigger than the mayor's")
S("05_mayor", c, [A("mayor", 7.6, -3, -40, "angryFrown", faces=[(W("mayor's"), "disgust")], look=[-0.04, 0])], med(5.6, -4, side=2, dist=12, y=4.2), vfx=CHAPEL(), sfx=[{"type": "pop_b", "word": W("mayor's")}], **CH)
c = W("And nobody understood")
S("06_why", c, [A("pip", 0, 0, 10, "blank", clips=[("shrugOut", W("understood"))])], close(0, 0, 1.0), vfx=CHAPEL(), **CH)
c = W("Grandpa never said")
S("07_grumpy", c, [A("grandpa", 0, 0, -8, "angryFrown", faces=[(W("He never said sorry"), "deadpan")], clips=[("armsCrossed", -6)])], close(0, 0, 1.0),
  set="park", lookName="DAY_SUN", sound="whoosh", sfx=[{"type": "transition", "at": 0}])
c = W("He fed the pigeons")
PIGEONS = props(*[box((-1 + dx, 0.45, 3.2 + dz), (0.5, 0.7, 0.8), "#8a8a96") for dx, dz in ((0, 0), (1.4, 0.6), (-1.6, 0.9), (2.6, -0.2))], *[box((-1 + dx, 0.95, 3.5 + dz), (0.35, 0.35, 0.4), "#6a6a78") for dx, dz in ((0, 0), (1.4, 0.6), (-1.6, 0.9), (2.6, -0.2))])
S("08_pigeons", c, [A("grandpa", -6, 4, 90, "dotSmile", faces=[(W("yelled at them"), "angryTalk")], clips=[("sit", -10), ("reachForward", W("fed")), ("pointSide", W("yelled"))])],
  med(-4, 4, side=2, dist=12, y=3.4), set="park", lookName="DAY_SUN", vfx=[props(*[box((-3 + dx, 0.45, 4 + dz), (0.5, 0.7, 0.8), "#8a8a96") for dx, dz in ((0, 0), (1.4, 0.6), (0.2, -1.2), (2.4, -0.6))])],
  sfx=[{"type": "pop_soft", "word": W("yelled")}], punch=[W("yelled")])
c = W("But every night at nine")
S("09_nine", c, [A("grandpa", -9, 6, None, "deadpan", clips=[("walk", -100)], to=[-9, -6], **BOX)], cam((-4, 5, 16), (-9, 3.6, 4), (-4, 5, 8), (-9, 3.6, -6), 46),
  sound="whoosh", sfx=[{"type": "clock_tick", "at": 0, "gain": -6}], punch=[W("toolbox")], **ST)
c = W("And every morning")
S("10_morning", c, [], cam((0, 7, 20), (0, 4, -10), (0, 6, 16), (0, 4, -10), 50), vfx=[SIGNB, STOP_FIXED], sound="whoosh", sfx=[{"type": "transition", "at": 0}], punch=[W("fixed")], **DAY)
c = W("The broken swing")
S("11_swing", c, [], cam((6, 5, 8), (14, 3, -2), (7, 5, 6), (14, 3, -2), 40), set="park", lookName="DAY_SUN", sfx=[{"type": "click", "at": 4}])
c = W("The bakery sign")
S("12_sign", c, [], cam((-6, 5.4, 2), (-10, 6.5, -12), (-6.6, 5.8, 0), (-10, 6.6, -12), 40), vfx=[SIGNB], sfx=[{"type": "click", "at": 4}], **DAY)
c = W("The roof of the bus")
S("13_stop", c, [], cam((3, 5, 2), (10.5, 5, -10), (4, 5.4, 0), (10.5, 5.6, -10), 42), vfx=[STOP_FIXED], sfx=[{"type": "click", "at": 4}], **DAY)
c = W("Nobody ever saw")
S("14_nobody", c, [A("pip", 0, 0, -10, "neutralTalk", faces=[(W("who did it"), "smug")], clips=[("thinking", -6)], talk=True)], close(0, 0, -1.0), **DAY)
c = W("One night, I followed")
S("15_followed", c, [A("grandpa", -2, -10, None, "deadpan", clips=[("walk", -100)], to=[-2, -22], **BOX), A("pip", 2, 2, None, "nervous", clips=[("walk", -100)], to=[1, -8])],
  cam((5, 4.6, 12), (0, 3.6, -6), (4, 4.6, 4), (-1, 3.6, -14), 46), sound="hit", sfx=[{"type": "riser_fear", "at": 0, "gain": -8}], punch=[W("followed")], **ST)
c = W("He went to the park")
S("16_park", c, [A("grandpa", 8, 4, None, "deadpan", clips=[("walk", -100)], to=[11, -2], **BOX)], cam((2, 6, 14), (9, 3.4, 0), (3, 6, 11), (11, 3.4, -3), 46), **PK)
c = W("He fixed the swing")
S("17_flashlight", c, [A("grandpa", 0, 0, -14, "grittedAngry", faces=[(W("in his teeth"), "angryFrown")], clips=[("reachForward", -6)])], close(0, 0, 1.0, y=4.1),
  vfx=FLASH(0, 4.2, 1.2), sfx=[{"type": "click", "word": W("flashlight")}], punch=[W("teeth")], **PK)
c = W("Then the bakery sign")
S("18_bakery_night", c, [A("grandpa", -9, -10.4, 180, "deadpan", clips=[("handUpQuick", -4)], **BOX)], cam((-4, 5, 2), (-9.5, 5.4, -11), (-4.6, 5.4, 0.5), (-9.5, 5.6, -11), 42), vfx=[SIGNB] + FLASH(-9.2, 4.2, -11.0),
  sfx=[{"type": "click", "at": 6}], **ST)
c = W("Then the fence")
S("19_fence", c, [A("grandpa", 11, -4, 70, "dotSmile", clips=[("reachForward", -4)], **BOX), A("widow", 16, -12, -60, "dotSmile", clips=[("sit", -10)])],
  cam((4, 4.6, 4), (12.5, 2.6, -5), (5, 4.6, 2.6), (12.5, 2.6, -5), 42), vfx=[props(box((16, 4.6, -12.5), (2, 2, 0.2), "#ffd890", glow=0.7))], sfx=[{"type": "click", "at": 8}], **ST)
c = W("On the way home")
S("20_stopped", c, [A("grandpa", 0, -8, 0, "deadpan", **BOX), A("pip", 0, 6, 180, "nervous", clips=[("walk", -100)], to=[0, 3])], cam((5, 5, 16), (0, 3.6, -1), (4, 5, 13), (0, 3.6, -2), 44),
  sfx=[{"type": "pop_soft", "word": W("stopped")}], punch=[W("stopped")], **ST)
c = W("You walk like")
S("21_elephant", c, [A("grandpa", 0, -8, 0, "smug", talk=[W("You walk like"), W("an elephant")], **BOX)], close(0, -8, 1.0), sound="hit", punch=[W("elephant")], **ST)
c = W("I asked him why")
S("22_asked", c, [A("pip", 0, 3, 180, "worried", talk=True)], close(0, 3, -1.0, face=180), **ST)
c = W("If they know")
S("23_trade", c, [A("grandpa", 0, -8, 20, "angryTalk", talk=True, **BOX)], close(0, -8, -1.0), **ST)
c = W("If they don't")
S("24_gift", c, [A("grandpa", 0, -8, 20, "dotSmile", talk=True, **BOX)], close(0, -8, 1.2, push=0.12), punch=[W("gift")], **ST)
c = W("Then he handed me")
S("25_handed", c, [A("grandpa", 1.6, -4, -90, "dotSmile", clips=[("presentPlate", -6)], **BOX), A("pip", -1.6, -4, 90, "blank", faces=[(W("toolbox"), "bigHappy")], clips=[("reachForward", W("toolbox"))])],
  med(0, -4, dist=11, y=3.8), sfx=[{"type": "pop_b", "word": W("toolbox")}], **ST)
c = W("Your turn to carry")
S("26_knees", c, [A("grandpa", 0, -4, 0, "dotSmile", faces=[(W("My knees"), "deadpan")], talk=True)], close(0, -4, 1.0), **ST)
c = W("So every night, we went")
S("27_montage", c, [A("grandpa", -2.6, -2, 60, "angryTalk", clips=[("pointSide", W("He pointed"))]), A("pip", 1.6, -3, -60, "grittedAngry", clips=[("reachForward", W("I fixed"))], **BOX)],
  med(-0.5, -2.5, side=1.5, dist=12), set="park", lookName="NIGHT_BLUE", look_=NIGHT, setParams={"lamps": True}, sound="whoosh", sfx=[{"type": "click", "word": W("I fixed")}])
c = W("I hit my thumb")
S("28_thumb", c, [A("pip", 0, 0, -10, "scream", clips=[("armsUp", W("thumb"))])], close(0, 0, -1.0, shake=SHAKE_HIT(4)), vfx=[{"type": "burst", "pos": [0.8, 3.0, 1.0], "color": "#ffe8a0", "at": 4, "count": 10}],
  sfx=[{"type": "pop_c", "at": 4}], punch=[W("thumb")], **PK)
c = W("Then one night, he didn't")
S("29_bed", c, [A("grandpa", -2, -6, 20, "worried", clips=[("sit", -10)])], cam((2, 5, 6), (-2, 3.2, -6), (1.4, 5, 4.6), (-2, 3.2, -6), 42), set="bedroom", lookName="NIGHT_BLUE",
  look_=look(hemi=1.6, keyI=1.6, tint=(1.0, 0.98, 1.06)), sound="hit", sfx=[{"type": "transition", "at": 0}], punch=[W("didn't get up")])
c = W("The doctor said")
S("30_doctor", c, [A("doctor", 1.6, -3, -40, "neutralTalk", talk=True, clips=[("armsCrossed", -6)]), A("grandpa", -2, -6, 20, "angryFrown", clips=[("sit", -10)])],
  med(0, -4.5, side=1, dist=11.5, y=3.6), set="bedroom", lookName="NIGHT_BLUE", look_=look(hemi=1.6, keyI=1.6, tint=(1.0, 0.98, 1.06)), punch=[W("rest")])
c = W("That night, I went out")
S("31_alone", c, [A("pip", 0, 6, None, "angryFrown", clips=[("walk", -100)], to=[0, -6], **BOX)], cam((3, 4.8, 16), (0, 3.8, 4), (3, 4.8, 8), (0, 3.8, -4), 44),
  sound="whoosh", punch=[W("alone")], **ST)
c = W("The swing, the sign")
S("32_wrong", c, [A("pip", 11, -4, 70, "grittedAngry", faces=[(W("but I did it"), "smug")], clips=[("reachForward", -4)], **BOX)],
  cam((4, 4.6, 4), (12, 3, -5), (5, 4.6, 2.6), (12, 3.2, -5), 42), vfx=FLASH(11.4, 3.2, -3.6), sfx=[{"type": "click", "word": W("the fence", 1)}, {"type": "pop_soft", "word": W("but I did it")}], **ST)
c = W("On the way back")
S("33_saw", c, [A("pip", 0, 4, 180, "blank", **BOX)], cam((2, 4.4, 12), (0, 4, 0), (1.6, 4.4, 10), (0, 4, 0), 40), punch=[W("one more")], **PK)
c = W("Grandpa's own roof")
S("34_roof", c, [], cam((HX - 10, 6, HZ + 24), (HX, 7, HZ), (HX - 8, 6.4, HZ + 20), (HX + 1, 8, HZ), 44), vfx=[HOUSE(), {"type": "steam", "pos": [HX + 2.5, 7.6, HZ + 1.5], "count": 8, "spread": 0.6, "rise": -0.02, "size": 0.5, "color": "#8ab8e8", "opacity": 0.5}],
  sfx=[{"type": "pop_soft", "word": W("leaked")}], punch=[W("ten years")], **PK)
c = W("He fixed the whole town")
S("35_never_his", c, [A("pip", 0, 0, -12, "crying", look=[-0.03, -0.03], **BOX)], close(0, 0, -1.0), **PK)
c = W("I climbed up with")
S("36_footsteps", c, [A("pip", HX - 5.6, HZ + 6.4, 170, "angryFrown", faces=[(W("footsteps"), "hollowShock")], clips=[("handUpQuick", -4)], **BOX)],
  cam((HX - 8, 4.6, HZ + 15), (HX - 4, 5.4, HZ + 2), (HX - 8.5, 4.6, HZ + 13), (HX - 4, 5.4, HZ + 2), 46), vfx=[HOUSE(ladder=True)], sfx=[{"type": "riser_fear", "word": W("footsteps"), "lead": 0.8, "gain": -4}], punch=[W("footsteps")], **PK)
c = W("The baker was there")
f1, f2, f3 = 0, fr(W("The widow"), c), fr(W("The mayor"), c)
S("37_there", c, [A("baker", -4, 4, 20, "dotSmile", clips=[("wave", -4)], **BOX), A("widow", 0, 4.6, 0, "happyArcs", faces=[(W("The widow"), "smug")]), A("mayor", 4, 4, -20, "smug", clips=[("handUpQuick", W("The mayor"))])],
  med(0, 4.2, dist=13.5, y=4.0), vfx=FLASH(-3.4, 3.2, 5.2), sound="hit", sfx=[{"type": "pop_b", "at": 0}, {"type": "pop_b", "at": f2}, {"type": "pop_b", "at": f3}], **PK)
c = W("Half the town")
S("38_half_town", c, [A("baker", -4, 4, 160, "dotSmile", **BOX), A("mayor", 4, 4, 200, "smug")], cam((0, 9, 24), (HX - 2, 6, HZ), (0, 8, 20), (HX - 2, 6, HZ), 52),
  vfx=[HOUSE(ladder=True)], crowds=[{"palette": "water", "count": 40, "area": [-14, 2, 14, 12], "facing": 180, "cheer": 0.1, "mood": "calm", "seed": 8}], sfx=[{"type": "crowd_cheer", "dur": "shot", "gain": -14}], punch=[W("ladders"), W("hammers")], **PK)
c = W("We always knew")
S("39_knew", c, [A("baker", 0, 0, 16, "smug", talk=[W("We always knew"), W("was him")], **BOX)], close(0, 0, 1.0), punch=[W("always knew")], **PK)
c = W("We just let him")
S("40_let_him", c, [A("baker", 0, 0, 16, "happyArcs", faces=[(W("think"), "smug")], talk=[W("We just let"), W("didn't")], **BOX)], close(0, 0, -1.2, push=0.1), **PK)
c = W("We fixed that roof")
S("41_sunrise", c, [A("grandpa", -1, -5, 30, "happyArcs", clips=[("sit", -10)], blink=False)], cam((3, 4.8, 5), (-1, 3.4, -5), (2.4, 4.8, 4), (-1, 3.4, -5), 40),
  set="bedroom", lookName="GOLDEN_HOUR", sound="whoosh", sfx=[{"type": "transition", "at": 0}], punch=[W("slept")])
shots[-1]["actors"][0]["faces"] = [{"f": 0, "v": "happyArcs"}, {"word": W("slept"), "v": "deadpan"}]
c = W("On Sunday, I went")
S("42_sunday", c, [A("pip", -5.8, -3.6, 140, "bigHappy", faces=[(W("real flame"), "starStruck")])], cam((-0.6, 4.4, 2.0), (-4.4, 3.8, -5.4), (-1.2, 4.3, 1.0), (-4.4, 3.8, -5.4), 42),
  vfx=CHAPEL(pip=0.95), sound="hit", sfx=[{"type": "riser", "word": W("real flame"), "lead": 1.0, "gain": -4}], punch=[W("real flame")], **CH)
c = W("Grandpa's flame was so big")
S("43_ceiling", c, [A("pip", -3.0, -2.2, 175, "starStruck")], cam((0, 3, 9), (1.6, 12, -6.6), (0, 2.6, 7), (1.6, 13, -6.6), 52),
  vfx=CHAPEL(pip=0.95, grandpa=3.0) + [aura(1.6, -6.6, "#ffcf70", height=16, count=30, sparks=60, radius=1.6), embers((1.6, 10, -6), (24, 14, 12), count=400), {"type": "flash", "at": 0, "dur": 12, "peak": 0.35, "color": "#fff0c0"}],
  sfx=[{"type": "bell_pop", "at": 2}], punch=[W("whole ceiling")], **CH)
c = W("Now he yells at me")
S("44_now", c, [A("grandpa", HX + 3, HZ + 5.2, -10, "angryTalk", faces=[(W("Every single night"), "dotSmile")], talk=[W("Now he yells"), W("too loud")]),
                A("pip", HX - 3, HZ + 7.5, 30, "smug", clips=[("reachForward", -4)], **BOX)],
  med(HX, HZ + 6, side=1.5, dist=13, y=4.2), vfx=[HOUSE(hole=False), embers((HX, 10, HZ), (30, 10, 20), ("#ffffff", "#c8d8ff"), 80, 0.12)], sfx=[{"type": "pop_b", "word": W("hammering")}], punch=[W("too loud")], **PK)

finish("candle-wall", names=["Grandpa"], keys=["spark", "biggest", "toolbox", "fixed", "followed", "elephant", "gift", "own roof", "always knew", "real flame", "whole ceiling"])
