"""Builds story.json for "one-second" (22/12 batch): he can stop time for one second, and he did it 950,000 times in a row."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
BUSC, ICE = "#f08a24", "#bfe8ff"
YARD = dict(set="schoolFront", lookName="DAY_BLUE", setParams={"bus": False}, shadow={"focus": [0, 0, -8], "extent": 50})
MEADOW = dict(set="forest", lookName="DAY_BLUE", setParams={"tent": False, "leaves": ["#4a9a4a", "#5aa84a", "#3a8a4a"], "ground": "#6aa84a"}, shadow={"focus": [0, 0, -14], "extent": 70})
FROZEN = dict(MEADOW, lookName="DAY_COOL", look_={"lights": {"hemi": {"sky": "#e4f0ff", "ground": "#7a8a9a", "intensity": 2.0}, "key": {"color": "#fff8f4", "intensity": 1.9, "from": [0.4, 0.8, 0.6], "shadow": True}}})
CANYON = dict(set="beach", lookName="DAY_BLUE", setParams={"tower": False, "umbrellas": [], "sand": "#7ab04a"}, shadow={"focus": [0, 8, -22], "extent": 90})
CANYON_RED = dict(CANYON, lookName="SKY_RED")
CAFE = dict(set="cafeteria", lookName="INTERIOR_BRIGHT")
HOME = dict(set="livingRoom", lookName="INTERIOR_BRIGHT", setParams={"wall": "#c8dcc8", "wallDark": "#a4bca4", "sofa": "#a85a4a", "rug": "#4a7a8a"})
SUNSET = dict(MEADOW, lookName="GOLDEN_HOUR")
snap = lambda at=0: {"type": "flash", "at": at, "dur": 12, "color": ICE, "peak": 0.75}
still = dict(idle=False, blink=False)


def bus(yaw_x=True):
    """the school bus around the origin (wheels on y = 0), driving toward +X"""
    out = [box((0, 3.3, 0), (15, 4.8, 5), BUSC), box((8.2, 2.4, 0), (2.2, 3, 4.8), BUSC), box((0, 6.0, 0), (14.4, 0.7, 4.6), "#fff0d8"), box((0, 2.5, 0), (15.1, 0.35, 5.1), "#20222a"), box((7.56, 4.6, 0), (0.1, 1.9, 4.2), "#a8dcf4")]
    for i in range(6):
        out.append(box((-6 + i * 2.35, 4.5, 0), (1.8, 1.6, 5.1), "#a8dcf4", glow=0.15))
        out.append(box((-6 + i * 2.35, 4.0, 2.56), (0.8, 0.9, 0.06), ["#e8c0a0", "#8a5a3c", "#f0d0b0"][i % 3]))
    return out + [cyl((x, 1.0, z), (1.1, 0.6), "#141414", rotX=90) for x in (-5, 5.4) for z in (-2.3, 2.3)]


DECK, ZB = 17, -22
def gorge(*on):
    """two cliffs, the river between them; the old bridge spans it at y = 17"""
    r = random.Random(5)
    out = [box((0, 0.3, -30), (26, 0.5, 90), "#3aa0d8"), *[box((r.uniform(-9, 9), 0.6, -60 + i * 6), (r.uniform(3, 7), 0.08, 0.4), "#e8f8ff") for i in range(13)]]
    for sx in (-1, 1):
        out += [box((sx * 25, DECK / 2 - 0.6, -26), (26, DECK, 60), "#8a6a4a"), box((sx * 25, DECK - 0.7, -26), (26.4, 1.6, 60.4), "#5aa040"), box((sx * 25, DECK + 0.15, ZB), (26.4, 0.2, 8), "#5a5a62")]
        out += [box((sx * 12.4, r.uniform(2, 13), -44 + i * 7), (2.2, r.uniform(3, 6), 4), "#7a5a3e") for i in range(6)]
    return props(*out, *on)


half = lambda sx, move: props(box((-sx * 6, 0, 0), (12, 0.8, 8), "#8a8a92"), box((-sx * 6, 1.0, 3.8), (12, 1.4, 0.3), "#a8483a"), box((-sx * 6, 1.0, -3.8), (12, 1.4, 0.3), "#a8483a"), move=[dict(k, pos=[sx * 12, DECK, ZB]) for k in move])
whole = lambda: [half(-1, [{"f": 0}]), half(1, [{"f": 0}])]
broken = lambda a=-28, b=34: [half(-1, [{"f": 0, "rot": [0, 0, a]}]), half(1, [{"f": 0, "rot": [0, 0, b]}])]
WIDE = lambda x0=0, d=0: cam((x0 + 2, 25, 26), (0, 12, ZB), (x0, 23 - d, 21 - d), (0, 12, ZB), 52)


def grass(seed=3, n=40):
    r = random.Random(seed)
    return [box((r.uniform(-12, 12), 0.4, r.uniform(-16, 3)), (0.14, 0.9, 0.14), "#5a9a3a", rotZ=r.randint(-15, 15)) for _ in range(n)]


TRENCH = [box((3.2, 0.05, -12), (2.6, 0.12, 46), "#6a4a30"), box((1.7, 0.45, -12), (0.5, 0.9, 46), "#4f8a34"), box((4.7, 0.45, -12), (0.5, 0.9, 46), "#4f8a34")]
MARKS = lambda n=170: props(box((0, 4.5, -2), (18, 9, 0.3), BUSC), *[box((-6.6 + (i % 22) * 0.6, 7.4 - (i // 22) * 0.72, -1.8), (0.09, 0.5, 0.06), "#2a1a10", rotZ=(-38 if i % 5 == 4 else 0)) for i in range(n)])
LUNCH = lambda n, z=2.6: [q for i in range(n) for q in (box((-(n - 1) * 0.6 + i * 1.2, 3.05, z), (1.0, 0.7, 0.7), ["#e05a4a", "#4a8ad8", "#5ab06a", "#a86ad8"][i % 4]), box((-(n - 1) * 0.6 + i * 1.2, 3.46, z), (0.4, 0.14, 0.14), "#f4f2ee"))]
KIDS = [{"palette": "water", "count": 22, "area": [-9, -9, 9, -7.6], "facing": 180, "cheer": 0, "mood": "stunned", "seed": 9}]

# ================================================================== shots
S("00_stop", "I can stop time", [A("pip", 0, -6, 0, "smug", clips=[("handUpQuickL", 4)])], drone(0, -6, high=32, back=44), sound="whoosh", crowds=[{"palette": "water", "count": 24, "area": [-14, -20, 14, -12], "facing": 180, "cheer": 0.4, "seed": 4}], **YARD)
c = W("but only for one second")
S("01_only", c, [A("pip", 0, -6, 0, "deadpan", faces=[(W("one second"), "awkward")])], close(0, -6, 0.8), punch=[W("one second")], sfx=[{"type": "clock_tick", "word": W("one second")}], **YARD)
hud("one second", "power", "stop time: 1.0 s", HUD_MAGIC, 1.5)
c = W("I snap my fingers")
S("02_snap", c, [A("pip", 0, -6, 0, "smug", clips=[("handUpQuickL", 0)])], close(0, -6, -0.8, push=0.12), vfx=[snap(fr(W("and the whole"), c))], sfx=[{"type": "click", "at": 3}], **YARD)
c = W("and the whole world freezes")
S("03_freeze", c, [A("mika", -1.5, -8, 20, "laugh", clips=[("jumpJoy", -7)], **still)], cam((3, 6, 8), (0, 5, -10), (2, 5.6, 6.6), (0, 5, -10), 50), vfx=[props(*[box((-6 + i * 2.2, 8 + (i * 5) % 4, -12), (1.2, 0.14, 0.4), "#26262e", rotZ=16 * (-1) ** i) for i in range(6)])], sound="hit", set="schoolFront", lookName="DAY_COOL", setParams={"bus": False}, look_=FROZEN["look_"])
c = W("The birds, the rain")
S("04_birds", c, [], cam((2, 4, 6), (0, 7, -12), (1.4, 4.4, 5), (0, 7, -12), 46), vfx=[props(*[box((-3.4 + 2.2 * i + dx, 7 + i % 2 * 1.6, -8), (0.9, 0.12, 0.5), "#26262e", rotZ=rz) for i in range(4) for dx, rz in ((-0.4, 24), (0.4, -24))], *[box((-6 + (i * 37 % 120) / 10, 2 + (i * 53 % 90) / 10, -4 - i % 5), (0.07, 0.6, 0.07), "#7ac0f0", glow=0.3) for i in range(60)])], sfx=[{"type": "pop_soft", "at": 0}], set="schoolFront", lookName="DAY_COOL", setParams={"bus": False}, look_=FROZEN["look_"])
BALL = lambda *m: props(*[cyl((0, 0, 0), (0.56, 0.62), "#ffffff", rotX=x, rotZ=z) for x, z in ((90, 0), (0, 0), (0, 90), (45, 0), (-45, 0))], cyl((0, 0, 0.3), (0.2, 0.52), "#20222a", rotX=90), *[cyl((0.4 * math.sin(k * 1.257), 0.4 * math.cos(k * 1.257), 0.24), (0.1, 0.4), "#20222a", rotX=90) for k in range(5)], move=list(m))
c = W("the soccer ball")
S("05_ball", c, [A("pip", 0, -6, 0, "deadpan", faces=[(W("in the face"), "nervous")])], cam((2.2, 4.9, 2.6), (0, 4.2, -5.4), (1.7, 4.7, 1.8), (0, 4.2, -5.2), 42), vfx=[BALL({"f": 0, "pos": [0.95, 4.4, -4.2]})], punch=[W("in the face")], sfx=[{"type": "pop_b", "at": 0}], set="schoolFront", lookName="DAY_COOL", setParams={"bus": False}, look_=FROZEN["look_"])
c = W("Then it all starts")
S("06_again", c, [A("pip", -0.4, -6, 0, "smug")], med(0, -6, 0.6, dist=11.4), vfx=[BALL({"f": 0, "pos": [0.9, 4.6, -4.4]}, {"f": 14, "pos": [2.2, 4.6, -26], "rot": [400, 0, 0]})], sound="whoosh", **YARD)
c = W("My best friend Mika")
S("07_mika", c, [A("mika", 0, -6, 0, "deadpan", faces=[(W("worst power"), "smug")])], med(0, -6, -0.7, dist=11.4), punch=[W("worst power")], **YARD)
c = W('"My cousin can fly')
S("08_cousin", c, [A("cousin", 0, 0, 0, "smug", clips=[("armsUp", -8)], glow=[{"f": 0, "v": 0.6}], glowColor="#7ab0ff")], cam((1.2, 1.6, 9), (0, 5.4, 0), (0.8, 1.2, 8), (0, 5.8, 0), 50), vfx=[aura(0, 0, "#7ab0ff"), embers((0, 3, 0), (4, 6, 4), ("#e8f4ff", "#7ab0ff"), 60, 0.2)], sfx=[{"type": "whoosh_air", "at": 0}], **MEADOW)
c = W('"You can duck')
S("09_duck", c, [A("mika", 0, -6, 0, "smug", talk=True, clips=[("pointYou", 0)])], close(0, -6, 0.8), punch=[W("duck")], sfx=[{"type": "pop_soft", "word": W("duck")}], **YARD)
c = W("She also says")
S("10_weird", c, [A("pip", 0, -4, 0, "deadpan", faces=[(W("She's not wrong"), "awkward")])], close(0, -4, -0.8), **CAFE)
c = W("My mom cuts my hair")
SCISSORS = [box((0.35, 6.9, 0.8), (0.16, 1.5, 0.1), "#d8dce4", rotZ=20), box((-0.05, 6.9, 0.8), (0.16, 1.5, 0.1), "#d8dce4", rotZ=-20), cyl((0.65, 7.7, 0.8), (0.24, 0.1), "#d83a3a", rotX=90), cyl((-0.35, 7.7, 0.8), (0.24, 0.1), "#d83a3a", rotX=90)]
S("11_hair", c, [A("pip", 0, 0, 0, "neutralTalk", faces=[(W("it's in my eyes"), "worried")]), A("mom", 1.9, -1.2, -25, "dotSmile", clips=[("reachForward", -8)])], cam((0.8, 5.4, 12), (0.7, 4.6, 0), (0.8, 5.2, 10.8), (0.7, 4.6, 0), 46), vfx=[props(*SCISSORS)], sfx=[{"type": "click", "at": 4}, {"type": "click", "at": 14}], **HOME)
c = W("I eat four lunches")
S("12_lunch", c, [A("pip", 0, -4, 0, "bigHappy")], cam((0.8, 5.2, 7.4), (0, 3.7, -3), (0.6, 4.9, 6.2), (0, 3.7, -3), 44), vfx=[props(box((0, 2.5, -1.4), (6, 0.3, 2.2), "#e8e4dc"), box((0, 1.2, -1.4), (0.8, 2.4, 0.8), "#8a8a92"), *LUNCH(4, -1.3))], punch=[W("four")], sfx=[{"type": "pop_b", "word": W("four")}], **CAFE)
c = W("And I fall asleep")
S("13_sleep", c, [A("pip", 0, -10, 10, "eyesClosedTalk", clips=[("sitFloor", -10)], blink=False)], cam((1.6, 4.6, -1), (0, 2.8, -10), (1.2, 4.2, -2.2), (0, 2.7, -10), 44), vfx=[props(box((1.5, 5.4, -9.4), (0.9, 0.9, 0.1), "#ffffff", text="Z", textColor="#4a6ad8", rotZ=-10), box((2.2, 6.8, -9.4), (1.2, 1.2, 0.1), "#ffffff", text="Z", textColor="#4a6ad8", rotZ=12))], set="schoolHallway", lookName="INTERIOR_BRIGHT", sfx=[{"type": "pop_soft", "at": 4}])
c = W("That Tuesday, the school bus")
S("14_bridge", c, [], cam((6, 27, 30), (0, 14, ZB), (3, 25, 26), (0, 15, ZB), 52), vfx=[gorge(), *whole(), props(*bus(), move=[{"f": 0, "pos": [-26, DECK + 0.4, ZB]}, {"f": 80, "pos": [-6, DECK + 0.4, ZB]}])], sfx=[{"type": "riser", "at": 0, "gain": -8}], **CANYON)
c = W("I was walking behind")
S("15_late", c, [A("pip", 0, -4, 0, "awkward", clips=[("walk", -4)], path=[{"u": 0, "pos": [0, -8]}, {"u": 1, "pos": [0, -2]}])], cam((1.2, 5, 11), (0, 4, -6), (1.0, 4.8, 9.6), (0, 4, -2), 44), vfx=[props(box((0, 0.06, -10), (8, 0.12, 60), "#5a5a62"), *[box((0, 0.14, -30 + i * 7), (0.35, 0.05, 3), "#f4f2ee") for i in range(6)])], **CANYON)
c = W("Mika waved at me")
S("16_wave", c, [A("mika", 0, 0, 0, "bigHappy", clips=[("wave", 0)])], cam((0.4, 4.8, 9), (0, 4.4, 0), (0.3, 4.7, 8), (0, 4.4, 0), 46), vfx=[props(box((0, 1.4, 1.2), (12, 2.8, 0.4), BUSC), box((0, 9, 1.2), (12, 3, 0.4), BUSC), box((-3.6, 5, 1.2), (1.4, 5.4, 0.4), BUSC), box((3.6, 5, 1.2), (1.4, 5.4, 0.4), BUSC), box((0, 4.4, -4), (14, 9, 0.3), "#5a4a44"), box((-2.4, 1.7, 1.45), (1.2, 0.7, 0.1), "#ff3a2a", glow=0.8), box((2.4, 1.7, 1.45), (1.2, 0.7, 0.1), "#ff3a2a", glow=0.8))], **MEADOW)
c = W("And the bridge broke")
S("17_broke", c, [], cam((3, 22, 14), (0, 16, ZB), (2, 21, 12), (0, 14, ZB), 50, SHAKE_HIT(6)), vfx=[gorge(), half(-1, [{"f": 6, "rot": [0, 0, 0]}, {"f": 30, "rot": [0, 0, -24]}]), half(1, [{"f": 6, "rot": [0, 0, 0]}, {"f": 26, "rot": [0, 0, 32]}]), props(*bus(), move=[{"f": 0, "pos": [-5, DECK + 0.4, ZB]}, {"f": 8, "pos": [-4, DECK + 0.4, ZB]}, {"f": 34, "pos": [-3, DECK - 2.6, ZB], "rot": [0, 0, -24]}]),
  *[props(box((0, 0, 0), (1.4, 0.8, 1.6), "#8a8a92"), move=[{"f": 6, "pos": [-2 + 2 * i, DECK, ZB + 2]}, {"f": 34, "pos": [-3 + 2.6 * i, 3, ZB + 3], "rot": [200, 90, 140]}]) for i in range(3)]], sound="hit", punch=[W("broke")], **CANYON)
c = W("The road just opened")
S("18_opened", c, [A("pip", 0, 0, 0, "hollowShock", faces=[(W("The bus tipped"), "scream")])], close(0, 0, 0.8), sfx=[{"type": "thunder", "at": 0, "gain": -4}], **MEADOW)
DUSKR = dict(MEADOW, lookName="SKY_RED")
c = W("Twenty-two kids")
S("19_river", c, [], cam((2, 23, -8), (-1, 13, ZB), (1, 24, -11), (0, 2, ZB), 54), vfx=[gorge(), *broken(), props(*bus(), move=[{"f": 0, "pos": [-3, DECK - 2.6, ZB], "rot": [0, 0, -24]}, {"f": 60, "pos": [-1.6, DECK - 4.4, ZB], "rot": [0, 0, -34]}])], sfx=[{"type": "riser_fear", "at": 0, "gain": -6}], **CANYON_RED)
hud("Twenty-two kids", "on the bus", "22 kids", HUD_DANGER, 1.6)
c = W("I snapped my fingers. One")
S("20_snap", c, [A("pip", 0, 0, 0, "grittedAngry", clips=[("handUpQuickL", 0)])], close(0, 0, -0.8, push=0.12), vfx=[snap(max(5, fr(W("One second. I ran"), c)))], sound="hit", sfx=[{"type": "click", "at": 3}], **DUSKR)
c = W("I ran three steps")
ICEB = [box((-14 + i * 4, 2 + (i * 5 % 7), -14 - i % 3 * 3), (0.9, 0.7, 0.8), "#8a8a92", rotZ=i * 35, rotX=i * 20) for i in range(8)]
S("21_three", c, [A("pip", 0, 0, 0, "grittedAngry", clips=[("runLeaning", -4)], path=[{"u": 0, "pos": [0, -7]}, {"u": 1, "pos": [0, -2]}])], cam((1.4, 4.8, 11), (0, 4, -6), (1.2, 4.6, 9.4), (0, 4, -2), 46), vfx=[props(*ICEB)], sfx=[{"type": "whoosh_short", "at": 0}], **FROZEN)
hud("I ran three steps", "stops", "1", HUD_MAGIC, 1.0)
c = W("Then it started again")
S("22_more", c, [], cam((6, 20, 4), (-2, 14, ZB), (5, 19, 2), (-2, 12, ZB), 46, RUMBLE(0, 30)), vfx=[gorge(), *broken(), props(*bus(), move=[{"f": 0, "pos": [-1.6, DECK - 4.4, ZB], "rot": [0, 0, -34]}, {"f": 40, "pos": [-0.8, DECK - 6.4, ZB], "rot": [0, 0, -46]}])], sfx=[{"type": "riser", "at": 0, "gain": -4}], **CANYON_RED)
c = W("I snapped again")
S("23_again", c, [A("pip", 0, 0, 0, "grittedAngry", clips=[("handUpQuickL", 0), ("runLeaning", W("Three more"))], path=[{"u": 0, "pos": [0, -5]}, {"u": 0.4, "pos": [0, -5]}, {"u": 1, "pos": [0, -1]}])], cam((-1.2, 4.8, 9), (0, 4, -5), (-1.0, 4.6, 8.4), (0, 4, -1), 48), vfx=[snap(4), props(*ICEB)], sfx=[{"type": "click", "at": 2}, {"type": "whoosh_short", "word": W("Three more")}], **FROZEN)
hud("Three more steps", "stops", "2", HUD_MAGIC, 1.0)
c = W("One second isn't enough")
S("24_enough", c, [A("pip", 0, 0, 0, "worried", faces=[(W("But nobody ever"), "deadpan")])], close(0, 0, 0.7, push=0.1), **FROZEN)
c = W("how many times I can")
S("25_howmany", c, [A("pip", 0, 0, 0, "smug", clips=[("handUpQuickL", 0)])], close(0, 0, -0.6, dist=7.6, push=0.12), vfx=[snap(max(8, fr(W("do it.", 0, c), c)))], sound="hit", sfx=[{"type": "riser_burst", "at": 0, "gain": -5}], punch=[W("do it", 0, c)], **FROZEN)
c = W("Mika told me later")
S("26_later", c, [A("mika", 0, -4, 0, "worried")], close(0, -4, 0.8), sfx=[{"type": "transition", "at": 0}], **CAFE)
c = W("She was falling")
S("27_falling", c, [A("mika", 0, 0, 0, "scream", clips=[("armsUp", -8)], faces=[(W("She closed her eyes"), "eyesClosedTalk")])], cam((0.8, 5.6, 8.4), (0, 4.2, 0), (-0.6, 6, 7.4), (0, 4.2, 0), 48, RUMBLE(0, 40)), vfx=[props(box((0, 5, -5), (16, 11, 0.4), "#5a4a44"), *[box((-4.6 + i * 3.1, 6, -4.7), (2.2, 2.6, 0.1), "#ff9a7a", glow=0.6) for i in range(4)], *[box((-3 + i * 1.6, 5 + (i % 3) * 1.4, 1), (0.6, 0.5, 0.2), ["#4a8ad8", "#f4f2ee", "#5ab06a"][i % 3], rotZ=i * 40) for i in range(5)])], sound="whoosh", **DUSKR)
c = W("She opened them")
S("28_grass", c, [A("mika", 0, 0, 0, "hollowShock", clips=[("sitFloor", -10)])], cam((1.4, 5, 10), (0, 2.8, 0), (1.0, 4.4, 8.6), (0, 2.8, 0), 42), vfx=[props(*grass())], sound="hit", punch=[W("sitting on the grass")], **MEADOW)
c = W("All of them were")
S("29_line", c, [], cam((-7, 7, 8), (-2, 2.4, -8), (4, 6.6, 7.6), (2, 2.4, -8), 50), vfx=[props(*grass(4))], crowds=KIDS, sfx=[{"type": "bell_pop", "at": 2}], punch=[W("perfect line")], **MEADOW)
hud("Twenty-two kids", "safe", "22 / 22", HUD_OK, 1.6, nth=1)
c = W("Even the driver")
S("30_driver", c, [A("driver", 0, 0, 0, "blank", clips=[("presentPlate", -8)], faces=[(W("Even his coffee"), "hollowShock")])], close(0, 0, 0.7, y=3.8, dist=9.4), vfx=[props(cyl((-0.7, 3.4, 1.7), (0.36, 0.9), "#f4f2ee"), cyl((-0.7, 3.86, 1.7), (0.3, 0.05), "#6a3a1a")), {"type": "steam", "pos": [-0.7, 4.1, 1.7], "count": 4, "spread": 0.2, "rise": 1.2, "size": 0.45, "opacity": 0.35}], sfx=[{"type": "pop_soft", "word": W("coffee")}], punch=[W("coffee")], **MEADOW)
c = W("Then Mika turned")
S("31_turned", c, [A("mika", 0, 0, 30, "neutralTalk", faces=[(W("saw me"), "hollowShock")])], close(0, 0, 1.0), sfx=[{"type": "riser", "at": 0, "gain": -6}], **SUNSET)
c = W("My hair was down")
S("32_long", c, [A("pipLong", 0, 0, 0, "blank")], cam((1.4, 5.6, 14), (0, 3.4, 0), (0.8, 4.8, 10), (0, 3.7, 0), 42), vfx=[props(*grass(6))], sound="hit", punch=[W("my waist")], **SUNSET)
c = W("There was nothing left")
S("33_laces", c, [A("mika", 7, -9, -30, "hollowShock"), A("pipLong", 0, 0, 15, "blank")], cam((2.6, 3.2, 11.4), (0, 0.9, 0), (2.0, 2.8, 10.4), (0, 0.8, 0), 20), vfx=[props(*[box((x, 0.42, 0.9), (0.7, 0.07, 0.12), "#f4f2ee", rotZ=q) for x in (-0.42, 0.52) for q in (22, -22)], *[box((x + 0.3, 0.12, 1.2), (0.07, 0.07, 0.7), "#f4f2ee", rotY=30) for x in (-0.42, 0.52)])], punch=[W("the laces")], sfx=[{"type": "pop_soft", "word": W("the laces")}], **SUNSET)
c = W("I was so skinny")
S("34_skinny", c, [A("pipLong", 0, 0, -8, "dotSmile", faces=[(W("she didn't recognize"), "puppyEyes")])], close(0, 0, -0.8), **SUNSET)
c = W("There was a path")
S("35_path", c, [], cam((4.4, 7, 10), (3.2, 0.6, -8), (3.6, 5.6, 7), (3.2, 0.6, -12), 50), vfx=[props(*TRENCH, *grass(8))], sound="whoosh", **SUNSET)
c = W("It was as deep")
S("36_deep", c, [A("pipLong", 3.2, 0, 0, "deadpan")], cam((5.4, 3.4, 9), (3.2, 2.6, 0), (4.8, 3, 7.8), (3.2, 2.4, 0), 48), vfx=[props(*TRENCH, box((3.2, 0.7, 1.1), (3.4, 1.4, 0.2), "#5a3e28"), box((3.2, 1.45, 1.1), (3.6, 0.2, 0.5), "#4f8a34"))], **SUNSET)
c = W("Somebody had walked")
S("37_thousands", c, [A("mika", 0, 0, 20, "hollowShock", look=[0, -0.04])], close(0, 0, 0.8), punch=[W("thousands of times")], **SUNSET)
c = W("And on the side")
S("38_marks", c, [], cam((-3, 5.4, 8), (-2, 5, -2), (2, 5.4, 7), (1, 5, -2), 44), vfx=[MARKS()], sfx=[{"type": "click", "at": 4}], punch=[W("little marks")], **SUNSET)
c = W("She started counting")
S("39_counting", c, [A("mika", 0, 0, 0, "neutralTalk", clips=[("pointSide", -8)], faces=[(W("She stopped at"), "hollowShock")])], cam((1.4, 5, 10.6), (0, 4.4, 0), (1.0, 4.8, 9.2), (0, 4.4, 0), 44), vfx=[MARKS()], sound="hit", punch=[W("nine hundred thousand")], **SUNSET)
hud("nine hundred thousand", "marks", "900,000+", HUD_DANGER, 1.8)
c = W('"How long were you')
S("40_howlong", c, [A("mika", 0, 0, 0, "puppyEyes", talk=True)], close(0, 0, 0.7, push=0.1), **SUNSET)
c = W("I hadn't used")
S("41_voice", c, [A("pipLong", 0, 0, 0, "blank")], close(0, 0, -0.8), **SUNSET)
c = W('"Eleven days')
S("42_eleven", c, [A("pipLong", 0, 0, 0, "dotSmile", talk=True)], close(0, 0, -0.5, dist=7.6), sound="hit", punch=[W("Eleven days")], **SUNSET)
c = W("Nine hundred and fifty")
S("43_onebyone", c, [A("pip", 0, 0, 0, "grittedAngry", clips=[("walk", -4)], path=[{"u": 0, "pos": [0, -9]}, {"u": 1, "pos": [0, -2]}])], cam((1.6, 5.4, 11), (0, 4.4, -8), (1.2, 5, 9.4), (0, 4, -2), 48), vfx=[snap(0), snap(22), snap(44), snap(66), props(*ICEB, *grass(9))], sfx=[{"type": "clock_tick", "at": 0}, {"type": "clock_tick", "at": 22}, {"type": "clock_tick", "at": 44}], **FROZEN)
hud("Nine hundred and fifty", "stops", "950,400", HUD_MAGIC, 2.0)
c = W("She looked at my hair")
S("44_quiet", c, [A("mika", 0, 0, 0, "worried", faces=[(W("really quiet"), "puppyEyes")])], close(0, 0, 0.8), **SUNSET)
c = W("She was thinking about")
S("45_other", c, [A("pip", 0, 0, 0, "deadpan"), A("mom", 1.9, -1.2, -25, "worried", clips=[("reachForward", -8)])], cam((0.8, 5.4, 12), (0.7, 4.6, 0), (0.8, 5.2, 11), (0.7, 4.6, 0), 46), vfx=[props(*SCISSORS)], set="livingRoom", lookName="PAST_GRAY", setParams=HOME["setParams"], sfx=[{"type": "whoosh_air", "at": 0}])
c = W("The four lunches")
S("46_lunches", c, [A("pip", 0, -4, 0, "worried")], cam((0.8, 5.2, 7.4), (0, 3.7, -3), (0.6, 4.9, 6.6), (0, 3.7, -3), 44), vfx=[props(box((0, 2.5, -1.4), (6, 0.3, 2.2), "#e8e4dc"), box((0, 1.2, -1.4), (0.8, 2.4, 0.8), "#8a8a92"), *LUNCH(4, -1.3))], set="cafeteria", lookName="PAST_GRAY", sfx=[{"type": "pop_soft", "at": 0}])
c = W("The dog that never")
DOG = [box((0, 1.3, 0), (2.4, 1.2, 1.1), "#c88a4a"), box((1.5, 2.2, 0), (1.1, 1.1, 1.0), "#d89a5a"), box((2.1, 2.0, 0), (0.5, 0.5, 0.6), "#f0d8b0"), box((1.3, 2.9, 0.35), (0.35, 0.5, 0.2), "#8a5a2a"), box((1.3, 2.9, -0.35), (0.35, 0.5, 0.2), "#8a5a2a"), box((1.75, 2.35, 0.52), (0.16, 0.16, 0.05), "#141414"), box((-1.4, 2.0, 0), (0.25, 1.0, 0.25), "#c88a4a", rotZ=30), *[box((x, 0.4, z), (0.35, 0.8, 0.35), "#b87a3a") for x in (-0.8, 0.8) for z in (-0.35, 0.35)]]
S("47_dog", c, [A("pip", -3.2, -7, 25, "deadpan", clips=[("handUpQuickL", -8)])], cam((1.6, 5, 9), (0, 2.6, -4), (1.2, 4.6, 7.8), (0, 2.6, -4), 50), vfx=[props(*DOG), props(box((7.8, 1.8, -1), (6, 2, 4), "#c83a3a"), box((7.8, 3.3, -1), (3.6, 1.4, 3.6), "#2a3440"), cyl((5.6, 0.9, 1), (0.9, 0.4), "#141414", rotX=90))], set="suburbStreet", lookName="PAST_GRAY", sound="hit", punch=[W("the dog", 0, c)])
c = W('"You do this all')
S("48_allthetime", c, [A("mika", 0, 0, 0, "crying", talk=True, faces=[(W("And you never"), "angryTalk")])], close(0, 0, 0.7), **SUNSET)
c = W('"You said it was')
S("49_worst", c, [A("pipLong", 0, 0, 0, "smug", talk=True, clips=[("shrugOut", 0)])], close(0, 0, -0.8), punch=[W("worst power in history", 1)], sfx=[{"type": "pop_b", "word": W("worst power in history", 1)}], **SUNSET)
c = W("She started crying")
S("50_crying", c, [A("mika", -1.5, 0, 20, "crying", clips=[("presentPlate", W("she gave me her"))]), A("pipLong", 1.5, 0, -20, "dotSmile")], cam((0, 5, 13.4), (0, 3.8, 0), (0, 4.8, 12), (0, 3.8, 0), 44), vfx=[props(*LUNCH(1, 1.3))], **SUNSET)
c = W("Then she gave me everybody's")
S("51_everybody", c, [A("pipLong", 0, 0, 0, "starStruck")], cam((1.0, 5.6, 11.4), (0, 3.9, 0), (0.7, 5.2, 10.2), (0, 3.9, 0), 46), vfx=[props(*[dict(q, pos=[q["pos"][0], q["pos"][1] - 2.6 + 0.85 * k, 2.8 - 0.3 * k]) for k in range(3) for q in LUNCH(5 - k, 0)])], sound="hit", sfx=[{"type": "pop_b", "at": 6}], punch=[W("everybody's lunch")], **SUNSET)
c = W("On Sunday, my mom")
S("52_sunday", c, [A("pipLong", 0, 0, 0, "neutralTalk"), A("mom", 1.9, -1.2, -25, "worried", clips=[("reachForward", -8)])], cam((0.8, 5.4, 12), (0.7, 4.6, 0), (0.8, 5.2, 11), (0.7, 4.6, 0), 46), vfx=[props(*SCISSORS, *[box((-1.6 + i * 0.5, 0.1, 1.6 + (i % 3) * 0.4), (0.3, 0.1, 1.0), ["#c8241c", "#ff8c1a"][i % 2], rotY=i * 50) for i in range(8)])], sfx=[{"type": "click", "at": 4}, {"type": "click", "at": 16}], **HOME)
c = W("She didn't ask")
S("53_ask", c, [A("mom", 0, 0, 0, "puppyEyes")], close(0, 0, 0.7), **HOME)
c = W("She just held me")
S("54_held", c, [A("mom", 0.75, -0.5, -35, "eyesClosedTalk", clips=[("hug", -8)], blink=False), A("pip", -0.75, 0.4, 20, "crying")], cam((0.4, 5, 11), (0, 3.9, 0), (0.2, 4.7, 9), (0, 3.9, 0), 42), punch=[W("long time")], **HOME)
c = W("Now, it was only")
S("55_only", c, [A("pip", 0, -6, 0, "deadpan", faces=[(W("But I stopped it"), "smug")], clips=[("handUpQuickL", W("a few times"))])], close(0, -6, 0.8, push=0.12), vfx=[snap(max(20, fr(W("a few times"), c) + 6))], sfx=[{"type": "click", "word": W("a few times")}], punch=[W("a few times")], **YARD)



def long_hair(x, z, yaw):
    """eleven days of hair: two locks down the front and a curtain down the back, to the waist"""
    q = math.radians(yaw)
    at = lambda dx, y, dz: (x + dx * math.cos(q) + dz * math.sin(q), y, z - dx * math.sin(q) + dz * math.cos(q))
    return props(*[box(at(sx * 0.86, 2.75, 0.64), (0.42, 2.5, 0.24), c, rotY=yaw) for sx, c in ((-1, "#c8241c"), (1, "#ff8c1a"))], *[box(at(sx * 0.52, 2.95, 0.6), (0.3, 1.9, 0.2), c, rotY=yaw) for sx, c in ((-1, "#ff8c1a"), (1, "#c8241c"))],
                 box(at(0, 2.8, -0.75), (2.1, 3.4, 0.36), "#c8241c", rotY=yaw))


for s in shots:
    if s["set"] == "forest":   # a green meadow over the bare camp circle of the set
        s.setdefault("vfx", []).append(props(box((0, 0.035, -8), (60, 0.01, 40), "#6aa84a")))
    for a in s["actors"]:
        if a["character"] == "pipLong":
            s.setdefault("vfx", []).append(long_hair(*a["pos"], a.get("yaw", 0)))

# 22/12: the story opens on the problem already happening (LOTE.md, "Los 4 cambios"); these shots go first
S("a0_fall", 0, [], cam((2, 23, 14), (-1, 15, ZB), (1, 21, 11), (-1, 12, ZB), 52, SHAKE_HIT(2)), vfx=[gorge(), *broken(), props(*bus(), move=[{"f": 0, "pos": [-3, DECK - 2.0, ZB], "rot": [0, 0, -20]}, {"f": 80, "pos": [-1.6, DECK - 4.4, ZB], "rot": [0, 0, -34]}])], sfx=[{"type": "thunder", "at": 0, "gain": -4}], punch=[W("a broken bridge")], **CANYON_RED)
S("a1_tiny", W("And all you get"), [A("pip", 0, 0, 0, "scream")], close(0, 0, 0.8, push=0.14), sound="hit", sfx=[{"type": "clock_tick", "word": W("one tiny second")}], punch=[W("one tiny second")], **DUSKR)
shots[:0] = shots[-2:]
del shots[-2:]

finish("one-second", names=["Mika", "Tuesday", "Sunday"], keys=["one second", "whole world freezes", "worst power in history", "You can duck", "four lunches", "the bridge broke", "how many times I can do it", "sitting on the grass", "Even his coffee", "down to my waist", "nine hundred thousand", "Eleven days", "One at a time", "everybody's lunch", "a few times"])
