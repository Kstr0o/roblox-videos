"""Última escucha antes de pintar (16/12, el dueño oyó fallos de entonación en un vídeo ya subido). Si encuentra algo,
termina con error y el vídeo NO se sube: se arregla y se vuelve a lanzar.
usage: python escucha_final.py projects/<nombre> <audio mezclado.wav>
Mira, con los tiempos de palabra de words.json (voz ya acelerada):
  - ritmo entre 3,3 y 5,4 palabras/s (la voz del 23/12 va a ~4,5),
  - frases pegadas (menos de 0,06 s de silencio en el audio entre una frase y la siguiente),
  - cortes en mitad de frase (más de 0,35 s de silencio donde el guion no tiene coma ni punto),
  - trozos que el narrador dejó como dudosos (audio/narration_escucha.json),
y vuelve a transcribir la MEZCLA (voz + música + efectos, lo que oye la gente) para ver que se oye cada palabra."""
import sys, os, re, json, difflib, subprocess
import numpy as np, imageio_ffmpeg

proj, mezcla = sys.argv[1:3]
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
d = json.load(open(os.path.join(proj, "words.json"), encoding="utf-8")); W = d["words"]
problemas = []
dur = d["speech_end"] - W[0]["t"]; pps = len(W) / dur
if not 3.3 <= pps <= 5.4:
    problemas.append(f"ritmo {pps:.2f} palabras/s (entre 3,3 y 5,4)")
fin = lambda w: bool(re.search(r"[.!?…][\"”')]*$", w))
coma = lambda w: bool(re.search(r"[,;:—–-][\"”')]*$", w))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from narrador import pausa_real  # noqa: E402  (la pausa se mide en el audio: los tiempos de whisper no dejan hueco)
raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", os.path.join(proj, "audio", "narration.wav"), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
voz = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
# un coro de público superpone voces y tapa a propósito el hueco entre sus repeticiones: `"coro": "One step back"` en meta.json (24/12).
# Solo perdona el hueco entre dos repeticiones seguidas de esa frase; que se entienda cada palabra se mira igual abajo.
meta_p = os.path.join(proj, "meta.json")
coro = [norm(x) for x in (json.load(open(meta_p, encoding="utf-8")).get("coro") or "").split()] if os.path.exists(meta_p) else []
toks = [norm(w["w"]) for w in W]
en_coro = lambda k: bool(coro) and k + 1 >= len(coro) and toks[k + 1 - len(coro):k + 1] == coro == toks[k + 1:k + 1 + len(coro)]
for k, (a, b) in enumerate(zip(W, W[1:])):
    hueco = pausa_real(voz, 16000, a["end"], b["t"])
    if fin(a["w"]) and hueco < 0.06 and not en_coro(k) and not b["w"][:1].islower() and not re.match(r"(Mr|Mrs|Ms|Dr|St)\.$", a["w"]):
        problemas.append(f'frases pegadas: "{a["w"]} {b["w"]}" ({hueco:.2f} s)')
    elif not fin(a["w"]) and not coma(a["w"]) and hueco > 0.35:
        problemas.append(f'corte en mitad de frase: "{a["w"]} ... {b["w"]}" ({hueco:.2f} s)')
esc = os.path.join(proj, "audio", "narration_escucha.json")
if os.path.exists(esc):
    for x in json.load(open(esc, encoding="utf-8")):
        # un nombre que whisper oye mal ("Achoo" -> "a chew") sube la nota sin que suene mal: solo para si hay un fallo
        # de entonación (avisos de frase, final que sube) o faltan palabras de verdad (letras oídas muy distintas)
        letras = lambda t: re.sub(r"[^a-z]", "", t.lower())
        parecido = difflib.SequenceMatcher(None, letras(x["texto"]), letras(x.get("oido", ""))).ratio()
        if x["nota"] >= 1 and (x.get("avisos") or x.get("final", 0) > 0.3 or (x.get("wer", 0) > 0.25 and parecido < 0.9)):
            problemas.append(f'trozo {x["trozo"]} dudoso ({x["nota"]}): "{x["texto"][:50]}" wer {x.get("wer")} pal/s {x.get("pal_s")} hueco {x.get("hueco_max")} final {x.get("final")} {x.get("avisos", [])}')
# (cada trozo dudoso que no para el vídeo sale igual en el informe de narration_escucha.json)
# la mezcla: ¿se oye cada palabra por encima de la música y los efectos?
from faster_whisper import WhisperModel
raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", mezcla, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
modelo = WhisperModel("small.en", device="cpu", compute_type="int8")
def oir(x):
    segs, _ = modelo.transcribe(x, language="en", beam_size=5)
    return [norm(w) for s in segs for w in s.text.split() if norm(w)]
def sin_oir(dicho, oido):
    return [(i0, i1) for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, dicho, oido, autojunk=False).get_opcodes() if tag == "delete" or (tag == "replace" and i1 - i0 > j1 - j0)]
guion = [norm(w["w"]) for w in W]
perdidas = []
for i0, i1 in sin_oir(guion, oir(audio)):
    # whisper escucha a ventanas de 30 s y a veces se salta la frase del borde (25/12, historia del sol, segundo 28): antes de
    # darla por tapada se escucha otra vez ese trozo solo, con 8 palabras a cada lado. Si está tapada de verdad, sigue sin oírse
    a, b = max(0, i0 - 8), min(len(W), i1 + 8)
    otra = sin_oir(guion[a:b], oir(audio[int(W[a]["t"] * 16000):int((W[b - 1]["end"] + 0.2) * 16000)]))
    perdidas += [W[k]["w"] for k in range(i0, i1) if any(a + x <= k < a + y for x, y in otra)]
# las cifras se oyen como dígitos ("eleven" -> "11"): no cuentan como perdidas
perdidas = [p for p in perdidas if not re.match(r"(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\w+teen|\w+ty|hundred|thousand|million)\W*$", p.lower())]
if len(perdidas) > max(2, 0.02 * len(W)):
    problemas.append(f"en la mezcla no se entienden {len(perdidas)} palabras: {perdidas[:12]}")
json.dump({"palabras_s": round(pps, 2), "perdidas_en_mezcla": perdidas, "problemas": problemas}, open(os.path.join(proj, "escucha_final.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"escucha final: {pps:.2f} palabras/s, {len(perdidas)} palabras tapadas en la mezcla")
for p in problemas: print("  PROBLEMA", p)
print("RESULTADO:", "bien" if not problemas else f"{len(problemas)} problemas: el vídeo no se sube")
sys.exit(1 if problemas else 0)
