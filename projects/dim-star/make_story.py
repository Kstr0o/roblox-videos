"""Builds story.json for "dim-star" (15/12 batch): on the Ark, every kid gets a star; mine never moved (it was land)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
BRIDGE_L = look(sky=("#04060e", "#0c1430"), hemi=1.7, keyI=1.8, bloom=0.55, tint=(0.96, 1.0, 1.08), hemiSky="#c8d4f0", keyColor="#e8f0ff", fog="#101830", density=0.002)
RED_L = look(sky=("#0e0404", "#2a0808"), hemi=1.4, keyI=1.8, bloom=0.6, tint=(1.18, 0.82, 0.82), hemiSky="#ff6a5a", keyColor="#ff8a7a", fog="#2a0a0a", density=0.002)
SHIP = dict(set="spaceship", lookName="NIGHT_BLUE", look_=BRIDGE_L)
ALARM = dict(set="spaceship", lookName="NIGHT_BLUE", look_=RED_L)
ENGINE = dict(set="madLab", lookName="NIGHT_BLUE", setParams={"liquid": "#4ac8e8"})
WZ = -11.55                                                    # the front window glass
STAR_X, STAR_Y = -4.2, 7.4


def mystar(r=0.12, glow=0.45, color="#cfe4ff"):
    return cyl((STAR_X, STAR_Y, WZ + 0.02), (r, 0.04), color, rotX=90, glow=glow)


SCRATCH = box((STAR_X - 1.6, STAR_Y - 1.1, WZ + 0.05), (2.6, 0.05, 0.02), "#e8eef8", rotZ=34, glow=0.4)
LABEL9 = box((-9.2, 2.6, WZ + 0.6), (2.6, 1.0, 0.2), "#2a2e34", text="WINDOW 9", textColor="#ffd870", glow=0.4)
WINDOW = lambda r=0.12, glow=0.45, color="#cfe4ff", extra=(): props(mystar(r, glow, color), SCRATCH, LABEL9, *extra)


def starmap(x=0, y=6, z=-9.0, w=9, h=5.4, juno_on=True):
    """the ship's star map: a big screen with bright named dots and one dim dot"""
    it = [box((x, y, z), (w, h, 0.2), "#0a1020", trim="#4ac8e8", glow=0.2)]
    for (dx, dy, s, g, name) in ((-2.6, 1.4, 0.32, 0.6, "JUNO"), (1.8, 1.8, 0.2, 0.5, ""), (2.9, -0.6, 0.18, 0.5, ""), (-1.0, -1.3, 0.16, 0.45, ""), (0.6, 0.4, 0.08, 0.2, "PIP")):
        if name == "JUNO" and not juno_on:
            g = 0.2
        it.append(cyl((x + dx, y + dy, z + 0.12), (s, 0.04), "#ffffff" if name != "PIP" else "#8aa0c0", rotX=90, glow=g))
        if name:
            it.append(box((x + dx, y + dy - 0.75, z + 0.12), (2.0, 0.6, 0.04), "#0a1020", text=name, textColor="#cfe4ff", glow=0.3))
    return props(*it)


OLDMAP = props(box((-8, 6.2, -9.2), (6, 4, 0.2), "#d8c8a0", trim="#6a4a2a"), cyl((-7.2, 6.0, -9.05), (0.14, 0.02), "#2a2a3a", rotX=90),
               cyl((-7.2, 6.0, -9.06), (0.6, 0.02), "#c83a2a", rotX=90), cyl((-7.2, 6.0, -9.07), (0.5, 0.02), "#d8c8a0", rotX=90),
               box((-9.6, 7.4, -9.05), (1.2, 0.05, 0.02), "#4a3a2a"), box((-9.2, 5.0, -9.05), (2, 0.05, 0.02), "#4a3a2a"))
SPRAY = lambda x, z: {"type": "steam", "pos": [x, 1.0, z], "count": 6, "spread": 1, "rise": 0.03, "size": 0.7, "color": "#dff0ff", "opacity": 0.3}

# ================================================================== shots
c = W("In this world")
S("00_rule", c, [A("pip", 0, -2, 10, "neutralTalk", faces=[(W("three hundred years"), "worried")], talk=True, look=[0.03, 0])],
  cam((1.6, 5.0, 10), (-0.6, 5.6, -11), (1.2, 5.0, 8.6), (-0.6, 5.8, -11), 50), vfx=[WINDOW()], sound="hit", **SHIP)
c = W("We live on the Ark")
S("01_ark", c, [], cam((0, 7, 13), (0, 7, -11), (0, 7, 9), (0, 7, -11), 60), vfx=[WINDOW()], crowds=[{"palette": "water", "count": 14, "area": [-12, -4, 12, 4], "facing": 180, "cheer": 0, "mood": "calm", "seed": 2}],
  sfx=[{"type": "whoosh_air", "at": 0}], punch=[W("city")], **SHIP)
c = W("You see, every kid")
S("02_starmap", c, [A("pip", 3.4, -4, 200, "starStruck")], cam((4.6, 5.4, 4), (0, 6, -9), (4.0, 5.4, 2.6), (0, 6, -9), 46), vfx=[starmap()], sfx=[{"type": "pop_soft", "word": W("star with their name")}], **SHIP)
c = W("The brighter your star")
S("03_brighter", c, [], cam((-1.0, 6.4, -1.0), (-1.0, 6.2, -9), (-1.4, 6.6, -2.0), (-1.8, 6.6, -9), 46), vfx=[starmap()], punch=[W("better your job")], **SHIP)
c = W("Captain's daughter")
S("04_juno", c, [A("juno", 0, 0, -10, "smug", faces=[(W("brightest star"), "bigHappy")], badge="1", badgeColor="#cfe4ff", look=[0.03, 0])], close(0, 0, 1.0), vfx=[starmap(z=-9.5)], sound="whoosh", **SHIP)
c = W("She trains to fly")
S("05_fly", c, [A("juno", -9, -2, 60, "angryTalk", clips=[("reachForward", -4)], badge="1", badgeColor="#cfe4ff")], cam((-4, 4.8, 6), (-9, 3.6, -3), (-4.6, 4.8, 5), (-9, 3.6, -3), 44), vfx=[WINDOW()], **SHIP)
c = W("My star was the dimmest")
S("06_dimmest", c, [], cam((0.6, 6.4, -6.6), (0.6, 6.4, -9), (0.6, 6.4, -7.6), (0.6, 6.4, -9), 34), vfx=[starmap()], sfx=[{"type": "click", "word": W("dimmest")}], punch=[W("dimmest")], **SHIP)
c = W("It didn't even twinkle")
S("07_never_moved", c, [A("pip", 0, 0, -6, "deadpan", faces=[(W("never moved"), "worried")])], close(0, 0, -1.0), vfx=[starmap(z=-9.5)], **SHIP)
c = W("So I clean windows")
S("08_clean", c, [A("pip", -4.2, -9.6, 180, "deadpan", clips=[("reachForward", -6)])], cam((-1, 6, 4), (-4.2, 5.4, -11), (-1.6, 6, 3), (-4.2, 5.4, -11), 44), vfx=[WINDOW(), SPRAY(-4.2, -10.6)], sound="whoosh",
  sfx=[{"type": "whoosh_short", "at": 6, "gain": -6}], **SHIP)
c = W("Every window on the Ark")
S("09_every_window", c, [A("pip", 0, -9.6, None, "awkward", clips=[("walk", -100)], to=[8, -9.6])], cam((2, 6, 8), (-1, 5, -11), (6, 6, 8), (7, 5, -11), 48), vfx=[WINDOW()], **SHIP)
c = W("Only old Moss")
S("10_moss", c, [A("moss", 0, 0, 10, "dotSmile", faces=[(W("ever talked"), "happyArcs")], look=[0.03, 0])], close(0, 0, 1.0), sound="hit", **ENGINE)
c = W("He had one thing")
S("11_saying", c, [A("moss", 0, 0, 10, "smug", talk=[W("Dim stars"), W("close stars")])], close(0, 0, -1.0, push=0.1), vfx=[embers((0, 6, 0), (12, 8, 8), ("#cfe4ff", "#4ac8e8"), 60, 0.12)], punch=[W("close stars")], **ENGINE)
c = W("Two odd things")
S("12_scratch", c, [], cam((STAR_X + 0.8, STAR_Y - 0.6, WZ + 3.2), (STAR_X - 0.6, STAR_Y - 0.6, WZ), (STAR_X + 0.6, STAR_Y - 0.5, WZ + 2.6), (STAR_X - 0.4, STAR_Y - 0.4, WZ), 40), vfx=[WINDOW()],
  sfx=[{"type": "pop_soft", "word": W("Perfectly")}], punch=[W("scratch")], **SHIP)
c = W("And in the engine room")
S("13_oldmap", c, [A("pip", -4.6, -3.4, 215, "blank", faces=[(W("circle"), "starStruck")])], cam((-2.6, 6.0, 3.0), (-7.6, 6.2, -9.2), (-3.4, 6.0, 1.6), (-7.4, 6.1, -9.2), 42), vfx=[OLDMAP], punch=[W("circle")], **ENGINE)
c = W("Then the engines stopped")
S("14_stopped", c, [A("pip", 0, -2, 0, "hollowShock", clips=[("cower", W("stopped"))])], med(0, -2, dist=13, y=4.4, shake=SHAKE_HIT(fr(W("stopped"), c))), vfx=[WINDOW()],
  sound="hit", sfx=[{"type": "thunder", "word": W("stopped"), "gain": -4}], punch=[W("stopped")], **ALARM)
c = W("Red lights everywhere")
S("15_red", c, [A("crew", -6, -3, 40, "scream", clips=[("armsUp", -4)]), A("juno", 5, -3, -30, "worried", badge="1", badgeColor="#cfe4ff")], cam((0, 8, 14), (0, 5, -8), (0, 7.4, 12), (0, 5, -8), 56),
  vfx=[WINDOW(), {"type": "flash", "at": 4, "dur": 10, "peak": 0.3, "color": "#ff2a2a"}, {"type": "flash", "at": 30, "dur": 10, "peak": 0.3, "color": "#ff2a2a"}], sfx=[{"type": "riser_fear", "at": 0, "gain": -6}], punch=[W("drifting")], **ALARM)
c = W("Juno ran to the map")
S("16_juno_map", c, [A("juno", -1.6, -6, 190, "angryTalk", clips=[("pointUp", W("pointed"))], badge="1", badgeColor="#cfe4ff")], cam((2.6, 5.4, 3), (-1, 5.8, -9), (2.2, 5.4, 2), (-1, 5.8, -9), 46), vfx=[starmap()], **ALARM)
c = W("We fly there")
S("17_fly_there", c, [A("juno", 0, 0, -12, "angryTalk", talk=True, badge="1", badgeColor="#cfe4ff")], close(0, 0, 1.0), punch=[W("fly there")], **ALARM)
c = W("Moss shook his head")
S("18_burned", c, [A("moss", 0, 0, 14, "worried", faces=[(W("burned out"), "angryTalk")], talk=[W("Your star"), W("the light")])], close(0, 0, -1.0), punch=[W("burned out")], **ALARM)
c = W("Every bright star")
S("19_old_light", c, [], cam((0, 6.2, -0.5), (0, 6.0, -9), (0, 6.2, -1.6), (0, 6.0, -9), 48), vfx=[starmap(juno_on=False)], sfx=[{"type": "click", "at": 6}], punch=[W("Nothing left")], **ALARM)
c = W("Then Moss looked at me")
S("20_window9", c, [A("moss", 0, 0, -20, "smug", talk=[W("Window nine"), W("Window nine") + 1])], close(0, 0, 1.0), sound="hit", punch=[W("Window nine")], **ALARM)
c = W("I ran there")
S("21_ran", c, [A("pip", 6, 2, None, "angryFrown", clips=[("runLeaning", -100)], to=[-3.4, -9.6])], cam((8, 6, 10), (2, 4, -4), (2, 6, 6), (-3.4, 5, -10), 50), vfx=[WINDOW()],
  sfx=[{"type": "whoosh_short", "at": 2}], **ALARM)
c = W("The scratch lined up")
S("22_bigger", c, [A("pip", -3.4, -9.6, 180, "blank", faces=[(W("Much bigger"), "starStruck")])], cam((-1.0, 6.4, 2), (STAR_X, STAR_Y - 0.4, WZ), (-1.6, 6.6, 0), (STAR_X, STAR_Y, WZ), 42),
  vfx=[WINDOW(r=0.5, glow=0.8, color="#8ad8ff"), aura(STAR_X, WZ + 0.5, "#8ad8ff", sparks=10, count=4, height=2)], sfx=[{"type": "riser", "word": W("Much bigger"), "lead": 1.0, "gain": -4}], punch=[W("Much bigger")], **ALARM)
c = W("It wasn't a star")
S("23_heading", c, [], cam((STAR_X + 1, STAR_Y, WZ + 4), (STAR_X, STAR_Y, WZ), (STAR_X + 0.6, STAR_Y, WZ + 2), (STAR_X, STAR_Y, WZ), 36),
  vfx=[WINDOW(r=0.7, glow=0.8, color="#6ac8f0", extra=[cyl((STAR_X + 0.15, STAR_Y + 0.1, WZ + 0.04), (0.3, 0.02), "#4aa86a", rotX=90, glow=0.6)])], punch=[W("straight at it")], **SHIP)
c = W("Moss had scratched")
S("24_steering", c, [A("moss", -8, -5, 10, "dotSmile", faces=[(W("whole time"), "smug")])], close(-8, -5, 1.0), vfx=[OLDMAP], punch=[W("fifty years")], **ENGINE)
c = W("Juno looked at the window")
S("25_juno_looks", c, [A("juno", 2, -2, -40, "blank", faces=[(W("then at me"), "worried")], badge="1", badgeColor="#cfe4ff", look=[-0.04, 0])], close(2, -2, 1.0, face=-30), **SHIP)
c = W("She could have taken")
S("26_wheel", c, [A("juno", -1.6, -6, 60, "worried", faces=[(W("Instead"), "dotSmile")], clips=[("presentPlate", W("gave it to me"))], badge="1", badgeColor="#cfe4ff"), A("pip", 1.6, -6, -60, "blank")],
  med(0, -6, side=1, dist=12, y=4.0), vfx=[WINDOW(r=0.7, glow=0.8, color="#6ac8f0")], sfx=[{"type": "pop_b", "word": W("gave it to me")}], punch=[W("gave it to me")], **SHIP)
c = W("Your star", 2)
S("27_you_fly", c, [A("juno", 0, 0, -12, "dotSmile", talk=[c, W("You fly")], badge="1", badgeColor="#cfe4ff")], close(0, 0, -1.0), punch=[W("You fly")], **SHIP)
c = W("I'd never flown")
S("28_never_flown", c, [A("pip", 0, -6.6, 180, "nervous", faces=[(W("exactly where"), "angryFrown")], clips=[("reachForward", -6)])], cam((1.6, 4.8, -1), (0, 6, -11), (1.2, 4.8, -2.4), (0, 6, -11), 50),
  vfx=[WINDOW(r=1.0, glow=0.85, color="#6ac8f0")], **SHIP)
c = W("We came in slow")
S("29_clouds", c, [A("pip", 0, -6.6, 180, "angryFrown", clips=[("reachForward", -6)]), A("juno", -3.6, -5, 170, "blank"), A("moss", 3.6, -5, 190, "dotSmile")], cam((0, 6, 6), (0, 7, -11), (0, 6, 4), (0, 7, -11), 56),
  vfx=[props(box((0, 7, WZ + 0.06), (22, 7, 0.04), "#6aa8e0", glow=0.3))], sound="whoosh", sfx=[{"type": "whoosh_air", "at": 0}], punch=[W("Blue")], **SHIP)
c = W("Then something nobody")
S("30_nobody", c, [A("juno", 0, 0, -6, "starStruck", badge="1", badgeColor="#cfe4ff")], close(0, 0, 1.0), lookName="DAY_COOL", set="spaceship", sfx=[{"type": "riser", "at": 0, "gain": -6}])
c = W("Water that moved")
S("31_beach", c, [A("pip", 0, 0, 0, "starStruck", faces=[(W("And trees"), "bigHappy")])], cam((1.6, 4.4, 11), (0, 4.4, -6), (1.2, 4.6, 9), (0, 4.6, -6), 50), set="beach", lookName="GOLDEN_HOUR",
  sound="hit", sfx=[{"type": "transition", "at": 0}, {"type": "whoosh_air", "at": 0}], punch=[W("Sand"), W("trees")])
c = W("My dim little star")
S("32_had_beach", c, [A("pip", -2, 0, 20, "bigHappy", clips=[("jumpJoy", W("beach"))]), A("juno", 2, -1, -20, "laugh", badge="1", badgeColor="#cfe4ff"), A("moss", 5, -3, -40, "crying")],
  med(0, -0.5, dist=14, y=4.0), set="beach", lookName="GOLDEN_HOUR", sfx=[{"type": "bell_pop", "word": W("beach")}], punch=[W("beach")])
c = W("Now every kid")
S("33_now", c, [A("pip", 0, 0, -10, "smug", talk=[W("Now every kid"), W("dim star")])], close(0, 0, -1.0), set="beach", lookName="GOLDEN_HOUR")
c = W("Mine has a name")
S("34_home", c, [], cam((0.6, 6.0, -2.0), (0.6, 6.0, -9), (0.6, 6.0, -3.6), (0.6, 6.0, -9), 44),
  vfx=[props(box((0, 6, -9.0), (9, 5.4, 0.2), "#0a1020", trim="#4ac8e8", glow=0.2), cyl((0.6, 6.4, -8.86), (0.5, 0.04), "#6ac8f0", rotX=90, glow=0.9), cyl((0.75, 6.5, -8.84), (0.22, 0.02), "#4aa86a", rotX=90, glow=0.6),
             box((0.6, 5.4, -8.86), (1.8, 0.5, 0.04), "#0a1020", text="HOME", textColor="#ffd870", glow=0.5))], sfx=[{"type": "bell_pop", "word": W("home")}], punch=[W("home")], **SHIP)

finish("dim-star", names=["Juno", "Moss"], keys=["three hundred years", "dimmest", "never moved", "Dim stars are close stars", "scratch", "circle", "engines stopped", "burned out", "Window nine", "Much bigger", "straight at it", "You fly", "beach", "home"])
