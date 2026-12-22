"""Builds story.json for "warm-snowman" (15/12 batch): first-snow snowmen come alive; mine was a sleeping baby yeti."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
SN = "#f4f6fa"
NIGHT = look(sky=("#0a1430", "#2a3a6a"), hemi=1.6, keyI=1.8, bloom=0.55, tint=(0.96, 1.0, 1.08), hemiSky="#a8b8e8", keyColor="#d8e0ff", fog="#1c2a4a", haze="#3a4a7a", ground="#8a98b8")
TOWN = dict(set="snowVillage", lookName="DAY_COOL", setParams={"snowman": False}, shadow={"focus": [0, 0, -6], "extent": 46})
DUSKT = dict(set="snowVillage", lookName="GOLDEN_HOUR", setParams={"snowman": False}, shadow={"focus": [0, 0, -6], "extent": 46})
NIGHTT = dict(set="snowVillage", lookName="NIGHT_BLUE", look_=NIGHT, setParams={"snowman": False}, shadow={"focus": [0, 0, -6], "extent": 46})
snowfall = lambda n=260: {"type": "embers", "count": n, "box": [40, 20, 30], "centre": [0, 10, -4], "size": 0.18, "gain": 0.8, "rise": -0.04, "hot": "#ffffff", "cool": "#dfefff"}


def snowman(x, z, s=1.0, hat=None, sword=False, eyes="#1a1a1a", glow=0.0, carrot=True):
    b = lambda r, y: cyl((x, y * s, z), (r * s, r * 1.7 * s), SN)
    it = [b(1.4, 1.2), b(1.05, 3.4), b(0.75, 5.1), box((x - 0.3 * s, 5.3 * s, z + 0.76 * s), (0.18 * s, 0.18 * s, 0.05), eyes, glow=glow), box((x + 0.3 * s, 5.3 * s, z + 0.76 * s), (0.18 * s, 0.18 * s, 0.05), eyes, glow=glow)]
    if carrot:
        it.append(box((x, 5.0 * s, z + 0.9 * s), (0.16 * s, 0.16 * s, 0.6 * s), "#f07a2a"))
    if hat:
        it += [cyl((x, 6.0 * s, z), (0.9 * s, 0.15 * s), hat), cyl((x, 6.6 * s, z), (0.55 * s, 1.1 * s), hat)]
    if sword:
        it += [box((x + 1.6 * s, 4.2 * s, z + 0.4 * s), (0.25 * s, 3.4 * s, 0.1 * s), "#bfe8ff", glow=0.4, rotZ=-20), box((x + 1.3 * s, 2.8 * s, z + 0.4 * s), (1.1 * s, 0.2 * s, 0.2 * s), "#6a8ab8", rotZ=-20)]
    return it


def lumpy(x, z, glow=0.0, head=True):
    """my snowman: lumpy blocks, two rocks for eyes, arms way too long (a baby yeti asleep inside)"""
    it = [box((x, 1.3, z), (2.8, 2.6, 2.4), SN, rotY=8), box((x + 0.1, 3.0, z), (2.2, 1.4, 2.0), SN, rotY=-6),
          box((x - 2.3, 2.4, z), (2.4, 0.3, 0.3), "#5a3a22", rotZ=-25), box((x + 2.3, 2.4, z), (2.4, 0.3, 0.3), "#5a3a22", rotZ=25)]
    if head:
        it += [box((x, 4.3, z), (1.7, 1.5, 1.6), SN, rotY=10), box((x - 0.35, 4.5, z + 0.82), (0.3, 0.3, 0.05), "#3a3a40", glow=glow), box((x + 0.35, 4.5, z + 0.82), (0.3, 0.3, 0.05), "#3a3a40", glow=glow)]
    return props(*it)


BIG = lambda: props(*snowman(-8, -10, 2.4, hat="#c82a4a"))
KNIGHTS = lambda glow=0.0: props(*snowman(6, -12, 1.1, hat="#6a8ab8", sword=True, glow=glow), *snowman(10, -9, 1.0, sword=True, glow=glow))
WIZARD = lambda glow=0.0: props(*snowman(-2, -16, 1.1, hat="#3a3aa8", glow=glow, carrot=False))
SHED = props(box((-12, 3.0, -4), (8, 6, 6), "#6a5a4a"), box((-12, 6.4, -4), (9, 0.8, 7), "#f4f6fa"), box((-12, 2.4, -0.9), (2.4, 4.8, 0.2), "#4a3a2a"))
PRINTS = props(*[box((-6 + k * 1.6 * (-1) ** k * 0.3, 0.05, 4 - k * 2.6), (1.8, 0.05, 2.8), "#c8d0e0") for k in range(5)])
yeti = lambda x, z, size=1.6, acts=None, yaw=0: {"type": "yeti", "pos": [x, z], "yaw": yaw, "size": size, "acts": acts or [{"f": 0, "v": "idle"}]}

# ================================================================== shots
c = W("In this town")
S("00_rule", c, [A("pip", 0, 4, 10, "neutralTalk", faces=[(W("comes alive"), "starStruck")], talk=True, look=[0.03, 0])],
  cam((1.8, 4.6, 15), (-0.6, 4.8, -6), (1.4, 4.6, 13.4), (-0.6, 5.0, -6), 48), vfx=[BIG(), KNIGHTS(), snowfall()], sound="hit", **TOWN)
c = W("It becomes")
S("01_inside", c, [], cam((8, 4, 6), (7, 4, -11), (7, 4.4, 4), (7, 4.4, -11), 44), vfx=[KNIGHTS(), WIZARD(), snowfall()], sfx=[{"type": "pop_soft", "word": W("knights")}, {"type": "pop_soft", "word": W("wizards")}], punch=[W("knights"), W("wizards")], **TOWN)
c = W("Bianca built")
S("02_bianca", c, [A("bianca", -3, 0, 30, "smug", faces=[(W("as tall as her house"), "bigHappy")], clips=[("presentPlate", W("snow giant"))])], cam((3, 6, 14), (-6, 8, -10), (2.4, 6, 12), (-6, 9, -10), 50),
  vfx=[BIG(), snowfall()], sound="whoosh", punch=[W("snow giant")], **TOWN)
c = W("I built mine")
S("03_shed", c, [A("pip", -9, 2, 30, "neutralTalk", clips=[("reachForward", -4)], talk=True)], cam((-4, 4.6, 12), (-11, 3.4, -2), (-4.6, 4.6, 10.6), (-11, 3.4, -2), 46), vfx=[SHED, lumpy(-7, 0.4, head=False)], **TOWN)
c = W("It came out lumpy")
S("04_lumpy", c, [], cam((-5.6, 3.8, 6.6), (-7, 2.8, 0.4), (-5.9, 3.8, 5.6), (-7, 2.8, 0.4), 42), vfx=[SHED, lumpy(-7, 0.4)], sfx=[{"type": "pop_soft", "word": W("Round")}, {"type": "pop_soft", "word": W("Two rocks")}], punch=[W("way too long")], **TOWN)
c = W("When I rolled it")
S("05_laughed", c, [A("pip", 2, 3, 0, "awkward"), A("bianca", -4, 1, 40, "laugh", clips=[("pointSide", -4)])], med(-0.5, 1.5, dist=15, y=4.2), vfx=[lumpy(4.6, 0), BIG(), snowfall()],
  crowds=[{"palette": "water", "count": 12, "area": [-14, -6, 14, -2], "facing": 0, "cheer": 0.5, "mood": "cheer", "seed": 2}], sound="hit", sfx=[{"type": "crowd_cheer", "dur": "shot", "gain": -10}], **TOWN)
c = W("It looks like a potato")
S("06_potato", c, [A("bianca", 0, 0, -10, "evilGrin", talk=True)], close(0, 0, 1.0), punch=[W("potato")], **TOWN)
c = W("My little brother")
S("07_brother", c, [A("brother", 2.6, 1.2, -20, "happyArcs", clips=[("hug", W("hugged"))], faces=[(W("I like him"), "bigHappy")], talk=[W("I like him"), W("I like him") + 2])], med(3.6, 0.6, side=-2, dist=11, y=3.6),
  vfx=[lumpy(4.6, 0), snowfall(120)], **TOWN)
c = W("Two strange things")
S("08_warm", c, [A("pip", 2.4, 1.6, 60, "blank", faces=[(W("Warm, like a dog"), "starStruck")], clips=[("reachForward", W("was warm"))])], cam((9, 4.2, 9), (3.4, 3, 0.4), (8.2, 4.2, 8), (3.4, 3, 0.4), 44),
  vfx=[lumpy(4.6, 0), {"type": "steam", "pos": [4.6, 3.5, 0], "count": 8, "spread": 1.2, "rise": 0.03, "size": 0.8, "color": "#ffffff", "opacity": 0.25}], punch=[W("warm")], **TOWN)
c = W("And behind the shed")
S("09_prints", c, [], cam((-4, 8, 14), (-6, 0, -2), (-4.6, 7, 11), (-6, 0, -4), 46), vfx=[SHED, PRINTS], sfx=[{"type": "riser_fear", "word": W("Huge ones"), "lead": 0.6, "gain": -6}], punch=[W("Bigger than a door")], **TOWN)
c = W("Then the sun went down")
S("10_sunset", c, [], cam((0, 7, 20), (0, 5, -10), (0, 6, 17), (0, 5, -10), 54), vfx=[BIG(), KNIGHTS(), WIZARD(), lumpy(4.6, 2)], sound="whoosh", sfx=[{"type": "transition", "at": 0}], **DUSKT)
c = W("All over the square")
S("11_woke", c, [], cam((3, 4, 8), (-2, 6, -12), (2, 4.4, 6), (-2, 6.4, -12), 50), vfx=[KNIGHTS(1.0), WIZARD(1.0), BIG(), aura(6, -12, "#bfe8ff", sparks=20, count=6, height=8), aura(-2, -16, "#8a8aff", sparks=20, count=6, height=8)],
  sfx=[{"type": "riser", "at": 0, "gain": -6}], punch=[W("woke up")], **NIGHTT)
c = W("Bianca's giant stood")
f = fr(W("roared"), c)
S("12_roared", c, [], cam((0, 4, 8), (-8, 9, -10), (-0.6, 4, 6.4), (-8, 10, -10), 50, SHAKE_HIT(f)), vfx=[props(*snowman(-8, -10, 2.4, hat="#c82a4a", eyes="#ff4a4a", glow=1.0)), {"type": "burst", "pos": [-8, 14, -8], "color": "#ffffff", "at": f, "count": 24}],
  sfx=[{"type": "thunder", "at": f, "gain": -8}], punch=[W("roared")], **NIGHTT)
c = W("Knights raised")
S("13_swords", c, [], cam((12, 5, 2), (8, 4.6, -10), (11, 5, 0.6), (8, 4.6, -10), 44), vfx=[KNIGHTS(1.0), {"type": "flash", "at": 4, "dur": 6, "peak": 0.2, "color": "#bfe8ff"}], sfx=[{"type": "whoosh_short", "at": 2}], punch=[W("swords of ice")], **NIGHTT)
c = W("A wizard threw")
S("14_wizard", c, [], cam((1, 4, 2), (-2, 7, -16), (0.6, 4, 0.6), (-2, 8, -16), 46), vfx=[WIZARD(1.0), embers((-2, 14, -14), (10, 10, 6), ("#bfe8ff", "#8a8aff"), 260, 0.2)], sfx=[{"type": "bell_pop", "at": 4}], punch=[W("snow sparks")], **NIGHTT)
c = W("Mine just yawned")
S("15_yawn", c, [A("pip", 1, 3.4, 150, "deadpan")], cam((5.6, 3.6, 9), (4.6, 3.6, 0), (5.2, 3.6, 8), (4.6, 3.6, 0), 40), vfx=[lumpy(4.6, 0, glow=0.2)], sfx=[{"type": "pop_soft", "at": 6}], punch=[W("yawned")], **NIGHTT)
c = W("Then the whole ground")
S("16_shook", c, [A("pip", 0, 0, 0, "hollowShock", clips=[("cower", W("shook"))])], close(0, 0, 1.0, shake=RUMBLE(fr(W("shook"), c), 30)), sound="hit", sfx=[{"type": "thunder", "word": W("shook"), "gain": -4}], punch=[W("shook")], **NIGHTT)
c = W("Out of the forest")
S("17_yeti", c, [], cam((0, 4, 14), (0, 10, -40), (0, 3.6, 12), (0, 12, -40), 52, RUMBLE(0, 40)), vfx=[{"type": "yeti", "path": [{"f": 0, "pos": [0, -60]}, {"f": 120, "pos": [0, -36]}], "size": 1.8, "acts": [{"f": 0, "v": "idle"}, {"f": 50, "v": "roar"}]}, snowfall(160)],
  sound="whoosh", sfx=[{"type": "thunder", "at": 50, "gain": -2}], punch=[W("enormous")], **NIGHTT)
c = W("A real yeti")
S("18_real", c, [], cam((6, 3, -8), (0, 16, -36), (5, 3, -10), (0, 18, -36), 54), vfx=[yeti(0, -36, 1.8, [{"f": 0, "v": "chest"}])], sfx=[{"type": "thunder", "at": 10, "gain": -6}], punch=[W("three houses tall")], **NIGHTT)
c = W("Everyone ran")
f = fr(W("exploded"), c)
S("19_charge", c, [], cam((14, 8, 14), (-4, 8, -22), (12, 8, 12), (-4, 8, -22), 54, SHAKE_HIT(f)),
  vfx=[yeti(0, -30, 1.8, [{"f": 0, "v": "idle"}, {"f": max(0, f - 12), "v": "smash"}]), props(*snowman(-4, -20, 2.4, hat="#c82a4a", eyes="#ff4a4a", glow=1.0)) if f > 10 else props(),
       {"type": "burst", "pos": [-4, 6, -20], "color": "#ffffff", "at": f, "count": 50, "ringSize": 12, "core": 10}, {"type": "steam", "pos": [-4, 2, -20], "count": 20, "spread": 8, "rise": 0.08, "size": 3, "color": "#ffffff", "opacity": 0.6}],
  crowds=[{"palette": "water", "count": 16, "area": [-12, 2, 12, 8], "facing": 0, "cheer": 0, "mood": "scared", "seed": 4}], sound="hit", sfx=[{"type": "thunder", "at": f, "gain": 0}], punch=[W("exploded into powder")], **NIGHTT)
c = W("The knights fell apart")
S("20_melted", c, [], cam((12, 5, 2), (8, 2, -10), (11, 5, 0.6), (8, 2, -10), 44), vfx=[props(box((6, 0.6, -12), (4, 1.2, 3), SN, rotY=20), box((10, 0.5, -9), (3, 1, 3), SN), box((7.4, 0.2, -10), (0.25, 3.4, 0.1), "#bfe8ff", rotX=88)),
  {"type": "steam", "pos": [8, 1, -10], "count": 10, "spread": 4, "rise": 0.04, "size": 1.4, "color": "#ffffff", "opacity": 0.3}], sfx=[{"type": "pop_c", "at": 2}], punch=[W("melted")], **NIGHTT)
c = W("The yeti kept walking")
S("21_toward", c, [A("pip", 2, 6, 180, "hollowShock")], cam((-3, 4, 18), (3, 8, -14), (-2, 4, 16), (3, 9, -14), 52),
  vfx=[{"type": "yeti", "path": [{"f": 0, "pos": [2, -26]}, {"f": 90, "pos": [3, -14]}], "size": 1.8, "acts": [{"f": 0, "v": "idle"}]}, lumpy(4.6, 0)], punch=[W("Straight toward")], **NIGHTT)
c = W("Do something")
S("22_do_something", c, [A("bianca", 0, 0, -12, "scream", clips=[("armsUp", -2)], talk=True)], close(0, 0, 1.0), punch=[W("Do something")], **NIGHTT)
c = W("I thought about the footprints")
S("23_thought", c, [A("pip", 0, 0, 10, "worried", faces=[(W("the warm snow"), "blank")], look=[0.04, -0.02])], close(0, 0, -1.0, push=0.12), vfx=[{"type": "flash", "at": fr(W("the warm snow"), c), "dur": 6, "peak": 0.2, "color": "#fff0c0"}], **NIGHTT)
c = W("So I did the only thing")
S("24_brush", c, [A("pip", 2.4, 1.6, 60, "angryFrown", clips=[("reachForward", W("brushed"))])], cam((9, 4.6, 9), (3.4, 3.4, 0.4), (8.2, 4.6, 8), (3.4, 3.4, 0.4), 44),
  vfx=[lumpy(4.6, 0), {"type": "steam", "pos": [4.6, 4.6, 0.5], "count": 12, "spread": 1.2, "rise": 0.05, "size": 0.9, "color": "#ffffff", "opacity": 0.5}], sfx=[{"type": "whoosh_short", "word": W("brushed")}], punch=[W("brushed")], **NIGHTT)
c = W("Underneath, there was")
S("25_fur", c, [], cam((4.6, 4.2, 6), (4.6, 3.6, 0), (4.6, 4.1, 5.2), (4.6, 3.6, 0), 38), vfx=[lumpy(4.6, -0.6, head=False), yeti(4.6, 0, 0.3, [{"f": 0, "v": "idle"}])],
  sound="hit", sfx=[{"type": "riser", "at": 0, "gain": -6}], punch=[W("small blue face")], **NIGHTT)
c = W("It wasn't a snowman")
S("26_baby", c, [A("pip", 0, 0, -10, "starStruck", faces=[(W("built a snowman"), "bigHappy")], talk=True)], close(0, 0, -1.0), **NIGHTT)
c = W("The baby opened")
S("27_sound", c, [], cam((4.6, 3.0, 5), (4.6, 3.0, 0), (4.6, 3.0, 4.4), (4.6, 3.0, 0), 36), vfx=[yeti(4.6, 0, 0.3, [{"f": 0, "v": "idle"}, {"f": 14, "v": "roar"}])], sfx=[{"type": "pop_soft", "at": 14}], punch=[W("tiny sound")], **NIGHTT)
c = W("The big yeti stopped")
S("28_knelt", c, [], cam((-8, 5, 16), (2, 8, -6), (-7, 5, 14), (2, 8, -6), 52), vfx=[yeti(3, -8, 1.8, [{"f": 0, "v": "idle"}, {"f": 10, "v": "grab"}]), yeti(4.6, 0, 0.3)], punch=[W("knelt")], **NIGHTT)
c = W("The baby climbed")
S("29_arms", c, [], cam((-8, 9, 24), (3, 9, -6), (-7, 9, 22), (3, 9.4, -6), 42), vfx=[yeti(3, -8, 1.8, [{"f": 0, "v": "grab"}]), {"type": "yeti", "pos": [3.2, 7, -5.6], "size": 0.3}],
  sfx=[{"type": "bell_pop", "at": 6}], punch=[W("arms")], **NIGHTT)
c = W("Then the yeti looked at me")
S("30_nodded", c, [A("pip", 0, 6, 180, "blank", faces=[(W("nodded"), "dotSmile")])], cam((2, 3, 18), (2, 14, -12), (1.6, 3, 16), (2, 14.6, -12), 52), vfx=[yeti(2, -12, 1.8, [{"f": 0, "v": "idle"}])], punch=[W("nodded")], **NIGHTT)
c = W("And walked back")
S("31_walked", c, [], cam((0, 5, 16), (0, 8, -30), (0, 5, 14), (0, 8, -30), 52), vfx=[{"type": "yeti", "path": [{"f": 0, "pos": [0, -14]}, {"f": 90, "pos": [0, -40]}], "size": 1.8}, snowfall(200)], sfx=[{"type": "whoosh_air", "at": 0}], **NIGHTT)
c = W("Bianca's mouth")
S("32_mouth", c, [A("bianca", 0, 0, -10, "hollowShock")], close(0, 0, 1.0), **NIGHTT)
c = W("Now on every first snow")
S("33_now", c, [A("pip", -2, 3, 20, "smug", faces=[(W("I never build it"), "dotSmile")])], cam((0.6, 4.4, 15), (0.4, 3.4, -2), (0.4, 4.4, 13.4), (0.4, 3.4, -2), 46),
  vfx=[lumpy(3, -2), snowfall(300), props(box((5.4, 0.05, 1), (1.8, 0.05, 2.8), "#c8d0e0"), box((6.6, 0.05, 4.2), (1.8, 0.05, 2.8), "#c8d0e0"))], set="snowVillage", lookName="DAY_COOL", setParams={"snowman": False},
  sound="whoosh", sfx=[{"type": "transition", "at": 0}], punch=[W("I never build it")])

# 22/12: the story opens on the problem already happening (LOTE.md, "Los 4 cambios"); these shots go first
S("a0_yeti", 0, [A("pip", 0, 0, 180, "hollowShock")], cam((3.2, 3.4, 9), (0, 9, -22), (2.6, 3.2, 8), (0, 10, -18), 58, RUMBLE(0, 60)),
  vfx=[{"type": "yeti", "path": [{"f": 0, "pos": [0, -26]}, {"f": 90, "pos": [0, -18]}], "size": 1.6, "acts": [{"f": 0, "v": "chest"}]}, snowfall()], sfx=[{"type": "thunder", "at": 4, "gain": -4}], punch=[W("straight at you")], **NIGHTT)
S("a1_alone", W("And your whole town"), [A("pip", 0, 0, 0, "scream")], close(0, 0, 0.8, push=0.14), vfx=[snowfall()], sound="hit", **NIGHTT)
shots[:0] = shots[-2:]
del shots[-2:]

finish("warm-snowman", names=["Bianca"], keys=["comes alive", "knights", "wizards", "potato", "warm", "footprints", "woke up", "yeti", "exploded into powder", "white fur", "baby yeti", "knelt", "nodded", "I never build it"])
