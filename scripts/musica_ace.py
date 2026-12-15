"""Temporal: musicas de fondo propias con ACE-Step 1.5 (MIT, entrenado con material libre). Uso: musica_ace.py <repo ace> <n> <salida>"""
import json, os, shutil, sys
ace, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
sys.path.insert(0, ace)
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music

BASE = "instrumental, no vocals, background music for a narrated story video, steady loop, leaves room for a voice"
FONDO = "minimal underscore for a narrated story, constant texture, no lead melody, no vocals, no build-ups, no drops, no section changes, stays the same all the way, quiet and unobtrusive"
PISTAS = [
    ("fondo_pad", 118, "A minor", "dark soft sustained synth pad, very quiet low pulse, " + FONDO, 6101),
    ("fondo_tictac", 118, "A minor", "dark ambient bed, muted ticking hi-hat, sparse low piano notes, " + FONDO, 6102),
    ("fondo_campanas", 100, "D minor", "mysterious warm ambient bed, soft distant bells, " + FONDO, 6103),
    ("fondo_humor", 110, "C major", "light playful soft pizzicato ostinato, " + FONDO, 6104),
    ("fondo_emocion", 80, "F major", "soft held piano chords, warm strings pad, " + FONDO, 6105),
    ("fondo_tension", 100, "E minor", "tense low drone, soft heartbeat kick, " + FONDO, 6106),
]
nombre, bpm, tono, desc, semilla = PISTAS[n]
os.makedirs(out, exist_ok=True)
dit = AceStepHandler()
msg, ok = dit.initialize_service(project_root=ace, config_path="acestep-v15-turbo", device="cpu", offload_to_cpu=False)
print('dit', ok, msg, flush=True)
ok = False
llm = None
params = GenerationParams(task_type="text2music", thinking=bool(ok), caption=f"{desc}, {BASE}", lyrics="[Instrumental]",
                          instrumental=True, bpm=bpm, keyscale=tono, timesignature="4", duration=60,
                          inference_steps=8, guidance_scale=1.0, seed=semilla)
r = generate_music(dit, llm if ok else None, params=params, config=GenerationConfig(batch_size=1, audio_format="wav"), save_dir=out + "/tmp")
print('ok', r.success, getattr(r, 'status_message', ''), flush=True)
a = r.audios[0]
shutil.move(a['path'], f"{out}/c{n + 1:02d}_{nombre}.wav")
json.dump({'n': n + 1, 'nombre': nombre, 'bpm': bpm, 'tono': tono, 'descripcion': desc, 'seed': semilla},
          open(f"{out}/c{n + 1:02d}_{nombre}.json", 'w'), indent=1)
shutil.rmtree(out + "/tmp", ignore_errors=True)
