"""Temporal: musicas de fondo propias con ACE-Step 1.5 (MIT, entrenado con material libre). Uso: musica_ace.py <repo ace> <n> <salida>"""
import json, os, shutil, sys
ace, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
sys.path.insert(0, ace)
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music

BASE = "instrumental, no vocals, background music for a narrated story video, steady loop, leaves room for a voice"
PISTAS = [
    ("oscura_piano", 118, "A minor", "dark melodic trap beat, soft piano and music box bell melody, deep 808 bass, crisp hi-hats, mysterious and a bit sad"),
    ("oscura_pluck", 118, "A minor", "dark melodic trap beat, plucked synth and bell arpeggio, warm 808, soft claps, emotional and catchy"),
    ("poderes_epica", 120, "D minor", "cinematic hybrid trap, low strings ostinato, choir pad, big drums, rising tension, heroic and powerful"),
    ("emocion_piano", 80, "F major", "emotional lo-fi piano beat, gentle vinyl texture, soft kick, warm and hopeful but sad"),
    ("misterio_pulso", 100, "E minor", "suspense underscore, ticking pulse, dark synth drones, sparse piano notes, creepy but subtle"),
    ("humor_pizzicato", 124, "C major", "bouncy playful beat, pizzicato strings, marimba, light claps, funny and cheeky"),
]
nombre, bpm, tono, desc = PISTAS[n]
os.makedirs(out, exist_ok=True)
dit = AceStepHandler()
msg, ok = dit.initialize_service(project_root=ace, config_path="acestep-v15-turbo", device="cpu", offload_to_cpu=False)
print('dit', ok, msg, flush=True)
llm = LLMHandler()
try:
    msg, ok = llm.initialize(checkpoint_dir=os.path.join(ace, "checkpoints"), lm_model_path="acestep-5Hz-lm-0.6B",
                             backend="pt", device="cpu", offload_to_cpu=False, dtype=None)
    print('lm', ok, msg, flush=True)
except Exception as e:
    print('lm fallo, sigo sin LM:', e, flush=True); ok = False
params = GenerationParams(task_type="text2music", thinking=bool(ok), caption=f"{desc}, {BASE}", lyrics="[Instrumental]",
                          instrumental=True, bpm=bpm, keyscale=tono, timesignature="4", duration=60,
                          inference_steps=8, guidance_scale=1.0, seed=4200 + n)
r = generate_music(dit, llm if ok else None, params=params, config=GenerationConfig(batch_size=1, audio_format="wav"), save_dir=out + "/tmp")
print('ok', r.success, getattr(r, 'status_message', ''), flush=True)
a = r.audios[0]
shutil.move(a['path'], f"{out}/{n + 1:02d}_{nombre}.wav")
json.dump({'n': n + 1, 'nombre': nombre, 'bpm': bpm, 'tono': tono, 'descripcion': desc, 'seed': 4200 + n},
          open(f"{out}/{n + 1:02d}_{nombre}.json", 'w'), indent=1)
shutil.rmtree(out + "/tmp", ignore_errors=True)
