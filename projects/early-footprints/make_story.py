"""The town where your footprints show up one day early, and the brother who has to stop his (29/12, ~100 s): a bridge, forty boards, a flood and thirty-one steps.
Run: python make_story.py, then scripts/build-video.ts."""
import os, sys, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *
init(__file__)
shake = lambda f0, f1, a=0.5, d=0.9: [{"f0": max(0, f0), "f1": max(0, f0) + max(2, f1 - f0), "ampDeg": [a * 0.6, a], "mode": "alt", "decay": d}]
SH = lambda x=0, z=0, e=36: {"focus": [x, 0, z], "extent": e}
kk = lambda keys: [{"f": k[0], "pos": list(k[1]), **(k[2] if len(k) > 2 else {})} for k in keys]
snd = lambda t, at=0, gain=0, **kw: {"type": t, "at": at, "gain": gain, **kw}
# ---- the light tells the story: a rose dawn on the bridge, plain day in the streets, slate storm, one ray of sun, and a gold morning at the end
GRIS = {"sky": {"top": "#27304e", "horizon": "#7d86a8", "haze": "#8e96b4", "gradientHeight": 0.5, "hazeHeight": 0.05, "cloudLight": "#8a94b8", "cloudDark": "#2c3554", "cloudCover": 0.5, "cloudScale": 1.1, "cloudSeed": 6}, "fog": {"color": "#626c8e", "density": 0.0032}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.38, "radius": 0.6, "threshold": 0.92}, "ao": {"radius": 1.4, "intensity": 1}, "grade": {"saturation": 1.14, "contrast": 1.14, "lift": [-0.02, -0.02, -0.01], "gain": [0.97, 0.98, 1.05], "gamma": 0.95, "vignette": 0.16}},
        "lights": {"hemi": {"sky": "#9aa8dc", "ground": "#5c5668", "intensity": 1.0}, "key": {"color": "#d4dcff", "intensity": 2.3, "from": [0.5, 0.7, 0.55], "shadow": True}, "fill": {"color": "#ffb070", "intensity": 0.8, "from": [-0.6, 0.25, 0.6]}}}
DORSO = {**GRIS, "lights": {**GRIS["lights"], "key": {"color": "#d4dcff", "intensity": 2.3, "from": [0.45, 0.7, -0.6], "shadow": True}, "fill": {"color": "#ffb070", "intensity": 0.8, "from": [-0.6, 0.25, -0.6]}}}
RAYO = {"sky": {"top": "#4a6496", "horizon": "#ffd9a0", "haze": "#ffe6bc", "gradientHeight": 0.5, "hazeHeight": 0.07, "cloudLight": "#ffe0b0", "cloudDark": "#5a6488", "cloudCover": 0.5, "cloudScale": 1.1, "cloudSeed": 6}, "fog": {"color": "#c8b8b0", "density": 0.0022}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.42, "radius": 0.7, "threshold": 0.9}, "ao": {"radius": 1.4, "intensity": 0.9}, "grade": {"saturation": 1.16, "contrast": 1.08, "lift": [0, -0.005, -0.012], "gain": [1.05, 1.0, 0.95], "gamma": 0.98, "vignette": 0.14}},
        "lights": {"hemi": {"sky": "#c4cce8", "ground": "#8a6e60", "intensity": 1.05}, "key": {"color": "#ffd290", "intensity": 3.3, "from": [0.5, 0.55, 0.65], "shadow": True}, "fill": {"color": "#8fb4ff", "intensity": 0.7, "from": [-0.7, 0.3, 0.3]}}}
LUZ_ALBA = {"lights": {"hemi": {"sky": "#c8b8e8", "ground": "#8a6a58", "intensity": 1.25}, "key": {"color": "#ffc07a", "intensity": 3.4, "from": [-0.5, 0.5, -0.66], "shadow": True}, "fill": {"color": "#c8b0ff", "intensity": 0.9, "from": [0.6, 0.4, -0.5]}}}
alba = lambda **p: dict(set="footBridge", lookName="VALLEY_DAWN", setParams=p)
albaT = lambda **p: dict(set="footBridge", lookName="VALLEY_DAWN", look_=LUZ_ALBA, setParams=p)   # looking at the town
dia = lambda **p: dict(set="footBridge", lookName="VALLEY_DAY", setParams=p)
calle = lambda look="VALLEY_DAY", **p: dict(set="footStreet", lookName=look, setParams=p)
gris = lambda back=False, **p: dict(set="footBridge", lookName="RAIN_OVERCAST", look_=DORSO if back else GRIS, setParams={"lamps": 1, "wet": True, **p})
rayo = lambda **p: dict(set="footBridge", lookName="GOLDEN_HOUR", look_=RAYO, setParams={"lamps": 0.6, "wet": True, "noDoor": True, **p})
celda = lambda **p: dict(set="jailCell", lookName="NIGHT_ROOM", setParams=p)

# ---- pieces
CMILO, CPIP = "#4affd0", "#ff9a2a"
rio = lambda *keys, **kw: {"type": "riverWater", "keys": [{"f": f, "y": y} for f, y in (keys or [(0, -7)])], "size": [420, 50], "pos": [0, 0], **kw}
BRAVO = dict(deep="#2c4a5c", light="#5f8296", foam="#dfeaf0", flow=2.6)
puente = lambda **kw: {"type": "oldBridge", "half": 24, "wide": 7.4, **kw}
milo_tr = lambda **kw: {"pts": [[-1.1, 25.2], [-1.1, 1.0]], "color": CMILO, "size": 0.72, "step": 2.3, "hop": True, **kw}
ida = lambda **kw: {"pts": [[-1.1, -39], [-1.1, -1.3]], "color": CPIP, "size": 1.12, "step": 1.75, **kw}
vuelta = lambda deep=0, **kw: {"pts": [[1.5, -1.4], [1.5, -39]], "color": CPIP, "size": 1.12, "step": 1.75, "deep": deep, **kw}
huellas = lambda *t, **kw: {"type": "footTrail", "trails": list(t), **kw}
TODAS = lambda deep=0: huellas(milo_tr(), ida(), vuelta(deep))
turbo = lambda *keys, **kw: {"type": "snailPal", "keys": kk(keys), **kw}
_S = S
def S(id, cue, actors, camera, set, vfx=None, **kw):
    """what follows somebody is written relative to them (and Turbo turns with them)"""
    for v in vfx or []:
        if "follow" not in v:
            continue
        a = actors[v["follow"]]; (x, z), g, rot = a["pos"], math.radians(a.get("yaw", 0)), v.pop("rot", False)
        for k in v["keys"]:
            px, py, pz = k["pos"]
            if rot:
                px, pz = px * math.cos(g) + pz * math.sin(g), pz * math.cos(g) - px * math.sin(g)
                k["yaw"] = k.get("yaw", 0) + a.get("yaw", 0)
            k["pos"] = [px + x, py, pz + z]
    return _S(id, cue, actors, camera, set, vfx=vfx, **kw)
def hombro_t(actor, side=1, k=1.0, y=0, **kw):
    """Turbo riding on the shoulder of actor number `actor`"""
    return {"type": "snailPal", "follow": actor, "rot": True, "keys": [{"f": 0, "pos": [side * 1.05, 3.62 * k + y, 0.05], "yaw": -side * 12, "scale": 0.52 * k, **kw.pop("key", {})}], **kw}
agua = lambda n=2600, box=(46, 30, 40), centre=(0, 13, 0), **kw: {"type": "rain", "count": n, "box": list(box), "centre": list(centre), "wind": 0.16, "opacity": 0.4, "near": 11, **kw}
salpica = lambda pos, at, size=5, *a: {"type": "smash", "kind": "water", "pos": list(pos), "at": at, "n": 26, "size": size * 0.13, "power": 0.7 + size * 0.06, "dust": False}
brillo = lambda c="#ffe0a8", centre=(0, 6, 0), box_=(26, 12, 26), n=60: chispas(c, centre=centre, box_=box_, count=n)
polvillo = lambda centre=(0, 5, 0), box_=(24, 11, 30), n=70: polvo("#fff0d0", centre=centre, box_=box_, count=n)
mochila = lambda k=1.0, follow=None, pos=(0, 0, 0), yaw=0, **kw: {"type": "floatProp", "kind": "backpack", "color": "#3a6ad8", **({"follow": follow} if follow is not None else {}), "keys": [{"f": 0, "pos": [0, 0, 0] if follow is not None else list(pos), "scale": k, "yaw": yaw}], **kw}
botas = lambda k=0.72, follow=None, *keys, **kw: {"type": "frogBoots", "scale": k, **({"follow": follow} if follow is not None else {}), "keys": kk(keys or [(0, (0, 0, 0))]), **kw}
SHIRTS = ["#d8604a", "#5a9ad0", "#e8a04a", "#7ab86a", "#c87ab0", "#f0e8d8", "#6a6ab0", "#4aa8a0"]
gente = lambda n, area, facing=0, mood="calm", seed=3, **kw: {"palette": "water", "count": n, "area": area, "facing": facing, "cheer": kw.pop("cheer", 0), "mood": mood, "seed": seed, "shirts": SHIRTS, **kw}
MK = 0.72  # Milo's size
def milo(x, z, yaw=0, face="bigHappy", **kw):
    return A("milo", x, z, yaw, face, scale=[{"f": 0, "v": MK}], **kw)
def a_cuestas(pip_path, yaw, face="dotSmile", h=2.05, back=0.95, faces=None, bob=True, arms="hug"):
    """Milo riding on Pip's back; pip_path = [(frame, x, z)]"""
    r = math.radians(yaw); o = (-math.sin(r) * back, -math.cos(r) * back); f1 = pip_path[-1][0]
    lift = [{"f": f, "y": h + (0.16 if (f // 5) % 2 else 0) if bob else h, "pitch": 12} for f in range(0, max(6, f1 + 6), 5)]
    a = A("milo", pip_path[0][1] + o[0], pip_path[0][2] + o[1], yaw, face, faces=faces, scale=[{"f": 0, "v": MK}], lift=lift, clips=[(arms, -9)])
    if len(pip_path) > 1:
        a["path"] = [{"f": f, "pos": [x + o[0], z + o[1]]} for f, x, z in pip_path]
    return a
camino = lambda *p: [{"f": f, "pos": [x, z]} for f, x, z in p]

# ================================================================== the hook (30/12): we back away from Milo while the bridge falls behind him, then the prints that already left
c = W("Tomorrow, I leave")
TORMENTA = {**DORSO, "post": {**GRIS["post"], "exposure": 1.22}, "lights": {**DORSO["lights"], "hemi": {"sky": "#b4c0ec", "ground": "#6c6678", "intensity": 1.35}}}
S("00_leave", c, [milo(-1.1, 1.4, 180, "scream", clips=[("reachForward", -6)])],
  {"fov": 54, "roll": 10, "rollTo": -4, "keys": [{"u": 0, "pos": [-0.5, 4.1, -3.0], "target": [-1.0, 2.0, 2.4]}, {"u": 1, "pos": [1.2, 5.3, -7.0], "target": [-0.1, 1.2, 1.0]}], "shake": [*shake(0, 14, 1.0, 0.88), *shake(15, 40, 0.9, 0.93)]},
  vfx=[rio((0, -1.0), **BRAVO), puente(gone=[[24, 9.5]], falls=[{"f": -8, "from": 9.5, "to": 3.0, "dur": 24}]), huellas(vuelta(show=[-6, 26])), {**botas(MK, 0), "keys": [{"f": 0, "pos": [0, 0, 0], "yaw": 180}]}, {**mochila(0.8, 0), "keys": [{"f": 0, "pos": [0, -0.3, 0], "scale": 0.8, "yaw": 180}]},
       {"type": "smash", "kind": "wood", "colors": ["#8a6040", "#7a5236", "#9a6e4a", "#c89a68"], "pos": [0.6, 0.2, 5.4], "at": -4, "n": 26, "size": 0.9, "power": 1.1, "dust": False}, {"type": "smash", "kind": "wood", "colors": ["#8a6040", "#7a5236", "#9a6e4a", "#c89a68"], "pos": [-1.0, 0.2, 3.6], "at": 9, "n": 30, "size": 0.9, "power": 1.2, "dust": False}, salpica((2.4, -0.6, 7), -2, 5), salpica((-3.2, -0.6, 5.5), 8, 5), salpica((2.4, -0.6, 4.6), 17, 5), agua(1500, (30, 22, 40), (0, 10, 4))],
  sfx=[snd("hit", 0, 1), snd("extra/rumble", 0, 0), snd("hit", 9, 2), snd("extra/splash", 10, -2), snd("whoosh_air", 0, -3)], shadow=SH(0, 0, 34), set="footBridge", lookName="RAIN_OVERCAST", look_=TORMENTA, setParams={"lamps": 1, "wet": True})
c = W("My footprints already")
S("01_already", c, [A("pip", -0.5, -4.6, 180, "hollowShock", look=(0, 0.04), clips=[("lookDown", at_frame(16))])], cam((0.9, 4.9, -11.8), (0.25, 2.3, -4.6), (1.2, 4.3, -13.0), (0.3, 2.3, -4.8), 50), vfx=[rio(), puente(), huellas(milo_tr(), ida(), vuelta(show=[-3, 26]))], sfx=[snd("bell_pop", 2, -5), snd("bell_pop", 9, -5), snd("bell_pop", 16, -5), snd("whoosh_air", 0, -6)], shadow=SH(0, -6, 34), **albaT())
# ================================================================== how the town works
c = W("Everybody can see it")
S("02_see", c, [A("nora", -2.6, 27.4, 188, "hollowShock", clips=[("pointUp", at_frame(4))]), A("gus", 2.7, 27.8, 172, "hollowShock", clips=[("cower", at_frame(9))])], cam((0.5, 2.0, 17.5), (0, 4.0, 28), (0.9, 2.8, 15.2), (0, 4.2, 28), 50), vfx=[rio(), puente(), huellas(milo_tr())], crowds=[gente(46, [-11, 29.6, 11, 40], 180, "panic", 5)], sfx=[snd("extra/crowd_panic", 0, -12)], shadow=SH(0, 27, 34), **albaT())
c = W("In my town"); k = fr(W("one day early"), c)
TR = [([[-3, 22], [-2.6, 0], [-3.4, -20], [-2, -54]], "#ff6fa8", 1), ([[2.5, 22], [3.6, 2], [1.4, -18], [3, -54]], "#5ac8ff", 1.1), ([[0, 24], [-0.6, 6], [0.8, -14], [-0.4, -56]], "#ffe04a", 0.85), ([[5.4, 14], [-5.4, -10]], "#9a7aff", 1), ([[-5.6, 4], [5.6, -26]], "#7aff8a", 0.95)]
S("03_town", c, [A("gus", -4.8, -6, 60, "neutralTalk"), A("nora", 4.9, -12, -70, "bigHappy")], cam((0.8, 17, 25), (0, 1, -8), (0.3, 6.4, 17), (0, 2.4, -14), 50, ease="easeInOutSine"),
  vfx=[huellas(*[dict(pts=p, color=q, size=s, step=1.8, show=[2 + i * 5, k + 26 + i * 4]) for i, (p, q, s) in enumerate(TR)]), polvillo()], crowds=[gente(12, [-6, -40, 6, -22], 0, "calm", 9, walk=0.6)], sfx=[snd("pop_soft", 4, -4), snd("pop_soft", 14, -4), snd("pop_soft", 24, -4), snd("bell_pop", k, -5)], shadow=SH(0, -6, 44), **calle())
c = W("They glow")
S("04_glow", c, [], cam((0.9, 1.1, 5.2), (0.2, 0.1, -1.5), (0.7, 1.5, 6.6), (0.1, 0.2, -1.5), 46), vfx=[huellas(dict(pts=[[-0.3, -14], [0.1, 9]], color="#ff6fa8", size=1.1, step=1.7, show=[-6, 12]), dict(pts=[[3.0, 10], [2.4, -14]], color="#5ac8ff", size=1.1, step=1.7)), brillo("#ffb0d0", (0, 2, 0), (8, 4, 10), 40)], sfx=[snd("bell_pop", 1, -4), snd("bell_pop", 6, -6)], shadow=SH(0, 0, 24), **calle())
c = W("and they have never")
S("05_never", c, [A("gus", 0, -7, 0, "neutralTalk", faces=[(W("wrong"), "smug")], clips=[("walk", -4)], path=[{"f": 0, "pos": [0, -9]}, {"u": 1, "pos": [0, 0.5]}])], cam((2.8, 1.5, 9.4), (0, 2.6, -3), (2.2, 1.7, 8.6), (0, 3.4, 0), 46), vfx=[huellas(dict(pts=[[0, -16], [0, 9]], color="#5ac8ff", size=1.1, step=1.75)), polvillo()], sfx=[snd("click", 4, -4), snd("click", 14, -4), snd("click", 24, -4)], shadow=SH(0, 0, 26), **calle())
c = W("The mayor's go"); k = fr(W("bakery"), c)
LAZO = lambda i: [[-3.4 + i * 1.9, -30], [-3.0 + i * 1.7, -46], [-1.6 + i * 1.1, -56.2]]
S("06_mayor", c, [A("mayor", 0.4, -44.5, 180, "neutralTalk", clips=[("walk", -4)], path=[{"f": 0, "pos": [0.4, -42]}, {"u": 1, "pos": [0.2, -48]}])], cam((-3.6, 5.6, -29.5), (0.2, 4.0, -50), (-2.6, 5.2, -33), (0.1, 4.0, -52), 48), vfx=[huellas(*[dict(pts=LAZO(i), color="#c88aff", size=1.1, step=1.8) for i in range(4)]), polvillo((0, 5, -44))], crowds=[gente(3, [-7, -44, -4.6, -36], 60, "calm", 4), gente(3, [4.6, -44, 7, -36], -60, "calm", 7)], sfx=[snd("click", 6, -5), snd("bell", k, -8)], shadow=SH(0, -46, 34), **calle())
c = W("Four times")
S("07_four", c, [A("mayor", 0, -52.2, 0, "awkward", clips=[("carry", -9)])], cam((0.4, 5.2, -40.6), (0, 4.3, -52), (0.3, 5.0, -42.4), (0, 4.3, -52), 42), vfx=[huellas(*[dict(pts=LAZO(i), color="#c88aff", size=1.1, step=1.8) for i in range(4)]), {"type": "props", "items": [box((1.0, 2.5, -50.7), (1.7, 2.0, 1.0), "#c8a070")] + [cyl((0.45 + i * 0.37, 3.9 + (i % 2) * 0.25, -50.75 + (i % 2) * 0.16), (0.2, 1.9), ["#d89a4a", "#c8803a", "#e8b868"][i % 3]) for i in range(4)]}], sfx=[snd("pop_b", 1, -3), snd("money", 5, -10)], shadow=SH(0, -52, 24), **calle())
hud("Four times", "Bakery trips", "4 a day", HUD_INFO)
c = W("My teacher tried")
S("08_teacher", c, [A("teacher", 2.7, -2.4, -24, "smug", clips=[("armsCrossed", at_frame(0))])], cam((-3.4, 3.2, 8.6), (1.4, 3.5, -2.4), (-2.4, 3.0, 7.4), (1.5, 3.6, -2.4), 46), vfx=[huellas(dict(pts=[[-1.2, 9], [-1.2, -1.6]], color="#ff5a5a", size=1.0, step=1.8, lit=[4, 24]), dict(pts=[[-1.2, -1.6], [-1.2, -14]], color="#ff5a5a", size=1.0, step=1.8)), polvillo()], sfx=[snd("whoosh_short", 0, -5)], shadow=SH(0, -2, 26), **calle())
c = W("She tripped over"); k = fr(W("cat"), c)
S("09_cat", c, [A("teacher", 2.3, -2.4, -90, "smug", faces=[(W("cat"), "scream")], clips=[("walk", -3), ("armsUp", at_frame(max(3, k - 1)))], path=[{"f": 0, "pos": [3.4, -2.4]}, {"f": max(2, k), "pos": [1.5, -2.4]}, {"u": 1, "pos": [-0.2, -2.4]}], lift=[{"f": max(1, k), "y": 0}, {"f": k + 7, "y": 1.1, "pitch": 50}, {"f": k + 30, "y": 0.6, "pitch": 74}])],
  cam((-2.6, 2.4, 8.8), (0.6, 2.4, -2.4), (-2.2, 2.0, 8.0), (0.2, 2.0, -2.4), 48, shake=shake(k + 1, k + 9, 0.5)), vfx=[{"type": "fatCat", "color": "#e8a04a", "keys": kk([(0, (0.9, 0, -1.9), {"yaw": 60, "scale": 0.62}), (max(2, k), (0.9, 0, -1.9), {"yaw": 60, "scale": 0.62}), (k + 8, (2.6, 0, 1.6), {"yaw": 110, "scale": 0.62, "hop": 1.4})])}, huellas(dict(pts=[[-1.2, 9], [-1.2, -14]], color="#ff5a5a", size=1.0, step=1.8))], sfx=[snd("whoosh_quick", k, -2), snd("extra/quack", k + 2, -12)], shadow=SH(0, -2, 26), **calle())
c = W("and landed right")
S("10_landed", c, [A("teacher", -1.2, -1.2, 0, "deadpan", clips=[("shrugOut", at_frame(8))])], cam((1.6, 1.2, 5.8), (-1.0, 2.3, -1.2), (1.2, 1.8, 6.6), (-1.0, 3.1, -1.2), 48, shake=shake(0, 8, 0.8)), vfx=[huellas(dict(pts=[[-1.2, -14], [-1.2, 9]], color="#ff5a5a", size=1.0, step=1.8, lit=[-6, 10])), {"type": "steamBurst", "pos": [-1.2, 0.2, -1.2], "at": 0, "dur": 16, "size": 1.5, "rise": 0.4, "n": 10, "color": "#d8ccb8", "shade": "#9a8c7a", "opacity": 0.3}, {"type": "fatCat", "color": "#e8a04a", "keys": kk([(0, (3.0, 0, -3.4), {"yaw": -50, "scale": 0.62, "lid": 0.6})])}], sfx=[snd("hit", 0, 0), snd("bell_pop", 6, -6)], shadow=SH(0, -1, 24), **calle())
# ================================================================== the bridge, this morning
c = W("This morning")
S("11_morning", c, [A("pip", 0.4, 34.5, 180, "worried"), A("mom", 3.2, 33.8, 186, "worried")], cam((-3.4, 11, 48), (0.6, 1.6, 10), (-1.6, 7.6, 44.5), (0.8, 2.2, 8), 50, ease="easeInOutSine"), vfx=[rio(), puente(), TODAS(), brillo("#ffd8a0", (0, 8, 10), (30, 12, 40), 60)], crowds=[gente(30, [-12, 26.6, -2.6, 33], 180, "calm", 5), gente(30, [2.6, 26.6, 12, 32], 180, "calm", 8)], sfx=[snd("extra/crowd_panic", 0, -18), snd("bell", 0, -10)], shadow=SH(0, 24, 60), **alba(noTown=True))
c = W("The little footprints")
S("12_little", c, [milo(-1.1, 21.4, 0, "bigHappy", clips=[("wave", at_frame(5))])], cam((1.8, 2.6, 28.8), (-0.9, 2.4, 21), (1.2, 2.2, 27.4), (-0.9, 2.6, 21), 44), vfx=[rio(), puente(), huellas(milo_tr()), botas(MK, 0)], sfx=[snd("pop_b", 2, -4)], shadow=SH(0, 21, 26), **alba(noTown=True))
hud("The little footprints", "Milo", "age 5", HUD_INFO)
c = W("He's five")
n = 34; hops = lambda z0, m, dz=-2.3, t0=0, per=12: [(t0 + i * per, -1.1, z0 + i * dz) for i in range(m)]
H1 = hops(19.5, 5)
S("13_hops", c, [A("milo", -1.1, 19.5, 180, "bigHappy", scale=[{"f": 0, "v": MK}], path=camino(*H1), lift=[q for f, _, _ in H1[:-1] for q in ({"f": f, "y": 0}, {"f": f + 6, "y": 1.5})] + [{"f": H1[-1][0], "y": 0}], clips=[("danceLoop", -4)])], cam((2.4, 3.3, 9.0), (-0.9, 2.3, 18.5), (2.2, 3.0, 3.6), (-0.9, 2.2, 11.5), 46), vfx=[rio(), puente(), huellas(milo_tr()), {**botas(MK, 0), "keys": [q for f, _, _ in H1[:-1] for q in ({"f": f, "pos": [0, 0, 0], "yaw": 180}, {"f": f + 6, "pos": [0, 1.5, 0], "yaw": 180})] + [{"f": H1[-1][0], "pos": [0, 0, 0], "yaw": 180}]}], sfx=[snd("pop_b", f, -5) for f, _, _ in H1[1:4]], shadow=SH(0, 15, 30), **albaT())
c = W("They hopped to")
S("14_follow", c, [], cam((-0.2, 2.6, 21), (-1.0, 0, 12), (-0.4, 2.2, 6.6), (-1.0, 0, -1.4), 50, ease="easeInOutSine"), vfx=[rio(), puente(), huellas(milo_tr(lit=[0, 30]), ida(), vuelta())], sfx=[snd("bell_pop", 2, -7), snd("bell_pop", 10, -6), snd("bell_pop", 18, -5)], shadow=SH(0, 8, 36), **alba(noTown=True))
c = W("and they stopped")
S("15_stopped", c, [], cam((-0.9, 5.6, 4.6), (-1.0, 0, 0.7), (-0.9, 3.6, 3.4), (-1.0, 0, 0.8), 44), vfx=[rio(), puente(), huellas(milo_tr())], sfx=[snd("hit", 1, -6), snd("clock_tick", 6, -4)], shadow=SH(0, 1, 20), **alba(noTown=True))
c = W("The big ones")
S("16_mine", c, [A("pip", -1.1, -3.4, 0, "blank", faces=[(W("mine"), "hollowShock")], clips=[("lookDown", at_frame(2))])], cam((1.9, 2.0, 4.2), (-0.9, 2.9, -3.2), (1.6, 1.8, 3.2), (-0.9, 3.0, -3.2), 46), vfx=[rio(), puente(), huellas(ida(), vuelta())], sfx=[snd("riser", 0, -8)], shadow=SH(0, -3, 24), **alba(noTown=True))
c = W("They came from the other"); k = fr(W("right up"), c)
S("17_other", c, [], {"fov": 50, "keys": [{"f": 0, "pos": [-4.6, 5.5, -36], "target": [-0.6, 0, -24]}, {"f": max(4, k), "pos": [-2.2, 3.4, -12], "target": [-1.0, 0, -2], "ease": "easeInOutSine"}, {"u": 1, "pos": [-1.4, 3.6, -6.4], "target": [-1.1, 0, 0.4], "ease": "easeInOutSine"}]}, vfx=[rio(), puente(), huellas(milo_tr(), ida(lit=[0, k + 18]), vuelta())], sfx=[snd("whoosh_air", 0, -5), snd("clock_tick", k + 6, -5)], shadow=SH(0, -10, 50), **alba())
c = W("Then they turned")
S("18_left", c, [A("pip", 4.0 - 1.4, 3.4, 180, "worried")], cam((3.4, 7.8, 9.4), (0.8, 0.6, -5), (2.6, 6.2, 11.6), (0.9, 1.6, -12), 50), vfx=[rio(), puente(), huellas(milo_tr(), ida(), vuelta(lit=[2, 34]))], sfx=[snd("bell", 0, -8), snd("whoosh_air", 6, -7)], shadow=SH(0, -4, 44), **alba(noTown=True))
c = W("That's not great")
S("19_turbo", c, [A("pip", 0, 29, 0, "worried", look=(0.04, 0))], cam((2.9, 4.9, 34.6), (0.75, 4.1, 29), (2.5, 4.8, 33.6), (0.85, 4.15, 29), 34), vfx=[hombro_t(0, 1, key={"lid": 0.55, "look": [-0.2, 0.1, 0]}, talkWords=[c, c + 2])], sfx=[snd("pop_b", 0, -4)], shadow=SH(0, 29, 20), **alba(noTown=True))
c = W("Turbo is my snail")
S("20_snail", c, [A("pip", 0, 29, 8, "awkward", clips=[("pointSide", at_frame(2))])], cam((0.6, 4.4, 40.4), (0.2, 3.9, 29), (0.4, 4.3, 38.6), (0.2, 4.0, 29), 42), vfx=[hombro_t(0, 1, key={"lid": 0.45})], crowds=[gente(12, [-10, 24.5, -3.4, 27.4], 180, "calm", 5), gente(12, [3.4, 24.5, 10, 27.4], 180, "calm", 8)], sfx=[snd("bell_pop", 3, -5)], shadow=SH(0, 29, 26), **alba(noTown=True))
c = W("Everybody looked at")
S("21_looked", c, [], cam((4.4, 7.2, 41.5), (0, 2.6, 24), (3.2, 6.6, 40), (0, 2.4, 22), 48), vfx=[rio(), puente(), TODAS()], crowds=[gente(56, [-11, 26, 11, 36], 180, "calm", 5)], sfx=[snd("whoosh_short", 0, -7)], shadow=SH(0, 30, 46), **alba(noTown=True))
c = W("and then at me")
S("22_atme", c, [A("sheriff", 0, 31.4, 0, "angryFrown", blink=False), A("mayor", -3.5, 30.8, 10, "hollowShock"), A("baker", 3.5, 30.8, -10, "worried")], cam((0.4, 4.0, 42.4), (0, 4.0, 31), (0.2, 4.0, 40.4), (0, 4.1, 31), 46, shake=shake(0, 6, 0.4)), vfx=[rio(), puente(), TODAS()], crowds=[gente(50, [-12, 24.8, 12, 29.4], 0, "panic", 5)], sfx=[snd("hit", 0, -6), snd("whoosh_quick", 0, -3)], shadow=SH(0, 30, 34), **alba(noTown=True))
c = W("Even my mom")
S("23_mom", c, [A("mom", 0, 30, 0, "worried", faces=[(W("mom"), "puppyEyes")], clips=[("shyBehind", at_frame(2))])], close(0, 30, 1, y=4.1, plano="tres_cuartos"), vfx=[rio(), puente(), huellas(milo_tr())], crowds=[gente(16, [-9, 24.6, 9, 27.4], 0, "calm", 8)], sfx=[snd("extra/drip", 4, -6)], shadow=SH(0, 30, 24), **alba(noTown=True))
c = W("What do you do")
S("24_sheriff", c, [A("sheriff", 0, 30, 10, "angryTalk", talk=[c, c + 6], clips=[("shrugOut", at_frame(2))])], cam((-3.0, 2.2, 38.4), (0, 4.2, 30), (-2.2, 2.4, 37.0), (0, 4.4, 30), 42), vfx=[rio()], crowds=[gente(16, [-9, 24.6, 9, 27.4], 0, "panic", 8)], sfx=[snd("whoosh_short", 0, -5)], shadow=SH(0, 30, 24), **alba(noTown=True))
c = W("Nothing")
S("25_nothing", c, [A("pip", 0, 30, -8, "nervous", clips=[("shrugOut", at_frame(1))])], cam((-0.6, 4.6, 39.4), (0.2, 4.1, 30), (-0.4, 4.5, 38.4), (0.2, 4.1, 30), 40), vfx=[hombro_t(0, 1, key={"lid": 0.5, "look": [-0.4, 0, 0]})], crowds=[gente(14, [-10, 23.6, 10, 26], 0, "calm", 8)], sfx=[snd("pop_soft", 1, -4)], shadow=SH(0, 30, 24), **alba(noTown=True))
c = W("Yet")
S("26_yet", c, [A("pip", 0, 30, -20, "deadpan", look=(0.05, 0))], cam((1.9, 4.8, 35.4), (0.35, 4.25, 30.4), (1.6, 4.7, 34.7), (0.35, 4.3, 30.4), 30), vfx=[hombro_t(0, 1, key={"lid": 0.62, "smile": 1}, talkWords=[c, c])], sfx=[snd("bell_pop", 0, -3)], shadow=SH(0, 30, 18), **alba(noTown=True))
# ================================================================== who I am
c = W("I couldn't hurt"); k = fr(W("I'm the weakest"), c)
S("27_weak", c, [A("pip", 0, 0, 0, "awkward", faces=[(W("weakest"), "blushing")], clips=[("shyBehind", at_frame(2))]), A("gus", -3.6, -2.4, 16, "smug", clips=[("showBand", -9)]), A("nora", 3.6, -2.4, -16, "smug", clips=[("armsCrossed", -9)])], cam((0.6, 3.0, 12.4), (0, 3.9, -0.6), (0.2, 3.2, 10.4), (0, 4.0, -0.6), 44), vfx=[hombro_t(0, 1), polvillo()], sfx=[snd("pop_soft", 0, -4), snd("bell_pop", k, -6)], shadow=SH(0, 0, 26), **calle())
hud("weakest kid", "Strength", "1 / 100", HUD_DANGER)
c = W("I can't open"); k = fr(W("pickles"), c)
S("28_jar", c, [A("pip", 0, 0, 0, "grittedAngry", faces=[(W("pickles"), "scream")], clips=[("carry", -9)])], cam((-2.2, 4.2, 10.4), (0, 3.6, 0.4), (-1.6, 4.1, 8.8), (0, 3.7, 0.4), 42, shake=shake(6, 30, 0.35, 0.99)), vfx=[{"type": "pickleJar", "keys": kk([(0, (0, 2.9, 1.75), {"roll": 0}), (8, (0, 3.2, 1.8), {"roll": 14}), (14, (0, 3.1, 1.8), {"roll": -12}), (20, (0, 3.4, 1.8), {"roll": 16}), (28, (0, 3.2, 1.8), {"roll": -10})])}, hombro_t(0, 1, key={"lid": 0.6, "look": [-0.6, -0.2, 0]}), polvillo()], sfx=[snd("extra/creak", 2, -4), snd("extra/creak", 16, -5)], shadow=SH(0, 0, 22), **calle(crates=False))
c = W("Milo carries")
S("29_backpack", c, [milo(0, 3.6, 90, "bigHappy", clips=[("walk", -4)], path=[{"f": 0, "pos": [-2.4, 3.0]}, {"u": 1, "pos": [2.0, 3.0]}]), A("pip", -5, 2.6, 90, "awkward", clips=[("walk", -4)], path=[{"f": 0, "pos": [-6.4, 2.6]}, {"u": 1, "pos": [-2.0, 2.6]}])], cam((0.4, 3.6, 15), (-1.9, 3.0, 2.6), (1.6, 3.4, 14), (0.2, 3.0, 2.6), 44), vfx=[{**mochila(0.92, 0), "keys": [{"f": 0, "pos": [0, 0, 0], "scale": 0.92, "yaw": 90}]}, hombro_t(1, 1, y=0, key={"lid": 0.6, "lid": 0.6}), polvillo()], sfx=[snd("click", 2, -6), snd("click", 12, -6)], shadow=SH(0, 2, 26), **calle(crates=False))
# ================================================================== they try to stop tomorrow
c = W("Then they tried")
S("30_stop", c, [A("sheriff", 0.4, 30.4, 0, "angryTalk", clips=[("pointUp", at_frame(3))]), A("gus", -3.4, 28.6, 30, "grittedAngry", clips=[("armsUp", at_frame(6))]), A("baker", 3.9, 28.4, -30, "grittedAngry", clips=[("armsUp", at_frame(9))])], cam((-4.4, 3.4, 42.6), (0, 4.4, 29), (-3.0, 3.0, 40.4), (0, 4.6, 29), 48), vfx=[rio(), puente(), TODAS()], crowds=[gente(34, [-12, 23, 12, 27], 0, "panic", 6, cheer=0.6)], sfx=[snd("extra/crowd_panic", 0, -10), snd("whoosh_short", 3, -5)], shadow=SH(0, 29, 34), **dia(noTown=True))
c = W("They nailed forty")
S("31_boards", c, [A("gus", -4.4, 28.2, 150, "grittedAngry", clips=[("bangDoor", -4)]), A("baker", 4.4, 28.2, 210, "grittedAngry", clips=[("bangDoor", -9)])], cam((6.4, 3.4, 39.6), (0, 4.6, 24), (4.0, 5.6, 38.2), (0, 5.0, 24), 46, shake=shake(2, 40, 0.3, 0.985)), vfx=[rio(), puente(boards={"n": 40, "at": 0, "every": 1.0}), huellas(milo_tr())], sfx=[snd("extra/creak", 0, -8)] + [snd("hit", f, -7 - (f % 3)) for f in (1, 7, 13, 19, 25, 31)], shadow=SH(0, 26, 30), **dia(noTown=True))
hud("They nailed forty", "Boards", "40", HUD_INFO)
c = W("By lunch"); k = fr(W("on top"), c)
S("32_ontop", c, [A("gus", -4.8, 29.6, 150, "hollowShock", clips=[("startle", at_frame(k))]), A("sheriff", 3.3, 29.6, 196, "hollowShock", clips=[("startle", at_frame(k + 3))])], cam((0.8, 2.6, 38), (0, 2.4, 26), (0.4, 5.4, 36.8), (0, 5.6, 24), 48, ease="easeInOutSine"), vfx=[rio(), puente(boards={"n": 40, "at": -99}), huellas(dict(pts=[[-1.1, 38], [-1.1, 25.6]], color=CMILO, size=0.72, step=2.3, hop=True)), {"type": "footTrail", "pos": [0, 0.3, 24.28], "pitch": 90, "trails": [dict(pts=[[-1.1, -0.2], [-1.1, -9.6]], color=CMILO, size=0.72, step=2.1, hop=True, show=[k - 6, k + 22])]}], sfx=[snd("pop_b", k - 4, -4), snd("pop_b", k + 4, -4), snd("pop_b", k + 12, -4), snd("bell_pop", k + 20, -5)], shadow=SH(0, 27, 30), **dia(noTown=True))
c = W("Fine")
S("33_move", c, [A("sheriff", 0, 30, 0, "angryFrown", faces=[(W("We move"), "angryTalk")], clips=[("pointSide", at_frame(8))])], cam((2.6, 3.0, 38), (0, 4.1, 30), (2.0, 3.0, 36.8), (0, 4.2, 30), 40), vfx=[rio(), puente(boards={"n": 40, "at": -99})], crowds=[gente(14, [-10, 26, -4, 28.4], 0, "panic", 8), gente(14, [4, 26, 10, 28.4], 0, "panic", 9)], sfx=[snd("whoosh_short", 7, -5)], shadow=SH(0, 30, 24), **dia(noTown=True))
c = W("She locked me")
S("34_locked", c, [A("pip", 0, -2.0, 0, "scream", faces=[(c + 4, "worried")], clips=[("armsUp", at_frame(0)), ("sadSlump", at_frame(14))], path=[{"f": 0, "pos": [0, -5.6]}, {"f": 9, "pos": [0, -1.6]}])], cam((3.4, 4.6, 11), (0, 3.9, -4), (2.4, 4.2, 9.6), (0, 3.8, -3), 48, shake=shake(10, 20, 0.8)), vfx=[{"type": "cellDoor", "keys": kk([(0, (-2.5, 0, -5.2), {"yaw": 80}), (10, (0, 0, -7.4), {"yaw": 0})]), "knocks": [10]}, polvillo((0, 5, 0), (14, 9, 12), 50)], sfx=[snd("extra/creak", 0, -2), snd("hit", 10, 1), snd("click", 18, 0)], shadow=SH(0, -1, 26), **celda())
c = W("across the river")
S("35_across", c, [], cam((-26, 13, -14), (0, 3.5, -30), (-20, 15, -2), (0, 3.5, -26), 50, ease="easeInOutSine"), vfx=[rio((0, -6)), puente(boards={"n": 40, "at": -99}), huellas(milo_tr(), ida(), vuelta())], sfx=[snd("whoosh_air", 0, -4), snd("extra/thunder", 8, -10)], shadow=SH(0, -24, 70), set="footBridge", lookName="VALLEY_DUSK", setParams={"lamps": 1})
c = W("I looked at the floor")
S("36_floor", c, [A("pip", 0, 0, 0, "worried", faces=[(W("floor"), "hollowShock")], clips=[("lookDown", at_frame(4))])], cam((-2.4, 1.0, 5.4), (0, 3.4, 0), (-2.0, 0.8, 4.6), (0, 3.7, 0), 48), vfx=[hombro_t(0, 1, key={"lid": 0.3, "look": [0, -1, 0]}), brillo("#ffb060", (0, 2.5, 1), (6, 5, 5), 40)], sfx=[snd("riser", 0, -8)], shadow=SH(0, 0, 22), **celda())
c = W("My footprints start"); k = fr(W("start"), c)
S("37_start", c, [A("pip", 0, -0.4, 180, "hollowShock")], cam((-3.6, 11.0, 5.2), (-0.3, 0.6, -3.0), (-2.8, 9.4, 4.4), (-0.4, 0.6, -3.6), 48), vfx=[{"type": "cellDoor", "keys": kk([(0, (0, 0, -7.4))])}, huellas(dict(pts=[[-0.3, -0.6], [-0.9, -7.4]], color=CPIP, size=1.12, step=1.7, show=[k - 14, k + 4], lit=[k + 6, k + 26])), hombro_t(0, -1, key={"lid": 0.3})], sfx=[snd("bell", k, -4), snd("pop_soft", k + 5, -4), snd("pop_soft", k + 10, -4)], shadow=SH(0, 0, 22), **celda())
# ================================================================== the flood
NOCHE = dict(set="footBridge", lookName="VALLEY_NIGHT", setParams={"lamps": 1.4, "wet": True})
c = W("It rained all")
S("38_rain", c, [], cam((17, 9, 12), (0, 2, -16), (14, 7.4, 8), (0, 2.4, -20), 50), vfx=[rio((0, -5.4), (50, -4.2), **BRAVO), puente(), huellas(milo_tr(), ida(), vuelta()), agua(3200, (60, 34, 60), (6, 14, -4))], sfx=[snd("extra/rain_heavy", 0, -6), snd("extra/thunder", 6, -4)], shadow=SH(0, -14, 60), **NOCHE)
c = W("By noon"); k = fr(W("the river"), c)
S("39_noon", c, [], cam((-15, 4.2, -14), (0, 0.8, -36), (-11, 3.2, -22), (0, 2.4, -40), 50), vfx=[rio((0, -1.4), (40, -0.4), **BRAVO), puente(), huellas(ida(), vuelta()), agua(2800, (50, 30, 50), (-4, 13, -24)), salpica((-4, -0.6, -25), 4, 7), salpica((6, -0.6, -24), 14, 6)], sfx=[snd("extra/rain_heavy", 0, -8), snd("extra/splash", 4, -3), snd("extra/rumble", 0, -4)], shadow=SH(0, -30, 50), **gris())
c = W("knocking on the door")
S("40_knock", c, [A("pip", 0.6, 1.2, 180, "scream", faces=[(W("door", 0, c), "scream")], clips=[("cower", at_frame(6))], path=[{"f": 0, "pos": [0.6, -1.6]}, {"f": 16, "pos": [0.9, 1.2]}])], cam((-3.4, 4.6, 9.6), (0.2, 4.0, -4), (-2.6, 4.4, 8.8), (0.2, 4.0, -4), 48, shake=shake(2, 22, 0.7, 0.96)), vfx=[{"type": "cellDoor", "keys": kk([(0, (0, 0, -7.4))]), "knocks": [2, 9, 16, 23], "leak": [2, 80]}, hombro_t(0, 1, key={"hide": 0.5})], sfx=[snd("hit", 2, 1), snd("hit", 9, 1), snd("hit", 16, 2), snd("extra/splash", 4, -6)], shadow=SH(0, 0, 24), **celda(flood=True))
c = W("Then there was no")
S("41_nodoor", c, [A("pip", 3.6, 1.4, -120, "scream", clips=[("cower", -9)])], cam((-1.0, 3.6, 10.6), (0.2, 3.6, -6), (-0.6, 3.8, 11.4), (0.2, 3.6, -6), 50, shake=shake(2, 26, 1.0, 0.94)), vfx=[{"type": "cellDoor", "keys": kk([(0, (0, 0, -7.4)), (3, (0, 0, -7.2), {"pitch": 0}), (13, (-0.6, 0.6, -3.4), {"pitch": 84}), (40, (-0.9, 0.5, -1.0), {"pitch": 90})])}, {**rio((0, -0.4), (6, 0.1), (24, 0.75), **BRAVO), "size": [17, 15]}, salpica((0, 1.5, -6), 2, 9), salpica((-3, 0.6, -2), 9, 8), salpica((2, 3.5, -6), 4, 8), hombro_t(0, 1, key={"hide": 1})], sfx=[snd("hit", 2, 4), snd("extra/splash", 3, 3), snd("extra/rumble", 2, 0)], shadow=SH(0, 0, 24), **celda(flood=True, lamp=1))
c = W("And there was Milo")
MB = lambda follow=0, yaw=180: [{**botas(MK, follow), "keys": [{"f": 0, "pos": [0, 0, 0], "yaw": yaw}]}, {**mochila(0.8, follow), "keys": [{"f": 0, "pos": [0, -0.3, 0], "scale": 0.8, "yaw": yaw}]}]
S("42_milo", c, [milo(-1.1, 1.4, 180, "bigHappy", clips=[("wave", at_frame(6))]), A("pip", 1.0, -31, 0, "hollowShock")], cam((-1.6, 5.4, -38.6), (-0.6, 3.6, -10), (-1.5, 5.0, -35.6), (-0.8, 3.0, -4), 33), vfx=[rio((0, -1.0), **BRAVO), puente(), huellas(milo_tr(), ida(), vuelta(1)), *MB(), agua(2600, (44, 30, 60), (0, 13, -10)), hombro_t(1, -1, key={"tall": 0.6, "lid": 0.1})], sfx=[snd("riser_burst", 0, -8), snd("extra/rain_light", 0, -8)], shadow=SH(0, -14, 60), **gris(True, noDoor=True))
c = W("Halfway across the bridge")
S("43_halfway", c, [milo(-1.1, 1.4, 180, "bigHappy")], cam((-24, 13, -8), (-0.6, 0.8, 1), (-17, 8, -9), (-0.8, 1.6, 1.4), 46, ease="easeInOutSine"), vfx=[rio((0, -1.0), **BRAVO), puente(), huellas(milo_tr(), ida(), vuelta(1)), *MB(), agua(2600, (50, 30, 50), (-6, 13, 0))], sfx=[snd("extra/thunder", 2, -6), snd("whoosh_air", 0, -5)], shadow=SH(0, 0, 50), **gris(True))
c = W("in his big frog")
S("44_boots", c, [milo(-1.1, 1.4, 180, "bigHappy", clips=[("danceLoop", at_frame(0))])], cam((-3.2, 1.0, -5.0), (-1.1, 1.5, 1.2), (-2.8, 1.3, -5.6), (-1.1, 1.8, 1.2), 44), vfx=[rio((0, -1.0), **BRAVO), puente(), huellas(milo_tr()), *MB(), agua(1500, (20, 16, 20), (-1, 7, 2))], sfx=[snd("extra/quack", 3, -10), snd("pop_b", 1, -4)], shadow=SH(0, 0, 20), **gris(True))
c = W("with my backpack on")
S("45_pack", c, [milo(-1.1, 1.4, 160, "bigHappy", clips=[("wave", at_frame(3))])], cam((1.7, 3.3, 9.6), (-0.9, 2.4, 1.4), (1.2, 3.2, 8.2), (-0.9, 2.5, 1.4), 42), vfx=[rio((0, -1.0), **BRAVO), puente(), huellas(milo_tr()), *MB(0, 160), agua(1500, (24, 18, 24), (-3, 8, 2))], sfx=[snd("bell_pop", 2, -6)], shadow=SH(0, 0, 22), **gris())
c = W("You forgot your lunch")
S("46_lunch", c, [milo(-1.1, 1.4, 180, "bigHappy", talk=[c, c + 3], clips=[("carry", at_frame(0))])], cam((-0.2, 3.0, -5.8), (-1.1, 2.7, 1.4), (-0.4, 3.0, -4.8), (-1.1, 2.8, 1.4), 38), vfx=[rio((0, -1.0), **BRAVO), puente(), huellas(milo_tr()), *MB(), {"type": "lunchBox", "keys": kk([(0, (-1.1, 1.7, 0.2), {"yaw": 180, "scale": 0.7}), (8, (-1.1, 2.0, -0.35), {"yaw": 180, "scale": 0.78}), (24, (-1.1, 1.95, -0.35), {"yaw": 180, "scale": 0.78})])}, agua(1500, (20, 18, 24), (-1, 8, 4))], sfx=[snd("pop_b", 2, -3)], shadow=SH(0, 0, 20), **gris(True))
CAE = {"f": 6, "from": 24, "to": 3.2, "dur": 46}
c = W("Then the town side")
S("47_town", c, [milo(-1.1, 1.4, 0, "hollowShock", clips=[("startle", at_frame(8))])], cam((-15, 7.5, 2), (0, 1.0, 13), (-13, 6.2, -1), (0, 0.6, 12), 50, shake=shake(6, 30, 0.6, 0.97)), vfx=[rio((0, -1.0), **BRAVO), puente(falls=[{"f": 6, "from": 24, "to": 17, "dur": 14}]), huellas(milo_tr(hide=[2, 14])), *MB(0, 0), salpica((0, -0.6, 22), 14, 7), salpica((1, -0.6, 18), 20, 7), agua(2400, (46, 28, 46), (-4, 12, 8))], crowds=[gente(30, [-11, 28, 11, 33], 180, "panic", 5)], sfx=[snd("extra/creak", 0, 0), snd("hit", 6, 1), snd("extra/splash", 13, 0)], shadow=SH(0, 10, 46), **gris(True))
c = W("One board")
S("48_one", c, [], cam((10.5, 1.4, 19.5), (1.0, -0.6, 13.6), (9.6, 1.2, 18.8), (1.0, -1.2, 14.0), 44), vfx=[rio((0, -1.6), **BRAVO), puente(gone=[[24, 15.6]], falls=[{"f": 4, "from": 15.5, "to": 14.6, "dur": 1}]), salpica((0, -1.2, 15), 13, 4, 20, 3), agua(1200, (20, 14, 20), (0, 6, 14))], sfx=[snd("extra/creak", 0, 0), snd("extra/splash", 13, -2)], shadow=SH(0, 14, 20), **gris())
c = W("Then all of them")
S("49_all", c, [milo(-1.1, 1.4, 180, "scream", clips=[("armsUp", at_frame(4))])], cam((1.2, 3.7, -8.2), (-0.5, 2.6, 3), (0.8, 3.7, -7.0), (-0.6, 2.7, 3), 48, shake=shake(0, 30, 0.9, 0.97)), vfx=[rio((0, -1.0), **BRAVO), puente(gone=[[24, 15]], falls=[{"f": 0, "from": 15, "to": 3.4, "dur": 20}]), *MB(0, 180), salpica((0, -0.6, 13), 8, 7), salpica((-1, -0.6, 9), 14, 7), salpica((1, -0.6, 5), 20, 7), agua(2200, (30, 22, 40), (0, 10, 8))], sfx=[snd("hit", 1, 1), snd("hit", 8, 2), snd("extra/rumble", 0, 1), snd("extra/splash", 8, 0)], shadow=SH(0, 4, 34), **gris(True))
ROTO = dict(gone=[[24, 3.2]])
c = W("Milo's boot was")
S("50_stuck", c, [milo(-1.1, 1.4, 200, "worried", faces=[(W("stuck"), "crying")], clips=[("lookDown", at_frame(0))])], cam((-3.4, 1.3, -5.2), (-1.1, 1.7, 1.3), (-3.0, 1.0, -4.4), (-1.1, 1.5, 1.3), 42, shake=shake(8, 14, 0.5)), vfx=[rio((0, -1.0), **BRAVO), puente(**ROTO), {**botas(MK, 0), "keys": [{"f": 0, "pos": [0, -0.35, 0], "yaw": 200, "roll": 0}, {"f": 10, "pos": [0, -0.35, 0], "yaw": 200, "roll": 9}, {"f": 16, "pos": [0, -0.35, 0], "yaw": 200, "roll": -6}, {"f": 24, "pos": [0, -0.35, 0], "yaw": 200, "roll": 5}]}, {**mochila(0.92, 0), "keys": [{"f": 0, "pos": [0, 0, 0], "scale": 0.92, "yaw": 200}]}, agua(1200, (18, 14, 18), (-1, 6, 2))], sfx=[snd("extra/creak", 4, 0), snd("extra/creak", 16, -2)], shadow=SH(0, 1, 18), **gris(True))
c = W("Nobody could reach"); k = fr(W("him but me"), c)
S("51_nobody", c, [A("mom", 0, 26.4, 180, "scream", clips=[("reachForward", -5)]), A("sheriff", 2.9, 27.4, 190, "scream", clips=[("reachForward", at_frame(4))]), A("gus", -3.1, 27.4, 170, "scream", clips=[("shoutFar", at_frame(3))])], cam((1.2, 4.6, 13.8), (0, 3.6, 27), (0.6, 5.2, 8.4), (0, 3.4, 26), 46), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), agua(2400, (40, 26, 40), (0, 11, 20))], crowds=[gente(44, [-12, 29, 12, 36], 180, "panic", 5, cheer=0.4)], sfx=[snd("extra/crowd_panic", 0, -5)], shadow=SH(0, 27, 34), **gris(True))
c = W("And four hundred"); k = fr(W("had already"), c)
S("52_four", c, [milo(-1.1, 1.4, 180, "crying")], cam((11, 21, -17), (0, 0, 8), (8, 17, -15), (0, 0, 6), 50), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), huellas(milo_tr(pts=[[-1.1, 3], [-1.1, 1.0]]), ida(), vuelta(1, lit=[k, k + 24])), *MB(), agua(2400, (60, 34, 60), (2, 14, 0))], crowds=[gente(150, [-16, 26.4, 16, 42], 180, "panic", 5)], sfx=[snd("extra/crowd_panic", 0, -9), snd("extra/thunder", 4, -5)], shadow=SH(0, 6, 80), **gris(True))
hud("And four hundred", "Watching", "400", HUD_DANGER)
c = W("I ran to him")
S("53_ran", c, [A("pip", 0, -14, 0, "grittedAngry", clips=[("runLeaning", -4)], path=[{"f": 0, "pos": [-0.8, -18]}, {"u": 1, "pos": [-0.8, -5]}])], cam((2.2, 2.8, -3.4), (-0.6, 3.2, -16), (2.0, 2.8, 4.6), (-0.6, 3.6, -5), 50, shake=shake(0, 36, 0.35, 0.99)), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), huellas(ida(lit=[0, 30]), vuelta(1)), hombro_t(0, 1, key={"hide": 0.3, "pos": [0.95, 3.7, 0.7]}), agua(2400, (30, 24, 44), (0, 11, -10)), salpica((-5, -0.5, -12), 6, 5), salpica((5, -0.5, -8), 16, 5)], sfx=[snd("whoosh_air", 0, -2), snd("extra/thunder", 5, -5), snd("riser", 0, -8)], shadow=SH(0, -8, 34), **gris(noDoor=True))
c = W("Is this the part")
S("54_part", c, [milo(-1.1, 1.4, 180, "puppyEyes", talk=[c, c + 7])], cam((-2.4, 3.2, -4.6), (-1.1, 2.7, 1.4), (-2.0, 3.0, -3.6), (-1.1, 2.75, 1.4), 36), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), {**botas(MK, 0), "keys": [{"f": 0, "pos": [0, -0.35, 0], "yaw": 180}]}, MB()[1], agua(1300, (18, 16, 24), (-1, 7, 5))], sfx=[snd("extra/drip", 3, -4)], shadow=SH(0, 1, 18), **gris(True))
c = W("Pip,")
S("55_pip", c, [A("pip", -0.8, -3.2, 0, "worried", look=(0.05, 0))], cam((1.7, 4.7, 4.2), (-0.35, 4.2, -3.1), (1.4, 4.6, 3.2), (-0.3, 4.25, -3.1), 34), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), hombro_t(0, 1, key={"lid": 0, "tall": 0.9, "look": [-0.5, -0.5, 0]}, talkWords=[c, c]), agua(1200, (18, 14, 20), (0, 7, -5))], sfx=[snd("bell_pop", 0, -3)], shadow=SH(0, -3, 18), **gris(noDoor=True))
c = W("I look at the ground")
S("56_ground", c, [A("pip", -0.8, -3.2, 0, "worried", look=(0.03, -0.03))], cam((1.5, 4.9, 3.4), (-0.1, 4.3, -3.1), (1.35, 4.8, 2.6), (-0.05, 4.3, -3.1), 34), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), huellas(ida(), vuelta(1)), hombro_t(0, 1, key={"lid": 0.2, "look": [0.3, -1, 0], "pitch": 4}, talkWords=[c, c + 6]), agua(1200, (18, 14, 20), (0, 7, -5))], sfx=[snd("pop_soft", 1, -4)], shadow=SH(0, -3, 18), **gris(noDoor=True))
c = W("Yours come back")
S("57_deeper", c, [], cam((0.6, 6.4, -2.2), (0.4, 0, -6.2), (0.6, 4.4, -3.6), (0.5, 0, -6.6), 46), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), huellas(ida(), vuelta(1, lit=[2, 60]))], sfx=[snd("riser", 0, -6), snd("bell", 6, -5)], shadow=SH(0, -6, 18), **gris(noDoor=True))
c = W("I looked down")
S("58_down", c, [A("pip", 0.2, -4.4, 0, "worried", faces=[(W("down", 0, c), "hollowShock")], clips=[("lookDown", at_frame(0))])], cam((1.4, 0.7, 0.4), (0.2, 3.6, -4.4), (1.2, 0.6, 0.0), (0.2, 3.9, -4.4), 48), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), huellas(ida(), vuelta(1)), brillo("#ffb060", (0.4, 2.4, -3), (5, 5, 5), 40), hombro_t(0, 1, key={"lid": 0.1, "look": [0, -1, 0]})], sfx=[snd("clock_tick", 0, -2)], shadow=SH(0, -4, 18), **gris(noDoor=True))
c = W("Going in"); 
S("59_in", c, [], cam((-3.6, 1.7, -4.6), (-1.1, 0, -7.4), (-3.2, 1.5, -7.2), (-1.1, 0, -9.4), 42), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), huellas(ida(lit=[0, 40]))], sfx=[snd("click", 2, -3), snd("click", 10, -3)], shadow=SH(0, -7, 18), **gris(noDoor=True))
c = W("Going out"); k = fr(W("pressed"), c)
S("60_out", c, [], cam((3.8, 1.7, -5.0), (1.5, 0, -8), (3.0, 1.0, -7.2), (1.5, 0, -9.4), 42, shake=shake(k, k + 10, 0.6)), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), huellas(vuelta(1, lit=[k - 4, k + 34])), {"type": "steamBurst", "pos": [1.5, 0.1, -9], "at": k, "dur": 26, "size": 2.6, "rise": 1, "n": 14, "color": "#ffd8a0", "shade": "#b08a60", "opacity": 0.45}], sfx=[snd("hit", k, 0), snd("riser_burst", k, -8)], shadow=SH(0, -8, 18), **gris(noDoor=True))
c = W("Like I weighed")
S("61_twice", c, [A("pip", 0.2, -4.4, 0, "blank", faces=[(W("much", 0, c), "starStruck")])], cam((0.6, 3.4, 5.2), (0.2, 3.9, -4.4), (0.4, 3.8, 2.6), (0.2, 4.1, -4.4), 40), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), huellas(ida(), vuelta(1)), hombro_t(0, 1, key={"lid": 0.1, "smile": 1}), agua(900, (18, 14, 20), (0, 7, -9))], sfx=[snd("bell_pop", 6, -3)], shadow=SH(0, -4, 20), **gris(noDoor=True))
hud("Like I weighed", "Going out", "2x weight", HUD_MAGIC)
# ================================================================== the turn: nobody walks away alone
SOL = [brillo("#ffd890", (0, 6, 0), (20, 12, 22), 90)]
c = W("I was never")
S("62_never", c, [A("pip", -0.7, -2.0, 6, "blank", faces=[(W("him", 0, c), "bigHappy")])], cam((-0.3, 4.2, 6.0), (-0.7, 4.0, -2.0), (-0.45, 4.1, 3.6), (-0.7, 4.1, -2.0), 36, ease="easeInOutSine"), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), huellas(vuelta(1)), *SOL], sfx=[snd("bell", 6, -6)], shadow=SH(0, -2, 20), **rayo())
c = W("I can't open a jar", nth=0, after=W("never leaving without"))
S("63_grab", c, [A("pip", -1.1, -0.75, 0, "grittedAngry", clips=[("hug", -5)]), milo(-1.1, 1.2, 180, "hollowShock", clips=[("armsUp", at_frame(3))])], cam((-4.2, 5.0, 8.4), (-1.1, 3.4, 0), (-3.6, 4.8, 7.2), (-1.1, 3.5, 0), 40), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO, sides=[1]), {"type": "frogBoots", "scale": MK, "keys": kk([(0, (-1.1, -0.35, 1.2), {"yaw": 180})])}, *SOL], sfx=[snd("whoosh_short", 0, -3), snd("extra/creak", 8, -2)], shadow=SH(0, 0, 20), **rayo())
c = W("But I pulled"); k = fr(W("pulled"), c)
S("64_pull", c, [A("pip", -1.1, -0.75, 0, "roar", clips=[("heave", at_frame(max(1, k - 2)))], path=[{"f": 0, "pos": [-1.1, -0.75]}, {"f": k + 3, "pos": [-1.1, -0.75]}, {"f": k + 12, "pos": [-1.1, -2.2]}]), A("milo", -1.1, 1.0, 180, "scream", scale=[{"f": 0, "v": MK}], path=[{"f": 0, "pos": [-1.1, 1.0]}, {"f": k + 3, "pos": [-1.1, 0.8]}, {"f": k + 12, "pos": [-1.1, -0.5]}], lift=[{"f": 0, "y": 0.1}, {"f": k + 3, "y": 0.35}, {"f": k + 12, "y": 2.5}], clips=[("reachForward", -9)])],
  cam((-5.0, 4.2, 8.2), (-1.1, 3.4, 0), (-4.4, 3.4, 7.4), (-1.1, 4.0, -0.8), 48, shake=shake(k + 3, k + 16, 1.0)), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO, sides=[1]), {"type": "frogBoots", "scale": MK, "keys": kk([(0, (-1.1, -0.35, 1.2), {"yaw": 180})])}, salpica((-1.1, 0.4, 1.2), k + 3, 4, 30, 4), {"type": "bits", "pos": [-1.1, 0.5, 1.2], "at": k + 3, "count": 26, "colors": ["#dff2fa", "#9ad0e8", "#8a6040"], "speed": 0.42, "size": 0.26, "up": 0.7}, *SOL], sfx=[snd("hit", k + 3, 5), snd("pop_b", k + 4, 2), snd("extra/splash", k + 4, -2)], shadow=SH(0, 0, 22), punch=[k + 3], **rayo())
c = W("right out of his")
S("65_boots", c, [], cam((-3.2, 1.7, 4.4), (-1.1, 0.8, 1.3), (-2.8, 1.5, 3.8), (-1.1, 0.8, 1.3), 40), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), {"type": "frogBoots", "scale": MK, "keys": kk([(0, (-1.1, -0.35, 1.2), {"yaw": 180, "roll": 7}), (6, (-1.1, -0.35, 1.2), {"yaw": 180, "roll": -5}), (12, (-1.1, -0.35, 1.2), {"yaw": 180, "roll": 0})])}, huellas(milo_tr(pts=[[-1.1, 3.2], [-1.1, 1.0]])), *SOL], sfx=[snd("extra/quack", 3, -8), snd("extra/drip", 9, -3)], shadow=SH(0, 1, 16), **rayo())
c = W("I picked him up"); k = fr(W("the backpack"), c)
CON = lambda h=2.3, i=1, yaw=180: {"type": "floatProp", "kind": "backpack", "color": "#3a6ad8", "follow": i, "keys": [{"f": 0, "pos": [0, h - 0.3, 0], "scale": 0.8, "yaw": yaw, "pitch": 12}]}
S("65b_pick", c, [A("pip", -0.4, -3.0, 50, "grittedAngry", faces=[(W("the snail"), "bigHappy")], clips=[("heave", at_frame(0)), ("carry", at_frame(k))]), a_cuestas([(0, -0.4, -3.0)], 50, "hollowShock", bob=False, h=3.3, arms="rest", faces=[(W("the snail"), "whoop")])], cam((5.4, 2.4, 5.0), (-0.4, 3.6, -3.0), (4.6, 3.0, 3.6), (-0.4, 4.0, -3.0), 46), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO, sides=[-1]), {**CON(yaw=50)}, {"type": "snailPal", "keys": kk([(0, (3.0, 0, -4.2), {"yaw": -60, "scale": 0.52, "lid": 0.2}), (max(1, W("the snail") * 0 + fr(W("the snail"), c) - 4), (3.0, 0, -4.2), {"yaw": -60, "scale": 0.52, "lid": 0}), (fr(W("the snail"), c) + 6, (0.45, 3.62, -3.75), {"yaw": 30, "scale": 0.52, "lid": 0, "hop": 1.6})])}, *SOL], sfx=[snd("whoosh_short", 0, -3), snd("pop_b", k, -4), snd("pop_b", fr(W("the snail"), c) + 5, -2)], shadow=SH(0, -2, 22), **rayo())
CONTRA = {**RAYO, "lights": {**RAYO["lights"], "key": {**RAYO["lights"]["key"], "from": [-0.55, 0.55, -0.6]}}}
rayoB = lambda **p: {**rayo(**p), "look_": CONTRA}
c = W("Then I put my foot")
S("65c_foot", c, [A("pip", 1.95, -3.6, 180, "grittedAngry", clips=[("walk", -2)], path=[{"f": 0, "pos": [1.95, -2.6]}, {"u": 1, "pos": [1.95, -5.2]}])], cam((4.4, 1.3, -7.6), (1.7, 0.9, -4.4), (3.9, 0.9, -8.0), (1.6, 0.6, -5.2), 40), vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), huellas(vuelta(1)), *SOL], sfx=[snd("riser", 0, -5)], shadow=SH(0, -4, 16), **rayoB())
shots[-1]["detail"] = True     # the foot, on purpose
def paso(id, c, side, cam_):
    S(id, c, [A("pip", 1.5, -6.2 - side, 180, "grittedAngry", clips=[("walk", -2)], path=[{"f": 0, "pos": [1.5, -5.4 - side]}, {"u": 1, "pos": [1.5, -6.6 - side]}])], cam_, vfx=[rio((0, -0.8), **BRAVO), puente(**ROTO), huellas(vuelta(1, lit=[0, 16])), {"type": "bits", "pos": [1.5 + side * 0.4, 0.3, -6.4 - side], "at": 1, "count": 22, "colors": ["#ffb040", "#ffe0a0", "#8a6040"], "speed": 0.3, "size": 0.16, "up": 0.4}, *SOL], sfx=[snd("hit", 1, -1), snd("bell_pop", 1, -2 - side)], shadow=SH(0, -6, 16), **rayoB())
    shots[-1]["detail"] = True
paso("65d_one", W("One. Two"), 0, cam((-1.8, 0.9, -9.4), (1.4, 0.9, -6.4), (-1.6, 0.8, -9.2), (1.4, 0.8, -6.6), 40))
paso("65e_two", W("Two. The bridge"), 1, cam((4.6, 1.0, -10.6), (1.6, 1.0, -7.4), (4.4, 0.9, -10.4), (1.6, 0.9, -7.6), 40))
c = W("The bridge fell")
P30 = [(0, 1.5, -5), (60, 1.5, -20)]
S("65f_fell", c, [A("pip", 1.5, -5, 180, "scream", clips=[("runLeaning", -4)], path=camino(*P30)), a_cuestas(P30, 180, "scream")], cam((-1.6, 4.6, -20), (1.0, 2.6, -3), (-1.4, 5.0, -33), (1.0, 2.6, -15), 52, shake=shake(0, 40, 0.6, 0.985)), vfx=[rio((0, -0.8), **BRAVO), puente(gone=[[24, 3.2]], falls=[{"f": 0, "from": 3.2, "to": -14, "dur": 42}]), huellas(vuelta(1, lit=[0, 50])), salpica((0, -0.5, 1), 10, 7), salpica((0, -0.5, -4), 22, 8), CON(2.05), *SOL], sfx=[snd("extra/creak", 0, 0), snd("hit", 6, 1), snd("hit", 16, 2), snd("extra/splash", 10, 0), snd("extra/rumble", 0, 1)], shadow=SH(0, -10, 44), **rayoB())
c = W("Thirty-one steps")
P31 = [(0, 1.5, -4), (60, 1.5, -26)]
S("66_steps", c, [A("pip", 1.5, -4, 180, "grittedAngry", clips=[("runLeaning", -4)], path=camino(*P31)), a_cuestas(P31, 180, "whoop")], cam((-3.4, 1.4, -15), (1.4, 3.0, -4), (-3.2, 1.6, -26), (1.4, 3.0, -15), 48, shake=shake(0, 30, 0.35, 0.99)), vfx=[rio((0, -0.8), **BRAVO), puente(gone=[[24, 3.2]], falls=[{"f": 4, "from": 3.2, "to": -14, "dur": 44}]), huellas(vuelta(1, lit=[0, 60])), CON(2.05), *SOL], sfx=[snd("extra/creak", 0, -2)] + [snd("click", f, -1) for f in (2, 8, 14, 20, 26)], shadow=SH(0, -14, 40), **rayoB())
hud("Thirty-one steps", "Steps", "31", HUD_OK)
c = W("I didn't miss one")
P32 = [(0, 1.5, -14), (50, 1.5, -31)]
S("67_miss", c, [A("pip", 1.5, -14, 180, "grittedAngry", clips=[("runLeaning", -4)], path=camino(*P32)), a_cuestas(P32, 180, "whoop")], cam((3.2, 9.6, -5), (1.2, 0.8, -15), (3.0, 9.0, -18), (1.2, 1.0, -28), 50, shake=shake(0, 30, 0.4, 0.99)), vfx=[rio((0, -0.8), **BRAVO), puente(gone=[[24, -8]], falls=[{"f": 0, "from": -8, "to": -24, "dur": 26}]), huellas(vuelta(1, lit=[0, 50])), salpica((0, -0.5, -9), 6, 7), salpica((0, -0.5, -15), 16, 8), CON(2.05), *SOL], sfx=[snd("hit", 5, 0), snd("hit", 14, 1), snd("extra/splash", 8, 0), snd("extra/rumble", 0, 0)], shadow=SH(0, -20, 44), **rayo())
c = W("His footprints stopped"); k = fr(W("because"), c)
S("68_because", c, [A("pip", 0, -30.4, 0, "bigHappy", clips=[("carry", -9)]), a_cuestas([(0, 0, -30.4)], 0, "whoop", bob=False, h=3.3, arms="cheerLoop")], cam((3.8, 3.2, -18.6), (0, 3.8, -30.4), (2.6, 3.4, -20.6), (0, 4.0, -30.4), 44), vfx=[rio((0, -1.4), **BRAVO), huellas(ida(), vuelta(1)), brillo("#ffd890", (0, 6, -28), (22, 12, 14), 90), hombro_t(0, 1, key={"smile": 1})], sfx=[snd("extra/crowd_cheer", 4, -8), snd("bell_pop", 2, -4)], shadow=SH(0, -30, 26), **rayo())
c = W("his feet never")
S("69_feet", c, [A("pip", 0, -30.4, 90, "bigHappy", clips=[("carry", -9)]), a_cuestas([(0, 0, -30.4)], 90, "bigHappy", bob=False, h=2.3, arms="rest")], cam((-5.6, 1.5, -24.0), (-0.7, 2.5, -30.4), (-4.8, 1.2, -25.2), (-0.8, 2.1, -30.4), 42), vfx=[rio((0, -1.4), **BRAVO), huellas(dict(pts=[[-8, -30.4], [3, -30.4]], color=CPIP, size=1.12, step=1.7, deep=1)), brillo("#ffd890", (0, 4, -28), (16, 8, 10), 70)], sfx=[snd("bell", 2, -5)], shadow=SH(0, -30, 22), **rayo())
# ================================================================== the loop
ALBA2 = calle("VALLEY_DAWN", flags=[4, -12], lamps=0.4)
UNA = lambda **kw: huellas(dict(pts=[[0, -9], [0, 26]], color=CPIP, size=1.12, step=1.75, deep=1, **kw))
c = W("Now there's a new")
S("70_line", c, [], cam((3.6, 2.0, 15.4), (0, 0.6, 2), (2.8, 3.0, 13.2), (0, 0.8, 0), 48), vfx=[UNA(show=[-4, 26]), brillo("#ffd8a0", (0, 5, 4), (16, 9, 20), 60)], sfx=[snd("bell_pop", 2, -4), snd("bell_pop", 9, -5), snd("bell_pop", 16, -5)], shadow=SH(0, 4, 36), **ALBA2)
c = W("He has legs")
S("71_legs", c, [A("pip", 0, -3, 0, "awkward"), a_cuestas([(0, 0, -3)], 0, "tongueOut", bob=False, h=3.3, arms="rest")], cam((3.0, 4.7, 4.2), (0.5, 4.3, -3), (2.5, 4.7, 3.2), (0.6, 4.4, -3), 38), vfx=[UNA(), hombro_t(0, 1, key={"lid": 0.62, "look": [-0.5, 0.4, 0]}, talkWords=[c, c + 4])], sfx=[snd("pop_b", 0, -4)], shadow=SH(0, -3, 20), **ALBA2)
c = W("Tomorrow, I walk")
PF = [(0, 0, -6), (70, 0, 5)]
S("72_walk", c, [A("pip", 0, -6, 0, "bigHappy", clips=[("walk", -4)], path=camino(*PF)), a_cuestas(PF, 0, "bigHappy", h=3.3, arms="cheerLoop")], cam((-3.4, 3.0, 9), (0, 3.7, -5), (-2.8, 3.0, 13), (0, 3.8, 0), 44), vfx=[UNA(lit=[0, 60]), hombro_t(0, 1, key={"lid": 0.5}), brillo("#ffd8a0", (0, 5, 4), (16, 9, 20), 60)], crowds=[gente(5, [-7, -30, -4.6, -12], 40, "calm", 4), gente(5, [4.6, -30, 7, -12], -40, "calm", 7)], sfx=[snd("click", 4, -5), snd("click", 16, -5), snd("click", 28, -5)], shadow=SH(0, 0, 34), **ALBA2)
c = W("And there's only one")
S("73_loop", c, [A("pip", 0.2, -3.6, 0, "bigHappy", clips=[("carry", -9)]), a_cuestas([(0, 0.2, -3.6)], 0, "asleepSmile", bob=False, h=3.3, arms="rest")],
  {"fov": 50, "keys": [{"f": 0, "pos": [2.0, 5.2, 7.4], "target": [0.1, 3.0, -3.2]}, {"u": 0.35, "pos": [2.4, 5.6, 8.4], "target": [0.1, 3.0, -3.2]}, {"u": 1, "pos": [0.4, 30, 6], "target": [0.2, 0, -1.5], "ease": "easeInOutSine"}]}, vfx=[UNA(lit=[10, 60]), hombro_t(0, 1, key={"lid": 0.6, "smile": 1}), brillo("#ffd8a0", (0, 5, 4), (16, 9, 20), 60)], sfx=[snd("bell", 0, -6), snd("whoosh_air", 14, -6)], shadow=SH(0, 0, 40), **ALBA2)

finish("narration", names=["Milo", "Turbo", "Milo's"], keys=["footprints already did", "one day early", "never been wrong", "they stopped", "Yet", "weakest", "forty", "no door", "four hundred", "deeper", "twice as much", "never leaving without him", "Thirty-one", "never touched the ground", "one set"], endHold=9)
