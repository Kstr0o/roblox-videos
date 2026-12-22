"""Builds story.json for "paper-planes" (22/12 batch): planes land on whoever is liked; mine were all stuck on the roof."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
PAPER, INK = "#fbfaf4", "#2a3a6a"
CLASS = dict(set="classroom", lookName="INTERIOR_BRIGHT", setParams={"rows": 0, "board": "#b98a5c", "wall": "#cfe0ea", "wallDark": "#a8c0d0"})
GOLD = dict(CLASS, lookName="GOLDEN_HOUR", look_={"lights": {"hemi": {"sky": "#ffe2bc", "ground": "#a07a5a", "intensity": 1.7}, "key": {"color": "#ffcf90", "intensity": 2.3, "from": [-0.7, 0.55, 0.7], "shadow": True}}})
YARD = dict(set="schoolFront", lookName="DAY_BLUE", setParams={"bus": False}, shadow={"focus": [0, 0, -10], "extent": 50})
HALL = dict(set="schoolHallway", lookName="INTERIOR_BRIGHT")
WET = look(sky=("#8fa0b8", "#c4ccd8"), hemi=2.0, keyI=1.5, bloom=0.35, tint=(0.97, 1.0, 1.05), hemiSky="#d4deec", keyColor="#f0f4ff", fog="#a8b4c4", density=0.006, haze="#b8c2d0", ground="#7a7e8a")
ROOF = dict(set="rooftop", lookName="RAIN_OVERCAST", look_=WET, setParams={"fairyLights": False, "litShare": 0.1})
RAIN = {"type": "rain", "count": 420, "opacity": 0.35, "box": [40, 24, 16], "centre": [0, 12, -9]}


def plane(x=0, y=0, z=0, c=PAPER, s=1.0):
    """a folded paper plane, nose toward +Z"""
    return [box((x - 0.42 * s, y + 0.1 * s, z), (0.85 * s, 0.05, 1.5 * s), c, rotZ=-14, rotY=16), box((x + 0.42 * s, y + 0.1 * s, z), (0.85 * s, 0.05, 1.5 * s), c, rotZ=14, rotY=-16),
            box((x, y - 0.08 * s, z + 0.05), (0.08, 0.42 * s, 1.7 * s), "#d8dce4")]


def fly(a, b, f0=0, f1=30, c=PAPER, s=1.3, rot=(8, 90, 0), end=(0, 60, 0), via=None):
    """a plane gliding from a to b between two local frames"""
    m = [{"f": f0, "pos": list(a), "rot": list(rot)}] + ([{"f": (f0 + f1) // 2, "pos": list(via), "rot": [-10, rot[1], 25]}] if via else []) + [{"f": f1, "pos": list(b), "rot": list(end)}]
    return props(*plane(c=c, s=s), move=m)


def desk(x, z, *on):
    """a school desk in front of somebody sitting at (x, z), and the stool under them"""
    legs = [box((x + dx, 1.35, z + 2.1 + dz), (0.2, 2.7, 0.2), "#4a4a50") for dx in (-1.5, 1.5) for dz in (-0.9, 0.9)]
    return props(box((x, 2.75, z + 2.1), (3.5, 0.2, 2.2), "#d8a468"), *legs, box((x, 0.7, z - 0.2), (1.8, 1.4, 1.6), "#3a6ab8"), *on)


def bucket(x, y, z, s=1.0):
    return [cyl((x, y, z), (0.62 * s, 1.0 * s), "#8fa4b4"), cyl((x, y + 0.51 * s, z), (0.54 * s, 0.03), "#4a9ac8"), cyl((x, y + 0.44 * s, z), (0.67 * s, 0.1), "#c8d4dc")]


def heap(n, w=9, h=3.2, z0=-4, seed=4):
    """hundreds of soaked planes in one pile"""
    r = random.Random(seed)
    out = []
    for i in range(n):
        a, q = r.uniform(0, 6.283), r.random() ** 0.6
        x, z = math.cos(a) * w * q, math.sin(a) * w * 0.6 * q
        y = 0.12 + h * (1 - q) * r.random()
        out.append(box((round(x, 2), round(y, 2), round(z0 + z, 2)), (r.uniform(0.7, 1.3), 0.06, r.uniform(1.2, 1.9)), r.choice(["#ffffff", "#f1f4f8", "#e6ecf2", "#fbf7ea"]),
                       rotX=r.randint(-22, 22), rotY=r.randint(0, 180), rotZ=r.randint(-20, 20)))
    return props(*out)


WINDOW = lambda painted=True: props(box((3.4, 7.2, -11.7), (5.4, 5.0, 0.2), "#f4f2ee"), box((3.4, 7.2, -11.58), (4.7, 4.3, 0.1), "#dfe3e6" if painted else "#8fd0f8", glow=0 if painted else 0.5),
                                    box((3.4, 7.2, -11.5), (0.2, 4.4, 0.12), "#f4f2ee"), box((3.4, 7.2, -11.5), (4.8, 0.2, 0.12), "#f4f2ee"))
SIT = [("sit", -10)]
kid = lambda ch, x, z, face, **kw: A(ch, x, z, kw.pop("yaw", 0), face, clips=SIT + kw.pop("clips", []), **kw)
six = [desk(-9, -3), desk(9, -3)]
drip = lambda x, z, f=6: props(cyl((0, 0, 0), (0.13, 0.4, 0.05), "#6ac0f0", glow=0.4), move=[{"f": f, "pos": [x, 11, z]}, {"f": f + 9, "pos": [x, 5.6, z]}, {"f": f + 10, "pos": [x, -3, z]}])

# ================================================================== shots
S("00_school", "At my school", [A("pip", 0, -8, 0, "worried", faces=[(W("a paper plane"), "starStruck")], look=[0, -0.05])], drone(0, -8, high=34, back=46), sfx=[{"type": "whoosh_air", "at": 0}],
  vfx=[fly((-30 + 6 * i, 26 - 2 * (i % 3), 6 - 7 * i), (4 * i - 14, 13 + i % 4, -30), 0, 55 + 5 * i, rot=(10, 160, 0), end=(5, 170, 10), s=2.4) for i in range(8)], **YARD)
c = W("paper plane")
S("01_lands", c, [kid("bree", 0, 0, "starStruck", yaw=0)], cam((3.6, 6.2, 9.5), (0, 3.4, 1), (2.8, 5.6, 8), (0, 3.2, 1.4), 42),
  vfx=[desk(0, 0), fly((-11, 9, 2), (0.3, 3.1, 2.2), 0, 20)] + six, sfx=[{"type": "pop_soft", "at": 20}], punch=[W("desk")], **CLASS)
c = W("Nobody throws it")
S("02_nobody", c, [], cam((3, 6, 6), (-13, 7.4, -2), (0, 6, 5), (-14, 7, -2), 52), vfx=[fly((-15.5, 7.6, -4), (4, 6.2, 2), 0, fr(W("and it finds you"), c), s=1.7, via=(-8, 8.6, -2))], sfx=[{"type": "whoosh_short", "at": 0}], **CLASS)
c = W("and it finds you")
S("03_finds", c, [kid("cole", 0, -1, "awkward", faces=[(c + 2, "blushing")])], close(0, -1, 0.8, y=3.9), vfx=[desk(0, -1), fly((-7, 6, 5), (0, 3.1, 1.2), 0, 16)] + six, sfx=[{"type": "pop_b", "at": 16}], **CLASS)
c = W("On Monday, eleven")
S("04_eleven", c, [kid("bree", 0, 0, "bigHappy", faces=[(W("on Bree"), "laugh")])], cam((-3.6, 7.6, 9), (0, 3.2, 1), (-2.6, 6.8, 7.6), (0, 3.2, 1), 46),
  vfx=[desk(0, 0, *[q for i in range(11) for q in plane(-1.5 + (i % 4) * 1.0, 3.1 + 0.28 * (i // 4), 1.3 + (i // 4) * 0.7, ["#fbfaf4", "#ffd0e0", "#d0e8ff"][i % 3], 0.8)])] + six, sound="hit", punch=[W("eleven planes")], **CLASS)
hud("eleven planes", "bree", "11 planes", HUD_MAGIC, 1.5)
c = W("Her desk looked")
S("05_airport", c, [], cam((-2.4, 4.2, 6), (0, 2.8, 1.8), (1.8, 4.0, 5.4), (0, 2.8, 1.8), 40),
  vfx=[desk(0, 0, *[q for i in range(11) for q in plane(-1.5 + (i % 4) * 1.0, 3.1 + 0.28 * (i // 4), 1.3 + (i // 4) * 0.7, ["#fbfaf4", "#ffd0e0", "#d0e8ff"][i % 3], 0.8)]), fly((8, 9, 1), (0.6, 3.6, 2.2), 0, 30, rot=(10, -90, 0), end=(0, -80, 0), s=0.9)] + six, **CLASS)
c = W("The gym teacher")
S("06_coach", c, [A("coach", 0, -8, 0, "deadpan", faces=[(W("got one"), "blushing")])], close(0, -8, -0.8), set="gym", lookName="INTERIOR_BRIGHT", vfx=[fly((-8, 9, -3), (0, 5.75, -8), 0, 16, s=1.2)], sfx=[{"type": "pop_soft", "at": 16}])
c = W("Even the goldfish")
S("07_goldfish", c, [], cam((1.6, 5.2, 7), (0, 3.6, 1.8), (1.0, 4.8, 5.8), (0, 3.5, 1.8), 34),
  vfx=[desk(0, 0, cyl((0, 3.65, 2), (0.95, 1.5), "#a8dcf0"), cyl((0, 4.43, 2), (1.0, 0.1), "#e8f8ff"), box((-0.1, 3.75, 2.95), (0.6, 0.36, 0.12), "#ff8a2a"), box((0.32, 3.75, 2.95), (0.22, 0.44, 0.1), "#ff6a1a", rotZ=45), box((-0.26, 3.81, 3.03), (0.08, 0.08, 0.05), "#141414")),
       fly((-6, 7, 3), (0, 4.7, 2), 0, 15, s=0.9)], sfx=[{"type": "bell_pop", "at": 15}], punch=[W("got one", 1)], **CLASS)
c = W("I've been here")
S("08_me", c, [kid("pip", 0, 0, "deadpan", faces=[(W("twelve days"), "worried")])], cam((0.6, 5.0, 12), (0, 3.7, 0), (0.4, 4.7, 9.6), (0, 3.8, 0), 40), vfx=[desk(0, 0), WINDOW()] + six, **CLASS)
hud("two hundred and twelve", "days here", "212", HUD_INFO, 1.4, value2="planes: 0", color2=HUD_DANGER)
c = W("I've gotten zero")
S("09_zero", c, [kid("pip", 0, 0, "blank", faces=[(W("zero"), "puppyEyes")])], close(0, 0, -0.9, push=0.12), vfx=[desk(0, 0)], sound="hit", punch=[W("zero")], **CLASS)
c = W("My best friend Juno")
S("10_juno", c, [A("juno", 0, 1, 0, "smug", clips=[("presentPlate", -8)], faces=[(W("overrated"), "dotSmile")])], close(0, 1, 0.9, y=3.7, dist=9.4), vfx=[props(*bucket(0, 3.0, 2.5))] + six, **CLASS)
c = W("Juno carries a bucket")
S("11_bucket", c, [A("juno", -6, 1, None, "neutralTalk", clips=[("presentPlate", -8), ("walk", -4)], path=[{"u": 0, "pos": [-7, 0]}, {"u": 1, "pos": [1, 1.5]}])], cam((-1, 5, 14), (-3, 3.4, 0), (1.5, 4.8, 13), (1, 3.4, 1), 44),
  vfx=[dict(props(*bucket(-5.5, 3.0, 0.1)), follow=0, lag=0)] + six, **CLASS)
c = W("because the roof leaks")
S("12_leak", c, [kid("pip", 0, 0, "neutralTalk", look=[0, -0.05])], cam((2.4, 3.6, 10.5), (0, 6.2, 0), (2.0, 3.8, 9.5), (0, 5.6, 0), 52), vfx=[desk(0, 0), props(cyl((0, 11.9, 0.2), (1.9, 0.1), "#a89a78"), cyl((0.4, 11.85, 0.4), (1.1, 0.1), "#8a7a5a")), drip(0, 0.3, 12), WINDOW()] + six, **CLASS)
c = W("Every morning at ten")
S("13_drop", c, [kid("pip", 0, 0, "neutralTalk", faces=[(W("hits me"), "dizzy")])], close(0, 0, 0.6, y=4.6, dist=9.6), vfx=[desk(0, 0), drip(0, 0.4, max(4, fr(W("hits me"), c) - 6))], sfx=[{"type": "pop_b", "word": W("hits me")}], punch=[W("head")], **CLASS)
c = W("and Juno moves the bucket")
S("14_two_inches", c, [kid("pip", 0, 0, "deadpan"), A("juno", 3.2, 1.4, -50, "dotSmile", clips=[("reachForward", -4)])], cam((1.4, 5.0, 13.4), (1.4, 3.6, 1), (1.5, 4.8, 12.2), (1.5, 3.6, 1), 44),
  vfx=[desk(0, 0), props(*bucket(0, 0, 0), move=[{"f": 0, "pos": [1.5, 3.4, 2.2]}, {"f": 14, "pos": [1.5, 3.4, 2.2]}, {"f": 28, "pos": [0.7, 3.4, 2.2]}])] + six, sfx=[{"type": "click", "word": W("two inches")}], **CLASS)
POSTER = props(box((0, 6.0, -8), (9, 7, 0.3), "#ff6aa8", text="SPRING\nDANCE", textColor="#ffffff", glow=0.35), box((0, 10.4, -7.9), (9, 1.5, 0.3), "#1c1c2a", text="NO PLANE, NO TICKET", textColor="#ffd83b", glow=0.5))
c = W("Then the posters")
S("15_posters", c, [], cam((3, 6, 10), (0, 6.6, -8), (1, 5.6, 7.6), (0, 6.8, -8), 52), vfx=[POSTER], sound="whoosh", punch=[W("no plane, no")], **HALL)
c = W("I had until Friday")
S("16_friday", c, [A("pip", 0, 0, 0, "nervous", faces=[(W("Friday"), "hollowShock")])], close(0, 0, -0.8), vfx=[POSTER], sfx=[{"type": "riser", "at": 0, "gain": -6}], **HALL)
hud("until Friday", "spring dance", "3 days left", HUD_DANGER, 1.2)
c = W("So I cheated")
S("17_fold", c, [kid("pip", 0, 0, "evilGrin", faces=[(W("folded my own"), "smug")], clips=[("reachForward", -4)])], close(0, 0, 1.0, y=3.7), vfx=[desk(0, 0, *plane(0, 3.15, 2.0))], **CLASS)
c = W("and I threw it")
S("18_throw", c, [A("pip", -2.4, 1, 60, "grittedAngry", clips=[("castForward", 0)])], cam((0.4, 5, 15), (0.2, 4, 1), (0.6, 4.8, 14), (0.4, 4, 1), 54), vfx=[desk(3.2, 0), fly((-1.2, 4.6, 1.8), (2.8, 4.6, 1.6), 5, 26, end=(0, 95, 0))], sfx=[{"type": "whoosh_short", "at": 5}], **CLASS)
c = W("It turned around")
S("19_face", c, [A("pip", 0, 1, 20, "hollowShock", faces=[(W("in the face"), "dizzy")])], close(0, 1, 0.7), vfx=[fly((9, 7, 4), (0.5, 4.5, 2.0), 0, max(12, fr(W("hit me in"), c)), rot=(0, -80, 40), end=(0, -150, 0))], sound="whoosh", sfx=[{"type": "pop_b", "word": W("hit me in")}], punch=[W("in the face")], **CLASS)
c = W("Bree laughed")
S("20_bree", c, [A("bree", 0, 0, 0, "laugh", clips=[("jumpJoy", 0)])], med(0, 0, 1.2, dist=12), vfx=[props(*plane(c=q, s=0.9), move=[{"f": 6 + 6 * i, "pos": [i * 1.6 - 1.6, 5, 1.6], "rot": [0, 40 * i, 0]}, {"f": 26 + 6 * i, "pos": [i * 1.9 - 1.9, 0.3, 2.4], "rot": [50, 90 * i, 40]}]) for i, q in enumerate(["#ffd0e0", "#d0e8ff", PAPER])] + six, **CLASS)
c = W('"Zero," said Cole')
S("21_cole", c, [A("cole", 0, 0, 0, "smug", talk=True, faces=[(W("doesn't like him"), "laugh")])], close(0, 0, -1.0), vfx=six, punch=[W("doesn't like him")], **CLASS)
c = W("Then, on Thursday")
S("22_rain", c, [], cam((0, 9, 14), (0, 11, -30), (0, 8, 8), (0, 12, -30), 52), vfx=[dict(RAIN, centre=[0, 12, -8])], sfx=[{"type": "thunder", "at": 0}], set="schoolFront", lookName="RAIN_OVERCAST", setParams={"bus": False})
c = W("The roof was leaking")
S("23_six", c, [A("juno", -2.2, 0, 15, "worried", clips=[("presentPlate", -8)]), A("coach", 2.6, -2, -15, "hollowShock", look=[0, -0.05])], cam((0, 5.4, 14), (0, 4.4, 0), (0, 5.2, 12.6), (0, 4.6, 0), 50),
  vfx=[props(*bucket(-1.8, 3.0, 1.5))] + [drip(x, z, f) for x, z, f in ((-7, 1, 2), (-1.8, 1.6, 9), (1, 2, 16), (6, 0, 5), (8, 2, 20), (0, -4, 26))], sfx=[{"type": "pop_soft", "word": W("six places")}], **CLASS)
hud("six places", "leaks", "6", HUD_DANGER, 1.2)
c = W("and everybody looked at me")
S("24_look", c, [A("bree", -2.7, -1.4, 50, "deadpan"), A("cole", 2.7, -1.4, -50, "deadpan"), A("pip", 0, 1, 0, "awkward", faces=[(W("already wet"), "deadpan")])], cam((0, 5, 13), (0, 3.9, 0), (0, 4.8, 11.6), (0, 3.9, 0.5), 50), vfx=[drip(0, 1.3, 8), drip(0, 1.3, 30)], **CLASS)
LADDER = props(*[box((x, 6, -10.4), (0.3, 12, 0.3), "#c8ccd0") for x in (-1.2, 1.2)], *[box((0, 1 + i * 1.2, -10.4), (2.4, 0.2, 0.25), "#c8ccd0") for i in range(9)], box((0, 11.8, -9.6), (4, 0.2, 4), "#3a4250"))
c = W("So I climbed")
S("25_ladder", c, [A("pip", 0, -8.6, 180, "neutralTalk", clips=[("armsUp", -8)])], cam((3.4, 2.2, 0), (0, 6.4, -10), (2.4, 2.6, -1.5), (0, 8.4, -10), 56), vfx=[LADDER], sfx=[{"type": "whoosh_air", "at": 0}], **CLASS)
c = W("I pushed the hatch")
S("26_hatch", c, [A("pip", 0, 2, 180, "hollowShock")], cam((0.9, 6.6, 9), (0, 4.6, 0), (0.7, 6.8, 8), (0, 4.0, -3), 50), vfx=[RAIN], sfx=[{"type": "riser", "at": 0, "gain": -5}], **ROOF)
c = W("And the whole roof")
S("27_white", c, [A("pip", 0, 3, 180, "hollowShock")], cam((3, 10, 15), (0, 2, -5), (1, 8.6, 13), (0, 2, -5), 54), vfx=[RAIN, heap(170, 11, 4)], sound="hit", punch=[W("was white")], **ROOF)
c = W("I thought it was snow")
S("28_snow", c, [A("pip", 0, 2, 0, "hollowShock", faces=[(W("It was paper"), "starStruck")])], close(0, 2, 0.9), vfx=[RAIN, heap(120, 11, 4, -7)], punch=[W("It was paper")], **ROOF)
c = W("Hundreds of planes")
S("29_pile", c, [], cam((4, 4, 5), (0, 1.8, -4), (-3, 3.4, 4), (0, 1.8, -4), 44), vfx=[RAIN, heap(200, 8, 4)], **ROOF)
WING = lambda t: props(box((0, 3.2, 1.6), (4.6, 1.7, 0.1), PAPER, text=t, textColor=INK, glow=0.3, rotZ=-5, rotX=-14), box((0.2, 2.2, 1.2), (3.6, 0.1, 1.6), "#e4e8ee", rotZ=8))
c = W("I picked one up")
S("30_pick", c, [A("pip", 0, 1, 10, "worried", clips=[("presentPlate", 0)], faces=[(W("My name was"), "hollowShock")])], med(0, 1, 0.8, dist=11), vfx=[RAIN, heap(120, 9, 3.4, -5), props(*plane(0, 3.5, 2.7))], **ROOF)
c = W("My name was on")
S("31_wing", c, [], cam((0.8, 4.4, 6.6), (0, 3.2, 1.6), (0.4, 4.0, 5.4), (0, 3.2, 1.6), 40), vfx=[RAIN, WING("PIP"), heap(90, 9, 2.4, -5)], sound="hit", punch=[W("wing")], **ROOF)
c = W("I picked up another")
S("32_more", c, [A("pip", 0, 1, -10, "hollowShock", clips=[("presentPlate", -8)])], close(0, 1, -0.9), vfx=[RAIN, heap(120, 9, 3.4, -5), props(*plane(-0.3, 3.0, 3.0))], **ROOF)
for i, q in enumerate(("PIP", "PIP", "PIP")):
    c = W("My name", i + 1)
    S(f"33_name{i}", c, [], cam((-0.8 + i * 0.8, 4.2, 5.8 - i * 0.6), (0, 3.2, 1.6), None, None, 38), vfx=[RAIN, WING(q), heap(60 + i * 40, 9, 2.4, -5, seed=i)], sfx=[{"type": ["pop_soft", "pop_b", "bell_pop"][i], "at": 0}], **ROOF)
c = W("I sat in the rain")
S("34_count", c, [A("pip", 0, 0, 15, "crying", clips=[("sitFloor", -10)], faces=[(W("Two hundred and twelve", 0), "hollowShock")])], cam((4, 5.4, 11), (0, 2.6, -1), (3, 4.6, 9.4), (0, 2.6, -1), 46), vfx=[RAIN, heap(170, 9, 3.6, -6)], **ROOF)
hud("I counted them", "paper planes", "212", HUD_OK, 1.8)
c = W("One for every single")
S("35_every", c, [A("pip", 0, 0, 0, "puppyEyes", clips=[("sitFloor", -10)], faces=[(W("single day"), "crying")])], close(0, 0, 0.8, y=2.8, dist=8.4), vfx=[RAIN, heap(120, 9, 3.6, -6)], punch=[W("single day")], **ROOF)
c = W("But my window")
S("36_window", c, [], cam((1.4, 6.4, 2), (3.4, 7.2, -11.7), (2.4, 6.8, -1), (3.4, 7.2, -11.7), 44), vfx=[WINDOW(), props(box((3.4, 5.6, -11.3), (3.4, 0.8, 0.1), "#fff2a0", text="WET PAINT  1998", textColor="#a02a2a"))], sfx=[{"type": "click", "at": 4}], punch=[W("painted shut")], **CLASS)
c = W("so they crashed")
S("37_crash", c, [], cam((3, 8, 14), (0, 3, -4), (2, 7, 12), (0, 2, -4), 50), vfx=[RAIN, heap(120, 8, 3)] + [fly((-14 + 9 * i, 15, 2), (-3 + 3 * i, 2.6, -3), 4 * i, 14 + 5 * i, end=(70, 90, 0), s=1.5) for i in range(4)], sfx=[{"type": "pop_b", "at": 14}], **ROOF)
c = W("and they blocked the drain")
S("38_drain", c, [], cam((2, 5, 6), (0, 0.4, 0), (1.2, 4, 4.4), (0, 0.4, 0), 44), vfx=[RAIN, props(cyl((0, 0.12, 0), (2.4, 0.1), "#4a90b8"), cyl((0, 0.2, 0), (1.3, 0.12), "#2a2e34"), *plane(0.2, 0.5, 0.1), *plane(-1.0, 0.45, 0.6), *plane(0.9, 0.42, -0.9))], punch=[W("the leak", 0)], sound="hit", **ROOF)
c = W("It was never rain")
S("39_never", c, [kid("pip", 0, 0, "deadpan", faces=[(W("somebody liking me"), "starStruck")])], close(0, 0, 0.7, y=4.5, dist=9.4), vfx=[desk(0, 0), drip(0, 0.4, 6), drip(0, 0.4, 40)], sfx=[{"type": "pop_soft", "at": 14}], punch=[W("liking me")], **GOLD)
c = W("I opened the last")
S("40_last", c, [A("pip", 0, 1, 10, "worried", clips=[("presentPlate", -8)])], med(0, 1, -0.8, dist=11.4), vfx=[RAIN, heap(120, 9, 3.4, -5), props(box((0, 3.4, 2.6), (1.9, 0.06, 1.6), PAPER, rotX=30))], **ROOF)
c = W("But in the corner")
S("41_drawing", c, [], cam((0.6, 3.8, 5.8), (0, 3.2, 1.6), (1.1, 3.0, 6.6), (0.8, 2.9, 1.6), 36),
  vfx=[RAIN, heap(60, 9, 2, -5), props(box((0, 3.2, 1.5), (4.2, 3.0, 0.08), PAPER, glow=0.25), box((-0.5, 4.0, 1.58), (2.4, 0.14, 0.03), "#7a8ac0"), box((-0.7, 3.6, 1.58), (1.9, 0.14, 0.03), "#9aa8d0"), box((-0.4, 3.2, 1.58), (2.5, 0.14, 0.03), "#b4c0e0"),
       box((1.2, 2.5, 1.58), (0.62, 0.62, 0.04), "#2a3a6a"), box((1.2, 2.52, 1.61), (0.46, 0.46, 0.04), "#8fc8f0"), box((1.2, 2.86, 1.6), (0.8, 0.1, 0.05), "#2a3a6a"), box((1.2, 3.1, 1.6), (0.6, 0.07, 0.04), "#2a3a6a"))],
  sound="hit", sfx=[{"type": "bell_pop", "word": W("bucket", 0, c)}], punch=[W("bucket", 0, c)], **ROOF)
c = W("I went down that ladder")
S("42_down", c, [A("pip", 0, -5, 0, "scream", clips=[("armsUp", -8)])], cam((2, 5.5, 8), (0, 5, -8), (1.4, 5, 5.4), (0, 3.8, -5), 52, SHAKE_HIT(4)), vfx=[LADDER], sound="whoosh", sfx=[{"type": "transition", "at": 0}], **GOLD)
c = W("Juno was under")
S("43_juno", c, [A("juno", 0, 1, 0, "nervous", clips=[("presentPlate", -8)], look=[0, 0.05])], med(0, 1, 0.9, dist=11.6), vfx=[props(*bucket(0, 3.0, 2.5)), drip(0, 2.6, 5), drip(0, 2.6, 30)], **GOLD)
c = W('"So you found it')
S("44_found", c, [A("juno", 0, 1, 0, "awkward", talk=True, clips=[("presentPlate", -8)])], close(0, 1, -0.9), vfx=[props(*bucket(0, 3.0, 2.5))], **GOLD)
c = W('"Why didn\'t you tell')
S("45_why", c, [A("pip", 0, 1, 0, "puppyEyes", talk=True, clips=[("shrugOut", 0)])], close(0, 1, 0.9), vfx=six, **GOLD)
c = W('"I did. Every day')
S("46_did", c, [A("juno", 0, 1, 0, "angryTalk", talk=True, clips=[("presentPlate", -8)], faces=[(W("You kept asking"), "deadpan"), (W("umbrella"), "blushing")])], close(0, 1, -0.7, push=0.12), vfx=[props(*bucket(0, 3.0, 2.5))], punch=[W("umbrella")], sfx=[{"type": "pop_b", "word": W("umbrella")}], **GOLD)
c = W("Her whole face")
S("47_red", c, [A("juno", 1.55, 0, -20, "blushing"), A("pip", -1.55, 0, 20, "awkward", faces=[(W("Mine was worse"), "blushing")])], cam((0, 5, 12.5), (0, 3.9, 0), (0, 4.7, 10), (0, 3.9, 0), 42), vfx=six, punch=[W("worse")], **GOLD)
c = W("On Friday, we missed")
S("48_dance", c, [], cam((2, 6, 10), (0, 6.6, -8), (0, 5.8, 8), (0, 6.8, -8), 52), vfx=[POSTER], **dict(HALL, lookName="DUSK_MAGENTA", look_=look(sky=("#3a2a5e", "#e08aa0"), hemi=1.9, keyI=1.7, tint=(1.05, 0.96, 1.04), hemiSky="#e8b8d8", keyColor="#ffc8b0")))
c = W("We were busy")
S("49_scrape", c, [A("pip", 1.2, -8.6, 150, "grittedAngry", clips=[("reachForward", -8)]), A("juno", 5.8, -8.6, 215, "bigHappy", clips=[("reachForward", -8)])], cam((3.4, 5.6, 3), (3.4, 5.6, -11), (3.4, 5.4, 1), (3.4, 5.8, -11), 50),
  vfx=[WINDOW(False), props(*[box((1.8 + i * 0.7, 1 + (i % 3) * 0.2, -10.6), (0.5, 0.06, 0.4), "#e8eaec", rotY=i * 40) for i in range(6)])], sfx=[{"type": "whoosh_short", "at": 3}], **GOLD)
c = W("Now it's Monday")
S("50_ten", c, [kid("pip", 0, 0, "nervous", look=[-0.04, -0.05])], cam((1, 5.2, 13), (0, 4.4, -2), (0.8, 5, 11.6), (0, 4.4, -2), 46), vfx=[desk(0, 0), WINDOW(False)] + six, sfx=[{"type": "click", "word": W("ten o'clock")}], **GOLD)
c = W("One plane comes in")
S("51_in", c, [], cam((0, 6.2, 3), (3, 7, -11), (-1, 6, 3), (0, 6.6, -9), 48), vfx=[WINDOW(False), fly((3.4, 7.4, -11.2), (-3, 6.4, 0), 0, fr(W("very slowly"), c) + 6, via=(2, 8.2, -6), rot=(0, -30, 0), end=(0, -60, -15), s=1.3)], sfx=[{"type": "whoosh_air", "at": 0}], **GOLD)
c = W("very slowly")
S("52_slow", c, [kid("pip", 0, 0, "starStruck", faces=[(W("on my desk", 0, c), "crying")])], cam((-2.4, 5.4, 10), (0, 3.9, 0.6), (-1.6, 5, 8.6), (0, 3.7, 1), 42), vfx=[desk(0, 0), fly((-6, 7, 3), (0.2, 3.1, 2.1), 0, max(24, fr(W("my desk", 0, c), c)))] + six, sfx=[{"type": "bell_pop", "word": W("my desk", 0, c)}], **GOLD)
c = W("It's still a little")
S("53_wet", c, [kid("pip", 0, 0, "dotSmile"), A("juno", 2.9, 0.6, -35, "blushing", clips=[("shyBehind", -8)])], cam((1.3, 5, 13), (1.3, 3.7, 0.8), (1.3, 4.7, 11.6), (1.3, 3.6, 1), 44), vfx=[desk(0, 0, *plane(0.2, 3.1, 2.1), cyl((0.2, 2.88, 2.2), (0.8, 0.03), "#8a6a44"))], punch=[W("wet", 0, c)], **GOLD)

# 22/12: the story opens on the problem already happening (LOTE.md, "Los 4 cambios"); these shots go first
S("a0_throw", 0, [A("pip", -2.4, 1, 60, "grittedAngry", clips=[("castForward", -6)])], cam((0.4, 5, 13), (0.2, 4, 1), (0.6, 4.8, 12), (0.4, 4, 1), 50), vfx=[desk(3.2, 0), fly((-1.0, 4.6, 1.8), (2.8, 4.6, 1.6), 0, 34, end=(0, 95, 0))], sfx=[{"type": "whoosh_short", "at": 0}], **CLASS)
c = W("And it turns back")
S("a1_nose", c, [A("pip", 0, 1, 20, "hollowShock", faces=[(W("in the nose"), "dizzy")])], close(0, 1, 0.7), vfx=[fly((9, 7, 4), (0.5, 4.5, 2.0), 0, max(12, fr(W("smacks you"), c)), rot=(0, -80, 40), end=(0, -150, 0))], sound="whoosh", sfx=[{"type": "pop_b", "word": W("smacks you")}], punch=[W("in the nose")], **CLASS)
shots[:0] = shots[-2:]
del shots[-2:]

finish("paper-planes", names=["Juno", "Bree", "Cole", "Monday", "Friday", "Thursday"],
       keys=["paper plane lands on", "eleven planes", "goldfish", "zero", "no plane, no ticket", "in the face", "six places", "It was paper", "My name was on the wing", "Two hundred and twelve", "painted shut", "somebody liking me", "a tiny drawing of a bucket", "umbrella", "still a little bit wet"])
