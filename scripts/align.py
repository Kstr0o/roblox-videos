"""Word timestamps for a narration, aligned to the written script. Runs locally (faster-whisper).
usage: python align.py <narration.wav> <script.txt> <words.json>
Output: [{"w": <word as written in the script>, "t": start seconds, "end": seconds}], one entry per script word.
Whisper's words are matched to the script's words; script words it missed get interpolated times and are reported."""
import sys, json, re, subprocess, difflib
import numpy as np, imageio_ffmpeg
wav, script_path, out = sys.argv[1:4]
# 24/12: an approved narration (voz_lista.ogg) can bring its own checked word times. Whisper "small" loses its place in a crowd chant.
# Only used when the words are the script's and the voice in the wav ends where those times say.
import os
ready = os.path.join(os.path.dirname(os.path.abspath(script_path)), "voz_lista_tiempos.json")
if os.path.exists(ready):
    d = json.load(open(ready, encoding="utf-8"))
    said = [w for w in open(script_path, encoding="utf-8").read().split() if re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))]
    if [w["w"] for w in d["words"]] != said: sys.exit("align: voz_lista_tiempos.json is not the current script: delete it or redo it")
    pcm = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0; v = v[:len(v) // 320 * 320].reshape(-1, 320)
    end = float((np.nonzero(20 * np.log10(np.sqrt((v ** 2).mean(axis=1) + 1e-12)) > -40)[0][-1] + 1) * 0.02)
    if abs(end - d["speech_end"]) > 0.15: sys.exit(f"align: the voice ends at {end:.2f} s and voz_lista_tiempos.json says {d['speech_end']:.2f} s")
    json.dump(d, open(out, "w", encoding="utf-8"), indent=1)
    print(f"{len(said)} script words with their checked times (voz_lista_tiempos.json); speech ends at {end:.2f} s"); sys.exit(0)
from faster_whisper import WhisperModel

raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(audio, word_timestamps=True, vad_filter=False, language="en")
heard = [w for s in segs for w in s.words]
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
script = [w for w in open(script_path, encoding="utf-8").read().split() if norm(w)]
a, b = [norm(w) for w in script], [norm(w.word) for w in heard]
times = [None] * len(script)
for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if tag == "equal":
        for k in range(i1 - i0): times[i0 + k] = (heard[j0 + k].start, heard[j0 + k].end)
    elif tag == "replace" and i1 - i0 == j1 - j0:  # misheard words, same count: keep their timing
        for k in range(i1 - i0): times[i0 + k] = (heard[j0 + k].start, heard[j0 + k].end)
missing = [i for i, t in enumerate(times) if t is None]
for i in missing:  # spread unmatched words evenly between their matched neighbours
    p = next((k for k in range(i - 1, -1, -1) if times[k]), None); n = next((k for k in range(i + 1, len(times)) if times[k] and k not in missing), None)
    t0 = times[p][1] if p is not None else 0.0; t1 = times[n][0] if n is not None else len(audio) / 16000
    run = [k for k in missing if (p is None or k > p) and (n is None or k < n)]
    j = run.index(i); step = (t1 - t0) / len(run)
    times[i] = (t0 + j * step, t0 + (j + 1) * step)
# end of speech = last window above -40 dBFS (trailing silence in the file must not delay the dead stop)
win = 320; n = len(audio) // win
rms = np.sqrt((audio[:n * win].reshape(n, win) ** 2).mean(axis=1) + 1e-12)
loud = np.nonzero(20 * np.log10(rms) > -40)[0]
speech_end = float((loud[-1] + 1) * win / 16000) if len(loud) else len(audio) / 16000
# 23/12: whisper often starts a sentence too early, inside the pause before it (or before the pause). The cut and the caption go by that time, so
# each sentence start is moved to where the voice really comes back after the longest silence around it
quiet, moved = 20 * np.log10(rms) < -44, 0
for i in range(1, len(script)):
    if script[i - 1].rstrip("\"'”’)")[-1:] not in ".!?…": continue
    k0, k1 = int(times[i - 1][0] * 50) + 2, min(n, int(times[i][1] * 50)); best = (0, 0); k = k0
    while k < k1:
        j = k
        while j < k1 and quiet[j]: j += 1
        if j - k > best[1] - best[0]: best = (k, j)
        k = max(j, k + 1)
    if best[1] - best[0] < 5: continue                      # under 0.1 s it is not a pause
    ini, fin = best[0] * 0.02, best[1] * 0.02
    if abs(fin - times[i][0]) > 0.05: moved += 1
    times[i - 1] = (times[i - 1][0], max(times[i - 1][0] + 0.06, ini)); times[i] = (fin, max(times[i][1], fin + 0.08))
    m = i + 1                                                # words left behind the new start share the time up to the first one that is not
    while m < len(script) and times[m][0] < fin + 0.07 * (m - i): m += 1
    if m > i + 1:
        end = max(times[m - 1][1], fin + 0.07 * (m - i)); step = (end - fin) / (m - i)
        for q in range(i, m): times[q] = (fin + (q - i) * step, fin + (q - i + 1) * step)
print(f"sentence starts moved to the voice: {moved}")
json.dump({"speech_end": round(speech_end, 3), "words": [{"w": w, "t": round(t[0], 3), "end": round(t[1], 3)} for w, t in zip(script, times)]}, open(out, "w", encoding="utf-8"), indent=1)
print(f"{len(script)} script words, {len(heard)} heard, {len(missing)} interpolated{': ' + ', '.join(script[i] for i in missing) if missing else ''}; speech ends at {speech_end:.2f} s")
# 23/12: about 1 s of silence before the big hit, only when meta.json asks for it ("pausa_golpe")
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pausa_golpe import aplicar
aplicar(wav, out, os.path.join(os.path.dirname(os.path.abspath(script_path)), "meta.json"))
