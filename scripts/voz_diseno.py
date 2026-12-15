"""Temporal: voces candidatas para el narrador, disenadas con Qwen3-TTS VoiceDesign a partir de una descripcion."""
import json, os, sys
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
TEXTO = ("In this academy, a giant bell ranks your power. For me, it didn't ring at all. Everyone laughed. "
         "But every hit I took went somewhere. And tonight, I was going to give it all back.")
VOCES = [
    "A teenage boy around fifteen, American accent, bright and energetic, medium-high pitch, speaks slightly fast like an excited storyteller, very expressive.",
    "A late-teen American boy, warm and confident, youthful medium-high voice, dramatic storytelling with clear emphasis on key words.",
    "A boyish, upbeat online storyteller voice, American, quick and playful, high-ish pitch, smiles while talking, punchy delivery.",
    "A teenage American boy, starts calm and a little mysterious, then rises to intense and excited, youthful medium-high pitch.",
]

def f0(y, sr):
    fr, hop, vals = int(0.04 * sr), int(0.01 * sr), []
    for i in range(0, len(y) - fr, hop):
        x = y[i:i + fr]
        if np.sqrt(np.mean(x ** 2)) < 0.02:
            continue
        c = np.correlate(x, x, 'full')[fr - 1:]
        lo, hi = int(sr / 450), int(sr / 70)
        k = lo + int(np.argmax(c[lo:hi]))
        if c[k] > 0.4 * c[0]:
            vals.append(sr / k)
    return float(np.median(vals)) if vals else 0.0

m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign', device_map='cpu', dtype=torch.float32)
res = []
for i, d in enumerate(VOCES, 1):
    torch.manual_seed(1000 + i)
    wavs, sr = m.generate_voice_design(text=TEXTO, instruct=d, language='English')
    y = np.asarray(wavs[0], dtype=np.float32)
    sf.write(f'{out}/{i:02d}.wav', y, sr)
    res.append({'n': i, 'descripcion': d, 'f0_hz': round(f0(y, sr)), 'seg': round(len(y) / sr, 1)})
    print(res[-1], flush=True)
open(f'{out}/muestra.txt', 'w').write(TEXTO + '\n')
json.dump(res, open(f'{out}/candidatas.json', 'w'), indent=1, ensure_ascii=False)
