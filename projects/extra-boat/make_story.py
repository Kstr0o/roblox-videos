"""Builds story.json for "extra-boat" (15/12 batch): eleven boats went out, twelve came back; the twelfth one is mine, sent back."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
FOG = look(sky=("#141c2a", "#3a4a5a"), hemi=1.5, keyI=1.5, bloom=0.6, tint=(0.95, 1.0, 1.06), hemiSky="#9aaac0", keyColor="#c8d4e8", fog="#3a4656", density=0.007, haze="#4a5a6a", ground="#2a2a30")
STORM = look(sky=("#06080e", "#1a2230"), hemi=1.1, keyI=1.0, bloom=0.6, tint=(0.92, 0.98, 1.08), hemiSky="#6a7a9a", keyColor="#a8b8d8", fog="#141c28", density=0.012, haze="#1a2230", ground="#141418")
SHORE = dict(set="beach", lookName="NIGHT_BLUE", look_=FOG, setParams={"tower": False, "umbrellas": [], "sea": "#1e4a5a"}, shadow={"focus": [0, 0, -40], "extent": 50})
STORMY = dict(set="beach", lookName="NIGHT_BLUE", look_=STORM, setParams={"tower": False, "umbrellas": [], "sea": "#0e2a36"}, shadow={"focus": [0, 0, -40], "extent": 50})
DAYB = dict(set="beach", lookName="DAY_COOL", setParams={"tower": False, "umbrellas": []}, shadow={"focus": [0, 0, -40], "extent": 50})
LX, LZ = -26, -66                                             # the lighthouse on its rock


def lighthouse(text="OUT 11\nIN 11", beam=True):
    it = [cyl((LX, 2, LZ), (7, 4), "#3a3a40"), *[cyl((LX, 4 + 3 * k + 1.5, LZ), (3.2 - k * 0.12, 3), "#e8e4dc" if k % 2 == 0 else "#c83a2a") for k in range(8)],
          cyl((LX, 29, LZ), (2.6, 3), "#fff2c0", glow=0.9 if beam else 0.1), cyl((LX, 31.2, LZ), (3.0, 1.2), "#2a2a30"),
          box((LX + 3.4, 14, LZ + 1.4), (3.4, 3.2, 0.3), "#101418", text=text, textColor="#ffd870", glow=0.8, trim="#ffd870")]
    v = [props(*it)]
    if beam:
        v.append({"type": "burst", "pos": [LX, 29, LZ + 3], "color": "#fff2c0", "at": 0, "count": 1, "core": 4, "ringSize": 0.1, "light": 10})
    return v


def boat(x, z, yaw=0, color="#3a7ac8", note=True, crack=True, y=0.2):
    it = [box((x, y + 0.45, z), (3.4, 0.9, 7), color), box((x - 1.65, y + 1.1, z), (0.2, 0.5, 7.2), "#f0f0f0"), box((x + 1.65, y + 1.1, z), (0.2, 0.5, 7.2), "#f0f0f0"),
          box((x, y + 1.1, z + 3.5), (3.5, 0.5, 0.2), "#f0f0f0"), box((x, y + 1.1, z - 3.5), (3.5, 0.5, 0.2), "#f0f0f0"), box((x, y + 1.05, z + 0.6), (3.0, 0.2, 1.0), "#8a6a48")]
    if crack:
        it += [box((x - 0.3, y + 0.7, z + 3.52), (0.1, 0.8, 0.05), "#141414", rotZ=30), box((x + 0.1, y + 0.45, z + 3.52), (0.1, 0.6, 0.05), "#141414", rotZ=-30)]
    if note:
        it.append(box((x + 0.4, y + 1.2, z + 0.6), (0.7, 0.06, 0.5), "#f4efe2"))
    return props(*it)


DOCK = props(*[box((6, 0.6, -36 - k * 2.2), (4.6, 0.3, 2.0), "#7a5a3a") for k in range(14)], *[cyl((sx, 0.4, -36 - k * 4.4), (0.25, 2.2), "#4a3a2a") for k in range(7) for sx in (3.9, 8.1)])
NOTE = lambda text="DO NOT\nGO OUT\nON FRIDAY": props(box((0, 4.6, 1.2), (2.2, 2.6, 0.06), "#f4efe2", text=text, textColor="#1e2a4a"))
fleet = lambda n=11, start=-80: [boat(-14 + (k % 6) * 6 + (k // 6) * 3, start - (k // 6) * 14, color=["#c84a3a", "#3a8a5a", "#d8d0c0", "#2a4a8a", "#8a5a2a"][k % 5], note=False, crack=False) for k in range(n)]

# ================================================================== shots
c = W("In this town")
S("00_rule", c, [A("pip", 1.5, -36, 8, "neutralTalk", faces=[(W("comes home at night"), "worried")], talk=True, look=[0.03, 0])],
  cam((4, 4.6, -24), (-14, 11, -66), (3.4, 4.6, -26), (-14, 11.6, -66), 50), vfx=lighthouse("OUT 11\nIN 11") + [DOCK], sound="hit", **SHORE)
c = W("You see, the number")
S("01_number", c, [], cam((LX + 10, 13, LZ + 16), (LX + 3.4, 14, LZ + 1.4), (LX + 8, 13.6, LZ + 12), (LX + 3.4, 14, LZ + 1.4), 40), vfx=lighthouse("OUT 11\nIN 11"),
  sfx=[{"type": "click", "word": W("Boats out")}, {"type": "click", "word": W("Boats in")}], punch=[W("has to match")], **SHORE)
c = W("It has never been wrong")
S("02_never_wrong", c, [A("grandma", 0, -36, 10, "smug", talk=False)], close(0, -36, 1.0), vfx=lighthouse(), **SHORE)
c = W("Tonight, eleven boats")
S("03_twelve", c, [], cam((LX + 10, 13, LZ + 16), (LX + 3.4, 14, LZ + 1.4), (LX + 8.5, 13.6, LZ + 13), (LX + 3.4, 14, LZ + 1.4), 36), vfx=lighthouse("OUT 11\nIN 12"),
  sound="hit", sfx=[{"type": "click", "word": W("Twelve")}, {"type": "riser_fear", "word": W("Twelve"), "lead": 0.5, "gain": -6}], punch=[W("Twelve came back")], **SHORE)
c = W("The twelfth one")
S("04_drifted", c, [], cam((12, 4, -28), (6, 1, -60), (11, 4, -30), (6, 1, -58), 46), vfx=[DOCK, boat(9.5, -64, 0)], sfx=[{"type": "whoosh_air", "at": 0}], punch=[W("nobody on it")], **SHORE)
c = W("It drifted in")
S("05_dock", c, [A("pip", 6, -40, 180, "blank")], cam((14, 5, -30), (8, 1.4, -52), (13, 5, -33), (8, 1.4, -54), 44), vfx=[DOCK, boat(10.2, -54, 0)], **SHORE)
c = W("Dad went as pale")
S("06_dad", c, [A("dad", 0, -36, -10, "hollowShock", faces=[(W("Nobody touch it"), "angryTalk")], talk=[W("Nobody touch"), W("touch it")], clips=[("pointSide", W("Nobody touch"))])], close(0, -36, 1.0), vfx=lighthouse(), **SHORE)
c = W("I touched it")
S("07_touched", c, [A("pip", 7.6, -52, 140, "smug", clips=[("reachForward", W("touched"))])], cam((3, 4.6, -44), (9, 2, -54), (3.6, 4.6, -45.6), (9, 2, -54), 42), vfx=[DOCK, boat(10.2, -54, 0)],
  sfx=[{"type": "pop_b", "word": W("touched")}], punch=[W("Of course")], **SHORE)
c = W("There was a note")
S("08_note_find", c, [], cam((13.4, 5.2, -49.0), (10.6, 1.4, -53.4), (12.8, 4.8, -50.0), (10.6, 1.4, -53.4), 40), vfx=[DOCK, boat(10.2, -54, 0)], sfx=[{"type": "pop_soft", "word": W("note")}], punch=[W("folded twice")], **SHORE)
c = W("It said, Do not")
S("09_note", c, [], cam((0, 4.6, 6), (0, 4.6, 1.2), (0, 4.6, 5), (0, 4.6, 1.2), 36), vfx=[NOTE()], set="classroom", lookName="NIGHT_BLUE", look_=FOG,
  sfx=[{"type": "riser_fear", "at": 0, "gain": -6}], punch=[W("Do not go out on Friday")])
c = W("The handwriting was weird")
S("10_hook", c, [], cam((-0.6, 5.0, 3.0), (-0.6, 5.0, 1.2), (-0.6, 5.0, 2.4), (-0.6, 5.0, 1.2), 34), vfx=[NOTE()], set="classroom", lookName="NIGHT_BLUE", look_=FOG, punch=[W("fish hook")])
c = W("That's how I write")
S("11_my_as", c, [A("pip", 0, 0, -10, "hollowShock", look=[0.04, 0])], close(0, 0, -1.0), set="classroom", lookName="INTERIOR_BRIGHT", sound="hit", punch=[W("my A's")])
c = W("My teacher marks it")
S("12_teacher", c, [A("teacher", 0, -6, 10, "angryFrown", clips=[("armsCrossed", -6)], faces=[(W("every single time"), "angryTalk")])], med(0, -6, dist=12, y=4.2),
  vfx=[props(box((0, 6.2, -11.6), (5, 2.4, 0.1), "#2a4a3a", text="A  A  A", textColor="#f4f2ee"), box((2.6, 6.6, -11.5), (0.8, 0.8, 0.05), "#c83a2a", text="X", textColor="#ffffff"))],
  set="classroom", lookName="INTERIOR_BRIGHT", punch=[W("wrong")])
c = W("This Friday was")
S("13_friday", c, [A("dad", -1.6, -3, 50, "bigHappy", clips=[("pointSide", W("past the rocks"))]), A("pip", 1.6, -3, -50, "dotSmile")], med(0, -3, dist=12, y=4.0),
  vfx=[props(box((0, 6, -10.6), (4, 3, 0.1), "#f4efe2", text="FRIDAY\nFISHING\nTRIP!", textColor="#c83a2a"))], set="kitchen", lookName="INTERIOR_NEUTRAL",
  look_=look(sky=("#cfd9e6", "#e6ecf2"), hemi=1.9, keyI=1.8, bloom=0.3, tint=(1.03, 1.0, 0.96), hemiSky="#e6ddd2", keyColor="#fff0dc", fog="#d8d0c8", density=0.0005), sound="whoosh", sfx=[{"type": "transition", "at": 0}], punch=[W("past the rocks")])
c = W("Two things I remembered")
S("14_grandma", c, [A("grandma", 0, 0, -10, "smug", faces=[(W("go back out"), "angryTalk")], talk=[W("the sea keeps"), W("back out")])], close(0, 0, 1.0), **DAYB)
c = W("And the blue boat had")
S("15_crack", c, [], cam((10.2, 1.8, -48.4), (10.2, 1.1, -50.5), (10.2, 1.7, -48.9), (10.2, 1.1, -50.5), 36), vfx=[DOCK, boat(10.2, -54, 0)], sfx=[{"type": "pop_soft", "word": W("lightning bolt")}], punch=[W("lightning bolt")], **SHORE)
c = W("Just like the crack")
SHED = props(box((-14, 3.5, -20), (10, 7, 8), "#6a4a32"), box((-14, 2.6, -15.9), (3, 5.2, 0.2), "#4a3424"), box((-13.6, 3.0, -15.75), (0.12, 2.6, 0.05), "#141414", rotZ=30), box((-14.2, 2.0, -15.75), (0.12, 2.0, 0.05), "#141414", rotZ=-30),
             box((-14, 7.6, -20), (11, 0.6, 9), "#3a2a20"))
S("16_shed", c, [], cam((-11, 3.6, -6), (-14, 3, -16), (-11.6, 3.4, -8), (-14, 3, -16), 40), vfx=[SHED], punch=[W("shed door")], **DAYB)
c = W("When Friday came")
S("17_begged", c, [A("pip", -1.6, -2, 50, "puppyEyes", clips=[("hugOpen", -4)], talk=[W("I begged"), W("stay home")]), A("dad", 1.6, -2, -50, "deadpan", faces=[(W("he stayed"), "dotSmile")], clips=[("armsCrossed", -6)])],
  med(0, -2, dist=12, y=4.0), set="kitchen", lookName="INTERIOR_NEUTRAL", look_=look(sky=("#2a2a3a", "#4a4a5a"), hemi=1.7, keyI=1.6, tint=(1.0, 0.98, 1.02), hemiSky="#d8d4e0", keyColor="#fff0dc", fog="#3a3a48", density=0.0005))
c = W("That night, the storm")
f = fr(W("storm hit"), c)
S("18_storm", c, [], cam((0, 8, -20), (0, 8, -90), (0, 7, -24), (0, 8, -90), 54, RUMBLE(f, 40)), vfx=lighthouse("OUT 9\nIN 0") + [{"type": "rain", "count": 1400, "box": [40, 24, 14], "centre": [0, 10, -34], "length": 1.2, "opacity": 0.3},
  {"type": "flash", "at": f, "dur": 8, "peak": 0.6, "color": "#dfe8ff"}, props(box((0, 3, -90), (200, 10, 8), "#123444", rotX=12), box((-20, 5, -120), (200, 14, 8), "#0e2a36", rotX=12))],
  sound="hit", sfx=[{"type": "thunder", "at": f, "gain": 0}], punch=[W("as tall as houses")], **STORMY)
c = W("The fishermen who stayed")
S("19_back", c, [], cam((10, 6, -26), (0, 2, -60), (9, 6, -28), (0, 2, -60), 50), vfx=fleet(9, -58) + [DOCK, {"type": "rain", "count": 1200, "box": [40, 24, 14], "centre": [0, 10, -34], "length": 1.2, "opacity": 0.3}],
  crowds=[{"palette": "water", "count": 14, "area": [-12, -42, 4, -36], "facing": 180, "cheer": 0.3, "mood": "cheer", "seed": 4}], sfx=[{"type": "crowd_cheer", "dur": "shot", "gain": -10}], punch=[W("made it")], **STORMY)
c = W("But none of them")
S("20_rocks", c, [A("dad", 0, -36, -10, "hollowShock", faces=[(W("We would have"), "worried")], look=[0.03, 0])], close(0, -36, 1.0), vfx=[{"type": "rain", "count": 700, "box": [16, 16, 6], "centre": [0, 8, -38], "length": 1.0, "opacity": 0.3}],
  punch=[W("We would have")], **STORMY)
c = W("In the morning")
S("21_shed_open", c, [A("pip", -14, -12, 180, "neutralTalk", clips=[("reachForward", W("opened"))])], cam((-9, 4.4, -2), (-14, 3, -16), (-9.6, 4.2, -4), (-14, 3, -16), 42), vfx=[SHED], sound="whoosh", sfx=[{"type": "transition", "at": 0}], **DAYB)
c = W("Behind the nets")
WORKSHOP = dict(set="kitchen", lookName="INTERIOR_NEUTRAL", look_=look(sky=("#3a3024", "#6a5a40"), hemi=1.7, keyI=1.8, bloom=0.4, tint=(1.08, 1.0, 0.9), hemiSky="#e8d0b0", keyColor="#ffe0b0", fog="#3a2a1a", density=0.0005),
                setParams={"chairs": [], "table": None, "wall": "#6a4a32", "floor": "#4a3424"})
S("22_new_boat", c, [A("pip", -4.6, 0, 60, "blank", faces=[(W("Brand new"), "starStruck")])], cam((3, 4.4, 7), (-1, 1.4, -4), (2.4, 4.2, 6), (-1, 1.4, -4), 44), vfx=[boat(-0.4, -4.4, 0, note=False, crack=False),
  props(box((-8, 4, -9), (4, 5, 0.3), "#5a6a5a"), box((-8, 4, -8.8), (3.6, 4.6, 0.05), "#3a4a3a"))], sfx=[{"type": "riser", "word": W("Brand new"), "lead": 0.8, "gain": -6}], punch=[W("blue boat")], **WORKSHOP)
c = W("Dad had been building")
S("23_birthday", c, [A("dad", 2, -2, -30, "dotSmile", faces=[(W("birthday"), "happyArcs")])], close(2, -2, 1.0), vfx=[boat(-1.4, -4.4, 0, note=False, crack=False)], punch=[W("birthday")], **WORKSHOP)
c = W("The front board")
S("24_same_crack", c, [], cam((-0.4, 1.6, 1.6), (-0.4, 1.1, -0.9), (-0.4, 1.5, 1.0), (-0.4, 1.1, -0.9), 36), vfx=[boat(-0.4, -4.4, 0, note=False, crack=True)], sound="hit", sfx=[{"type": "riser_fear", "at": 0, "gain": -6}],
  punch=[W("lightning bolt", 1)], **WORKSHOP)
c = W("I knew what I had to do")
S("25_knew", c, [A("pip", 0, 0, -12, "angryFrown", faces=[(W("had to do"), "deadpan")])], close(0, 0, -1.0), **WORKSHOP)
c = W("I wrote the note")
S("26_write", c, [A("pip", -1.5, -4.4, 20, "angryFrown", clips=[("sit", -10), ("reachForward", -6)])], cam((2.6, 4.4, 1.6), (-1.0, 2.6, -6), (2.2, 4.2, 0.6), (-1.0, 2.6, -6), 40),
  vfx=[props(box((-1.0, 1.4, -6), (5, 0.3, 3), "#8a6a48"), box((-1.0, 0.6, -6), (0.4, 1.2, 0.4), "#6a4a30"), box((-0.6, 1.6, -5.4), (1.2, 0.04, 0.8), "#f4efe2"))], sfx=[{"type": "click", "word": W("tail")}], punch=[W("tail")],
  set="kitchen", lookName="NIGHT_BLUE", look_=look(sky=("#141c2a", "#3a4a5a"), hemi=1.5, keyI=1.5, tint=(1.04, 1.0, 0.95), hemiSky="#d8c8b0", keyColor="#ffe0b0"), setParams={"chairs": [], "table": None})
c = W("I folded it twice")
S("27_under_seat", c, [], cam((1.6, 5.4, 1.4), (-0.2, 1.3, -3.8), (1.3, 5.0, 0.6), (-0.2, 1.3, -3.8), 38), vfx=[boat(-0.4, -4.4, 0, note=True, crack=True)], sfx=[{"type": "pop_soft", "word": W("under the seat")}], **WORKSHOP)
c = W("Then, in the fog")
S("28_push", c, [A("pip", 6, -40, 180, "grittedAngry", clips=[("reachForward", -6)], path=[{"u": 0, "pos": [6, -40]}, {"u": 1, "pos": [6, -46]}])], cam((15, 6, -28), (6, 2, -48), (15, 6, -31), (6, 2, -54), 48),
  vfx=[{"type": "props", "items": boat(6, -44, 0)["items"], "follow": 0, "lag": 0}], sfx=[{"type": "whoosh_air", "at": 0}], punch=[W("pushed the boat")], **SHORE)
shots[-1]["vfx"][0]["items"] = [dict(i, pos=[i["pos"][0], i["pos"][1], i["pos"][2] - 4.5]) for i in shots[-1]["vfx"][0]["items"]]
c = W("Up on the tower")
S("29_click", c, [], cam((LX + 10, 13, LZ + 16), (LX + 3.4, 14, LZ + 1.4), (LX + 8.5, 13.6, LZ + 13), (LX + 3.4, 14, LZ + 1.4), 36), vfx=lighthouse("OUT 11\nIN 11"),
  sound="hit", sfx=[{"type": "click", "word": W("clicked")}, {"type": "bell_pop", "word": W("Eleven in")}], punch=[W("Eleven out"), W("Eleven in")], **SHORE)
c = W("Grandma was right")
S("30_right", c, [A("grandma", 0, -36, 20, "dotSmile", faces=[(W("keeps its count", 1), "smug")])], close(0, -36, 1.0), vfx=lighthouse(), punch=[W("keeps its count", 1)], **SHORE)
c = W("Now Dad builds me")
S("31_now", c, [A("dad", -1.6, 0, 40, "bigHappy", clips=[("presentPlate", -6)]), A("pip", 1.8, 0, -40, "smug", faces=[(W("Fridays"), "deadpan")])], med(0, 0, dist=13, y=4.0),
  vfx=[boat(0.2, -5, 0, color="#3aa86a", note=False, crack=False)], set="beach", lookName="GOLDEN_HOUR", setParams={"tower": False, "umbrellas": []}, sfx=[{"type": "transition", "at": 0}], punch=[W("Fridays")])

finish("extra-boat", names=["Grandma"], keys=["counts every boat", "has to match", "Twelve came back", "nobody on it", "Do not go out on Friday", "fish hook", "my A's", "keeps its count", "lightning bolt", "Brand new", "Eleven out", "Eleven in"])
