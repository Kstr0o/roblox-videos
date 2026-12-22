"""Builds story.json for "minute-shop" (22/12 batch): grandma sells minutes in jars, and they were always her own."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
HONEY, WOOD, DARKW = "#ffb52e", "#8a5a34", "#5a3820"
SHOP = dict(set="kitchen", lookName="INTERIOR_BRIGHT", setParams={"chairs": [], "table": None})
STREET = dict(set="suburbStreet", lookName="DAY_BLUE", setParams={"walls": ["#f2c8a0", "#c8e0d8", "#f0b8a8", "#e8dcb0"]})
NIGHTL = look(sky=("#101a38", "#2a3a68"), hemi=0.9, keyI=0.9, bloom=0.75, tint=(0.98, 0.98, 1.08), hemiSky="#8aa0d8", keyColor="#ffc878", fog="#141c38", haze="#2a3a68", ground="#2a2028")
GRAYL = look(sky=("#8a93a0", "#b8bec8"), hemi=1.7, keyI=1.0, bloom=0.4, tint=(0.94, 0.98, 1.05), hemiSky="#c8d0dc", keyColor="#e0e8f4", ground="#6a6a72")
WARM = {"lights": {"hemi": {"sky": "#ffe4c0", "ground": "#8a6040", "intensity": 1.6}, "key": {"color": "#ffc27a", "intensity": 2.4, "from": [0.5, 0.6, 0.8], "shadow": True}}}


def jar(x, y, z, s=1.0, full=True):
    """a jar with a minute in it: honey light, glass rim, cork"""
    return [cyl((x, y + 0.5 * s, z), (0.36 * s, 0.9 * s), HONEY if full else "#cfe4ea", glow=0.95 if full else 0.05), cyl((x, y + 1.0 * s, z), (0.3 * s, 0.14 * s), "#e8f4f8"), cyl((x, y + 1.14 * s, z), (0.24 * s, 0.2 * s), "#b88a5a")]


def shop(full=1.0, seed=2, counter=True, on=()):
    """the shop: a wooden wall of shelves behind the counter, `full` = share of jars on the shelves"""
    r = random.Random(seed)
    out = [box((0, 5.6, -8.2), (25, 11.2, 0.4), "#a87848")]
    for k in range(3):
        y = 4.6 + k * 2.3
        out.append(box((0, y, -7.2), (22, 0.25, 1.7), DARKW))
        for i in range(13):
            if r.random() < full:
                out += jar(-9.9 + i * 1.65, y + 0.12, -7.1, 1.15)
    for x in (-11.2, -3.7, 3.7, 11.2):
        out.append(box((x, 5.6, -7.2), (0.35, 11.2, 1.8), DARKW))
    if counter:
        out += [box((0, 1.35, 1.6), (13, 2.7, 1.8), WOOD), box((0, 2.8, 1.6), (13.6, 0.25, 2.2), DARKW)] + [box((-5 + i * 2.5, 1.35, 2.52), (2.1, 2.1, 0.1), "#a06a40") for i in range(5)]
    return props(*out, *on)


SIGN = [box((0, 7.6, -5.9), (8.6, 1.8, 0.3), DARKW, text="MINUTES  $1", textColor=HONEY, glow=0.5)]
SIGN2 = [box((0, 7.6, -5.9), (10.5, 1.8, 0.3), DARKW, text="MINUTES: 1 MINUTE", textColor=HONEY, glow=0.5)]
def front(*on):
    """the shop front on the street"""
    return props(box((0, 5, -9), (18, 10, 5), "#c8865a"), box((0, 10.4, -8.6), (19, 1, 6.6), "#6a3a2a"), box((0, 8.6, -6.3), (15, 2.2, 0.3), DARKW, text="GRANDMA'S MINUTES", textColor=HONEY, glow=0.55), box((-4.8, 4, -6.35), (6, 5, 0.2), "#ffe2a0", glow=0.45), box((4.8, 4, -6.35), (6, 5, 0.2), "#ffe2a0", glow=0.45),
                 box((0, 3.4, -6.35), (2.9, 6.6, 0.25), "#3a6a5a"), *[q for i in range(4) for sx in (-1, 1) for q in jar(sx * (2.6 + i * 1.4), 1.9, -6.0, 1.1)], *on)


def watch(hand=False, big=1.0):
    """grandma's watch, seen close"""
    out = [cyl((0, 3.2, 0), (1.9 * big, 0.3), "#d8b04a", rotX=90), cyl((0, 3.2, 0.12), (1.6 * big, 0.3), "#fffaf0", rotX=90, glow=0.2), box((0, 5.6, -0.1), (1.5, 1.8, 0.2), "#7a4a2a"), box((0, 0.8, -0.1), (1.5, 1.8, 0.2), "#7a4a2a")]
    out += [box((math.sin(a) * 1.3, 3.2 + math.cos(a) * 1.3, 0.3), (0.12, 0.3, 0.05), "#5a4030", rotZ=-math.degrees(a)) for a in [k * math.pi / 6 for k in range(12)]]
    return out + ([box((0.28, 3.62, 0.33), (0.12, 1.05, 0.06), "#c8332a", rotZ=-34), cyl((0, 3.2, 0.33), (0.14, 0.1), "#c8332a", rotX=90)] if hand else [])


rise = lambda x, z, n=70: embers((x, 5, z), (5, 9, 4), ("#fff0b0", HONEY), n, 0.22)
gold = lambda x, y, z, at=0: {"type": "burst", "pos": [x, y, z], "color": HONEY, "at": at, "count": 26, "size": 0.4, "core": 5, "light": 18, "ringSize": 5}
TEA = [cyl((3.2, 3.2, 1.8), (0.4, 0.6), "#f4f2ee"), cyl((3.2, 3.52, 1.8), (0.34, 0.04), "#8a4a20")]
STEAM = {"type": "steam", "pos": [3.2, 3.8, 1.8], "count": 5, "spread": 0.3, "rise": 1.6, "size": 0.6, "opacity": 0.35}
frozen = dict(idle=False, blink=False)

# ================================================================== shots
S("00_sells", "My grandma sells", [A("grandma", 0, 0, 0, "dotSmile", clips=[("presentPlate", 0)])], drone(0, 0, high=26, back=36, land=32), vfx=[front(), props(*jar(-0.1, 3.0, 1.4, 0.9))], sound="whoosh", **STREET)
c = W("and they cost one dollar")
S("01_dollar", c, [A("grandma", 0, -1.4, 0, "dotSmile", faces=[(W("one dollar"), "smug")])], cam((1.6, 5.6, 11), (0, 4.8, -2), (1.0, 5.2, 9), (0, 4.6, -2), 46), vfx=[shop(1, on=SIGN)], sfx=[{"type": "money", "word": W("one dollar")}], punch=[W("one dollar")], **SHOP)
hud("one dollar each", "1 minute", "$1", HUD_INFO, 1.3)
c = W("Late for the bus")
BUS = lambda x, z: [box((x, 3.6, z), (5.4, 5.6, 13), "#e8862a"), box((x, 4.8, z + 0.2), (5.5, 1.7, 12), "#223040"), box((x, 4.6, z + 6.55), (4.6, 2.2, 0.1), "#9ad0e8"), *[cyl((x + sx * 2.6, 1.1, z + dz), (1.1, 0.6), "#141414", rotZ=90) for sx in (-1, 1) for dz in (-4, 4)]]
S("02_bus", c, [A("boy", 1.6, 2, 180, "scream", clips=[("runLeaning", -4)], path=[{"u": 0, "pos": [1.6, 5]}, {"u": 1, "pos": [1.6, -1]}])], cam((5, 5.4, 13), (0, 3.6, -8), (4, 5, 10), (0, 3.6, -10), 50), vfx=[props(*BUS(-1.4, 0), move=[{"f": 0, "pos": [0, 0, -14]}, {"f": 40, "pos": [0, 0, -24]}])], sfx=[{"type": "whoosh_short", "at": 0}], **STREET)
c = W("You open the jar")
S("03_open", c, [A("boy", 0, 0, 0, "grittedAngry", clips=[("presentPlate", -6)], faces=[(W("the jar"), "starStruck")])], close(0, 0, 0.9, y=3.8, dist=9), vfx=[props(*jar(0, 3.0, 1.5, 0.9)), dict(gold(0, 4.1, 1.7, 8), core=2, light=8, ringSize=3)], sfx=[{"type": "pop_b", "at": 7}], **STREET)
c = W("and the whole street freezes")
S("04_freeze", c, [A("boy", 0, 3, 180, "bigHappy", clips=[("walk", -4)], path=[{"u": 0, "pos": [1, 4]}, {"u": 1, "pos": [0.6, -6]}]), A("lady", -7, -4, 40, "laugh", clips=[("jumpJoy", 9)], **frozen), A("cook", 7, -6, -40, "hollowShock", **frozen)], cam((3, 8, 14), (0, 3, -10), (2, 7, 11), (0, 3, -11), 54),
  vfx=[props(*BUS(-1.4, -20)), props(*[box((-8 + i * 2.6, 7 + (i * 7 % 4), -8 - i % 3), (0.9, 0.12, 0.35), "#2a2a30", rotZ=14 * (-1) ** i) for i in range(6)]), {"type": "flash", "at": 0, "dur": 14, "color": "#bfe4ff", "peak": 0.7}], sound="hit", punch=[W("freezes")],
  set="suburbStreet", lookName="DAY_COOL", setParams=STREET["setParams"])
hud("whole street freezes", "time", "stopped 0:59", HUD_MAGIC, 1.5)
c = W("A boy bought five")
S("05_boy", c, [A("boy", 0, -3, 0, "nervous", faces=[(W("math test"), "bigHappy")], clips=[("sit", -10)])], cam((1.4, 5.4, 9), (0, 3.6, -1), (1.0, 5, 7.8), (0, 3.5, -1), 44), set="classroom", lookName="INTERIOR_BRIGHT", setParams={"rows": 0}, vfx=[props(box((0, 2.4, -0.9), (6, 0.25, 2.2), "#c89a62"), box((0, 1.2, -0.9), (5.4, 2.2, 0.3), "#a87a48"), *[q for i in range(5) for q in jar(-2.4 + i * 1.2, 2.5, -0.6, 0.9)])], sfx=[{"type": "pop_soft", "at": 2}])
c = W("A baker bought ten")
S("06_cake", c, [A("cook", 0, -2, 0, "scream", clips=[("reachForward", -4)])], cam((1.8, 5, 9.4), (0, 3.9, 0), (1.4, 4.8, 8.4), (0, 3.9, 0), 44), vfx=[props(box((0, 1.3, 2), (8, 2.6, 2), "#e8e2d6"), cyl((1.7, 3.1, 1.2), (0.95, 0.8), "#ff9ac8", rotZ=-22), cyl((1.98, 3.8, 1.2), (0.65, 0.6), "#fff4e4", rotZ=-28), cyl((2.25, 4.3, 1.2), (0.2, 0.2), "#d8332e"), *[q for i in range(4) for q in jar(-3.4 + i * 0.9, 2.6, 2.2, 0.75)])], sfx=[{"type": "pop_b", "at": 3}], punch=[W("a cake")], **SHOP)
c = W("A lady bought just one")
S("07_sunset", c, [A("lady", 0, -2, 200, "dotSmile")], cam((-3, 5.6, 9), (2, 5, -20), (-2.4, 5.4, 7.6), (2, 5.4, -20), 48), vfx=[props(cyl((8, 9, -120), (9, 0.4), "#ff9a4a", rotX=90, glow=1.0), *jar(1.4, 0.05, -1.2, 1.2))], set="beach", lookName="GOLDEN_HOUR", setParams={"tower": False, "umbrellas": []}, sfx=[{"type": "transition", "at": 0, "gain": -8}])
c = W("The jars glow")
S("08_glow", c, [], cam((-5, 6, 2), (-2, 6.4, -7), (4, 6, 1.4), (2, 6.4, -7), 46), vfx=[shop(1, counter=False)], punch=[W("honey")], **SHOP)
c = W("I did notice")
S("09_notice", c, [A("pip", 0, 0, 0, "deadpan", faces=[(W("some things"), "worried")])], close(0, 0, -0.8), vfx=[shop(1, counter=False)], **SHOP)
c = W("Her watch doesn't")
S("10_watch", c, [], cam((0.8, 4.0, 8), (0, 3.2, 0), (0.3, 3.5, 5.8), (0, 3.2, 0), 44), vfx=[shop(1, counter=False), props(*watch())], sfx=[{"type": "clock_tick", "at": 0}], punch=[W("any hands")], sound="hit", **SHOP)
c = W("And every time she fills")
S("11_fill", c, [A("grandma", 0, -1.4, 0, "dotSmile", clips=[("reachForward", -8)], faces=[(W("she gets up"), "worried")])], cam((1.6, 5, 9.6), (0, 3.8, -1), (1.2, 4.8, 8.4), (0, 3.8, -1), 44), vfx=[shop(1, on=jar(0, 2.95, 1.2, 1.1) + TEA), rise(0, 0.4, 40)], sfx=[{"type": "bell_pop", "at": 6}], **SHOP)
c = W("a little slower")
S("12_slower", c, [A("grandma", 0, 0, 25, "nervous", clips=[("sadSlump", -8)])], med(0, 0, 0.8, dist=11.6), vfx=[shop(1, counter=False)], punch=[c], **SHOP)
c = W('"It\'s just my knees')
S("13_knees", c, [A("grandma", 0, 0, 0, "dotSmile", talk=True, faces=[(W("she says"), "awkward")])], close(0, 0, 0.7), vfx=[shop(1, counter=False)], **SHOP)
c = W("Mr. Crane owns")
S("14_crane", c, [A("crane", 0, 0, 0, "smug", clips=[("walk", -4)], path=[{"u": 0, "pos": [0, -7]}, {"u": 1, "pos": [0, 0]}])], cam((1.6, 2.4, 13), (0, 4.6, -4), (1.2, 2.8, 10.6), (0, 4.4, 0), 48), vfx=[props(*[box((x, 7.4, z), (3.6, 1.5, 0.3), "#2a3040", text="CRANE", textColor="#f4f4f6", glow=0.4) for x, z in ((-10, -10), (10, -14), (-10, -26))])], sound="whoosh", **STREET)
c = W("On Friday he put")
S("15_suitcase", c, [A("crane", 0, -1.4, 0, "smug", clips=[("presentPlate", 0)])], cam((1.4, 5.4, 9.6), (0, 3.8, -0.6), (1.0, 5, 8.2), (0, 3.8, -0.6), 44, SHAKE_HIT(4)), vfx=[shop(1, on=[box((0, 3.2, 1.6), (3.2, 0.5, 1.8), "#5a2a1a"), box((0, 3.55, 0.75), (3.2, 0.7, 0.2), "#5a2a1a"), *[box((-1.1 + i * 0.75, 3.55, 1.4 + 0.6 * k), (0.62, 0.3, 0.4), "#7ac86a") for i in range(4) for k in range(2)]])], sound="hit", **SHOP)
c = W('"I want a year')
S("16_year", c, [A("crane", 0, 0, 0, "deadpan", talk=True, faces=[(W("he said"), "smug")])], close(0, 0, -0.8, push=0.12), vfx=[shop(1, counter=False)], punch=[W("a year")], **SHOP)
c = W("A year is five hundred")
S("17_halfmillion", c, [A("grandma", 0, -1.4, 0, "hollowShock")], cam((-1.4, 5.4, 10), (0, 4.4, -2), (-0.8, 5, 8.6), (0, 4.4, -2), 46), vfx=[shop(0.55, on=SIGN)], sfx=[{"type": "riser", "at": 0, "gain": -5}], **SHOP)
hud("five hundred thousand", "1 year", "525,600 minutes", HUD_MAGIC, 1.8)
c = W("She looked at the money")
S("18_money", c, [A("grandma", 0, 0, 0, "worried", look=[0, -0.04])], close(0, 0, 0.8), vfx=[shop(0.55, counter=False)], **SHOP)
c = W("She looked at my shoes")
S("19_shoes", c, [A("pip", 0, 0, 0, "awkward")], cam((2.6, 3.4, 11.4), (0, 0.9, 0), (2.0, 3.0, 10.4), (0, 0.8, 0), 20), vfx=[shop(0.55, counter=False), props(box((-0.5, 0.34, 1.02), (0.42, 0.34, 0.12), "#d9a27a"), box((0.55, 0.3, 1.02), (0.3, 0.26, 0.12), "#d9a27a"))], sfx=[{"type": "pop_soft", "word": W("the holes")}], punch=[W("holes")], **SHOP)
c = W("And she said, \"Come")
S("20_morning", c, [A("grandma", 0, 0, 0, "dotSmile", talk=True, faces=[(W("in the morning"), "puppyEyes")])], close(0, 0, -0.7, push=0.12), vfx=[shop(0.55, counter=False)], **SHOP)
c = W("That night I heard")
S("21_night", c, [A("pip", -8, -4.4, 60, "worried", clips=[("sit", -10)])], cam((-1, 5.6, 6), (-7, 3.8, -5), (-2, 5.2, 4.6), (-7, 3.6, -5), 46), set="bedroom", lookName="NIGHT_BLUE", look_=NIGHTL, sfx=[{"type": "pop_soft", "word": W("glass clinking")}])
c = W("Jar after jar")
for i, q in enumerate((c, c + 2, c + 4)):
    S(f"22_jar{i}", q, [], cam((-3 + 2.4 * i, 4.6, 6), (-3 + 2.4 * i, 3.4, 1.4), (-2.6 + 2.4 * i, 4.4, 5), (-3 + 2.4 * i, 3.4, 1.4), 40), vfx=[shop(0.3 + 0.25 * i, on=[w for k in range(3 + 3 * i) for w in jar(-5 + k * 1.15, 2.95, 1.6, 1.0)]), rise(-3 + 2.4 * i, 1.4, 50)], sfx=[{"type": ["pop_soft", "pop_b", "bell_pop"][i], "at": 0}], set="kitchen", lookName="NIGHT_BLUE", look_=NIGHTL, setParams=SHOP["setParams"])
COLD = dict(SHOP, lookName="RAIN_OVERCAST", look_=GRAYL)
c = W("Then the sun came up")
S("23_full", c, [], cam((-6, 7, 11), (0, 6, -7), (-3, 6.4, 9), (0, 6, -7), 52), vfx=[shop(1, on=[w for k in range(9) for w in jar(-5.6 + k * 1.4, 2.95, 1.4, 1.0) if abs(-5.6 + k * 1.4) > 1.2])], sfx=[{"type": "riser_fear", "at": 0, "gain": -8}], **SHOP)
c = W("And my grandma was standing")
STAND = lambda f="blank", **kw: A("grandma", 0, -1.4, 0, f, clips=[("presentPlate", -8)], **frozen, **kw)
S("24_standing", c, [STAND()], cam((1.4, 5.2, 12), (0, 3.9, -1), (0.9, 5, 9.6), (0, 3.9, -1), 44), vfx=[shop(1, on=jar(-0.1, 3.0, 0.2, 0.9) + TEA)], **COLD)
c = W("and she wasn't moving")
S("25_still", c, [STAND()], close(0, -1.4, 0.4, push=0.14), vfx=[shop(1)], sound="hit", punch=[W("wasn't moving")], **COLD)
c = W("Her eyes were open")
S("26_eyes", c, [STAND()], cam((0, 4.6, 5), (0, 4.4, -1.4), (0, 4.5, 3.8), (0, 4.4, -1.4), 36), vfx=[shop(1)], **COLD)
c = W("Her tea was still")
S("27_tea", c, [], cam((4.6, 4.6, 5.4), (3.2, 3.4, 1.8), (4.2, 4.3, 4.6), (3.2, 3.4, 1.8), 36), vfx=[shop(1, on=TEA), STEAM], punch=[W("warm")], **COLD)
c = W("So that's where")
S("28_where", c, [A("pip", 0, 0, 0, "hollowShock", faces=[(W("They were hers"), "crying")])], close(0, 0, -0.7), vfx=[shop(1, counter=False)], punch=[W("They were hers")], **COLD)
c = W("They had always been hers")
S("29_hers", c, [A("grandma", 0, -1.4, 0, "dotSmile", clips=[("reachForward", -8)])], cam((1.4, 5, 9.4), (0, 3.9, -1), (1.0, 4.8, 8.2), (0, 3.9, -1), 44), vfx=[shop(1, on=jar(0, 2.95, 1.2, 1.1)), rise(0, 0, 90)], set="kitchen", lookName="PAST_GRAY", setParams=SHOP["setParams"], sound="hit", sfx=[{"type": "whoosh_air", "at": 0}])
c = W("Mr. Crane reached")
S("30_reach", c, [A("crane", 0, 0, 0, "evilGrin", clips=[("reachForward", 0)])], close(0, 0, 0.9, y=3.9, dist=9.4), vfx=[shop(1, counter=False), props(*[w for k in range(3) for w in jar(-1.4 + k * 1.3, 2.7, 2.9, 0.9)])], sfx=[{"type": "riser", "at": 0, "gain": -5}], **COLD)
c = W("I got there first")
S("31_first", c, [A("pip", 0, 0, 0, "angryFrown", clips=[("hugOpen", 0)]), A("crane", 3.4, -3.4, -20, "hollowShock")], cam((-0.6, 5, 12), (0.8, 3.9, 0), (-0.4, 4.8, 10.4), (0.8, 3.9, 0), 44), vfx=[shop(1, counter=False)], sound="whoosh", **COLD)
c = W('"We\'re closed')
S("32_closed", c, [A("pip", 0, 0, 0, "angryTalk", talk=True)], close(0, 0, 0.7), vfx=[shop(1, counter=False)], punch=[W("closed")], **COLD)
c = W("I opened every jar")
S("33_openall", c, [STAND(), A("pip", 3.4, -1.6, -40, "grittedAngry", clips=[("armsUp", 0)])], cam((1.6, 6, 12.4), (1.2, 4.8, -1), (1.2, 5.6, 10.8), (1.2, 5, -1), 48), vfx=[shop(0.5), rise(0, -1, 140), gold(0, 7, -1, 4), gold(1.5, 6, -1, 14)], sfx=[{"type": "riser_burst", "at": 0, "gain": -4}], **COLD)
c = W("The light went up")
S("34_up", c, [STAND()], cam((0, 3, 9), (0, 7, -2), (0, 3, 8), (0, 9, -2), 54), vfx=[shop(0.1), rise(0, -1, 200)], sfx=[{"type": "whoosh_air", "at": 0}], **COLD)
c = W("and it went out through")
S("35_window", c, [], cam((0, 6, 10), (0, 9, -20), (0, 6, 9), (0, 14, -30), 54), vfx=[front(), embers((0, 14, -10), (16, 16, 8), ("#fff0b0", HONEY), 240, 0.4)], set="suburbStreet", lookName="RAIN_OVERCAST", setParams=STREET["setParams"])
c = W("It didn't go back in")
S("36_notback", c, [STAND()], close(0, -1.4, -0.5, push=0.03), vfx=[shop(0)], sound="hit", punch=[W("back in")], **COLD)
c = W("I sat down on the floor")
S("37_floor", c, [A("pip", 0, 0, 0, "crying", clips=[("sitFloor", -8)])], cam((2.6, 6.4, 12), (0, 2.8, 0), (1.8, 5, 10), (0, 2.6, 0), 44), vfx=[shop(0, counter=False), props(*[w for k in range(8) for w in [cyl((-5 + k * 1.4, 0.4, 2.6 - (k % 3)), (0.36, 0.9), "#cfe4ea", rotZ=90, rotY=k * 47)] if abs(-5 + k * 1.4) > 1.5])], **COLD)
c = W("So I told her about my day")
S("38_told", c, [A("pip", 2.4, -1, -35, "puppyEyes", clips=[("shrugOut", 4)]), A("grandma", -1.6, -1, 25, "blank", clips=[("presentPlate", -8)], **frozen)], cam((0.6, 5, 12), (0.4, 3.8, -1), (0.5, 4.8, 10.2), (0.4, 3.8, -1), 44), vfx=[shop(0, counter=False)], **COLD)
c = W("And her watch ticked")
S("39_tick", c, [], cam((0.6, 3.8, 7.4), (0, 3.2, 0), (0.2, 3.4, 5.6), (0, 3.2, 0), 42), vfx=[shop(0, counter=False), props(*watch(True)), gold(0.3, 3.7, 0.6, 5)], sound="hit", sfx=[{"type": "clock_tick", "word": W("ticked")}], punch=[W("ticked")], **SHOP)
c = W("I looked at it")
S("40_looked", c, [A("pip", 0, 0, 0, "hollowShock", faces=[(W("that wasn't there"), "starStruck")])], close(0, 0, 0.8), vfx=[shop(0, counter=False)], **SHOP)
hud("tiny little hand", "her watch", "+1 minute", HUD_OK, 1.6)
c = W("I kept talking")
WG = dict(SHOP, lookName="GOLDEN_HOUR", look_=WARM)
S("41_talking", c, [A("pip", 0, 0, 0, "bigHappy", clips=[("armsUp", 0), ("shrugOut", W("about school"))], faces=[(W("and about my shoes"), "awkward"), (W("and about the boy"), "laugh")])], med(0, 0, 0.7, dist=11.4), vfx=[shop(0, counter=False)], **WG)
c = W("Tick. Tick.")
S("42_ticks", c, [], cam((-0.4, 3.5, 5.6), (0, 3.2, 0), (-0.1, 3.3, 4.8), (0, 3.2, 0), 42), vfx=[shop(0, counter=False), props(*watch(True)), gold(0.3, 3.7, 0.6, 0)], sfx=[{"type": "clock_tick", "at": 0}], punch=[c, c + 1, c + 2], **WG)
hud("Tick. Tick. Tick", "her watch", "+3 minutes", HUD_OK, 1.3)
c = W("You can't buy a minute")
S("43_cant", c, [A("pip", 1.8, 0, -25, "worried", faces=[(W("You can only spend"), "dotSmile")]), A("grandma", -1.8, 0, 20, "blank", clips=[("presentPlate", -8)], **frozen)], cam((0.4, 5, 13), (0.2, 3.9, 0), (0.3, 4.7, 11), (0.2, 4, 0), 44), vfx=[shop(0, counter=False), rise(-1.8, 0, 30)], punch=[W("with her")], **WG)
c = W("So I ran outside")
S("44_run", c, [A("pip", 0, 0, 0, "scream", clips=[("runLeaning", -4)], path=[{"u": 0, "pos": [0, -4]}, {"u": 1, "pos": [0, 4]}])], cam((1.4, 4.8, 15), (0, 4, 0), (1.2, 4.6, 14), (0, 4, 4), 46), vfx=[front()], sound="whoosh", sfx=[{"type": "bell_pop", "word": W("every bell")}, {"type": "bell_pop", "word": W("on the street", 0, c)}], **STREET)
c = W("The boy came first")
S("45_boy", c, [A("boy", 0, 0, 0, "bigHappy", clips=[("armsUp", 6)])], med(0, 0, 0.8, dist=11.4), vfx=[shop(0, counter=False), props(box((0, 7.9, -0.4), (1.8, 2.0, 0.1), "#fffdf4", text="A", textColor="#d8332e", glow=0.02))], sfx=[{"type": "pop_soft", "word": W("got an A")}], punch=[W("an A")], **WG)
c = W("The baker brought")
S("46_baker", c, [A("cook", 0, 0, 0, "bigHappy", clips=[("presentPlate", -6)])], close(0, 0, -0.8, y=3.8, dist=9.6), vfx=[shop(0, counter=False), props(cyl((0, 3.0, 1.7), (1.0, 0.7), "#ff9ac8"), cyl((0, 3.6, 1.7), (0.7, 0.5), "#fff4e4"), cyl((0, 3.95, 1.7), (0.18, 0.2), "#d8332e"))], sfx=[{"type": "pop_b", "at": 3}], **WG)
c = W("The lady described")
S("47_lady", c, [A("lady", 0, 0, 0, "inLove", clips=[("hugOpen", 0)])], close(0, 0, 0.8), vfx=[shop(0, counter=False)], **WG)
c = W("The line went all")
S("48_line", c, [], cam((8, 12, 16), (0, 2, -8), (6, 10, 14), (-2, 2, -10), 54), vfx=[front()], crowds=[{"palette": "water", "count": 46, "area": [-3, -5, 13, 6], "facing": 200, "cheer": 0.2, "mood": "cheer", "seed": 5}], sfx=[{"type": "crowd_cheer", "at": 0, "gain": -12}], punch=[W("the corner")], set="suburbStreet", lookName="GOLDEN_HOUR", setParams=STREET["setParams"])
c = W("They stayed until")
S("49_dark", c, [], cam((-4, 7, 15), (0, 5, -7), (-2, 6, 13), (0, 5, -7), 52), vfx=[front()], crowds=[{"palette": "water", "count": 26, "area": [-8, -4, 8, 1], "facing": 180, "cheer": 0.1, "seed": 7}], set="suburbStreet", lookName="NIGHT_BLUE", setParams=dict(STREET["setParams"], lamps=True))
c = W("And at nine o'clock")
LAMP = dict(SHOP, lookName="DUSK_MAGENTA", look_=look(sky=("#241a3a", "#a85a4a"), hemi=1.5, keyI=2.2, bloom=0.5, tint=(1.06, 0.98, 0.92), hemiSky="#ffd8a8", keyColor="#ffc070", ground="#5a3a28"))
S("50_down", c, [A("grandma", 0, -1.4, 0, "blank", clips=[("presentPlate", -8), ("rest", W("put down"))], faces=[(W("put down"), "neutralTalk")])], close(0, -1.4, 0.7, push=0.1), vfx=[shop(0), gold(0, 3.4, 0.4, max(4, fr(W("put down"), c)))], sound="hit", sfx=[{"type": "bell_pop", "word": W("put down")}], punch=[W("put down")], **LAMP)
c = W('"Why is everybody')
S("51_why", c, [A("grandma", 0, 0, 0, "angryFrown", talk=True, clips=[("shrugOut", 0)], faces=[(W("in my shop"), "awkward")])], med(0, 0, 0.6, dist=10.6), vfx=[shop(0, counter=False)], punch=[W("in my shop")], **LAMP)
c = W("Mr. Crane was the last")
S("52_last", c, [A("crane", 0, 0, 0, "awkward", clips=[("shyBehind", -8)], faces=[(W("He didn't have"), "puppyEyes")])], med(0, 0, -0.8, dist=12), vfx=[shop(0, counter=False)], **LAMP)
c = W('"I don\'t really have')
S("53_nobody", c, [A("crane", 0, 0, 0, "puppyEyes", talk=True, faces=[(W("to talk to"), "crying")])], close(0, 0, 0.7, push=0.12), vfx=[shop(0, counter=False)], punch=[W("to talk to")], **LAMP)
c = W("She pulled out a chair")
S("54_chair", c, [A("grandma", -2.4, 0, 30, "dotSmile", clips=[("presentPlate", 0)]), A("crane", 3.0, -0.4, -30, "crying")], cam((0.4, 5.2, 14.6), (0.2, 3.6, 0), (0.3, 4.9, 13), (0.2, 3.6, 0), 46), vfx=[shop(0, counter=False), props(box((0.3, 1.5, 0.6), (1.7, 0.25, 1.7), WOOD), box((0.3, 2.9, -0.2), (1.7, 2.6, 0.2), WOOD), *[box((0.3 + sx * 0.7, 0.7, 0.6 + sz * 0.7), (0.2, 1.4, 0.2), DARKW) for sx in (-1, 1) for sz in (-1, 1)])], sfx=[{"type": "click", "at": 3}], **LAMP)
c = W("Now my grandma still")
S("55_still_sells", c, [A("grandma", -1.6, -1.4, 0, "bigHappy", clips=[("wave", 0)]), A("pip", 2.0, -1.4, 0, "dotSmile")], cam((1.2, 5.6, 11), (0, 4.8, -2), (0.8, 5.4, 10), (0, 4.8, -2), 46), vfx=[shop(0.8, on=SIGN2)], sfx=[{"type": "transition", "at": 0, "gain": -6}], **SHOP)
c = W("They cost one minute")
S("56_cost", c, [A("grandma", 0, 0, 0, "smug", faces=[(W("one minute each"), "dotSmile")])], close(0, 0, 0.7, push=0.14), vfx=[shop(0.8, counter=False)], punch=[W("one minute each")], sfx=[{"type": "bell_pop", "word": W("one minute each")}], **SHOP)
hud("one minute each", "1 minute", "costs 1 minute", HUD_OK, 1.4)

# 22/12: the story opens on the problem already happening (LOTE.md, "Los 4 cambios"); these shots go first
S("a0_frozen", 0, [STAND(), A("pip", 3.6, 2.6, 200, "hollowShock")], cam((1.6, 5.4, 12.6), (0.6, 3.9, -1), (0.9, 5, 9.4), (0.2, 3.9, -1), 46), vfx=[shop(1)], sfx=[{"type": "riser_fear", "at": 0, "gain": -8}], punch=[W("like a statue")], **COLD)
S("a1_blink", W("She doesn't even blink"), [STAND()], close(0, -1.4, 0.4, push=0.16), vfx=[shop(1)], sound="hit", punch=[W("even blink")], **COLD)
shots[:0] = shots[-2:]
del shots[-2:]

finish("minute-shop", names=["Mr", "Crane", "Grandma", "Friday"], keys=["sells minutes", "one dollar", "whole street freezes", "like honey", "any hands", "a little slower", "I want a year", "five hundred thousand minutes", "she wasn't moving", "They were hers", "We're closed", "her watch ticked", "You can only spend one with her", "put down the jar", "one minute each"])
