"""Temporal: narra un episodio entero clonando la voz candidata elegida. Uso: voz_muestra.py <ref.wav> <ref.txt> <script.txt> <salida.wav>"""
import re, sys
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel

ref, ref_txt, guion, out = sys.argv[1:5]
m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', device_map='cpu', dtype=torch.float32)
prompt = m.create_voice_clone_prompt(ref_audio=ref, ref_text=open(ref_txt).read().strip())
frases = [f.strip() for f in re.split(r'(?<=[.!?…])\s+', open(guion, encoding='utf-8').read().strip()) if f.strip()]
trozos, sr = [], None
for i, t in enumerate(frases):
    torch.manual_seed(7)
    wavs, sr = m.generate_voice_clone(text=t, language='English', voice_clone_prompt=prompt)
    a = np.asarray(wavs[0], dtype=np.float32).squeeze()
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - int(sr * 0.06)):nz[-1] + int(sr * 0.06)]
    trozos += [a, np.zeros(int(sr * 0.18), dtype=np.float32)]
    print(i + 1, len(frases), flush=True)
sf.write(out, np.concatenate(trozos), sr)
