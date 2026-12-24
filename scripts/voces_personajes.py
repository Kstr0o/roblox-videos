"""Varias voces en una historia (24/12). Pip y el narrador son la voz del canal (scripts/narrador.py); los demás se clonan de una
referencia hecha aquí con voces de serie de Kokoro (licencia libre, no son de nadie). Cada frase pasa la misma escucha que el narrador.
uso: voces_personajes.py <dialogo.txt> <narration.wav>    (dialogo: "NOMBRE: texto" por línea)"""
import os, sys, re, json, subprocess
import numpy as np, soundfile as sf
import narrador
# voz de serie, velocidad de la referencia, tono final (1 = igual)
VOCES = {'JETT': ('am_puck', 1.1, 1.0), 'DOBBS': ('am_echo', 0.95, 1.12), 'TAKER': ('am_onyx', 0.85, 0.72), 'CROWD': ('am_fenrir', 1.0, 1.0)}
REF = "Oh, come on! Are you serious right now? I told everybody this was going to happen, and nobody listened to me. Okay. Fine. Let's go!"


def referencia_de(quien, d):
    v, vel, _ = VOCES[quien]; f = os.path.join(d, f'ref_{quien}.wav')
    if not os.path.exists(f):
        from kokoro_onnx import Kokoro
        m = os.environ['KOKORO_DIR']; y, sr = Kokoro(m + '/kokoro-v1.0.onnx', m + '/voices-v1.0.bin').create(REF, voice=v, speed=vel, lang='en-us'); sf.write(f, y, sr)
    return f, REF


def tono(y, r):  # tono y duración a la vez: una voz enorme también habla más lento
    n = int(len(y) / r); return y if r == 1 else np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype(np.float32)


def main(dialogo, salida):
    d = os.path.join(os.path.dirname(os.path.abspath(salida)), 'partes'); os.makedirs(d, exist_ok=True)
    pip = narrador.referencia; sr = 44100; todo, tramos, t = [], [], 0.0
    lineas = [l.strip().split(': ', 1) for l in open(dialogo, encoding='utf-8') if l.strip()]
    for i, (quien, texto) in enumerate(lineas):
        import hashlib
        f = os.path.join(d, f"{quien}_{hashlib.md5(texto.encode()).hexdigest()[:10]}.wav")
        if not os.path.exists(f):
            narrador.referencia = pip if quien == 'PIP' else (lambda q=quien: referencia_de(q, d))
            print(f'--- {i} {quien}: {texto[:60]}', flush=True); narrador.narrar(texto, f)
        y, sr = sf.read(f, dtype='float32')
        if quien in VOCES: y = tono(y, VOCES[quien][2])
        if quien == 'CROWD':  # muchas gargantas: la misma frase a destiempo y en tonos distintos
            r = np.random.default_rng(4); capas = [tono(y, k) for k in (0.84, 0.9, 0.95, 1.0, 1.05, 1.12, 1.19)]; z = np.zeros(max(map(len, capas)) + 6000, np.float32)
            for c in capas: a = int(r.integers(0, 3500)); z[a:a + len(c)] += c * 0.4
            y = z
        rms = np.sqrt(np.mean(y[np.abs(y) > 0.02] ** 2)) + 1e-6; y = y * min(0.12 / rms, 0.95 / (np.abs(y).max() + 1e-6))
        if todo:
            p = np.zeros(int(sr * (0.1 if quien == lineas[i - 1][0] else 0.07)), np.float32); todo.append(p); t += len(p) / sr
        todo.append(y); tramos.append({'quien': quien, 'texto': texto, 'de': round(t, 3), 'a': round(t + len(y) / sr, 3)}); t += len(y) / sr
    sf.write(salida, np.concatenate(todo), sr); json.dump(tramos, open(salida.replace('.wav', '_tramos.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print(f'total {t:.1f} s')


if __name__ == '__main__': main(*sys.argv[1:3])
