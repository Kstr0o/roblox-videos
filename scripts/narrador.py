"""Voz del narrador del canal (elegida por el dueño el 15/12): Qwen3-TTS clonando voz/narrador.wav, que es una voz
diseñada con Qwen VoiceDesign (no copia a nadie). Cada trozo se "escucha" antes de aceptarlo (norma del dueño):
se generan hasta TOMAS versiones y se queda la mejor según
  - transcripción con faster-whisper igual al texto (sin palabras rotas, saltos ni bugs),
  - ritmo normal (2,2-3,6 palabras/s antes de acelerar),
  - sin huecos largos dentro,
  - final que cae en afirmaciones y sube en preguntas.
Las frases muy cortas ("The janitor's.") van en el mismo trozo que la anterior para que la entonación tenga contexto.
Deja un informe <salida>_escucha.json con lo que se oyó en cada trozo."""
import json, os, re
import numpy as np, soundfile as sf

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOMAS, BUENA = 4, 0.15


def trozos_de(texto):
    frases = [f.strip() for f in re.split(r'(?<=[.!?…])\s+', texto.strip()) if f.strip()]
    tr = []
    for f in frases:
        if tr and (len(f.split()) <= 4 or len(tr[-1].split()) <= 4) and len((tr[-1] + ' ' + f).split()) <= 22:
            tr[-1] += ' ' + f
        else:
            tr.append(f)
    return tr


_U = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
_D = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()


def _numero(n):
    """Cifras en palabras (whisper escribe "900,000" donde el guion dice "nine hundred thousand")."""
    if n < 20:
        return _U[n]
    if n < 100:
        return _D[n // 10] + ('' if n % 10 == 0 else ' ' + _U[n % 10])
    if n < 1000:
        return _U[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' ' + _numero(n % 100))
    for base, nombre in ((10 ** 9, 'billion'), (10 ** 6, 'million'), (1000, 'thousand')):
        if n >= base:
            return _numero(n // base) + ' ' + nombre + ('' if n % base == 0 else ' ' + _numero(n % base))


def _palabras(t):
    t = re.sub(r'\d[\d,]*', lambda m: ' ' + _numero(int(m.group().replace(',', ''))) + ' ', t)
    return re.findall(r"[a-z]+", t.lower().replace('’', "'").replace("'", '').replace('-', ' '))


def _f0(y, sr):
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


def _nota(w, y, sr, texto):
    y16 = np.interp(np.arange(0, len(y), sr / 16000), np.arange(len(y)), y).astype(np.float32)
    oido = ' '.join(s.text for s in w.transcribe(y16, language='en', beam_size=5)[0])
    a, b = _palabras(texto), _palabras(oido)
    d = np.zeros((len(a) + 1, len(b) + 1)); d[:, 0] = range(len(a) + 1); d[0, :] = range(len(b) + 1)
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (a[i - 1] != b[j - 1]))
    wer = d[-1, -1] / max(1, len(a))
    pps = len(a) / (len(y) / sr)
    ritmo = max(0, 2.2 - pps) + max(0, pps - 3.6)
    e = [np.sqrt(np.mean(y[i:i + int(sr * 0.05)] ** 2)) for i in range(0, len(y), int(sr * 0.05))]
    h = mx = 0
    for v in e:
        h = h + 1 if v < 0.01 else 0; mx = max(mx, h)
    p = _f0(y, sr); vo = np.where(p > 0)[0]; final = 0.0
    if len(vo) > 20:
        sube = np.median(p[vo[-int(len(vo) * 0.15):]]) / np.median(p[vo])
        final = max(0, sube - 1.05) * 4 if not texto.rstrip().endswith('?') else max(0, 1.0 - sube) * 2
    nota = wer * 5 + ritmo + max(0, mx * 0.05 - 0.6) + final
    return nota, {'oido': oido.strip(), 'wer': round(wer, 2), 'pal_s': round(pps, 2), 'hueco_max': round(mx * 0.05, 2), 'final': round(final, 2)}


def narrar(texto, salida):
    """Escribe salida (wav 44,1 kHz mono). Devuelve (segundos, informe). Lanza excepción si algo falla."""
    import subprocess, torch
    from qwen_tts import Qwen3TTSModel
    from faster_whisper import WhisperModel
    torch.set_num_threads(os.cpu_count() or 4)
    m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', device_map='cpu', dtype=torch.float32)
    ref = os.path.join(RAIZ, 'voz', 'narrador')
    prompt = m.create_voice_clone_prompt(ref_audio=ref + '.wav', ref_text=open(ref + '.txt', encoding='utf-8').read().strip())
    w = WhisperModel('small.en', device='cpu', compute_type='int8')
    partes, informe, sr = [], [], None
    for i, t in enumerate(trozos_de(texto)):
        mejor = None
        for k in range(TOMAS):
            torch.manual_seed(7 + 101 * k)
            wavs, sr = m.generate_voice_clone(text=t, language='English', voice_clone_prompt=prompt)
            y = np.asarray(wavs[0], dtype=np.float32).squeeze()
            nz = np.where(np.abs(y) > 0.01)[0]
            if len(nz):
                y = y[max(0, nz[0] - int(sr * 0.06)):nz[-1] + int(sr * 0.06)]
            nota, info = _nota(w, y, sr, t)
            if mejor is None or nota < mejor[0]:
                mejor = (nota, k, info, y)
            if nota < BUENA:
                break
        informe.append({'trozo': i, 'texto': t, 'toma': mejor[1], 'nota': round(mejor[0], 2), **mejor[2]})
        print(f"  escucha {i}: toma {mejor[1]} nota {mejor[0]:.2f} oído: {mejor[2]['oido'][:70]}", flush=True)
        partes += [mejor[3], np.zeros(int(sr * 0.18), dtype=np.float32)]
    tmp = salida.replace('.wav', '_n.wav')
    sf.write(tmp, np.concatenate(partes), sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ac', '1', '-ar', '44100', salida], check=True)
    os.remove(tmp)
    json.dump(informe, open(salida.replace('.wav', '_escucha.json'), 'w'), indent=1, ensure_ascii=False)
    malos = [x for x in informe if x['nota'] >= 1]
    print(f"voz: narrador, {len(informe)} trozos escuchados, {len(malos)} dudosos: {[x['trozo'] for x in malos]}", flush=True)
    return len(np.concatenate(partes)) / sr, informe
