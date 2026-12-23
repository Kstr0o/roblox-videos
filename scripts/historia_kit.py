"""Shared helpers for the make_story.py of the academy-style stories (15/12), taken from projects/bell-zero/make_story.py.
Cues are found by phrase in script.txt, so the script can be re-voiced without counting words.
Use: from historia_kit import *; init(__file__) ... S(...) ... finish("name", names=[...], keys=[...])"""
import json, math, os, re

norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
HERE, TOK, WORDS, shots, huds = None, [], None, [], []


def init(make_story_file):
    global HERE, TOK, WORDS
    HERE = os.path.dirname(os.path.abspath(make_story_file))
    TOK = [norm(w) for w in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().split() if norm(w)]
    wp = os.path.join(HERE, "words.json")
    WORDS = json.load(open(wp, encoding="utf-8"))["words"] if os.path.exists(wp) else None
    shots.clear()
    huds.clear()


def W(phrase, nth=0, after=0):
    """index of the first word of `phrase` (its nth occurrence at or after word `after`)"""
    q = [norm(w) for w in phrase.split() if norm(w)]
    hits = [i for i in range(after, len(TOK) - len(q) + 1) if TOK[i:i + len(q)] == q]
    if len(hits) <= nth:
        raise SystemExit(f"phrase not found: {phrase!r} (nth={nth})")
    return hits[nth]


def fr(word, cue):
    """local frame of a word inside the shot that starts on word `cue`"""
    if not WORDS:
        return (word - cue) * 9
    return round(WORDS[word]["t"] * 30) - round(WORDS[cue]["t"] * 30)


def look(key=(0.35, 0.7, 0.8), sky=("#0b0a1e", "#3a2a5e"), hemi=1.5, keyI=2.2, bloom=0.45, tint=(1, 0.98, 1.05), fog="#2a2244", hemiSky="#b8b0e0",
         keyColor="#fff0dc", density=0.0035, haze="#5a3a7a", ground="#4a4058"):
    return {"sky": {"top": sky[0], "horizon": sky[1], "gradientHeight": 0.5, "haze": haze, "hazeHeight": 0.04, "cloudLight": "#4a3a6e", "cloudDark": "#15102a", "cloudCover": 0.1, "cloudScale": 1, "cloudSeed": 4},
            "fog": {"color": fog, "density": density},
            "lights": {"hemi": {"sky": hemiSky, "ground": ground, "intensity": hemi}, "key": {"color": keyColor, "intensity": keyI, "from": list(key), "shadow": True}},
            "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": bloom, "radius": 0.7, "threshold": 0.95}, "ao": {"radius": 1.5, "intensity": 1},
                     "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0, 0, 0], "gain": list(tint), "gamma": 1, "vignette": 0}}}


def at_frame(n):
    """frame n of the shot, for clips: a bare number >= 0 there is a WORD of the script"""
    return {"at": n}


def A(ch, x, z, yaw=0, face="neutralTalk", faces=None, clips=None, **kw):
    """faces: [(word, expression)], clips: [(name, word, negative frame or at_frame(n))]"""
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}]}
    for w, v in faces or []:
        a["faces"].append({"word": w, "v": v})
    if clips:
        a["clips"] = [{"clip": c, **(w if isinstance(w, dict) else {"at": w} if w < 0 else {"word": w})} for c, w in clips]
    if yaw is None:
        a.pop("yaw")
    a.update(kw)
    return a


def cam(p0, t0, p1=None, t1=None, fov=47, shake=None, ease="linear"):
    keys = [{"u": 0, "pos": list(p0), "target": list(t0)}, {"u": 1, "pos": list(p1 or p0), "target": list(t1 or t0), "ease": ease}]
    c = {"fov": fov, "keys": keys}
    if shake:
        c["shake"] = shake
    return c


# (23/12) how close() and med() film: degrees round the subject at the start and at the end (towards the hand of `side`),
# how much the camera drops (-) or rises (+), and how near it is. Each shot takes the next one, so two close-ups in a row
# never look the same. `plano=` picks one; "front" is the flat frontal framing used until 22/12.
PLANOS = {"front": (0, 0, 0, 1), "tres_cuartos": (24, 18, 0, 0.97), "contrapicado": (13, 17, -1.7, 0.96), "arco": (32, 15, 0.3, 1),
          "detalle": (12, 9, 0.1, 0.8), "picado": (17, 21, 1.5, 1)}
CICLO_CERCA = ("tres_cuartos", "contrapicado", "detalle", "arco", "tres_cuartos", "picado")
CICLO_MEDIO = ("contrapicado", "arco", "tres_cuartos", "picado")


def sujeto(x, z, side, push, y, up, dist, fov, shake, face, plano, drift):
    a0, a1, rise, near = PLANOS[plano]
    sign, d0 = (-1 if side < 0 else 1), dist * near
    def pos(turn, d, sd):
        r = math.radians(face + sign * turn)
        return (x + math.sin(r) * d + math.cos(r) * sd, y + up + rise * dist / 8.6, z + math.cos(r) * d - math.sin(r) * sd)
    return cam(pos(a0, d0, side), (x, y, z), pos(a1, d0 * (1 - push), side * drift), (x, y, z), fov, shake)


def close(x, z, side=1.0, push=0.06, y=4.0, dist=8.6, fov=38, shake=None, face=0, plano=None):
    """close-up of someone at (x, z); `face` = the way the camera looks from (degrees, 0 = from +Z)"""
    return sujeto(x, z, side, push, y, 0.25, dist, fov, shake, face, plano or CICLO_CERCA[len(shots) % len(CICLO_CERCA)], 0.8)


def med(x, z, side=0.0, push=0.15, y=3.9, dist=13.5, fov=44, shake=None, face=0, plano=None):
    return sujeto(x, z, side, push, y, 0.8, dist, fov, shake, face, plano or CICLO_MEDIO[len(shots) % len(CICLO_MEDIO)], 0.7)


def hombro(a, b, side=1.0, push=0.08, y=4.2, fov=36):
    """over the shoulder of the one at `a` (x, z), looking at the one at `b`: for two people talking (they should be 5 or more
    apart and `a` should have its back to the camera). `side` = which shoulder"""
    dx, dz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dz)
    dx, dz = dx / n, dz / n
    p = lambda k: (a[0] - dx * 5.6 * k - dz * 2.6 * side, y + 1.1, a[1] - dz * 5.6 * k + dx * 2.6 * side)
    return cam(p(1), (b[0], y, b[1]), p(1 - push), (b[0], y, b[1]), fov)


def grua(x, z, face=0, low=1.6, high=11, dist=15, y=3.9, fov=48):
    """crane: starts at ankle height in front of the subject and rises over it, so the place behind is revealed"""
    r = math.radians(face + 14)
    p = lambda d, h: (x + math.sin(r) * d, h, z + math.cos(r) * d)
    return cam(p(dist * 0.72, low), (x, y, z), p(dist, high), (x, y * 0.8, z), fov, ease="easeInOutSine")


def drone(x, z, face=0, high=38, back=50, land=42, dist=13.5, y=3.9, fov=50, ahead=25):
    """plano 0 aereo (21/12): starts high over the whole set looking at the world beyond the hero, and dives onto a
    medium shot of the hero at (x, z) by frame `land` (42 = 1.4 s, so the hero is big and clear before 1.5 s)"""
    r = math.radians(face)
    dx, dz = math.sin(r), math.cos(r)
    keys = [{"f": 0, "pos": [x + dx * back, high, z + dz * back], "target": [x - dx * ahead, 0, z - dz * ahead]},
            {"f": land, "pos": [x + dx * dist, y + 0.8, z + dz * dist], "target": [x, y, z], "ease": "easeInOutSine"},
            {"u": 1, "pos": [x + dx * dist * 0.88, y + 0.8, z + dz * dist * 0.88], "target": [x, y, z]}]
    return {"fov": fov, "keys": keys}


HUD_OK, HUD_DANGER, HUD_MAGIC, HUD_INFO = "#5CFF8A", "#FF4A3A", "#C07AFF", "#FFD83B"


def hud(phrase, title, value, color=None, seconds=1.6, nth=0, value2=None, color2=None, valueColor=None):
    """game-style card over the picture (21/12) from the first word of `phrase`: small title, big value, optional second
    line. The colour says what is happening: HUD_OK good, HUD_DANGER danger, HUD_MAGIC magic, HUD_INFO (default) info"""
    h = {"word": W(phrase, nth), "title": title, "value": value, "seconds": seconds}
    for k, v in (("color", color), ("value2", value2), ("color2", color2), ("valueColor", valueColor)):
        if v:
            h[k] = v
    huds.append(h)


SHAKE_HIT = lambda f: [{"f0": f, "f1": f + 14, "ampDeg": [0.5, 0.9], "mode": "alt", "decay": 0.74}]
RUMBLE = lambda f, n=50: [{"f0": f, "f1": f + n, "ampDeg": [0.3, 0.6], "mode": "alt", "bursts": 3}]


def S(id, phrase, actors, camera, set, look_=None, lookName="NIGHT_BLUE", vfx=None, crowds=None, sound=None, sfx=None, punch=None, nth=0,
      setParams=None, shadow=None, blur=None):
    """one shot; `look_` (a look() dict) replaces the named look's groups"""
    cue = phrase if isinstance(phrase, int) else W(phrase, nth)
    s = {"id": id, "cue": cue, "set": set, "look": lookName, "actors": actors, "camera": camera,
         "shadow": shadow or {"focus": [0, 0, -4], "extent": 40}}
    if look_:
        s["lookOverrides"] = look_
    for k, v in (("setParams", setParams), ("vfx", vfx), ("crowds", crowds), ("sound", sound), ("sfx", sfx), ("punch", punch)):
        if v:
            s[k] = v
    if blur is None and camera.get("shake"):
        # a shake blurs every frame it covers (8 renders per frame): keep the smear to the first frames of each hit
        blur = [[max(0, q["f0"]), max(0, q["f0"]) + 5] for q in camera["shake"]]
    if blur:
        s["motionBlur"] = blur
    shots.append(s)
    return cue


circle = lambda x, z, color, r=3.6, **kw: {"type": "magicCircle", "pos": [x, 0.12, z], "radius": r, "color": color, **kw}
aura = lambda x, z, color, **kw: {"type": "aura", "pos": [x, z], "color": color, **kw}
runes = lambda x, y, z, color, **kw: {"type": "runes", "pos": [x, y, z], "color": color, **kw}   # upright row; tilt=0 for the floor
obelisk = lambda x, z, color, **kw: {"type": "obelisk", "pos": [x, z], "color": color, **kw}
portal = lambda x, y, z, color, r=3, **kw: {"type": "portal", "pos": [x, y, z], "radius": r, "color": color, **kw}
box = lambda pos, size, color, **kw: {"shape": "box", "pos": list(pos), "size": list(size), "color": color, **kw}
cyl = lambda pos, size, color, **kw: {"shape": "cyl", "pos": list(pos), "size": list(size), "color": color, **kw}
# (23/12) layered energy: options above each effect in src/engine/vfx/energy.ts, how to use them in the catalogue, section 10
def poder(x, z, color, niveles=((0, 1),), **kw):
    """aura that grows: niveles = [(local frame, strength 1 to 3)]; every rise throws a burst"""
    return {"type": "power", "pos": [x, z], "color": color, "levels": [{"f": f, "v": v} for f, v in niveles], **kw}


estela = lambda puntos, color, start=0, dur=26, **kw: {"type": "stream", "points": [list(p) for p in puntos], "color": color, "start": start, "dur": dur, **kw}
onda = lambda x, z, color, at=0, size=1, **kw: {"type": "shockwave", "pos": [x, z], "color": color, "at": at, "size": size, **kw}
haz = lambda x, z, color, start=0, **kw: {"type": "beam", "pos": [x, z], "color": color, "start": start, **kw}
contraluz = lambda color, intensity=2.2, **kw: {"type": "backlight", "color": color, "intensity": intensity, **kw}
chispas = lambda color="#ff9a5a", centre=(0, 6, 2), box_=(22, 14, 18), count=80, **kw: {"type": "motes", "color": color, "centre": list(centre), "box": list(box_), "count": count, **kw}
polvo = lambda color="#fff0d0", **kw: chispas(color, kind="dust", **kw)
espiritu = lambda of, x, z, color, appear=0, **kw: {"type": "spirit", "of": of, "pos": [x, 0, z], "color": color, "appear": appear, **kw}


def noche_de_poder(color="#2f8dff"):
    """look_ for the power scenes: dark, everything tinted with the colour of whoever holds the power"""
    c = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    t = lambda k, base=0: "#%02x%02x%02x" % tuple(min(255, round(base + v * k)) for v in c)
    d = look(key=(0.4, 0.8, 0.7), sky=(t(0.12), t(0.42)), hemi=1.25, keyI=1.7, bloom=0.55, fog=t(0.26), hemiSky=t(0.45, 100), keyColor=t(0.25, 190),
             density=0.012, haze=t(0.5), ground=t(0.15, 14))
    d["post"]["grade"].update(vignette=0.35, contrast=1.08, saturation=1.12)
    return d


props = lambda *items, **kw: {"type": "props", "items": [i for i in items], **kw}
embers = lambda centre, box_, color=("#fff3b4", "#ffd060"), count=200, size=0.18: {"type": "embers", "count": count, "box": list(box_), "centre": list(centre), "size": size, "gain": 1.3, "hot": color[0], "cool": color[1]}


def finish(name, names=(), keys=(), endHold=40):
    """writes story.json: `keys` are phrases whose words show in white (the power, the numbers, the twist)"""
    K = []
    for ph in keys:
        i = W(ph)
        K += list(range(i, i + len(ph.split())))
    story = {"audio": f"audio/{name}.wav", "width": 720, "height": 1280, "captionStyle": "gold", "names": list(names), "sfx": [],
             "keywords": sorted(set(K)), "endHoldFrames": endHold, "shots": shots}
    if huds:
        # 23/12 (giant-rocks: "looks at the sky" was still up over the feet): a card leaves with its shot, 0.9 s at least
        for h in huds:
            nexts = [s["cue"] for s in shots if s["cue"] > h["word"]]
            if nexts:
                h["seconds"] = round(min(h["seconds"], max(0.9, fr(min(nexts), h["word"]) / 30)), 2)
        story["hud"] = huds
    json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
    print(len(shots), "shots,", len(TOK), "words")
