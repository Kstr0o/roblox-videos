"""Builds story.json for "giant-rocks" (22/12 batch): the giant was never throwing rocks at the town, he was building it a wall."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
G = 5.2                                                          # the giant: 5.2 times a person (about 27 studs)
big = [{"f": 0, "v": G}]
FAR = {"focus": [0, 6, -24], "extent": 110}
FIELD = dict(set="beach", lookName="DAY_BLUE", setParams={"tower": False, "umbrellas": [], "sand": "#7fb458", "sea": "#7fb458"}, shadow=FAR)
NEAR = dict(FIELD, shadow={"focus": [0, 2, -6], "extent": 50})
TOWN = dict(set="suburbStreet", lookName="DAY_BLUE", setParams={"walls": ["#f0d0a0", "#b8d8d0", "#f0b8a0", "#d8c8e8"], "roofs": ["#c85a3a", "#8a4a3a", "#4a6a7a"]}, shadow={"focus": [0, 0, -10], "extent": 60})
RED_ = dict(FIELD, lookName="SKY_RED")
REDN = dict(NEAR, lookName="SKY_RED")
WET = dict(FIELD, lookName="RAIN_OVERCAST", look_=look(sky=("#5a6a84", "#9aa8b8"), hemi=1.7, keyI=1.5, bloom=0.35, tint=(0.96, 1.0, 1.06), hemiSky="#b8c8dc", keyColor="#e8f0ff", fog="#8a98ac", density=0.004, haze="#9aa8b8", ground="#5a6a5a"))
EVE = dict(FIELD, lookName="GOLDEN_HOUR")
EVEN = dict(NEAR, lookName="GOLDEN_HOUR")


def rock(s=1.0, seed=1):
    """one of the giant's rocks around the origin (about 8 s across, resting on y = 0)"""
    r = random.Random(seed)
    out = [box((0, 3.4 * s, 0), (7.4 * s, 6.8 * s, 6.6 * s), "#8f8b86", rotY=r.randint(-12, 12))]
    for _ in range(6):
        out.append(box((r.uniform(-2.6, 2.6) * s, r.uniform(1.4, 6) * s, r.uniform(-2.2, 2.2) * s), (r.uniform(3.4, 5.4) * s, r.uniform(2.4, 4.4) * s, r.uniform(3.4, 5.4) * s),
                       r.choice(["#7d7a76", "#a09b94", "#868079"]), rotX=r.randint(-20, 20), rotY=r.randint(0, 90), rotZ=r.randint(-20, 20)))
    return out


shift = lambda items, x, y, z: [dict(i, pos=[i["pos"][0] + x, i["pos"][1] + y, i["pos"][2] + z]) for i in items]


def wall(gap=True, z=-26, n=9, s=1.0):
    """the thirty rocks seen as a row across the picture, with one gap in the middle"""
    return [q for i in range(-n // 2 + 1, n // 2 + 1) if not (gap and i == 0) for q in shift(rock(s * (1 + 0.08 * (i % 3)), i + 20)[:4], i * 8.2 * s, 0, z)]


def house(x, z, c="#f0d0a0", roof="#c85a3a", s=1.0):
    return [box((x, 3.5 * s, z), (9 * s, 7 * s, 8 * s), c), box((x, 8 * s, z), (7 * s, 7 * s, 8.6 * s), roof, rotZ=45), box((x, 3.6 * s, z + 4 * s), (9.4 * s, 7.4 * s, 0.3), c), box((x, 2 * s, z + 4.3 * s), (2 * s, 4 * s, 0.2), "#6a3a2a"),
            box((x - 3 * s, 4 * s, z + 4.3 * s), (1.8 * s, 1.8 * s, 0.2), "#bfe6ff"), box((x + 3 * s, 4 * s, z + 4.3 * s), (1.8 * s, 1.8 * s, 0.2), "#bfe6ff")]


def mountain(crack=0.0, z=-95, water=True):
    """the mountain with the lake held up behind it; `crack` 0 to 1 opens the split and lets water out"""
    out = [cyl((-34, 20, z), (6, 46, 34), "#7a8078"), cyl((36, 22, z), (6, 50, 36), "#6e756e"), cyl((-34, 40, z), (3, 8, 8.5), "#f4f6f8"), cyl((36, 44, z), (3, 8, 9), "#f4f6f8"), box((0, 13, z), (50, 30, 14), "#737a72")]
    if crack:
        out += [box((dx, 24 - i * 5.4, z + 7.3), (1.0 + 2.4 * crack, 7, 0.5), "#7ad0ff", rotZ=(-22 if i % 2 else 22), glow=0.5) for i, dx in enumerate((0.4, -0.8, 0.6, -0.5))]
        out += [box((0, 5 * crack, z + 10), (5 + 9 * crack, 10 * crack, 4), "#4aa8e0", glow=0.2)]
    return out


def cannon(x, z, yaw=0):
    return [cyl((x, 3.4, z - 1.4), (1.25, 7.6), "#2c2f38", rotX=-62), cyl((x, 5.0, z - 4.6), (1.5, 0.7), "#e8b84a", rotX=-62), *[cyl((x + sx * 1.9, 1.7, z + 0.4), (1.7, 0.5), "#8a5230", rotZ=90) for sx in (-1, 1)], box((x, 1.7, z + 0.6), (3.2, 0.7, 4), "#6a3e24")]


def fly(s, f0, f1, a, b, top, seed=3, spin=(120, 40, 60)):
    """a thrown rock: an arc in four straight pieces"""
    m = []
    for k in range(5):
        u = k / 4
        m.append({"f": round(f0 + (f1 - f0) * u), "pos": [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + top * 4 * u * (1 - u) + 3.4 * s, a[2] + (b[2] - a[2]) * u], "rot": [q * u for q in spin]})
    return props(*shift(rock(s, seed), 0, -3.4 * s, 0), move=m)


dust = lambda x, z, at=0, s=9: {"type": "burst", "pos": [x, 1, z], "color": "#e8dcc0", "at": at, "count": 40, "size": 1.6, "speed": 0.7, "core": s, "light": 10, "ringSize": 12, "gain": 1.0}
crowd = lambda mood="cheer", n=40, area=(-14, -12, 14, -5), facing=0: [{"palette": "water", "count": n, "area": list(area), "facing": facing, "cheer": 1 if mood == "cheer" else 0, "mood": mood, "seed": 6}]
giant = lambda x, z, yaw=0, face="neutralTalk", **kw: A("giant", x, z, yaw, face, scale=big, contactShadow=0.4, **kw)
gcam = lambda x, z, side=8, up=14, dist=44, y=17, fov=48, shake=None, push=0.12: cam((x + side, up, z + dist), (x, y, z), (x + side * 0.7, up, z + dist * (1 - push)), (x, y, z), fov, shake)   # from low down, all of him
gface = lambda x, z, side=4, dist=30, y=21.5, fov=36, shake=None: cam((x + side, y - 5, z + dist), (x, y, z), (x + side * 0.6, y - 4, z + dist * 0.86), (x, y, z), fov, shake)

# ================================================================== shots
S("00_giant", "Once a year", [giant(0, -46, 0, "deadpan", clips=[("armsUp", -8)])], {"fov": 52, "keys": [{"f": 0, "pos": [6, 44, 34], "target": [0, 4, -40]}, {"f": 34, "pos": [4, 10, 12], "target": [0, 17, -46]}, {"u": 1, "pos": [3, 9, 8], "target": [0, 18, -46]}]},
  vfx=[props(*shift(rock(1.5, 3), 0, 27, -44), *house(-9, -6), *house(9, -10, "#b8d8d0", "#8a4a3a"))], sound="whoosh", **FIELD)
c = W("throws a rock at our town")
S("01_throw", c, [], cam((3, 5, 16), (0, 12, -20), (2, 5, 14), (0, 8, -20), 54, SHAKE_HIT(max(14, fr(W("and he has never"), c) - 4))), vfx=[props(*house(-8, -8), *house(9, -12, "#b8d8d0", "#8a4a3a")), fly(1.2, 0, max(14, fr(W("and he has never"), c) - 4), (0, 40, -70), (0, 0, -24), 6), dust(0, -22, max(14, fr(W("and he has never"), c) - 4))], sfx=[{"type": "whoosh_air", "at": 0}], **FIELD)
c = W("and he has never missed")
S("02_never", c, [A("pip", 0, 0, 0, "deadpan", faces=[(W("never missed"), "worried")])], close(0, 0, 0.8), vfx=[props(*rock(0.9, 3), move=[{"f": 0, "pos": [2, 0, -14]}])], sound="hit", punch=[W("never missed")], **NEAR)
c = W("It lands on the north")
S("03_north", c, [], cam((-6, 16, 16), (0, 2, -22), (-3, 14, 13), (0, 2, -24), 52), vfx=[props(*house(-9, -8), *house(0, -8, "#b8d8d0", "#8a4a3a"), *house(9, -8, "#f0b8a0"), *wall(True, -26, 5), box((0, 6.4, 1), (0.4, 9, 0.4), "#6a4a30"), box((0, 10, 1.2), (6.4, 2.4, 0.3), "#3a7a4a", text="NORTH SIDE", textColor="#ffffff", glow=0.3))], **FIELD)
hud("right at noon", "every year", "12:00", HUD_INFO, 1.3)
c = W("and every plate")
S("04_plates", c, [], cam((1.4, 5.4, 6), (0, 3.6, 0), (1.0, 5, 5), (0, 3.6, 0), 46, SHAKE_HIT(3)), vfx=[props(box((0, 2.6, 0), (8, 0.3, 4), "#c08a54"), box((0, 1.2, 0), (6.4, 2.4, 0.4), "#8a5a34")), *[props(cyl((0, 0, 0), (0.75, 0.12), "#ffffff"), cyl((0, 0.07, 0), (0.5, 0.06), q), move=[{"f": 3, "pos": [x, 2.85, z]}, {"f": 9, "pos": [x, 4.4 + i * 0.3, z], "rot": [30, 0, 24]}, {"f": 16, "pos": [x, 2.85, z]}, {"f": 20, "pos": [x, 3.3, z], "rot": [-14, 0, 10]}, {"f": 25, "pos": [x, 2.85, z]}]) for i, (x, z, q) in enumerate(((-1.5, 0.3, "#4a8ad8"), (0.3, 0.9, "#e05a4a"), (1.7, 0.1, "#5ab06a"), (-0.2, -0.8, "#e8b84a")))]], sound="hit", sfx=[{"type": "pop_b", "at": 9}], punch=[W("jumps")], set="kitchen", lookName="INTERIOR_BRIGHT", setParams={"chairs": [], "table": None})
c = W("Then he walks back")
S("05_back", c, [giant(0, -46, 180, "deadpan", clips=[("walk", -4)], path=[{"u": 0, "pos": [0, -40]}, {"u": 1, "pos": [4, -66]}])], cam((5, 7, 10), (0, 14, -46), (4, 7, 9), (2, 14, -60), 50), vfx=[props(*mountain(), *house(-10, -8))], **FIELD)
c = W("There are thirty rocks")
S("06_thirty", c, [], cam((-22, 9, -8), (4, 3, -26), (10, 9, -4), (14, 3, -26), 52), vfx=[props(*wall(False, -26, 11))], sound="whoosh", punch=[W("thirty")], **FIELD)
hud("thirty rocks", "rocks", "30", HUD_INFO, 1.4)
c = W("The mayor says")
S("07_mayor", c, [A("mayor", 0, 0, 0, "smug", talk=True, clips=[("shrugOut", W("terrible aim"))], faces=[(W("terrible aim"), "laugh")])], med(0, 0, 0.7, dist=11.4), vfx=[props(*rock(0.9, 5), move=[{"f": 0, "pos": [-5, 0, -15]}])], punch=[W("terrible aim")], sfx=[{"type": "pop_soft", "word": W("terrible aim")}], **NEAR)
c = W("My house is the last")
S("08_house", c, [A("pip", 0, 0, 0, "neutralTalk")], cam((1.6, 6, 15), (0, 4.6, -4), (1.2, 5.4, 13), (0, 4.6, -4), 50), vfx=[props(*house(0, -10, "#b8d8d0", "#8a4a3a"), *shift(rock(1, 4), 12, 0, -24), *shift(rock(1, 7), -12, 0, -24))], **NEAR)
c = W("Last year's rock")
S("09_shed", c, [A("dad", 0, 0, 200, "crying", clips=[("sadSlump", -8)])], cam((3, 7, 13), (0, 3, -6), (2, 6, 11), (0, 3, -6), 50), vfx=[props(*shift(rock(1.0, 8), 0, 0.6, -11), *[box((-6 + i * 1.7, 0.4 + (i % 3) * 0.3, -6 + (i * 5 % 4)), (3.2, 0.25, 0.7), ["#b8743a", "#a0622e"][i % 2], rotY=i * 37, rotZ=(i * 23 % 40) - 20) for i in range(9)])], sound="hit", punch=[W("our shed")], **NEAR)
c = W("My dad's boat")
S("10_boat", c, [A("dad", 0, 0, 0, "crying")], close(0, 0, 0.8), vfx=[props(box((0, 2.6, 1.7), (2.2, 0.16, 0.5), "#3a8ad0", text="LUCKY", textColor="#ffffff", rotZ=8), *shift(rock(1.0, 8), 0, 0, -14))], **NEAR)
c = W("So this year the town")
S("11_cannon", c, [], cam((6, 4, 10), (0, 3.6, -1), (4, 3, 8), (0, 4, -2), 50), vfx=[props(*cannon(0, 0), *house(-10, -16), *house(10, -18, "#f0b8a0"))], sound="whoosh", punch=[W("a cannon")], sfx=[{"type": "bell_pop", "word": W("a cannon")}], **NEAR)
c = W("Everybody cheered")
S("12_cheer", c, [A("pip", 0, 0, 0, "laugh", clips=[("jumpJoy", 0)])], cam((0.6, 5.4, 12), (0, 4, -1), (0.4, 5, 10.6), (0, 4, -1), 48), vfx=[props(*house(-12, -22), *house(10, -24, "#b8d8d0"))], crowds=crowd("cheer", 40, (-12, -14, 12, -3)), sfx=[{"type": "crowd_cheer", "at": 0, "gain": -6}], punch=[W("the loudest")], **NEAR)
c = W("I noticed two weird")
S("13_weird", c, [A("pip", 0, 0, 0, "deadpan", faces=[(W("but nobody listens"), "angryFrown")])], close(0, 0, -0.8), **NEAR)
c = W("Before he throws")
S("14_sky", c, [giant(0, -46, 0, "worried", look=[0, 0.05])], gface(0, -46), vfx=[props(*mountain(0, -110))], sfx=[{"type": "riser", "at": 0, "gain": -8}], **FIELD)
hud("looks up at the sky", "weird thing 1", "looks at the sky", HUD_INFO, 1.4)
c = W("And his feet are always")
S("15_feet", c, [A("pip", 1.0, -19, 200, "worried"), giant(0, -30, 0, "neutralTalk")], cam((7, 5, 2), (0, 2.6, -28), (5, 4.4, -1), (0, 2.6, -28), 44), vfx=[props(cyl((0, 0.12, -27), (11, 0.12), "#5ab4e0"), cyl((4, 0.14, -20), (3.4, 0.12), "#5ab4e0"), *[box((-5 + i * 1.6, 1 + (i * 7 % 5), -22.6), (0.3, 0.8, 0.3), "#8ad8ff", glow=0.4) for i in range(7)])], punch=[W("wet")], sfx=[{"type": "pop_b", "word": W("wet")}], **FIELD)
hud("always wet", "weird thing 2", "wet feet", HUD_INFO, 1.2)
c = W("At noon, the ground")
S("16_noon", c, [A("pip", 0, 0, 0, "hollowShock")], close(0, 0, 0.6, shake=RUMBLE(0, 50)), vfx=[props(*house(-12, -22))], sfx=[{"type": "riser_fear", "at": 0, "gain": -6}], **NEAR)
c = W("The giant came over")
S("17_comes", c, [giant(0, -60, 0, "deadpan", clips=[("armsUp", -8)], path=[{"u": 0, "pos": [0, -78]}, {"u": 1, "pos": [0, -50]}])], cam((5, 5, 10), (0, 18, -70), (4, 5, 8), (0, 19, -50), 52, RUMBLE(0, 60)), vfx=[dict(props(*shift(rock(1.9, 11), 0, 27, -58)), follow=0, lag=0), props(*house(-11, -10), *house(12, -14, "#f0b8a0"))], sound="hit", punch=[W("biggest rock")], **FIELD)
c = W("And the cannon fired")
S("18_fire", c, [], cam((5, 3, 12), (0, 5, -4), (4.4, 2.8, 11), (0, 6, -5), 54, SHAKE_HIT(4)), vfx=[props(*cannon(0, 0)), {"type": "burst", "pos": [0, 6.4, -6.2], "color": "#ffb04a", "at": 4, "count": 40, "size": 1.1, "core": 12, "light": 40}, props(cyl((0, 0, 0), (0.8, 1.4), "#1c1c22"), box((0, 0, 0), (1.2, 1.2, 1.2), "#1c1c22", rotX=45), move=[{"f": 4, "pos": [0, 6, -6]}, {"f": 14, "pos": [0, 22, -50]}])], sound="hit", punch=[W("fired")], **FIELD)
c = W("It hit him in the arm")
S("19_arm", c, [giant(0, -46, 0, "hollowShock")], gface(0, -46, y=20, fov=42, shake=SHAKE_HIT(3)), vfx=[{"type": "burst", "pos": [8, 16, -42], "color": "#ffcf7a", "at": 3, "count": 40, "size": 1.8, "core": 16, "light": 40, "ringSize": 12}], sound="hit", punch=[W("the arm")], **FIELD)
c = W("He dropped the rock")
S("20_drop", c, [giant(0, -46, 0, "worried")], gcam(0, -46, shake=SHAKE_HIT(16)), vfx=[props(*rock(1.8, 11), move=[{"f": 0, "pos": [0, 26, -36]}, {"f": 16, "pos": [2, 0, -26], "rot": [30, 20, 40]}]), dust(2, -24, 16, 14)], sfx=[{"type": "pop_b", "at": 16}], **FIELD)
c = W("He sat down")
S("21_sat", c, [giant(0, -46, 0, "crying", clips=[("sitFloor", -8), ("cryHands", W("He was crying"))])], cam((8, 9, -4), (0, 11, -46), (6, 9, -9), (0, 13, -46), 50), vfx=[props(*house(-13, -20, s=0.9))], sound="hit", sfx=[{"type": "riser_fear", "at": 0, "gain": -12}], punch=[W("crying")], **FIELD)
c = W("Then everybody started")
S("22_dance", c, [A("mayor", 0, -1, 0, "laugh", clips=[("danceLoop", 0)])], cam((0.8, 5.6, 13), (0, 4, -2), (0.4, 5.2, 11.4), (0, 4, -2), 48), crowds=crowd("cheer", 40, (-12, -15, 12, -4)), vfx=[props(*house(-12, -24), *house(11, -24, "#b8d8d0"))], sfx=[{"type": "crowd_cheer", "at": 0, "gain": -6}], **NEAR)
c = W("But I was looking")
S("23_look", c, [A("pip", 0, 0, 0, "deadpan", faces=[(W("his feet", 1), "hollowShock")])], close(0, 0, 0.8, push=0.12), **NEAR)
FISH = lambda x, y, z, q="#ff8a3a", r=0: [box((x, y, z), (1.5, 0.7, 0.5), q, rotZ=r), box((x - 0.95, y, z), (0.6, 0.9, 0.3), q, rotZ=45 + r), box((x + 0.45, y + 0.1, z + 0.27), (0.18, 0.18, 0.05), "#101018")]
c = W("There were fish")
S("24_fish", c, [A("pip", -0.5, -24, 25, "hollowShock"), giant(0, -30, 0, "crying")], cam((3.4, 4.6, -10), (1.3, 2.6, -25), (3, 4.2, -11.5), (1.4, 2.5, -25), 40), vfx=[props(cyl((0, 0.12, -26), (10, 0.12), "#5ab4e0"), *FISH(1.2, 1.2, -22.8, "#4ad0c0", 14), *FISH(3.6, 0.9, -23.0, "#ffd04a", -10))], sound="hit", sfx=[{"type": "pop_soft", "at": 3}], punch=[W("fish")], **FIELD)
c = W("So I did something")
S("25_stupid", c, [A("pip", 0, 0, 180, "scream", clips=[("runLeaning", -4)], path=[{"u": 0, "pos": [0, 4]}, {"u": 1, "pos": [0, -8]}]), giant(0, -46, 0, "crying", clips=[("sitFloor", -8)])], cam((3, 5, 16), (0, 8, -30), (2, 4.6, 12), (0, 10, -40), 54), sound="whoosh", **FIELD)


def on_body(phrase, y, z, id, face):
    """Pip on the giant: the giant is the background (a wall of fur or skin), Pip stands at the camera's level"""
    q = W(phrase)
    S(id, q, [A("pip", 0, 0, 15, face, clips=[("armsUp", -8)])], cam((1.4, 4.2, 9), (0, 4.4, 0), (1.0, 4.4, 8), (0, 4.8, 0), 46), vfx=[props(*y)], sfx=[{"type": z, "at": 0}], **NEAR)
FUR = [box((0, 8, -1.6), (30, 22, 0.8), "#7a5a3e"), *[box((-12 + (i * 47 % 240) / 10, (i * 31 % 170) / 10, -1.0), (1.8, 2.6, 0.5), "#a88458", rotZ=(i * 17 % 50) - 25) for i in range(34)]]
on_body("and I climbed up", FUR[:20], "whoosh_short", "26_climb", "grittedAngry")
on_body("His knee", [box((0, 1.2, -4), (14, 6, 7), "#5a4634"), box((0, 12, -9), (24, 20, 1), "#7a5a3e")], "pop_soft", "27_knee", "grittedAngry")
on_body("His belt", FUR + [box((0, 4.4, -0.9), (30, 2.6, 0.9), "#4a2e1c"), box((3.4, 4.4, -0.3), (3.4, 3.4, 0.5), "#e8b84a")], "pop_b", "28_belt", "grittedAngry")
c = W("His shoulder")
S("29_shoulder", c, [A("pip", 0, 0, 0, "bigHappy", faces=[(W("He just pointed"), "hollowShock")])], cam((1.4, 5.2, 11), (0, 4.4, 0), (1.0, 5, 9.6), (0, 4.4, 0), 48), vfx=[props(box((-2, -0.1, 0), (14, 1.4, 8), "#7a5a3e"), box((-8.4, 6, -1), (7, 11, 9), "#9ab88a"), box((-6.2, 9, -1), (3, 9, 9.6), "#4a6a3a"))], sfx=[{"type": "bell_pop", "at": 2}], **NEAR)
c = W("He just pointed")
S("30_pointed", c, [giant(0, -46, 0, "puppyEyes", clips=[("sitFloor", -8), ("pointSide", 0)])], cam((6, 10, -4), (0, 12, -46), (5, 10, -8), (0, 13, -46), 52), vfx=[props(*mountain(0, -110))], sfx=[{"type": "whoosh_air", "at": 0}], **FIELD)
c = W("There was a lake")
LAKE = [box((0, 30, -150), (150, 0.6, 90), "#16283e"), *[box((-40 + (i * 37 % 80), 30.4, -112 - (i * 13 % 70)), (12, 0.1, 0.8), "#4a7a9a") for i in range(16)]]
S("31_lake", c, [], cam((4, 40, -10), (0, 27, -110), (2, 58, -24), (0, 26, -128), 54), vfx=[props(*mountain(0.3), *LAKE)], sound="hit", punch=[W("huge")], **WET)
c = W("and it was higher")
S("32_higher", c, [], cam((-4, 7, 18), (0, 12, -60), (-3, 6.4, 15), (0, 15, -60), 54), vfx=[props(*house(-8, -10), *house(8, -13, "#f0b8a0"), *mountain(0.35), *LAKE, box((0, 30.6, -86), (60, 1, 0.6), "#8ad8ff", glow=0.6))], sfx=[{"type": "riser", "at": 0, "gain": -5}], **WET)
hud("higher than our roofs", "lake level", "30 m above town", HUD_DANGER, 1.6)
c = W("And the mountain had a crack")
S("33_crack", c, [], cam((3, 12, -40), (0, 14, -88), (2, 12, -50), (0, 15, -88), 46), vfx=[props(*mountain(0.45), *LAKE)], sfx=[{"type": "click", "at": 2}, {"type": "whoosh_air", "word": W("with water")}], punch=[W("a crack")], **WET)
c = W("I looked down")
S("34_down", c, [A("pip", 0, 0, 0, "worried", look=[0, -0.05])], close(0, 0, -0.7), **WET)
c = W("From the ground")
S("35_ground", c, [], cam((-8, 4, -8), (0, 4, -26), (-5, 4, -10), (2, 4, -26), 50), vfx=[props(*wall(True, -26, 7))], **FIELD)
c = W("From up there")
S("36_wall", c, [], cam((0, 20, 6), (0, 0, -30), (0, 50, 18), (0, 0, -26), 54), vfx=[props(*wall(True, -26, 11), *house(-14, -8, s=0.8), *house(-4, -6, "#b8d8d0", "#8a4a3a", 0.8), *house(8, -8, "#f0b8a0", s=0.8), *house(0, 8, "#d8c8e8", s=0.8), *house(14, 4, s=0.8))], sound="hit", punch=[W("a wall")], sfx=[{"type": "riser_burst", "at": 0, "gain": -6}], **FIELD)
hud("they were a wall", "not rocks", "A WALL", HUD_OK, 1.6)
c = W("He was the only one")
S("37_only", c, [giant(0, -46, 0, "puppyEyes")], gface(0, -46), vfx=[props(*mountain(0.3, -110))], **EVE)
c = W("And there was one gap")
S("38_gap", c, [], cam((2, 22, -2), (0, 1, -26), (0, 16, -6), (0, 1, -26), 48), vfx=[props(*wall(True, -26, 5), box((0, 0.2, -26), (6.5, 0.2, 6.5), "#ff3a2a", glow=0.6))], sfx=[{"type": "riser", "at": 0, "gain": -5}], punch=[W("one gap")], **EVE)
c = W("It was right behind")
S("39_behind", c, [], cam((3, 7, 14), (0, 4, -14), (2, 6, 11), (0, 4, -14), 52), vfx=[props(*house(0, -10, "#b8d8d0", "#8a4a3a"), *wall(True, -26, 5))], sound="hit", punch=[W("my house")], **EVE)
c = W('"HE\'S NOT THROWING')
S("40_scream", c, [A("pip", 0, 0, 0, "scream", talk=True, clips=[("armsUp", 0)])], close(0, 0, 0.7, push=0.16, shake=SHAKE_HIT(2)), punch=[W("AT US")], **REDN)
c = W("And the mountain cracked")
S("41_cracked", c, [], cam((3, 8, -20), (0, 14, -88), (2, 8, -26), (0, 12, -88), 50, RUMBLE(0, 60)), vfx=[props(*mountain(1.0), *LAKE), *[props(*rock(0.5, i), move=[{"f": 0, "pos": [-8 + 6 * i, 26, -84]}, {"f": 30, "pos": [-12 + 8 * i, 0, -74], "rot": [160, 40, 120]}]) for i in range(4)]], sound="hit", sfx=[{"type": "thunder", "at": 0}], punch=[W("cracked", 0, c)], **RED_)
c = W("The giant tried to lift")
S("42_lift", c, [giant(0, -46, 0, "grittedAngry", clips=[("reachForward", -8)], faces=[(W("His arm wouldn't"), "crying")])], gcam(0, -46), vfx=[props(*shift(rock(1.7, 11), 0, 0, -30))], sfx=[{"type": "riser", "at": 0, "gain": -4}], **RED_)
PUSH = lambda *who: [A(ch, x, z, yaw, f, clips=[("reachForward", -8)]) for ch, x, z, yaw, f in who]
BIGR = [box((0, 6, -5.4), (22, 14, 6), "#8f8b86"), *[box((-8 + (i * 43 % 160) / 10, 1 + (i * 29 % 110) / 10, -2.3), (4.4, 3.4, 1.4), ["#7d7a76", "#a09b94", "#868079"][i % 3], rotZ=(i * 31 % 40) - 20) for i in range(14)]]
c = W("So I put my hands")
S("43_hands", c, PUSH(("pip", 0, 0.4, 140, "grittedAngry")), cam((5.6, 5, 7), (0, 4, -1), (4.8, 4.8, 6), (0, 4, -1), 48), vfx=[props(*BIGR)], sfx=[{"type": "pop_soft", "at": 4}], **REDN)
c = W("It was the dumbest")
S("44_dumbest", c, [A("pip", 0, 0, 0, "grittedAngry", clips=[("armsUp", -8)])], cam((3, 3, 24), (0, 8, -6), (2, 3, 21), (0, 8, -6), 52), vfx=[props(*shift(rock(2.3, 11), 0, 0, -11))], punch=[W("dumbest")], **REDN)
c = W("Then my dad put")
S("45_dad", c, PUSH(("dad", 1.4, 0.4, 145, "grittedAngry"), ("pip", -1.6, 0.4, 145, "hollowShock")), cam((5.4, 5, 9), (0, 4, -1), (4.6, 4.8, 8), (0, 4, -1), 50), vfx=[props(*BIGR)], sound="hit", **REDN)
c = W("Then the baker")
S("46_baker", c, PUSH(("bakerg", 0.6, 0.4, 140, "grittedAngry")), cam((5, 5, 7.4), (0.4, 4, -1), (4.4, 4.8, 6.8), (0.4, 4, -1), 46), vfx=[props(*BIGR)], sfx=[{"type": "pop_b", "at": 0}], **REDN)
c = W("Then four hundred people")
S("47_everyone", c, [], cam((6, 10, 16), (0, 4, -8), (4, 9, 13), (0, 4, -8), 54), vfx=[props(*shift(rock(2.6, 11), 0, 0, -20))], crowds=[{"palette": "water", "count": 70, "area": [-13, -9, 13, 3], "facing": 180, "cheer": 0.3, "mood": "cheer", "seed": 8}], sound="hit", punch=[W("four hundred people")], **REDN)
c = W("Then the mayor, crying")
S("48_mayor", c, PUSH(("mayor", 0.4, 0.6, 60, "crying")), close(0.4, 0.6, 1.4, dist=9.4), vfx=[props(*BIGR)], sfx=[{"type": "pop_soft", "at": 2}], punch=[W("good suit")], **REDN)
c = W("The giant leaned")
S("49_lean", c, [giant(0, -36, 40, "grittedAngry", clips=[("reachForward", -8)], path=[{"u": 0, "pos": [-4, -40]}, {"u": 1, "pos": [-2, -38]}])], cam((8, 6, 14), (1, 14, -34), (6, 6, 10), (2, 13, -34), 52, RUMBLE(0, 50)), vfx=[props(*shift(rock(1.9, 11), 12, 0, -28))], crowds=[{"palette": "water", "count": 40, "area": [-8, -20, 8, -13], "facing": 180, "cheer": 0.2, "mood": "cheer", "seed": 8}], sfx=[{"type": "riser_burst", "at": 0, "gain": -3}], punch=[W("we pushed")], **RED_)
c = W("The rock rolled")
S("50_gap", c, [], cam((6, 18, 0), (0, 3, -26), (5, 16, -2), (0, 3, -26), 52, SHAKE_HIT(max(16, fr(W("One second later"), c) - 8))), vfx=[props(*wall(True, -26, 5)), props(*shift(rock(1.05, 11), 0, -3.5, 0), move=[{"f": 0, "pos": [0, 3.5, -4]}, {"f": max(16, fr(W("One second later"), c) - 8), "pos": [0, 3.5, -26], "rot": [-360, 0, 0]}])], sound="whoosh", punch=[W("the gap")], **RED_)
c = W("One second later")
WAVE = lambda f1=16: props(box((0, 7, 0), (90, 14, 10), "#3a94d0", rotX=-14), *[box((-34 + i * 7.6, 14.4 + (i % 3), 3), (7, 3, 4), "#f0faff", rotZ=(i * 31 % 40) - 20) for i in range(10)], move=[{"f": 0, "pos": [0, 0, -100]}, {"f": f1, "pos": [0, -3, -36]}])
S("51_lakehit", c, [], cam((3, 20, 4), (0, 6, -34), (2, 19, 3), (0, 6, -32), 54, SHAKE_HIT(max(14, fr(W("hit it"), c)))), vfx=[props(*wall(False, -26, 7)), WAVE(max(14, fr(W("hit it"), c)))], sound="hit", punch=[W("hit it")], **RED_)
c = W("The wall shook")
S("52_shook", c, [], cam((0, 5, -4), (0, 6, -26), (0, 5, -5), (0, 6, -26), 54, SHAKE_HIT(0)), vfx=[props(*wall(False, -26, 7), *[box((-24 + i * 5, 10 + (i * 7 % 4), -31), (3, 5, 1), "#d8f2ff", rotZ=i * 20) for i in range(10)])], sound="hit", **RED_)
c = W("The plates jumped")
S("53_plates", c, [], cam((1.0, 5, 5.4), (0, 3.8, 0), (0.8, 4.8, 5), (0, 3.8, 0), 46, SHAKE_HIT(0)), vfx=[props(box((0, 2.6, 0), (8, 0.3, 4), "#c08a54"), box((0, 1.2, 0), (6.4, 2.4, 0.4), "#8a5a34")), *[props(cyl((0, 0, 0), (0.75, 0.12), "#ffffff"), cyl((0, 0.07, 0), (0.5, 0.06), q), move=[{"f": 0, "pos": [x, 2.85, z]}, {"f": 8, "pos": [x, 4.8 + i * 0.3, z], "rot": [30, 0, 24]}, {"f": 17, "pos": [x, 2.85, z]}]) for i, (x, z, q) in enumerate(((-1.5, 0.3, "#4a8ad8"), (0.3, 0.9, "#e05a4a"), (1.7, 0.1, "#5ab06a"), (-0.2, -0.8, "#e8b84a")))]], sfx=[{"type": "pop_b", "at": 7}], set="kitchen", lookName="INTERIOR_BRIGHT", setParams={"chairs": [], "table": None})
c = W("And not one drop")
S("54_drop", c, [A("pip", 0, 0, 0, "hollowShock", faces=[(W("came through"), "bigHappy")])], close(0, 0, 0.8), vfx=[props(*shift(rock(1.3, 12), 0, 0, -13))], punch=[W("not one drop")], sfx=[{"type": "bell_pop", "word": W("came through")}], **EVEN)
hud("not one drop", "water in town", "0 drops", HUD_OK, 1.6)
c = W("We fixed his arm")
S("55_sheets", c, [giant(0, -46, 0, "dotSmile", clips=[("sitFloor", -8)])], cam((8, 9, -4), (1, 12, -46), (6, 9, -8), (1, 13, -46), 52), vfx=[props(*[box((8.0, 9 + i * 1.7, -45.4), (6.6, 1.5, 7), ["#ffffff", "#ffd0dc", "#c8e4ff", "#fff0b8"][i % 4], rotZ=(-1) ** i * 5) for i in range(5)])], crowds=[{"palette": "water", "count": 30, "area": [-9, -34, 9, -26], "facing": 180, "cheer": 0.3, "mood": "cheer", "seed": 4}], **EVE)
c = W("And in the morning")
BOAT = [box((0, 1.0, 0), (12, 1.4, 5), "#a8683a"), box((0, 2.2, 2.4), (13, 1.6, 0.5), "#b8783f"), box((0, 2.2, -2.4), (13, 1.6, 0.5), "#b8783f"), box((6.6, 2.4, 0), (0.6, 2.2, 4.8), "#8a5228", rotZ=-16), box((-6.6, 2.4, 0), (0.6, 2.2, 4.8), "#8a5228", rotZ=16), cyl((0, 7, 0), (0.3, 11), "#8a5228"), box((2.4, 8.4, 0), (4.6, 6, 0.12), "#fff6e0"), box((-2.2, 2.25, 2.7), (4.6, 1.0, 0.1), "#b8783f", text="SORRY", textColor="#ffffff", glow=0.2)]
S("56_boat", c, [A("dad", 0, 3.4, 200, "starStruck", clips=[("armsUp", W("carved from"))])], cam((3, 7, 18), (0, 5, -5), (2, 6, 15), (0, 5, -5), 52), vfx=[props(*house(-11, -18, "#b8d8d0", "#8a4a3a"), *shift(BOAT, 0, 0, -5))], sound="whoosh", punch=[W("one tree")], **NEAR)
c = W("It was a little bit big")
S("57_big", c, [A("dad", -1.3, 0, 10, "crying", faces=[(W("bit big"), "laugh")]), A("pip", 1.5, 0.2, -10, "awkward")], cam((0, 5, 13.4), (0, 4.6, 0), (0, 5, 12), (0, 4.8, 0), 46), vfx=[props(*[dict(q, pos=[v * 2.4 for v in q["pos"][:2]] + [q["pos"][2] * 2.4 - 14], size=[v * 2.4 for v in q["size"]]) for q in BOAT])], sfx=[{"type": "pop_b", "word": W("big", 0, c)}], punch=[W("bit big")], **NEAR)
c = W("Now we paint")
CROSS = [box((0, 0.12, -14), (15, 0.1, 2.6), "#e02a22", rotY=45, glow=0.3), box((0, 0.14, -14), (15, 0.1, 2.6), "#e02a22", rotY=-45, glow=0.3)]
S("58_x", c, [A("pip", 0, -1, 0, "smug", clips=[("wave", W("so he knows"))])], cam((3, 9, 13), (0, 2.6, -8), (2, 15, 13), (0, 1.6, -9), 54), vfx=[props(*CROSS)], punch=[W("red X")], sfx=[{"type": "bell_pop", "word": W("red X")}], **NEAR)
c = W("He has never missed", 1)
S("59_never", c, [giant(0, -52, 0, "happyArcs", clips=[("wave", -8)])], cam((4, 6, 14), (0, 15, -46), (3, 6, 12), (0, 16, -46), 54, SHAKE_HIT(14)), vfx=[props(*CROSS), fly(0.9, 0, 14, (0, 40, -40), (0, 0, -14), 2, 5), dust(0, -12, 14)], sound="hit", punch=[W("never missed", 1)], **FIELD)

# 22/12: the story opens on the problem already happening (LOTE.md, "Los 4 cambios"); these shots go first
S("a0_rock", 0, [giant(0, -46, 0, "grittedAngry", clips=[("armsUp", -8)])], cam((5, 5, 12), (0, 17, -46), (4, 4.6, 9), (0, 19, -46), 54, RUMBLE(0, 50)), vfx=[props(*shift(rock(1.5, 3), 0, 27, -44), *house(-9, -10), *house(10, -12, "#b8d8d0", "#8a4a3a"))], sfx=[{"type": "thunder", "at": 2, "gain": -4}], punch=[W("a rock on")], **FIELD)
S("a1_front", W("And you're standing"), [A("pip", 0, 0, 0, "hollowShock", faces=[(W("in front of it"), "scream")])], cam((1.6, 5.4, 12), (0, 4.4, -2), (1.1, 5, 9.6), (0, 4.2, -1), 46), vfx=[props(*house(0, -10, "#b8d8d0", "#8a4a3a"))], sound="hit", **NEAR)
shots[:0] = shots[-2:]
del shots[-2:]

finish("giant-rocks", names=["Dad"], keys=["never missed", "thirty rocks", "terrible aim", "a cannon", "always wet", "He was crying", "fish in his toes", "higher than our roofs", "they were a wall", "right behind my house", "THROWING THEM AT US", "four hundred people", "not one drop", "carved from one tree", "giant red X"])
