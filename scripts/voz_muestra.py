"""Temporal: narra un episodio clonando la voz elegida y "escucha" cada trozo para quedarse con la mejor toma.
Trozos de 1-3 frases (las frases muy cortas van con la anterior, para que la entonacion tenga contexto).
Por trozo genera TOMAS versiones y puntua: transcripcion con whisper igual al texto (sin bugs ni palabras raras),
ritmo normal (palabras/s), sin silencios largos dentro, y final que cae (afirmacion) o sube (pregunta).
uso: voz_muestra.py <ref.wav> <ref.txt> <script.txt> <dir_trozos> <parte> <partes>"""
import json, os, re, sys
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel

ref, ref_txt, guion, out, parte, partes = sys.argv[1:7]
parte, partes, TOMAS = int(parte), int(partes), 4
frases = [f.strip() for f in re.split(r'(?<=[.!?…])\s+', open(guion, encoding='utf-8').read().strip()) if f.strip()]
trozos = []
for f in frases:
    if trozos and (len(f.split()) <= 4 or len(trozos[-1].split()) <= 4) and len((trozos[-1] + ' ' + f).split()) <= 22:
        trozos[-1] += ' ' + f
    else:
        trozos.append(f)
mios = [i for i in range(len(trozos)) if i % partes == parte]
os.makedirs(out, exist_ok=True)
json.dump(trozos, open(f'{out}/trozos.json', 'w'), indent=1)
m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', device_map='cpu', dtype=torch.float32)
prompt = m.create_voice_clone_prompt(ref_audio=ref, ref_text=open(ref_txt).read().strip())
w = WhisperModel('small.en', device='cpu', compute_type='int8')

def palabras(t):
    return re.findall(r"[a-z0-9']+", t.lower().replace('’', "'"))

def f0(y, sr):
    fr, hop, v = int(0.04 * sr), int(0.01 * sr), []
    for i in range(0, len(y) - fr, hop):
        x = y[i:i + fr]
        if np.sqrt(np.mean(x ** 2)) < 0.02:
            v.append(0); continue
        c = np.correlate(x, x, 'full')[fr - 1:]
        lo, hi = int(sr / 450), int(sr / 70)
        k = lo + int(np.argmax(c[lo:hi]))
        v.append(sr / k if c[k] > 0.4 * c[0] else 0)
    return np.array(v)

def puntua(y, sr, texto):
    segs, _ = w.transcribe(y if sr == 16000 else __import__('librosa').resample(y, orig_sr=sr, target_sr=16000), language='en', beam_size=5)
    oido = ' '.join(s.text for s in segs)
    a, b = palabras(texto), palabras(oido)
    d = np.zeros((len(a) + 1, len(b) + 1)); d[:, 0] = range(len(a) + 1); d[0, :] = range(len(b) + 1)
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (a[i - 1] != b[j - 1]))
    wer = d[-1, -1] / max(1, len(a))
    seg = len(y) / sr; pps = len(a) / seg
    ritmo = max(0, 2.2 - pps) + max(0, pps - 3.6)
    e = np.array([np.sqrt(np.mean(y[i:i + int(sr * 0.05)] ** 2)) for i in range(0, len(y), int(sr * 0.05))])
    hueco, mx = 0, 0
    for v in e:
        hueco = hueco + 1 if v < 0.01 else 0; mx = max(mx, hueco)
    silencio = max(0, mx * 0.05 - 0.6)
    p = f0(y, sr); vo = np.where(p > 0)[0]
    final = 0.0
    if len(vo) > 20:
        cola = p[vo[-int(len(vo) * 0.15):]]; medio = np.median(p[vo])
        sube = np.median(cola) / medio
        final = max(0, sube - 1.05) * 4 if not texto.rstrip().endswith('?') else max(0, 1.0 - sube) * 2
    nota = wer * 5 + ritmo + silencio + final
    return nota, {'oido': oido.strip(), 'wer': round(wer, 2), 'pal_s': round(pps, 2), 'silencio_max': round(mx * 0.05, 2), 'final': round(final, 2)}

for i in mios:
    t, mejor = trozos[i], None
    for k in range(TOMAS):
        torch.manual_seed(7 + 101 * k)
        wavs, sr = m.generate_voice_clone(text=t, language='English', voice_clone_prompt=prompt)
        y = np.asarray(wavs[0], dtype=np.float32).squeeze()
        nz = np.where(np.abs(y) > 0.01)[0]
        if len(nz):
            y = y[max(0, nz[0] - int(sr * 0.06)):nz[-1] + int(sr * 0.06)]
        nota, info = puntua(y, sr, t)
        print(i, k, round(nota, 2), info, flush=True)
        if mejor is None or nota < mejor[0]:
            mejor = (nota, k, info, y)
        if nota < 0.15:
            break
    sf.write(f'{out}/{i:03d}.wav', mejor[3], sr)
    json.dump({'texto': t, 'toma': mejor[1], 'nota': round(mejor[0], 2), **mejor[2]}, open(f'{out}/{i:03d}.json', 'w'), indent=1)
