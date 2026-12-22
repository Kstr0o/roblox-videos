"""Builds story.json for "losing-carnival" (22/12 batch): every prize costs you a memory, and the way out is to lose."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
RED, CREAM, GOLDC = "#d8332e", "#fff3dc", "#ffc83a"
NIGHT = look(key=(0.3, 0.6, 0.9), sky=("#1a1240", "#6a2f7a"), hemi=1.5, keyI=2.0, bloom=0.55, tint=(1.05, 0.98, 1.04), hemiSky="#c8a8e8", keyColor="#ffdca8", fog="#2c1a4a", haze="#8a3a7a", ground="#4a3040")
FAIR = dict(set="park", lookName="NIGHT_BLUE", look_=NIGHT, setParams={"leaves": ["#3a4a6a", "#4a3a6a"]})
STREET = dict(set="suburbStreet", lookName="DAY_BLUE")
DAYPARK = dict(set="park", lookName="DAY_BLUE")
SUNUP = dict(set="park", lookName="GOLDEN_HOUR")
kidsize = [{"f": 0, "v": 0.74}]


def tent(x, z, r=6, h=7, c=RED):
    """a round striped tent with a cone roof, a flag and a dark door"""
    out = [cyl((x, h / 2, z), (r, h), CREAM), cyl((x, h + r * 0.35, z), (0.2, r * 0.8, r * 1.22), c), cyl((x, h + 0.1, z), (r * 1.24, 0.5), GOLDC, glow=0.5), box((x + 0.9, h + r * 0.9, z), (1.8, 1.0, 0.1), GOLDC)]
    for k in range(10):
        a = k * math.pi / 5 + 0.31
        out.append(box((x + math.sin(a) * r * 0.97, h / 2, z + math.cos(a) * r * 0.97), (r * 0.31, h, 0.3), c, rotY=math.degrees(a)))
    out.append(box((x, 2.4, z + r * 0.98), (2.6, 4.8, 0.3), "#241430"))
    return out


def wheel(x, y, z, r=13):
    """the lit big wheel at the back of the fair"""
    out = [box((x - 4, y / 2, z), (0.8, y * 1.05, 0.8), "#5a4a8a", rotZ=-18), box((x + 4, y / 2, z), (0.8, y * 1.05, 0.8), "#5a4a8a", rotZ=18)]
    for k in range(12):
        a = k * math.pi / 6
        out += [box((x + math.sin(a) * r / 2, y + math.cos(a) * r / 2, z), (0.25, r, 0.25), "#e8d0ff", rotZ=-math.degrees(a), glow=0.5),
                box((x + math.sin(a) * r, y + math.cos(a) * r, z + 0.6), (2.4, 2.0, 1.6), [RED, GOLDC, "#3ac8d8"][k % 3], glow=0.6)]
    return out


def bulbs(z=-9, y=10.5, n=15, w=34):
    return [cyl((-w / 2 + i * w / (n - 1), y - 1.8 * math.sin(i * math.pi / 3.5) ** 2, z), (0.28, 0.5), [GOLDC, "#ff7a5a", "#7ae8ff"][i % 3], glow=1.0) for i in range(n)]


BACK = tent(-15, -20) + tent(15, -22, 7, 7, "#3a5ac8") + tent(0, -24, 7.4, 6) + wheel(6, 18, -52)
fair = lambda *on: props(*BACK, *bulbs(), *on)


def booth(z, text, *on, c=RED):
    """a game stall behind the player: counter, back wall, striped awning and its sign"""
    return [box((0, 1.4, z), (11, 2.8, 1.4), c), box((0, 2.9, z), (11.6, 0.25, 1.9), CREAM), box((0, 4.6, z - 4.6), (12, 9.2, 0.3), "#3a2450"), box((-5.8, 4.6, z - 2.3), (0.4, 9.2, 4.6), CREAM), box((5.8, 4.6, z - 2.3), (0.4, 9.2, 4.6), CREAM),
            *[box((-5.25 + i * 1.5, 9.3, z - 1.6), (1.5, 0.25, 6.2), [c, CREAM][i % 2], rotX=12) for i in range(8)], box((0, 10.9, z + 0.6), (9, 1.9, 0.3), GOLDC, text=text, textColor="#7a1a1a", glow=0.6), *on]


def bottles(x, y, z, fallen=0):
    s = [(-0.9, 0), (0, 0), (0.9, 0), (-0.45, 1), (0.45, 1), (0, 2)]
    if fallen:
        return [cyl((x + dx * 2.2, y + 0.3, z + 0.5 * k), (0.32, 1.1), "#f8f8f4", rotZ=80 + 20 * k, rotY=40 * i) for i, (dx, k) in enumerate(s)]
    return [q for dx, k in s for q in (cyl((x + dx, y + 0.55 + k * 1.15, z), (0.34, 1.1), "#f8f8f4"), cyl((x + dx, y + 0.5 + k * 1.15, z), (0.36, 0.25), RED))]


def ball(a, b, f0, f1, end=None):
    m = [{"f": f0, "pos": list(a), "rot": [0, 0, 0]}, {"f": f1, "pos": list(b), "rot": [200, 0, 90]}]
    if end:
        m.append({"f": f1 + 12, "pos": list(end), "rot": [400, 0, 120]})
    return props(box((0, 0, 0), (0.6, 0.6, 0.6), "#ff5a3a", rotX=45), box((0, 0, 0), (0.62, 0.62, 0.62), "#ff5a3a", rotZ=45), move=m)


def whale(x, y, z, s=1.0, yaw=0):
    """the giant blue whale: a plush toy as big as Teo"""
    return [box((x, y, z), (2.6 * s, 1.9 * s, 2.2 * s), "#4a8ae8"), box((x, y - 0.7 * s, z + 0.06), (2.64 * s, 0.6 * s, 2.24 * s), "#e8f4ff"), box((x + 1.7 * s, y + 0.5 * s, z), (1.1 * s, 0.6 * s, 0.7 * s), "#4a8ae8", rotZ=35),
            box((x + 2.2 * s, y + 1.0 * s, z), (0.5 * s, 0.4 * s, 1.9 * s), "#3a7ad8"), box((x - 0.8 * s, y + 0.3 * s, z + 1.12 * s), (0.28 * s, 0.34 * s, 0.05), "#101018"), box((x - 0.1 * s, y + 0.3 * s, z + 1.12 * s), (0.28 * s, 0.34 * s, 0.05), "#101018")]


def buttons(x, z, n=8, lost=0, only_heart=False):
    """the glowing buttons on the front of his coat (somebody facing +Z at (x, z))"""
    cols = ["#7ae8ff", GOLDC, "#ff7ad0", "#8aff9a", "#ffa04a", "#c89aff", "#ff6a5a", "#fff0a0"]
    pts = [(-0.62, 3.5), (0.62, 3.2), (-0.62, 2.9), (0.62, 2.6), (-0.62, 2.3), (0.3, 3.7), (0.62, 2.1), (-0.3, 2.2)]
    out = [] if only_heart else [box((x + dx, y, z + 0.62), (0.3, 0.3, 0.12), cols[i], glow=1.0) for i, (dx, y) in list(enumerate(pts))[lost:n]]
    return props(*out, box((x + 0.45, 3.15, z + 0.64), (0.34, 0.34, 0.12), "#4a9aff", glow=1.2))


pops = lambda x, y, z, at=0, c="#7ae8ff": {"type": "burst", "pos": [x, y, z], "color": c, "at": at, "count": 20, "size": 0.35, "core": 4, "light": 14, "ringSize": 4}

# ================================================================== shots
S("00_never", "Never win", [A("pip", 0, 0, 0, "deadpan", faces=[(W("behind our town"), "worried")])], drone(0, 0, high=30, back=44), vfx=[fair()], sound="whoosh", crowds=[{"palette": "fire", "count": 26, "area": [-16, -14, 16, -9], "facing": 180, "cheer": 0.3, "seed": 3}], **FAIR)
c = W("My neighbor won")
S("01_bear", c, [A("neighbor", 0, 0, 0, "bigHappy", clips=[("presentPlate", -8)])], med(0, 0, 0.9, dist=12), vfx=[props(box((0, 1.7, 1.5), (1.6, 1.6, 1.0), "#b87a44"), box((0, 2.9, 1.5), (1.4, 1.1, 1.0), "#c88a54"), box((-0.6, 3.5, 1.5), (0.45, 0.45, 0.4), "#b87a44"), box((0.6, 3.5, 1.5), (0.45, 0.45, 0.4), "#b87a44"), box((0, 2.7, 2.05), (0.6, 0.36, 0.1), "#f0d8b0"), box((-0.3, 3.1, 2.03), (0.15, 0.18, 0.06), "#141414"), box((0.3, 3.1, 2.03), (0.15, 0.18, 0.06), "#141414"))], sfx=[{"type": "pop_soft", "at": 0}], **STREET)
c = W("and he forgot how to whistle")
S("02_whistle", c, [A("neighbor", 0, 0, 0, "worried", faces=[(W("whistle"), "hollowShock")])], close(0, 0, -0.9), sfx=[{"type": "whoosh_air", "word": W("whistle")}], punch=[W("whistle")], **STREET)
c = W("My teacher won")
S("03_teacher", c, [A("teacher", 0, -5, 0, "neutralTalk", faces=[(W("her first name"), "nervous")])], med(0, -5, 0.8, dist=12), set="classroom", lookName="INTERIOR_BRIGHT", setParams={"rows": 0},
  vfx=[props(cyl((3, 3.5, -5), (0.25, 1.6), GOLDC), cyl((3, 4.7, -5), (0.6, 1.2, 1.0), "#ffe8a8", glow=0.9), box((3, 1.3, -5), (2.4, 2.6, 2), "#a8743c"), box((-3.4, 7.2, -11.6), (6.4, 2, 0.2), "#fffbe8", text="HELLO, I AM\nMISS ?????", textColor="#a02a2a", glow=0.3))], sfx=[{"type": "pop_b", "at": 0}], punch=[W("first name")])
c = W("Every prize costs")
S("04_price", c, [], cam((2, 6.4, 9), (0, 7, -5), (0.6, 6.2, 7), (0, 7, -5), 50), vfx=[props(box((0, 6.2, -5), (7, 6.4, 0.3), CREAM, text="BEAR  ???\nLAMP  ???\nWHALE ???", textColor="#a02a2a", glow=0.35), box((0, 10.6, -5), (8, 1.6, 0.4), RED, text="PRIZES", textColor=GOLDC, glow=0.5), *bulbs(-6, 12.4, 9, 14))], sound="hit", punch=[W("never on the sign")], **DAYPARK)
c = W("It comes for one night")
S("05_night", c, [], cam((-14, 5, 22), (4, 13, -40), (-6, 4, 16), (5, 14, -40), 56), vfx=[fair()], sfx=[{"type": "riser", "at": 0, "gain": -6}], **FAIR)
hud("one night", "carnival", "closes at sunrise", HUD_DANGER, 1.5)
c = W("My little brother Teo")
S("06_teo", c, [A("teo", 0, 0, 0, "starStruck", scale=kidsize, clips=[("jumpJoy", 4)])], med(0, 0, 0.8, y=3.0, dist=11), **STREET)
c = W("He didn't know")
S("07_didnt", c, [A("pip", 0, 0, 0, "worried")], close(0, 0, -0.9), **STREET)
c = W("He won a giant blue")
S("08_whale", c, [A("teo", -0.4, 0, 0, "bigHappy", scale=kidsize, clips=[("armsUp", 0)])], cam((2.4, 4, 11), (0.6, 3.6, 0), (1.8, 3.8, 9.4), (0.6, 3.6, 0), 46), vfx=[props(*booth(-4, "DUCK POND", *[box((-3.6 + i * 1.8, 3.3, -4), (0.8, 0.6, 0.6), GOLDC) for i in range(5)], c="#2f8fc8"), *whale(1.0, 5.6, 0.3, 1.1), *BACK)], sound="hit", sfx=[{"type": "bell_pop", "at": 4}], punch=[W("whale")], **FAIR)
c = W("He came out of the tent")
S("09_out", c, [A("teo", 0, -10, 0, "dotSmile", scale=kidsize, clips=[("hug", -8), ("walk", -4)], path=[{"u": 0, "pos": [0, -13]}, {"u": 1, "pos": [0, -4]}])], cam((1.4, 4, 9), (0, 3, -8), (1.0, 3.6, 7), (0, 2.8, -4), 44), vfx=[fair(), dict(props(*whale(0, 2.6, -8.6, 0.6)), follow=0, lag=0)], **FAIR)
c = W("and he looked at me")
S("10_look", c, [A("teo", 0, 0, 0, "neutralTalk", scale=kidsize)], close(0, 0, 0.7, y=3.0, dist=8), vfx=[fair()], sfx=[{"type": "riser_fear", "at": 0, "gain": -10}], **FAIR)
c = W('"Hi," he said')
S("11_hi", c, [A("teo", 0, 0, 0, "dotSmile", talk=True, scale=kidsize, faces=[(W("Are you lost"), "puppyEyes")])], close(0, 0, 0.5, y=3.0, dist=7.2), vfx=[fair()], punch=[W("lost too")], **FAIR)
c = W("He didn't know who I was")
S("12_who", c, [A("pip", 0, 0, 0, "hollowShock", faces=[(W("who I was"), "crying")])], close(0, 0, 0.8, push=0.16), vfx=[fair()], sound="hit", punch=[W("who I was")], **FAIR)
c = W("I had until sunrise")
S("13_sunrise", c, [A("pip", 0, 0, 180, "grittedAngry", clips=[("runLeaning", -4)], path=[{"u": 0, "pos": [0, 4]}, {"u": 1, "pos": [0, -4]}])], cam((2.4, 6, 15), (0, 6, -20), (1.6, 5.4, 11), (0, 7, -20), 52), vfx=[fair()], sfx=[{"type": "whoosh_short", "at": 0}], **FAIR)
hud("until sunrise", "sunrise in", "6 hours", HUD_DANGER, 1.4)
c = W("The man at the gate")
GATE = [box((-6, 6, -4), (1.4, 12, 1.4), RED), box((6, 6, -4), (1.4, 12, 1.4), RED), box((0, 12.6, -4), (15, 2.8, 1), GOLDC, text="CARNIVAL", textColor="#7a1a1a", glow=0.6)]
S("14_man", c, [A("buttons", 0, -1, 0, "smug", clips=[("wave", 6)])], cam((2.4, 3.0, 15), (0, 6.4, -2), (1.6, 3.2, 12), (0, 5.4, -1), 52), vfx=[fair(*GATE), buttons(0, -1)], sound="whoosh", **FAIR)
c = W("Some of them were humming")
S("15_hum", c, [A("buttons", 0, 0, 0, "smug", faces=[(W("whistling"), "evilGrin")])], cam((0.8, 3.4, 6.6), (0, 3.2, 0), (0.4, 3.6, 5.4), (0, 3.7, 0), 40), vfx=[fair(), buttons(0, 0)], sfx=[{"type": "bell_pop", "at": 6}, {"type": "whoosh_air", "word": W("One of them was")}], punch=[W("whistling", 0)], **FAIR)
c = W("He said I could")
S("16_easy", c, [A("buttons", -2.2, 0, 35, "evilGrin", clips=[("presentPlate", 0)]), A("pip", 2.4, 0.6, -40, "angryFrown")], cam((0.4, 5, 13), (0, 3.9, 0), (0.2, 4.7, 11), (0, 3.9, 0), 44), vfx=[fair()], **FAIR)
c = W("So I played")
S("17_play", c, [A("pip", 0, 0, 0, "grittedAngry", clips=[("castForward", 2)])], cam((1.6, 4.4, 9), (0, 4, -1), (1.2, 4.3, 8), (0, 4.1, -1), 44), vfx=[fair(), ball((-0.8, 4.6, 1), (-2.4, 4.4, 9), 4, 14)], sfx=[{"type": "whoosh_short", "at": 3}], **FAIR)
c = W("I knocked down every bottle")
HB = max(12, fr(W("with one ball"), c))
S("18_bottles", c, [], cam((1.6, 5.4, 6), (0, 4, -7), (1.0, 5.2, 3), (0, 4, -7), 46, SHAKE_HIT(HB)), vfx=[props(*booth(-6, "KNOCK 'EM DOWN"), *BACK), ball((1.4, 5, 5), (0, 4, -6), HB - 9, HB), *[props(cyl((0, 0, 0), (0.34, 1.1), "#f8f8f4"), cyl((0, 0, 0), (0.36, 0.25), RED), move=[{"f": HB, "pos": [dx, 3.55 + k * 1.15, -6.2]}, {"f": HB + 9, "pos": [dx * 3.4, 5.2 + k * 1.3, -7], "rot": [120, 0, 200 * (1 if dx >= 0 else -1)]}, {"f": HB + 22, "pos": [dx * 5, 0.4, -8], "rot": [260, 0, 380 * (1 if dx >= 0 else -1)]}]) for dx, k in ((-0.9, 0), (0, 0), (0.9, 0), (-0.45, 1), (0.45, 1), (0.05, 2))]], sfx=[{"type": "pop_b", "at": HB}], punch=[W("with one ball")], **FAIR)
c = W("The bell rang")
S("19_bell", c, [A("pip", 0, 0, 0, "bigHappy", clips=[("armsUp", 0)], faces=[(W("and I couldn't remember", 0), "blank"), (W("our house was"), "hollowShock")])], med(0, 0, 0.9, dist=11.4), vfx=[props(*booth(-3, "WINNER!"), *BACK)], sfx=[{"type": "bell_pop", "at": 2}], **FAIR)
c = W("what color our house")
S("20_house", c, [], cam((0, 6, 14), (0, 6, -10), (0, 6, 11), (0, 6, -10), 50), vfx=[props(box((0, 4.4, -12), (14, 8.8, 8), "#b4b4b4"), box((0, 10.2, -12), (10.6, 10.6, 8.6), "#8a8a8a", rotZ=45), box((0, 4.6, -7.8), (15, 9.6, 0.3), "#b4b4b4"), box((0, 2.4, -7.5), (2.6, 4.8, 0.3), "#6a6a6a"), box((-4.4, 5, -7.5), (2.8, 2.8, 0.3), "#d8d8d8"), box((4.4, 5, -7.5), (2.8, 2.8, 0.3), "#d8d8d8"), box((0, 7.6, -7.3), (3.6, 3.4, 0.2), "#e8e8e8", text="?", textColor="#444444"))], sound="hit", set="park", lookName="PAST_GRAY")
hud("our house was", "lost", "color of our house", HUD_DANGER, 1.3)
c = W("I won at darts")
S("21_darts", c, [A("pip", -1.0, 0, 15, "grittedAngry", clips=[("castForward", 0)], faces=[(W("There went my"), "blank")])], cam((1.8, 5, 11.6), (0.4, 4.4, -1), (1.4, 4.8, 10.4), (0.4, 4.4, -1), 46), vfx=[props(*booth(-3, "DARTS", cyl((3.0, 6.2, -7.2), (1.9, 0.2), CREAM, rotX=90), cyl((3.0, 6.2, -7.1), (1.3, 0.2), RED, rotX=90), cyl((3.0, 6.2, -7.0), (0.6, 0.2), GOLDC, rotX=90), c="#3a8a5a"), *BACK)], sfx=[{"type": "click", "at": 6}], **FAIR)
hud("There went my birthday", "lost", "my birthday", HUD_DANGER, 1.2)
c = W("I won the race")
S("22_race", c, [A("pip", 0, 0, 0, "scream", clips=[("runLeaning", -4)], path=[{"u": 0, "pos": [0, -9]}, {"u": 1, "pos": [0, 0]}], faces=[(W("There went the taste"), "blank")])], cam((1.4, 4.8, 12), (0, 4, -6), (1.0, 4.6, 9.6), (0, 4, 0), 46), vfx=[fair(*[box((-6 + 0.9 * i, 7.4, -9 + 0.0), (0.9, 1.2, 0.2), "#ffffff" if i % 2 else "#15151c") for i in range(14)])], sound="whoosh", **FAIR)
hud("the taste of pizza", "lost", "taste of pizza", HUD_DANGER, 1.2)
PRIZES = [*whale(-3.2, 2, 1.0, 0.8), box((3.2, 1.2, 0.8), (1.8, 2.2, 1.4), "#ff7ad0"), box((3.2, 2.9, 0.8), (1.4, 1.2, 1.2), "#ff9ae0"), box((4.8, 0.9, 1.6), (1.3, 1.6, 1.1), "#8ad85a"), box((-5.4, 0.9, 1.4), (1.3, 1.7, 1.1), GOLDC), cyl((1.9, 0.9, 2.0), (0.6, 1.6), "#7ae8ff")]
c = W("Then it was four")
S("23_four", c, [A("pip", 0, 0, 0, "blank", clips=[("sitFloor", -10)], faces=[(W("why I was crying"), "crying")])], cam((2.4, 6.4, 13.6), (0, 3, 0), (1.6, 5, 11), (0, 2.8, 0), 46), vfx=[fair(*PRIZES)], **FAIR)
hud("four in the morning", "4:00 am", "prizes: 6", HUD_INFO, 1.6, value2="memories: ???", color2=HUD_DANGER)
c = W("and I couldn't remember why")
S("24_cry", c, [A("pip", 0, 0, 0, "crying", clips=[("sitFloor", -10)])], close(0, 0, 0.8, y=2.8, dist=8), vfx=[fair(*PRIZES)], punch=[W("crying")], **FAIR)
c = W("An old lady was sweeping")
BROOM = lambda x, z: [cyl((x, 2.8, z), (0.1, 5), "#a8743c"), box((x, 0.5, z), (1.3, 0.9, 0.5), "#e0b860")]
S("25_lady", c, [A("sweeper", 0, 0, 0, "neutralTalk", clips=[("reachForward", -8)])], med(0, 0, 0.8, dist=13), vfx=[props(*booth(-4, "RING TOSS", c="#8a4ac8"), *BROOM(-0.7, 1.7), *BACK)], **FAIR)
c = W("She didn't have any")
S("26_none", c, [A("sweeper", -2.2, 0, 30, "dotSmile"), A("pip", 2.4, 0, -30, "puppyEyes", clips=[("sitFloor", -10)])], cam((0, 5.4, 13), (0, 3.4, 0), (0, 5, 11.4), (0, 3.4, 0), 44), vfx=[fair(*BROOM(-3.6, 1.2))], **FAIR)
c = W('"You\'re very good')
S("27_problem", c, [A("sweeper", 0, 0, 0, "neutralTalk", talk=True, faces=[(W("That's the problem"), "deadpan")])], close(0, 0, -0.8), vfx=[fair()], punch=[W("problem")], sfx=[{"type": "pop_b", "word": W("problem")}], **FAIR)
c = W("I looked up at the big")
SIGN = lambda *on: props(box((0, 8.4, -8), (10.5, 7.6, 0.5), RED, text="WIN\nANYTHING", textColor=GOLDC, glow=0.45), *[cyl((-5.2 + i * 1.04, 12.5, -7.6), (0.26, 0.5), "#fff0b0", glow=1) for i in range(11)], box((-4.4, 2.4, -8), (0.7, 5, 0.7), "#5a4a8a"), box((4.4, 2.4, -8), (0.7, 5, 0.7), "#5a4a8a"), *on, *BACK)
S("28_sign", c, [A("pip", -1.2, 2, 180, "neutralTalk")], cam((3.4, 3, 14), (0, 7.4, -8), (3, 3.4, 12), (0, 7.8, -8), 54), vfx=[SIGN()], **FAIR)
c = W("The paint was peeling")
S("29_peel", c, [], cam((-2, 8.4, 9), (0, 9, -8), (-1, 9, 5), (0, 9.4, -8), 46), vfx=[SIGN(box((-1.6, 10.6, -7.6), (1.6, 0.8, 0.1), "#f0e4c8", rotZ=14, rotX=20), box((1.8, 9.9, -7.6), (1.2, 0.7, 0.1), "#f0e4c8", rotZ=-20, rotX=25), box((0.4, 11.4, -7.6), (0.9, 0.5, 0.1), "#f0e4c8", rotZ=30))], sfx=[{"type": "click", "at": 4}], **FAIR)
c = W("LOSE", 0)
S("30_lose", c, [], cam((0, 8.4, 11), (0, 8, -8), (0, 8.4, 9), (0, 8.2, -8), 50, SHAKE_HIT(0)), vfx=[props(box((0, 8.4, -8), (8.6, 7.6, 0.5), "#e8dcc0", text="LOSE\nANYTHING", textSize=0.62, textColor="#4a1f5e", glow=0.5), *BACK)], sound="hit", punch=[c], **FAIR)
c = W("So I picked up a ball")
S("31_foot", c, [A("pip", 0, 0, 0, "smug")], cam((1.4, 5, 13), (1.2, 3.8, 0), (1.4, 4.8, 11.8), (1.2, 3.8, 0), 46), vfx=[fair(box((2.7, 0.8, 2.6), (3.6, 1.6, 1.2), RED), *bottles(2.7, 1.6, 2.6)), ball((-1.0, 3.2, 1.2), (-1.0, 3.2, 1.2), 0, 1)], **FAIR)
c = W("and I missed")
S("32_miss", c, [A("pip", 0, 0, 0, "smug", clips=[("castForward", -2)])], cam((1.2, 5, 12), (0.9, 4, 0), (1.2, 4.9, 11.4), (0.9, 4, 0), 46), vfx=[fair(box((2.7, 0.8, 2.6), (3.6, 1.6, 1.2), RED), *bottles(2.7, 1.6, 2.6)), ball((-0.9, 4.4, 1.4), (-4, 8, 2), 0, 14, (-7, 3, 3))], sfx=[{"type": "pop_soft", "at": 6}], punch=[W("missed")], **FAIR)
c = W("The man stopped smiling")
S("33_stop", c, [A("buttons", 0, 0, 0, "evilGrin", faces=[(W("stopped"), "deadpan")])], close(0, 0, 0.7), vfx=[fair(), buttons(0, 0)], sfx=[{"type": "riser", "at": 0, "gain": -4}], **FAIR)
c = W("I missed again")
S("34_pop", c, [A("buttons", 0, 0, 0, "hollowShock")], cam((0.8, 3.7, 7), (0, 3.4, 0), (0.6, 3.7, 6.2), (0, 3.4, 0), 42), vfx=[fair(), buttons(0, 0, lost=1), pops(-0.6, 3.5, 1.0, max(3, fr(W("A button popped"), c)))], sfx=[{"type": "pop_b", "word": W("popped")}], punch=[W("popped")], **FAIR)
c = W("And I remembered our house")
HOUSE = [box((0, 4.4, -12), (14, 8.8, 8), "#ffd23a"), box((0, 10.2, -12), (10.6, 10.6, 8.4), "#b8483a", rotZ=45), box((0, 4.6, -7.8), (15, 9.6, 0.3), "#ffd23a"), box((0, 2.4, -7.5), (2.6, 4.8, 0.3), "#3a7ac8"), box((-4.4, 5, -7.5), (2.8, 2.8, 0.3), "#c8ecff"), box((4.4, 5, -7.5), (2.8, 2.8, 0.3), "#c8ecff")]
S("35_yellow", c, [A("pip", -2.7, 0, 10, "bigHappy", scale=[{"f": 0, "v": 0.9}]), A("teo", -0.6, 0.4, -5, "laugh", scale=kidsize)], cam((1.4, 5.6, 14), (-1, 5, -8), (1, 5.2, 11.6), (-1, 5, -8), 50), vfx=[props(*HOUSE)], sound="whoosh", sfx=[{"type": "bell_pop", "word": W("It's yellow")}], punch=[W("yellow")], set="park", lookName="DAY_BLUE")
hud("It's yellow", "back", "our house", HUD_OK, 1.1)
c = W("I threw a dart")
S("36_ceiling", c, [A("pip", 0, 0, 0, "laugh", clips=[("castUpBoth", 0)])], cam((1.8, 3.4, 10), (0, 5.4, 0), (1.4, 3.2, 9), (0, 5.8, 0), 50), vfx=[fair(), props(cyl((0, 0, 0), (0.09, 1.4), GOLDC), box((0, -0.7, 0), (0.5, 0.4, 0.06), RED), move=[{"f": 3, "pos": [0, 5.4, 0.8]}, {"f": 20, "pos": [0.6, 16, -1]}])], sfx=[{"type": "whoosh_short", "at": 3}], **FAIR)
c = W("Pop. My birthday")
S("37_june", c, [A("pip", 0, 0, 0, "bigHappy", clips=[("armsUp", 0)])], med(0, 0, -0.6, dist=11.6), vfx=[props(box((0, 0.7, 3), (4, 1.4, 2), "#ffffff"), cyl((0, 1.9, 3), (1.5, 1.0), "#ff9ac8"), cyl((0, 2.6, 3), (1.1, 0.5), "#fff4e0"), *[cyl((-0.6 + 0.4 * i, 3.1, 3), (0.06, 0.6), "#7ae8ff") for i in range(4)], *[box((-0.6 + 0.4 * i, 3.5, 3), (0.12, 0.2, 0.12), "#ffb03a", glow=1) for i in range(4)], box((0, 8.4, -2), (9, 1.8, 0.2), "#3ac8a8", text="JUNE 14", textColor="#ffffff", glow=0.4))], sound="hit", sfx=[{"type": "pop_b", "at": 0}], set="park", lookName="DAY_BLUE")
c = W("I ran the race backwards")
S("38_backwards", c, [A("pip", 0, 0, 0, "laugh", clips=[("runLeaning", -4)], path=[{"u": 0, "pos": [0, 2]}, {"u": 1, "pos": [0, -7]}])], cam((1.6, 4.8, 12), (0, 4, 0), (1.2, 4.6, 9), (0, 4, -6), 46), vfx=[fair(*[box((-6 + 0.9 * i, 7.4, -9), (0.9, 1.2, 0.2), "#ffffff" if i % 2 else "#15151c") for i in range(14)])], sfx=[{"type": "whoosh_air", "at": 0}], **FAIR)
c = W("Pop. Pizza")
S("39_pizza", c, [A("pip", 0, 0, 0, "starStruck", faces=[(W("Pizza"), "laugh")], clips=[("armsUp", W("Pizza"))])], close(0, 0, 0.7, y=4.2, dist=9.6), vfx=[props(cyl((2.6, 4.6, 1), (1.5, 0.2), "#e8b050", rotX=70), cyl((2.6, 4.62, 1.12), (1.25, 0.2), "#ffd86a", rotX=70), *[cyl((2.6 + dx, 4.6 + dy, 1.3), (0.24, 0.12), "#c8332a", rotX=70) for dx, dy in ((-0.6, 0.3), (0.5, 0.4), (0, -0.5), (0.6, -0.3), (-0.5, -0.4))]), pops(-2.4, 5.6, 0, 0), pops(2.4, 6.4, 0, 9, GOLDC)], sfx=[{"type": "pop_b", "at": 0}, {"type": "bell_pop", "word": W("Pizza")}], punch=[W("Pizza")], set="park", lookName="DAY_BLUE")
hud("Pizza", "back", "birthday + pizza", HUD_OK, 1.1)
c = W('"You\'re ruining')
S("40_ruin", c, [A("buttons", 0, 0, 0, "angryTalk", talk=True, clips=[("pointYou", 0)], faces=[(W("he said", 1, c), "grittedAngry")])], close(0, 0, 0.9), vfx=[fair(), buttons(0, 0, lost=8, only_heart=True)], **FAIR)
c = W("I've never been so proud")
S("41_proud", c, [A("pip", 0, 0, 0, "smug", clips=[("handUpQuickL", 2)])], close(0, 0, -0.8), vfx=[fair()], punch=[W("proud")], **FAIR)
RED_ = dict(FAIR, lookName="SKY_RED", look_=None)
c = W("There was one button left")
S("42_heart", c, [A("buttons", 0, 0, 0, "evilGrin")], cam((1.0, 4, 8), (0, 3.6, 0), (0.6, 3.5, 5), (0.2, 3.4, 0), 40), vfx=[fair(), buttons(0, 0, only_heart=True)], sound="hit", punch=[W("right over his heart")], **RED_)
c = W('"Last game')
TABLE = [box((0, 2.3, 0), (3.6, 0.3, 2.6), "#6a3a24"), box((0, 1.1, 0), (0.8, 2.2, 0.8), "#4a2a1a"), box((0, 0.1, 0), (2.4, 0.2, 1.8), "#4a2a1a")]
S("43_last", c, [A("buttons", 0, -2.4, 0, "smug", talk=True, clips=[("presentPlate", -4)], faces=[(W("You against"), "evilGrin")])], cam((1.6, 5, 9), (0, 3.7, -2), (1.0, 4.7, 7.4), (0, 3.8, -2), 46), vfx=[fair(*TABLE), buttons(0, -2.4, only_heart=True)], punch=[W("the boy")], **RED_)
c = W("Teo sat down")
DUEL = lambda fp, ft, cp=None, side=1: [A("pip", -2.5, 0, 90 - 35 * side, fp, clips=[("reachForward", -8)] if cp is None else cp), A("teo", 2.4, 0, -90 + 35 * side, ft, scale=[{"f": 0, "v": 0.82}], clips=[("reachForward", -8)])]
S("44_sit", c, DUEL("worried", "grittedAngry"), cam((0, 5.8, 14.6), (0, 3.4, 0), (0, 5.2, 13), (0, 3.4, 0), 48), vfx=[fair(*TABLE)], sound="whoosh", **RED_)
c = W("He has arms like noodles")
S("45_noodles", c, [A("teo", 0, 0, 0, "grittedAngry", scale=kidsize, clips=[("armsUp", 0)])], close(0, 0, 0.6, y=3.2, dist=9), sfx=[{"type": "pop_soft", "at": 3}], punch=[W("noodles")], **STREET)
c = W("And I had to lose")
S("46_forreal", c, [A("pip", 0, 0, 0, "nervous", faces=[(W("for real"), "worried")])], close(0, 0, -0.7, push=0.14), vfx=[fair()], sfx=[{"type": "riser_burst", "at": 0, "gain": -5}], **RED_)
c = W("So I looked at my little")
S("47_letgo", c, DUEL("puppyEyes", "grittedAngry"), cam((-0.6, 5, 9.4), (-1.4, 3.8, 0), (-0.8, 4.7, 7.8), (-1.7, 3.9, 0), 42), vfx=[fair(*TABLE)], **RED_)
c = W("Bang.")
S("48_bang", c, DUEL("dizzy", "scream"), cam((0, 5.4, 13.4), (0, 3.2, 0), (0, 5.2, 12.4), (0, 3.2, 0), 48, SHAKE_HIT(0)), vfx=[fair(*TABLE), pops(0, 2.8, 0.4, 0, "#ffffff")], sound="hit", punch=[c], **RED_)
c = W("The last button popped")
S("49_lastpop", c, [A("buttons", 0, 0, 0, "hollowShock", faces=[(W("popped", 1), "scream")])], cam((0.6, 3.9, 7.4), (0, 3.6, 0), (0.5, 3.9, 6.6), (0, 3.6, 0), 42, SHAKE_HIT(4)), vfx=[fair(), pops(0.45, 3.2, 1.0, 4, "#4a9aff")], sound="hit", sfx=[{"type": "pop_b", "at": 4}], punch=[W("popped", 1)], **RED_)
c = W("The sun came up")
S("50_sun", c, [], cam((-6, 5, 18), (3, 10, -40), (-4, 5, 16), (3, 11, -40), 54), vfx=[fair(), {"type": "flash", "at": 0, "dur": 18, "color": "#fff0c8", "peak": 0.8}], sfx=[{"type": "crowd_cheer", "at": 0, "gain": -10}], **SUNUP)
c = W("And the whole carnival folded")
S("51_fold", c, [], cam((0, 6, 20), (0, 7, -20), (0, 5.6, 17), (0, 4, -20), 52, RUMBLE(20, 60)),
  vfx=[props(*tent(0, 0, r, 7, q), move=[{"f": 0, "pos": [x, 0, z]}, {"f": 34 + 12 * i, "pos": [x, 0, z]}, {"f": 58 + 12 * i, "pos": [x * 0.4, -14, z], "rot": [30, 80, 50]}]) for i, (x, z, r, q) in enumerate(((-13, -18, 6, RED), (13, -20, 7, "#3a5ac8"), (0, -26, 7.4, RED)))] + [props(*wheel(0, 0, 0, 13), move=[{"f": 0, "pos": [6, 18, -52]}, {"f": 30, "pos": [6, 18, -52]}, {"f": 80, "pos": [2, -22, -52], "rot": [0, 160, 90]}])], sound="whoosh", punch=[W("inside")], **SUNUP)
c = W("Teo blinked")
S("52_blink", c, [A("teo", 0, 0, 0, "blank", talk=True, scale=kidsize, faces=[(W("Did you just"), "angryFrown"), (W("let me win"), "puppyEyes")])], close(0, 0, 0.6, y=3.0, dist=8), punch=[W("let me win")], **SUNUP)
c = W('"No," I said')
S("53_no", c, [A("pip", 0, 0, 0, "crying", talk=True, faces=[(W("You're getting really"), "smug")])], close(0, 0, -0.7), **SUNUP)
c = W("We walked home")
S("54_home", c, [A("pip", -1.5, -6, None, "bigHappy", clips=[("walk", -4)], path=[{"u": 0, "pos": [-1.5, -10]}, {"u": 1, "pos": [-1.5, -3]}]), A("teo", 1.4, -6, None, "laugh", scale=kidsize, clips=[("walk", -4)], path=[{"u": 0, "pos": [1.4, -10]}, {"u": 1, "pos": [1.4, -3]}])], cam((1, 5.4, 11), (0, 3.6, -8), (0.6, 5, 9.6), (0, 3.6, -3), 46), **STREET)
c = W("My neighbor was out")
S("55_porch", c, [A("neighbor", 0, 0, 0, "happyArcs", clips=[("wave", 0)])], med(0, 0, 0.8, dist=11.6), sfx=[{"type": "whoosh_air", "word": W("whistling", 1)}], punch=[W("whistling", 1)], **STREET)
c = W("Now I practice")
S("56_practice", c, [A("pip", -2.0, 0, 20, "grittedAngry", clips=[("castForward", 2)]), A("teo", 2.8, -0.6, -25, "laugh", scale=kidsize)], cam((0.4, 5.2, 13), (0, 3.9, 0), (0.4, 5, 11.4), (0, 3.9, 0), 46), vfx=[props(box((0.4, 0.6, 3.4), (3, 1.2, 1), "#a8743c"), *bottles(0.4, 1.2, 3.4)), ball((-1.4, 4.6, 1.4), (-4, 7, 4), 4, 20, (-6, 1, 6))], sfx=[{"type": "pop_soft", "at": 14}], set="park", lookName="DAY_BLUE")
c = W("The carnival comes back")
S("57_losing", c, [A("pip", 0, 0, 0, "smug", faces=[(W("so good at losing"), "evilGrin")])], close(0, 0, 0.8, push=0.14), punch=[W("losing")], sfx=[{"type": "bell_pop", "word": W("losing")}], set="park", lookName="DAY_BLUE")

# 22/12: the story opens on the problem already happening (LOTE.md, "Los 4 cambios"); these shots go first
S("a0_brother", 0, [A("teo", 0, 0, 0, "awkward", talk=True, scale=kidsize)], close(0, 0, 0.5, y=3.0, dist=7.4, push=0.12), vfx=[fair()], sfx=[{"type": "riser_fear", "at": 0, "gain": -10}], punch=[W("who you are")], **FAIR)
S("a1_joking", W("He isn't joking"), [A("pip", 0, 0, 0, "hollowShock")], close(0, 0, 0.8, push=0.16), vfx=[fair()], sound="hit", punch=[W("He isn't joking")], **FAIR)
shots[:0] = shots[-2:]
del shots[-2:]

finish("losing-carnival", names=["Teo"], keys=["Never win", "how to whistle", "her first name", "never on the sign", "Are you lost too", "until sunrise", "our house was", "taste of pizza", "That's the problem", "LOSE", "It's yellow", "is in June", "arms like noodles", "Bang", "Did you just let me win", "so good at losing"])
