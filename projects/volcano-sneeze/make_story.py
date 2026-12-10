"""Writes story.json for 'The Volcano Sneezes Once a Year'. Shots are listed in order with the word index they start on.
usage: python projects/volcano-sneeze/make_story.py   (run from the studio folder, after align.py wrote words.json)
Helpers (scenes, cameras, crowds, props, sounds) come from skill/references/long-story-example.py."""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- scenes
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
FOG = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0026},
       "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}}}
DUSK = {"sky": {"top": "#7f5f96", "horizon": "#e8a0a0", "gradientHeight": 0.55, "haze": "#eab0a8", "hazeHeight": 0.06, "cloudLight": "#f6c8c0", "cloudDark": "#8f6488", "cloudCover": 0.5, "cloudScale": 1.2, "cloudSeed": 4},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a2a30", "intensity": 1.0}, "key": {"color": "#ffc4a4", "intensity": 2.2, "from": [0.4, 0.5, 0.8], "shadow": True}}}
LATE_POST = {"toneMapping": "none", "exposure": 0.8, "bloom": {"strength": 0.25, "radius": 0.6, "threshold": 0.95}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.03, 0.99, 0.94], "gamma": 1, "vignette": 0}}
LATE = {"lights": {"hemi": {"sky": "#e8cdb8", "ground": "#8a6a58", "intensity": 0.75}, "key": {"color": "#ffe2c0", "intensity": 2.3, "from": [0.5, 0.42, 0.7], "shadow": True}}, "post": LATE_POST}
LATE_IN = {"lights": {"hemi": {"sky": "#e6cfb8", "ground": "#8a6a54", "intensity": 1.45}, "key": {"color": "#ffe2c4", "intensity": 1.7, "from": [0.5, 0.6, 0.7], "shadow": True}}, "post": LATE_POST}
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.36, "radius": 0.8, "threshold": 0.92}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 0.97, 0.9], "gamma": 1, "vignette": 0}}
NIGHT_L = {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#9a6a60", "ground": "#3a2018", "intensity": 1.5}, "key": {"color": "#ffe8dc", "intensity": 2.8, "from": [0.35, 0.6, 0.8], "shadow": True}}}
KITCH_L = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55}, "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [-0.55, 0.6, 0.6], "shadow": True}}}   # warm light from the window side
SIGN_AWAY = {"sign": {"x": -9.55, "y": -80, "z": -18, "w": 4, "h": 7, "panel": "#786a92", "trim": "#847690", "glyph": "#8f8068", "yaw": 0}}
SCENES = {
    "street":  dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -8], "extent": 44}),
    "dusk":    dict(set="fireStreet", setParams={"houses": {"lit": 0.5}}, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow={"focus": [0, 0, -8], "extent": 44}),
    "night":   dict(set="fireStreet", setParams={"houses": {"lit": 0.75}, "flames": False}, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -8], "extent": 44}),
    "plaza":   dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DAY_COOL", lookOverrides={"sky": BLUE_SKY, "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 1.0}, "key": {"color": "#fff0d8", "intensity": 2.8, "from": [0.5, 0.62, 0.62], "shadow": True}}}, shadow={"focus": [0, 0, -4], "extent": 30}),
    "plazaN":  dict(set="tabletPlaza", setParams=SIGN_AWAY, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -4], "extent": 30}),
    "kitchen": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "river":   dict(set="waterStreet", setParams={"ground": {"stone": "#cdb98e", "stoneDark": "#a8946c", "gap": "#8a7858"}}, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [6, 0, -14], "extent": 50}),
}

# ---------------------------------------------------------------- helpers
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if isinstance(w, int) and w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk"}
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan"}
HELD = lambda clip: (clip, -990)          # pose already held when the shot starts (at = -10)

def cam(target, frm, push=0.2, whip=None, out=None, shake=None, fov=47, rise=0, pan=None, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5                      # a close-up: barely push, or the head leaves the frame
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.05) if near else push * 1.3) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += 0.9 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)   # drift sideways, alternating
    keys = []
    if whip: keys += [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}]
    else: keys += [{"u": 0, "pos": p0, "target": t}]
    t1 = pan if pan else t
    if out:
        keys += [{"u": 0.9, "pos": p1, "target": t1, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t1[0] + out, t1[1], t1[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t1, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def track(target, frm, delta, push=0.0, shake=None):
    """the camera travels with a walker: position and target both move by delta (x, y, z)"""
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda f=0, n=50: [{"f0": f, "f1": f + n, "ampDeg": [0.04, 0.5], "mode": "alt", "bursts": 2}]

CUE = [0]; NIGHT = [False]
def cloud(x, z, kind="pillow", cue=None, appear=None, pour=None, vanish=None, **kw):
    base = {"pillow": dict(pos=[x, 7.3, z], size=3.0, dark=0.3), "barn": dict(pos=[x, 11.5, z - 1], size=15, dark=0.5, rain=0.6), "mid": dict(pos=[x, 9.5, z], size=7, dark=0.45)}[kind]
    v = {"type": "cloud", **base, **kw}
    if NIGHT[0]: v.setdefault("glow", 0.22)
    for k, w in (("appear", appear), ("pour", pour), ("vanish", vanish)):
        if w is not None: v[k] = fr(w) - fr(CUE[0])
    return v
SMOKE = "#2e2624"
def flames(spots, size=5.0, light=0):
    sz = min(size, 5.0) * 0.8
    return [{"type": "flame", "pos": list(s), "size": sz, "light": light} for s in spots] + \
           [{"type": "steam", "pos": [s[0], s[1] + sz * 1.6, s[2]], "count": 7, "spread": 3, "rise": 14, "size": 6, "color": SMOKE, "opacity": 0.42} for s in list(spots)[:4]]
EMBERS = lambda c=(0, 12, -14), n=320, size=0.16: {"type": "embers", "count": n, "box": [60, 30, 60], "centre": list(c), "size": size}
RAIN = lambda c=(0, 13, -4), n=2600: {"type": "rain", "count": n, "box": [44, 30, 34], "centre": list(c)}
STEAM = lambda pos, n=14, size=7, color="#e6e2de", op=0.35: {"type": "steam", "pos": list(pos), "count": n, "spread": 8, "rise": 9, "size": size, "color": color, "opacity": op}
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, cheer=0.0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}
def TOWN(seed=1, cheer=0.0, z0=-70, z1=-14, mood="calm", walk=0.4, run=False):
    """the town behind the subject: a busy band where people walk both ways, a far band, a few bystanders at the side"""
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True, run=run)
    return [crowd([-8, z0, 12, z1], 34, "water", 0, cheer, seed, **w), crowd([-8, z0, 12, z1], 26, "fire", 0, cheer, seed + 7, **w),
            crowd([-8, z0 - 70, 14, z0 - 4], 26, "water", 0, cheer, seed + 3, **w), crowd([7, z1 + 1, 13, z1 + 9], 5, "fire", -40, cheer, seed + 5, mood=mood)]
def SIDES(seed=1, mood="calm", walk=0.5, run=False, z0=-80, z1=-4):
    """people on both sides of a clear lane down the middle (x 0 to 4), for shots where someone travels along the street"""
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True, run=run)
    return [crowd([-8, z0, -2.5, z1], 22, "water", 60, 0, seed, **w), crowd([6.5, z0, 13, z1], 22, "fire", -60, 0, seed + 4, **w)]
ROOFS = [(-15, 15, -6), (-15, 16, -30), (-14, 15, -52), (-15, 17, -78), (-14, 16, -104)]
WELL = lambda x, z: [dict(shape="cyl", pos=[x, 0.9, z], size=[1.9, 1.8], color="#8c8a92"), dict(shape="cyl", pos=[x, 1.82, z], size=[1.55, 0.06], color="#15131a"),
                     dict(shape="box", pos=[x - 1.8, 2.6, z], size=[0.3, 5.2, 0.3], color="#6a4a32"), dict(shape="box", pos=[x + 1.8, 2.6, z], size=[0.3, 5.2, 0.3], color="#6a4a32"),
                     dict(shape="box", pos=[x, 5.2, z], size=[4.4, 0.35, 0.5], color="#6a4a32"), dict(shape="box", pos=[x, 5.7, z], size=[5, 0.3, 2.4], color="#9a4a40", rotZ=0)]
OLD_BOAT = lambda x, z, y=0.9, tilt=14: [dict(shape="box", pos=[x, y, z], size=[3.4, 1.6, 9], color="#7a4a2e", rotZ=tilt, rotY=20), dict(shape="box", pos=[x, y + 0.9, z], size=[3.8, 0.3, 9.4], color="#c8a070", rotZ=tilt, rotY=20),
                                    dict(shape="cyl", pos=[x + 0.6, y + 4.2, z], size=[0.16, 7], color="#5a3a26", rotZ=tilt), dict(shape="box", pos=[x + 1.2, y + 5.2, z], size=[0.1, 3.4, 2.6], color="#f0ece0", rotZ=tilt, rotY=20)]
def BOAT(x, z, y=0.8, tilt=18, yaw=25):
    """a small sailing boat: hull with a pointed bow, pale deck, keel, mast and a slack sail. tilt = lying on its side"""
    r = dict(rotZ=tilt, rotY=yaw); s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    f = lambda d: [x + s * d, y, z + c * d]
    return [dict(shape="box", pos=f(0), size=[3.2, 1.5, 7], color="#7a4a2e", **r), dict(shape="box", pos=f(3.6), size=[2.26, 1.5, 2.26], color="#7a4a2e", rotZ=tilt, rotY=yaw + 45),
            dict(shape="box", pos=[x + s * -3.3, y + 0.2, z + c * -3.3], size=[3.0, 1.9, 0.5], color="#5e3822", **r), dict(shape="box", pos=[x, y + 0.78, z], size=[2.8, 0.14, 6.6], color="#d8b888", **r),
            dict(shape="box", pos=[x, y - 0.85, z], size=[0.4, 0.4, 7.4], color="#3a2418", **r), dict(shape="cyl", pos=[x + math.sin(math.radians(tilt)) * -3.2, y + 3.6, z], size=[0.17, 5.6], color="#4a3222", rotZ=tilt),
            dict(shape="box", pos=[x + math.sin(math.radians(tilt)) * -3.6 + 0.9, y + 4.4, z + 0.4], size=[0.08, 3.0, 2.2], color="#efe8d8", rotZ=tilt + 6, rotY=yaw + 8),
            dict(shape="box", pos=[x + 0.4, y + 0.95, z - 1.2], size=[1.2, 0.5, 1.0], color="#9a6a40", **r)]
def RIVERBED(water=False):
    """what makes the street read as a river bed: stone banks, a bridge, mooring posts, and cracked mud (or water)"""
    it = [dict(shape="box", pos=[-9.0, 1.3, -180], size=[1.4, 2.6, 400], color="#8a8c96"), dict(shape="box", pos=[20.5, 1.6, -180], size=[2.0, 3.2, 400], color="#8a8c96"), dict(shape="box", pos=[24.5, 1.5, -180], size=[6, 3.0, 400], color="#b8a888"),
          dict(shape="box", pos=[5.7, 8.2, -64], size=[31, 1.3, 5.5], color="#9a9ca6"), dict(shape="box", pos=[5.7, 9.4, -61.4], size=[31, 1.1, 0.5], color="#7c7e88"), dict(shape="box", pos=[5.7, 9.4, -66.6], size=[31, 1.1, 0.5], color="#7c7e88"),
          dict(shape="box", pos=[-2.5, 3.8, -64], size=[2.4, 7.6, 5], color="#8a8c96"), dict(shape="box", pos=[13.5, 3.8, -64], size=[2.4, 7.6, 5], color="#8a8c96")]
    for k, z in enumerate((-6, -20, -36)): it += [dict(shape="cyl", pos=[-7.6, 1.6, z], size=[0.3, 3.2], color="#5a4030"), dict(shape="cyl", pos=[-7.6, 2.7, z], size=[0.38, 0.3], color="#c8b48a")]
    if not water:
        for k in range(16): it.append(dict(shape="box", pos=[-5 + (k * 7.3) % 23, 0.03, -4 - k * 5.1], size=[0.22, 0.05, 3.2 + (k % 3)], color="#7a6a4c", rotY=(k * 53) % 180))
        it += [dict(shape="cyl", pos=[2.5, 0.35, -9], size=[0.9, 0.7, 0.7], color="#6a4a30", rotZ=90), dict(shape="box", pos=[14, 0.3, -18], size=[2.2, 0.6, 1.4], color="#8a6a48", rotY=30)]
    return it
WAGON = lambda x, z: [dict(shape="box", pos=[x, 2.0, z], size=[7, 2.4, 3.4], color="#b02a22"), dict(shape="cyl", pos=[x - 1.2, 4.2, z], size=[1.1, 2.2], color="#d8b03a"),
                      dict(shape="cyl", pos=[x - 2.4, 0.9, z + 1.8], size=[0.9, 0.4], color="#2a2422", rotX=90), dict(shape="cyl", pos=[x + 2.4, 0.9, z + 1.8], size=[0.9, 0.4], color="#2a2422", rotX=90),
                      dict(shape="cyl", pos=[x + 3.2, 3.6, z + 0.6], size=[0.22, 3.2], color="#d8b03a", rotZ=-60)]

def stall(x, z, col, rot=0):
    return [dict(shape="box", pos=[x, 1.3, z], size=[4.2, 2.6, 2.2], color="#7a5a3c", rotY=rot), dict(shape="box", pos=[x, 2.75, z], size=[4.4, 0.3, 2.4], color="#c9a878", rotY=rot),
            dict(shape="box", pos=[x - 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"), dict(shape="box", pos=[x + 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"),
            dict(shape="box", pos=[x, 7.3, z - 0.2], size=[5.2, 0.35, 3.4], color=col, rotX=14, rotY=rot), dict(shape="box", pos=[x - 1, 3.2, z], size=[0.9, 0.7, 0.9], color="#d84a3a"), dict(shape="box", pos=[x + 0.6, 3.2, z], size=[1.1, 0.6, 0.9], color="#e8b83a")]
def barrel(x, z): return [dict(shape="cyl", pos=[x, 0.9, z], size=[0.75, 1.8, 0.65], color="#6a4a30"), dict(shape="cyl", pos=[x, 1.5, z], size=[0.78, 0.14], color="#2a2420")]
def banner(x, z, col): return [dict(shape="cyl", pos=[x, 5, z], size=[0.14, 10], color="#4a3a30"), dict(shape="box", pos=[x + 0.9, 8.2, z], size=[1.7, 3.2, 0.08], color=col)]
STREET_DRESS = stall(-6.6, -24, "#c8382c", 8) + stall(7.5, -32, "#2f8f83", -10) + stall(-6.2, -52, "#e8b83a", 5) + barrel(-8.4, -3) + barrel(-7.2, -3.6) + barrel(9, -15) + banner(-8.8, -12, "#c8382c") + banner(-8.8, -40, "#2f8f83") + banner(11, -24, "#e8b83a") + \
               [dict(shape="box", pos=[-7.8, 0.7, -9], size=[1.4, 1.4, 1.4], color="#8a6a48", rotY=20), dict(shape="box", pos=[-7.6, 1.9, -9.1], size=[1.0, 1.0, 1.0], color="#9a7a54", rotY=-15)]
PLAZA_DRESS = stall(-10.5, -16, "#c8382c", 20) + stall(11, -18, "#2f8f83", -20) + barrel(-6.5, -22) + barrel(-5.2, -23) + barrel(8, -24) + banner(-13.5, -24, "#e8b83a") + banner(13.5, -24, "#c8382c") + \
              [dict(shape="box", pos=[13, 0.8, -10], size=[1.6, 1.6, 1.6], color="#8a6a48", rotY=25), dict(shape="box", pos=[13.2, 2.2, -10.2], size=[1.1, 1.1, 1.1], color="#9a7a54")]
KITCHEN_DRESS = [dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"), dict(shape="box", pos=[-10.5, 4.3, -9.25], size=[4.6, 0.15, 0.2], color="#5a3a26"), dict(shape="box", pos=[-10.5, 2.1, -9.25], size=[4.6, 0.15, 0.2], color="#5a3a26"),
                 dict(shape="box", pos=[3, 1.6, -9.8], size=[3.4, 3.2, 2], color="#3a3a40"), dict(shape="cyl", pos=[2.4, 3.55, -9.8], size=[0.6, 0.7], color="#b0b4ba"), dict(shape="cyl", pos=[3.8, 3.45, -9.8], size=[0.45, 0.5], color="#c8502a"),
                 dict(shape="box", pos=[-3, 7.2, -10.8], size=[2.6, 2, 0.15], color="#e8d8a8"), dict(shape="box", pos=[-3, 7.2, -10.72], size=[2.0, 1.4, 0.1], color="#5a8ab0"),
                 dict(shape="cyl", pos=[8, 0.9, -9.6], size=[0.8, 1.8, 0.7], color="#6a4a30"), dict(shape="box", pos=[10.5, 1.0, -9.6], size=[2, 2, 2], color="#9a7a54", rotY=12)]
def DINNER(x, z, dish=True):
    it = [dict(shape="box", pos=[x, 2.75, z], size=[9, 0.3, 3], color="#a87a48"), dict(shape="box", pos=[x, 2.92, z], size=[8.4, 0.05, 2.4], color="#e8e0d0")]
    for sx in (-4, 4):
        for sz in (-1.2, 1.2): it.append(dict(shape="box", pos=[x + sx, 1.3, z + sz], size=[0.35, 2.6, 0.35], color="#7a5632"))
    for sx in (-2.4, 2.4): it += [dict(shape="cyl", pos=[x + sx, 3.0, z + 0.3], size=[0.75, 0.08], color="#f6f2ea"), dict(shape="box", pos=[x + sx + 1.1, 3.0, z + 0.3], size=[0.1, 0.05, 0.9], color="#b8bcc4")]
    it += [dict(shape="cyl", pos=[x, 3.35, z - 0.5], size=[0.12, 0.8], color="#f4ecd8"), dict(shape="cyl", pos=[x, 3.82, z - 0.5], size=[0.07, 0.16], color="#ffd060", glow=1.6)]
    if dish: it += CASSEROLE(x, 3.02, z + 0.4)
    return it
def CASSEROLE(x, y, z): return [dict(shape="box", pos=[x, y + 0.3, z], size=[1.9, 0.6, 1.3], color="#b0401e"), dict(shape="box", pos=[x, y + 0.64, z], size=[1.7, 0.12, 1.1], color="#e8b040"),
                                dict(shape="box", pos=[x - 1.1, y + 0.42, z], size=[0.35, 0.14, 0.5], color="#8a2e16"), dict(shape="box", pos=[x + 1.1, y + 0.42, z], size=[0.35, 0.14, 0.5], color="#8a2e16")]
KITCHEN_DRESS += [dict(shape="box", pos=[-2, 0.03, -4], size=[11, 0.06, 7], color="#9a3a34"), dict(shape="box", pos=[-2, 0.045, -4], size=[9.6, 0.06, 5.6], color="#c8a46a"),
                  dict(shape="box", pos=[-14.6, 8, -2.4], size=[0.25, 4.6, 1.3], color="#c0443a"), dict(shape="box", pos=[-14.6, 8, -8.6], size=[0.25, 4.6, 1.3], color="#c0443a"), dict(shape="box", pos=[-14.6, 10.3, -5.5], size=[0.3, 0.35, 7.6], color="#6a4a30"),
                  dict(shape="cyl", pos=[-2, 10.6, -5], size=[0.05, 2.6], color="#2a2420"), dict(shape="cyl", pos=[-2, 9.1, -5], size=[0.35, 0.7, 1.0], color="#e8b83a", glow=0.5),
                  dict(shape="box", pos=[8.5, 4.6, -10.6], size=[4.2, 0.2, 0.9], color="#6a4a30"), dict(shape="cyl", pos=[7.4, 5.1, -10.6], size=[0.4, 0.8], color="#4a7a9a"), dict(shape="cyl", pos=[8.6, 5.0, -10.6], size=[0.35, 0.6], color="#d8d0c0"), dict(shape="cyl", pos=[9.7, 5.15, -10.6], size=[0.3, 0.9], color="#5a8a4a")]
DRESS = {"street": STREET_DRESS, "dusk": STREET_DRESS, "night": STREET_DRESS, "plaza": PLAZA_DRESS, "plazaN": PLAZA_DRESS, "kitchen": KITCHEN_DRESS}

def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, **over):
    dress = over.pop('dress', True)
    vfx = list(vfx) + ([props(*DRESS[scene])] if scene in DRESS and dress else [])
    for i, a in enumerate(actors):
        if a.get('talk') is False: del a['talk']
        elif 'talk' not in a and i == 0 and a['faces'][0]['v'] in TALKERS: a['talk'] = True   # the first actor mouths the narrator's words
    NIGHT[0] = False
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    # ---- sounds that follow from what is on screen (recordings in sfx/, see scripts/sfx_fetch.py)
    sfx, layers = list(MANUAL_SFX.get(cue, [])), {}
    def layer(kind, gain, at_=0): layers[kind] = max(layers.get(kind, (-99, 0))[0], gain), min(layers.get(kind, (0, at_))[1], at_)
    for v in vfx:
        if v["type"] == "cloud":
            big = v.get("size", 3) >= 10
            if "appear" in v: sfx.append({"type": "pop", "at": max(0, v["appear"])})
            if "pour" in v:
                if big: layer("rain_heavy", 4, max(0, v["pour"]))
                else: sfx.append({"type": "splash", "at": max(0, v["pour"])})
            elif v.get("rain", 0.5) > 0 and "vanish" not in v:
                layer("rain_light", (0 if big else -9) + (4 if v.get("rain", 0.5) > 0.9 else 0))
        elif v["type"] == "rain": layer("rain_heavy" if v.get("count", 3000) >= 1000 else "rain_light", 0)
        elif v["type"] == "flame": layer("fire", 0 if sum(1 for q in vfx if q["type"] == "flame") >= 3 else -5)
        elif v["type"] == "steam" and v.get("color", "#e6e2de") in ("#e6e2de", "#f2efe9") and not any(x["type"] == "hiss" for x in sfx): sfx.append({"type": "hiss", "at": 0, "gain": -4})
    sfx += [{"type": k, "at": at_, "dur": "shot", "gain": g} for k, (g, at_) in layers.items()]
    sfx = [x for x in sfx if os.path.exists(os.path.join(HERE, "..", "..", "sfx", x["type"] + ".wav"))]
    if sfx: s["sfx"] = sfx
    shots.append(s)
def at(cue, night=False): CUE[0] = cue; NIGHT[0] = night; return cue

# ---------------------------------------------------------------- this story
VSH = {"focus": [0, 0, -200], "extent": 260}
SCENES.update({
    "volc":   dict(set="volcano", setParams={"lavaGlow": 1.4}, look="DAY_SUN", lookOverrides=FOG, shadow=VSH),
    "volcD":  dict(set="volcano", setParams={"lavaGlow": 2.6, "houses": {"lit": 0.5}}, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow=VSH),
    "volcR":  dict(set="volcano", setParams={"lavaGlow": 3.4, "houses": {"lit": 0.7}}, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow=VSH),
    "plazaD": dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow={"focus": [0, 0, -4], "extent": 30}),
    "kitchT": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 3, -3], "extent": 26}),
})
DRESS.update({"dusk": STREET_DRESS, "plazaD": PLAZA_DRESS, "kitchT": KITCHEN_DRESS})
TOP = [0, 168, -260]
def vcam(frm=(0, 6, 30), target=(0, 60, -240), push=0.2, step=None, **kw):
    """the volcano is hundreds of studs away: push a fixed few studs toward it, never a fraction of the distance (that flew past the actors)"""
    p0, t = list(frm), list(target); d = math.dist(p0, t); k = (step if step is not None else 4 + 14 * push) / d
    if "to" in kw: return cam(t, p0, **kw)
    return cam(t, p0, to=[p0[i] + (t[i] - p0[i]) * k for i in range(3)], **kw)
def puff(size=40, n=40, color="#77737c", op=0.75, y=TOP[1] + 4): return {"type": "steam", "pos": [0, y, TOP[2]], "count": n, "spread": size * 1.6, "rise": 22, "size": size, "color": color, "opacity": op}
def smoke(size=90, y=TOP[1] + 30, dark=0.55, appear=None, vanish=None):
    v = {"type": "cloud", "pos": [0, y, TOP[2] + 20], "size": size, "dark": dark, "rain": 0}
    if appear is not None: v["appear"] = appear
    if vanish is not None: v["vanish"] = vanish
    return v
def glow(r, y=150, z=-236): return props(dict(shape="cyl", pos=[0, y, z], size=[r, 0.4], color="#fff6c8", rotX=90, glow=3.0))
BREAD = lambda x, y, z: props(dict(shape="box", pos=[x, y, z], size=[1.6, 0.7, 0.9], color="#3a2216", rotY=20), dict(shape="box", pos=[x, y + 0.38, z], size=[1.4, 0.1, 0.7], color="#5a3420", rotY=20))
def TALL_TABLE(x, z):
    it = [dict(shape="box", pos=[x, 6.1, z], size=[11, 0.45, 5], color="#a87a48"), dict(shape="box", pos=[x, 6.36, z], size=[10.4, 0.06, 4.4], color="#e8e0d0")]
    for sx in (-5, 5):
        for sz in (-2.2, 2.2): it.append(dict(shape="box", pos=[x + sx, 3.0, z + sz], size=[0.4, 6.0, 0.4], color="#7a5632"))
    return props(*it)
MIRROR = lambda x, y, z, s=0.9: dict(shape="box", pos=[x, y, z], size=[s, s * 1.2, 0.12], color="#eaf2ff", glow=1.8)
CUPS = props(*[dict(shape="cyl", pos=[-12.6 + k * 0.8, 4.75, -9.4], size=[0.28, 0.5], color=c) for k, c in enumerate(["#d84a3a", "#e8e0d0", "#4a7a9a", "#e8b83a"])])
PEPPER = lambda pos: {"type": "steam", "pos": list(pos), "count": 22, "spread": 5, "rise": 3, "size": 3.5, "color": "#7a3a22", "opacity": 0.6}
DUST = lambda pos: {"type": "steam", "pos": list(pos), "count": 10, "spread": 3, "rise": 4, "size": 2.2, "color": "#c8b89a", "opacity": 0.5}
SNEEZE = lambda pos: {"type": "steam", "pos": list(pos), "count": 14, "spread": 4, "rise": 2, "size": 2.0, "color": "#ffffff", "opacity": 0.55}
KIDS = lambda seed=40, cheer=0.6, mood="cheer": [crowd([-12, -16, 12, -6], 26, "water", 0, cheer, seed, mood=mood), crowd([-12, -16, 12, -6], 18, "fire", 0, cheer, seed + 1, mood=mood)]
FRONT = lambda seed=50, mood="worried", cheer=0.0: [crowd([-16, -40, 16, -12], 40, "water", 180, cheer, seed, mood=mood), crowd([-16, -40, 16, -12], 30, "fire", 180, cheer, seed + 1, mood=mood)]

# ---------------------------------------------------------------- cues found by phrase, so the script can change without renumbering
import re as _re
_norm = lambda s: _re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
WORDS = [_norm(w) for w in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().split() if _norm(w)]
_LAST = [-1]
def C(phrase):
    """index of the first word of `phrase`, searching forward from the previous cue"""
    p = [_norm(w) for w in phrase.split()]
    for i in range(_LAST[0] + 1, len(WORDS) - len(p) + 1):
        if WORDS[i:i + len(p)] == p: _LAST[0] = i; return i
    raise SystemExit(f"cue not found after word {_LAST[0]}: {phrase!r}")
MANUAL_SFX = {}
def M(c, *sounds): MANUAL_SFX[c] = [dict(s, at=s.get("at", 0)) for s in sounds]; return c
SIGN = lambda text, x, y, z, w=6, h=2.6, rotY=0, color="#f4e8c8", tc="#8a1e16": dict(shape="box", pos=[x, y, z], size=[w, h, 0.25], color=color, text=text, textColor=tc, rotY=rotY, glow=0.2)
POST = lambda x, z, y=4: dict(shape="box", pos=[x, y / 2, z - 0.2], size=[0.3, y, 0.3], color="#5a4030")
HAT = lambda x, y, z, rz=0: [dict(shape="cyl", pos=[x, y, z], size=[1.3, 0.12], color="#2a2436", rotZ=rz), dict(shape="cyl", pos=[x, y + 0.55, z], size=[0.75, 1.0], color="#2a2436", rotZ=rz), dict(shape="cyl", pos=[x, y + 0.2, z], size=[0.78, 0.2], color="#c8382c", rotZ=rz)]
CAT = lambda x, z, col="#8a8890": [dict(shape="box", pos=[x, 0.55, z], size=[1.3, 0.7, 0.6], color=col), dict(shape="box", pos=[x + 0.75, 1.05, z], size=[0.6, 0.55, 0.55], color=col),
                                    dict(shape="box", pos=[x + 0.6, 1.42, z], size=[0.14, 0.24, 0.14], color=col), dict(shape="box", pos=[x + 0.9, 1.42, z], size=[0.14, 0.24, 0.14], color=col),
                                    dict(shape="box", pos=[x - 0.75, 0.95, z], size=[0.14, 0.8, 0.14], color=col, rotZ=-25), dict(shape="box", pos=[x + 0.98, 1.1, z + 0.28], size=[0.08, 0.08, 0.02], color="#f2e05a"), dict(shape="box", pos=[x + 0.75, 1.1, z + 0.28], size=[0.08, 0.08, 0.02], color="#f2e05a")]
RULE_SIGN = props(SIGN("SNEEZE DAY\nSTAY INSIDE AT NOON!", 3.6, 7.4, -9, 5.6, 2.6, -12), POST(2.4, -9, 6.2), POST(4.8, -9, 6.2))
BAKERY_SIGN = props(SIGN("SNEEZE DAY\nTOASTED BREAD 1/2 PRICE", -3.4, 7.6, -11, 5.8, 2.4, 10, "#fff2d0", "#6a3a1a"), POST(-5.6, -11, 6.4), POST(-1.2, -11, 6.4))
COUNT_SIGN = lambda n: props(SIGN(f"SNEEZES IN A ROW\n{n}", 3.4, 7.6, -9, 5.0, 2.6, -12, "#1e2436", "#ffd83a"), POST(2.2, -9, 6.3), POST(4.6, -9, 6.3))

# ================================================================ A. the rule (hook: the hero big in frame, the volcano behind, before 1.5 s)
S("hook", at(M(C("In this town"), {"type": "whoosh_air"})), "volc", [A("achoo", 0, 0, 8, "bigHappy", faces=[(5, "scream"), (7, "laugh")], clips=[("handUpQuick", 4)])],
  vcam((1.6, 5.0, 10.5), (0, 9, -240), step=1.5, shake=[{"f0": 10, "f1": 40, "ampDeg": [0.15, 0.3], "mode": "alt", "bursts": 2}]), vfx=[SNEEZE((0.3, 4.4, 1.4))], crowds=FRONT(1, "calm"))
S("sneezes", at(C("You see")), "volc", [], vcam((30, 40, -60), TOP, push=0.2), vfx=[smoke(30, dark=0.3, appear=4)])
S("tickle", at(C("It just gets")), "volc", [], vcam((24, 52, -70), TOP, push=0.15, shake=[{"f0": 6, "f1": 30, "ampDeg": [0.15, 0.25], "mode": "random"}]), vfx=[smoke(18, dark=0.25, appear=8, vanish=40)])
S("years", at(M(c := C("For five hundred"), {"type": "pop_soft"})), "plaza", [A("mayor", 0, 0, -10, "angryTalk", clips=[("pointUp", c + 2)])], med(0, 0, side=-3, push=0.22), vfx=[COUNT_SIGN(499)], crowds=[crowd([-14, -18, 14, -6], 30, "water", 0, 0, 2)])
S("sneezeday", at(c := C("We call it")), "street", [A("pip", -2.5, -6, 20, "bigHappy", clips=[("cheerLoop", c)]), A("teacher", 2.5, -7, -20, "laugh")], med(0, -6.5, side=1, dist=13, push=0.22), vfx=[BAKERY_SIGN], crowds=TOWN(3, 0.4))
S("hide", at(M(c := C("The whole town hides"), {"type": "pop_soft_in"})), "kitchT", [A("pip", -6, -4, 20, "happyArcs", faces=[(c + 6, "bigHappy")]), A("achoo", -2, -4, -10, "dotSmile", talk=False)],
  cam([-4, 3.0, -4], [4, 2.6, 7], push=0.2), vfx=[TALL_TABLE(-4, -4), props(dict(shape="box", pos=[-4, 0.3, -2.6], size=[1.2, 0.5, 0.8], color="#e8b83a"))])
S("toast", at(c := C("The baker's bread")), "street", [A("baker", 0, -6, 10, "smug", faces=[(c + 5, "deadpan")], clips=[("presentPlate", -990)])], close(0, -6, push=0.05),
  vfx=[BREAD(0.9, 3.4, -4.6), STEAM((0.9, 3.9, -4.6), 6, 1.2, "#3a3436", 0.5), BAKERY_SIGN], crowds=TOWN(2))
S("cat", at(M(c := C("Mrs. Pell's"), {"type": "pop_b"})), "street", [A("teacher", -1.5, -6, 15, "deadpan", faces=[(c + 5, "blank")], look=[0.02, 0.04], talk=False)], cam([-0.5, 2.4, -6], [2.5, 3.6, 3], push=0.2), vfx=[props(*CAT(0.6, -5.2))], crowds=TOWN(4))
S("hat", at(c := C("And the mayor loses")), "plaza", [A("mayorBare", 0, 0, 0, "worried", faces=[(c + 4, "hollowShock")], clips=[("handUpQuick", c + 4)], look=[0, -0.05])], close(0, 0, push=0.05), crowds=[crowd([-14, -18, 14, -6], 30, "fire", 0, 0, 5)])
S("nexttown", at(M(C("Last year it landed"), {"type": "whoosh_quick"})), "river", [A("strong", 3, -8, -20, "blank", look=[-0.03, 0.04])], cam([1.5, 2.0, -8], [5, 3.2, 1], push=0.2),
  vfx=[props(*HAT(1.2, 0.08, -7, 0))], crowds=[crowd([-6, -60, 14, -16], 26, "water", 0, 0, 6, walk=0.5, walkDir=0, bothWays=True)], dress=False, sound="whoosh")
S("onerule", at(c := C("And there's only")), "plaza", [A("mayor", 0, 0, 0, "angryFrown", faces=[(c + 2, "angryTalk")], clips=[("handUpQuick", c + 2)])], med(0, 0, side=-3, push=0.22), vfx=[RULE_SIGN], crowds=[crowd([-14, -18, 14, -6], 30, "fire", 0, 0, 5)])
S("never", at(c := C("Never be outside")), "plaza", [A("mayor", 0, 0, 0, "angryTalk", clips=[("pointUp", c + 1)])], close(0, 0, push=0.05, shake=IMPACT(4)), sound="hit")

# ================================================================ B. the weird part
S("weird", at(M(c := C("But here's the weird"), {"type": "whoosh_short"})), "street", [A("nana", 0, -6, 10, "smug", clips=[("shrugOut", c + 2)])], med(0, -6, side=-3, whip=-9, push=0.22), crowds=TOWN(5))
S("quiet", at(C("After every sneeze")), "volc", [], vcam((6, 10, 20), push=0.2), vfx=[smoke(50, TOP[1] + 60, 0.35)], crowds=FRONT(6, "calm"))
S("finished", at(C("Not finished")), "street", [A("teacher", -2, -8, 0, "blank", look=[0, -0.05]), A("baker", 3, -9, 0, "blank", look=[0, -0.05])], cam([1, 4.6, -9], [3, 3.2, 5.5], push=0.12), crowds=TOWN(4, mood="stunned", walk=0))
S("waiting", at(C("Waiting quiet")), "volc", [], vcam((14, 70, -90), TOP, push=0.22, shake=[{"f0": 0, "f1": 25, "ampDeg": [0.25, 0.35], "mode": "random"}]))
S("listening", at(C("Like it's listening")), "plaza", [A("nana", 0, 0, 10, "worried", look=[0, -0.05])], close(0, 0, push=0.05))

# ================================================================ C. the narrator
S("me", at(M(c := C("And me"), {"type": "whoosh_quick"})), "street", [A("achoo", 0, -6, 10, "neutralTalk", faces=[(c + 3, "deadpan")])], med(0, -6, whip=9, push=0.22), crowds=TOWN(7))
S("dust", at(c := C("Dust, cats")), "street", [A("achoo", 0, -6, 10, "disgust", faces=[(c + 2, "worried")])], close(0, -6, push=0.05), vfx=[DUST((0.6, 4.4, -4.8))], crowds=TOWN(7))
S("socks", at(c := C("even socks")), "street", [A("achoo", 0, -6, 10, "worried", faces=[(c + 1, "disgust")])], cam([0, 1.8, -6], [1.4, 2.4, 1.0], push=0.2),
  vfx=[props(dict(shape="box", pos=[0.9, 0.25, -4.6], size=[1.2, 0.35, 0.5], color="#f2f0ea", rotY=30), dict(shape="box", pos=[1.3, 0.25, -4.2], size=[0.5, 0.35, 0.5], color="#d84a3a", rotY=30))], crowds=TOWN(7))
S("loud", at(M(c := C("I sneeze so loud"), {"type": "pop_b"})), "street", [A("achoo", 0, -6, 10, "nervous", faces=[(c + 1, "scream")], clips=[("armsUp", c + 1)])], med(0, -6, push=0.3, shake=IMPACT(fr(c + 1) - fr(c))), vfx=[SNEEZE((0, 4.4, -4.6))], crowds=TOWN(7, mood="panic"), sound="hit")
S("pigeons", at(C("the pigeons leave")), "street", [], cam([-14, 17, -30], [3, 3, -10], push=0.25, shake=RUMBLE(0, 30)), vfx=[STEAM((-14, 17, -30), 8, 2, "#8a8890", 0.5)], crowds=TOWN(8, mood="stunned"))
S("callme", at(M(c := C("So the kids call"), {"type": "pop_c"})), "plaza", [A("pip", -3, -1, 25, "laugh", clips=[("pointUp", c + 1)]), A("achoo", 3, -1, -25, "deadpan", talk=False)], med(0, -1, side=0.5, dist=13, push=0.22), crowds=KIDS(9))
S("hey", at(c := C("Hey Achoo")), "plaza", [A("pip", 0, 0, 10, "laugh", faces=[(c + 3, "smug")], clips=[("handUpQuick", c + 2)])], close(0, 0, push=0.05, whip=8), sound="whoosh")
S("nana", at(C("Nana is the only")), "kitchen", [A("nana", -5, -4, 60, "dotSmile")], cam([-5, 4.6, -4], [6, 4.6, 5], push=0.22))
S("everytime", at(c := C("Every time I sneeze")), "kitchen", [A("nana", -6.5, -4, 80, "dotSmile"), A("achoo", -1, -3.5, -40, "worried", faces=[(c + 3, "scream")], talk=False)], cam([-3.8, 4.4, -4], [8, 4.8, 6], push=0.2), vfx=[SNEEZE((-1.6, 4.4, -2.6))])
S("bless", at(M(c := C("Bless you It's"), {"type": "bell_pop"})), "kitchen", [A("nana", -5, -4, 60, "dotSmile", clips=[("pointUp", c)])], cam([-5, 4.7, -4], [1.6, 4.8, 1.6], push=0.05))
S("kindest", at(c := C("It's the kindest")), "kitchen", [A("nana", -5, -4, 60, "neutralTalk", faces=[(c + 4, "eyesClosedTalk"), (c + 6, "dotSmile")])], cam([-5, 4.6, -4], [4, 4.6, 3.5], push=0.22))
S("mountain", at(C("Even to a mountain")), "kitchen", [A("nana", -6.5, -4, 80, "smug"), A("achoo", -1, -3.5, -40, "blank", talk=False)], cam([-3.8, 4.4, -4], [8, 4.8, 6], push=0.2))
# the clue: Nana opens the curtains when a sneeze is stuck (it pays off at the turn)
S("curtains", at(M(c := C("And when my sneeze"), {"type": "whoosh_air"})), "kitchen", [A("achoo", -11, -5.5, -70, "nervous", faces=[(c + 7, "scream")], look=[-0.05, 0], talk=False), A("nana", -12.6, -9, -40, "dotSmile", clips=[("reachForward", c + 6)])],
  cam([-11.5, 4.6, -6], [-3, 4.8, -2], push=0.15), vfx=[props(dict(shape="box", pos=[-14.8, 7, -5.5], size=[0.1, 5, 4.4], color="#fff4c8", glow=0.45))], lookOverrides={"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.4}, "key": {"color": "#fff0c8", "intensity": 2.2, "from": [-0.8, 0.5, 0.3], "shadow": True}}})
S("whynot", at(C("I never asked")), "kitchen", [A("achoo", -1, -3.5, 50, "deadpan", look=[-0.04, 0])], cam([-1, 4.7, -3.5], [5.2, 4.8, 2.2], push=0.05))

# ================================================================ D. the turn
S("didnt", at(M(C("Then came the spring"), {"type": "transition"})), "volc", [A("achoo", 0, 0, 180, "worried", talk=False)], vcam((3, 5.5, 15), (0, 40, -240), push=0.25), crowds=FRONT(10, "worried"), sound="whoosh")
S("noon", at(C("Noon came")), "kitchT", [A("nana", -6, -4, 20, "worried"), A("achoo", -2, -4, -10, "nervous", talk=False)], cam([-4, 3.0, -4], [4, 2.6, 7], push=0.2), vfx=[TALL_TABLE(-4, -4)])
S("nothing", at(C("Nothing One")), "volc", [], vcam((12, 60, -80), TOP, push=0.05))
S("oclock", at(M(C("One o'clock"), {"type": "clock_tick", "dur": "shot"})), "plaza", [A("achoo", 0, 0, 10, "nervous", look=[0, -0.05])], close(0, 0, push=0.05), vfx=[COUNT_SIGN(500)])
S("louder", at(C("The rumbling got")), "volcD", [], vcam((8, 8, 16), push=0.25, shake=RUMBLE(0, 40)), crowds=FRONT(11, "worried"), sound="hit")
S("cracks", at(C("The cracks started")), "volcD", [], vcam((30, 40, -60), (0, 90, -230), push=0.22, shake=[{"f0": 0, "f1": 40, "ampDeg": [0.2, 0.3], "mode": "random"}]))
S("cups", at(c := C("By three")), "kitchen", [A("nana", -5, -4, 60, "scream", clips=[("armsUp", c + 5)])], cam([-7, 4.4, -6], [4, 4.6, 4], push=0.2, shake=RUMBLE(0, 50)), vfx=[CUPS])
S("barrel", at(M(c := C("The mayor climbed"), {"type": "riser_fear", "lead": 7.15})), "plazaD", [A("mayorBare", 0, -1, 0, "scream", clips=[("armsUp", c + 3)])], med(0, -1, push=0.25, whip=-9, ty=5.0, h=5.4),
  vfx=[props(dict(shape="cyl", pos=[0, 0.9, -1], size=[1.1, 1.8], color="#6a4a30"))], crowds=[crowd([-14, -18, 14, -6], 40, "water", 0, 0, 12, mood="panic", walk=0.6, run=True)], sound="whoosh")
S("sunset", at(C("It has to sneeze")), "plazaD", [A("mayorBare", 0, 0, 0, "angryTalk", clips=[("pointUp", -990)])], close(0, 0, push=0.05))
S("cart", at(C("The strongest men")), "volcD", [A("strong", -2, 2, None, "grittedAngry", clips=[("reachForward", -1000)], to=[-2, -4], talk=False), A("strong", 2.5, 2, None, "grittedAngry", clips=[("reachForward", -1000)], to=[2.5, -4], talk=False)],
  track([0, 4, -6], [6, 5, 12], [0, 0, -6]), vfx=[props(*WAGON(0, -1.5)), props(*[dict(shape="box", pos=[x, 4.6, -1.5], size=[1.2, 1.2, 1.2], color="#7a3a22", rotY=20) for x in (-2, 0, 2)])])
S("wind", at(c := C("The wind blew")), "volcD", [A("strong", 0, 0, 0, "disgust", faces=[(c + 6, "scream")])], close(0, 0, push=0.05), vfx=[PEPPER((0, 4.8, 1.4))], sound="whoosh")
S("hose", at(c := C("The firemen sprayed")), "volcD", [A("fireman", -3, 0, 200, "angryTalk", clips=[("castForward", c + 1)])], vcam((4, 5, 14), (0, 70, -240), push=0.2),
  vfx=[props(dict(shape="cyl", pos=[-3, 30, -40], size=[0.35, 90], color="#8fc8ff", rotX=-62, glow=0.6))], crowds=FRONT(13, "worried"))
S("hissed", at(C("It hissed")), "volcR", [], vcam((20, 60, -80), TOP, push=0.2, shake=IMPACT(0)), vfx=[smoke(40, dark=0.1, appear=4)], sound="hit")
S("school", at(c := C("The teacher made")), "plazaD", [A("teacher", 0, 0, 0, "angryTalk", clips=[("handUpQuick", c + 2)])], med(0, 0, push=0.22), crowds=KIDS(14, 0.8, "panic"))
S("threehundred", at(C("Three hundred kids")), "plazaD", [], wide(0, -10, side=6, dist=26, h=9, push=0.25), crowds=[crowd([-16, -24, 16, -2], 70, "water", 0, 1.0, 15, mood="cheer"), crowd([-16, -24, 16, -2], 50, "fire", 0, 1.0, 16, mood="cheer")])
S("nothing2", at(C("Nothing And the sun")), "volcR", [], vcam((14, 60, -80), TOP, push=0.05))
S("sundown", at(C("And the sun was")), "volcR", [A("achoo", 0, 0, 180, "worried", talk=False)], vcam((3, 5.5, 15), (0, 40, -240), push=0.25), crowds=FRONT(15, "panic"))

# ================================================================ E. the idea: the curtains clue pays off
S("lookedat", at(M(C("That's when I looked"), {"type": "pop_soft_in"})), "kitchen", [A("nana", -12.6, -9, -40, "dotSmile", clips=[("reachForward", -990)], talk=False)], cam([-11.5, 4.6, -6], [-3, 4.8, -2], push=0.15),
  vfx=[props(dict(shape="box", pos=[-14.8, 7, -5.5], size=[0.1, 5, 4.4], color="#fff4c8", glow=0.6))], lookOverrides={"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.4}, "key": {"color": "#fff0c8", "intensity": 2.2, "from": [-0.8, 0.5, 0.3], "shadow": True}}}, sound="whoosh")
S("understood", at(c := C("And I understood")), "dusk", [A("achoo", 0, -6, 10, "blank", faces=[(c + 2, "bigHappy")])], close(0, -6, push=0.05, whip=8), crowds=TOWN(16, mood="worried"), sound="hit")
S("stuck", at(c := C("A stuck sneeze")), "dusk", [A("achoo", 0, -6, 10, "smug", clips=[("shrugOut", c + 1)])], med(0, -6, side=-3, push=0.22), crowds=TOWN(16, mood="worried"))
S("sun", at(C("You look at the sun")), "dusk", [A("achoo", 0, -6, 10, "bigHappy", look=[0, -0.05])], cam([0, 9, -12], [1.5, 2.2, 2], push=0.15))
S("cant", at(C("But a volcano")), "volcR", [], vcam((14, 70, -90), TOP, push=0.15))
S("brought", at(c := C("So I brought")), "dusk", [A("achoo", 0, -6, 10, "smug", faces=[(c + 3, "bigHappy")], clips=[("pointUp", c + 2)])], close(0, -6, push=0.05))

# ================================================================ F. the mirrors
S("ran", at(M(C("I ran through"), {"type": "whoosh_air"})), "dusk", [A("achoo", 2, -40, None, "bigHappy", clips=[("runLeaning", -1000)], to=[2, -22])], track([2, 4.4, -40], [5.2, 4.4, -27], [0, 0, 18]), crowds=SIDES(17, "worried"))
S("mirrors", at(c := C("Hand mirrors")), "dusk", [A("baker", -4, -6, 20, "bigHappy", clips=[("castUpBoth", c + 1)]), A("teacher", 0, -7, 0, "bigHappy", clips=[("presentPlate", c + 2)]), A("pip", 4, -6, -20, "laugh", clips=[("handUpQuick", c + 4)])],
  med(0, -6.5, side=0.5, dist=13, push=0.22), vfx=[props(MIRROR(-4, 7.4, -6), MIRROR(1.6, 3.3, -6.4, 0.7), MIRROR(4.9, 6.6, -5.6))], crowds=TOWN(18))
S("pointed", at(C("Everybody caught")), "volcD", [A("achoo", 0, 4, 180, "bigHappy", clips=[("castUpBoth", -990)], talk=False)], vcam((4, 6, 18), (0, 40, -240), push=0.25),
  vfx=[props(*[MIRROR(x, 6.6, z, 0.8) for x, z in ((-8, -16), (-3, -20), (4, -18), (9, -24), (-12, -28), (13, -14))])], crowds=FRONT(19, "calm", 0.6))
S("spot", at(M(C("A little spot"), {"type": "pop_soft"})), "volcD", [], vcam((10, 60, -70), TOP, push=0.15), vfx=[glow(2.5)])
S("notenough", at(C("Not enough")), "dusk", [A("achoo", 0, -6, 10, "worried")], close(0, -6, push=0.05))
S("higher", at(C("Higher")), "dusk", [A("achoo", 0, -6, 10, "scream", clips=[("armsUp", -990)])], close(0, -6, push=0.05, shake=IMPACT(2)), sound="hit")
S("roofs", at(C("Kids climbed onto")), "dusk", [], cam([-14, 16, -30], [3, 2.5, -8], push=0.2), vfx=[props(*[MIRROR(-13 - (k % 2), 16.5, -24 - k * 9, 1.0) for k in range(6)])], crowds=TOWN(20, 0.5))
S("tray", at(c := C("The baker held")), "dusk", [A("baker", 0, -6, 10, "bigHappy", clips=[("castUpBoth", c + 2)])], med(0, -6, push=0.22), vfx=[props(dict(shape="cyl", pos=[0, 7.4, -6.3], size=[1.5, 0.2], color="#c8d0dc", rotX=70))], crowds=TOWN(20, 0.5))
S("circle", at(M(C("All the spots"), {"type": "riser_burst", "lead": 2.31})), "volcR", [], vcam((8, 50, -60), TOP, push=0.2), vfx=[glow(14, 152, -232), glow(6, 150, -230)])
S("still", at(C("The volcano went still")), "volcR", [], vcam((6, 10, 18), push=0.08), vfx=[glow(14, 152, -232)], crowds=FRONT(21, "stunned"))
S("breathe", at(C("It breathed in")), "volcR", [], vcam((14, 70, -90), TOP, push=0.3), vfx=[glow(14, 152, -232)])
S("in1", at(c := C("In, in, in")), "dusk", [A("achoo", 0, -6, 10, "nervous", talk=False)], close(0, -6, push=0.05))
S("in2", at(c + 1), "dusk", [A("nana", 0, -6, 10, "hollowShock", talk=False)], close(0, -6, side=-1.6, push=0.05))
S("in3", at(c + 2), "plazaD", [A("mayorBare", 0, 0, 0, "hollowShock", talk=False)], close(0, 0, push=0.05))
S("achoo", at(M(C("Achoo A giant"), {"type": "whoosh_quick"})), "volcR", [], vcam((4, 8, 14), (0, 90, -250), push=0.05, shake=IMPACT(0) + RUMBLE(4, 40)), vfx=[smoke(110, y=TOP[1] + 5, dark=0.7, appear=2)], crowds=FRONT(22, "panic"), sound="hit")

# ================================================================ G. bless you
S("ring", at(C("A giant ring")), "volcD", [], vcam((0, 5, 8), (0, 70, -240), to=[0, 12, 36]), vfx=[smoke(140, 105, 0.55)], crowds=FRONT(23, "stunned"))
S("smoke", at(c := C("No fire")), "dusk", [A("teacher", -2.5, -8, 0, "blank", faces=[(c + 4, "laugh")], look=[0, -0.05]), A("baker", 2.5, -8, 0, "blank", faces=[(c + 5, "bigHappy")], look=[0, -0.05])],
  med(0, -8, side=1, dist=13, push=0.22), vfx=[{"type": "cloud", "pos": [0, 26, -30], "size": 30, "dark": 0.5, "rain": 0}], crowds=TOWN(24, mood="stunned", walk=0))
S("hatflies", at(M(C("And somewhere inside"), {"type": "whoosh_short"})), "volcD", [], vcam((0, 6, 10), (0, 40, -120), step=3), vfx=[props(*HAT(1.5, 14, -12, 25)), smoke(60, 60, 0.5)])
S("hatmayor", at(c := C("the mayor's hat")), "plazaD", [A("mayorBare", 0, 0, 0, "hollowShock", faces=[(c + 2, "deadpan")], look=[0, -0.05])], close(0, 0, push=0.05), sound="whoosh")
S("again", at(C("Then it went quiet")), "volcD", [], vcam((6, 10, 18), push=0.12), crowds=FRONT(25, "stunned"))
S("waitq", at(C("Waiting quiet And")), "dusk", [A("achoo", 0, -6, 10, "worried", look=[0, -0.05])], close(0, -6, push=0.05))
S("knew", at(c := C("And this time")), "dusk", [A("achoo", 0, -6, 10, "smug", faces=[(c + 4, "bigHappy")])], med(0, -6, side=-3, push=0.22), crowds=TOWN(26, mood="stunned", walk=0))
S("cupped", at(c := C("I cupped")), "volcD", [A("achoo", 0, 2, 180, "bigHappy", clips=[("castUpBoth", c + 3)], talk=False)], vcam((5, 4.5, 14), (0, 40, -240), push=0.2), crowds=FRONT(27, "stunned"))
S("blessyou", at(M(C("Bless you The mountain"), {"type": "bell_pop"})), "dusk", [A("achoo", 0, -6, 10, "bigHappy", clips=[("armsUp", -990)])], close(0, -6, push=0.05, shake=IMPACT(1)), sound="whoosh")
S("rumble", at(C("The mountain gave")), "volcD", [], vcam((6, 8, 20), push=0.2, shake=[{"f0": 6, "f1": 40, "ampDeg": [0.1, 0.25], "mode": "alt", "bursts": 2}]), crowds=FRONT(28, "cheer", 0.8))

# ================================================================ H. coda
S("now", at(M(c := C("Now, every Sneeze"), {"type": "transition"})), "plaza", [A("nana", -3, -1, 25, "bigHappy", clips=[HELD("cheerLoop")]), A("achoo", 0, 0, 0, "laugh", clips=[("armsUp", c + 2)]), A("pip", 3, -1, -25, "bigHappy", clips=[HELD("cheerLoop")])],
  med(0, -0.5, side=1, dist=14, push=0.22), vfx=[COUNT_SIGN(501)], crowds=KIDS(29, 0.8), lookOverrides=LATE)
S("noonbless", at(C("says bless you at noon")), "plaza", [A("mayor", 0, 0, 0, "bigHappy", clips=[("wave", -990)])], med(0, 0, push=0.22, whip=8), crowds=KIDS(30, 0.6), lookOverrides=LATE)
S("table", at(C("Nobody hides")), "kitchT", [A("nana", -6, -3, 40, "happyArcs"), A("achoo", -1.5, -3, -30, "laugh", talk=False)], cam([-4, 4.2, -4], [5, 4.4, 7], push=0.2), vfx=[TALL_TABLE(-4, -8)], lookOverrides=LATE_IN)
S("still2", at(M(c := C("And the baker's bread is"), {"type": "pop_b"})), "street", [A("baker", 0, -6, 10, "deadpan", faces=[(c + 4, "smug")], clips=[("presentPlate", -990)])], close(0, -6, push=0.05),
  vfx=[BREAD(0.9, 3.4, -4.6), STEAM((0.9, 3.9, -4.6), 6, 1.2, "#3a3436", 0.5), BAKERY_SIGN], crowds=TOWN(31), lookOverrides=LATE)


for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})

story = {"audio": "audio/volcano-sneeze.wav", "names": ["Nana", "Achoo", "Sneeze", "Day", "Grandpa's", "Nana's", "Pell's", "Mrs"], "sfx": [], "endHoldFrames": 32, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
