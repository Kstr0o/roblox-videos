"""Voice + music bed + sound effects, mixed to one file that stops dead at the end of speech.

usage: python mix_audio.py <narration.wav> <words.json> <out.wav> [--music music.wav] [--sounds sounds.json] [--bed-db 8] [--sfx-dir sfx]
                            [--meta meta.json] [--duck-db 6]

- words.json comes from align.py (it holds the end of speech); sounds.json comes from build-video.ts.
- Without --music, a plain pad (slow chords of sine partials) is synthesised as a stand-in.
- Sounds are synthesised here: "hit" = a short low thump (the reference has one on about a third of its cuts),
  "whoosh" = a filtered-noise sweep. Any other type is a recording: <sfx dir>/<type>.wav (see sfx_fetch.py).
  A sound with "dur" is a background layer (rain, fire): the file is looped for that long, in step with the
  video's clock so it runs on unbroken across cuts. "gain" is in dB (0 = default level for its kind).
Measured on the reference: bed about 6-8 dB under the voice, no detectable tempo, effectively mono, hard stop.
Music under the voice (15/12, rules of the video-sound skill, MIT, vargHQ): the bed ducks while anyone speaks (fast down,
slow up, gaps under 0.6 s bridged) and mostly in the voice band 300 Hz-4 kHz, so the voice sits at least 10 dB over it
there; the result is measured and printed. From meta.json: "musica" (a file in musica/, the base for the whole story),
"momento" {"musica", "desde", "hasta"} (a mood track that replaces the base from the first words of one sentence to the
end of another, 1 s crossfades) and "silencio" (sentence before which the music drops out, for the punchline)."""
import argparse, json, subprocess, wave
import numpy as np, imageio_ffmpeg

SR = 48000
ap = argparse.ArgumentParser()
ap.add_argument("narration"); ap.add_argument("words"); ap.add_argument("out")
ap.add_argument("--music"); ap.add_argument("--sounds"); ap.add_argument("--bed-db", type=float, default=8.0); ap.add_argument("--sfx-dir", default="sfx")
ap.add_argument("--meta"); ap.add_argument("--duck-db", type=float, default=6.0)
a = ap.parse_args()
import os, re
a.meta = a.meta or os.path.join(os.path.dirname(os.path.abspath(a.words)), "meta.json")   # the story's own, so tests sound like the real thing
meta = json.load(open(a.meta, encoding="utf-8")) if a.meta and os.path.exists(a.meta) else {}
MUS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "musica")
SONGS = os.path.join(os.environ.get("MUSICA_DIR") or "material", "musica")   # 28/12: the owner's songs (m01..m21), in a private repo
def mus(name):
    if os.path.exists(name): return name
    if re.fullmatch(r"m\d\d", name):
        song = os.path.join(SONGS, name + ".opus")
        if os.path.exists(song): return song
        print(f"mix_audio: sin la cancion {name} (falta MUSICA_DIR o el secreto ESTUDIO_TOKEN): uso fondo_pad_oscuro"); name = "fondo_pad_oscuro"
    return os.path.join(MUS, name if "." in name else name + ".mp3")
if meta.get("musica") and not a.music: a.music = mus(meta["musica"])

def load(path):
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

W = json.load(open(a.words, encoding="utf-8")); end = W["speech_end"]
norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
def find(phrase, last=False):
    """time where a sentence of the script starts (or ends, last=True), matched on its first (or last) three words"""
    ws = [norm(w["w"]) for w in W["words"]]; p = [x for x in map(norm, phrase.split()) if x]
    k = p[-3:] if last else p[:3]
    for i in range(len(ws) - len(k) + 1):
        if ws[i:i + len(k)] == k:
            return W["words"][i + len(k) - 1]["end"] if last else W["words"][i]["t"]
    raise SystemExit(f"mix_audio: no encuentro en la voz la frase {phrase!r}")
# the aligner puts the end of the last word a little early: keep 0.5 s more of the voice (inside the silent end hold) so the
# last word is never clipped (Mj, 09/12: "toasted" was cut off), then fade the whole mix out over 0.25 s
n = int((end + 0.5) * SR)
voice = load(a.narration)[:n]; voice = np.pad(voice, (0, n - len(voice)))
if a.music:
    bed = np.resize(load(a.music), n)
else:
    t = np.arange(n) / SR; bed = np.zeros(n, np.float32)
    chords = [(146.83, 220.0, 293.66, 349.23), (130.81, 196.0, 261.63, 329.63), (116.54, 174.61, 233.08, 293.66), (130.81, 196.0, 246.94, 329.63)]
    for ci, ch in enumerate(chords):
        env = np.clip(1 - np.abs(((t / 5.0 - ci + 0.5) % len(chords)) - 0.5), 0, 1) ** 1.5  # slow cross-fades, no beat
        for f in ch:
            bed += env * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t + 0.3) + 0.15 * np.sin(2 * np.pi * 3 * f * t))
    bed *= 1 + 0.05 * np.sin(2 * np.pi * 0.2 * t)
rms = lambda x: float(np.sqrt((x[np.abs(x) > 1e-4] ** 2).mean() + 1e-12))
voice *= 0.25 / rms(voice)                      # voice to about -12 dBFS RMS while speaking
bed *= (0.25 / rms(bed)) * 10 ** (-a.bed_db / 20)
bed[: int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))
def ramp(x, t0, t1, up):                         # 0 -> 1 (or 1 -> 0) between t0 and t1, clamped
    i = np.arange(n) / SR; r = np.clip((i - t0) / max(1e-3, t1 - t0), 0, 1); return r if up else 1 - r
for m in meta.get("momentos") or ([meta["momento"]] if meta.get("momento") else []):   # one turn, or a list of them in order
    t0, t1 = find(m["desde"]), find(m["hasta"], last=True)
    mo = np.resize(load(mus(m["musica"])), n); mo *= (0.25 / rms(mo)) * 10 ** (-a.bed_db / 20)
    mo = np.roll(mo, int(t0 * SR))               # the mood track starts from its own beginning at t0
    w_in = ramp(n, t0 - 1.0, t0, True) * ramp(n, t1, t1 + 1.0, False)
    bed = bed * (1 - w_in) + mo * w_in
if meta.get("silencio"):
    t0 = find(meta["silencio"]); bed *= 1 - ramp(n, t0 - 1.2, t0 - 0.9, True)   # out just before the punchline, stays out
    if meta.get("vuelve"):                       # unless "vuelve" {"desde", "musica"} brings it back later (a big ending after the silent hit)
        m = meta["vuelve"]; t1 = find(m["desde"]); mo = np.resize(load(mus(m["musica"])), n); mo *= (0.25 / rms(mo)) * 10 ** (-a.bed_db / 20)
        bed += np.roll(mo, int(t1 * SR)) * ramp(n, t1, t1 + 0.4, True)
# ducking: speech windows from the word times, gaps under 0.6 s bridged; fast down (0.1 s), slow up (0.5 s)
ctl = np.zeros(int(n / SR * 100) + 1, np.float32)
ws = W["words"]; s0 = ws[0]["t"]; e0 = ws[0]["end"]
for w in ws[1:] + [None]:
    if w is None or w["t"] - e0 > 0.6:
        ctl[int(s0 * 100):int(e0 * 100) + 1] = 1
        if w is not None: s0 = w["t"]
    if w is not None: e0 = w["end"]
g = np.zeros_like(ctl); v = 0.0
for i, c in enumerate(ctl):
    v += (c - v) * (0.2 if c > v else 0.02); g[i] = v
g = np.interp(np.arange(n) / SR * 100, np.arange(len(g)), g)
spec = np.fft.rfft(bed); fr = np.fft.rfftfreq(n, 1 / SR)
bands = [np.fft.irfft(spec * m, n).astype(np.float32) for m in (fr < 300, (fr >= 300) & (fr < 4000), fr >= 4000)]
bed = sum(b * 10 ** (-a.duck_db * k * g / 20) for b, k in zip(bands, (0.35, 1.0, 0.65)))
def band_db(x, sel):
    X = np.fft.rfft(x); y = np.fft.irfft(X * ((fr >= 300) & (fr < 4000)), n)[sel]; return 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9)
sp = np.repeat(ctl > 0, SR // 100)[:n]; sp = np.pad(sp, (0, n - len(sp)))
over_db = band_db(voice, sp) - band_db(bed, sp)
print(f"voz sobre la musica en 300 Hz-4 kHz mientras se habla: {over_db:.1f} dB ({'ok' if over_db >= 10 else 'POCO: subir --bed-db o --duck-db'})")   # no click at the start; the END is a hard stop on purpose

def hit():
    d = int(0.45 * SR); t = np.arange(d) / SR
    f = 46 + 60 * np.exp(-t / 0.05)                                  # pitch drops from about 105 Hz to 46 Hz
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.13)
    click = np.random.default_rng(1).standard_normal(d) * np.exp(-t / 0.006) * 0.25
    click = np.convolve(click, np.ones(24) / 24, mode="same")        # dull the click
    return (body + click) * 0.28

def whoosh():
    d = int(0.8 * SR); t = np.arange(d) / SR
    noise = np.random.default_rng(2).standard_normal(d)
    dark = np.convolve(noise, np.ones(90) / 90, mode="same") * 6; bright = np.convolve(noise, np.ones(10) / 10, mode="same") * 2
    sweep = np.sin(np.pi * t / 0.8) ** 2                             # opens up, then closes
    return (dark * (1 - sweep) + bright * sweep) * np.sin(np.pi * t / 0.8) ** 1.5 * 0.30

fx = np.zeros(n, np.float32); count = 0
if a.sounds:
    import os
    make = {"hit": hit, "whoosh": whoosh}; files = {}
    def clip(kind):
        if kind not in files:
            path = os.path.join(a.sfx_dir, kind + ".wav")
            if not os.path.exists(path): raise SystemExit(f"sound '{kind}': no such built-in sound and no file {path}")
            files[kind] = load(path)
        return files[kind]
    ONE_SHOT_PEAK, LAYER_RMS = 0.30, 0.25 * 10 ** (-16 / 20)        # one-shots peak a little under the voice; layers sit 16 dB under it
    for s in json.load(open(a.sounds, encoding="utf-8")):
        i0 = int(s["t"] * SR); g = 10 ** (s.get("gain", 0) / 20)
        if i0 >= n: continue                                         # nothing sounds after the dead stop
        if s["type"] in make: w = make[s["type"]]() * g
        elif s.get("dur"):                                           # background layer, looped in step with the clock
            c = clip(s["type"]); d = int(s["dur"] * SR); idx = (i0 + np.arange(d)) % len(c)
            w = c[idx] * (LAYER_RMS / rms(c)) * g
            f = min(d // 2, int(0.04 * SR)); w[:f] *= np.linspace(0, 1, f); w[-f:] *= np.linspace(1, 0, f)
        else:
            c = clip(s["type"]); w = c * (ONE_SHOT_PEAK / max(1e-6, np.abs(c).max())) * g
        w = w[: n - i0]; fx[i0:i0 + len(w)] += w; count += 1
fx = np.tanh(fx / 0.45) * 0.45                       # loud effects are squashed instead of pulling the whole mix down
mix = voice + bed + fx
f = int(0.25 * SR); mix[-f:] *= np.linspace(1, 0, f) ** 2
over = np.abs(mix) > 0.7                              # untouched below 0.7; only the rare peaks above it are rounded off, so the voice keeps its level
mix[over] = np.sign(mix[over]) * (0.7 + 0.27 * np.tanh((np.abs(mix[over]) - 0.7) / 0.27))
with wave.open(a.out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print(f"wrote {a.out}: {n / SR:.2f} s, bed {a.bed_db} dB under the voice, {count} sounds, {os.path.basename(a.music) if a.music else 'synthesised pad'}{''.join(', momento ' + m['musica'] for m in meta.get('momentos') or ([meta['momento']] if meta.get('momento') else []))}")
