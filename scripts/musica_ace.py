"""Temporal: musicas de fondo propias con ACE-Step 1.5 (MIT, entrenado con material libre). Uso: musica_ace.py <repo ace> <n> <salida>"""
import json, os, shutil, sys
ace, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
sys.path.insert(0, ace)
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music

BASE = "instrumental, no vocals, background music for a narrated story video, steady loop, leaves room for a voice"
MISTERIO = "suspense underscore, ticking pulse, dark synth drones, sparse piano notes, creepy but subtle"
NUMEROS = "dark minimal trap instrumental, eerie repeating piano melody, ticking hi-hats, deep sub bass, suspenseful and catchy"
PISTAS = [
    ("misterio_a", 100, "E minor", MISTERIO, 5101),
    ("misterio_b", 100, "E minor", MISTERIO, 5102),
    ("misterio_beat", 100, "E minor", MISTERIO + ", soft trap drums underneath", 5103),
    ("oscura_a", 118, "A minor", NUMEROS, 5104),
    ("oscura_b", 118, "A minor", NUMEROS, 5105),
    ("oscura_cajita", 118, "A minor", NUMEROS + ", music box and bell layer", 5106),
]
nombre, bpm, tono, desc, semilla = PISTAS[n]
os.makedirs(out, exist_ok=True)
dit = AceStepHandler()
msg, ok = dit.initialize_service(project_root=ace, config_path="acestep-v15-turbo", device="cpu", offload_to_cpu=False)
print('dit', ok, msg, flush=True)
from acestep.model_downloader import ensure_lm_model
print(ensure_lm_model("acestep-5Hz-lm-1.7B", os.path.join(ace, "checkpoints")), flush=True)
llm = LLMHandler()
try:
    msg, ok = llm.initialize(checkpoint_dir=os.path.join(ace, "checkpoints"), lm_model_path="acestep-5Hz-lm-1.7B",
                             backend="pt", device="cpu", offload_to_cpu=False, dtype=None)
    print('lm', ok, msg, flush=True)
except Exception as e:
    print('lm fallo, sigo sin LM:', e, flush=True); ok = False
params = GenerationParams(task_type="text2music", thinking=bool(ok), caption=f"{desc}, {BASE}", lyrics="[Instrumental]",
                          instrumental=True, bpm=bpm, keyscale=tono, timesignature="4", duration=60,
                          inference_steps=8, guidance_scale=1.0, seed=semilla)
r = generate_music(dit, llm if ok else None, params=params, config=GenerationConfig(batch_size=1, audio_format="wav"), save_dir=out + "/tmp")
print('ok', r.success, getattr(r, 'status_message', ''), flush=True)
a = r.audios[0]
shutil.move(a['path'], f"{out}/b{n + 1:02d}_{nombre}.wav")
json.dump({'n': n + 1, 'nombre': nombre, 'bpm': bpm, 'tono': tono, 'descripcion': desc, 'seed': semilla},
          open(f"{out}/b{n + 1:02d}_{nombre}.json", 'w'), indent=1)
shutil.rmtree(out + "/tmp", ignore_errors=True)
