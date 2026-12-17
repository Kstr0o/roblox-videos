"""Builds story.json for "rock-egg" (15/12 batch): every kid gets a dragon egg; mine was a rock (a piece of a living mountain)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
GD, FIRE = "#ffd870", "#ff7a2a"
HALL_L = look(sky=("#14101e", "#3a2a44"), hemi=1.7, keyI=2.0, bloom=0.5, tint=(1.05, 0.99, 0.94), hemiSky="#e0d0e8", keyColor="#ffe8c8", fog="#2a2030")
FIRE_L = look(sky=("#2a0e08", "#6a2a14"), hemi=1.6, keyI=2.2, bloom=0.65, tint=(1.15, 0.95, 0.82), hemiSky="#ffb080", keyColor="#ffc890", fog="#4a1e10")
DUSK = look(sky=("#2a1e3a", "#c87a5a"), hemi=1.5, keyI=2.0, bloom=0.5, tint=(1.04, 0.98, 1.0), hemiSky="#e8b8a8", keyColor="#ffd0a8", fog="#6a4a5a", density=0.0015, haze="#c88a7a")
HALL = dict(set="throneRoom", lookName="NIGHT_BLUE", look_=HALL_L, shadow={"focus": [0, 0, -6], "extent": 40})
HOME = dict(set="kitchen", lookName="INTERIOR_NEUTRAL", look_=look(sky=("#1a1410", "#3a2a20"), hemi=1.6, keyI=1.7, bloom=0.5, tint=(1.08, 1.0, 0.9), hemiSky="#ffd8b0", keyColor="#ffc890", fog="#2a1a10"),
            setParams={"chairs": []})
YARD = dict(set="nightField", lookName="NIGHT_BLUE", look_=DUSK, setParams={"houses": {"z": -60, "count": 9, "lit": 0.7}}, shadow={"focus": [0, 0, -8], "extent": 50})
side_crowd = lambda mood="calm", cheer=0.1: [{"palette": "water", "count": 30, "area": [-15, -10, -7, 8], "facing": 90, "cheer": cheer, "mood": mood, "seed": 3},
                                             {"palette": "water", "count": 30, "area": [7, -10, 15, 8], "facing": -90, "cheer": cheer, "mood": mood, "seed": 6}]


def rock(x, z, y=0.0, glow=0.0, cracked=False, s=0.55):
    """the grey rock (s = scale) with its thin gold line; `cracked` splits it and shows the gold eye"""
    q = lambda v: round(v * s, 3)
    if not cracked:
        return props(box((x, y + q(0.9), z), (q(2.2), q(1.8), q(1.9)), "#7a7a80", rotY=18, rotZ=6, glow=glow), box((x + q(0.15), y + q(1.2), z + q(0.98)), (q(1.6), 0.06, 0.04), GD, glow=1.0, rotY=18),
                     box((x - q(0.5), y + q(1.7), z - q(0.2)), (q(1.1), q(0.6), q(1.2)), "#6a6a70", rotY=30, glow=glow))
    return props(box((x - q(1.3), y + q(0.8), z), (q(1.1), q(1.6), q(1.9)), "#6a6a70", rotZ=24), box((x + q(1.3), y + q(0.8), z), (q(1.1), q(1.6), q(1.9)), "#6a6a70", rotZ=-24),
                 cyl((x, y + q(1.0), z + q(0.3)), (q(0.75), q(0.2)), "#d89a20", rotX=90, glow=0.35), cyl((x, y + q(1.0), z + q(0.42)), (q(0.28), q(0.1)), "#1a1208", rotX=90))


EGG = lambda x, z, hatched=False: props(cyl((x, 1.1, z), (0.8, 2.2), "#e8b83a", glow=0.6), cyl((x, 2.3, z), (0.55, 0.5), "#e8b83a", glow=0.6)) if not hatched else \
    props(cyl((x - 0.5, 0.5, z), (0.6, 1.0), "#e8b83a", glow=0.4, rotZ=30), cyl((x + 0.6, 0.4, z + 0.3), (0.6, 0.9), "#e8b83a", glow=0.4, rotZ=-40))
HEARTH = [props(box((-6, 2.5, -10.6), (6, 5, 1.2), "#6a4a3a"), box((-6, 1.4, -10.1), (3.6, 2.4, 0.4), "#140a06"), box((-6, 5.2, -10.4), (6.6, 0.5, 1.6), "#4a3428"),
                box((-1.5, 1.3, -6), (5, 0.3, 3), "#8a6a48"), box((-1.5, 0.6, -6), (0.4, 1.2, 0.4), "#6a4a30")),
          {"type": "flame", "pos": [-6, 0.9, -9.9], "size": 1.4, "light": 9}]
MOUNTAIN = props(box((0, 30, -150), (120, 60, 50), "#5a5a66", rotZ=0), box((-18, 55, -150), (60, 40, 46), "#6a6a76", rotZ=24), box((20, 52, -150), (60, 40, 46), "#62626e", rotZ=-28),
                 box((0, 74, -150), (24, 10, 40), "#f4f4fa", rotZ=10))
dragon = lambda x, z, yaw=0, size=0.5, acts=None, y=0: {"type": "dragon", "pos": [x, y, z], "yaw": yaw, "size": size, "color": "#a82a3a", "eyes": GD, "belly": "#f0c070", "acts": acts or [{"f": 0, "v": "idle"}]}

# ================================================================== shots
c = W("In this world")
S("00_rule", c, [A("pip", -1.2, 3, 14, "neutralTalk", faces=[(W("picks your dragon"), "worried")], talk=True, look=[0.03, 0])],
  cam((1.6, 4.4, 13), (-0.6, 4.6, -6), (1.2, 4.4, 11.6), (-0.6, 4.8, -6), 46), vfx=[EGG(3, -3), dragon(6, -12, -30, 0.38)], crowds=side_crowd(), sound="hit", **HALL)
c = W("You see, mine")
S("01_rock", c, [A("pip", 0, 0, 0, "blank", faces=[(W("It was a rock"), "deadpan")], clips=[("presentPlate", -6)])], cam((0.8, 4.0, 8.0), (0.2, 3.4, 0.4), (0.6, 4.0, 7.2), (0.2, 3.4, 0.4), 38),
  vfx=[rock(0.9, 1.4, y=2.1, s=0.4)], punch=[W("rock")], **HALL)
c = W("Grey. Heavy")
S("02_grey", c, [], cam((1.6, 1.8, 3.8), (0, 0.6, 0), (1.2, 1.6, 3.0), (0, 0.6, 0), 34), vfx=[rock(0, 0)], sfx=[{"type": "click", "word": W("Heavy")}, {"type": "pop_soft", "word": W("thin gold line")}],
  punch=[W("gold line")], **HALL)
c = W("The whole castle laughed")
S("03_laughed", c, [], cam((0, 9, 18), (0, 4, -8), (0, 8, 15), (0, 4, -8), 54), crowds=side_crowd("cheer", 0.5), sound="hit", sfx=[{"type": "crowd_cheer", "dur": "shot", "gain": -4}], **HALL)
c = W("They started calling")
S("04_pebble", c, [A("pip", 0, 0, 8, "worried", faces=[(W("Pebble"), "deadpan")], clips=[("sadSlump", W("Pebble"))])], close(0, 0, -1.0), crowds=side_crowd("cheer", 0.3), punch=[W("Pebble")], **HALL)
c = W("Princess Ivy got")
S("05_ivy", c, [A("ivy", 0, -1, -10, "smug", faces=[(W("golden egg"), "bigHappy")], look=[0.03, 0])], close(0, -1, 1.0), vfx=[EGG(2.6, -3), aura(2.6, -3, GD, sparks=16, count=8, height=5)],
  sound="whoosh", **HALL)
c = W("It hatched before")
f = fr(W("hatched"), c)
S("06_hatch", c, [], cam((0, 3, 9), (2.6, 2.4, -3), (0.6, 3.4, 7.4), (2.6, 3.4, -3), 44, SHAKE_HIT(f)),
  vfx=[EGG(2.6, -3, True), {"type": "burst", "pos": [2.6, 1.6, -2.6], "color": GD, "at": f, "count": 30}, {"type": "flash", "at": f, "dur": 8, "peak": 0.4, "color": "#fff0c0"}, dragon(2.6, -7, -10, 0.22)],
  sfx=[{"type": "pop_c", "at": f}], punch=[W("hatched")], **HALL)
c = W("Her dragon was already")
S("07_horse", c, [A("ivy", -3, 2, 30, "smug")], cam((-3, 5, 14), (2, 5, -6), (-2, 5, 12), (2, 5.5, -6), 50), vfx=[dragon(3, -4, -20, 0.55, [{"f": 0, "v": "idle"}, {"f": 14, "v": "roar"}])],
  crowds=side_crowd("cheer", 0.4), sfx=[{"type": "thunder", "at": 14, "gain": -10}], punch=[W("horse")], **HALL)
c = W("My mom didn't laugh")
S("08_mom", c, [A("mom", -1.5, -4.4, 20, "dotSmile", clips=[("reachForward", -6)])], cam((3.5, 4.6, 6), (-1.5, 3.2, -5), (3, 4.6, 5), (-1.5, 3.2, -5), 42), vfx=HEARTH + [rock(-0.6, -6, y=1.45)],
  sound="whoosh", sfx=[{"type": "transition", "at": 0}], **HOME)
c = W("She polished my rock")
S("09_polish", c, [A("mom", -1.5, -4.4, 20, "happyArcs", clips=[("reachForward", -6)])], cam((4.8, 4.6, 3.6), (-1.0, 2.8, -5.4), (4.2, 4.4, 2.8), (-1.0, 2.8, -5.4), 38), vfx=HEARTH + [rock(-0.6, -6, y=1.45)], **HOME)
c = W("Rocks are just eggs")
S("10_patience", c, [A("mom", -1.5, -4.4, 30, "dotSmile", talk=[W("Rocks are"), W("patience")])], close(-1.5, -4.4, 1.0), vfx=HEARTH, punch=[W("patience")], **HOME)
c = W("Two strange things")
S("11_warm", c, [A("pip", 1.6, -5.4, -70, "blank", faces=[(W("always warm"), "starStruck")], clips=[("reachForward", -6)])], cam((-4.6, 4.4, -0.8), (0.4, 3.0, -5.6), (-4.0, 4.2, -1.4), (0.4, 3.0, -5.6), 42),
  vfx=HEARTH[:1] + [rock(-0.6, -6, y=1.45, glow=0.25), {"type": "steam", "pos": [-0.6, 3.4, -6], "count": 6, "spread": 0.8, "rise": 0.03, "size": 0.6, "color": "#ffe0c0", "opacity": 0.25}],
  punch=[W("warm")], **HOME)
c = W("And every time I picked")
CUPS = lambda: props(*[cyl((-3.5 + i * 0.9, 1.75, -6.4), (0.25, 0.5), col) for i, col in enumerate(["#c84a4a", "#4a7ac8", "#e8d8b8", "#5aa86a"])])
S("12_rattle", c, [A("pip", 1.6, -5.4, -70, "blank", faces=[(W("rattled"), "awkward")], clips=[("presentPlate", W("picked it up"))])], cam((3.4, 4.4, 3.6), (-1.2, 2.6, -5.8), (3.0, 4.4, 3.0), (-1.2, 2.6, -5.8), 40, RUMBLE(fr(W("rattled"), c), 24)),
  vfx=HEARTH[:1] + [CUPS(), rock(-0.6, -6, y=1.45)], sfx=[{"type": "click", "word": W("rattled")}, {"type": "click", "word": W("rattled"), "gain": -4}], punch=[W("rattled")], **HOME)
c = W("Mom said it was")
S("13_wind", c, [A("mom", -1.5, -4.4, 30, "smug", talk=True)], close(-1.5, -4.4, -1.0), vfx=HEARTH, punch=[W("wind")], **HOME)
c = W("Then came the Dragon")
S("14_trials", c, [], cam((0, 12, 26), (0, 5, -10), (0, 9, 20), (0, 5, -10), 54), vfx=[dragon(-9, -4, 40, 0.3), dragon(9, -6, -40, 0.34), dragon(6, -12, -20, 0.28)], crowds=side_crowd("cheer", 0.4),
  sound="whoosh", sfx=[{"type": "transition", "at": 0}, {"type": "crowd_cheer", "dur": "shot", "gain": -8}], punch=[W("Dragon Trials")], **HALL)
c = W("Every kid in the kingdom")
S("15_one_by_one", c, [A("king", 0, -8, 0, "smug", clips=[("castUpBoth", -6)])], med(0, -8, dist=14, y=4.6), crowds=side_crowd("cheer", 0.3), **HALL)
c = W("Ivy went first")
f = fr(W("roared"), c)
S("16_ivy_roar", c, [A("ivy", -3, 2, 30, "evilGrin", clips=[("pointSide", -4)])], cam((-6, 6, 18), (3, 8, -8), (-4, 6, 15), (3, 8.5, -8), 50, RUMBLE(f, 30)),
  vfx=[dragon(4, -6, -20, 0.5, [{"f": 0, "v": "idle"}, {"f": f, "v": "fire"}]), {"type": "flame", "pos": [-14, 9, -10], "size": 2.0, "light": 6}, {"type": "flame", "pos": [14, 9, -10], "size": 2.0, "light": 6}],
  crowds=side_crowd("cheer", 0.6), lookName="NIGHT_BLUE", look_=FIRE_L, set="throneRoom", sfx=[{"type": "thunder", "at": f, "gain": -4}], punch=[W("caught fire")])
c = W("The king clapped")
S("17_clap", c, [A("king", 0, -8, 0, "bigHappy", clips=[("clapLoop", -4)])], close(0, -8, 1.0), **HALL)
c = W("Then it was my turn")
S("18_my_turn", c, [A("pip", 0, 0, 0, "nervous", clips=[("reachForward", W("set my rock"))])], med(0, 0, side=2, dist=11, y=3.6), vfx=[rock(0.6, 1.8)], crowds=side_crowd(), sound="hit", **HALL)
c = W("Nothing happened")
S("19_nothing", c, [], cam((0.5, 1.6, 4.6), (0.6, 0.6, 1.8), (0.5, 1.4, 4.0), (0.6, 0.6, 1.8), 34), vfx=[rock(0.6, 1.8)], crowds=side_crowd(), sfx=[{"type": "clock_tick", "at": 4, "gain": -6}], punch=[W("Not a crack")], **HALL)
c = W("Hatch it")
S("20_hatch_it", c, [A("king", 0, -8, 10, "angryTalk", clips=[("pointYou", -2)], talk=True)], close(0, -8, -1.0), punch=[W("Hatch it")], **HALL)
c = W("I can't")
S("21_cant", c, [A("pip", 0, 0, -10, "puppyEyes", talk=True)], close(0, 0, 1.0), **HALL)
c = W("Ivy smiled")
S("22_will", c, [A("ivy", -3, 2, 40, "evilGrin", talk=[W("Then my dragon"), W("will")])], close(-3, 2, 1.0), vfx=[dragon(4, -6, -20, 0.5)], sound="hit", **HALL)
c = W("Her dragon breathed")
f = fr(W("breathed fire"), c)
S("23_fire", c, [A("pip", -2, 4, 160, "scream", clips=[("cower", W("breathed"))])], cam((-7, 6, 13), (3, 4, -6), (-6, 6, 11), (3, 4, -6), 52, RUMBLE(f, 40)),
  vfx=[dragon(4, -10, -20, 0.5, [{"f": 0, "v": "idle"}, {"f": max(0, f - 4), "v": "fire"}]), rock(0.6, 1.8, glow=0.4), {"type": "flash", "at": f + 6, "dur": 30, "peak": 0.4, "color": "#ff9a4a"}],
  crowds=side_crowd("stunned", 0), set="throneRoom", lookName="NIGHT_BLUE", look_=FIRE_L, sound="whoosh", sfx=[{"type": "thunder", "at": f, "gain": -2}], punch=[W("orange")])
c = W("When the smoke cleared")
S("24_glowing", c, [], cam((0.6, 1.8, 4.8), (0.6, 0.6, 1.8), (0.6, 1.6, 4.2), (0.6, 0.6, 1.8), 36, [{"f0": fr(W("floor was shaking"), c), "f1": fr(W("floor was shaking"), c) + 40, "ampDeg": [0.15, 0.3], "mode": "random"}]),
  vfx=[rock(0.6, 1.8, glow=0.45), {"type": "steam", "pos": [0.6, 1.0, 1.8], "count": 14, "spread": 3, "rise": 0.05, "size": 1.6, "color": "#5a4a4a", "opacity": 0.4}, aura(0.6, 1.8, "#ff5a2a", sparks=20, count=6, height=3)],
  set="throneRoom", lookName="NIGHT_BLUE", look_=FIRE_L, sfx=[{"type": "riser_fear", "at": 0, "gain": -6}], punch=[W("Glowing red")])
c = W("Fight back, Pebble")
S("25_fight_back", c, [A("bram", 5.0, 6, -40, "angryTalk", clips=[("armsUp", -2)], talk=True)], close(5.0, 6, 1.0, face=-40), crowds=side_crowd("cheer", 0.5), punch=[W("Fight back")], **HALL)
c = W("I could have thrown")
S("26_didnt", c, [A("pip", 0, 3.2, 180, "angryFrown", faces=[(W("I didn't"), "deadpan")])], close(0, 3.2, -1.0, face=180), vfx=[rock(0.6, 1.8, glow=0.7)], **HALL)
c = W("I just knocked on it")
f1 = fr(W("Three times"), c)
S("27_knock", c, [A("pip", 0, 3.4, 180, "neutralTalk", clips=[("reachForward", W("knocked"))])], cam((4.6, 4.2, -4.4), (0.3, 2.6, 2.4), (4.0, 4.0, -3.8), (0.3, 2.6, 2.4), 44),
  vfx=[rock(0.6, 1.8, glow=0.7)], sfx=[{"type": "pop_b", "word": W("knocked")}, {"type": "pop_b", "word": W("Three times")}, {"type": "pop_b", "word": W("Like a door")}], punch=[W("Three times")], **HALL)
c = W("The cups on every table")
f = fr(W("crown"), c)
S("28_crown", c, [A("king", 0, -8, 0, "hollowShock", faces=[(W("crown"), "scream")], clips=[("armsUp", W("crown"))])], med(0, -8, dist=12, y=4.4, shake=RUMBLE(0, 60)),
  vfx=[{"type": "embers", "count": 120, "box": [30, 10, 10], "centre": [0, 12, -8], "size": 0.14, "gain": 0.5, "rise": -0.05, "hot": "#c8c0b0", "cool": "#8a8070"}], crowds=side_crowd("stunned", 0),
  sfx=[{"type": "thunder", "at": 0, "gain": -8}], punch=[W("crown")], **HALL)
c = W("Then the rock cracked")
f = fr(W("cracked"), c)
S("29_cracked", c, [], cam((0.6, 1.6, 4.4), (0.6, 0.6, 1.8), (0.6, 1.5, 3.8), (0.6, 0.6, 1.8), 36, SHAKE_HIT(f)),
  vfx=[rock(0.6, 1.8, cracked=True), {"type": "burst", "pos": [0.6, 0.6, 2.1], "color": GD, "at": f, "count": 30}, {"type": "flash", "at": f, "dur": 8, "peak": 0.5, "color": "#fff0c0"}],
  sound="hit", sfx=[{"type": "pop_c", "at": f}], punch=[W("no dragon")], **HALL)
c = W("That thin gold line")
S("30_eye", c, [], cam((0.6, 0.8, 3.6), (0.6, 0.6, 1.8), (0.6, 0.75, 3.1), (0.6, 0.6, 1.8), 34), vfx=[rock(0.6, 1.8, cracked=True)],
  sfx=[{"type": "riser", "word": W("glowing gold eye"), "lead": 1.0, "gain": -4}], punch=[W("eyelid"), W("eye")], **HALL)
c = W("It blinked")
S("31_blink", c, [], cam((0.6, 0.75, 3.0), (0.6, 0.6, 1.8), (0.6, 0.72, 2.8), (0.6, 0.6, 1.8), 30), vfx=[rock(0.6, 1.8, cracked=True), {"type": "flash", "at": 6, "dur": 5, "peak": 0.25, "color": "#000000"}],
  sfx=[{"type": "pop_soft", "at": 6}], punch=[W("blinked")], **HALL)
c = W("Outside, the mountain")
S("32_mountain_blink", c, [], cam((0, 6, 30), (0, 50, -150), (0, 6, 26), (0, 52, -150), 50), vfx=[MOUNTAIN, props(cyl((-8, 50, -124), (2.6, 0.4), GD, rotX=90, glow=1.0), cyl((8, 50, -124), (2.6, 0.4), GD, rotX=90, glow=1.0))],
  sound="whoosh", punch=[W("blinked too")], shadow={"focus": [0, 0, -40], "extent": 120}, **{k: v for k, v in YARD.items() if k != "shadow"})
c = W("It wasn't a rock")
S("33_alive", c, [A("pip", 0, 3.4, 0, "hollowShock", faces=[(W("was alive"), "blank")], look=[0, -0.04])], close(0, 3.4, 1.0), vfx=[rock(0.6, 1.8, cracked=True)], punch=[W("alive")], **HALL)
c = W("It stood up")
GOLEM = lambda acts, size=5.2: {"type": "golem", "pos": [0, -140], "yaw": 0, "size": size, "glow": GD, "acts": acts}
S("34_stood", c, [], cam((0, 4, 34), (0, 40, -140), (0, 3, 30), (0, 60, -140), 56, RUMBLE(0, 80)),
  vfx=[GOLEM([{"f": 0, "v": "idle"}, {"f": 20, "v": "roar"}]), {"type": "embers", "count": 600, "box": [80, 40, 30], "centre": [0, 50, -140], "size": 0.5, "gain": 0.9, "rise": -0.08, "hot": "#ffffff", "cool": "#dfe8ff"}],
  sound="hit", sfx=[{"type": "thunder", "at": 0, "gain": 0}, {"type": "riser_burst", "at": 18}], punch=[W("stood up")], shadow={"focus": [0, 0, -40], "extent": 160}, **{k: v for k, v in YARD.items() if k != "shadow"})
c = W("Every dragon in the kingdom")
S("35_lay_down", c, [A("ivy", 4, 4, 160, "hollowShock")], cam((-6, 5, 18), (4, 3, -4), (-5, 4.4, 15), (4, 3, -4), 48),
  vfx=[dragon(8, -6, -30, 0.5, y=-1.4), dragon(-6, -14, 30, 0.34, y=-1.0), GOLEM([{"f": 0, "v": "idle"}])], crowds=[], punch=[W("lay down")], **{k: v for k, v in YARD.items()})
c = W("Even Ivy's")
S("36_even_ivy", c, [A("ivy", 0, 0, -10, "crying")], close(0, 0, 1.0), vfx=[dragon(6, -9, -30, 0.5, y=-1.4)], **YARD)
c = W("The mountain looked at me")
S("37_waited", c, [A("pip", 0, 4, 180, "blank")], cam((2, 2.4, 12), (0, 40, -140), (1.6, 2.2, 10.8), (0, 42, -140), 52), vfx=[GOLEM([{"f": 0, "v": "idle"}])], punch=[W("waited")],
  shadow={"focus": [0, 0, -40], "extent": 160}, **{k: v for k, v in YARD.items() if k != "shadow"})
c = W("My mom was in the doorway")
S("38_mom_door", c, [A("mom", 0, -4, 0, "dotSmile", faces=[(W("Patience"), "happyArcs")], talk=[W("Patience"), W("she said", 1)])], med(0, -4, dist=12, y=4.0), vfx=[props(box((0, 3.6, -5.6), (6, 7.2, 1), "#6a4a3a"), box((0, 3.0, -5.0), (3.2, 6.0, 0.2), "#ffcf80", glow=0.6))], punch=[W("Patience")], **YARD)
c = W("Now nobody calls me")
S("39_now", c, [A("pip", 0, 4, 180, "smug", clips=[("reachForward", W("knock three"))])], cam((5, 3, 14), (-2, 30, -140), (4, 3, 12), (-2, 34, -140), 54),
  vfx=[GOLEM([{"f": 0, "v": "idle"}, {"f": fr(W("answers"), c), "v": "roar"}]), {"type": "embers", "count": 200, "box": [80, 40, 30], "centre": [0, 50, -140], "size": 0.5, "gain": 0.9, "rise": -0.08, "hot": "#ffffff", "cool": "#dfe8ff"}],
  sfx=[{"type": "pop_b", "word": W("knock three")}, {"type": "thunder", "word": W("answers"), "gain": -4}], punch=[W("answers")], shadow={"focus": [0, 0, -40], "extent": 160}, **{k: v for k, v in YARD.items() if k != "shadow"})

finish("rock-egg", names=["Ivy", "Pebble"], keys=["dragon egg", "It was a rock", "Pebble", "gold line", "warm", "rattled", "Glowing red", "Three times", "gold eye", "blinked", "alive", "stood up", "Patience"])
