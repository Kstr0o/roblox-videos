"""Builds story.json for "glow-hands" (the crush story of the 15/12 batch): hands glow gold when they touch your person's."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
GD = "#ffd870"
PARTY = look(sky=("#120a24", "#2a1640"), hemi=1.7, keyI=2.0, bloom=0.6, tint=(1.05, 0.96, 1.08), hemiSky="#d0a8f0", keyColor="#ffe6f0", fog="#2a1a3a")
GOLDP = look(sky=("#2a1a08", "#6a4a18"), hemi=1.9, keyI=2.2, bloom=0.75, tint=(1.12, 1.02, 0.86), hemiSky="#ffe0a0", keyColor="#fff0c8", fog="#4a3418")
TUNNEL = look(sky=("#050508", "#101018"), hemi=0.7, keyI=0.8, bloom=0.5, tint=(0.95, 0.95, 1.05), hemiSky="#6a7090", fog="#0a0a10", density=0.006)
lit = lambda f=0, v=0.6: {"glow": [{"f": f, "v": v}], "glowColor": GD}

# gym dressing: party lights on strings, the sign by the door, the snack table
LIGHTS = props(*[box((x, 13.5 - abs(x) * 0.05, z), (0.5, 0.5, 0.5), c, glow=1.0) for z in (-14, -6, 2) for x, c in zip(range(-20, 21, 4), ["#ff6ad0", "#6ad8ff", "#ffd870"] * 4)],
               *[box((0, 13.6, z), (42, 0.08, 0.08), "#2a2a2a") for z in (-14, -6, 2)])
SIGN = props(box((-12, 7.4, -19.3), (8.4, 3.4, 0.3), "#1a1430", text="HIGH FIVE\nAT YOUR OWN RISK", textColor="#ffd870", glow=0.9, trim="#ff6ad0"))
SNACKS = props(box((11, 1.4, -8), (7, 0.3, 3), "#f4f2ee"), box((11, 0.6, -8), (6.6, 1.2, 2.6), "#c03a5a"),
               cyl((9, 2.0, -8), (0.6, 1.0), "#ff8a3a"), cyl((11, 2.0, -8), (0.8, 0.5), "#f4e0a0"), cyl((13, 2.0, -8), (0.6, 1.0), "#6ad8ff"))
GYM = dict(set="gym", lookName="NIGHT_BLUE", look_=PARTY)
dancers = lambda mood="cheer", cheer=0.5: [{"palette": "water", "count": 40, "area": [-18, -17, 18, -10], "facing": 0, "cheer": cheer, "mood": mood, "seed": 4}]
HALL = dict(set="schoolHallway", lookName="INTERIOR_BRIGHT")
POSTER = props(box((-4.2, 6.2, -34.6), (6, 3.2, 0.2), "#2a1a4a", text="SPRING DANCE\nFRIDAY", textColor="#ff9ad8", glow=0.6, trim="#ffd870"))
UMB = lambda x, z, open_=True: props(cyl((x + 1.4, 3.6, z), (0.06, 4.4), "#1a1a1a"), *( [cyl((x + 1.4, 6.0, z), (2.6, 0.35), "#2a3a8a"), cyl((x + 1.4, 6.3, z), (1.2, 0.3), "#2a3a8a")] if open_ else [cyl((x + 1.4, 5.0, z), (0.35, 2.4), "#2a3a8a")]))
BUSX, BUSZ = -24, -10
ARCH = props(box((BUSX + 13, 7, BUSZ), (2, 14, 24), "#4a4440"), box((BUSX + 22, 9, BUSZ), (16, 18, 26), "#2a2624"),
             box((BUSX + 13.5, 6, BUSZ), (2.2, 9, 9), "#050505"), box((BUSX + 13, 15, BUSZ), (3, 2, 26), "#6a5a4a"))

# ================================================================== shots
c = W("In this town")
S("00_rule", c, [A("pip", 0, 2, 8, "worried", faces=[(W("both hands glow"), "neutralTalk")], talk=True, look=[0.03, 0]),
                 A("ryn", -3.4, -9, 60, "blushing", clips=[("reachForward", -10)], **lit()), A("otis", -1.2, -9, -60, "happyArcs", clips=[("reachForward", -10)], **lit())],
  cam((2.4, 4.6, 12.5), (-0.8, 4.2, -4), (1.9, 4.6, 11.2), (-0.8, 4.2, -4), 46), vfx=[POSTER, aura(-2.3, -9, GD, sparks=18, count=8, height=5)], sound="hit", **HALL)
c = W("You see, everyone")
S("01_everyone", c, [A("ryn", -3.4, -9, 60, "happyArcs", **lit()), A("otis", -1.2, -9, -60, "bigHappy", **lit()), A("pip", 4, 2, -150, "worried")],
  cam((7, 9, 12), (-2, 3.6, -9), (5.5, 8.5, 10), (-2, 3.6, -9), 50), vfx=[POSTER, aura(-2.3, -9, GD, sparks=24, count=10, height=6)], sound="whoosh", **HALL)
c = W("I'm fifteen")
S("02_fifteen", c, [A("pip", 0, 0, -6, "deadpan", faces=[(W("never glowed"), "worried")], clips=[("reachForward", W("My hands"))], talk=True)], close(0, 0, -1.0), punch=[W("fifteen")], **HALL)
c = W("My mom found")
S("03_parents", c, [A("mom", -1.4, -4.6, 20, "dotSmile", clips=[("sit", -10)]), A("dad", 1.4, -4.6, -20, "happyArcs", clips=[("sit", -10)])],
  cam((5, 5.2, 9), (0, 3.2, -5), (4.2, 5.2, 7.8), (0, 3.2, -5), 44), set="livingRoom", lookName="INTERIOR_BRIGHT", sound="whoosh", sfx=[{"type": "transition", "at": 0}])
c = W("They still glow")
f = fr(W("fight over"), c)
S("04_remote", c, [A("mom", -1.4, -4.6, 30, "angryTalk", clips=[("sit", -10), ("reachForward", W("fight over"))], **lit(f, 0.7)),
                   A("dad", 1.4, -4.6, -30, "laugh", clips=[("sit", -10), ("reachForward", W("fight over"))], **lit(f, 0.7))],
  cam((0.2, 4.4, 4.6), (0, 3.2, -4.6), (0.2, 4.2, 3.8), (0, 3.1, -4.6), 40), set="livingRoom", lookName="INTERIOR_BRIGHT",
  vfx=[props(box((0, 2.9, -3.2), (1.4, 0.3, 0.5), "#1a1a1a")), {"type": "burst", "pos": [0, 3.0, -3.4], "color": GD, "at": f, "count": 18, "core": 3, "ringSize": 3}],
  sfx=[{"type": "pop_soft", "word": W("fight over")}], punch=[W("remote")])
c = W("So I made a list")
LIST = props(box((-3, 6.4, -9.6), (5.2, 4.2, 0.2), "#f4efe2", text="MY LIST\n1. NOVA\n2. ASH\n3. THEO", textColor="#2a2a3a", trim="#e86aa8"))
S("05_list", c, [A("pip", 0.9, -6.2, 200, "neutralTalk", clips=[("thinking", -10)], faces=[(W("Three names"), "smug")])],
  cam((-0.5, 5.0, 6), (-1.2, 5.2, -9), (-0.8, 5.0, 4.8), (-1.2, 5.4, -9), 44), set="bedroom", lookName="NIGHT_BLUE", look_=look(hemi=1.6, keyI=1.8), vfx=[LIST], sound="hit")
c = W("Nova, the new")
S("06_nova", c, [A("nova", 0, 0, -10, "bigHappy", badge="*", badgeColor="#ffd870", look=[0.03, 0])], close(0, 0, 1.0), sound="whoosh", **HALL)
c = W("She wears a star")
S("07_nova_laugh", c, [A("nova", -2.2, -2, 30, "laugh", faces=[(W("Even the bad"), "happyArcs")], badge="*", badgeColor="#ffd870"), A("pip", 2.4, -1, -40, "smug", faces=[(W("Even the bad"), "awkward")], talk=[W("laughs at"), W("my jokes") + 1])],
  med(0, -1.5, side=1, dist=12.5), **HALL)
c = W("Ash, the class")
S("08_ash", c, [A("ash", 0, 0, 8, "angryTalk", faces=[(W("president"), "smug")], clips=[("armsCrossed", -6)])], close(0, 0, -1.0), vfx=[UMB(-3.2, 0, False)], sound="whoosh", **HALL)
c = W("He carries an umbrella")
S("09_umbrella", c, [A("ash", 0, -2, 0, "deadpan", faces=[(W("Even when"), "smug")])], med(0, -2, side=-2, dist=13, y=4.4),
  set="schoolFront", lookName="DAY_SUN", vfx=[UMB(0, -2)], shadow={"focus": [0, 0, -6], "extent": 40}, punch=[W("umbrella")])
c = W("And Theo")
S("10_theo", c, [A("theo", 0, 0, -8, "dotSmile", faces=[(W("best friend"), "happyArcs")], look=[0.03, 0])], close(0, 0, 1.0), sound="hit", **HALL)
c = W("He wears gloves")
S("11_gloves", c, [A("theo", 0, 0, 0, "dotSmile", clips=[("presentPlate", -6)])], cam((1.2, 3.6, 8.5), (-0.4, 3.2, 0), (1.0, 3.6, 7.6), (-0.4, 3.2, 0), 36),
  set="schoolFront", lookName="DAY_SUN", sfx=[{"type": "click", "word": W("Even in July")}], punch=[W("gloves")])
c = W("He says his hands")
S("12_cold", c, [A("theo", 0, -2, 14, "awkward", clips=[("shrugOut", W("get cold"))], talk=True), A("pip", -3.6, -1, 50, "deadpan")], med(-1, -1.5, side=1.5, dist=12),
  set="schoolFront", lookName="DAY_SUN")
c = W("I remember the trip")
S("13_trip", c, [], cam((BUSX - 4, 8, BUSZ + 26), (BUSX + 4, 3, BUSZ), (BUSX - 1, 7, BUSZ + 22), (BUSX + 5, 3, BUSZ), 46), set="schoolFront", lookName="GOLDEN_HOUR",
  sound="whoosh", sfx=[{"type": "transition", "at": 0}])
c = W("Our bus drove")
S("14_tunnel", c, [], cam((BUSX - 10, 6, BUSZ + 18), (BUSX + 13, 5, BUSZ), (BUSX - 6, 6, BUSZ + 16), (BUSX + 14, 5, BUSZ), 46), set="schoolFront", lookName="DUSK_MAGENTA",
  vfx=[ARCH], punch=[W("tunnel")])
c = W("I was scared")
f = fr(W("grabbed"), c)
S("15_grab", c, [A("pip", -1.4, 0, 20, "worried", faces=[(W("shut my eyes"), "deadpan")], clips=[("reachForward", W("grabbed"))], blink=False),
                 A("theo", 1.4, 0, -20, "blank", faces=[(W("grabbed"), "blushing")], clips=[("reachForward", W("grabbed"))])],
  cam((0, 4.3, 8.6), (0, 3.9, 0), (0, 4.3, 7.6), (0, 3.9, 0), 42), set="schoolFront", lookName="NIGHT_BLUE", look_=TUNNEL,
  vfx=[props(box((0, 2.0, -1.6), (7, 4, 0.6), "#5a2a2a"), box((-5, 5, 0), (0.3, 3, 6), "#0a0a10"))], sfx=[{"type": "riser", "word": W("grabbed"), "lead": 1.0, "gain": -6}])
c = W("For one second")
f = fr(W("gold"), c)
S("16_bus_gold", c, [], cam((BUSX - 2, 7, BUSZ + 20), (BUSX + 13, 5, BUSZ), (BUSX, 7, BUSZ + 18), (BUSX + 13, 5, BUSZ), 46, SHAKE_HIT(f)), set="schoolFront", lookName="DUSK_MAGENTA",
  vfx=[ARCH, {"type": "flash", "at": f, "dur": 10, "peak": 0.6, "color": "#ffe8a0"}, {"type": "burst", "pos": [BUSX + 13, 5, BUSZ + 4], "color": GD, "at": f, "count": 40, "ringSize": 9, "core": 8}],
  sound="hit", sfx=[{"type": "bell_pop", "at": f}], punch=[W("gold")])
c = W("Nobody knew why")
S("17_why", c, [A("pip", 0, 0, 10, "blank", faces=[(W("why"), "dizzy")], look=[0.04, -0.02])], close(0, 0, 1.0), set="schoolFront", lookName="DAY_SUN")
c = W("The next morning")
S("18_morning_gloves", c, [A("theo", -8, -2, None, "happyArcs", clips=[("walk", -100)], to=[0, -2])], cam((-5, 5, 13), (-7, 3.8, -2), (1, 5, 13), (-1, 3.8, -2), 44),
  set="schoolFront", lookName="DAY_SUN", sfx=[{"type": "whoosh_short", "at": 4}], punch=[W("gloves")])
c = W("Then came the spring")
S("19_dance", c, [], cam((0, 12, 30), (0, 5, -10), (0, 9, 24), (0, 5, -10), 54), vfx=[LIGHTS, SIGN, SNACKS], crowds=dancers(), sound="whoosh",
  sfx=[{"type": "transition", "at": 0}, {"type": "crowd_cheer", "dur": "shot", "gain": -10}], **GYM)
c = W("The gym was full")
S("20_lights", c, [A("pip", 0, 4, 180, "starStruck", faces=[(W("lights"), "bigHappy")])], cam((2, 3.0, 12), (0, 9, -10), (1.6, 3.0, 10.5), (0, 10, -10), 50),
  vfx=[LIGHTS, SNACKS, embers((0, 10, -6), (40, 8, 20), ("#ffd0f0", "#ff6ad0"), 160)], crowds=dancers(), **GYM)
c = W("A sign by the door")
S("21_sign", c, [], cam((-8, 6.6, -9), (-12, 7.2, -19), (-9, 6.8, -11), (-12, 7.3, -19), 42), vfx=[LIGHTS, SIGN], crowds=dancers(), punch=[W("own risk")], sfx=[{"type": "pop_soft", "word": W("High five")}], **GYM)
c = W("Nova first")
S("22_nova_first", c, [A("pip", -2.2, 0, 60, "angryTalk", clips=[("handUpQuickL", W("raised"))], talk=True), A("nova", 2.2, 0, -60, "bigHappy", badge="*", badgeColor="#ffd870")],
  med(0, 0, side=1, dist=12), vfx=[LIGHTS], crowds=dancers(), sound="hit", **GYM)
c = W("She slapped it")
f = fr(W("slapped"), c)
S("23_slap", c, [A("pip", -1.6, 0, 40, "nervous", faces=[(W("Nothing"), "deadpan")], clips=[("handUpQuickL", -10)]), A("nova", 1.6, 0, -40, "laugh", clips=[("handUpQuick", W("slapped"))], badge="*", badgeColor="#ffd870")],
  med(0, 0, dist=11, y=4.2, shake=SHAKE_HIT(f)), vfx=[LIGHTS, {"type": "burst", "pos": [0, 6.0, 0.4], "color": "#ffffff", "at": f, "count": 8, "core": 1, "ringSize": 1.2, "light": 2}],
  crowds=dancers(), sfx=[{"type": "pop_b", "at": f}], punch=[W("Nothing")], **GYM)
c = W("She just laughed")
S("24_ran_off", c, [A("nova", 0, 0, None, "laugh", clips=[("runLeaning", -100)], to=[9, -6], badge="*", badgeColor="#ffd870"), A("bandboy", 10, -7, -120, "happyArcs")],
  cam((-2, 5, 12), (2, 3.8, -2), (0, 5, 10), (7, 3.8, -5), 46), vfx=[LIGHTS, SNACKS], crowds=dancers(), sfx=[{"type": "whoosh_short", "at": 3}], **GYM)
c = W("When he took her")
f = fr(W("lit up"), c)
S("25_they_lit", c, [A("nova", -1.2, 0, 60, "inLove", clips=[("reachForward", -6)], badge="*", badgeColor="#ffd870", glow=[{"f": f, "v": 0}, {"f": f + 6, "v": 0.7}], glowColor=GD),
                     A("bandboy", 1.2, 0, -60, "blushing", clips=[("reachForward", -6)], glow=[{"f": f, "v": 0}, {"f": f + 6, "v": 0.7}], glowColor=GD)],
  med(0, 0, side=1.5, dist=11, y=4.2), vfx=[LIGHTS, aura(0, 0, GD, start=f, sparks=30, count=12, height=7), {"type": "burst", "pos": [0, 3.0, 0.4], "color": GD, "at": f, "count": 24}],
  crowds=dancers(), sfx=[{"type": "bell_pop", "at": f}], punch=[W("lit up")], **GYM)
c = W("Ash next")
f = fr(W("Slap"), c)
S("26_ash", c, [A("pip", -1.6, 0, 40, "angryFrown", faces=[(W("Nothing", 1), "deadpan")], clips=[("handUpQuickL", W("Slap"))]), A("ash", 1.6, 0, -40, "deadpan", clips=[("handUpQuick", W("Slap"))])],
  med(0, 0, dist=11, y=4.2, shake=SHAKE_HIT(f)), vfx=[LIGHTS, {"type": "burst", "pos": [0, 6.0, 0.4], "color": "#ffffff", "at": f, "count": 8, "core": 1, "ringSize": 1.2, "light": 2}],
  crowds=dancers(), sound="hit", sfx=[{"type": "pop_b", "at": f}], **GYM)
c = W("He looked relieved")
S("27_relieved", c, [A("ash", 0, 0, -12, "awkward", faces=[(W("relieved"), "happyArcs")])], close(0, 0, 1.0), vfx=[LIGHTS], **GYM)
c = W("He opened his umbrella")
f = fr(W("Gold light"), c)
S("28_umbrella_glow", c, [A("ash", -1.2, -2, 50, "blushing", glow=[{"f": f, "v": 0.7}], glowColor=GD), A("chessgirl", 1.2, -2, -50, "inLove", glow=[{"f": f, "v": 0.7}], glowColor=GD)],
  med(0, -2, side=-2, dist=13, y=4.6), vfx=[LIGHTS, UMB(-1.4, -2), aura(0, -2, GD, start=f, sparks=40, count=16, height=4, radius=3)], crowds=dancers(),
  sfx=[{"type": "pop_soft", "word": W("opened")}, {"type": "bell_pop", "word": W("Gold light")}], punch=[W("leaked")], **GYM)
c = W("That left Theo")
S("29_left_theo", c, [A("theo", 11, -5, -40, "worried", clips=[("shyBehind", -10)])], cam((4, 5.2, 8), (11, 3.8, -5), (7.5, 4.8, 3), (11, 3.8, -5), 40), vfx=[LIGHTS, SNACKS],
  crowds=dancers("calm", 0.2), sound="hit", sfx=[{"type": "riser_fear", "at": 0, "gain": -8}], punch=[W("Theo")], **GYM)
c = W("He was by the snack")
S("30_pockets", c, [A("theo", 11, -5, -50, "worried", clips=[("shyBehind", -10)], look=[-0.03, 0.02]), A("pip", 6.5, -2, 40, "neutralTalk")], med(9, -3.5, side=-3, dist=12),
  vfx=[LIGHTS, SNACKS], crowds=dancers("calm", 0.2), **GYM)
TX, PXX = 2.0, -2.0     # the talk by the snack table
c = W("High five", 1)
S("31_high_five", c, [A("pip", PXX, 0, 30, "smug", clips=[("handUpQuickL", -4)], talk=True)], close(PXX, 0, -1.0), vfx=[LIGHTS], **GYM)
c = W("No he said")
S("32_no", c, [A("theo", TX, 0, -30, "angryFrown", clips=[("shyBehind", -10)], talk=[W("No he said"), W("No he said")])], close(TX, 0, 1.0), vfx=[LIGHTS], sound="hit", punch=[W("No he said")], **GYM)
c = W("Theo. Just one")
S("33_just_one", c, [A("pip", PXX, 0, 30, "puppyEyes", talk=True)], close(PXX, 0, -1.0, push=0.1), vfx=[LIGHTS], **GYM)
c = W("He looked at the floor")
S("34_floor", c, [A("theo", TX, 0, -20, "worried", clips=[("sadSlump", -6)], look=[0, 0.05])], med(TX, 0, side=2, dist=11, y=3.8), vfx=[LIGHTS],
  crowds=dancers("calm", 0.1), sfx=[{"type": "clock_tick", "at": 8, "gain": -8}], **GYM)
c = W("Then he pulled off")
f = fr(W("one glove"), c)
S("35_glove", c, [A("theoBare", TX, 0, -40, "nervous", clips=[("presentPlate", W("pulled off"))])], med(TX, 0, side=1.5, dist=10, y=3.6),
  vfx=[LIGHTS, props(box((TX - 2.6, 0.15, 1.4), (0.6, 0.25, 0.9), "#141418"))], sound="hit", sfx=[{"type": "whoosh_short", "word": W("pulled off")}], punch=[W("glove")], **GYM)
c = W("It was my hand")
S("36_my_hand", c, [A("theoBare", TX, 0, -20, "blushing", faces=[(W("In the tunnel"), "worried")], talk=[W("It was my hand"), W("my hand") + 1])], close(TX, 0, 1.0),
  vfx=[LIGHTS, {"type": "flash", "at": fr(W("In the tunnel"), c), "dur": 8, "peak": 0.35, "color": "#ffe8a0"}], sound="whoosh", punch=[W("tunnel")], **GYM)
c = W("Eight years")
S("37_eight_years", c, [A("pip", PXX, 0, 20, "hollowShock", faces=[(W("He wore"), "blank")], look=[0.04, 0])], close(PXX, 0, -1.0), vfx=[LIGHTS], punch=[W("Eight years")], **GYM)
c = W("So I wouldn't feel")
S("38_pick_him", c, [A("theoBare", TX, 0, -50, "worried", clips=[("sadSlump", -10)]), A("pip", PXX, 0, 50, "crying")], med(0, 0, side=1.5, dist=11.5), vfx=[LIGHTS],
  crowds=dancers("calm", 0.1), **GYM)
c = W("I didn't raise my hand")
f = fr(W("I just took"), c)
S("39_took", c, [A("pip", -1.0, 0, 80, "neutralTalk", faces=[(W("I just took"), "blushing")], clips=[("reachForward", W("I just took"))]),
                 A("theoBare", 1.0, 0, -80, "worried", faces=[(W("I just took"), "inLove")], clips=[("reachForward", W("I just took"))])],
  cam((0, 4.0, 7.2), (0, 3.4, 0), (0, 4.0, 6.4), (0, 3.4, 0), 40), vfx=[LIGHTS], sfx=[{"type": "riser", "word": W("I just took"), "lead": 1.4, "gain": -3}], punch=[W("took his")], **GYM)
c = W("The whole gym turned")
f = fr(W("gold"), c)
S("40_gym_gold", c, [A("pip", -1.0, 0, 80, "blushing", clips=[("reachForward", -20)], glow=[{"f": 0, "v": 0.8}], glowColor=GD),
                     A("theoBare", 1.0, 0, -80, "inLove", clips=[("reachForward", -20)], glow=[{"f": 0, "v": 0.8}], glowColor=GD)],
  cam((0, 16, 32), (0, 4, -2), (0, 12, 24), (0, 4, -2), 54, SHAKE_HIT(f)), set="gym", lookName="NIGHT_BLUE", look_=GOLDP,
  vfx=[LIGHTS, SIGN, SNACKS, aura(0, 0, GD, height=16, count=40, sparks=70, radius=2.4), circle(0, 0, GD, r=14, spin=0.4), {"type": "flash", "at": max(0, f - 2), "dur": 12, "peak": 0.7, "color": "#fff0c0"},
       embers((0, 8, -4), (60, 16, 40), count=500)], crowds=dancers("stunned", 0), sound="hit", sfx=[{"type": "bell", "at": f, "gain": 0}], punch=[W("gold")])
c = W("The music stopped")
S("41_music", c, [], cam((-2, 3.4, 6), (0, 9, -14), (-1.4, 3.4, 4.5), (0, 9.4, -14), 50), set="gym", lookName="NIGHT_BLUE", look_=GOLDP,
  vfx=[LIGHTS, embers((0, 8, -6), (40, 12, 20), count=260)], crowds=dancers("stunned", 0), sfx=[{"type": "pop_soft", "at": 0}], punch=[W("jealous")])
c = W("Nova screamed")
S("42_scream", c, [A("nova", -2.4, -4, 20, "scream", badge="*", badgeColor="#ffd870", clips=[("armsUp", W("screamed"))]), A("ash", 2.4, -4, -20, "hollowShock", clips=[("shrugOut", W("dropped"))])],
  med(0, -4, dist=12.5, y=4.2), set="gym", lookName="NIGHT_BLUE", look_=GOLDP, vfx=[LIGHTS, props(cyl((3.6, 0.4, -2.6), (1.6, 0.3), "#2a3a8a", rotX=70))], sfx=[{"type": "pop_c", "word": W("dropped")}])
c = W("Theo laughed so hard")
S("43_laugh_cry", c, [A("theoBare", 0, 0, -12, "laugh", faces=[(W("he cried"), "crying")], glow=[{"f": 0, "v": 0.6}], glowColor=GD)], close(0, 0, 1.0),
  set="gym", lookName="NIGHT_BLUE", look_=GOLDP, vfx=[LIGHTS, embers((0, 6, 0), (14, 10, 10), count=120)])
c = W("Now he only wears")
S("44_now", c, [A("theo", -1.4, 0, 30, "happyArcs", clips=[("walk", -100)], to=[-1.4, -6]), A("pip", 1.4, 0, -30, "bigHappy", clips=[("walk", -100)], to=[1.4, -6])],
  cam((0, 5, 12), (0, 3.6, -2), (0, 5, 7), (0, 3.6, -7), 44), set="snowVillage", lookName="DAY_COOL", vfx=[{"type": "embers", "count": 300, "box": [40, 20, 30], "centre": [0, 10, -4], "size": 0.2, "gain": 0.8, "rise": -0.04, "hot": "#ffffff", "cool": "#dfefff"}],
  sound="whoosh", sfx=[{"type": "transition", "at": 0}], punch=[W("actually cold")])
c = W("Did you guess")
S("45_guess", c, [A("pip", 0, 0, -6, "smug", clips=[("pointYou", W("guess"))], talk=True)], close(0, 0, -1.0), set="snowVillage", lookName="DAY_COOL", punch=[W("him")])

finish("glow-hands", names=["Nova", "Ash", "Theo"], keys=["glow gold", "never glowed", "gloves", "turned gold", "Nothing", "lit up", "my hand", "Eight years", "took his"])

