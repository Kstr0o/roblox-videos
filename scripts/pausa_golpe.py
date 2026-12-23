"""La pausa antes del golpe grande (23/12): mete silencio en la narración justo antes de una frase y corre los tiempos.
La pide `"pausa_golpe": 0.9` (segundos) en meta.json, junto a `"silencio"` (la frase del golpe). La llama align.py al acabar.
Si ya hay ese silencio (o casi), no toca nada, así que se puede repetir. Trabaja sobre el wav de 16 bits."""
import json, os, re, wave
import numpy as np

norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))


def aplicar(wav, words_json, meta_json):
    if not os.path.exists(meta_json): return
    m = json.load(open(meta_json, encoding="utf-8")); seg = float(m.get("pausa_golpe") or 0)
    if not seg or not m.get("silencio"): return
    if seg > 1.2: raise SystemExit("pausa_golpe: 1,2 s como mucho")
    W = json.load(open(words_json, encoding="utf-8")); ws = W["words"]
    toks, q = [norm(w["w"]) for w in ws], [norm(x) for x in m["silencio"].split() if norm(x)]
    i = next((k for k in range(1, len(toks) - len(q) + 1) if toks[k:k + len(q)] == q), None)
    if i is None: raise SystemExit(f"pausa_golpe: no encuentro la frase {m['silencio']!r}")
    with wave.open(wav) as f: par, a = f.getparams(), np.frombuffer(f.readframes(f.getnframes()), np.int16)
    if par.sampwidth != 2: raise SystemExit("pausa_golpe: hace falta un wav de 16 bits")
    a, sr = a.reshape(-1, par.nchannels), par.framerate
    # el punto más callado entre la palabra de antes y la del golpe
    hop = sr // 200; lo, hi = int((ws[i - 1]["end"] - 0.08) * 200), int((ws[i]["t"] + 0.04) * 200)
    lo, hi = max(0, lo), min(len(a) // hop - 1, max(hi, lo + 1))
    e = [float((a[k * hop:(k + 1) * hop].astype(np.float32) ** 2).mean()) for k in range(lo, hi + 1)]
    callado = max(e.count(0.0) * hop / sr, 0)
    falta = seg - callado
    if falta < 0.15: print("pausa_golpe: ya estaba"); return
    corte = (lo + int(np.argmin(e))) * hop
    n = int(falta * sr); fade = min(int(0.006 * sr), corte, len(a) - corte); r = np.linspace(1, 0, fade)[:, None]
    A, C = a[:corte].astype(np.float32), a[corte:].astype(np.float32)
    A[-fade:] *= r; C[:fade] *= r[::-1]
    out = np.concatenate([A, np.zeros((n, par.nchannels), np.float32), C]).astype(np.int16)
    with wave.open(wav, "wb") as f: f.setparams(par); f.writeframes(out.tobytes())
    d = n / sr
    for w in ws[i:]: w["t"] = round(w["t"] + d, 3); w["end"] = round(w["end"] + d, 3)
    ws[i - 1]["end"] = round(min(ws[i - 1]["end"], corte / sr), 3)
    if "speech_end" in W: W["speech_end"] = round(W["speech_end"] + d, 3)
    json.dump(W, open(words_json, "w", encoding="utf-8"), indent=1)
    print(f"pausa_golpe: {d:.2f} s antes de {m['silencio']!r}")
