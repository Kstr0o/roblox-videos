"""Builds story.json for "cat-shadow" (15/12 batch): your shadow shows the hero you'll become; mine was a small cat."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
K = "#07070c"                                                   # shadow black
GLOW = "#c8ff6a"                                                # the cat's eyes
SCHOOL = dict(set="schoolFront", lookName="GOLDEN_HOUR", setParams={"bus": False}, shadow={"focus": [0, 0, -10], "extent": 50})
DUSK = look(sky=("#141a3a", "#5a3a5a"), hemi=1.4, keyI=1.6, bloom=0.55, tint=(0.98, 0.98, 1.08), hemiSky="#8a90c0", keyColor="#c8c8ff", fog="#1c2040", haze="#4a3a5a", ground="#1a1a24")
DARK = look(sky=("#0c0e24", "#2a2450"), hemi=0.6, keyI=0.5, bloom=0.8, tint=(0.92, 0.95, 1.12), hemiSky="#5a6090", keyColor="#8a90c0", fog="#14142c", density=0.006, haze="#2a2450", ground="#08080c")
WOODS = dict(set="forest", lookName="NIGHT_BLUE", look_=DUSK, setParams={"tent": False}, shadow={"focus": [0, 0, -6], "extent": 50})
BLACK = dict(set="forest", lookName="NIGHT_BLUE", look_=DARK, setParams={"tent": False})


def cat_shadow(x, z, s=1.0, yaw=0):
    """a small flat cat shadow on the ground in front of its owner, nose toward +Z"""
    f = lambda dx, dz, w, d: box((x + dx * s, 0.03, z - dz * s), (w * s, 0.02, d * s), K)
    return props(f(0, -1.0, 1.0, 1.8), f(0, -2.2, 0.8, 0.7), f(-0.25, -2.7, 0.22, 0.35), f(0.25, -2.7, 0.22, 0.35), f(0.55, 0.2, 0.18, 1.2), f(0.8, 0.9, 0.18, 0.6))


def knight_shadow(x, z):
    """Dax's knight: a long shadow across the yard and up the school wall, with a sword"""
    return props(box((x, 0.03, z - 17), (2.6, 0.02, 34), K), box((x, 0.03, z - 34), (3.4, 0.02, 4), K), box((x, 9, -31.6), (3.0, 18, 0.1), K),
                 box((x, 19.5, -31.6), (3.6, 3.4, 0.1), K), box((x + 4.5, 12, -31.6), (0.7, 16, 0.1), K, rotZ=-35), box((x + 3.0, 6.8, -31.6), (3, 0.6, 0.1), K, rotZ=-35))


def wolf_shadow(x, z):
    return props(box((x, 0.03, z - 5), (1.6, 0.02, 8), K), box((x, 0.03, z - 10), (2.4, 0.02, 3.2), K), box((x - 0.8, 0.03, z - 12), (0.5, 0.02, 1.4), K), box((x + 0.8, 0.03, z - 12), (0.5, 0.02, 1.4), K),
                 box((x + 1.2, 0.03, z - 1.5), (0.6, 0.02, 3), K))


def big_cat(x, z, s=1.0, yaw_side=0):
    """the cat standing up out of the dark: black blocks with two green eyes (s=1 is about 9 studs at the head)"""
    b = lambda px, py, pz, w, h, d, c=K, **kw: box((x + px * s, py * s, z + pz * s), (w * s, h * s, d * s), c, **kw)
    return props(b(0, 3.2, -1.5, 4.2, 3.6, 6.4), b(0, 6.4, 1.6, 3.6, 3.2, 3.0), b(-1.2, 8.4, 1.6, 0.9, 1.2, 0.9), b(1.2, 8.4, 1.6, 0.9, 1.2, 0.9),
                 b(-1.4, 1.0, 1.2, 0.9, 2.2, 0.9), b(1.4, 1.0, 1.2, 0.9, 2.2, 0.9), b(-1.4, 1.0, -4, 0.9, 2.2, 0.9), b(1.4, 1.0, -4, 0.9, 2.2, 0.9),
                 b(0.9, 5.4, -5.2, 0.6, 4.6, 0.6, rotX=-25), b(-0.8, 6.8, 3.12, 0.8, 0.5, 0.1, GLOW, glow=1.0), b(0.8, 6.8, 3.12, 0.8, 0.5, 0.1, GLOW, glow=1.0))


LAMPS = lambda on=True: props(*[it for x in (-14, 14) for z in (6, -6) for it in (cyl((x, 4, z), (0.15, 8), "#2a2a30"), box((x, 8.2, z), (1.2, 0.5, 1.2), "#fff2c0" if on else "#2a2a30", glow=0.9 if on else 0))])
hollows = lambda walk=0.03, count=60, yaw=0, area=(-30, -60, 30, -24): {"type": "shade", "count": count, "area": list(area), "walk": walk, "yaw": yaw, "size": 1.0, "eyes": "#e8f0ff"}
town = lambda mood="calm": [{"palette": "water", "count": 40, "area": [-18, 0, 18, 6], "facing": 180, "cheer": 0, "mood": mood, "seed": 5}]

# ================================================================== shots
c = W("In this town")
S("00_rule", c, [A("pip", 1.5, 6, 0, "neutralTalk", faces=[(W("hero you will become"), "starStruck")], talk=True), A("dax", -4, 2, 10, "smug")],
  cam((3, 4.6, 16), (-0.6, 5.6, -10), (2.6, 4.6, 14.4), (-0.6, 6.0, -10), 52), vfx=[knight_shadow(-4, 2), cat_shadow(1.5, 6)], sound="hit", **SCHOOL)
c = W("You see, it grows")
S("01_twelve", c, [A("pip", 0, 0, -6, "neutralTalk", faces=[(W("Knights"), "smug")], talk=True)], close(0, 0, -1.0), sfx=[{"type": "pop_soft", "word": W("Knights")}, {"type": "pop_soft", "word": W("wolves")}, {"type": "pop_soft", "word": W("giants")}], **SCHOOL)
c = W("Whatever is inside")
S("02_inside", c, [], cam((0, 30, 10), (0, 0, -10), (0, 34, 6), (0, 0, -12), 50), vfx=[knight_shadow(-4, 2), wolf_shadow(5, 2), cat_shadow(1.5, 6)],
  crowds=[{"palette": "water", "count": 18, "area": [-14, 4, 14, 10], "facing": 180, "cheer": 0, "mood": "calm", "seed": 3}], sfx=[{"type": "whoosh_air", "at": 0}], **SCHOOL)
c = W("Dax got a knight")
S("03_dax", c, [A("dax", -4, 2, 20, "smug", faces=[(W("knight"), "evilGrin")], clips=[("castUpBoth", W("knight"))])], close(-4, 2, 1.0), sound="hit", punch=[W("knight")], **SCHOOL)
c = W("His shadow was taller")
S("04_taller", c, [A("dax", -4, 2, 180, "smug")], cam((2, 2.2, 10), (-4, 14, -31), (2, 2.0, 8), (-4, 17, -31), 56), vfx=[knight_shadow(-4, 2)],
  sfx=[{"type": "riser", "at": 0, "gain": -6}], punch=[W("taller than the school")], **SCHOOL)
c = W("Pia got a wolf")
S("05_pia", c, [A("pia", 5, 2, -20, "happyArcs", clips=[("wave", -4)])], cam((9, 5, 12), (5, 2.6, -4), (8, 5, 10.5), (5, 2.6, -4), 46), vfx=[wolf_shadow(5, 2)], punch=[W("wolf")], **SCHOOL)
c = W("The twins next door")
S("06_twins", c, [], cam((0, 9, 18), (0, 3, -8), (0, 8, 15), (0, 3, -8), 52), vfx=[props(box((-8, 0.03, -6), (6, 0.02, 14), K), box((-6, 0.03, -14), (10, 0.02, 4), K), box((8, 0.03, -6), (6, 0.02, 14), K), box((10, 0.03, -14), (10, 0.02, 4), K))],
  crowds=[{"palette": "water", "count": 2, "area": [-9, 1, 9, 2], "facing": 0, "cheer": 0.4, "mood": "cheer", "seed": 7}], punch=[W("dragons")], **SCHOOL)
c = W("My shadow was a cat")
S("07_cat", c, [A("pip", 1.5, 6, 0, "blank", faces=[(W("A small one"), "deadpan")])], cam((3.4, 4.2, 15), (1.5, 2.0, 6.5), (3.0, 4.0, 14), (1.5, 1.8, 6.5), 42), vfx=[cat_shadow(1.5, 6)],
  sfx=[{"type": "pop_soft", "word": W("cat")}], punch=[W("cat")], **SCHOOL)
c = W("Everyone laughed")
S("08_laughed", c, [A("dax", -2.6, 4, 60, "laugh", clips=[("pointSide", -4)]), A("pia", 5, 2, -40, "laugh")], med(1, 4, dist=14, y=4.0), vfx=[cat_shadow(1.5, 6)], crowds=[{"palette": "water", "count": 16, "area": [-14, -2, 14, 0], "facing": 0, "cheer": 0.6, "mood": "cheer", "seed": 3}],
  sound="hit", sfx=[{"type": "crowd_cheer", "dur": "shot", "gain": -8}], **SCHOOL)
c = W("Dax put his foot")
S("09_tail", c, [A("dax", 3.6, 7.2, -60, "evilGrin", faces=[(W("Here, kitty"), "smug")], talk=[W("Here, kitty"), W("kitty")])], cam((-3.6, 4.6, 12.4), (2.6, 2.8, 6.4), (-3.0, 4.4, 11.6), (2.6, 2.8, 6.4), 46),
  vfx=[cat_shadow(1.5, 6)], sfx=[{"type": "pop_b", "word": W("foot")}], punch=[W("Here, kitty")], **SCHOOL)
c = W("At home, Mom")
S("10_mom", c, [A("mom", 0, -3, 10, "dotSmile", clips=[("shrugOut", W("shrugged"))])], cam((2, 4.8, 9), (0, 3.8, -3), (1.6, 4.8, 7.8), (0, 3.8, -3), 42), set="livingRoom", lookName="GOLDEN_HOUR",
  sound="whoosh", sfx=[{"type": "transition", "at": 0}])
c = W("Small shadows fit")
S("11_doors", c, [A("mom", 0, -3, 10, "smug", talk=[W("Small shadows"), W("small doors")])], close(0, -3, 1.0), set="livingRoom", lookName="GOLDEN_HOUR", punch=[W("small doors")])
c = W("Two weird things")
S("12_cloudy", c, [A("pip", 0, 0, 0, "blank", faces=[(W("nobody else"), "smug")])], cam((2, 3.6, 10), (0, 2, 2), (1.6, 3.4, 8.6), (0, 2, 2), 42), set="schoolFront", lookName="RAIN_OVERCAST",
  setParams={"bus": False}, vfx=[cat_shadow(0, 2.2), {"type": "rain", "count": 1200, "box": [20, 16, 8], "centre": [0, 8, 4], "length": 0.8, "opacity": 0.35}], punch=[W("cloudy days")])
c = W("And at night")
S("13_purring", c, [A("pip", 0, -4, 20, "worried", faces=[(W("purring"), "blank")], clips=[("sit", -10)], look=[0, 0.04])], cam((3, 4.2, 4), (0, 2.4, -5), (2.6, 4.0, 3.2), (0, 2.2, -5), 42), set="bedroom", lookName="NIGHT_BLUE",
  vfx=[{"type": "eyes", "count": 1, "box": [0.4, 0.1, 0.1], "centre": [0.2, 0.5, -4.2], "color": GLOW}], sfx=[{"type": "riser_fear", "word": W("purring"), "lead": 0.8, "gain": -10}], punch=[W("purring")])
c = W("Then came the longest night")
S("14_longest", c, [], cam((0, 12, 24), (0, 5, -20), (0, 11, 20), (0, 5, -20), 54), vfx=[LAMPS()], crowds=town(), sound="hit", sfx=[{"type": "transition", "at": 0}], punch=[W("Hollows")], **WOODS)
c = W("Every winter")
S("15_hollows", c, [], cam((0, 4, 6), (0, 8, -40), (0, 4, 3), (0, 9, -40), 48), vfx=[hollows(0.04, 40)], sfx=[{"type": "riser_fear", "at": 0, "gain": -6}], punch=[W("white eyes")], **WOODS)
c = W("They eat light")
S("16_eat", c, [A("dax", 0, 0, -10, "angryTalk", talk=False)], close(0, 0, 1.0), vfx=[LAMPS()], punch=[W("eat light")], **WOODS)
shots[-1]["actors"][0]["faces"].append({"word": W("push them back"), "v": "grittedAngry"})
c = W("The whole town stood")
S("17_edge", c, [A("dax", 0, 2, 180, "angryFrown", clips=[("castUpBoth", -4)])], cam((0, 12, 24), (0, 4, -10), (0, 11, 21), (0, 4, -10), 52),
  vfx=[LAMPS(), props(box((0, 0.03, -14), (3, 0.02, 30), K), box((0, 0.03, -30), (4, 0.02, 5), K))], crowds=town("stunned"), **WOODS)
c = W("Then the Hollows came")
S("18_came", c, [], cam((0, 12, 22), (0, 6, -30), (0, 11, 18), (0, 6, -30), 54), vfx=[LAMPS(), hollows(0.05, 160, area=(-36, -70, 36, -26))], crowds=town("stunned"), sound="hit",
  sfx=[{"type": "thunder", "at": 0, "gain": -8}], punch=[W("Hundreds")], **WOODS)
c = W("They swallowed")
S("19_swallowed", c, [], cam((-6, 6, 14), (14, 8, 6), (-5, 6, 12), (14, 8, 6), 46), vfx=[LAMPS(False), hollows(0.0, 6, area=(8, -4, 20, 2))], set="forest", lookName="NIGHT_BLUE",
  look_=look(sky=("#03040a", "#0a0c18"), hemi=0.8, keyI=0.8, bloom=0.7, hemiSky="#5a6090", keyColor="#8a90c0", fog="#05060c", density=0.008), setParams={"tent": False}, sfx=[{"type": "click", "at": 4}, {"type": "click", "at": 20}], punch=[W("one by one")])
c = W("When the last light")
S("20_dark", c, [A("dax", 0, 2, 0, "hollowShock")], med(0, 2, dist=12, y=4.0), vfx=[LAMPS(False)], sfx=[{"type": "pop_soft", "at": 4}], punch=[W("disappeared")], **BLACK)
c = W("Of course they did")
S("21_no_light", c, [A("pip", 0, 0, 0, "worried")], close(0, 0, -1.0), **BLACK)
c = W("Dax's knight was gone")
S("22_gone", c, [A("dax", 0, 0, -10, "scream", clips=[("armsUp", -4)])], close(0, 0, 1.0), punch=[W("gone")], **BLACK)
c = W("Everyone screamed")
S("23_screamed", c, [], cam((0, 12, 24), (0, 4, -6), (0, 11, 20), (0, 4, -6), 52), crowds=town("scared"), vfx=[hollows(0.03, 80, area=(-30, -40, 30, -14))], sound="hit", sfx=[{"type": "crowd_cheer", "dur": "shot", "gain": -6}], **BLACK)
c = W("But something was still")
S("24_purring", c, [], cam((1.4, 1.6, 6), (1.5, 0.6, 0), (1.4, 1.4, 4.6), (1.5, 0.6, 0), 40), vfx=[{"type": "eyes", "count": 1, "box": [0.3, 0.1, 0.1], "centre": [1.5, 0.6, 0], "color": GLOW}],
  sfx=[{"type": "riser", "at": 0, "gain": -8}], punch=[W("purring")], **BLACK)
c = W("My cat was still there")
S("25_there", c, [A("pip", 0, 3, 0, "blank", faces=[(W("total darkness"), "starStruck")])], cam((2.4, 3.0, 11), (0.6, 2.4, 1), (2.0, 2.8, 9.8), (0.6, 2.4, 1), 42), vfx=[big_cat(1.6, 0, 0.3)], punch=[W("still there")], **BLACK)
c = W("Because it was never")
S("26_never", c, [A("pip", 0, 0, 10, "smug", faces=[(W("chose to follow"), "dotSmile")], talk=True)], close(0, 0, -1.0), vfx=[{"type": "eyes", "count": 1, "box": [0.3, 0.1, 0.1], "centre": [2.6, 1.0, -1], "color": GLOW}], punch=[W("never a shadow")], **BLACK)
c = W("It stepped forward")
S("27_bigger", c, [A("pip", 0, 6, 180, "starStruck")], cam((4, 2.4, 14), (0, 6, -6), (4, 1.8, 13), (0, 10, -8), 54), vfx=[big_cat(0, -4, 0.9)], sound="whoosh",
  sfx=[{"type": "riser_burst", "word": W("Then bigger")}], punch=[W("bigger")], **BLACK)
c = W("Then it was taller")
S("28_trees", c, [A("pip", 0, 8, 180, "starStruck")], cam((6, 2, 26), (0, 18, -10), (5, 2, 24), (0, 22, -10), 58, RUMBLE(0, 40)), vfx=[big_cat(0, -10, 3.2)], punch=[W("taller than the trees")], **BLACK)
c = W("The Hollows stopped")
S("29_stopped", c, [], cam((0, 30, 34), (0, 6, -20), (0, 32, 32), (0, 6, -20), 56), vfx=[big_cat(0, -6, 3.2), hollows(0.0, 120, 180, area=(-36, -60, 36, -30))], sfx=[{"type": "pop_soft", "at": 4}], punch=[W("stopped")], **BLACK)
c = W("Dax yelled at me")
S("30_attack", c, [A("dax", -2, 2, 40, "angryTalk", clips=[("pointSide", -4)], talk=[W("Dax yelled"), W("attack")]), A("pip", 2, 2, -40, "deadpan", faces=[(W("I didn't"), "smug")])], med(0, 2, dist=12, y=4.0), **BLACK)
c = W("It just sat down")
S("31_sat", c, [], cam((10, 3, 18), (0, 16, -10), (8, 3, 16), (0, 16, -10), 56), vfx=[big_cat(0, -10, 3.2)], crowds=town("stunned"), punch=[W("looked at them")], **BLACK)
c = W("One by one, the Hollows bowed")
S("32_bowed", c, [], cam((0, 5, -2), (0, 6, -40), (0, 5, -5), (0, 6, -40), 50), vfx=[{"type": "shade", "count": 60, "area": [-30, -54, 30, -28], "walk": 0, "yaw": 0, "size": 0.7, "eyes": "#e8f0ff"}],
  sfx=[{"type": "whoosh_air", "at": 0}], punch=[W("bowed")], **BLACK)
c = W("Then they walked back")
S("33_back", c, [], cam((0, 6, 8), (0, 8, -40), (0, 6, 6), (0, 8, -40), 50), vfx=[hollows(0.1, 60, 180, area=(-30, -50, 30, -24))], punch=[W("woods")], **WOODS)
c = W("The lights came back")
S("34_lights", c, [A("pip", 0, -6, 10, "dotSmile", faces=[(W("like nothing happened"), "smug")])], med(0, -6, dist=11, y=4.0), vfx=[LAMPS(), cat_shadow(0.8, -6)], sound="hit", sfx=[{"type": "bell_pop", "at": 2}], **WOODS)
c = W("Dax didn't say")
S("35_foot_off", c, [A("dax", 3.6, 7.2, -60, "awkward", faces=[(W("For good"), "blushing")])], cam((-3.6, 4.6, 12.4), (2.6, 2.8, 6.4), (-3.0, 4.4, 11.6), (2.6, 2.8, 6.4), 46), vfx=[cat_shadow(1.5, 6), LAMPS()], punch=[W("For good")], **WOODS)
c = W("Now my cat sleeps")
S("36_now", c, [A("pip", 0, -4, 20, "dotSmile", clips=[("sit", -10)])], cam((3, 4.2, 4), (0, 2.4, -5), (2.6, 4.0, 3.2), (0, 2.2, -5), 42), set="bedroom", lookName="NIGHT_BLUE",
  vfx=[props(box((1.8, 0.3, -3.6), (1.0, 0.6, 1.6), K), box((1.8, 0.7, -2.7), (0.9, 0.7, 0.7), K)), {"type": "eyes", "count": 1, "box": [0.1, 0.1, 0.1], "centre": [1.8, 0.8, -2.3], "color": GLOW}],
  sfx=[{"type": "transition", "at": 0}], punch=[W("never come back")])

finish("cat-shadow", names=["Dax", "Pia"], keys=["hero you will become", "knight", "cat", "Here, kitty", "small doors", "purring", "Hollows", "eat light", "disappeared", "never a shadow", "taller than the trees", "bowed", "For good"])
