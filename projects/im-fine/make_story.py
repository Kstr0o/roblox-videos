"""Builds story.json for "im-fine" (22/12 batch): every "I'm fine" makes you one inch shorter, and the truth makes you grow."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
TOWN = dict(set="suburbStreet", lookName="DAY_BLUE", setParams={"walls": ["#f0c8b0", "#b8d0e8", "#e8e0b0", "#c8e0c0"]}, shadow={"focus": [0, 0, -8], "extent": 50})
CLASS = dict(set="classroom", lookName="INTERIOR_BRIGHT", setParams={"rows": 0, "wall": "#e8d8b8", "wallDark": "#c8b490"})
ROOM = dict(set="bedroom", lookName="INTERIOR_BRIGHT", setParams={"wall": "#b8d8b0", "wallDark": "#94b88c", "blanket": "#4a7ac8", "rug": "#f0c890"})
CAFE = dict(set="cafeteria", lookName="INTERIOR_BRIGHT", setParams={"wall": "#d0e4f0", "wallDark": "#a8c4d8"})
HALL = dict(set="schoolHallway", lookName="INTERIOR_BRIGHT")
PARK = dict(set="park", lookName="DAY_BLUE")
BLUE = look(sky=("#1a2450", "#5a5a90"), hemi=1.35, keyI=1.7, bloom=0.5, tint=(0.97, 0.98, 1.08), hemiSky="#9aa8e0", keyColor="#c8d4ff", fog="#28305a", haze="#5a5a90", ground="#2a3040")
DUSK = dict(set="suburbStreet", lookName="NIGHT_BLUE", look_=BLUE, setParams=dict(TOWN["setParams"], lamps=True), shadow={"focus": [0, 0, -6], "extent": 40})
GOLD = dict(set="suburbStreet", lookName="GOLDEN_HOUR", setParams=TOWN["setParams"], shadow={"focus": [0, 6, -8], "extent": 70})
size = lambda *v: [{"f": 0, "v": v[0]}] if len(v) == 1 else [{"f": f, "v": q} for f, q in v]
shrink = lambda at, a, b, n=7: [{"f": 0, "v": a}, {"f": at, "v": a}, {"f": at + n, "v": b}]
LUNCHBOX = lambda: props(box((0, 0.06, 0), (4.6, 0.12, 2.8), "#2f6ad8"), box((0, 0.5, 1.3), (4.6, 1.0, 0.14), "#2f6ad8"), box((-2.3, 0.5, 0), (0.14, 1.0, 2.8), "#2f6ad8"), box((2.3, 0.5, 0), (0.14, 1.0, 2.8), "#2f6ad8"), box((0, 1.6, -1.6), (4.6, 3.0, 0.2), "#4a86f0", rotX=-12), box((-1.4, 0.45, 0.1), (1.2, 0.7, 1.2), "#f0d8a0"), box((-1.4, 0.5, 0.1), (1.26, 0.2, 1.26), "#e05a4a"), cyl((1.4, 0.5, 0.2), (0.5, 0.8), "#e0322a"))
HUDY = lambda ph, v, col=HUD_DANGER, nth=0, t="height", s=1.2: hud(ph, t, v, col, s, nth=nth)


def door(marks=9, gone=False):
    """the bedroom door with two rows of pencil marks"""
    out = [box((0, 4.6, -7), (6.6, 9.6, 0.4), "#f4efe2"), box((0, 4.4, -6.85), (5.4, 8.8, 0.3), "#d8b888"), cyl((2.2, 4.2, -6.5), (0.24, 0.3), "#d8b04a", rotX=90),
           box((-1.3, 8.0, -6.65), (1.5, 0.7, 0.06), "#fff8dc", text="ME", textColor="#2a3a6a"), box((1.0, 8.0, -6.65), (1.7, 0.7, 0.06), "#fff8dc", text="NIKO", textColor="#2a3a6a")]
    for i in range(marks):
        y = 2.4 + i * 0.55
        out += [box((-1.3, y, -6.66), (1.3, 0.09, 0.05), "#2a3a6a"), box((1.0, y, -6.66), (1.3, 0.09, 0.05), "#2f8a5f")]
    return out


MATCHBOX = [box((0, 0.5, 0), (3.4, 1.0, 2.2), "#d83a2e", text="MATCHES", textColor="#fff2c8", glow=0.2), box((0, 1.02, 0), (3.4, 0.06, 2.2), "#f0dcb0")]
CHALK = lambda x, y, z: [cyl((x, y, z), (0.42, 3.4), "#ffffff", rotZ=90), cyl((x + 2.6, y, z + 0.3), (0.4, 1.4), "#ffd0dc", rotZ=90, rotY=20)]
BOX = lambda x, y, z, s=3.0, t="", yaw=0: [box((x, y + s / 2, z), (s, s, s), "#c89a62", text=t or " ", textColor="#4a2a14", rotY=yaw), box((x, y + s + 0.02, z), (s * 0.24, 0.05, s), "#e8d8a8", rotY=yaw)]
BLADES = lambda n=60, seed=3, area=(-9, -12, 9, 4), h=(5, 9): [box((random.Random(seed * 100 + i).uniform(area[0], area[2]), random.Random(seed * 200 + i).uniform(*h) / 2 - 0.2, random.Random(seed * 300 + i).uniform(area[1], area[3])),
                                                                     (0.5, random.Random(seed * 200 + i).uniform(*h), 0.14), ["#4f9a3a", "#66b04a", "#3f8430"][i % 3], rotZ=random.Random(seed * 400 + i).uniform(-13, 13)) for i in range(n)]
ANT = lambda x, y, z, s=1.0: [box((x, y + 1.1 * s, z), (1.5 * s, 1.1 * s, 1.1 * s), "#c8542e"), box((x + 1.5 * s, y + 1.3 * s, z), (1.2 * s, 1.1 * s, 1.1 * s), "#d8663a"), box((x - 1.7 * s, y + 1.2 * s, z), (2.0 * s, 1.5 * s, 1.4 * s), "#b04426"),
                              *[box((x + dx * s, y + 0.5 * s, z + dz * s), (0.16 * s, 1.1 * s, 0.16 * s), "#6a2414", rotX=20 * (1 if dz > 0 else -1)) for dx in (-0.5, 0.1, 0.7) for dz in (-0.7, 0.7)],
                              *[box((x + 1.7 * s, y + 1.45 * s, z + dz * s), (0.3 * s, 0.34 * s, 0.1 * s), "#ffffff") for dz in (0.57,)], box((x + 1.76 * s, y + 1.45 * s, z + 0.63 * s), (0.14 * s, 0.18 * s, 0.05), "#101010"),
                              *[box((x + 2.1 * s, y + 2.2 * s, z + dz * s), (0.1 * s, 0.9 * s, 0.1 * s), "#6a2414", rotZ=-30) for dz in (-0.3, 0.3)]]
STEP = [box((0, -0.0, -5), (18, 0.1, 9), "#b8b0a4"), box((0, 3.4, -9), (18, 7, 0.6), "#a89f94"), box((0, 7, -10), (18.6, 0.5, 3), "#c8c0b4")]

# ================================================================== shots
S("00_town", "In this town", [A("pip", 0, 0, 0, "neutralTalk")], drone(0, 0, high=30, back=42), sound="whoosh", **TOWN)
c = W("you say \"I'm")
S("01_shorter", c, [A("math", 0, 0, 0, "awkward", clips=[("shrugOut", 0)], scale=shrink(fr(W("you get one"), c), 1.0, 0.72), faces=[(W("you get one"), "hollowShock")])], med(0, 0, 0.6, dist=11.6), sfx=[{"type": "pop_b", "word": W("you get one")}], punch=[W("one inch shorter")], **TOWN)
hud("I'm fine", "she said", "\"I'm fine\"", HUD_INFO, 0.9, value2="-1 inch", color2=HUD_DANGER)
c = W("The mayor is always")
S("02_mayor", c, [A("mayor", 0, 0, 0, "bigHappy", scale=size(0.36), clips=[("wave", 0)])], cam((0.8, 3.0, 8), (0, 1.9, 0), (0.6, 2.6, 6.4), (0, 1.7, 0), 40), vfx=[props(*[box((x, 6, -5), (3, 12, 3), "#3a3f54") for x in (-5, 5)])], **TOWN)
c = W("He gives his speeches")
S("03_matchbox", c, [A("mayor", 0, -1.7, 0, "neutralTalk", scale=size(0.36), clips=[("pointUp", 0)])], cam((1.2, 2.6, 8.4), (0, 1.3, -0.6), (0.8, 2.3, 6.8), (0, 1.3, -0.6), 40), vfx=[props(*MATCHBOX)], crowds=[{"palette": "water", "count": 24, "area": [-12, -30, 12, -20], "facing": 0, "cheer": 0.2, "seed": 3}], sfx=[{"type": "pop_soft", "word": W("matchbox")}], punch=[W("matchbox")], **PARK)
c = W("My math teacher")
S("04_teacher", c, [A("math", 0, -6, 0, "crying", scale=size(0.8), faces=[(W("bad year"), "awkward")])], cam((1.0, 5, 6), (0, 3.6, -6), (0.8, 4.6, 4.4), (0, 3.4, -6), 42), **CLASS)
c = W("and now she stands")
S("05_chalk", c, [A("math", 0.2, -1.2, 0, "dotSmile", scale=size(0.34))], cam((1.0, 2.6, 7), (0.5, 1.1, -0.6), (0.8, 2.2, 5.8), (0.5, 1.1, -0.6), 40), vfx=[props(*CHALK(0.2, 0.42, 0.0), box((-4, 1.4, -2), (3, 2.8, 1.6), "#3a5ac8"))], sfx=[{"type": "pop_b", "at": 3}], punch=[W("the chalk")], **CLASS)
c = W("I'm the tallest kid")
S("06_tallest", c, [A("pip", 0, -6, 0, "smug", scale=size(1.12))], cam((1.6, 3.4, 6), (0, 4.4, -6), (1.2, 3.2, 4.6), (0, 4.5, -6), 46), vfx=[], crowds=[{"palette": "water", "count": 12, "area": [-6, -16, 6, -10], "facing": 0, "cheer": 0, "seed": 5}], **HALL)
c = W("because I complain")
S("07_complain", c, [A("pip", 0, -6, 0, "angryTalk", clips=[("facepalm", W("everything"))])], close(0, -6, 0.8), punch=[W("everything")], **HALL)
for i, (q, f, v) in enumerate((("My shoes", "disgust", [box((1.9, 5.2, 0.6), (1.5, 0.6, 0.7), "#141826"), box((1.6, 5.7, 0.6), (0.8, 0.6, 0.7), "#141826")]), ("The soup", "disgust", [cyl((1.9, 4.6, 0.6), (0.9, 0.6), "#e8e2d6"), cyl((1.9, 4.92, 0.6), (0.78, 0.05), "#7a9a3a")]), ("The weather", "angryFrown", []))):
    c = W(q)
    S(f"08_{i}", c, [A("pip", 0, 0, 0, f)], close(0.5, 0, [0.7, -0.6, 0.6][i], dist=9.4), vfx=([props(*v)] if v else []) + ([{"type": "cloud", "pos": [0, 7.6, 0], "size": 2.6, "dark": 0.5, "rain": 0.5}] if i == 2 else []), sfx=[{"type": ["pop_soft", "pop_b", "thunder"][i], "at": 0, "gain": [0, 0, -8][i]}], **[TOWN, CAFE, TOWN][i])
c = W("My best friend Niko")
S("09_niko", c, [A("pip", -1.45, 0, 10, "smug"), A("niko", 1.45, 0, -10, "bigHappy")], cam((0, 5, 13.6), (0, 3.9, 0), (0, 4.8, 12.2), (0, 3.9, 0), 44), vfx=[props(box((0, 5.75, 0), (5.4, 0.12, 0.12), "#ffd83b", glow=0.8))], punch=[W("as tall as me")], sfx=[{"type": "bell_pop", "word": W("as tall as me")}], **TOWN)
c = W("There are two rows")
S("10_marks", c, [], cam((1.6, 4.4, 5), (0, 4.6, -7), (0.6, 5, 2.4), (0, 5, -7), 46), vfx=[props(*door())], sfx=[{"type": "click", "at": 4}], punch=[W("never been different")], **ROOM)
c = W("Until Monday")
S("11_monday", c, [A("niko", 0, -6, 0, "dotSmile", faces=[(c + 1, "worried")])], close(0, -6, -0.7), sound="hit", **HALL)
c = W('"Are you okay?" I said')
S("12_okay", c, [A("pip", 0, -6, 0, "neutralTalk", talk=True)], close(0, -6, 0.8), **HALL)
c = W('"I\'m fine," said Niko')
S("13_fine", c, [A("niko", 0, -6, 0, "dotSmile", talk=True)], close(0, -6, -0.7, push=0.1), punch=[c], **HALL)
c = W("And right in front")
S("14_down", c, [A("pip", -1.45, -6, 14, "hollowShock"), A("niko", 1.45, -6, -10, "awkward", scale=shrink(max(8, fr(W("he went down"), c)), 1.0, 0.88))], cam((0, 5, 7.6), (0, 3.9, -6), (0, 4.8, 6.2), (0, 3.9, -6), 44), sound="hit", sfx=[{"type": "pop_b", "word": W("he went down")}], punch=[W("one inch", 1)], **HALL)
HUDY("he went down one inch", "-1 inch", t="niko")
c = W("On Tuesday his jeans")
S("15_jeans", c, [A("niko", 0, -6, 0, "awkward", scale=size(0.74), clips=[("walk", -4)], path=[{"u": 0, "pos": [0, -10]}, {"u": 1, "pos": [0, -5]}])], cam((1.6, 3.4, 5.6), (0, 2.2, -8), (1.3, 3, 4), (0, 2.2, -5), 46), sfx=[{"type": "whoosh_short", "at": 0}], **HALL)
c = W("By Wednesday he needed")
S("16_box", c, [A("niko", 0, -4.6, 0, "dotSmile", scale=size(0.5))], cam((1.8, 4.6, 6.8), (0, 2.6, -3), (1.4, 4.2, 5.4), (0, 2.5, -3), 44), vfx=[props(box((0, 1.2, -2.2), (5, 0.3, 2.4), "#c89a62"), *[box((x, 0.6, -2.2), (0.3, 1.2, 0.3), "#4a4a50") for x in (-2.2, 2.2)], *BOX(4.0, 0, -4, 2.4, "TAPE"))], sfx=[{"type": "pop_soft", "at": 3}], **CLASS)
c = W("I asked him every day")
S("17_everyday", c, [A("niko", 0, -4, 0, "bigHappy", scale=shrink(max(8, fr(W("He was fine every"), c) + 4), 0.5, 0.36))], cam((1.0, 3.2, 5.4), (0, 1.9, -4), (0.7, 2.8, 4), (0, 1.7, -4), 40), sfx=[{"type": "pop_b", "word": W("He was fine every")}], punch=[W("fine every day")], **CLASS)
c = W("So I made a list")
LIST = props(box((0, 5.2, -6), (8.4, 9.4, 0.2), "#fffbe8", text="WHY?\n1 bike\n2 test\n3 mad at me", textColor="#2a3a6a", textSize=0.8, glow=0.3), box((0, 10, -5.8), (2.4, 0.8, 0.3), "#8a8a94"))
S("18_list", c, [], cam((1.6, 5.2, 7), (0, 5.2, -6), (0.8, 5.2, 5.4), (0, 5.2, -6), 48), vfx=[LIST], sfx=[{"type": "click", "at": 4}], **ROOM)
c = W("He broke my bike")
BIKE = [cyl((-2, 1.5, -1), (1.5, 0.25), "#22242c", rotX=90), cyl((2.4, 1.1, -0.4), (1.5, 0.25), "#22242c", rotX=60, rotZ=20), box((0, 2.4, -1), (3.6, 0.3, 0.3), "#3a8ad8", rotZ=14), box((-0.6, 1.9, -1), (2.6, 0.3, 0.3), "#3a8ad8", rotZ=-32), box((1.7, 3.4, -1), (0.3, 1.8, 0.3), "#8a8a94", rotZ=-16), box((-1.4, 3.1, -1), (1.3, 0.3, 0.7), "#22242c")]
S("19_bike", c, [A("pip", 0.4, -3.6, 0, "deadpan")], cam((1.4, 5.4, 10.6), (0, 3.2, -2), (1.1, 5, 9.4), (0, 3.2, -2), 46), vfx=[props(*BIKE)], sfx=[{"type": "pop_soft", "at": 0}], **TOWN)
c = W("He failed the test")
S("20_test", c, [], cam((0.8, 5.2, 5), (0, 5, -6), (0.4, 5.1, 3.6), (0, 5, -6), 44), vfx=[props(box((0, 5, -6), (4.3, 5.8, 0.15), "#fffef8", text="MATH\nF", textSize=0.62, textColor="#d8322a", glow=0.3, rotZ=-4))], sfx=[{"type": "pop_b", "at": 0}], **CLASS)
c = W("He's mad at me")
S("21_mad", c, [A("pip", 0, 0, 0, "worried")], close(0, 0, 0.7), **ROOM)
c = W("I asked him about all")
S("22_laughed", c, [A("niko", 0, -4, 0, "neutralTalk", scale=size(0.3), faces=[(W("just laughed"), "laugh")])], cam((0.7, 2.6, 3.4), (0, 1.6, -4), (0.5, 2.3, 1.8), (0, 1.4, -4), 36), **CAFE)
c = W("Then came Thursday")
S("23_lunchbox", c, [A("niko", 0, 0, 0, "awkward", scale=size(0.2), clips=[("wave", W("inside my"))])], cam((1.4, 3.4, 5.4), (0, 0.9, 0), (0.9, 2.8, 4.0), (0, 0.8, 0), 42), vfx=[LUNCHBOX()], sound="hit", punch=[W("my lunchbox")], **CAFE)
HUDY("he fit inside", "4 inches", t="niko", s=1.4)
c = W("I yelled at him")
S("24_yell", c, [A("pip", 0, -4, 0, "scream", clips=[("shrugOut", 0)])], close(0, -4, 0.7, push=0.12), **CAFE)
c = W("He opened his mouth")
S("25_mouth", c, [A("niko", 0, 0, 0, "nervous", scale=size(0.2), faces=[(W("He closed it"), "worried")])], cam((0.4, 1.5, 2.9), (0, 0.8, 0), (0.3, 1.3, 2.3), (0, 0.8, 0), 34), sfx=[{"type": "riser", "at": 0, "gain": -8}], **CAFE)
c = W("And he ran home")
S("26_grass", c, [A("niko", 0, 0, 0, "crying", clips=[("runLeaning", -4)], path=[{"u": 0, "pos": [0, -8]}, {"u": 1, "pos": [0, 0]}])], cam((1.8, 4, 12), (0, 4, -6), (1.4, 3.8, 9.8), (0, 4, 0), 50), vfx=[props(*[b for b in BLADES(90, 3, (-10, -26, 10, 3)) if abs(b["pos"][0]) > 2.0])], sound="whoosh", punch=[W("the grass")], **PARK)
hud("two hours", "to get home", "2 hours", HUD_INFO, 1.3)
c = W("I followed him")
HOUSED = [box((0, 5, -14), (16, 10, 6), "#5a6484"), box((0, 11.4, -14), (11.6, 11.6, 6.6), "#363c58", rotZ=45), box((0, 5.2, -10.8), (16.4, 10.4, 0.3), "#5a6484"), box((0, 3, -10.5), (3, 6, 0.3), "#2a2438"), *[q for x in (-5, 5) for q in (box((x, 5.6, -10.6), (3.8, 3.8, 0.3), "#c8cce0"), box((x, 5.6, -10.5), (3, 3, 0.3), "#10142a"), box((x, 5.6, -10.4), (0.2, 3, 0.3), "#c8cce0"), box((x, 5.6, -10.4), (3, 0.2, 0.3), "#c8cce0"))]]
S("27_follow", c, [A("pip", 0, 2, 180, "worried")], cam((2.4, 6.4, 15), (0, 5.4, -10), (1.8, 5.6, 12), (0, 5.4, -10), 50), vfx=[props(*HOUSED)], sfx=[{"type": "transition", "at": 0}], **DUSK)
c = W("There weren't any curtains")
S("28_curtains", c, [], cam((3.4, 5.6, 0), (5, 5.6, -10.5), (4.2, 5.6, -3.4), (5, 5.6, -10.5), 44), vfx=[props(*HOUSED)], punch=[W("any curtains")], **DUSK)
NIGHTIN = dict(set="livingRoom", lookName="NIGHT_BLUE", look_=BLUE, setParams={"wall": "#a8b0c8", "wallDark": "#8a92ac"})
c = W("And in the hallway")
STACK = lambda t="": [q for i in range(12) for q in BOX(-6 + (i % 5) * 3.1 + (0.6 if i >= 5 else 0), (i // 5) * 3.0, -7 + (i % 3) * 0.3, 2.9, "", (i * 17 % 16) - 8)]
S("29_boxes", c, [], cam((-3, 5, 9), (0, 4, -7), (1, 5, 7), (0, 4, -7), 52), vfx=[props(*STACK())], sound="hit", punch=[W("Forty boxes")], **NIGHTIN)
hud("Forty boxes", "boxes", "40", HUD_DANGER, 1.3)
c = W("One of them said")
S("30_room", c, [], cam((1.6, 4.4, 9), (0, 3.4, -6), (0.6, 4, 6), (0, 3.4, -6), 44), vfx=[props(box((0, 3, -6), (6.4, 5.4, 4), "#c89a62", text="NIKO'S\nROOM", textColor="#4a2a14", glow=0.2), box((0, 5.72, -6), (1.4, 0.06, 4), "#e8d8a8"), *STACK()[:10])], sfx=[{"type": "bell_pop", "at": 2}], punch=[W("NIKO'S ROOM")], **NIGHTIN)
c = W("He was sitting on")
TINY = dict(DUSK)
S("31_ant", c, [A("niko", -1.6, -3, 10, "crying", clips=[("sitFloor", -10)], scale=size(0.42))], cam((1.4, 4, 11), (0.5, 1.6, -3), (1.0, 3.4, 9), (0.5, 1.5, -3), 42), vfx=[props(*STEP, *ANT(1.2, 0, -3, 0.8))], **TINY)
c = W("The ant was bigger")
S("32_bigger", c, [A("niko", -1.6, -3, 30, "awkward", clips=[("sitFloor", -10)], scale=size(0.42))], cam((0.8, 2.4, 8.6), (0.6, 1.5, -3), (0.8, 2.2, 7.4), (0.6, 1.5, -3), 42), vfx=[props(*STEP, *ANT(1.2, 0, -3, 0.85))], sfx=[{"type": "pop_b", "at": 2}], punch=[W("bigger")], **TINY)
c = W('"We\'re moving away')
S("33_moving", c, [A("niko", 0, -3, 0, "crying", talk=True, clips=[("sitFloor", -10)])], close(0, -3, 0.7, y=2.8, dist=8.4), vfx=[props(*STEP)], sound="hit", punch=[W("moving away")], **TINY)
c = W("And he grew one inch")
S("34_grew", c, [A("niko", 0, -3, 0, "hollowShock", scale=shrink(8, 0.62, 0.8))], cam((0.8, 3.6, 7), (0, 2.8, -3), (0.6, 3.4, 6), (0, 2.8, -3), 44), vfx=[props(*STEP, *ANT(3.0, 0, -4, 0.9)), aura(0, -3, "#ffd83b", strength=0.5)], sfx=[{"type": "bell_pop", "at": 8}], punch=[W("grew one inch")], **TINY)
HUDY("he grew one inch", "+1 inch", HUD_OK, t="niko")
c = W('"Everybody kept asking')
S("35_asking", c, [A("niko", 0, -3, 0, "puppyEyes", talk=True)], close(0, -3, -0.7, y=4, dist=8.6), vfx=[props(*STEP)], **TINY)
c = W("I wanted to say something")
S("36_wanted", c, [A("pip", 0, 0, 0, "worried", faces=[(W("I really did"), "puppyEyes")])], close(0, 0, 0.7), **DUSK)
c = W('"I\'m fine with it too')
S("37_finetoo", c, [A("pip", 0, 0, 0, "dotSmile", talk=True)], close(0, 0, -0.5, push=0.12), punch=[c], sfx=[{"type": "riser_fear", "at": 0, "gain": -10}], **DUSK)
c = W("The ground came up")
S("38_ground", c, [A("pip", 0, 0, 0, "hollowShock", clips=[("armsUp", 0)], scale=[{"f": 0, "v": 1.0}, {"f": 22, "v": 0.14}])], cam((0.6, 5, 9), (0, 4, 0), (0.4, 1.4, 3.6), (0, 0.6, 0), 46, RUMBLE(0, 24)), sound="whoosh", sfx=[{"type": "pop_b", "at": 20}], **DUSK)
HUDY("so fast", "-40 inches", t="me", s=1.3)
SHIRT = [box((0, 3.6, -1.6), (13, 0.3, 7), "#f2c230", rotX=8), box((-5.4, 1.8, -1.6), (0.4, 4.4, 7), "#e0b020", rotZ=-24), box((5.4, 1.8, -1.6), (0.4, 4.4, 7), "#e0b020", rotZ=24), box((0, 1.8, -5), (12, 4, 0.4), "#d8a81c")]
c = W("My shirt landed")
S("39_tent", c, [A("pip", 0, -1, 0, "dizzy", scale=size(0.7), clips=[("sitFloor", -8)])], cam((1.6, 4.4, 11), (0, 2.6, -1), (1.2, 3.6, 8.6), (0, 2.4, -1), 48), vfx=[props(*SHIRT)], sfx=[{"type": "whoosh_short", "at": 0}], punch=[W("like a tent")], **DUSK)
c = W("It was the first time")
S("40_first", c, [A("pip", 0, 0, 0, "crying")], close(0, 0, 0.7), vfx=[props(*[b for b in BLADES(60, 5, (-10, -16, 10, -3))])], **DUSK)
c = W("And when I crawled")
S("41_same", c, [A("pip", -1.45, 0, 24, "hollowShock"), A("niko", 1.45, 0, -24, "hollowShock")], cam((0, 5, 13.4), (0, 3.9, 0), (0, 4.8, 12), (0, 3.9, 0), 44), vfx=[props(*[b for b in BLADES(70, 6, (-10, -16, 10, -3))])], sfx=[{"type": "pop_soft", "word": W("there was Niko")}], **DUSK)
hud("the same height again", "me = niko", "same height", HUD_OK, 1.4)
c = W("He started laughing")
S("42_laugh", c, [A("niko", 0, 0, 0, "laugh")], close(0, 0, -0.7), vfx=[props(*BLADES(50, 7, (-10, -14, 10, -3)))], **DUSK)
c = W("I started laughing")
S("43_laughme", c, [A("pip", 0, 0, 0, "laugh", faces=[(W("And then I wasn't"), "crying")])], close(0, 0, 0.7, push=0.12), vfx=[props(*BLADES(50, 8, (-10, -14, 10, -3)))], punch=[W("anymore", 0, c)], **DUSK)
c = W('"I don\'t want you to go')
S("44_dontgo", c, [A("pip", 0, 0, 0, "crying", talk=True, scale=[{"f": 0, "v": 0.86}, {"f": max(10, fr(W("Up one foot"), c)), "v": 0.86}, {"f": max(10, fr(W("Up one foot"), c)) + 6, "v": 1.0}])], cam((0.7, 4.6, 9), (0, 4, 0), (0.5, 4.4, 8), (0, 4, 0), 42), vfx=[aura(0, 0, "#ffd83b")], sfx=[{"type": "bell_pop", "word": W("Up one foot")}], punch=[W("Up one foot")], **GOLD)
HUDY("Up one foot", "+1 foot", HUD_OK, t="me")
c = W("I told him nobody")
S("45_sit", c, [A("pip", -1.45, 0, 14, "crying", scale=[{"f": 0, "v": 0.8}, {"f": max(10, fr(W("Up another"), c)), "v": 0.8}, {"f": max(10, fr(W("Up another"), c)) + 6, "v": 1.0}]), A("niko", 1.45, 0, -14, "crying", scale=size(0.8))], cam((0, 5, 13.4), (0, 3.6, 0), (0, 4.8, 12), (0, 3.8, 0), 44), sfx=[{"type": "bell_pop", "word": W("Up another")}], **GOLD)
c = W("Niko said he was")
S("46_scared", c, [A("niko", 0, 0, 0, "crying", faces=[(W("really scared"), "puppyEyes")])], close(0, 0, -0.7), punch=[W("really scared")], **GOLD)
c = W("Up. Up. Up")
f1, f2 = max(6, fr(c + 1, c)), max(12, fr(c + 2, c))
ups = [{"f": 0, "v": 1.0}, {"f": 5, "v": 1.6}, {"f": f1, "v": 1.6}, {"f": f1 + 5, "v": 2.3}, {"f": f2, "v": 2.3}, {"f": f2 + 5, "v": 3.0}]
S("47_up", c, [A("pip", -3.4, -8, 14, "bigHappy", scale=ups), A("niko", 3.4, -8, -14, "bigHappy", scale=ups)], cam((0, 5, 22), (0, 6, -8), (0, 5, 22), (0, 9, -8), 52, SHAKE_HIT(0)), sound="hit", sfx=[{"type": "pop_soft", "at": 0}, {"type": "pop_b", "at": f1}, {"type": "bell_pop", "at": f2}], punch=[c, c + 1, c + 2], **GOLD)
c = W("We kept going until")
S("48_roof", c, [A("pip", -9, -30, 15, "laugh", scale=size(7)), A("niko", 9, -30, -15, "laugh", scale=size(7))], cam((2, 8, 24), (0, 12, -18), (1.4, 16, 24), (0, 19, -22), 56), vfx=[props(*[dict(q, pos=[q["pos"][0], q["pos"][1], q["pos"][2] + 6], color={"#5a6484": "#f0c8a0", "#363c58": "#b8523a", "#10142a": "#ffe8a0", "#2a2438": "#7a3a2a", "#c8cce0": "#ffffff"}[q["color"]]) for q in HOUSED])], sound="whoosh", punch=[W("over the roof")], **GOLD)
hud("over the roof", "height", "22 feet", HUD_OK, 1.4)
c = W("On Saturday, we measured")
S("49_measure", c, [A("pip", -1.45, -4.6, 14, "dotSmile"), A("niko", 1.45, -4.6, -14, "dotSmile")], cam((0, 5.2, 9.4), (0, 4.4, -5), (0, 5, 8), (0, 4.4, -5), 46), vfx=[props(*door(5))], sfx=[{"type": "click", "at": 5}], **ROOM)
c = W("Two pencil marks")
S("50_two", c, [], cam((0.6, 6.4, 1.4), (-0.1, 6.6, -6.6), (0.1, 6.6, -1.0), (-0.1, 6.7, -6.6), 40), vfx=[props(*door(8), box((-1.3, 6.8, -6.62), (1.5, 0.14, 0.05), "#e0322a"), box((1.0, 6.8, -6.62), (1.5, 0.14, 0.05), "#e0322a"))], punch=[W("exactly the same", 0, c)], sfx=[{"type": "bell_pop", "at": 6}], **ROOM)
TRUCK = [box((0, 4.6, -3), (6.6, 7.4, 11), "#f4f2ec", text="MOVING", textColor="#2f6ad8", glow=0.1), box((0, 3.2, 5), (6.2, 4.6, 5), "#2f6ad8"), box((0, 4.4, 7.55), (5.2, 1.7, 0.1), "#a8dcf4"), box((0, 5, -8.6), (5.8, 2.4, 0.12), "#f4f2ec", text="MOVING", textColor="#2f6ad8", rotY=180), box((0, 1.2, 1), (6.4, 0.7, 14), "#22242c"), *[cyl((sx * 3, 1.2, z), (1.2, 0.7), "#141414", rotZ=90) for sx in (-1, 1) for z in (-6, -2.6, 5)]]
c = W("Then the truck started")
S("51_truck", c, [], cam((7, 5.6, 12), (0, 4, -8), (6, 5.2, 10), (0, 4, -10), 52), vfx=[props(*TRUCK, move=[{"f": 0, "pos": [0, 0, -8], "rot": [0, 160, 0]}, {"f": 60, "pos": [-1, 0, -14], "rot": [0, 172, 0]}]), {"type": "steam", "pos": [2, 1, 0], "count": 6, "spread": 1, "rise": 2, "size": 1.4, "opacity": 0.3}], sound="whoosh", **TOWN)
c = W('"Are you okay?" he yelled')
CAB = [box((0, 1.5, 1.0), (12, 3.0, 0.5), "#2f6ad8"), box((0, 7.8, 1.0), (12, 2.2, 0.5), "#2f6ad8"), box((-3.8, 4.6, 1.0), (1.6, 4.6, 0.5), "#2f6ad8"), box((3.8, 4.6, 1.0), (1.6, 4.6, 0.5), "#2f6ad8"), box((0, 5, -3), (12, 9, 0.4), "#3a3a4a")]
S("52_yell", c, [A("niko", 0, 0, 0, "crying", talk=True, clips=[("wave", 0)])], cam((0.6, 4.8, 9.4), (0, 4.5, 0), (0.5, 4.8, 8.6), (0, 4.5, 0), 44), vfx=[props(*CAB)], **TOWN)
c = W('"No!" I yelled back')
S("53_no", c, [A("pip", 0, 0, 0, "scream", talk=True, clips=[("armsUp", 0)], faces=[(W("Are you?\""), "crying")])], close(0, 0, 0.7, push=0.1), punch=[c], sound="hit", **TOWN)
c = W("No", 0, W("I yelled back"))
S("54_no2", c, [A("niko", 0, 0, 0, "laugh", talk=True, clips=[("armsUp", 0)])], cam((-0.5, 4.8, 8.6), (0, 4.5, 0), (-0.4, 4.8, 8.2), (0, 4.5, 0), 44), vfx=[props(*CAB)], punch=[c], sfx=[{"type": "pop_b", "at": 0}], **TOWN)
c = W("Now there's a new mark")
S("55_mark", c, [A("pip", -2.6, -4.6, 160, "dotSmile", clips=[("reachForward", -8)])], cam((1.4, 5.4, 6.4), (0, 4.8, -6), (1.0, 5.2, 4.8), (0, 4.8, -6), 50), vfx=[props(*door(9))], sfx=[{"type": "click", "at": 5}], **ROOM)
c = W("and he sends me his")
S("56_sends", c, [A("pip", 0, -2, 0, "bigHappy", prop="phone", clips=[("presentPlate", -8)])], close(0, -2, -0.8), sfx=[{"type": "bell_pop", "at": 3}], **ROOM)
c = W("We're not fine")
S("57_notfine", c, [A("pip", 0, 0, 0, "puppyEyes")], close(0, 0, 0.7), **TOWN)
c = W("And we've never been")
S("58_taller", c, [A("pip", 0, -10, 0, "smug", scale=[{"f": 0, "v": 1.2}, {"f": 34, "v": 2.6}], clips=[("armsUp", W("taller", 0, c))], faces=[(W("taller", 0, c), "bigHappy")])], cam((1.4, 3.4, 12), (0, 5, -10), (1.0, 2.8, 12), (0, 10, -10), 52), sound="hit", punch=[W("taller", 0, c)], sfx=[{"type": "riser", "at": 0, "gain": -5}], **GOLD)

# 22/12: the story opens on the problem already happening (LOTE.md, "Los 4 cambios"); these shots go first
S("a0_lunch", 0, [A("niko", 0, 0, 0, "awkward", scale=size(0.2), clips=[("wave", W("sitting in your lunch"))])], cam((1.4, 3.2, 5.0), (0, 0.9, 0), (0.8, 2.6, 3.7), (0, 0.8, 0), 42), vfx=[LUNCHBOX()], sfx=[{"type": "pop_b", "at": 2}], punch=[W("so small")], **CAFE)
S("a1_why", W("And he won't tell"), [A("pip", 0, -4, 0, "hollowShock", look=[0.05, 0])], close(0, -4, 0.7, push=0.14), sound="hit", punch=[W("tell you why")], **CAFE)
shots[:0] = shots[-2:]
del shots[-2:]

finish("im-fine", names=["Niko", "Monday", "Tuesday", "Wednesday", "Thursday", "Saturday"], keys=["one inch shorter", "from a matchbox", "complain about everything", "exactly as tall as me", "Until Monday", "went down one inch", "inside my lunchbox", "Forty boxes", "NIKO'S ROOM", "The ant was bigger", "moving away on Saturday", "I'm fine with it too", "the same height again", "I don't want you to go", "Up one foot", "over the roof", "never been taller"])
